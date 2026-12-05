# Claims

Every sentence and number meant for the site or the email, with its evidence label and evidence. The machine-readable copy is `claims.json`, and the two must stay identical. Run: `results/extension/run-1` (PROTOCOL.md, sealed 2026-12-01). Validation: `results/extension-validation.json`. Clean rerun: `results/rerun.json`.

## Primary result

- C1 (actual local execution). Removing 10% of the rows changed the precondition gate's test choice on 0 of 402 subsamples in each of 3 Table 3 tutorials (pointbiserial, F-test, Kruskal-Wallis).
  Evidence: `results/extension/run-1/summary.json` fields `fraction`, `draws_per_dataset` and `datasets/*/selection_flips`.
- C2 (actual local execution). The exact 95% interval for each flip rate is 0 to .0091, below the .05 stable bound, so 3 of 3 datasets are stable and the hypothesis that at least 1 of 3 is unstable is refuted.
  Evidence: `summary.json` fields `datasets/*/ci95` and `primary`. Also PROTOCOL.md, Primary endpoint.
- C3 (actual local execution). On the full data the reimplemented gate makes the choice the paper reports for Tea on 3 of 3 tutorials: it fails for pointbiserial and Kruskal-Wallis and passes for the F-test.
  Evidence: `summary.json` field `datasets/*/full_gate_matches_paper`.
- C4 (actual local execution). The smallest precondition p-value is far from .05 on all 3 datasets: the margin |log10(p_min / .05)| is .84 for the F-test, 2.57 for Kruskal-Wallis and 2.77 for pointbiserial.
  Evidence: `summary.json` field `datasets/*/full_gate/margin`.
- C5 (actual local execution). Across 402 subsamples per dataset no smallest p-value crossed .05: it ranged .118 to .589 for the F-test, 9.3e-06 to .0030 for Kruskal-Wallis and 3.1e-05 to 4.2e-04 for pointbiserial.
  Evidence: `results/extension/run-1-secondary.json` field `datasets/*/p_min_quantiles` (written after the run by `scripts/summarise_run.py`, not sealed).

## Control and secondary measures

- C6 (actual local execution). The gate-free control, which always runs the rank-based test, changed its .05 conclusion on the same draws as the gated procedure: 0 of 402 for pointbiserial, 0 of 402 for the F-test and 181 of 402 for Kruskal-Wallis.
  Evidence: `run-1-secondary.json` fields `datasets/*/gated_conclusion_flips` and `datasets/*/rank_conclusion_flips`.
- C7 (actual local execution). With 0 discordant draws on each dataset against a floor of 10, the comparison of conclusion changes between gated and gate-free selection is inconclusive.
  Evidence: `summary.json` field `datasets/*/conclusions`. Also PROTOCOL.md, Analysis plan.
- C8 (actual local execution). The planned margin check is uninformative: all 3 flip rates tie at 0 and no dataset is unstable, so it passes only vacuously.
  Evidence: `summary.json` fields `mechanism_check` and `datasets/*/selection_flip_rate`.

## Checks on the result

- C9 (separately implemented local validation). A separate validator that does not import the gate code recomputed all 1,206 draws from the kept row indices and the pinned CSV files: 67 of 67 checks passed and 11 of 11 planted corruptions were rejected.
  Evidence: `results/extension-validation.json` fields `checks`, `corruption_tests` and `passed`. Its re-execution in a later session is unrun (FINDINGS.md, Unrun).
- C10 (clean rerun). A clean rerun in the same locked environment matched the first run on 72 of 72 compared fields and files, with 0 differences.
  Evidence: `results/rerun.json` fields `compared`, `differences` and `matched`.
- C11 (actual local execution, pre-seal development slice). Before the protocol was sealed, the Student's t tutorial, whose smallest p-value was .0796, changed the gate's choice on 100 of 402 subsamples (exact 95% interval .207 to .294), so the gate does flip when the data are near the cut.
  Evidence: `results/power-check.json` field `dev_slice/students_t`. This run has not been clean rerun.
- C12 (released-output replay). Replaying the released outputs on the 2 development tutorials, 5 of 6 Table 3 p-values agreed at printed precision, the Mann-Whitney U value agreed after halving, and the gate gave the reported Tea choice on 2 of 2.
  Evidence: `results/baseline/baseline-dev-slice.json` and BASELINE_FIDELITY.md, Verdict.

## Limits and unrun

- C13 (locally frozen). The study covers 3 of 12 Table 3 tutorials, one alpha (.05) and one subsample size (90% of rows), with a reimplementation of the gate's scipy checks rather than Tea's Z3 runtime.
  Evidence: PROTOCOL.md, Evaluation cohort and Validation scope.
- C14 (unrun). Tea's own runtime on the same subsamples and a sweep over other alpha values are unrun.
  Evidence: PROTOCOL.md, Unrun, and CONTINUATION.md.

## Not a claim

- No sentence here says the result contradicts the paper. The paper reports Tea's choices on the full data, and the reimplemented gate matches them on 3 of 3 tutorials. The refuted hypothesis is this package's own H1, so no sensitive finding is set.
