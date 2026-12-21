"""Gate-4 robustness: (A) clairvoyant policy on the 12 real networks; (B) facility-location error.
(A) policy 'oracle' = knows which days waste appears (full-information bound), both structures, seeds 0-9.
(B) proxy-location error: each facility sits a random access distance a_i ~ U(0, A) km off its mapped
    node, so D'_ij = D_ij + a_i + a_j (i != j), D'_0i = D_0i + a_i. Fixed service days, seeds 0-4.
Writes docs/robust_gate4_oracle.csv and docs/robust_gate4_spur_A5.csv (A = 5 km). Run: python docs/robust_gate4.py; for A = 2 km: python docs/robust_gate4.py 2"""
import os, sys, json, csv, multiprocessing as mp
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); RN = os.path.join(HERE, "..", "real_networks")
sys.path.insert(0, RN); import sim3
REGS = ["bandarlampung", "gunungkidul", "kapuas", "kupang", "lampungselatan", "lampungtimur", "metro",
        "palangkaraya", "pesawaran", "sleman", "sumbatimur", "yogyakarta"]
T, DAYS, RP_KM, FZ = 210, 180, 9000, 81000

def build(reg, seed):
    j = json.load(open(f"{RN}/data/{reg}/instance_osm.json")); N = len(j["kinds"]); g = np.random.default_rng(900 + seed)
    base = np.clip(np.array([sim3.TYPES[k][0] for k in j["kinds"]]) * g.uniform(0.7, 1.3, N), 0.02, 0.99)
    return dict(xy=np.c_[j["lon"], j["lat"]], depot=np.array(j["depot"][::-1]), kinds=j["kinds"], base=base,
                prior=np.array([sim3.TYPES[k][0] for k in j["kinds"]]),
                sched_days=[g.choice(7, size=g.integers(1, 3), replace=False) for _ in range(N)],
                L=np.full(N, 2), D=np.array(j["D_km"]))

def withL(i, L): j = dict(i); j["L"] = np.asarray(L); return j

def job(a):
    kind, reg, st, seed, A_KM = a; inst = build(reg, seed); N = len(inst["base"]); rows = []
    def rec(name, res, nfz=0):
        km = res["km"] / DAYS * 30
        rows.append(dict(kind=kind, region=reg, structure=st, seed=seed, scenario=name, km_month=km, late=res["late"],
                         freezers=nfz, cost_month=km * RP_KM + nfz * FZ))
    if kind == "oracle":
        rec("oracle", sim3.simulate(inst, st, "oracle", T, seed)); return rows
    g = np.random.default_rng(5000 + seed); acc = g.uniform(0, A_KM, N)          # km, one way
    D = np.array(inst["D"], float); D = (D + D.T) / 2
    A = np.r_[0.0, acc]; D2 = D + A[:, None] + A[None, :]; np.fill_diagonal(D2, 0); inst["D"] = D2
    rec("compliant_3day", sim3.simulate(inst, st, "periodic", T, seed))
    rec("practice_monthly", sim3.simulate(withL(inst, np.full(N, 29)), st, "periodic", T, seed))
    rec("freezers_all_monthly", sim3.simulate(withL(inst, np.full(N, 29)), st, "periodic", T, seed), N)
    Dm = sim3.dist_matrix(inst); tour = sim3.two_opt(Dm, list(range(N)))
    rank = np.argsort(-np.array([sim3.removal_saving(Dm, tour, i) for i in range(N)]))
    k = int(round(0.25 * N)); L = np.full(N, 2); L[rank[:k]] = 29
    rec("freezers25_detour", sim3.simulate(withL(inst, L), st, "periodic", T, seed), k)
    for pol, r, nm in (("dfc", 0, "dfc"), ("report", 0.95, "report0.95")):
        al = sim3.tune(inst, st, pol, T, seed, r=r)
        rec(nm, sim3.simulate(inst, st, pol, T, seed, alpha=al, r=r))
    return rows

if __name__ == "__main__":
    A = float(sys.argv[1]) if len(sys.argv) > 1 else None      # python robust_gate4.py 2  -> spur run only
    jobs = [] if A else [("oracle", r, s, k, 0) for r in REGS for s in ("sched", "iid") for k in range(10)]
    jobs += [("spur", r, "sched", k, A or 5.0) for r in REGS for k in range(5)]
    jobs.sort(key=lambda a: -len(json.load(open(f"{RN}/data/{a[1]}/instance_osm.json"))["kinds"]))
    out = {"oracle": [], "spur": []}
    with mp.get_context("fork").Pool(2, maxtasksperchild=8) as p:
        for n, rows in enumerate(p.imap_unordered(job, jobs)):
            for r in rows: out[r["kind"]].append(r)
            if n % 20 == 0: print(n, len(jobs), flush=True)
    for k, rows in out.items():
        if not rows: continue
        fn = f"robust_gate4_{k}.csv" if k == "oracle" else f"robust_gate4_spur_A{int(A or 5)}.csv"
        with open(f"{HERE}/{fn}", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print("done")
