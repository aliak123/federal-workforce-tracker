# Federal Workforce Recovery Tracker, 2024–2026

Which federal occupations regained staffing after the 2025 workforce reductions, which did not, and which still record more exits than external hires. Built from the Office of Personnel Management's public Federal Workforce Data (release 1.18.0, downloaded December 11, 2026).

- **Interactive tracker:** https://aliak123.github.io/federal-workforce-tracker/
- **Two-page brief:** [brief/Recovery_Without_Restoration_Brief_v1.2.pdf](brief/Recovery_Without_Restoration_Brief_v1.2.pdf)
- **Methods (counting rules):** [rules.md](rules.md)
- **Data behind the tracker (CSV):** [data/](data/)
- **Reproduce every number:** [reproduce/](reproduce/) holds the scripts, a manifest of every OPM file with its SHA-256 hash, and the intermediate data. Starting from the intermediate data, the scripts regenerate every output file exactly.

## Key numbers (version 1.2)

- Employees recorded in OPM's data: 2,313,562 in October 2024 and 2,020,602 in October 2026 (12.7% fewer).
- External hires per exit, January to October: 1.46 in 2024, 0.31 in 2025 and 0.96 in 2026. Hiring in 2026 was 26% below the same months of 2024.
- Of 236 large occupational groups, 122 recorded fewer external hires than exits in 2026, and 62.3% of their October 2024 employment was in groups at least 10% below their earlier staffing.

## Read with care

OPM's data cover federal civilian employees of the executive branch except the Postal Service, the intelligence agencies and a few other organizations. For 2025 to 2026, employment and personnel-action records leave 1.59% of employment unexplained, mostly in the Department of Defense, where OPM has documented recent reporting gaps. The tracker's cautions and [rules.md](rules.md) explain each check.

## How to cite

Akram, A. (2026). *Federal Workforce Recovery Tracker, 2024–2026* (Version 1.2) [Data set and code]. https://github.com/aliak123/federal-workforce-tracker

## Author

Ali Akram, Data Scientist, Workforce Analytics, Minneapolis, Minnesota. ORCID [0009-0004-2728-4127](https://orcid.org/0009-0004-2728-4127).
