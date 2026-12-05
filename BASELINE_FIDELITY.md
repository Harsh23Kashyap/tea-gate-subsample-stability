# Baseline fidelity: Tea Table 3, development slice

Written 2026-12-01 before the baseline ran. Kind: released-output replay. The authors release the Table 3 numbers in the paper and the script that computes the candidate tests (`evals/test_eval.py`, tea-lang commit 9a2e244); nothing is trained. The replay covers 2 of the 12 tutorials, the development slice. The evaluation cohort (pointbiserial, F-test and Kruskal-Wallis tutorials) is not touched here.

## Reported

Source: arXiv 1904.05387v1, Table 3 (page 7, LaTeX file `tea_results.tex`) and Section 6.

| Tutorial | Data and variables | Reported p-values | Reported Tea choice |
|---|---|---|---|
| Pearson | `statex77.csv`, Illiteracy and Life Exp | Pearson 6.96925e-06, Kendall's tau 2.04198e-05, Spearman's rho 2.83575e-05 | Kendall's tau and Spearman's rho, because the data were not normal (Section 6) |
| Student's t | `UScrime.csv`, Prob grouped by So | Student's t .00012, Mann-Whitney U 9.27319e-05, Welch's t .00065 | the tutorial's test (it is not one of the 3 of 12 tutorials where Tea switched) |

## Ours

- Same CSV files (sha256 pinned in `src/teagate.py` and FEASIBILITY.md), same variables and the same scipy calls as `evals/test_eval.py`: `pearsonr`, `kendalltau`, `spearmanr`, `ttest_ind`, `ttest_ind(equal_var=False)`, `mannwhitneyu`.
- Library versions differ: scipy 1.15.3 and pandas 2.2.3 here; the 2019 versions are not recorded in the sections read. scipy changed the `mannwhitneyu` default from a one-sided p-value to `alternative="two-sided"` in version 1.7, so the script records both the two-sided value and half of it.
- Tea's choice is not produced by running Tea. `src/teagate.py` reimplements the precondition gate that decides it: Shapiro-Wilk on each variable (correlation) or on each group (group designs), Levene across groups with scipy's default centre, each passing when p is greater than alpha = .05. Tea's own `has_equal_variance` builds a string-quoted query (`x == '0'`) even for numeric categories; whether that changes its Levene result for `So` is unchecked.

## Tolerance

Stated before running:
- A p-value agrees when ours, rounded to the precision Table 3 prints (5 decimal places for values like .00012, 6 significant digits for values like 6.96925e-06), equals the printed value.
- The baseline is within tolerance when 6 of 6 p-values agree and the gate gives the reported Tea choice for 2 of 2 tutorials (fails for Pearson, passes for Student's t).
- A Mann-Whitney value that agrees only after halving counts as the known scipy default change. It is recorded as a setting difference, not a failure. The extension does not use Kendall's tau or Welch's t, so a mismatch there is recorded but does not block the protocol. A gate mismatch blocks it.

## Verdict

Filled after the run (2026-12-01, `results/baseline/baseline-dev-slice.json`, receipt `results/baseline/receipt-baseline-dev-slice.json.gz`, exit 0). Evidence label: released-output replay.

- Within tolerance. 5 of 6 p-values agree at printed precision: Pearson 6.96925e-06, Kendall's tau 2.04198e-05, Spearman's rho 2.83575e-05, Student's t .00012 (ours 0.000124), Welch's t .00065 (ours 0.000651).
- Mann-Whitney U: ours is 1.85464e-04 two-sided, and half of it is 9.27319e-05, the printed value. This is the known scipy default change and is recorded as a setting difference. The extension uses the two-sided value.
- Gate: 2 of 2 agree with the reported Tea choice. Pearson tutorial: fails, smallest check p = .00014 (Shapiro-Wilk on Illiteracy; Life Exp p = .442). Student's t tutorial: passes, smallest check p = .0796 (Shapiro-Wilk on the So = 1 group; So = 0 p = .114, Levene p = .289).

## Discriminating-power check

Run on the development slice before the seal (`results/power-check.json`, receipt `results/receipt-power-check.json.gz`, exit 0, seeds 7000 and 7001).

- 402 subsamples per dataset is the smallest count whose exact 95% interval half-width is at most .05 for every possible flip count (largest half-width .04997). An unstable call needs at least 30 flips of 402. A true flip rate of .086 reaches it with 80% probability.
- Pearson tutorial, margin 2.55: 0 of 402 flips, interval 0 to .0091, so stable.
- Student's t tutorial, margin 0.20: 100 of 402 flips (.249), interval .207 to .294, so unstable.
- The design resolves both outcomes at 402 subsamples and orders the two datasets as the margin mechanism predicts. The gate reproduces the paper's Tea choices. No change to the primary design was needed.
- The secondary conclusion comparison had 0 discordant pairs in 804 subsamples, because every development-slice p-value sits far from .05. It stays a secondary measure and is judged inconclusive below 10 discordant pairs.
