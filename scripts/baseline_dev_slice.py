"""Replay Table 3 of Tea (arXiv 1904.05387v1) on the development slice and write one result file."""
import json
import os
import sys

import scipy
from scipy import stats

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import teagate  # noqa: E402

REPORTED = {
    "pearson": {"pearson": "6.96925e-06", "kendall": "2.04198e-05", "spearman": "2.83575e-05", "gate_passes": False},
    "students_t": {"students_t": ".00012", "mannwhitney_u": "9.27319e-05", "welchs_t": ".00065", "gate_passes": True},
}


def agrees(ours, printed):
    if "e" in printed:
        return float(f"{ours:.5e}") == float(printed)
    decimals = len(printed.split(".")[1])
    return round(ours, decimals) == float(printed)


def main(out_path):
    rows = {}
    df = teagate.load("pearson")
    a, b = df["Illiteracy"].to_numpy(dtype=float), df["Life Exp"].to_numpy(dtype=float)
    rows["pearson"] = {"pearson": float(stats.pearsonr(a, b).pvalue), "kendall": float(stats.kendalltau(a, b).pvalue),
                       "spearman": float(stats.spearmanr(a, b).pvalue)}
    df2 = teagate.load("students_t")
    g0, g1 = teagate.groups_of(df2, "So", "Prob")
    mw_two = float(stats.mannwhitneyu(g0, g1, alternative="two-sided").pvalue)
    rows["students_t"] = {"students_t": float(stats.ttest_ind(g0, g1).pvalue), "mannwhitney_u": mw_two,
                          "welchs_t": float(stats.ttest_ind(g0, g1, equal_var=False).pvalue),
                          "mannwhitney_u_half_two_sided": mw_two / 2}
    result = {"scipy": scipy.__version__, "tutorials": {}}
    for name, frame in (("pearson", df), ("students_t", df2)):
        spec = teagate.TUTORIALS[name]
        g = teagate.gate(frame, spec["kind"], spec["x"], spec["y"])
        checks = []
        for key, printed in REPORTED[name].items():
            if key == "gate_passes":
                continue
            ours = rows[name][key]
            ok = agrees(ours, printed)
            entry = {"test": key, "reported": printed, "ours": ours, "agrees": ok}
            if key == "mannwhitney_u" and not ok:
                entry["agrees_after_halving"] = agrees(ours / 2, printed)
            checks.append(entry)
        result["tutorials"][name] = {"p_values": checks, "gate": g, "gate_reported_passes": REPORTED[name]["gate_passes"],
                                     "gate_agrees": g["passes"] == REPORTED[name]["gate_passes"], "extra": rows[name]}
    with open(out_path, "x") as f:
        json.dump(result, f, indent=1)
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
