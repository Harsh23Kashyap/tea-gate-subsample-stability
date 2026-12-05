# Findings: subsample stability of Tea's precondition gate

Paper: Eunice Jun, Maureen Daum, Jared Roesch, Sarah E. Chasins, Emery D. Berger, Rene Just, Katharina Reinecke. "Tea: A High-level Language and Runtime System for Automating Statistical Analysis." UIST 2019, arXiv 1904.05387v1. Code and data: tea-lang commit 9a2e244 (https://github.com/tea-lang-org/tea-lang, Apache License 2.0).

Question (PROTOCOL.md, sealed 2026-12-01): when Tea chooses between a parametric test and a rank-based alternative by checking normality (Shapiro-Wilk per group) and equal variance (Levene), how often does removing 10% of the rows change that choice?

## Primary result

Label: actual local execution, checked by separately implemented local validation and a clean rerun.

- The gate's test choice changed on 0 of 402 subsamples for each of the 3 evaluation tutorials (pointbiserial, F-test, Kruskal-Wallis). Each subsample keeps 90% of the rows in every group.
- The exact (Clopper-Pearson) 95% interval for each flip rate is 0 to .0091. The upper bound is below .05 on 3 of 3 datasets, so all 3 are classed stable.
- H1 predicted that at least 1 of 3 datasets would be unstable (lower bound above .05). It is refuted, and its target was missed.
- The result is above the precision floor the protocol set: 402 draws give a largest exact half-width of .04997, and the widest interval here is 0 to .0091.
- On the full data the reimplemented gate makes the choice the paper reports for Tea on 3 of 3 tutorials: it fails for pointbiserial (p_min 8.5e-05, Shapiro-Wilk on the gender = 0 group), passes for the F-test (p_min .348) and fails for Kruskal-Wallis (p_min 1.4e-04).
- Why nothing flipped: the smallest precondition p-value is far from .05 on all 3 datasets. The margin |log10(p_min / .05)| is .84 for the F-test, 2.57 for Kruskal-Wallis and 2.77 for pointbiserial. Over 402 draws, p_min ranged .118 to .589 for the F-test, 9.3e-06 to .0030 for Kruskal-Wallis and 3.1e-05 to 4.2e-04 for pointbiserial (medians .238, 3.5e-04 and 1.6e-04). No draw crossed .05, so the gate passed on 402 of 402 F-test draws and failed on 402 of 402 draws for the other 2 datasets.

## The control beside it

The control is gate-free selection: always run the rank-based test (Mann-Whitney U for 2 groups, Kruskal-Wallis for more) on the same rows at the same alpha. Its selection flip rate is 0 by construction, so the primary endpoint is read against the .05 stable bound rather than against the control.

The paired measure is the conclusion at .05 on each subsample compared with the full-data conclusion:

| Dataset | Gated procedure changed | Gate-free control changed | Discordant draws |
|---|---|---|---|
| pointbiserial | 0 of 402 | 0 of 402 | 0 |
| F-test | 0 of 402 | 0 of 402 | 0 |
| Kruskal-Wallis | 181 of 402 | 181 of 402 | 0 |

With 0 discordant draws on each dataset, below the protocol's floor of 10, this secondary comparison is inconclusive. For pointbiserial and Kruskal-Wallis the gate failed on 402 of 402 draws, so the gated procedure ran the same rank test as the control and discordance is 0 by construction. The 181 of 402 changes on the Kruskal-Wallis tutorial come from the rank test itself, which both arms ran on every draw. Table 3 of the paper prints p = .03419 for this tutorial's Kruskal-Wallis test. This package did not recompute the full-data value for that test, so the link between the printed value and the 181 changes is untested.

## Checks on the result

- Separately implemented local validation: `validate/validate_extension.py` imports numpy, pandas and scipy only, nothing from the gate code or the runner. It recomputed all 1,206 draws from the kept row indices and the pinned CSV files. 67 of 67 checks passed, and 11 of 11 planted corruptions were rejected (2 reorders, 3 score changes, 2 membership changes, 3 label flips, 1 byte appended to `soya.csv`). Record: `results/extension-validation.json`.
- Clean rerun: the sealed runner ran again in the same locked environment with no bytecode reuse. 72 of 72 compared fields and files matched exactly, with 0 differences. Record: `results/rerun.json`.
- Seal: 0 of 6 sealed files changed before or after the run.
- Baseline (released-output replay, development slice of the Pearson and Student's t tutorials, before the seal): 5 of 6 Table 3 p-values agreed at printed precision. Mann-Whitney U agreed after halving, a one-sided versus two-sided default difference that is recorded as a setting difference. The gate gave the reported Tea choice on 2 of 2 tutorials. Record: `BASELINE_FIDELITY.md`.

## What failed

- H1 is refuted: 0 of 3 datasets are unstable.
- The mechanism check is uninformative. The runner prints true for both of its conditions, but only vacuously: all 3 flip rates tie at 0 and no dataset is unstable, so the order of margins predicts nothing here.
- The conclusion-flip comparison has 0 discordant draws on 3 of 3 datasets, below the floor of 10, so it is inconclusive. For 2 of 3 datasets it could not differ by design.
- On the pointbiserial tutorial the gated fallback here is Mann-Whitney U, while Tea fell back to the bootstrap. PROTOCOL.md states this difference in setup, and it was not measured.

## Limits

- The cohort is 3 of 12 Table 3 tutorials, chosen by a rule fixed before the run (PROTOCOL.md, Evaluation cohort). A flip rate describes one fixed dataset's sensitivity to row removal, not a population.
- All 3 evaluation datasets have margins of .84 or more. The only dataset near the cut was in the development slice used before the seal: the Student's t tutorial (p_min .0796, margin .20) changed the gate's choice on 100 of 402 subsamples, exact 95% interval .207 to .294 (`results/power-check.json`). That run is a pre-seal diagnostic and has not been clean rerun. So this study shows that the 3 evaluation tutorials are far from the threshold. It does not show that the gate is stable in general.
- The gate is a reimplementation of Tea's scipy checks from `tea/z3_solver/solver.py`. Tea's Z3 runtime, its type checks and its bootstrap fallback were not run.
- One alpha (.05) and one subsample size (90% of rows) were tested.
- PROTOCOL.md fixes the generator (PCG64), the seeds (8000 to 8002) and the per-group sizes but not the call order. The validator found the order that regenerates all 402 draws on 3 of 3 datasets.
- With 3 datasets, a perfect margin order arises by chance 1 time in 6, so the mechanism check would be descriptive even with flips.

## Unrun

- Re-execution of the validator in a fresh session. It waited about 8 minutes for a heavy slot and was stopped. Command: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python -B ./validate/validate_extension.py --out results/extension-validation-recheck.json`
- Clean rerun of the pre-seal baseline replay and power check. Commands: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python -B ./scripts/baseline_dev_slice.py ./results/rerun/baseline-dev-slice.json`, and the same with `scripts/power_check.py` writing `results/rerun/power-check.json`.
- Tea's own runtime on the same subsamples. It needs `tealang` and z3-solver installed. No command is prepared.
- The alpha coupling sweep (IDEAS.md candidate 2). No command is prepared.
- Four public fetches, run from the package folder:
  - PLAIT project page: `curl -sL --max-time 25 -o private/raw/plait.html https://plait-lab.org/`
  - UIST camera-ready, to compare with arXiv v1 Table 3: `curl -sL --max-time 40 -o private/raw/tea_UIST2019.pdf http://tea-lang.org/index_files/tea_UIST2019.pdf`
  - Missing tutorial CSV: `curl -sL --max-time 25 -o private/raw/spiderLong.csv https://homes.cs.washington.edu/~emjun/tea-lang/datasets/spiderLong.csv`
  - arXiv license of the paper: `curl -sL --max-time 25 https://arxiv.org/abs/1904.05387v1 | command grep -io 'creativecommons[^"]*\|arxiv.org/licenses[^"]*' | head -3`
