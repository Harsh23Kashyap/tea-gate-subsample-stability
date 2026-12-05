"""Check a downloaded draw card against the saved run, the validated hashes and the site data.

Usage, from the package folder: python3 website/tools/check_export.py <draw-card.json>
Exit 0 when every check passes, 1 otherwise. Standard library only.
"""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
REQUIRED = ("schema", "package_version", "data_sha256", "claim_ids", "exported_at", "kind", "dataset", "draw", "rows_total",
            "rows_kept", "removed_rows", "draw_p_min", "draw_gate_passes", "full_p_min", "full_gate_passes", "test_full",
            "test_draw", "selection_flip", "gated_conclusion_flip", "rank_conclusion_flip", "source")


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load_site_data():
    for rel in ("website/dist/data.json", "website/public/data.json"):
        path = os.path.join(PKG, rel)
        if os.path.exists(path):
            with open(path) as f:
                return rel, json.load(f)
    raise SystemExit("no site data.json found; run npm run build in website/")


def check(card):
    problems = [f"missing field {k}" for k in REQUIRED if k not in card]
    if problems:
        return problems
    if card["schema"] != 1 or card["kind"] != "tea-gate-draw-card":
        problems.append("not a tea-gate draw card")
    rel, site = load_site_data()
    body = {k: v for k, v in site.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != site["data_sha256"]:
        problems.append(f"{rel} does not match its own data_sha256")
    if card["data_sha256"] != site["data_sha256"] or card["package_version"] != site["package_version"]:
        problems.append("data_sha256 or package_version differs from the site data")
    with open(os.path.join(PKG, "claims.json")) as f:
        claim_ids = {c["id"] for c in json.load(f)["claims"]}
    missing = [c for c in card["claim_ids"] if c not in claim_ids]
    if missing or not card["claim_ids"]:
        problems.append(f"claim ids not in claims.json: {missing or 'none given'}")
    ds = next((d for d in site["datasets"] if d["key"] == card["dataset"]), None)
    if ds is None:
        return problems + [f"unknown dataset {card['dataset']}"]
    src = card["source"].get("file")
    if src != ds["source"]["file"]:
        return problems + [f"source {src} is not the record for {ds['key']}"]
    with open(os.path.join(PKG, "results", "extension-validation.json")) as f:
        validation = json.load(f)
    digest = sha256(os.path.join(PKG, src))
    if not validation.get("passed") or validation["inputs"].get(src) != digest or card["source"].get("sha256") != digest:
        problems.append(f"{src} hash differs from the validated hash or the card")
    with open(os.path.join(PKG, src)) as f:
        rec = next((json.loads(line) for line in f if json.loads(line)["draw"] == card["draw"]), None)
    if rec is None:
        return problems + [f"draw {card['draw']} not in {src}"]
    if card["rows_total"] != ds["rows"] or card["rows_kept"] != len(rec["rows"]):
        problems.append("row counts differ from the record")
    if sorted(card["removed_rows"]) != sorted(set(range(card["rows_total"])) - set(rec["rows"])):
        problems.append("removed rows are not the complement of the kept rows in the record")
    pairs = {"draw_p_min": "p_min", "draw_gate_passes": "passes", "selection_flip": "selection_flip",
             "gated_conclusion_flip": "gated_conclusion_flip", "rank_conclusion_flip": "rank_conclusion_flip"}
    problems += [f"{k} differs from the record" for k, r in pairs.items() if card[k] != rec[r]]
    with open(os.path.join(PKG, "results", "extension", "run-1", "summary.json")) as f:
        full = json.load(f)["datasets"][ds["key"]]["full_gate"]
    if card["full_p_min"] != full["p_min"] or card["full_gate_passes"] != full["passes"]:
        problems.append("full-data gate differs from summary.json")
    if card["selection_flip"] != (card["draw_gate_passes"] != card["full_gate_passes"]):
        problems.append("selection_flip does not follow from the two gate results")
    for field, passes in (("test_full", card["full_gate_passes"]), ("test_draw", card["draw_gate_passes"])):
        if card[field] != (ds["parametric_test"] if passes else ds["rank_test"]):
            problems.append(f"{field} does not follow from the gate result")
    return problems


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    with open(sys.argv[1]) as f:
        card = json.load(f)
    problems = check(card)
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", f"({card.get('dataset')} draw {card.get('draw')})")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
