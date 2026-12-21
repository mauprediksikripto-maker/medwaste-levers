"""Quick reproduction check (about 10 s).

Re-runs district `metro` for seed 0 in a temporary copy of real_networks/ and compares every
result row with the stored raw results (real_networks/data/metro/results.jsonl).
Prints OK and exits with 0 if all km_month, late and cost_month values agree to 1e-6 (relative).

Usage:  python check_reproduction.py
"""
import json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "real_networks")
KEYS = ("km_month", "late", "cost_month")


def rows(path):
    return [json.loads(line) for line in open(path)]


def ident(r):
    return (r["job_key"], r["scenario"], r.get("alpha"))


with tempfile.TemporaryDirectory() as tmp:
    work = os.path.join(tmp, "real_networks")
    shutil.copytree(SRC, work, ignore=shutil.ignore_patterns("__pycache__"))
    res = os.path.join(work, "data", "metro", "results.jsonl")
    os.remove(res)
    subprocess.run([sys.executable, "exp_runner.py", "metro", "1"], cwd=work, check=True)
    new = rows(res)
    old = {ident(r): r for r in rows(os.path.join(SRC, "data", "metro", "results.jsonl"))}

bad = 0
for r in new:
    o = old.get(ident(r))
    if o is None:
        print("missing in stored results:", ident(r)); bad += 1; continue
    for k in KEYS:
        if abs(o[k] - r[k]) > 1e-6 * max(1.0, abs(o[k])):
            print("mismatch", ident(r), k, o[k], r[k]); bad += 1
print(f"compared {len(new)} rows, {bad} problems")
print("OK" if bad == 0 else "FAILED")
sys.exit(1 if bad else 0)
