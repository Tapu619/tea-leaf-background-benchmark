# Pre-registration — Step 1

Written (UTC): 2026-12-05T13:27:59+00:00

SHA-256 of the JSON block: 0eaa995a8169217adf5218afc10dcacdfcc08d5a9b6639fa7f1fadf42bed2957

```json
{
  "study": "LeafFocusNet \u2014 Step 1 upper-bound study",
  "primary_metric": "macro-F1 (7 classes)",
  "backbone": "MobileNetV3-Large, ImageNet-pretrained (torchvision)",
  "training": {
    "epochs": 10,
    "batch_size": 64,
    "optimizer": "AdamW",
    "lr": 0.0005,
    "weight_decay": 0.05,
    "schedule": "cosine, 1 warm-up epoch",
    "label_smoothing": 0.1,
    "augmentation": "random dihedral (flips/rot90) + mild colour jitter; identical for all arms",
    "model_selection": "none \u2014 last epoch is evaluated (no early stopping on any evaluation set)"
  },
  "seeds": {
    "screening": [
      42
    ],
    "rerun_rule": "if any decision margin is within \u00b11.0 of its threshold, rerun the involved arms with seeds 43 and 44 and decide on the 3-seed mean"
  },
  "sealed_sets": [
    "test.csv",
    "external_test.csv"
  ],
  "proxy_ood": {
    "OOD1_background_swap_val": "each val image's leaf (Lab mask, 3-px feathered edge) is pasted onto the background of another VAL image of a different class (preferring a different background cluster); the donor's own leaf is removed by inpainting (cv2.INPAINT_TELEA) first. Generated once, saved.",
    "OOD2_LOBO": "4 folds; fold k holds out all train+val images of bg_cluster k; training uses the remaining train+val images minus any duplicate group that touches cluster k; run at 256 px only; per-fold macro-F1 over classes with >= 30 held-out images; the decision value is the mean over the 4 folds.",
    "note": "Arm C removes the background by construction, so its OOD1 score equals its clean-val score; the Plan A/B decision therefore uses LOBO (OOD2) and clean val."
  },
  "decision_rules": {
    "plan_B": "adopt Plan B (M-guided RoI zoom) if (C - B) >= 3.0 macro-F1 on LOBO mean AND (C - B) >= 1.5 on clean val",
    "plan_A": "otherwise adopt Plan A, provided B >= A + 1.0 on OOD1 or on LOBO mean",
    "rethink": "if neither B nor C beats A by >= 1.0 on any proxy-OOD set, the mask mechanism is not supported -> stop and rethink",
    "resolution": "choose 384 px if Arm B at 384 beats Arm B at 256 by >= 2.0 macro-F1 on clean val AND is not worse by more than 1.0 on OOD1; otherwise 256 px",
    "frequency": "the 'background = low frequency' assumption is REJECTED if, in any background cluster with >= 200 sampled pixels-images, the median ratio (background HF energy / leaf HF energy) is >= 0.5"
  },
  "later_hypothesis_thresholds": {
    "H2_in_domain": "LeafFocusNet in-domain macro-F1 within 1.0 point of the same backbone without the mechanism",
    "significance": "95% confidence intervals from a bootstrap over duplicate groups (2000 resamples); an improvement counts only if its CI excludes 0"
  }
}
```


---
# Amendment A1

Written (UTC): 2026-12-05T16:36:45+00:00

SHA-256 of the JSON block: 13fa8bf257ce4a3fcd2488aca5ca712c821a0631433484bc27d2105dee821c50

```json
{
  "amendment": "A1",
  "reason": "Visual inspection of Step 1 OOD1 (background-swapped val) showed donor-leaf ghosts left by inpainting and some recipient leaves partly erased by imperfect masks (about half of 18 inspected images). OOD1 therefore confounded background reliance with leakage of donor-leaf evidence. Discovered after Step 1; test.csv and external_test.csv have not been accessed.",
  "changes": {
    "OOD1_v2": "donor background = largest axis-aligned leaf-free square of a donor image (donor mask dilated by 6% of the image side to cover shadows; square side >= 28% of the image, else next donor; <= 0.5% leaf-like pixels inside the square), mirror-tiled at native 1:1 scale to full size (no rescaling of the cloth texture); NO inpainting. Recipient leaf pasted at its original position with its Lab mask dilated 2 px and feathered (sigma 1.5). Donor = different class, preferably different background cluster, val images only, rng seed 42.",
    "control_set": "OOD1-self: the recipient leaf pasted onto its OWN largest leaf-free square, mirror-tiled identically. Background effect = macro-F1(self) - macro-F1(swap), on the same images.",
    "recipient_QC": "only val images passing mask QC are used in OOD1 v2 and OOD1-self: leaf area 1-60%; solidity >= 0.75; colour contrast (Lab distance leaf vs border background) >= 15; missed leaf-like pixels outside the dilated mask <= 15% of the leaf area; mask touching <= 5% of the image border; own leaf-free square >= 28% of the side. Exclusions are reported.",
    "reruns": "Arms A/B/C re-trained at 256 px, seed 42, identical settings; checkpoints saved.",
    "decision_inputs": "B-A on OOD1 v2 (QC subset) replaces B-A on OOD1 v1; C-B on clean val from the re-trained runs; LOBO values carried over from Step 1 unchanged.",
    "unchanged": "all decision thresholds and rules; resolution decision (256 px); frequency result; LOBO protocol."
  }
}
```


---
# Amendment A2

Written (UTC): 2026-12-05T17:37:29+00:00

SHA-256 of the JSON block: bc3b555667c99e1af7f73a21303a31ab3c472616afc9c93f5a0aace935553710

```json
{
  "amendment": "A2",
  "reason": "Step 1b (A1) gave RETHINK: background swap costs ~31 macro-F1 for A and B, B (late mask pooling) does not help, only input-level isolation (C) is immune. Before designing an input-isolation architecture, test whether plain background-randomisation training removes the shortcut on backgrounds never seen in training.",
  "design": {
    "folds": "4, one per background cluster k. Training images = train.csv images with bg_cluster != k. Background pool for randomisation = leaf-free squares of those same training images only.",
    "arms": {
      "A": "plain training (Step 1 settings)",
      "C": "leaf crop on black (Step 1 settings)",
      "D": "A + background randomisation: each training image, with probability 0.5 and only if its mask passes QC, is pasted (Lab mask, 2 px dilation, sigma-1.5 feather) onto a mirror-tiled leaf-free square from a random other training image of a different background cluster (!= k), then the usual augmentation"
    },
    "training": "MobileNetV3-Large ImageNet-pretrained, 256 px, 10 epochs, AdamW lr 5e-4 wd 0.05, cosine, label smoothing 0.1, seed 42",
    "test_sets_per_fold": {
      "recipients": "val images with bg_cluster != k that pass mask QC and have a clean own leaf-free square (A1 criteria, free side >= 28%)",
      "clean": "recipients, original images",
      "control": "recipients on their own mirror-tiled leaf-free background",
      "unseen_swap": "recipients on a mirror-tiled leaf-free square from a val image of cluster k with a different class (rng seed 42+k)",
      "bright_swap": "recipients on a synthetic off-white textured surface (fold-independent; per-image rng seed 42 + recipient index): base RGB uniform in [220, 245] with a per-channel tint within +/-6, a linear illumination gradient of +/-12 at a random angle, Gaussian grain sigma 3-4; same composite (2 px dilation, sigma-1.5 feather)",
      "black_swap": "recipients on pure black RGB (0,0,0), same composite (fold-independent)",
      "bright_tight (DIAGNOSTIC ONLY, not in the decision)": "bright_swap surface, but the leaf mask is NOT dilated (sigma-1.0 feather only), so no ring of the original dark background is carried onto the bright surface; bright_tight - bright estimates how much of the bright-surface drop is due to that ring artifact"
    },
    "C_note": "C sees only the leaf crop, so its control, unseen-swap, bright and black scores all equal its clean score by construction."
  },
  "primary_quantities": "fold-mean macro-F1 (7 classes) on clean (K), unseen_swap, bright_swap, black_swap for each arm; U_worst(arm) = min(swap, bright, black) of the fold means; for C, U_C = its clean score",
  "decision_rules": {
    "AUGMENTATION_SUFFICIENT": "U_worst(D) >= U_C - 2.0 AND K_D >= K_A - 1.0  -> background randomisation alone removes the shortcut, including out-of-range luminance; an input-isolation architecture is not needed",
    "ISOLATION_JUSTIFIED": "U_C - U_worst(D) >= 2.0  -> proceed to LeafFocusNet v2 (input-level leaf isolation)",
    "otherwise": "INCONCLUSIVE (e.g. D robust but costs > 1.0 clean macro-F1) -> report and discuss before designing",
    "also_reported": "U_C - swap_D, U_C - bright_D, U_C - black_D (which shift breaks D); swap_D - swap_A (augmentation gain); background effects ctrl - swap, ctrl - bright, ctrl - black per arm",
    "seeds": "if any margin is within 1.0 of its threshold, rerun the involved arms with seeds 43 and 44 and decide on the mean"
  },
  "sealed": [
    "test.csv",
    "external_test.csv"
  ]
}
```


---
# Amendment A3

Written (UTC): 2026-12-05T19:27:41+00:00

SHA-256 of the JSON block: 793de37dbb5a464098643215f0c1e2a642591170e68f8d50bf9d020180c456ad

```json
{
  "amendment": "A3",
  "part_1_seed_flags": "Step 1c flagged two margins within 1.0 of their thresholds (U_C - swap_D = 2.48 vs 2.0; K_D - K_A = -0.07 vs -1.0). Neither can change the A2 verdict: the verdict uses U_worst(D) = black_D = 61.84, which is 34.6 below U_C; the K margin only matters for AUGMENTATION_SUFFICIENT, which already fails on bright (7.63) and black (34.6). Extra seeds were therefore not run for Step 1c; multi-seed estimates for arms A, C and D will come from the Notebook 2 multi-seed phase.",
  "part_2_notebook2_protocol": {
    "phase_1": "single-seed screening (seed 42) of 12 models; used to see the landscape and choose finalists, NOT to declare winners (differences < ~1 macro-F1 are not interpreted)",
    "phase_2_commitment": "every model that appears in the paper's main comparison table, including LeafFocusNet, is re-run with seeds 42, 43, 44 before final reporting",
    "models": [
      "A_mnv3L (plain)",
      "B_mnv3L_maskpool (prior art, mask-guided pooling)",
      "C_mnv3L_labcrop (Lab-mask leaf crop)",
      "D_mnv3L_bgrand (background randomisation, p=0.5, backgrounds from other clusters)",
      "mnv3S",
      "effb0",
      "ghostnet_100",
      "shufflenetv2_x1_0",
      "mobilevit_xs",
      "tea_effb0_eca (Lien & Lai 2025 re-implementation)",
      "resnet50",
      "convnext_tiny"
    ],
    "recipe_all_models": "ImageNet-pretrained, 256 px, 10 epochs, AdamW lr 5e-4 wd 0.05, batch 64, cosine with 1 warm-up epoch, label smoothing 0.1, dihedral + mild colour jitter, last epoch evaluated (no model selection). Deviation noted: Lien & Lai trained 100 epochs with Adam lr 1e-3 batch 16; the common recipe is used for fairness.",
    "evaluation_sets": "val only: clean_all (1951), clean_qc / control / swap2 (Step 1b OOD1 v2 recipients, 1743), bright and black (same recipients, A2 recipe, per-image seed 42 + recipient index); arm C always sees its leaf crop",
    "metrics": "macro-F1 (7 classes) with 95% CI from 2000 bootstrap resamples of duplicate groups; background effects control - swap2/bright/black; worst-case = min(swap2, bright, black); parameters; FLOPs at 1x3x256x256; CPU latency (batch 1, 4 threads, median of 50 runs); for C, the Lab-mask + crop pre-processing time is reported separately",
    "sealed": [
      "test.csv",
      "external_test.csv"
    ]
  }
}
```


---
# Amendment A4

Written (UTC): 2026-12-06T02:28:05+00:00

SHA-256 of the JSON block: e529ad20f025a11cfd5078869632d3c08f4871f8eec5b8aa3a4f7eb753faf97e

```json
{
  "amendment": "A4",
  "context": "Notebook 2 (seed 42): clean macro-F1 95.6-98.2 for all 12 models (CIs overlap); every non-isolating model loses 11-40 points on swap; C worst case 96.84 at 47.4 ms total CPU (incl. 15.1 ms Lab mask); MobileNetV3-S clean 96.95, worst case 36.79, 13.7 ms; tea model final training loss 0.535 (not converged under the common recipe).",
  "LeafFocusNet_design_v2": "locator = MobileNetV3-Small features[0:9] (ImageNet) + 2-level decoder with skips, input 128x128 thumbnail, output leaf logits at 32x32; isolation = threshold 0.5, largest component, bounding box + 5% margin, crop from the 384-px image, multiply by the upsampled soft mask (background -> black), pad square, resize 256; classifier = MobileNetV3-Small (ImageNet). Crops are taken from the 384-px cache in Part 1 (Arm C crops from the original resolution; a crop-source ablation follows in Part 2).",
  "hypothesis_thresholds (fixed now)": {
    "H3": "LeafFocusNet clean_all macro-F1 >= 95.95 (MobileNetV3-S 96.95 - 1.0) AND worst-case (min of swap2, bright, black) >= its own clean_all - 2.0",
    "H4": "on val images whose Lab mask fails QC (A1 criteria), LeafFocusNet macro-F1 >= C-Small + 2.0 (primary, same classifier size) and reported vs C",
    "H5": "LeafFocusNet parameters <= 2.0 M AND total CPU latency (batch 1, 4 threads, incl. all pre-processing) < C total (47.4 ms in Notebook 2, re-measured here with the same code) AND worst-case >= C worst-case - 1.0",
    "testing": "H3-H5 are tested formally on the 3-seed runs (seeds 42-44) of the final budget; Part 1 values are reported as a pilot"
  },
  "epoch_budget_rule": "train the locator and the classifier twice (10-epoch and 30-epoch cosine schedules, seed 42). Use 30 epochs for a component if its final training loss with 30 epochs is lower than with 10 epochs by more than 0.02; otherwise 10. If LeafFocusNet's budget exceeds 10, every model in the main 3-seed table is trained with the same budget.",
  "locator_quality_gate": "mean IoU between the locator mask (thresholded, 32x32 upsampled to 384) and the Lab mask on val images that pass mask QC: clean >= 0.85, bright >= 0.80, black >= 0.80. If not met, ONE pre-specified fallback: background-randomisation probability 0.8 -> 0.95 and locator epochs x2, documented; if still not met, report and discuss before Part 2.",
  "tea_model_sensitivity": "Lien & Lai recipe: 100 epochs, Adam lr 1e-3, batch 16, cross-entropy (no label smoothing), ReduceLROnPlateau (patience 15, factor 0.5) monitored on TRAINING loss (deviation: the paper monitors validation loss; training loss is used so that validation data are not used for scheduling); same augmentation as all models. The main table reports this faithful-recipe result; the common-recipe result goes to the supplement.",
  "C_Small": "MobileNetV3-Small on Lab-mask crops (Arm C inputs), common recipe, seed 42.",
  "sealed": [
    "test.csv",
    "external_test.csv"
  ]
}
```


---
# Amendment A5

Written (UTC): 2026-12-06T16:25:20+00:00

SHA-256 of the JSON block: 1fb1ef1c15666e7a3fde2ae747cb33b0a694c46086c4ee74227604debb857a81

```json
{
  "amendment": "A5",
  "pilot_outcome (Notebook 3a, seed 42)": "LeafFocusNet (locator 30 ep, classifier 30 ep): clean_all 97.46, swap2 96.57, bright 87.95, black 96.84, failed-mask 97.83 (C-Small 94.17), 1.743 M params, 25.6 ms CPU (C 49.0 ms in the same session). Locator gate passed (IoU 0.906 / 0.927 / 0.925). Pilot checks failed: H3 worst-case >= clean - 2 and H5 worst-case >= C - 1 (both due to bright).",
  "diagnostic (Notebook 3b, rules written before results)": "no test-time variant closed >= 50% of the black-bright gap (verdict 'none'); hard or shrunk masks lowered all sets by 7-15 points; removing the cloth outline (bright_tight) lowered bright further (83.34). Mean luminance of the background glow passed through the soft mask edge rose with the error: black 13.8 -> 96.84, clean 23.1 -> 97.46, bright 48.4 -> 87.96, bright_tight 56.7 -> 83.34. Interpretation: the classifier is sensitive to the colour of the edge glow it was trained on (dark cloth only).",
  "fix (single, fixed now)": "retrain the LeafFocusNet classifier (MobileNetV3-Small, ImageNet, common recipe, 30 epochs, seed 42) on locator crops of background-randomised training images: for QC-passing training images, with p = 0.8 the background is replaced exactly as in locator training (40% real leaf-free tile from another cluster, 20% synthetic bright, 15% black, 25% random colour/gradient surface); the locator (Notebook 3a, locator_e30) is applied on the fly at full resolution and the isolation operator is unchanged (soft mask). Inference pipeline unchanged.",
  "fallback (applied once, only if the fixed model's worst-case < its clean_all - 2.0)": "locator with one more decoder level (skip from MobileNetV3-Small features[0], output 64x64 at 128 input), trained 30 epochs with the same recipe; must pass the A4 IoU gate; classifier retrained with the same fix on its crops; evaluated once. If still failing, H3/H5 worst-case parts are reported as not met at the pilot stage and the issue is discussed before Part 2.",
  "data_use_disclosure": "the bright validation set has now informed a design decision; it is reported as a development stress test, not an untouched robustness result. The external set (528 white-paper + 200 black-background images) remains the untouched test of background robustness in Notebook 4.",
  "unchanged": "H3-H5 thresholds (A4), epoch budget 30/30 (A4 rule), 3-seed formal tests in Part 2; test/external sealed"
}
```


---
# Amendment A6

Written (UTC): 2026-12-06T17:54:09+00:00

SHA-256 of the JSON block: 84a5efe50bdbfe854cd1ea3c1d0ff5bd0f02b0ac07dda8a5f8da676e2cef0cab

```json
{
  "amendment": "A6",
  "final_LeafFocusNet_design (locked)": "locator = Notebook 3a locator (MobileNetV3-Small features[0:9] + 2-level decoder, 128-px thumbnail, 32x32 output, trained 30 epochs with background randomisation p = 0.8); isolation = threshold 0.5, largest component, box + 5% margin, crop from the 384-px image x full-resolution soft mask, black square pad, 256 px; classifier = MobileNetV3-Small trained 30 epochs (common recipe) on locator crops of background-randomised images (A5). 1.743 M params.",
  "scope_change (replaces the A3 commitment of 3 seeds for the whole main table)": {
    "3 seeds (42, 43, 44)": [
      "LeafFocusNet (locked design)",
      "C (MobileNetV3-L on Lab crops, 30 epochs)",
      "Lien & Lai tea model (own recipe, 100 epochs, A4)",
      "the ablations Ab0-Ab5 below",
      "C-Small (30 epochs) - retained ONLY as the H4 comparator fixed in A4, so H4 is not changed after the pilot result"
    ],
    "screening table (1 seed, 10 epochs, labelled as such)": [
      "A",
      "B",
      "D",
      "MobileNetV3-S",
      "EfficientNet-B0",
      "GhostNet",
      "ShuffleNetV2",
      "MobileViT-XS",
      "tea model (common recipe)",
      "ResNet-50",
      "ConvNeXt-T"
    ],
    "epoch budget": "the A4 rule (same budget as LeafFocusNet = 30 epochs) applies to every 3-seed model; screening models keep 10 epochs and are never compared to LeafFocusNet as if trained equally"
  },
  "ablations (defined now; seed 42 in Part 2a, seeds 43-44 in Part 2b)": {
    "Ab0": "MobileNetV3-S on the whole image, no locator, no background randomisation, 30 epochs",
    "Ab1": "MobileNetV3-S on the whole image, background randomisation p = 0.8 (same randomiser), 30 epochs",
    "Ab2": "locator box crop (+5% margin) WITHOUT multiplying by the mask; classifier with background randomisation",
    "Ab3": "locator trained without background randomisation (p = 0), 30 epochs; classifier with background randomisation",
    "Ab4": "classifier without background randomisation (= Notebook 3a pilot classifier)",
    "Ab5": "full design but the crop is taken from a 1024-px source (original image padded square and resized to 1024, i.e. the 384-px cache geometry x 8/3); training randomisation at 1024 px with dilation/feather scaled by 8/3; synthetic bright, black and bright_tight rebuilt at 1024 px (same seeds); control/swap2 exist only at 384 px and are not reported for Ab5"
  },
  "formal tests (Part 2b, 3 seeds)": {
    "H3": "mean over seeds: clean_all >= 95.95 AND worst-case >= mean clean_all - 2.0",
    "H4": "paired test on the failed-Lab-mask validation subset (n = 136): per image, predictions of the 3 seeds pooled; difference in macro-F1 LeafFocusNet - C-Small with a 95% group-bootstrap CI (2,000 resamples of duplicate groups). Supported if difference >= 2.0 AND CI lower bound > 0; inconclusive if difference > 0 but the CI includes 0; otherwise not supported. Pilot (seed 42): +1.75.",
    "H5": "params <= 2.0 M; CPU latency < C measured in the same session; mean worst-case >= mean C worst-case - 1.0",
    "reporting": "mean +/- SD over seeds and per-seed values; bright and bright_tight labelled as development stress tests (A5)"
  },
  "unchanged": "thresholds of A4; external and test sets sealed until Notebook 4"
}
```


---
# Amendment A7

Written (UTC): 2026-12-07T05:39:53+00:00

SHA-256 of the JSON block: a3d108aa7ac96f801676fe7e7cf5f78304fb9cfaedadae4e34bf8cb81cb1fca8

```json
{
  "amendment": "A7",
  "flaw (identified after the Part 2a ablations)": "since Notebook 3a the training background randomiser (locator; LeafFocusNet classifier since 3c; ablations Ab1-Ab5) included synthetic bright, black and random-colour surfaces produced by the same code that builds the bright, black and bright_tight evaluation sets; swap tiles also come from the same background clusters as training tiles. For randomised models these sets therefore measure robustness to SEEN surface families, not unseen ones. Arm D (Step 1c, Notebook 2) used real cloth tiles only and is not affected.",
  "observation that prompted A7 (Part 2a, seed 42)": "Ab1 (MobileNetV3-S, whole image, background randomisation, no locator) vs LeafFocusNet: clean 97.10 vs 96.88, worst-case 96.34 vs 96.90, failed-mask 97.15 vs 95.92, bright_tight 84.06 vs 93.69, CPU 15.0 vs 22.9 ms.",
  "held-out surfaces (never used by any training randomiser)": {
    "HS1_dtd": "Describable Textures Dataset photographs, all categories except 'veined' (leaf-like); one texture per test image (seeded), centre-square crop resized to the canvas; standard composite (2-px dilation, sigma-1.5 feather at 384 px)",
    "HS2_dtd_tight": "same textures, composite from a 2-px shrunk mask (no original-cloth outline)",
    "HS3_stripes": "two random colours, period 8-48 px and random angle (384-px scale)",
    "HS4_checker": "two random colours, cell 8-40 px, random offset",
    "HS5_noise": "sum of three Gaussian-blurred random RGB noise octaves (sigma 2, 8, 32 px at 384-px scale), random mean colour, standard deviation 30-60",
    "construction": "quality-controlled validation recipients of the swap set (n = 1,743); composites built at 1024 px from the 1024-px cache and downsampled to 384 px for 384-px models (identical content for all models)",
    "summary_metrics": "unseen_worst = min(HS1..HS5) macro-F1; unseen_mean = mean(HS1..HS5)"
  },
  "C and C-Small on held-out surfaces": "Lab mask recomputed on the test image (realistic deployment), crop from the 1024-px composite (stand-in for the original resolution) -> 384 -> 256; whole image if the mask area is outside 0.003-0.90 (Step 1 rule). Earlier sets used the clean-image crop (privileged); both conventions are labelled.",
  "H9 (new key hypothesis)": "LeafFocusNet beats Ab1 on surfaces never seen in training: (a) unseen_worst(LFN) >= unseen_worst(Ab1) + 2.0 macro-F1, tested on the mean of seeds 42-44 (Part 2b), with a paired group-bootstrap CI on seed 42 reported here as a pilot; (b) on the external white-paper subgroup (Notebook 4), LFN macro-F1 >= Ab1 + 2.0.",
  "framing rule (fixed now)": "if H9(a) holds on the 3-seed means, the paper's claim is 'background randomisation handles seen surfaces; learned isolation adds robustness to unseen surfaces'. If not, the paper is framed as a benchmark-and-diagnosis study in which broad background randomisation is the key ingredient and LeafFocusNet one robust option; Notebook 4 decides the final wording via H9(b).",
  "scope additions": "Ab1 joins the 3-seed set (A6) and the Notebook 4 evaluation as a main comparator; D (real-tile randomisation) is evaluated here from its Notebook 2 checkpoint.",
  "H3/H5": "original definitions kept as pre-registered; additionally reported with unseen_worst in place of the seen worst-case, labelled as secondary",
  "unchanged": "test and external sets sealed until Notebook 4"
}
```


---
# Amendment A8

Written (UTC): 2026-12-07T14:01:10+00:00

SHA-256 of the JSON block: 70514643184f5e72dd3cd04a94b292b31ba86f0988af8ecf0cf67817a6ef5c0f

```json
{
  "amendment": "A8",
  "framing (Option A)": "following the A7 framing rule after the seed-42 held-out-surface pilot (LeafFocusNet - MobileNetV3-S + BroadRand on the unseen worst case: -7.85, 95% CI -12.62 to -1.38) and the locator diagnostic (held-out mask IoU 0.21-0.39 vs 0.91-0.93 on seen surfaces), the study is a benchmark-and-diagnosis study; LeafFocusNet is reported as a tested design.",
  "model names (code in file names -> name in tables)": {
    "Full / LFN": "LeafFocusNet",
    "Ab0": "MobileNetV3-S",
    "Ab1": "MobileNetV3-S + BroadRand",
    "Ab2": "LeafFocusNet (box crop, no mask)",
    "Ab3": "LeafFocusNet (locator without randomisation)",
    "Ab4": "LeafFocusNet (classifier without randomisation)",
    "Ab5": "LeafFocusNet (1024-px crops)",
    "A": "MobileNetV3-L",
    "B": "MobileNetV3-L + mask-guided pooling",
    "C": "LabCrop + MobileNetV3-L",
    "C-Small / Cs": "LabCrop + MobileNetV3-S",
    "D": "MobileNetV3-L + ClothRand",
    "tea": "m-EfficientNetB0-ECA (Lien & Lai)"
  },
  "3-seed scope (replaces A6/A7 scope)": {
    "seeds": [
      42,
      43,
      44
    ],
    "models": [
      "LeafFocusNet (locator and classifier retrained per seed)",
      "MobileNetV3-S + BroadRand",
      "LabCrop + MobileNetV3-L (30 epochs, all three seeds newly trained)",
      "LabCrop + MobileNetV3-S (30 epochs, all three seeds newly trained; H4 comparator)",
      "m-EfficientNetB0-ECA (Lien & Lai), own 100-epoch recipe"
    ],
    "single seed (42), labelled as such": [
      "MobileNetV3-S (Ab0)",
      "LeafFocusNet (box crop, no mask) (Ab2)",
      "LeafFocusNet (locator without randomisation) (Ab3)",
      "LeafFocusNet (classifier without randomisation) (Ab4)",
      "LeafFocusNet (1024-px crops) (Ab5)"
    ],
    "dropped from the 3-seed set": "MobileNetV3-L + ClothRand (D): seed-42, 10-epoch result kept in the screening table",
    "notebooks": "Part 2b-1: seed 42 completion (LabCrop models) + seed 43; Part 2b-2: seed 44, aggregation, formal tests, Grad-CAM"
  },
  "formal tests (Part 2b-2)": {
    "H3": "3-seed means: clean_all >= 95.95 and seen worst-case >= clean_all - 2.0; secondary: unseen worst-case",
    "H4": "as A6: LeafFocusNet - LabCrop + MobileNetV3-S on the failed-mask subset, predictions of 3 seeds pooled, paired group bootstrap (2,000); supported if difference >= 2.0 and CI above 0",
    "H5": "params <= 2.0 M; CPU latency below LabCrop + MobileNetV3-L measured in the same session; 3-seed mean seen worst-case >= LabCrop + MobileNetV3-L - 1.0; secondary: unseen worst-case",
    "H6": "Grad-CAM share inside the Lab leaf mask, seed-42 checkpoints: LeafFocusNet vs MobileNetV3-L (A), MobileNetV3-L + ClothRand (D) and MobileNetV3-S + BroadRand; QC-passing validation recipients (n = 1,743), clean images; supported if LeafFocusNet's share is higher than A and D with paired CIs above 0. LeafFocusNet's crop-level map is projected back to 384 x 384 image coordinates (zero outside the predicted box); this favours isolation by construction and is reported.",
    "H9a": "difference of 3-seed means in unseen worst-case, LeafFocusNet - MobileNetV3-S + BroadRand >= 2.0, with a pooled paired group-bootstrap CI",
    "sensitivity": "every 3-seed mean is also reported for seeds 43-44 only (seed 42 informed design decisions)"
  },
  "H9b (fixed before Notebook 4)": "paired group-bootstrap difference in macro-F1, LeafFocusNet - MobileNetV3-S + BroadRand, on the external white-paper subgroup (4 shared classes), seed-42 checkpoints of both and, if all seeds exist, predictions of the 3 seeds pooled; supported if difference >= 2.0 and CI above 0; reported as 'worse' if CI below 0; otherwise inconclusive.",
  "technical safeguards": {
    "1_checkpoints": "LabCrop models at 30 epochs use checkpoint names with an _ep30 tag (e.g. C_ep30_seed42.pt), so the 10-epoch checkpoints (armC_256_seed42.pt, C_small.pt) can never be re-loaded as 30-epoch runs",
    "2_bootstrap": "two-sided CI flag: ci_excludes_0 = (lo > 0) or (hi < 0), with direction above_0 / below_0 / includes_0; both the raw point difference and the bootstrap mean difference are reported, including for worst-case (min) metrics",
    "3_gradcam": "LeafFocusNet's crop-level Grad-CAM is projected into 384 x 384 image coordinates (zero outside the box) before measuring the share inside the Lab leaf mask; MobileNetV3-S + BroadRand is included next to A and D",
    "4_sealed": "test.csv and external_test.csv are not read or evaluated in Parts 2b-1 and 2b-2"
  },
  "conventions": "seen sets: LabCrop models use the clean-image crop (Notebook 2 convention, privileged); held-out surfaces: Lab mask recomputed on each test image (A7, realistic)"
}
```


---
# Amendment A9

Written (UTC): 2026-12-08T04:47:55+00:00

SHA-256 of the JSON block: 6f376b27659f6da8d98c33e86341b7cf7320e43a1637252c6ae041066288a13b

```json
{
  "amendment": "A9",
  "one_time_opening": "test.csv and external_test.csv are opened for the first and only time in this notebook. All models, checkpoints, pre-processing and scoring rules below are fixed now; nothing is changed after results are seen. A re-run is allowed only for a technical failure, and is documented.",
  "models evaluated": {
    "3 seeds (42, 43, 44)": [
      "LeafFocusNet",
      "MobileNetV3-S + BroadRand",
      "LabCrop + MobileNetV3-L",
      "LabCrop + MobileNetV3-S",
      "m-EfficientNetB0-ECA (Lien & Lai)"
    ],
    "seed 42 only": [
      "MobileNetV3-L (A, 10 epochs; comparator of H7)"
    ]
  },
  "pre-processing of test and external images": "Step 1 pipeline on the original photos: square pad -> 384 px; Lab mask on the 512-px version (whole image if area outside 0.003-0.90); LabCrop = crop (+5% margin) from the original resolution, background set to black, 384 px. LeafFocusNet: locator on the 128-px thumbnail of the 384-px image. Others: 384 -> 256 px.",
  "in-domain test": "group-aware test split (n = 1,926; 7 classes). Macro-F1 per seed, mean +/- SD, and a 95% group-bootstrap CI with the three seeds' predictions pooled; per-class recall.",
  "external scoring": {
    "primary": "4 shared classes (algal spot, brown blight, gray blight, healthy); prediction = argmax over the 4 shared-class logits; macro-F1 over the 4 classes",
    "secondary": "unrestricted 7-class argmax; predictions of non-shared classes count as errors",
    "subgroups": "white_paper_jpg (n = 528) and background_removed_png (n = 200), as defined in the split notebook"
  },
  "H9b (as A8)": "LeafFocusNet - MobileNetV3-S + BroadRand, primary external scoring, white-paper subgroup, three seeds pooled, paired group bootstrap (2,000): supported if difference >= 2.0 and CI above 0; 'worse' if CI below 0; otherwise inconclusive.",
  "H7 (exploratory, directional)": "advantage = macro-F1(LeafFocusNet) - macro-F1(MobileNetV3-L), seed 42 for both (primary) and LeafFocusNet seeds pooled (secondary), computed overall and per subgroup with paired group-bootstrap CIs. Falsified if the advantage is not larger than overall in either subgroup. Note recorded now: because the two subgroups partition the external set, the overall advantage lies roughly between the subgroup advantages, so at least one subgroup usually exceeds it; H7 is therefore weak and reported descriptively.",
  "H8 (design fixed now)": {
    "random split": "all 13,081 primary images (train + val + test), image-level, stratified by class only, 70/15/15, split seed 2026; duplicate groups are ignored (the common practice being tested)",
    "model and recipe": "MobileNetV3-S + BroadRand, identical recipe (30 epochs, AdamW 5e-4, wd 0.05, cosine, label smoothing 0.1, background randomisation p = 0.8 with tiles from the random training part only), seeds 42, 43, 44; the random validation part is not used (no tuning)",
    "comparison": "inflation = mean macro-F1 of the random-split models on the random test part minus mean macro-F1 of the group-split MobileNetV3-S + BroadRand models (Part 2b) on the group test split",
    "test": "unpaired bootstrap (2,000): duplicate groups resampled within each test set, predictions of the three seeds pooled; supported if the mean inflation > 0 and the 95% CI lies above 0",
    "mechanism (descriptive)": "share of random-test images whose duplicate group also appears in the random training part, and macro-F1 on those images versus the rest",
    "note": "the random-split models are trained partly on group-test images; they are used only for H8 and never evaluated on the group test split"
  }
}
```
