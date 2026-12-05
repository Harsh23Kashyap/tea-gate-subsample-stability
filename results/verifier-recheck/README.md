# Verifier recheck outputs

Written on 2026-12-01 by the final verifier, who ran 3 scripts again in the same locked environment and compared each output with its saved record:

- `extension-validation-recheck.json`: `validate/validate_extension.py --out results/extension-validation-recheck.json`. Its `checks`, `corruption_tests`, `recomputed`, `passed` and `inputs` equal `../extension-validation.json` (67 of 67 checks ok, 11 of 11 corruptions rejected).
- `baseline-dev-slice.json`: `scripts/baseline_dev_slice.py results/rerun/baseline-dev-slice.json`. Equal to `../baseline/baseline-dev-slice.json`.
- `power-check.json`: `scripts/power_check.py results/rerun/power-check.json`. Equal to `../power-check.json`.

The scripts wrote to the paths in their commands. The files were then moved here, because each script opens its output with mode `x` and the matching steps in `codex-tasks.json` need those paths to be free.
