# Feasibility

Checked 2026-12-01 on the CPU-only Apple laptop (macOS, arm64).

## Tools

- uv 0.11.31 (Homebrew). CPython 3.12.13, the copy uv already had installed. Tea requires Python >=3.10,<3.14 and the system Python is 3.14.6, so it is not used.
- Pinned packages (`environment/pyproject.toml`): numpy 2.2.6, pandas 2.2.3, scipy 1.15.3, pytest 8.3.5. The lock resolves 12 entries; uv installed 10 into `.venv`. The other 2 are the root project (`study-042-env`, not packaged) and `colorama`, a pytest dependency only on Windows.
- Tea itself (`tealang`, z3-solver) is not installed. The study needs only the precondition gate, which `src/teagate.py` reimplements from tea-lang commit 9a2e244 (Apache-2.0) with the same scipy calls.

## Install commands used

```
cd environment
uv lock --python 3.12
uv sync --python 3.12 --frozen
```

Output is kept in `environment/uv-setup.log` (lock 0.6 s, sync 7.7 s including a 10.8 MB pandas download).

## Lockfiles

| File | sha256 |
|---|---|
| `environment/uv.lock` | 31993ffdedc875393c6d60c95bc986289e75f913ec83fda3c2161b8f06a2b906 |
| `environment/pyproject.toml` | 44daa5b591e1c0e563df30baee7debc40483948404ec7c48fcd070c700c80d32 |

## Pinned inputs

Code: https://github.com/tea-lang-org/tea-lang at commit 9a2e244fa3afa77e7108b943371a067bf9f0eec4, kept in `private/third_party/tea-lang`. Paper PDF sha256 167fc0bb3d2dd489ec483841a54f519c8a1712a1b5f9536b3e5869287992668d. The CSV files come from `tests/data/` at that commit. They are read in place and not copied, because no data license is stated in the lines read. `teagate.load` refuses a file whose hash differs.

| Tutorial | File | Rows | sha256 | Role |
|---|---|---|---|---|
| Pearson | `statex77.csv` | 50 | 760af85b1516bb204161641048974c4160f8d6d71e5e54322c80e178eb44ef02 | development slice |
| Student's t | `UScrime.csv` | 47 | b76b9c7c43796ec544ec623ee341c0661558dab91b0d3eb1391cb2e292b40a5e | development slice |
| Pointbiserial | `pbcorr.csv` | 60 | cc0f5055d690e563510114376f123983b1eebb578c54ed99c5e3d77158874b95 | evaluation |
| F-test | `cholesterol.csv` | 50 | e456fc24f05cd4b12d24da6e6e7f176e80299b8be63f0e1db414b0a116fbb230 | evaluation |
| Kruskal-Wallis | `soya.csv` | 80 | 06aaedfe9b9a7259b5dfb85c25ffe63bc0467bbabdf7e41df1b545b625bae0ec | evaluation |

## Preflight

- `environment/.venv/bin/python -m pytest -q tests/`: 12 passed in 6.14 s (`results/pytest-preseal.log`).
- Baseline replay (`scripts/baseline_dev_slice.py`): exit 0, 37.5 s wall clock, most of it first-time imports (receipt `results/baseline/receipt-baseline-dev-slice.json.gz`).
- Power check (`scripts/power_check.py`): exit 0, 17.8 s for 804 subsamples (receipt `results/receipt-power-check.json.gz`).
- Expected extension cost: 3 datasets of 402 subsamples, about the same order as the power check. This is an estimate, not a timing result.
- Disk: the `.venv` plus the tea-lang clone stay well under the 3 GB package limit (not measured to the byte).
