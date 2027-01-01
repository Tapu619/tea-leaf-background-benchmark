# Correction (January 2027)

The external-set results in this folder are **superseded**. They are kept for the record.

Notebook 17 stored the external images without their file extension, so 147 pairs of `.jpg` and `.png` files with the
same name shared one stored image. As a result, 147 of the 728 external rows were scored on the wrong image.

The corrected results are in `results/tables/posthoc_scale_check/tables_published_analysis_corrected/`. They were
produced by notebook 20 from the same saved model weights, without retraining.

The in-domain test results in this folder are not affected.
