# Federal Workforce Recovery Tracker, 2024–2026

Occupational staffing changes and recorded external hiring and departure patterns following the 2025 federal workforce reductions. Built from the Office of Personnel Management's public Federal Workforce Data (release 1.18.0, downloaded December 11, 2026).

- **Interactive tracker:** https://federalworkforcetracker.org/
- **Archived releases and citation (Zenodo):** https://doi.org/10.5281/zenodo.25137057
- **Two-page brief:** [brief/Recovery_Without_Restoration_Brief_v1.2.1.pdf](brief/Recovery_Without_Restoration_Brief_v1.2.1.pdf)
- **Methods (counting rules):** [rules.md](rules.md)
- **Data behind the tracker (CSV):** [data/](data/)
- **Timing sensitivity (report vs effective month):** [data/timing_sensitivity.csv](data/timing_sensitivity.csv)
- **Source-data inventory:** [manifest.csv](manifest.csv)
- **Original report-month analysis and instructions:** [reproduce/](reproduce/)
- **Reproducible report-versus-effective-month check:** [timing_review/](timing_review/)

Not an official U.S. government website.

## Key numbers (version 1.2.1)

- External hires reported in January–October increased 81.6% in 2026 compared with the same reporting months in 2025, yet 219 of 236 large occupational groups (at least 1,000 employees in October 2024) remained below their October 2024 staffing.
- Employees recorded in OPM's data: 2,313,562 in October 2024 and 2,020,602 in October 2026 (12.7% fewer).
- External hires per exit by report month, January to October: 1.46 in 2024, 0.31 in 2025 and 0.96 in 2026. Hiring in 2026 was 26% below the same months of 2024.
- Of 236 large occupational groups, 122 recorded fewer external hires than exits in January–October 2026 reporting files, and 62.3% of their October 2024 employment was in groups at least 10% below their earlier staffing.

## Timing sensitivity

The eight original analytical CSVs and the main dashboard flow displays use the month in each OPM file name. Of the external hires and exits reported in January–October 2026, 49,600 took effect before 2026. Counting by effective month across the 68 available files yields:

| January–October | Report-month hires / exits | Effective-month hires / exits |
|---|---:|---:|
| 2024 | 226,926 / 155,370 (1.46) | 224,716 / 152,446 (1.47) |
| 2025 | 92,916 / 295,218 (0.31) | 100,120 / 318,915 (0.31) |
| 2026 | 168,726 / 175,591 (0.96) | 155,560 / 139,157 (1.12) |

The effective-month 2026 count of large groups with fewer hires than exits is 107, compared with 122 by report month. Later reports can add actions to earlier effective months; 2026 is particularly provisional. Of the 219 groups below October 2024 staffing, 99 recorded hires at or above exits by report month, compared with 113 by effective month. The snapshot findings do not change. See [rules.md](rules.md) and the new timing CSV for details.

## Read with care

OPM's data cover federal civilian employees of the executive branch except the Postal Service, the intelligence agencies and a few other organizations. For 2025 to 2026, employment and personnel-action records leave 1.59% of employment unexplained, mostly in the Department of Defense, where OPM has documented recent reporting gaps. The tracker's cautions and [rules.md](rules.md) explain each check.

## How to cite

Latest release (version 1.2.1):

Akram, A. (2026). *Federal Workforce Recovery Tracker, 2024–2026* (Version 1.2.1) [Dataset]. Zenodo. https://doi.org/10.5281/zenodo.25138713

All releases: https://doi.org/10.5281/zenodo.25137057

Interactive dashboard: https://federalworkforcetracker.org/

## Author

Ali Akram, Data Scientist, Workforce Analytics, Minneapolis, Minnesota. ORCID [0009-0004-2728-4127](https://orcid.org/0009-0004-2728-4127).

## Contact

Questions, corrections and feedback: [contact@federalworkforcetracker.org](mailto:contact@federalworkforcetracker.org).

## Permitted use

The published analytical data, statistics and findings may be used with attribution, including in reports, publications, scorecards, dashboards and institutional decision-support tools, for commercial or noncommercial purposes. Other reproduction, modification or redistribution of original copyrighted dashboard, code or complete written materials requires permission except as permitted by law. These terms do not restrict public-domain government data, uncopyrightable facts or third-party materials. See the Zenodo record for the full terms.
