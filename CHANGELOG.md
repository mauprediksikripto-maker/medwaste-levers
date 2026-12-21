# Changelog

## Unreleased
- Added `check_reproduction.py` (10-second reproduction check), `DATA_DICTIONARY.md`,
  `SHA256SUMS.txt` and `.gitignore`; removed compiled Python caches.
- Finalised `CITATION.cff` and the repository address.
- Added `docs/routing_check.py` and `docs/routing_check.csv`: the simulator's cheapest-insertion plus 2-opt tours compared with an OR-Tools guided-local-search reference (needs `pip install ortools`).

- Added `docs/register_2015_districts.csv`, `docs/sensitivity_register.py`, `docs/sensitivity_register_counts.csv` and `docs/official_data_notes.md`: puskesmas counts from the 2015 Ministry of Health register and a sensitivity run with those counts.

- Added `docs/hospital_daily_total.csv`, `docs/real_daily_series.py` and `docs/fetch_hospital_reports.py`: a public daily hospital waste series and its statistics (Online Resource 1, Table S6).

## v1.1.0
Release accompanying the manuscript.

## v1.0.0
First public release.
