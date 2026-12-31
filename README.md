# Tea precondition gate: subsample stability

An independent study of one step in Tea, the statistical analysis language described in "Tea: A High-level Language and Runtime System for Automating Statistical Analysis" by Eunice Jun, Maureen Daum, Jared Roesch, Sarah E. Chasins, Emery D. Berger, Rene Just and Katharina Reinecke (UIST 2019, arXiv 1904.05387v1). Tea picks a statistical test by checking that test's preconditions on the data. This package reimplements Tea's normality and equal-variance checks, replays part of the paper's Table 3, measures how often the test choice changes when 10% of the rows are removed, and shows every subsample on a static website.

- [Live study and interactive explorer](https://harsh23kashyap.github.io/tea-gate-subsample-stability/)
- [GitHub repository](https://github.com/Harsh23Kashyap/tea-gate-subsample-stability)

## Question

When Tea chooses between a parametric test and a rank-based alternative by checking normality (Shapiro-Wilk per group) and equal variance (Levene), how often does removing 10% of the rows change that choice? The question, the hypothesis, the cohort and the analysis plan were sealed in `PROTOCOL.md` on 2026-12-01, before the run.

## Finding

- The gate's test choice changed on 0 of 402 subsamples for each of 3 Table 3 tutorials (pointbiserial, F-test, Kruskal-Wallis). Each subsample keeps 90% of the rows in every group. The exact 95% interval for each flip rate is 0 to .0091, below the .05 stable bound, so 3 of 3 datasets are stable.
- The hypothesis (H1) predicted that at least 1 of 3 datasets would be unstable. It is refuted.
- Control: gate-free selection always runs the rank-based test on the same rows. Its .05 conclusion changed on the same draws as the gated procedure: 0 of 402 for pointbiserial, 0 of 402 for the F-test and 181 of 402 for Kruskal-Wallis. With 0 discordant draws on each dataset against a floor of 10, this comparison is inconclusive.
- The smallest precondition p-value is far from .05 on all 3 datasets: |log10(p_min / .05)| is .84 for the F-test, 2.57 for Kruskal-Wallis and 2.77 for pointbiserial. The planned margin check passes only vacuously, because all 3 flip rates tie at 0.
- Limit on this finding: the 3 evaluation tutorials sit far from the cut. Before the seal, the Student's t tutorial (p_min .0796) changed the gate's choice on 100 of 402 subsamples (exact 95% interval .207 to .294), and that diagnostic has not been clean rerun. The study shows that these 3 tutorials are far from the threshold. It does not show that the gate is stable in general.

Full write-up: `FINDINGS.md`. Every sentence meant for the site, with its evidence: `CLAIMS.md` and `claims.json`.

## What was reproduced, extended and built

- Reproduced (released-output replay): on the Pearson and Student's t tutorials, 5 of 6 Table 3 p-values agree at printed precision, and the Mann-Whitney U value agrees after halving (a one-sided against two-sided default). On the full data the reimplemented gate makes the choice the paper reports for Tea on 2 of 2 development tutorials and on 3 of 3 evaluation tutorials. Record: `BASELINE_FIDELITY.md`.
- Extended and measured: 402 subsamples per evaluation tutorial (PCG64, seeds 8000 to 8002), with the gate's choice and the .05 conclusion on each, against the gate-free control. Run: `results/extension/run-1/`.
- Checked: a separate validator that does not import the gate code recomputed all 1,206 draws (67 of 67 checks passed, 11 of 11 planted corruptions rejected), and a clean rerun matched the first run on 72 of 72 compared fields and files.
- Built: `website/`, a static site. Its chart, the gate rail, draws each subsample as a tick at its smallest check p-value on a log10 axis with the .05 cut drawn across it. Controls pick the tutorial and the draw, a panel compares the full data with the chosen draw, and a draw card can be downloaded and checked with `website/tools/check_export.py`.

## How to run

You need uv 0.11 or later, Python 3.12 (uv installs it), and Node with npm for the site. Nothing needs Docker or credentials.

1. Inputs. The tutorial CSV files are not in this repository, because no data license is stated for them. Clone tea-lang at the pinned commit:
   `git clone https://github.com/tea-lang-org/tea-lang private/third_party/tea-lang`
   `git -C private/third_party/tea-lang checkout 9a2e244fa3afa77e7108b943371a067bf9f0eec4`
   `src/teagate.py` checks the sha256 of every CSV it reads against the values in `FEASIBILITY.md`.
2. Environment: `cd environment && uv python install 3.12 && uv sync --python 3.12 --frozen`
3. Tests, from the package folder: `environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests/` (12 tests).
4. Validator: `environment/.venv/bin/python -B validate/validate_extension.py --out results/extension-validation-recheck.json`. It writes a new record and refuses to overwrite an existing one. Expected output: `passed True: 67 of 67 checks ok, 11 of 11 corruptions rejected`.
5. Rerun: the sealed runner (`scripts/run_extension.py --run <n>`) and `validate/clean_rerun.py` import `prt.integrity` from the research toolkit, which is not part of this repository. The saved run and its clean rerun are in `results/extension/run-1/` and `results/rerun/run-1/`, and `results/rerun.json` compares them.
6. Site: `cd website && npm ci && npm run build && npm run check`, then `npm run preview`, which serves on 127.0.0.1. `npm run build` first runs `build/project_data.py`, which needs the CSV files from step 1 and refuses to write `public/data.json` if any validated hash has changed.

## Evidence labels

`actual local execution` (the run), `separately implemented local validation` (the validator), `clean rerun` (the rerun), `released-output replay` (the baseline), `locally frozen` (the sealed protocol), `locally QA checked` (the site, 42 of 42 checks), `unrun` (listed under Limits) and `awaiting deployment` (no site is hosted yet).

## Limits

- 3 of 12 Table 3 tutorials, one alpha (.05) and one subsample size (90% of rows).
- The gate is a reimplementation of the scipy checks in tea-lang `tea/z3_solver/solver.py`. Tea's Z3 runtime, its type checks and its bootstrap fallback were not run. On the pointbiserial tutorial the fallback here is Mann-Whitney U, where Tea fell back to the bootstrap.
- A flip rate describes one fixed dataset's sensitivity to row removal. It says nothing about a population of datasets.
- Unrun: Tea's own runtime on the same subsamples, a sweep over other alpha values, a second-session re-execution of the validator, and a clean rerun of the pre-seal baseline replay and power check.

## Licenses and credits

- Code and text written for this study: MIT (`LICENSE`).
- tea-lang (https://github.com/tea-lang-org/tea-lang, Apache License 2.0): `src/teagate.py` reimplements its precondition checks. No tea-lang file is copied here.
- Tutorial data: read in place and not redistributed. Public results hold row indices, p-values and hashes only.
- Design review method: Unslop by Damir Sokolovsky (CC BY 4.0).
- Details: `THIRD_PARTY_NOTICES.md` and `DATA_AND_LICENSES.md`.

Built by Harsh Kashyap.

An independent study of Tea: A High-level Language and Runtime System for Automating Statistical Analysis (Jun et al., UIST 2019); not affiliated with or endorsed by its authors.
