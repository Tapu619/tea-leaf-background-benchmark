# Pre-registration record: background robustness and cross-dataset failure in lightweight tea leaf disease recognition

This deposit holds the pre-registration record of the study reported in:
"Randomise or isolate? Background robustness and cross-dataset failure in lightweight tea leaf disease recognition"
(manuscript submitted to *Smart Agricultural Technology*). Code, data split and results: https://doi.org/10.5281/zenodo.25115456.

## What this record is, and what it is not

- The study was run in seven stages on Kaggle between 5 and 8 December 2026 (UTC).
- Before each stage, the decision rules, hypotheses and thresholds for that stage were appended to
  `preregistration.md` as the original entry or as an amendment (A1–A9).
- Each entry carries a UTC timestamp and the SHA-256 hash of its JSON block. The notebooks wrote both automatically.
- The file was kept by the authors during the study. It was **not** lodged with an external registry before the study
  began. It is deposited here, unchanged, on 12 December 2026, after the study was completed.
- The hashes show that no entry has been edited since it was written. On their own they do not prove when an entry
  was written. The Kaggle notebook version dates in `amendment_timeline.csv` are independent evidence of when each
  stage was run.

## Files

| File | Content |
| --- | --- |
| `preregistration.md` | The complete record: original entry and amendments A1–A9, exactly as saved by Notebook 4 |
| `hash_manifest.csv` | Timestamp and SHA-256 hash of each entry, and whether the hash recomputed from the file matches |
| `verify_hashes.py` | Script that recomputes every hash: `python verify_hashes.py preregistration.md` |
| `amendment_timeline.csv` | Every notebook, the entry or rules file that governed it, and the Kaggle version date and link of its run |
| `diagnostic_rules/` | Interpretation rules of the two diagnostic notebooks (Part 1b, Part 2a-iii), saved in separate timestamped files before their results, with their verdicts |
| `proposal_versions/` | Research proposal versions 1–8, showing how the study plan changed |

## Summary of entries

| Entry | Written (UTC) | Governs |
| --- | --- | --- |
| Original | 2026-12-05 13:27 | Stage 1 decision rules, training recipe, stress-test design |
| A1 | 2026-12-05 16:36 | Background-swap set rebuilt without inpainting |
| A2 | 2026-12-05 17:37 | ClothRand tested on held-out background types, bright and black surfaces |
| A3 | 2026-12-05 19:27 | Twelve-model single-seed screening |
| A4 | 2026-12-06 02:28 | Thresholds of H3–H5, epoch rule, locator quality gate, before LeafFocusNet training |
| A5 | 2026-12-06 16:25 | One pre-specified fix after the pilot failed the bright-surface checks |
| A6 | 2026-12-06 17:54 | LeafFocusNet design locked; ablations; H4 test |
| A7 | 2026-12-07 05:39 | Disclosure that bright/black/swap sets are seen surfaces; five held-out surfaces; H9 and framing rule |
| A8 | 2026-12-07 14:01 | Three-seed runs of five models; formal tests; technical safeguards |
| A9 | 2026-12-08 04:47 | Before the sealed test and external sets were opened: models, scoring, H7, H8, H9(b) |

## Diagnostic notebooks

Two diagnostic notebooks (Notebook 3 Part 1b and Part 2a-iii) wrote their interpretation rules to separate JSON files
with a UTC timestamp, before computing any result, instead of appending them to `preregistration.md`. Neither decided
anything on its own: the fix that followed Part 1b was fixed in A5, and Part 2a-iii is descriptive. See
`diagnostic_rules/README.md`.

## Exploratory analysis

The final analysis of the external failure (stage 7, Notebook 5) was designed after the stage 6 results were known.
It is not covered by this record and is labelled as exploratory in the paper.
