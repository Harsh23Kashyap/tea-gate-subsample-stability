"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import csv
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
RUN = "results/extension/run-1"
DATA_DIR = "private/third_party/tea-lang/tests/data"

# Order, files and test names follow PROTOCOL.md (Data, Methods).
DATASETS = [
    {"key": "pointbiserial", "label": "Pointbiserial tutorial", "file": "pbcorr.csv", "outcome": "time", "group": "gender",
     "parametric_test": "Student's t", "rank_test": "Mann-Whitney U"},
    {"key": "f_test", "label": "F-test tutorial", "file": "cholesterol.csv", "outcome": "response", "group": "trt",
     "parametric_test": "one-way F", "rank_test": "Kruskal-Wallis"},
    {"key": "kruskal_wallis", "label": "Kruskal-Wallis tutorial", "file": "soya.csv", "outcome": "Sperm", "group": "Soya",
     "parametric_test": "one-way F", "rank_test": "Kruskal-Wallis"},
]


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def count_rows(path):
    with open(path, newline="") as f:
        return sum(1 for _ in csv.reader(f)) - 1


def project_dataset(meta, summary, validated):
    src = f"{RUN}/{meta['key']}-draws.jsonl"
    digest = sha256(os.path.join(PKG, src))
    assert validated.get(src) == digest, f"{src} is not the validated file"
    n = count_rows(os.path.join(PKG, DATA_DIR, meta["file"]))
    draws = []
    with open(os.path.join(PKG, src)) as f:
        for line in f:
            rec = json.loads(line)
            kept = set(rec["rows"])
            assert len(kept) == len(rec["rows"]) and max(kept) < n
            draws.append({"draw": rec["draw"], "kept": len(kept), "removed": [i for i in range(n) if i not in kept],
                          "p_min": rec["p_min"], "passes": rec["passes"], "selection_flip": rec["selection_flip"],
                          "gated_conclusion_flip": rec["gated_conclusion_flip"], "rank_conclusion_flip": rec["rank_conclusion_flip"]})
    ds = summary["datasets"][meta["key"]]
    return {**meta, "rows": n, "source": {"file": src, "sha256": digest},
            "full_gate": {k: ds["full_gate"][k] for k in ("passes", "p_min", "margin", "checks")},
            "selection_flips": ds["selection_flips"], "class": ds["class"], "draws": draws}


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    validated = {}
    for name in validations:
        with open(os.path.join(PKG, "results", name)) as f:
            rec = json.load(f)
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
        validated.update(rec["inputs"])
    with open(os.path.join(PKG, "claims.json")) as f:
        claims = json.load(f)["claims"]
    with open(os.path.join(PKG, RUN, "summary.json")) as f:
        summary = json.load(f)
    data = {"schema": 1, "package_version": "1.0.0",
            "claims": [{k: c[k] for k in ("id", "text", "label", "evidence", "display_values")} for c in claims],
            "run": {"draws_per_dataset": summary["draws_per_dataset"], "fraction": summary["fraction"], "alpha": summary["alpha"],
                    "summary": {"file": f"{RUN}/summary.json", "sha256": sha256(os.path.join(PKG, RUN, "summary.json"))}},
            "datasets": [project_dataset(m, summary, validated) for m in DATASETS]}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
