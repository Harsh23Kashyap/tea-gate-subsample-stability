"""Secondary descriptives from the kept per-draw files of one extension run.

Written after run 1 finished and not covered by the seal. It reads only the run's own outputs and writes
results/extension/run-<n>-secondary.json in exclusive-create mode.
Usage (from the package folder): environment/.venv/bin/python scripts/summarise_run.py --run 1
"""
import argparse
import json
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit"))
from prt import integrity  # noqa: E402

ALPHA = 0.05


def describe(run_dir, name, full):
    with open(os.path.join(run_dir, f"{name}-draws.jsonl")) as f:
        draws = [json.loads(line) for line in f]
    p = np.array([d["p_min"] for d in draws])
    q = np.quantile(p, [0.0, 0.05, 0.5, 0.95, 1.0])
    return {
        "draws": len(draws),
        "p_min_quantiles": dict(zip(["min", "q05", "median", "q95", "max"], (float(v) for v in q))),
        "draws_gate_passes": sum(d["passes"] for d in draws),
        "selection_flips_recounted": sum(d["passes"] != full["passes"] for d in draws),
        "gated_conclusion_flips": sum(d["gated_conclusion_flip"] for d in draws),
        "rank_conclusion_flips": sum(d["rank_conclusion_flip"] for d in draws),
    }


def main(run):
    run_dir = os.path.join(PKG, "results", "extension", f"run-{run}")
    with open(os.path.join(run_dir, "summary.json")) as f:
        summary = json.load(f)
    out = {"run": run, "alpha": ALPHA, "datasets": {}}
    for name, rec in summary["datasets"].items():
        d = describe(run_dir, name, rec["full_gate"])
        d["recount_matches_summary"] = d["selection_flips_recounted"] == rec["selection_flips"]
        out["datasets"][name] = d
    with integrity.open_new(os.path.join(PKG, "results", "extension", f"run-{run}-secondary.json")) as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", type=int, required=True)
    main(ap.parse_args().run)
