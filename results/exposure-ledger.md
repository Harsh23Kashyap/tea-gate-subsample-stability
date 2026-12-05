# Exposure ledger

Every look at data before the seal, newest last.

| Date | Data | What was computed or read | Purpose |
|---|---|---|---|
| 2026-12-01 | all 5 CSVs (`statex77`, `UScrime`, `pbcorr`, `cholesterol`, `soya`) | header line, row count, sha256 only; no statistic | pin inputs, write `src/teagate.py` |
| 2026-12-01 | `pbcorr`, `cholesterol`, `soya` | Table 3 p-values and Tea choices as printed in the paper (read in the reading stage); nothing computed by us | expected full-data gate decisions |
| 2026-12-01 | `statex77`, `UScrime` (development slice) | Table 3 replay: 6 p-values and the full-data gate (`results/baseline/baseline-dev-slice.json`) | baseline fidelity |
| 2026-12-01 | `statex77`, `UScrime` (development slice) | subsample stability at the sealed draw count, seeds 7000 and 7001 (`results/power-check.json`) | discriminating-power check |

No statistic has been computed on the evaluation cohort (`pbcorr`, `cholesterol`, `soya`).
