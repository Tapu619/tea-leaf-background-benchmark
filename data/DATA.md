# Data files

No images are stored here. Download the datasets from their sources (see the main README) and place them as Kaggle
inputs, or point the notebooks to local folders.

| File | Content |
| --- | --- |
| `split.csv` | All 13,081 primary and 728 external images used: file name, dataset, original class folder, label, set (train / val / test / external), cross-validation fold, duplicate group ID and size, background cluster, external subgroup, file format, MD5 hash |
| `train.csv`, `val.csv`, `test.csv`, `external_test.csv` | The same rows, one file per set |
| `label_maps.json` | Class names and integer labels |
| `split_settings.txt` | Grouping rule, split ratios, seed search and chosen seed |
| `excluded_images.csv` | The 53 files removed during cleaning and the reason for each (4 primary, 49 external) |

## Counts

| | Images | Duplicate groups |
| --- | --- | --- |
| Primary, downloaded | 13,085 | |
| Primary, after cleaning | 13,081 | 6,512 |
| Train / validation / test | 9,204 / 1,951 / 1,926 | 4,538 / 960 / 1,014 |
| External, downloaded (5 classes) | 967 | |
| External, used (4 shared classes) | 728 (528 white paper, 200 background removed) | 547 |

Images are matched by `filename` within their original class folder (`class_raw`). The Kaggle input paths used during
the study have been removed.

## Attribution

- TeaLeafDiseaseBD (V3), Mendeley Data, CC BY 4.0, https://doi.org/10.17632/jcvxm4gh7d.3
- Real-Life Dataset of Tea Plant Leaf Disease Classification (V2), Mendeley Data, CC BY 4.0,
  https://doi.org/10.17632/rrff4vb35m.2
