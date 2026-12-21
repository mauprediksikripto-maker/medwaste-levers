"""Rebuild docs/hospital_daily_total.csv from the monthly PDF reports (needs network and pdftotext).

The reports are at https://www.manipalhospitals.com/kharadi/uploads/bmw/<Mon>_<YY>.pdf (file names vary:
Sept_19, July_2021, June_2021_, ...). Dates mix day-month and month-day formats, so the month is taken from
the file name. The totals add the five weight columns of each report.
Usage: python docs/fetch_hospital_reports.py /tmp/bmw
"""
import csv, datetime as dt, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/bmw"; os.makedirs(out, exist_ok=True)
M3 = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
FULL = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
ALT = {"Sep": ["Sept"], "Jun": ["June"], "Jul": ["July"]}
names = set()
for y in range(18, 22):
    for i, m in enumerate(M3):
        for a in {m, *ALT.get(m, [])}: names |= {f"{a}_{y}", f"{a}_{y}_", f"{a}{y}"}
        names |= {f"{FULL[i]}_20{y}", f"{FULL[i]}_20{y}_", f"{m}_20{y}", f"{FULL[i]}20{y}"}
def get(n):
    f = os.path.join(out, n + ".pdf")
    r = subprocess.run(["curl", "-s", "-m", "25", "-o", f, "-w", "%{http_code}", f"https://www.manipalhospitals.com/kharadi/uploads/bmw/{n}.pdf"], capture_output=True, text=True).stdout
    if r != "200" or open(f, "rb").read(4) != b"%PDF":
        os.path.exists(f) and os.remove(f); return None
    return n
with ThreadPoolExecutor(16) as ex: got = [n for n in ex.map(get, sorted(names)) if n]
mon = {m: i + 1 for i, m in enumerate(M3)}; rows = {}
for n in got:
    p = n.strip("_").split("_"); mo = mon[p[0][:3]] if "_" in n else mon[re.match(r"[A-Za-z]{3}", n).group(0)]
    yy = int(re.search(r"(\d{4}|\d{2})_*$", n).group(1)); yy += 2000 if yy < 100 else 0
    t = subprocess.run(["pdftotext", "-layout", os.path.join(out, n + ".pdf"), "-"], capture_output=True, text=True).stdout
    for line in t.split("\n"):
        q = line.split()
        if len(q) < 6: continue
        a = re.split(r"[-/.]", q[0]); d = None
        if len(a) == 3 and all(x.isdigit() for x in a):
            x, z, w = map(int, a); w += 2000 if w < 100 else 0
            if w == yy and z == mo: d = dt.date(w, z, x)
            elif w == yy and x == mo: d = dt.date(w, x, z)
        elif len(a) == 3 and a[0].isdigit() and a[1][:3].title() in mon and mon[a[1][:3].title()] == mo:
            w = int(a[2]); w += 2000 if w < 100 else 0
            if w == yy: d = dt.date(w, mo, int(a[0]))
        if d is None: continue
        try: rows[d] = sum(float(v) for v in q[1:6])
        except ValueError: pass
with open("docs/hospital_daily_total.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["date", "total_kg"])
    for d in sorted(rows): w.writerow([d.isoformat(), round(rows[d], 3)])
print(len(rows), "days")
