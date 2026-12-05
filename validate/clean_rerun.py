"""Clean rerun of the sealed extension into a new folder, compared exactly with run 1.

Same locked environment (environment/.venv, no rebuild). Bytecode is off: the interpreter runs with
-B and PYTHONDONTWRITEBYTECODE=1, and PYTHONPYCACHEPREFIX points at a new empty folder, so the
existing __pycache__ folders are not read. The runner is executed as a subprocess, never imported.
PROTOCOL.md "Rerun tolerance": flip counts, classes and conclusion counts must match exactly; this
script also requires every other summary field and every per-draw file to match exactly.

Usage (from the toolkit folder):
  python3 -m prt heavy -- <pkg>/environment/.venv/bin/python -B <pkg>/validate/clean_rerun.py
"""
import gzip
import hashlib
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit"))
from prt import integrity  # noqa: E402

ORIG = os.path.join(PKG, "results", "extension", "run-1")
NEW = os.path.join(PKG, "results", "rerun", "run-1")
PREFIX = os.path.join(PKG, "results", "rerun", "empty-pycache-prefix")
PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
RUNNER = os.path.join(PKG, "scripts", "run_extension.py")
DATA = os.path.join(PKG, "private", "third_party", "tea-lang", "tests", "data")
NAMES = ["pointbiserial", "f_test", "kruskal_wallis"]
FILES = ["pbcorr.csv", "cholesterol.csv", "soya.csv"]


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def leaves(obj, prefix=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from leaves(v, f"{prefix}.{k}" if prefix else k)
    elif isinstance(obj, list) and any(isinstance(v, (dict, list)) for v in obj):
        for i, v in enumerate(obj):
            yield from leaves(v, f"{prefix}[{i}]")
    else:
        yield prefix, obj


def main():
    problems = integrity.check_seal(PKG)
    if problems:
        sys.exit("refusing to rerun, seal check failed: " + "; ".join(problems))
    os.makedirs(os.path.dirname(NEW), exist_ok=True)
    os.mkdir(NEW)
    os.mkdir(PREFIX)
    env = {"PATH": "/usr/bin:/bin", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPYCACHEPREFIX": PREFIX}
    cmd = [PY, "-B", RUNNER, "--inner", NEW]
    rec = integrity.run_with_receipt(cmd, os.path.join(NEW, "receipt.json.gz"), cwd=PKG, timeout=3600,
                                     env=env, inputs=[os.path.join(DATA, f) for f in FILES])
    pyc_written = sum(len(fs) for _, _, fs in os.walk(PREFIX))
    with gzip.open(os.path.join(ORIG, "receipt.json.gz")) as f:
        old = json.load(f)

    differences, compared = [], []
    if rec["returncode"] != 0:
        differences.append(f"rerun exited {rec['returncode']}: {rec['stderr'][-400:]}")
    for field in ("returncode", "timed_out", "stdout", "stderr"):
        compared.append(f"receipt.{field}")
        if rec[field] != old[field]:
            differences.append(f"receipt.{field}: {old[field]!r} vs {rec[field]!r}")
    compared.append("receipt.input_sha256")
    if sorted(rec["input_sha256"].values()) != sorted(old["input_sha256"].values()):
        differences.append("receipt.input_sha256 differs")

    if os.path.exists(os.path.join(NEW, "summary.json")):
        a = dict(leaves(json.load(open(os.path.join(ORIG, "summary.json")))))
        b = dict(leaves(json.load(open(os.path.join(NEW, "summary.json")))))
        for path in sorted(set(a) | set(b)):
            compared.append(f"summary.json:{path}")
            if a.get(path, "<missing>") != b.get(path, "<missing>"):
                differences.append(f"summary.json:{path}: {a.get(path, '<missing>')!r} vs {b.get(path, '<missing>')!r}")
    for fname in [f"{n}-draws.jsonl" for n in NAMES] + ["progress.jsonl"]:
        compared.append(f"{fname} (sha256, every line)")
        p_old, p_new = os.path.join(ORIG, fname), os.path.join(NEW, fname)
        if not os.path.exists(p_new):
            differences.append(f"{fname}: missing from the rerun")
        elif sha(p_old) != sha(p_new):
            lines = sum(x != y for x, y in zip(open(p_old), open(p_new)))
            differences.append(f"{fname}: sha256 differs, {lines} lines differ")

    record = {
        "label": "clean rerun",
        "environment": ("same locked environment/.venv built from environment/uv.lock "
                        f"(sha256 {sha(os.path.join(PKG, 'environment', 'uv.lock'))}), no rebuild; "
                        "python -B, PYTHONDONTWRITEBYTECODE=1, PYTHONPYCACHEPREFIX set to a new empty folder "
                        "so existing __pycache__ is not read, PATH=/usr/bin:/bin and no other variables"),
        "commands": [
            "cd ../../toolkit && python3 -m prt heavy -- "
            f"{PY} -B {os.path.abspath(__file__)}",
            " ".join(cmd)],
        "original": os.path.relpath(ORIG, PKG), "rerun": os.path.relpath(NEW, PKG),
        "compared": compared,
        "excluded_fields": ["receipt.seconds (timing)", "receipt.cmd and receipt.cwd (output folder path)",
                            "receipt.input_sha256 keys (paths; values are compared)"],
        "tolerances": {"selection_flips, class, conclusions": "exact (PROTOCOL.md Rerun tolerance)",
                       "every other summary.json field": "exact",
                       "per-draw JSONL and progress.jsonl": "byte-identical"},
        "matched": not differences, "differences": differences,
        "rerun_seconds": rec["seconds"], "original_seconds": old["seconds"],
        "bytecode_files_written_under_prefix": pyc_written,
    }
    with integrity.open_new(os.path.join(PKG, "results", "rerun.json")) as f:
        json.dump(record, f, indent=1)
    print(f"matched {record['matched']}: {len(compared)} fields or files compared, {len(differences)} differences, "
          f"rerun {rec['seconds']} s")


if __name__ == "__main__":
    main()
