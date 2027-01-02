# Note (January 2027)

The group and classifier tables in this folder come from an **earlier run** of notebook 02, with a slightly different
grouping. They are **not** the values used in the article. They are kept for the record.

The split in `data/split.csv` and the article use the later run, whose output is saved in
`notebooks/02_eda_part2b_duplicate_groups.ipynb`:

| Quantity | Tables in this folder | Run used (notebook 02) |
| --- | --- | --- |
| Primary duplicate groups (13,083 images) | 6,655 | 6,513 |
| Largest primary group | 136 | 554 |
| External duplicate groups (918 images, 5 classes) | 712 | 706 |
| Background-only classifier, 7 primary classes (balanced accuracy) | 0.443 | 0.406 |
| Background-only classifier, 4 shared primary classes | 0.608 | 0.566 |
| Background-only classifier, 4 external classes | 0.286 | 0.304 |

One primary group with mixed labels (2 images) was then excluded, which gives the 13,081 images and 6,512 groups in the
split. `02_similarity_vs_file_number_gap.csv` is the same in both runs.
