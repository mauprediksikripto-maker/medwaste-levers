"""Summaries for Online Resource 1, Tables S7-S9. Reads real_networks/multi12_long.csv and docs/robust_gate4_*.csv."""
import csv, collections, json, os, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); RN = H + "/../real_networks"
REG = ["bandarlampung","gunungkidul","kapuas","kupang","lampungselatan","lampungtimur","metro","palangkaraya","pesawaran","sleman","sumbatimur","yogyakarta"]
base = collections.defaultdict(dict)
for r in csv.DictReader(open(RN + "/multi12_long.csv")):
    base[(r["region"], r["structure"], int(r["seed"]))][r["scenario"]] = float(r["km_month"])
N = {g: len(json.load(open(f"{RN}/data/{g}/instance_osm.json"))["kinds"]) for g in REG}
# S7: clairvoyant bound vs freezers at 25% (both structures, 10 seeds)
orc = list(csv.DictReader(open(H + "/robust_gate4_oracle.csv")))
print("S7 region, oracle%, freezers25%, report95%, oracle>freezers25 (of 20)")
tot = [0, 0]
for g in REG:
    o, f, rp, w, n = [], [], [], 0, 0
    for r in orc:
        if r["region"] == g:
            b = base[(g, r["structure"], int(r["seed"]))]; c = b["compliant_3day"]
            so = 100 * (1 - float(r["km_month"]) / c); sf = 100 * (1 - b["freezers25_detour"] / c)
            o.append(so); f.append(sf); rp.append(100 * (1 - b["report0.95"] / c)); w += so > sf; n += 1
    tot[0] += w; tot[1] += n
    print(f"{g},{np.mean(o):.1f},{np.mean(f):.1f},{np.mean(rp):.1f},{w}/{n}")
print("total oracle>freezers25", tot, "districts with majority:", )
# S8: location error
for A in (2, 5):
    sp = list(csv.DictReader(open(H + f"/robust_gate4_spur_A{A}.csv")))
    kk = collections.defaultdict(dict)
    for r in sp: kk[(r["region"], int(r["seed"]))][r["scenario"]] = float(r["km_month"])
    print(f"S8 A={A}: region, base f25%, spur f25%, base rep95%, spur rep95%, dfc%, univ cost/3day base->spur")
    wins = n = 0
    for g in REG:
        s = collections.defaultdict(list)
        for k in range(5):
            a = kk[(g, k)]; b = base[(g, "sched", k)]
            s["f"].append(100*(1-a["freezers25_detour"]/a["compliant_3day"])); s["fb"].append(100*(1-b["freezers25_detour"]/b["compliant_3day"]))
            s["r"].append(100*(1-a["report0.95"]/a["compliant_3day"])); s["rb"].append(100*(1-b["report0.95"]/b["compliant_3day"]))
            s["d"].append(100*(1-a["dfc"]/a["compliant_3day"]))
            s["u"].append(100*(a["freezers_all_monthly"]*9000+N[g]*81000)/(a["compliant_3day"]*9000))
            s["ub"].append(100*(b["freezers_all_monthly"]*9000+N[g]*81000)/(b["compliant_3day"]*9000))
            wins += a["freezers25_detour"] < a["report0.95"]; n += 1
        print(f"{g},{np.mean(s['fb']):.1f},{np.mean(s['f']):.1f},{np.mean(s['rb']):.1f},{np.mean(s['r']):.1f},{np.mean(s['d']):.1f},{np.mean(s['ub']):.0f}->{np.mean(s['u']):.0f}")
    print("f25 beats report95:", wins, "of", n)
# S9: break-even freezer-cost multiplier (sched, 10 seeds, means)
d = collections.defaultdict(list)
for (g, st, sd), v in base.items():
    if st == "sched" and g in REG: d[g].append(v)
print("S9 region, x such that universal freezers = 3-day cost; x such that 25% freezers = best non-freezer lever")
for g in REG:
    m = lambda s: np.mean([v[s] for v in d[g]])
    comp = m("compliant_3day") * 9000; best = min(m("report0.95"), m("dfc"), m("truep")) * 9000
    xa = (comp - m("freezers_all_monthly") * 9000) / (N[g] * 81000)
    k25 = round(0.25 * N[g]); x25 = (best - m("freezers25_detour") * 9000) / (k25 * 81000)
    print(f"{g},{xa:.1f},{x25:.1f}")
# S7b: cost of the full-information bound vs universal freezers (freezer cost included), both structures, 10 seeds
oc = {(r["region"], r["structure"], int(r["seed"])): float(r["km_month"]) for r in orc}
print("S7b region, full-information cost % of 3-day, universal freezers cost % of 3-day, runs universal<full-info (of 20)")
c2 = [0, 0]
for g in REG:
    a, u, w, n = [], [], 0, 0
    for st in ("sched", "iid"):
        for k in range(10):
            b = base[(g, st, k)]; c = b["compliant_3day"] * 9000; o = oc[(g, st, k)] * 9000; uu = b["freezers_all_monthly"] * 9000 + N[g] * 81000
            a.append(100 * o / c); u.append(100 * uu / c); w += uu < o; n += 1
    c2[0] += w; c2[1] += n
    print(f"{g},{np.mean(a):.0f},{np.mean(u):.0f},{w}/{n}")
print("universal freezers cheaper than full-information bound:", c2)
