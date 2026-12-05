import json
import os
import sys

import numpy as np
import pandas as pd
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import teagate  # noqa: E402
import run_extension  # noqa: E402


def two_groups(draw):
    rng = np.random.default_rng(1)
    return pd.DataFrame({"g": [0] * 40 + [1] * 40, "y": np.concatenate([draw(rng, 40), draw(rng, 40)])})


def test_gate_passes_on_normal_groups():
    df = two_groups(lambda r, n: r.normal(0, 1, n))
    assert teagate.gate(df, "groups", "g", "y")["passes"]


def test_gate_fails_on_skewed_groups():
    df = two_groups(lambda r, n: r.exponential(1, n) ** 3)
    g = teagate.gate(df, "groups", "g", "y")
    assert not g["passes"] and g["p_min"] <= 0.05


def test_gate_uses_smallest_check():
    df = two_groups(lambda r, n: r.normal(0, 1, n))
    g = teagate.gate(df, "groups", "g", "y")
    assert g["p_min"] == min(g["checks"].values())
    assert len(g["checks"]) == 3


def test_subsample_keeps_ninety_percent_per_group_without_repeats():
    df = pd.DataFrame({"g": [0] * 10 + [1] * 31, "y": np.arange(41.0)})
    sub = teagate.subsample(df, "groups", "g", np.random.default_rng(3), 0.9)
    assert (sub["g"] == 0).sum() == 9 and (sub["g"] == 1).sum() == 28
    assert sub.index.is_unique


def test_stability_is_deterministic_for_a_seed():
    df = two_groups(lambda r, n: r.normal(0, 1, n))
    a = teagate.stability(df, "groups", "g", "y", n_draws=20, seed=5)[1]
    b = teagate.stability(df, "groups", "g", "y", n_draws=20, seed=5)[1]
    assert a == b


def test_clopper_pearson_zero_flips():
    lo, hi = teagate.clopper_pearson(0, 402)
    assert lo == 0.0 and hi == pytest.approx(1 - 0.025 ** (1 / 402))


def test_pinned_hash_is_enforced(tmp_path):
    (tmp_path / "pbcorr.csv").write_text("time,gender,recode\n1,0,0\n")
    with pytest.raises(ValueError):
        teagate.load("pointbiserial", data_dir=str(tmp_path))


def test_runner_refuses_without_seal(tmp_path):
    assert run_extension.preflight(str(tmp_path)) == ["no seal: results/freeze.json is missing"]


def test_runner_refuses_changed_sealed_file(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "PROTOCOL.md").write_text("sealed text\n")
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {"PROTOCOL.md": "0" * 64}}))
    assert run_extension.preflight(str(tmp_path)) == ["changed: PROTOCOL.md"]


def test_runner_refuses_existing_run_dir(tmp_path):
    run_extension.make_run_dir(str(tmp_path), 1)
    with pytest.raises(FileExistsError):
        run_extension.make_run_dir(str(tmp_path), 1)


def test_classify_bounds():
    assert run_extension.classify(0, 402)[0] == "stable"
    assert run_extension.classify(100, 402)[0] == "unstable"
    assert run_extension.classify(20, 402)[0] == "unresolved"


def test_paired_conclusions_floor():
    draws = [{"gated_conclusion_flip": i < 3, "rank_conclusion_flip": False} for i in range(402)]
    assert run_extension.paired_conclusions(draws)["verdict"].startswith("inconclusive")
