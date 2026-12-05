"""Tea's precondition gate, reimplemented from tea-lang commit 9a2e244 (Apache-2.0).

Sources: tea/z3_solver/solver.py (has_normal_distribution, has_groups_normal_distribution,
has_equal_variance) and tea/helpers/evaluateHelperMethods.py (compute_normal_distribution uses
scipy.stats.shapiro, compute_eq_variance uses scipy.stats.levene with its default center).
A check passes when its p-value is greater than alpha, so the gate passes when the smallest
check p-value is greater than alpha.
"""
import hashlib
import math
import os

import numpy as np
import pandas as pd
from scipy import stats

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(PKG, "private", "third_party", "tea-lang", "tests", "data")

TUTORIALS = {
    "pearson": {"file": "statex77.csv", "kind": "correlation", "x": "Illiteracy", "y": "Life Exp",
                "sha256": "760af85b1516bb204161641048974c4160f8d6d71e5e54322c80e178eb44ef02"},
    "students_t": {"file": "UScrime.csv", "kind": "groups", "x": "So", "y": "Prob",
                   "sha256": "b76b9c7c43796ec544ec623ee341c0661558dab91b0d3eb1391cb2e292b40a5e"},
    "pointbiserial": {"file": "pbcorr.csv", "kind": "groups", "x": "gender", "y": "time",
                      "sha256": "cc0f5055d690e563510114376f123983b1eebb578c54ed99c5e3d77158874b95"},
    "f_test": {"file": "cholesterol.csv", "kind": "groups", "x": "trt", "y": "response",
               "sha256": "e456fc24f05cd4b12d24da6e6e7f176e80299b8be63f0e1db414b0a116fbb230"},
    "kruskal_wallis": {"file": "soya.csv", "kind": "groups", "x": "Soya", "y": "Sperm",
                       "sha256": "06aaedfe9b9a7259b5dfb85c25ffe63bc0467bbabdf7e41df1b545b625bae0ec"},
}
DEV_SLICE = ("pearson", "students_t")
EVALUATION_COHORT = ("pointbiserial", "f_test", "kruskal_wallis")


def sha256_file(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load(name, data_dir=DATA_DIR):
    spec = TUTORIALS[name]
    path = os.path.join(data_dir, spec["file"])
    digest = sha256_file(path)
    if digest != spec["sha256"]:
        raise ValueError(f"{spec['file']}: sha256 {digest} does not match the pinned input")
    return pd.read_csv(path)


def groups_of(df, x, y):
    """Values of y split by the levels of x, in order of first appearance (as evals/test_eval.py does)."""
    return [df.loc[df[x] == level, y].to_numpy(dtype=float) for level in df[x].unique()]


def gate_checks(df, kind, x, y):
    """Every precondition p-value Tea checks for the parametric test of this tutorial."""
    if kind == "correlation":
        return {f"shapiro[{x}]": float(stats.shapiro(df[x].to_numpy(dtype=float)).pvalue),
                f"shapiro[{y}]": float(stats.shapiro(df[y].to_numpy(dtype=float)).pvalue)}
    levels = list(df[x].unique())
    groups = groups_of(df, x, y)
    checks = {f"shapiro[{y}|{x}={lvl}]": float(stats.shapiro(g).pvalue) for lvl, g in zip(levels, groups)}
    checks["levene"] = float(stats.levene(*groups).pvalue)
    return checks


def gate(df, kind, x, y, alpha=0.05):
    checks = gate_checks(df, kind, x, y)
    p_min = min(checks.values())
    return {"passes": p_min > alpha, "p_min": p_min, "margin": abs(math.log10(p_min / alpha)), "checks": checks}


def conclusion_tests(df, kind, x, y):
    """p-values of the parametric test and of its rank-based alternative for the same hypothesis."""
    if kind == "correlation":
        a, b = df[x].to_numpy(dtype=float), df[y].to_numpy(dtype=float)
        return float(stats.pearsonr(a, b).pvalue), float(stats.spearmanr(a, b).pvalue)
    groups = groups_of(df, x, y)
    if len(groups) == 2:
        return (float(stats.ttest_ind(groups[0], groups[1]).pvalue),
                float(stats.mannwhitneyu(groups[0], groups[1], alternative="two-sided").pvalue))
    return float(stats.f_oneway(*groups).pvalue), float(stats.kruskal(*groups).pvalue)


def subsample(df, kind, x, rng, fraction):
    """Rows kept without replacement; group designs keep round(fraction * n_g) rows in every group."""
    if kind == "correlation":
        k = round(fraction * len(df))
        return df.iloc[np.sort(rng.choice(len(df), size=k, replace=False))]
    keep = []
    for level in df[x].unique():
        idx = np.flatnonzero((df[x] == level).to_numpy())
        keep.append(rng.choice(idx, size=round(fraction * len(idx)), replace=False))
    return df.iloc[np.sort(np.concatenate(keep))]


def stability(df, kind, x, y, n_draws, seed, fraction=0.9, alpha=0.05):
    """Gate decision and conclusions on n_draws subsamples, compared with the full-data decision."""
    full = gate(df, kind, x, y, alpha)
    p_par, p_rank = conclusion_tests(df, kind, x, y)
    full_gated = (p_par if full["passes"] else p_rank) < alpha
    full_rank = p_rank < alpha
    rng = np.random.Generator(np.random.PCG64(seed))
    draws = []
    for i in range(n_draws):
        sub = subsample(df, kind, x, rng, fraction)
        g = gate(sub, kind, x, y, alpha)
        sp_par, sp_rank = conclusion_tests(sub, kind, x, y)
        gated_sig = (sp_par if g["passes"] else sp_rank) < alpha
        draws.append({"draw": i, "rows": [int(r) for r in sub.index], "passes": g["passes"], "p_min": g["p_min"],
                      "selection_flip": g["passes"] != full["passes"],
                      "gated_conclusion_flip": gated_sig != full_gated,
                      "rank_conclusion_flip": (sp_rank < alpha) != full_rank})
    return full, draws


def clopper_pearson(k, n, level=0.95):
    a = 1 - level
    lo = 0.0 if k == 0 else float(stats.beta.ppf(a / 2, k, n - k + 1))
    hi = 1.0 if k == n else float(stats.beta.ppf(1 - a / 2, k + 1, n - k))
    return lo, hi
