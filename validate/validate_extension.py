"""Separately implemented validator for one extension run directory.

Recomputes every subsample draw from its kept row indices and the pinned CSVs with direct scipy
calls, then every count, interval, class and the primary endpoint in summary.json. Written from
PROTOCOL.md and FEASIBILITY.md only; it imports nothing from src/ or scripts/.

Usage (from the package folder):
  environment/.venv/bin/python validate/validate_extension.py [--run-dir DIR] [--out FILE]
"""
import argparse
import copy
import gzip
import hashlib
import io
import json
import math
import os
import re

import numpy as np
import pandas as pd
from scipy import stats

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(PKG, "private", "third_party", "tea-lang", "tests", "data")

ALPHA = 0.05
DRAWS = 402
FRACTION = 0.9
STABLE_BOUND = 0.05
FLOOR = 10
REL_TOL = 1e-9
# PROTOCOL.md "Data" and "Methods": file, outcome, grouping column, seed (8000 plus cohort position).
COHORT = [
    ("pointbiserial", "pbcorr.csv", "time", "gender", 8000),
    ("f_test", "cholesterol.csv", "response", "trt", 8001),
    ("kruskal_wallis", "soya.csv", "Sperm", "Soya", 8002),
]
# PROTOCOL.md "Secondary measures": the paper's Tea choice expressed as a gate outcome.
PAPER_GATE = {"pointbiserial": False, "f_test": True, "kruskal_wallis": False}

_cache = {}


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def read_pins():
    text = open(os.path.join(PKG, "FEASIBILITY.md")).read()
    return {m.group(1): {"rows": int(m.group(2)), "sha": m.group(3)}
            for m in re.finditer(r"`([\w.]+\.csv)` \| (\d+) \| ([0-9a-f]{64})", text)}


def gate(df, y, g):
    checks, groups = {}, []
    for level in pd.unique(df[g]):
        vals = df.loc[df[g] == level, y].to_numpy(dtype=float)
        groups.append(vals)
        checks[f"shapiro[{y}|{g}={level}]"] = float(stats.shapiro(vals).pvalue)
    checks["levene"] = float(stats.levene(*groups).pvalue)
    p_min = min(checks.values())
    return {"passes": p_min > ALPHA, "p_min": p_min, "margin": abs(math.log10(p_min / ALPHA)),
            "checks": checks}, groups


def test_pvalues(groups):
    if len(groups) == 2:
        return (float(stats.ttest_ind(groups[0], groups[1]).pvalue),
                float(stats.mannwhitneyu(groups[0], groups[1], alternative="two-sided").pvalue))
    return float(stats.f_oneway(*groups).pvalue), float(stats.kruskal(*groups).pvalue)


def full_data(df, y, g):
    res, groups = gate(df, y, g)
    res["parametric_p"], res["rank_p"] = test_pvalues(groups)
    return res


def regenerate(df, g, seed, n):
    """PCG64 from the seed; per draw, rng.choice per group in file order (call sequence inferred, see rng_stream_note)."""
    rng = np.random.default_rng(seed)
    grp = df[g].to_numpy()
    out = []
    for _ in range(n):
        keep = []
        for lvl in pd.unique(df[g]):
            idx = np.flatnonzero(grp == lvl)
            keep += [int(i) for i in rng.choice(idx, size=round(FRACTION * len(idx)), replace=False)]
        out.append(sorted(keep))
    return out


def recompute_draw(key, df, y, g, rows, full):
    if (key, rows) in _cache:
        return _cache[(key, rows)]
    res, groups = gate(df.iloc[list(rows)], y, g)
    par, rank = test_pvalues(groups)
    gated = (par if res["passes"] else rank) < ALPHA
    full_gated = (full["parametric_p"] if full["passes"] else full["rank_p"]) < ALPHA
    out = {"passes": res["passes"], "p_min": res["p_min"], "selection_flip": res["passes"] != full["passes"],
           "gated_conclusion_flip": gated != full_gated,
           "rank_conclusion_flip": (rank < ALPHA) != (full["rank_p"] < ALPHA)}
    _cache[(key, rows)] = out
    return out


def clopper_pearson(k, n):
    lo = 0.0 if k == 0 else float(stats.beta.ppf(0.025, k, n - k + 1))
    hi = 1.0 if k == n else float(stats.beta.ppf(0.975, k + 1, n - k))
    return lo, hi


def classify(lo, hi):
    if lo > STABLE_BOUND:
        return "unstable"
    if hi < STABLE_BOUND:
        return "stable"
    return "unresolved"


def close(a, b):
    return math.isclose(a, b, rel_tol=REL_TOL, abs_tol=1e-300)


def validate(summary, draws, csv_bytes, receipt_inputs, pins):
    checks, recomputed = [], {"datasets": {}}

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    check("summary: draws, fraction and alpha match PROTOCOL.md",
          (summary.get("draws_per_dataset"), summary.get("fraction"), summary.get("alpha")) == (DRAWS, FRACTION, ALPHA),
          f"{summary.get('draws_per_dataset')}, {summary.get('fraction')}, {summary.get('alpha')}")
    check("summary: dataset set and order match the cohort",
          list(summary.get("datasets", {})) == [c[0] for c in COHORT], str(list(summary.get("datasets", {}))))
    classes = {}
    for name, fname, y, g, seed in COHORT:
        s = summary["datasets"][name]
        got = sha256(csv_bytes[name])
        check(f"{name}: {fname} sha256 matches FEASIBILITY.md", got == pins[fname]["sha"], got)
        rec = [v for k, v in receipt_inputs.items() if os.path.basename(k) == fname]
        check(f"{name}: run receipt input sha256 matches the pin", rec == [pins[fname]["sha"]], str(rec))
        df = pd.read_csv(io.BytesIO(csv_bytes[name]))
        check(f"{name}: row count matches FEASIBILITY.md", len(df) == pins[fname]["rows"], f"{len(df)} rows")
        check(f"{name}: seed is {seed}", s.get("seed") == seed, str(s.get("seed")))

        full = full_data(df, y, g)
        fg = s["full_gate"]
        check(f"{name}: full-data gate decision", fg["passes"] == full["passes"], f"recomputed {full['passes']}")
        check(f"{name}: full-data p_min and margin", close(fg["p_min"], full["p_min"]) and close(fg["margin"], full["margin"]),
              f"recomputed p_min {full['p_min']:.6g}, margin {full['margin']:.4f}")
        same_checks = set(fg["checks"]) == set(full["checks"]) and all(close(fg["checks"][k], full["checks"][k]) for k in full["checks"])
        check(f"{name}: full-data precondition p-values ({len(full['checks'])} checks)", same_checks, ", ".join(sorted(full["checks"])))
        check(f"{name}: agreement with the paper's Tea choice",
              s.get("reported_tea_gate_passes") == PAPER_GATE[name] and s.get("full_gate_matches_paper") == (full["passes"] == PAPER_GATE[name]),
              f"gate {full['passes']}, paper {PAPER_GATE[name]}")

        d = draws[name]
        check(f"{name}: {DRAWS} draws numbered 0 to {DRAWS - 1} in file order",
              len(d) == DRAWS and [r.get("draw") for r in d] == list(range(DRAWS)), f"{len(d)} records")
        group_of = df[g].to_numpy()
        want = {lvl: round(FRACTION * int((group_of == lvl).sum())) for lvl in pd.unique(df[g])}
        bad_split = 0
        for r in d:
            rows = r["rows"]
            ok = all(isinstance(i, int) for i in rows) and rows == sorted(set(rows)) and rows and 0 <= rows[0] and rows[-1] < len(df)
            if ok:
                kept = pd.Series(group_of[rows]).value_counts().to_dict()
                ok = all(kept.get(lvl, 0) == k for lvl, k in want.items()) and set(kept) <= set(want)
            bad_split += not ok
        check(f"{name}: every draw keeps round(0.9 n_g) distinct rows per group", bad_split == 0,
              f"{bad_split} of {len(d)} draws fail; per-group sizes {sorted(want.values())}; "
              f"{len({tuple(r['rows']) for r in d})} distinct subsets")
        regen = regenerate(df, g, seed, DRAWS)
        n_diff = sum(r["rows"] != k for r, k in zip(d, regen)) + abs(len(d) - DRAWS)
        check(f"{name}: kept rows regenerate from seed {seed}", n_diff == 0, f"{n_diff} of {DRAWS} draws differ")
        if bad_split:
            classes[name] = None
            continue

        mism = {"passes": 0, "selection_flip": 0, "gated_conclusion_flip": 0, "rank_conclusion_flip": 0}
        worst = 0.0
        rec_draws = []
        for r in d:
            v = recompute_draw(name, df, y, g, tuple(r["rows"]), full)
            rec_draws.append(v)
            for k in mism:
                mism[k] += r.get(k) != v[k]
            worst = max(worst, abs(r["p_min"] - v["p_min"]) / max(abs(v["p_min"]), 1e-300))
        for k, n_bad in mism.items():
            check(f"{name}: per-draw {k} recomputed from kept rows", n_bad == 0, f"{n_bad} of {len(d)} differ")
        check(f"{name}: per-draw p_min recomputed from kept rows", worst <= REL_TOL, f"largest relative difference {worst:.3g}")

        flips = sum(v["selection_flip"] for v in rec_draws)
        lo, hi = clopper_pearson(flips, DRAWS)
        cls = classify(lo, hi)
        classes[name] = cls
        check(f"{name}: selection flip count", s.get("selection_flips") == flips, f"recomputed {flips} of {DRAWS}")
        ok_rate = close(s["selection_flip_rate"], flips / DRAWS) if flips else s["selection_flip_rate"] == 0
        ok_ci = close(s["ci95"][0] + 1, lo + 1) and close(s["ci95"][1], hi)
        check(f"{name}: flip rate and exact 95% interval", ok_rate and ok_ci,
              f"recomputed {flips / DRAWS:.4f}, interval {lo:.4f} to {hi:.4f}")
        check(f"{name}: stability class", s.get("class") == cls, f"recomputed {cls}")
        gated_only = sum(v["gated_conclusion_flip"] and not v["rank_conclusion_flip"] for v in rec_draws)
        rank_only = sum(v["rank_conclusion_flip"] and not v["gated_conclusion_flip"] for v in rec_draws)
        c = s["conclusions"]
        check(f"{name}: conclusion-flip discordant counts",
              (c.get("gated_only"), c.get("rank_only"), c.get("discordant")) == (gated_only, rank_only, gated_only + rank_only),
              f"recomputed {gated_only}, {rank_only}, {gated_only + rank_only}")
        if gated_only + rank_only < FLOOR:
            check(f"{name}: conclusion verdict below the floor of {FLOOR}", c.get("verdict", "").startswith("inconclusive"), c.get("verdict", ""))
        recomputed["datasets"][name] = {
            "selection_flips": flips, "draws": DRAWS, "rate": flips / DRAWS, "ci95": [lo, hi], "class": cls,
            "full_gate_passes": full["passes"], "full_p_min": full["p_min"], "margin": full["margin"],
            "gated_conclusion_flips": sum(v["gated_conclusion_flip"] for v in rec_draws),
            "rank_conclusion_flips": sum(v["rank_conclusion_flip"] for v in rec_draws),
            "discordant": gated_only + rank_only,
            "p_min_median_min_max": [float(np.median([v["p_min"] for v in rec_draws])),
                                     min(v["p_min"] for v in rec_draws), max(v["p_min"] for v in rec_draws)]}

    known = [c for c in classes.values() if c]
    if len(known) == len(COHORT):
        if "unstable" in known:
            primary = "H1 supported"
        elif all(c == "stable" for c in known):
            primary = "H1 refuted"
        else:
            primary = "inconclusive"
        recomputed["primary_endpoint"] = {"classes": classes, "unstable": known.count("unstable"),
                                          "stable": known.count("stable"), "of": len(COHORT), "verdict": primary}
        check("primary endpoint verdict", summary.get("primary", "").startswith(primary), f"recomputed {primary}")
        order = sorted(recomputed["datasets"], key=lambda k: recomputed["datasets"][k]["margin"])
        rates = [recomputed["datasets"][k]["rate"] for k in order]
        mech = {"order_by_margin": order, "smallest_margin_has_highest_rate": rates[0] == max(rates),
                "unstable_margins_below_stable_margins": all(
                    recomputed["datasets"][u]["margin"] < recomputed["datasets"][t]["margin"]
                    for u in order if classes[u] == "unstable" for t in order if classes[t] == "stable")}
        recomputed["mechanism_check"] = mech
        check("mechanism check fields", summary.get("mechanism_check") == mech, json.dumps(mech))
    else:
        check("primary endpoint verdict", False, "not recomputed: a split check failed")
    return checks, recomputed


def rng_stream_note(csv_bytes, draws):
    """The protocol names PCG64 and the seeds but not the call sequence; try three plausible ones."""
    notes = {}
    for name, fname, y, g, seed in COHORT:
        df = pd.read_csv(io.BytesIO(csv_bytes[name]))
        levels = list(pd.unique(df[g]))
        variants = {"choice per group, file order": (levels, "choice"),
                    "choice per group, sorted levels": (sorted(levels), "choice"),
                    "permutation per group, file order": (levels, "perm")}
        hit = []
        for label, (lv, how) in variants.items():
            rng = np.random.default_rng(seed)
            ok = True
            for r in draws[name][:5]:
                keep = []
                for lvl in lv:
                    idx = np.flatnonzero(df[g].to_numpy() == lvl)
                    k = round(FRACTION * len(idx))
                    keep += list(rng.choice(idx, size=k, replace=False) if how == "choice" else rng.permutation(idx)[:k])
                ok &= sorted(int(i) for i in keep) == r["rows"]
            if ok:
                hit.append(label)
        notes[name] = hit or ["none of 3 tried sequences reproduce draws 0 to 4"]
    return notes


def load(run_dir):
    summary = json.load(open(os.path.join(run_dir, "summary.json")))
    draws = {c[0]: [json.loads(line) for line in open(os.path.join(run_dir, f"{c[0]}-draws.jsonl"))] for c in COHORT}
    with gzip.open(os.path.join(run_dir, "receipt.json.gz")) as f:
        receipt = json.load(f)
    csv_bytes = {c[0]: open(os.path.join(DATA, c[1]), "rb").read() for c in COHORT}
    return summary, draws, csv_bytes, receipt


def corruptions(summary, draws, csv_bytes):
    out = []

    def add(name, s=None, d=None, b=None):
        out.append((name, s or summary, d or draws, b or csv_bytes))

    d = copy.deepcopy(draws)
    d["f_test"][0], d["f_test"][1] = d["f_test"][1], d["f_test"][0]
    add("reorder: swap draw records 0 and 1 of f_test", d=d)
    d = copy.deepcopy(draws)
    d["kruskal_wallis"][10]["rows"], d["kruskal_wallis"][11]["rows"] = d["kruskal_wallis"][11]["rows"], d["kruskal_wallis"][10]["rows"]
    add("reorder: swap the kept rows of kruskal_wallis draws 10 and 11, numbering intact", d=d)
    d = copy.deepcopy(draws)
    d["pointbiserial"][5]["p_min"] *= 1.001
    add("score change: pointbiserial draw 5 p_min times 1.001", d=d)
    s = copy.deepcopy(summary)
    s["datasets"]["kruskal_wallis"]["selection_flips"] = 1
    add("score change: kruskal_wallis selection_flips 0 to 1 in summary.json", s=s)
    s = copy.deepcopy(summary)
    s["datasets"]["f_test"]["full_gate"]["checks"]["levene"] += 0.01
    add("score change: f_test full-data Levene p-value plus .01", s=s)
    d = copy.deepcopy(draws)
    df = pd.read_csv(io.BytesIO(csv_bytes["f_test"]))
    rows = d["f_test"][3]["rows"]
    grp = df["trt"].to_numpy()
    dropped = [i for i in range(len(df)) if i not in rows]
    swap_out = rows[0]
    swap_in = next(i for i in dropped if grp[i] == grp[swap_out] and df["response"][i] != df["response"][swap_out])
    d["f_test"][3]["rows"] = sorted([i for i in rows if i != swap_out] + [swap_in])
    add(f"membership change: f_test draw 3 keeps row {swap_in} instead of row {swap_out} (same group)", d=d)
    d = copy.deepcopy(draws)
    d["pointbiserial"][0]["rows"] = d["pointbiserial"][0]["rows"][:-1] + [d["pointbiserial"][0]["rows"][-2]]
    add("membership change: pointbiserial draw 0 repeats a row in place of its last row", d=d)
    d = copy.deepcopy(draws)
    r = d["kruskal_wallis"][7]
    r["passes"], r["selection_flip"] = not r["passes"], not r["selection_flip"]
    add("label flip: kruskal_wallis draw 7 passes and selection_flip inverted", d=d)
    s = copy.deepcopy(summary)
    s["datasets"]["f_test"]["class"] = "unstable"
    add("label flip: f_test class stable to unstable in summary.json", s=s)
    s = copy.deepcopy(summary)
    s["primary"] = "H1 supported: at least one evaluation dataset is unstable"
    add("label flip: primary verdict refuted to supported", s=s)
    b = dict(csv_bytes)
    b["kruskal_wallis"] = csv_bytes["kruskal_wallis"] + b"\n"
    add("hash: one newline byte appended to the soya.csv bytes", b=b)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", default="results/extension/run-1")
    ap.add_argument("--out", default="results/extension-validation.json")
    a = ap.parse_args()
    run_dir = os.path.join(PKG, a.run_dir)
    pins = read_pins()
    summary, draws, csv_bytes, receipt = load(run_dir)
    checks, recomputed = validate(summary, draws, csv_bytes, receipt["input_sha256"], pins)
    tests = []
    for name, s, d, b in corruptions(summary, draws, csv_bytes):
        bad = [c["name"] for c in validate(s, d, b, receipt["input_sha256"], pins)[0] if not c["ok"]]
        tests.append({"name": name, "rejected": bool(bad), "failed_checks": bad})
    inputs = [os.path.join(a.run_dir, f) for f in ("summary.json", "progress.jsonl", "receipt.json.gz")]
    inputs += [os.path.join(a.run_dir, f"{c[0]}-draws.jsonl") for c in COHORT]
    inputs += [os.path.relpath(os.path.join(DATA, c[1]), PKG) for c in COHORT] + ["PROTOCOL.md", "FEASIBILITY.md"]
    record = {
        "validator": "validate/validate_extension.py", "label": "separately implemented local validation",
        "inputs": {p: sha256(open(os.path.join(PKG, p), "rb").read()) for p in inputs},
        "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
        "checks": checks, "corruption_tests": tests, "recomputed": recomputed,
        "informational": {"rng_call_sequence_matches_draws_0_to_4": rng_stream_note(csv_bytes, draws),
                          "rng_call_sequence_note": "PROTOCOL.md fixes PCG64, the seeds and the per-group sizes but not the call order; the regeneration check uses the first candidate that reproduced draws 0 to 4 and then compares all 402 draws",
                          "p_value_tolerance": f"relative {REL_TOL}; booleans and counts exact"},
        "not_covered": ["Tea's Z3 runtime, type checks and bootstrap fallback (PROTOCOL.md Validation scope)"]}
    with open(os.path.join(PKG, a.out), "x") as f:
        json.dump(record, f, indent=1)
    print(f"passed {record['passed']}: {sum(c['ok'] for c in checks)} of {len(checks)} checks ok, "
          f"{sum(t['rejected'] for t in tests)} of {len(tests)} corruptions rejected")


if __name__ == "__main__":
    main()
