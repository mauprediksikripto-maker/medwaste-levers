# Official data used to check the calibration

| Source | What was used | Where |
|---|---|---|
| Pusat Data dan Informasi, Kementerian Kesehatan (2016). *Data Dasar Puskesmas, Kondisi Desember 2015*. https://medbox.org/index.php/dl/5e148832db60a2044c2d3954 | Per-district counts of puskesmas (inpatient/outpatient), power source and puskesmas pembantu (pustu) | `register_2015_districts.csv` |
| Badan Penelitian dan Pengembangan Kesehatan (2020). *Laporan Nasional Puskesmas, Rifaskes 2019*. https://repository.badankebijakan.kemkes.go.id/id/eprint/4390/ | Table 3.1.34 (p. 61): 2,752 of 9,831 puskesmas treat waste on site; East Nusa Tenggara 303 of 374. Table 3.1.38 (p. 65): 5,837 (59.4%) have a temporary hazardous-waste store | cited in the manuscript, Section 7.2 |

`sensitivity_register_counts.csv` holds the results of `sensitivity_register.py` (puskesmas counts set to the register; three seeds, both generation structures). The freezer columns are unchanged by construction.

Limits: the register reports district counts, not coordinates; it dates from 2015; power data are missing for Kapuas and Kupang City; no public pickup log or facility-level daily generation series was found.
