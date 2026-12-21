"""Register-matched sensitivity run (Online Resource 1, Tables S4 and S5).

Copies real_networks/ to a temporary directory, sets the number of puskesmas (types RI = inpatient,
RJ = outpatient) in each district instance to the count in docs/register_2015_districts.csv
(Pusat Data dan Informasi, 2016), keeps all locations and the road network, and re-runs
exp_runner.py for three seeds. The results are written to <out>/data/<district>/results.jsonl.

Usage (from the repository root):  python docs/sensitivity_register.py /tmp/sens
Runtime: about 35 minutes on two cores. Freezer results are identical to the originals because a
periodic schedule ignores generation; only forecasting and reporting change.
"""
import csv, json, os, shutil, subprocess, sys
import numpy as np

out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/sens"
os.makedirs(out, exist_ok=True)
dst = os.path.join(out, "rn")
shutil.rmtree(dst, ignore_errors=True)
shutil.copytree("real_networks", dst, ignore=shutil.ignore_patterns("__pycache__"))
reg = {r["district_dir"]: r for r in csv.DictReader(open("docs/register_2015_districts.csv"))}
for d, r in reg.items():
    p = os.path.join(dst, "data", d, "instance_osm.json")
    J = json.load(open(p)); kinds = list(J["kinds"]); srcs = J["srcs"]; N = len(kinds)
    ri, rj = int(r["puskesmas_inpatient"]), int(r["puskesmas_outpatient"])
    need = min(ri + rj, N)
    g = np.random.default_rng(7)
    cur = [i for i, k in enumerate(kinds) if k in ("RI", "RJ")]
    others = [i for i, k in enumerate(kinds) if k not in ("RI", "RJ")]
    pref = [i for i in others if srcs[i] == "kecamatan_proxy"] + \
           g.permutation([i for i in others if srcs[i] != "kecamatan_proxy"]).tolist()
    sel = cur[:need]
    for i in pref:
        if len(sel) >= need:
            break
        sel.append(i)
    new = [("PM" if (k in ("RI", "RJ") and i not in sel) else k) for i, k in enumerate(kinds)]
    for j, i in enumerate(sorted(sel)):
        new[i] = "RI" if j < min(ri, len(sel)) else "RJ"
    J["kinds"] = new
    json.dump(J, open(p, "w"))
    res = os.path.join(dst, "data", d, "results.jsonl")
    if os.path.exists(res):
        os.remove(res)
for d in reg:
    subprocess.run([sys.executable, "exp_runner.py", d, "3"], cwd=dst, check=True)
