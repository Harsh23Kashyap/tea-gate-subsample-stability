"""Discriminating-power check on the development slice, run before the seal."""
import json
import os
import sys

from scipy import stats

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import teagate  # noqa: E402

HALF_WIDTH_FLOOR = 0.05
STABLE_BOUND = 0.05
POWER = 0.80


def max_half_width(n):
    return max((hi - lo) / 2 for lo, hi in (teagate.clopper_pearson(k, n) for k in range(n + 1)))


def smallest_n(floor):
    n = 300
    while max_half_width(n) > floor:
        n += 1
    return n


def detectable_rate(n):
    """Smallest true flip rate whose exact lower bound clears STABLE_BOUND with probability POWER."""
    k_needed = next(k for k in range(n + 1) if teagate.clopper_pearson(k, n)[0] > STABLE_BOUND)
    f = STABLE_BOUND
    while stats.binom.sf(k_needed - 1, n, f) < POWER:
        f += 0.001
    return k_needed, round(f, 3)


def main(out_path):
    n = smallest_n(HALF_WIDTH_FLOOR)
    k_needed, mde = detectable_rate(n)
    out = {"draws_per_dataset": n, "max_clopper_pearson_half_width": max_half_width(n),
           "flips_needed_for_unstable": k_needed, "detectable_flip_rate_at_80pct_power": mde, "dev_slice": {}}
    for i, name in enumerate(teagate.DEV_SLICE):
        spec = teagate.TUTORIALS[name]
        df = teagate.load(name)
        full, draws = teagate.stability(df, spec["kind"], spec["x"], spec["y"], n_draws=n, seed=7000 + i)
        flips = sum(d["selection_flip"] for d in draws)
        out["dev_slice"][name] = {
            "full_gate_passes": full["passes"], "full_p_min": full["p_min"], "full_margin": full["margin"],
            "selection_flips": flips, "selection_flip_rate": flips / n, "ci95": teagate.clopper_pearson(flips, n),
            "gated_conclusion_flips": sum(d["gated_conclusion_flip"] for d in draws),
            "rank_conclusion_flips": sum(d["rank_conclusion_flip"] for d in draws),
            "discordant_pairs": sum(d["gated_conclusion_flip"] != d["rank_conclusion_flip"] for d in draws)}
    with open(out_path, "x") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
