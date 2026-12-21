# Changelog

## Unreleased
- Added `check_reproduction.py` (10-second reproduction check), `DATA_DICTIONARY.md`,
  `SHA256SUMS.txt` and `.gitignore`; removed compiled Python caches.
- Finalised `CITATION.cff` and the repository address.
- Added `docs/routing_check.py` and `docs/routing_check.csv`: the simulator's cheapest-insertion plus 2-opt tours compared with an OR-Tools guided-local-search reference (needs `pip install ortools`).

- Added `docs/register_2015_districts.csv`, `docs/sensitivity_register.py`, `docs/sensitivity_register_counts.csv` and `docs/official_data_notes.md`: puskesmas counts from the 2015 Ministry of Health register and a sensitivity run with those counts.

- Added `docs/hospital_daily_total.csv`, `docs/real_daily_series.py` and `docs/fetch_hospital_reports.py`: a public daily hospital waste series and its statistics (Online Resource 1, Table S6).
- Added `docs/robust_gate4.py`, `docs/analyze_gate4.py`, `docs/robust_gate4_oracle.csv`, `docs/robust_gate4_spur_A2.csv`, `docs/robust_gate4_spur_A5.csv` and `docs/gate4_summary.txt`: a clairvoyant (full-information) policy on the twelve real networks, facility-location error (random access distance up to 2 or 5 km), and break-even freezer costs (Online Resource 1, Tables S7–S9).

## v1.1.0
Release accompanying the manuscript.

## v1.0.0
First public release.
