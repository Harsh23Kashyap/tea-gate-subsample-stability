# validate

- `validate_extension.py [--run-dir results/extension/run-1] [--out <new file>]` recomputes every draw from the kept row indices and the pinned CSV files with numpy, pandas and scipy only. It imports nothing from `src/` or `scripts/`. It checks counts, intervals, classes, the primary endpoint and the mechanism fields, then confirms that 11 planted corruptions are rejected. Record: `results/extension-validation.json` (67 of 67 checks ok, 11 of 11 corruptions rejected). The `--out` file must not exist yet.
- `clean_rerun.py` runs the sealed runner as a subprocess under `python -B` with an empty bytecode prefix into `results/rerun/run-1`, then compares it with run 1 field by field and file by file. Record: `results/rerun.json` (72 of 72 matched). It imports `prt.integrity` from the research toolkit at `../../toolkit`.

Run both from the package folder with `environment/.venv/bin/python -B`.
