# Randomise or isolate? Background robustness and cross-dataset failure in lightweight tea leaf disease recognition

Code, data split, results and pre-registration record for the paper of the same title
(submitted to *Smart Agricultural Technology*).

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25115456.svg)](https://doi.org/10.5281/zenodo.25115456)

**Archived release (v1.0.0, as submitted):** https://doi.org/10.5281/zenodo.25115456
**Trained model weights:** not included; they can be retrained with these notebooks, settings and seeds, and are
available from the corresponding author on reasonable request.

## What this study does

Lightweight tea leaf disease classifiers report 96–98% accuracy, but on random splits of one dataset. We built a
leak-free, group-aware benchmark from TeaLeafDiseaseBD, tested background interventions under controlled conditions,
and evaluated once on a sealed test set and an independent external dataset. Every design decision was recorded in a
timestamped pre-registration file before the runs it governed (original plan + amendments A1–A9).

## Repository layout

```
notebooks/        19 Kaggle notebooks, numbered in the order they were run (stage and amendment in the name)
data/             leak-free split, label map, list of excluded images, dataset links (no images)
results/tables/   every CSV/JSON table produced by the notebooks, by stage
results/figures/  paper/: Figures 1–7 of the paper; notebooks/: figures saved by each notebook
results/logs/     Kaggle run logs, named like their notebooks
preregistration/  preregistration.md (original + A1–A9), hash manifest, verification script, timeline with Kaggle
                  version links, diagnostic rules files, proposal versions 1–8
```

## Data

The images are **not** redistributed here. Download them from the original sources (both CC BY 4.0):

| Dataset | Role | Source |
| --- | --- | --- |
| TeaLeafDiseaseBD, V3 | Primary (train / validation / test) | https://doi.org/10.17632/jcvxm4gh7d.3 |
| Real-Life Dataset of Tea Plant Leaf Disease Classification, V2 | External test only | https://doi.org/10.17632/rrff4vb35m.2 |
| Describable Textures Dataset (DTD) | Held-out surfaces HS1–HS2 (stage 4 onwards) | https://www.robots.ox.ac.uk/~vgg/data/dtd/ |

`data/split.csv` assigns every image (by file name and class folder) to a duplicate group and a set
(train / val / test / external). See `data/DATA.md`.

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
| 18 | `18_stage7_posthoc` | 7 | not pre-registered | exploratory analysis of the external failure |

Python packages: see `requirements.txt` (versions as on Kaggle at run time).

## Pre-registration

`preregistration/` holds the record exactly as the notebooks wrote it. Check that no entry has been edited:

```
python preregistration/verify_hashes.py preregistration/preregistration.md
```

The record was kept by the authors during the study and deposited here after it was completed; see
`preregistration/README.md` for what it does and does not show.

## Citation

See `CITATION.cff`. Please also cite both datasets.

## Licence

Code: MIT (see `LICENSE`). Tables, figures and documentation: CC BY 4.0.
