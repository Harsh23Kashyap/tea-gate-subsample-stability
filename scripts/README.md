# scripts

Run each one from the package folder with `environment/.venv/bin/python`. A script that takes an output path refuses to overwrite an existing file.

- `baseline_dev_slice.py <out.json>`: released-output replay of the Pearson and Student's t tutorials, run before the seal. Record: `results/baseline/baseline-dev-slice.json`.
- `power_check.py <out.json>`: discriminating-power check on the same 2 development tutorials, run before the seal. Record: `results/power-check.json`.
- `run_extension.py --run <n>`: the sealed extension runner. It checks the seal, refuses an existing `results/extension/run-<n>/`, and writes 3 per-draw JSONL files, `summary.json`, `progress.jsonl` and a receipt. It imports `prt.integrity` from the research toolkit at `../../toolkit`.
- `summarise_run.py`: written after run 1 and not sealed. Writes `results/extension/run-1-secondary.json` (p_min quantiles and conclusion-change counts).
