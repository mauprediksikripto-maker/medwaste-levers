# Data dictionary

All raw results are JSON Lines (one run per line). Fields are taken from the scripts that write them.
Distances are in km, costs in IDR, and shares are fractions between 0 and 1 unless stated.

## Common fields

| Field | Meaning |
|---|---|
| `seed` | Random seed of the instance and realisation (see README, Reproduce) |
| `structure` | Generation structure: `iid`, `sched` (fixed service days) or `regime` (busy-quiet) |
| `geo` | Synthetic geography: `R` random, `C` clustered |
| `policy` | Routing policy (for example `periodic`, `point`, `dfc`, `report`, `truep`, `ccrh_*`) |
| `alpha` | Tolerance of the chance constraint; empty when the policy has none |
| `r` | Probability that a facility reports its first bag (reporting lever) |
| `km` | Total distance over the simulated horizon |
| `km_pct` | Distance as a percentage of the periodic baseline without freezers |
| `km_month` | Distance scaled to 30 days |
| `visits` | Number of facility visits |
| `empty` | Share of visits that found no waste |
| `late` | Share of waste episodes collected after the storage limit L |
| `cov` | Share of facilities with a freezer (L = 90 days instead of 2) |
| `rule` | Freezer allocation rule: `none`, `random`, `detour`, `greedy` |
| `freezers` | Number of freezers installed |
| `cost_month` | Monthly cost: km_month x cost per km + freezers x monthly freezer cost |
| `job_key` | Identifier of one job, for example `iid|R|0` or `sched|0` |

## Files

| File | Rows describe | Specific fields |
|---|---|---|
| `synthetic/master_schedule_results.jsonl` | Master-schedule experiment (Sections 6.1-6.2) | `T` days, `N` facilities |
| `synthetic/levers_results.jsonl` | Lever combinations (Sections 6.3-6.5) | `cov`, `rule`, `r` |
| `synthetic/robust_results.jsonl` | Robustness variants (Table 5) | `kind`, `variant` |
| `synthetic/gap_results.jsonl` | Regulation-practice gap (Table 6) | `scenario` (`practice_monthly`, compliant scenarios) |
| `synthetic/truep_results.jsonl`, `ccrh_results.jsonl` | Known-probability and lookahead policies | `lam` (ccrh) |
| `synthetic/cold_results.jsonl` | Share of facilities with cold storage, schedule structure | `cold` (share with L = 90 days) |
| `real_networks/data/<district>/results.jsonl` | Twelve districts, ten seeds, two structures | `scenario` |
| `fleet_and_allocation/shift_results.jsonl` | Shift-limited fleets (Table 10) | `region`, `mode`, `routing`, `vehicles_max`, `vehicles_mean` |
| `fleet_and_allocation/greedy_syn.jsonl` | Greedy freezer allocation on synthetic instances | `cov`, `rule` |

`scenario` values in the district files include `compliant_3day` (periodic collection that meets
L = 2 days) and `practice_monthly` (collection about every 29 days).

## District instances

`real_networks/data/<district>/instance_osm.json`:

| Field | Meaning |
|---|---|
| `names`, `kinds`, `srcs` | Facility name, facility type and source of the location |
| `lat`, `lon` | Coordinates (WGS 84) |
| `depot` | Depot as [lat, lon] |
| `D_km` | Road-distance matrix in km (depot first, then facilities) |
| `fallback_pairs` | Number of facility pairs with no road route, filled by a fallback distance |
| `source`, `area`, `prov`, `cls`, `area_km2` | Provenance, district label, province, class and area |

Facility locations are proxies, not records of any transporter (see README, Data notes).

## Summary tables

CSV files in `synthetic/` and `real_networks/` hold the aggregates behind the manuscript tables.
`real_networks/regions_meta12.csv` lists the twelve districts with facility counts, area, density and
distance statistics.

## Routing check

`docs/routing_check.csv`: `source` (real or syn), `instance`, `tour` (full or sub17: 17 random stops), `stops`, `simulator_km` (cheapest insertion + 2-opt), `reference_km` (OR-Tools guided local search, 2-4 s) and `gap_pct` (simulator relative to reference; negative when the simulator is shorter). Run `python docs/routing_check.py` from the repository root.

## Register check

`docs/register_2015_districts.csv`: per-district puskesmas counts, power source and pustu from the 2015 Ministry of Health register. `docs/sensitivity_register_counts.csv`: puskesmas in the register, in the proxy network before and after matching, and travel saved (%) by forecasting, 95% reporting and freezers at 25% of facilities (fixed service days, three seeds), plus the number of runs (of six) in which those freezers beat 95% reporting.

`docs/hospital_daily_total.csv`: date and total daily weight (kg, all colour-coded categories) from the Kharadi monthly reports, 1,304 days. `docs/real_daily_series.py` prints the statistics of Table S6; `docs/fetch_hospital_reports.py` rebuilds the CSV from the PDFs.

## docs/robust_gate4_oracle.csv, docs/robust_gate4_spur_A2.csv, docs/robust_gate4_spur_A5.csv
One row per run. `kind` is `oracle` (clairvoyant policy, both generation structures, seeds 0-9) or `spur` (location error, fixed service days, seeds 0-4).
`region`, `structure`, `seed` as in `real_networks/multi12_long.csv`; `scenario` is the policy or lever; `km_month` is travel per 30 days; `late` is the share of bags overdue;
`freezers` is the number of freezers; `cost_month` is `km_month` x Rp 9,000 plus `freezers` x Rp 81,000. In the `spur` files each facility is placed a random access distance
(uniform, up to 2 or 5 km; file suffix) from its mapped node, added to every leg that touches it. `docs/gate4_summary.txt` is the output of `docs/analyze_gate4.py`.
