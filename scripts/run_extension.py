"""Sealed runner: subsample stability of Tea's precondition gate on the evaluation cohort.

Usage (from the package folder): environment/.venv/bin/python scripts/run_extension.py --run 1
The outer call checks the seal, creates results/extension/run-<n>/ (refusing an existing one) and
runs the inner call under a gzip receipt. The inner call checks the seal again and writes outputs
with exclusive-create mode, so no result file is ever overwritten.
"""
import argparse
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLKIT = os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit")
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, TOOLKIT)
import teagate  # noqa: E402
from prt import integrity  # noqa: E402

DRAWS = 402
FRACTION = 0.9
ALPHA = 0.05
STABLE_BOUND = 0.05
SEED_BASE = 8000
DISCORDANT_FLOOR = 10
TIE_MARGIN = 0.02
REPORTED_GATE = {"pointbiserial": False, "f_test": True, "kruskal_wallis": False}


def preflight(pkg):
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        return ["no seal: results/freeze.json is missing"]
    return integrity.check_seal(pkg)


def make_run_dir(pkg, run):
    path = os.path.join(pkg, "results", "extension", f"run-{run}")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    os.mkdir(path)
    return path


def classify(flips, n):
    lo, hi = teagate.clopper_pearson(flips, n)
    if lo > STABLE_BOUND:
        return "unstable", (lo, hi)
    if hi < STABLE_BOUND:
        return "stable", (lo, hi)
    return "unresolved", (lo, hi)


def paired_conclusions(draws):
    gated_only = sum(d["gated_conclusion_flip"] and not d["rank_conclusion_flip"] for d in draws)
    rank_only = sum(d["rank_conclusion_flip"] and not d["gated_conclusion_flip"] for d in draws)
    n_disc = gated_only + rank_only
    out = {"gated_only": gated_only, "rank_only": rank_only, "discordant": n_disc}
    if n_disc < DISCORDANT_FLOOR:
        out["verdict"] = "inconclusive (below the discordant-pair floor)"
        return out
    from scipy import stats
    out["mcnemar_exact_p"] = float(stats.binomtest(gated_only, n_disc, 0.5).pvalue)
    diff = (gated_only - rank_only) / len(draws)
    se = (n_disc ** 0.5) / len(draws)
    out["difference"], out["ci95"] = diff, (diff - 1.96 * se, diff + 1.96 * se)
    if -TIE_MARGIN < out["ci95"][0] and out["ci95"][1] < TIE_MARGIN:
        out["verdict"] = "tie"
    elif out["mcnemar_exact_p"] < 0.05:
        out["verdict"] = "gated less stable" if diff > 0 else "gated more stable"
    else:
        out["verdict"] = "inconclusive"
    return out


def inner(run_dir):
    problems = preflight(PKG)
    if problems:
        sys.exit("seal check failed: " + "; ".join(problems))
    progress = os.path.join(run_dir, "progress.jsonl")
    summary = {"draws_per_dataset": DRAWS, "fraction": FRACTION, "alpha": ALPHA, "datasets": {}}
    for i, name in enumerate(teagate.EVALUATION_COHORT):
        spec = teagate.TUTORIALS[name]
        df = teagate.load(name)
        full, draws = teagate.stability(df, spec["kind"], spec["x"], spec["y"], DRAWS, SEED_BASE + i, FRACTION, ALPHA)
        with integrity.open_new(os.path.join(run_dir, f"{name}-draws.jsonl")) as f:
            for d in draws:
                f.write(json.dumps(d) + "\n")
        flips = sum(d["selection_flip"] for d in draws)
        label, ci = classify(flips, DRAWS)
        summary["datasets"][name] = {
            "seed": SEED_BASE + i, "full_gate": full, "reported_tea_gate_passes": REPORTED_GATE[name],
            "full_gate_matches_paper": full["passes"] == REPORTED_GATE[name],
            "selection_flips": flips, "selection_flip_rate": flips / DRAWS, "ci95": ci, "class": label,
            "conclusions": paired_conclusions(draws)}
        integrity.append_progress(progress, {"dataset": name, "done": True, "flips": flips})
    rows = sorted(summary["datasets"].items(), key=lambda kv: kv[1]["full_gate"]["margin"])
    rates = [v["selection_flip_rate"] for _, v in rows]
    summary["mechanism_check"] = {
        "order_by_margin": [k for k, _ in rows],
        "smallest_margin_has_highest_rate": rates[0] == max(rates),
        "unstable_margins_below_stable_margins": all(
            u["full_gate"]["margin"] < s["full_gate"]["margin"]
            for _, u in rows if u["class"] == "unstable" for _, s in rows if s["class"] == "stable")}
    classes = [v["class"] for v in summary["datasets"].values()]
    if "unstable" in classes:
        summary["primary"] = "H1 supported: at least one evaluation dataset is unstable"
    elif all(c == "stable" for c in classes):
        summary["primary"] = "H1 refuted: all evaluation datasets are stable"
    else:
        summary["primary"] = "inconclusive"
    with integrity.open_new(os.path.join(run_dir, "summary.json")) as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary["primary"]))


def outer(run):
    problems = preflight(PKG)
    if problems:
        sys.exit("refusing to run, seal check failed: " + "; ".join(problems))
    run_dir = make_run_dir(PKG, run)
    inputs = [os.path.join(teagate.DATA_DIR, teagate.TUTORIALS[n]["file"]) for n in teagate.EVALUATION_COHORT]
    receipt = integrity.run_with_receipt([sys.executable, os.path.abspath(__file__), "--inner", run_dir],
                                         os.path.join(run_dir, "receipt.json.gz"), cwd=PKG, timeout=3600,
                                         env={"PATH": "/usr/bin:/bin"}, inputs=inputs)
    print(f"exit {receipt['returncode']} after {receipt['seconds']} s; outputs in {run_dir}")
    sys.exit(receipt["returncode"] or 0)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", type=int)
    ap.add_argument("--inner")
    args = ap.parse_args()
    if args.inner:
        inner(args.inner)
    elif args.run:
        outer(args.run)
    else:
        ap.error("give --run N")
