# Protocol: subsample stability of Tea's precondition gate

## Status at registration

UNRUN; locally frozen on 2026-12-01 by `python3 -m prt seal`. The extension has not run. Before the seal, only the development slice (Pearson and Student's t tutorials) was analysed; see `results/exposure-ledger.md`.

## Question

When Tea decides between a parametric test and a rank-based alternative by checking preconditions on the data, how often does removing 10% of the rows change that decision?

## Hypothesis

H1: at least 1 of the 3 evaluation datasets is unstable. Its selection flip rate over 402 subsamples of 90% of rows has an exact (Clopper-Pearson) 95% lower bound above .05. Mechanism: the gate passes when p_min, the smallest precondition p-value, is above alpha = .05. Choices made with a small margin |log10(p_min / .05)| should flip most often.

## Data

CSV files from tea-lang commit 9a2e244 `tests/data/`, read in place with sha256 pinned (FEASIBILITY.md). Variables as in `evals/test_eval.py`:
- pointbiserial tutorial: `pbcorr.csv`, time grouped by gender
- F-test tutorial: `cholesterol.csv`, response grouped by trt
- Kruskal-Wallis tutorial: `soya.csv`, Sperm grouped by Soya

## Evaluation cohort

- Rule fixed now: the Table 3 tutorials whose Tea choice depends on a Shapiro-Wilk or Levene check, whose data ship in the repository and whose observations are independent. Excluded: the development slice (Pearson, Student's t). The Spearman and Kendall tutorials are excluded because Position is declared ordinal, so Pearson is invalid by type whatever the data show. Also excluded: paired t (dependent observations, and its file is missing), Wilcoxon signed rank and repeated measures ANOVA (dependent observations), two-way ANOVA (two factors; the multi-factor gate is not reimplemented) and Chi-square (no normality check). That leaves 3 of 12 tutorials.
- Development slice used before the seal: `statex77.csv` and `UScrime.csv` only.
- Size: 402 subsamples per dataset, the smallest count whose exact 95% half-width is at most .05 for any flip count (`results/power-check.json`).

## Methods

- Gate (`src/teagate.py`, reimplemented from `tea/z3_solver/solver.py`): Shapiro-Wilk on the outcome within every group and Levene across groups (scipy default centre). It passes when every p-value is above .05.
- Subsample: in every group keep round(0.9 n_g) rows without replacement, numpy PCG64. The seed is 8000 plus the dataset's position in the cohort list (pointbiserial 8000, F-test 8001, Kruskal-Wallis 8002).
- Selection flip: the subsample's gate decision differs from the full-data decision.
- Conclusion tests: the parametric p-value is Student's t for 2 groups (the same test as the point-biserial correlation test) or one-way F for more; the rank-based p-value is two-sided Mann-Whitney U or Kruskal-Wallis.
- Runner: `scripts/run_extension.py --run 1`. It checks the seal, refuses an existing run folder and writes per-draw JSONL (with kept row indices), `summary.json`, `progress.jsonl` and a gzip receipt.

## Control

Gate-free selection: always run the rank-based alternative for the same hypothesis (Mann-Whitney U for 2 groups, Kruskal-Wallis for more). It sees the same rows at the same alpha. Its selection flip rate is 0 by construction, so the primary endpoint is compared against the .05 stable bound. The paired comparison with this control is the conclusion-flip secondary measure.

## Primary endpoint

Per-dataset selection flip rate (flips / 402) with its exact 95% interval. Each dataset is classed as unstable (lower bound above .05), stable (upper bound below .05) or unresolved. Numerical target: H1 is supported if at least 1 of 3 is unstable, refuted if 3 of 3 are stable, and inconclusive otherwise.

## Analysis plan

- Independent unit: the subsample draw within a dataset. Draws resample one fixed dataset, so a flip rate describes that dataset's sensitivity, not a population.
- Clustering: draws are clustered within 3 datasets. No pooled cross-dataset test; each dataset is classed on its own.
- Minimum detectable effect and sample size: 402 draws give a largest exact half-width of .04997. An unstable call needs at least 30 of 402 flips, and a true rate of .086 reaches it with 80% probability.
- Mechanism check: the dataset with the smallest full-data margin has the highest flip rate, and every unstable dataset has a smaller margin than every stable one. With 3 datasets this is descriptive; a perfect order arises by chance 1 time in 6.
- Discordant-pair floor (secondary): at least 10 discordant draws before the exact McNemar test is read.
- Equivalence margin for a tie (secondary): the 95% Wald interval of the difference in conclusion-flip rates, half-width 1.96 sqrt(b + c) / 402 for b and c discordant draws, lies inside plus or minus .02.
- Method: exact binomial (Clopper-Pearson) intervals, exact McNemar (binomial on discordant pairs), alpha .05, no multiplicity correction for 3 descriptive classes.
- Seeds: 8000, 8001, 8002, fixed in the runner.
- Inconclusive: no unstable dataset and at least 1 unresolved; for the secondary, fewer than 10 discordant draws.

## Secondary measures

- Full-data gate agreement with the paper's Tea choice. Expected: fails for pointbiserial (Tea fell back to the bootstrap), passes for F-test, fails for Kruskal-Wallis (F-test invalid for non-normality). 3 of 3 expected.
- Conclusion flips at .05: gated procedure against the gate-free control on the same draws, with the floor and margin above. For pointbiserial the gated fallback here is Mann-Whitney U, while Tea fell back to the bootstrap. This is a stated difference.
- Per-dataset p_min distribution over the 402 draws.

## Costs

CPU only, no network, no model. The development-slice check took 17.8 s for 804 draws, so 1,206 draws should take under 2 minutes. This is an estimate, not a timing result.

## Rerun tolerance

Same lockfile and seeds: flip counts, classes and conclusion counts must match exactly. Any difference stops the analysis until it is explained in an amendment.

## Failure handling

- If the full-data gate disagrees with the paper's Tea choice for a dataset, the result is kept, the dataset is marked as a gate mismatch and the mismatch is reported next to its flip rate.
- If a run crashes, it is kept with its receipt and log. A fix goes in `AMENDMENT-1.md` and runs as `--run 2`; results are never overwritten.
- A hash mismatch on any input stops the run before any output is written.

## Validation scope

- Covered: Tea's precondition gate as reimplemented with the scipy calls Tea makes, on 3 tutorials.
- Not covered: Tea's Z3 runtime, its type checks and its bootstrap fallback. The other 9 of 12 tutorials and other alpha values are also out.
- A separate validator can recompute every decision from the kept row indices and the pinned CSVs without importing `teagate`.

## Unrun

- The extension. Command, from the toolkit folder: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py --run 1`
- Tea's own runtime on the same subsamples (needs `tealang` and z3-solver installed; no command prepared).
- The alpha coupling sweep (IDEAS.md candidate 2).
