# Randomise or isolate? Background robustness and cross-dataset failure in lightweight tea leaf disease recognition

Code, data split, results and time-stamped analysis plan for the paper of the same title (manuscript in preparation,
not yet submitted).

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25115456.svg)](https://doi.org/10.5281/zenodo.25115456)

**Archived release (v1.0.0, 12 December 2026):** https://doi.org/10.5281/zenodo.25115456. This release predates the
correction of the external-set results and notebooks 19–23. Use the files in this repository for those results.

**Trained model weights:** not included; they can be retrained with these notebooks, settings and seeds, and are
available from the corresponding author on reasonable request.

## What this study does

Lightweight tea leaf disease classifiers report 96–98% accuracy, but on random splits of one dataset. We built a
leak-free, group-aware benchmark from TeaLeafDiseaseBD, tested background interventions under controlled conditions,
and evaluated on a sealed test set and an independent external dataset. The decision rules were recorded in a time-stamped
analysis plan before the runs they governed (original plan + amendments A1–A9). Notebooks 18–23 are post hoc.

## Correction to the external-set results (January 2027)

Notebook 17 stored the external images without their file extension, so 147 pairs of `.jpg` and `.png` files with the same
name shared one stored image, and 147 of the 728 external rows were scored on the wrong image. All external-set results in
`results/tables/stage6/` and `results/tables/stage7/`, in the figures made from them and in release v1.0.0 are **superseded**. They are kept for
the record. Validation, held-out-surface and in-domain test results are not affected.

Notebook 20 rescored the same saved models without retraining. It also found that the LabCrop mask had been computed after
black padding, so that it covered the whole photograph for 526 of the 528 white-paper images. External macro-F1 (%, four
shared classes, mean ± SD over three seeds):

| Model | Superseded (stage 6) | Corrected (notebook 20) |
| --- | --- | --- |
| LabCrop + MobileNetV3-L | 43.04 ± 2.59 | 43.06 ± 3.47 as run; 44.22 ± 0.43 with the mask computed before padding |
| LabCrop + MobileNetV3-S | 39.86 ± 2.89 | 39.93 ± 2.80 as run; 42.79 ± 2.99 with the mask computed before padding |
| LeafFocusNet | 40.92 ± 4.51 | 38.67 ± 3.82 |
| MobileNetV3-S + BroadRand | 30.41 ± 2.30 | 30.06 ± 2.46 |
| m-EfficientNetB0-ECA | 31.10 ± 2.86 | 28.59 ± 2.71 |

The corrected tables are in `results/tables/posthoc_scale_check/`.

## Repository layout

```
notebooks/        24 Kaggle notebooks (00–23), numbered in the order they were run
data/             leak-free split, label map, list of excluded images, dataset links (no images)
analysis/         scripts that recompute the article's intervals and corrected external analysis from the tables
results/tables/   CSV/JSON tables produced by the notebooks, by stage; posthoc_*/ belong to notebooks 19–23
results/figures/  paper/: figures of release v1.0.0 (to be updated with the final manuscript);
                  notebooks/: figures saved by the notebooks
results/logs/     Kaggle run logs, where available
preregistration/  the time-stamped analysis plan: preregistration.md (original + A1–A9), hash manifest, verification
                  script, timeline with Kaggle version dates, diagnostic rules files, proposal versions 1–8
```

## Data

The image files are **not** redistributed here. Download them from the original sources (both tea datasets are CC BY 4.0):

| Dataset | Role | Source |
| --- | --- | --- |
| TeaLeafDiseaseBD, V3 | Primary (train / validation / test) | https://doi.org/10.17632/jcvxm4gh7d.3 |
| Real-Life Dataset of Tea Plant Leaf Disease Classification, V2 | External test only | https://doi.org/10.17632/rrff4vb35m.2 |
| Describable Textures Dataset (DTD) | Held-out surfaces HS1–HS2 (stage 4 onwards) | https://www.robots.ox.ac.uk/~vgg/data/dtd/ |

`data/split.csv` assigns every image (by file name and class folder) to a duplicate group and a set
(train / val / test / external). See `data/DATA.md`.

Some figures and notebook outputs show example photographs from the two tea datasets, in part changed by us (cropped, masked
or placed on another background, including DTD textures). Credit for the photographs belongs to the dataset authors.

## How to reproduce

The notebooks were run on Kaggle with one GPU. Each notebook reads the outputs of earlier ones as Kaggle inputs.

| # | Notebook | Stage | Governing entry | Main outputs |
| --- | --- | --- | --- | --- |
| 00 | `00_eda_part1` | Data | – | file index, exact duplicates |
| 01 | `01_eda_part2` | Data | – | clean index, leaf masks, background clusters |
| 02 | `02_eda_part2b_duplicate_groups` | Data | – | duplicate groups (SSCD + DINOv2) |
| 03 | `03_split` | Data | – | `data/split.csv` |
| 04 | `04_stage1_upper_bound` | 1 | Original | resolution, frequency, LOBO |
| 05 | `05_stage1_background_swap_A1` | 1 | A1 | background-swap test |
| 06 | `06_stage1_clothrand_A2` | 1 | A2 | ClothRand on held-out backgrounds |
| 07 | `07_stage2_screening_A3` | 2 | A3 | 12-model screening |
| 08 | `08_stage3_pilot_A4` | 3 | A4 | LeafFocusNet pilot, own-recipe tea model |
| 09 | `09_stage3_bright_diagnostic` | 3 | rules file | bright-surface diagnostic |
| 10 | `10_stage3_fix_A5` | 3 | A5 | classifier on randomised crops |
| 11 | `11_stage3_ablations_A6` | 3 | A6 | ablations Ab0–Ab5 |
| 12 | `12_stage4_heldout_surfaces_A7` | 4 | A7 | held-out surfaces HS1–HS5 |
| 13 | `13_stage4_locator_iou` | 4 | rules file | locator mask quality |
| 14 | `14_stage5_seeds_42_43_A8` | 5 | A8 | three-seed runs (part 1) |
| 15 | `15_stage5_seed44_tests_gradcam` | 5 | A8 | seed 44, formal tests, latency, Grad-CAM |
| 16 | `16_stage5_gradcam_figures` | 5 | A8 | Grad-CAM figures |
| 17 | `17_stage6_final_evaluation_A9` | 6 | A9 | sealed test, external set, random split |
| 18 | `18_stage7_posthoc` | 7 | post hoc | exploratory analysis of the external failure (external values superseded) |
| 19 | `19_posthoc_dinov2_linear_probe` | – | post hoc | DINOv2 linear-probe baseline; check of the image mix-up |
| 20 | `20_posthoc_scale_check` | – | post hoc | corrected external results; effect of cropping, masking and RandomResizedCrop |
| 21 | `21_posthoc_clothrand_3seeds` | – | post hoc | MobileNetV3-L + ClothRand with three seeds |
| 22 | `22_posthoc_oracle_sam_isolation` | – | post hoc | reference and SAM masks on unseen surfaces; LabCrop with matched masks |
| 23 | `23_posthoc_sam_external` | – | post hoc | SAM masks on the external set |

Notebooks 19–23 were designed after the results of notebooks 00–18 were known. They are exploratory and are not covered by
the analysis plan. Each wrote its own time-stamped plan before computing results (`posthoc_plan_*` or `posthoc_record_*` in
its table folder).

To recompute the article's intervals and the corrected external analysis, run from the repository root:

```
python analysis/article_intervals.py
python analysis/external_corrected_analysis.py
```

Python packages: see `requirements.txt` (versions as on Kaggle at run time).

## Time-stamped analysis plan

`preregistration/preregistration.md` is the record exactly as the notebooks wrote it. Check that no entry has been edited:

```
python preregistration/verify_hashes.py preregistration/preregistration.md
```

The record was kept by the authors during the study and deposited here after stages 1–7 were completed. It was not lodged with
an external registry beforehand, so we do not describe the study as pre-registered. The folder keeps its original name. See
`preregistration/README.md` for what it does and does not show.

## Citation

See `CITATION.cff`. Please also cite both datasets.

## Licence

Code: MIT (see `LICENSE`). Tables, figures and documentation: CC BY 4.0. Third-party photographs and textures shown in
figures remain under the terms of their sources.
