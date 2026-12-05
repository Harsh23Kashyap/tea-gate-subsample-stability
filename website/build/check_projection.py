"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")
FIELDS = ("passes", "p_min", "selection_flip", "gated_conclusion_flip", "rank_conclusion_flip")


def main():
    with open(DIST) as f:
        data = json.load(f)
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the projected body")
    with open(os.path.join(PKG, "claims.json")) as f:
        claims = {c["id"]: c for c in json.load(f)["claims"]}
    if len(data["claims"]) != len(claims):
        problems.append(f"{len(data['claims'])} projected claims against {len(claims)} in claims.json")
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif any(src[k] != c[k] for k in ("text", "label", "evidence", "display_values")):
            problems.append(f"claim {c['id']} differs from claims.json")
    with open(os.path.join(PKG, data["run"]["summary"]["file"])) as f:
        summary = json.load(f)
    for key in ("draws_per_dataset", "fraction", "alpha"):
        if data["run"][key] != summary[key]:
            problems.append(f"run.{key} differs from summary.json")
    for ds in data["datasets"]:
        full = summary["datasets"][ds["key"]]
        for key in ("passes", "p_min", "margin", "checks"):
            if ds["full_gate"][key] != full["full_gate"][key]:
                problems.append(f"{ds['key']} full_gate.{key} differs from summary.json")
        if ds["selection_flips"] != full["selection_flips"] or ds["class"] != full["class"]:
            problems.append(f"{ds['key']} flip count or class differs from summary.json")
        with open(os.path.join(PKG, ds["source"]["file"])) as f:
            records = [json.loads(line) for line in f]
        if len(records) != len(ds["draws"]):
            problems.append(f"{ds['key']}: {len(ds['draws'])} projected draws against {len(records)} records")
        for rec, got in zip(records, ds["draws"]):
            kept = set(range(ds["rows"])) - set(got["removed"])
            if rec["draw"] != got["draw"] or sorted(rec["rows"]) != sorted(kept) or got["kept"] != len(rec["rows"]):
                problems.append(f"{ds['key']} draw {rec['draw']}: rows differ")
            for key in FIELDS:
                if rec[key] != got[key]:
                    problems.append(f"{ds['key']} draw {rec['draw']}: {key} differs")
    for p in problems[:20]:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS", f"({sum(len(d['draws']) for d in data['datasets'])} draws, {len(data['claims'])} claims)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
