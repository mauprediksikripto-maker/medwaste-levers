"""Statistics of a public daily biomedical-waste series (Online Resource 1, Table S6).

Input: docs/hospital_daily_total.csv (date, total_kg), the sum of all colour-coded categories in the
monthly reports of Manipal Hospitals Kharadi (Pune), January 2018 to September 2021.
Usage (repository root): python docs/real_daily_series.py
"""
import csv, datetime as dt, collections
import numpy as np

rows = [(dt.date.fromisoformat(r["date"]), float(r["total_kg"])) for r in csv.DictReader(open("docs/hospital_daily_total.csv"))]
rows.sort()
ds = [d for d, _ in rows]; y = np.array([v for _, v in rows]); dow = np.array([d.weekday() for d in ds])
n = len(ds)
print(f"days {n}, {ds[0]} to {ds[-1]}, mean {y.mean():.0f} kg/day, CV {y.std() / y.mean():.2f}")
wk = y[dow < 5].mean(); ratio = [y[dow == k].mean() / wk for k in range(7)]
print("weekday ratios (Mon..Sun):", " ".join(f"{r:.2f}" for r in ratio))
ym = collections.defaultdict(list)
for d, v in rows: ym[(d.year, d.month)].append(v)
mm = np.array([np.mean(v) for _, v in sorted(ym.items())])
print(f"monthly mean CV {mm.std() / mm.mean():.2f}, min {mm.min():.0f}, max {mm.max():.0f}")

def lag_corr(z, L):
    idx = [i for i in range(n - L) if (ds[i + L] - ds[i]).days == L]
    return np.corrcoef(z[idx], z[[i + L for i in idx]])[0, 1]

r_dow = np.array([y[dow == k].mean() for k in range(7)])
z1 = y / r_dow[dow] - 1
print("lag-1 corr, weekday removed:", f"{lag_corr(z1, 1):.2f}", " lags 2,3,7:", " ".join(f"{lag_corr(z1, L):.2f}" for L in (2, 3, 7)))
mon_wk = {}
for key in ym:
    sel = [i for i, d in enumerate(ds) if (d.year, d.month) == key and dow[i] < 5]
    mon_wk[key] = y[sel].mean()
base = np.array([mon_wk[(d.year, d.month)] * ratio[dow[i]] for i, d in enumerate(ds)])
z2 = np.log(y / base)
print("CV after month and weekday removed:", f"{np.std(y / base - 1):.2f}", " lag-1 corr (log):", f"{lag_corr(z2, 1):.2f}",
      " (ratio):", f"{lag_corr(y / base - 1, 1):.2f}")

tr = int(0.6 * n)
rt = np.array([y[:tr][dow[:tr] == k].mean() for k in range(7)])
e1, e2, e3 = [], [], []
for i in range(max(tr, 14), n):
    if (ds[i] - ds[i - 14]).days != 14: continue
    lvl = np.mean([y[j] / rt[dow[j]] for j in range(i - 14, i)])
    e1.append(abs(y[i] - rt[dow[i]]) / y[i]); e2.append(abs(y[i] - rt[dow[i]] * lvl) / y[i]); e3.append(abs(y[i] - y[i - 7]) / y[i])
print(f"held-out MAPE ({len(e1)} days): weekday mean {np.mean(e1):.3f}, weekday x 14-day level {np.mean(e2):.3f}, same weekday last week {np.mean(e3):.3f}")
