# Analysis rules — Federal Workforce Recovery Tracker, version 1.2.1

These analytical rules document the definitions, data coverage, calculations and validation checks used for the Federal Workforce Recovery Tracker.

## 1. Data

- Source: U.S. Office of Personnel Management, Federal Workforce Data (https://data.opm.gov), release 1.18.0.
- Downloaded 11 December 2026, U.S. Central Time. OPM's file names carry the UTC date stamp 2026-12-12.
- Employment snapshots: October 2024, October 2025, October 2026 (one row per employee).
- Personnel-action files: every monthly accession file and separation file, January 2024 to October 2026 (34 months each, no gaps), plus the September files of 2020 to 2023 for reference only.
- Every file is listed with its OPM version number, size and SHA-256 hash in `manifest.csv`.
- OPM revises earlier months. All figures refer to this download.
- Coverage: OPM's data cover federal civilian employees of the executive branch except the U.S. Postal Service, the intelligence agencies (CIA, NSA, DIA, NGA and ODNI) and a few other organizations, plus a few legislative and judicial branch bodies. All counts describe this covered workforce, not all federal employment.

## 2. What is counted

- Every record is counted. No record is dropped for a missing field. A blank occupation code is labeled "occupation not reported" (UNKNOWN); every snapshot record is kept in totals.
- Each file's `count` column equals 1 on every row (checked). Totals equal raw row counts (checked: 1,523,592 personnel-action records, of which 1,330,462 fall in January 2024 to October 2026 and 193,130 in the September 2020 to 2023 reference files).
- **External hire**: accession category beginning "NEW HIRE" (competitive, excepted or Senior Executive Service appointment). Transfers in are excluded. The accession files contain only these three new-hire categories and two transfer-in categories. OPM's new-hire categories include reinstatements of former federal employees; restorations and returns to duty are not accessions. OPM records some moves between agencies (for example, out of excepted-service positions) as new hires, so recorded transfers out exceed transfers in; section 7 reports the effect.
- **Exit**: any separation except those beginning "TRANSFER OUT". Quits, retirements, reductions in force, terminations and other separations are included.
- **Transfers** in and out are counted separately and used only in the stock-flow reconciliation.
- **DRP exit**: separation with `drp_indicator = Y`.

## 3. Windows

- Main flow statistics use January to October of each year (2024, 2025, 2026), assigning each action to the report month in the source file name, not its effective month. All eight original analytical CSVs retain this convention, as do the main charts, tables, stock-flow checks and skill-index ratios.
- Staffing comparisons use same-month snapshots: October 2024 versus October 2026.
- "Recent months" means July to October, compared with July to October 2024.
- Snapshots are never added together. Ratios are not reported when exits are zero.

## 4. Occupational groups

- The unit is the occupational series (for example 0610, Nurse).
- Series 0456 (Wildland Fire Management) and 0462 (Forestry Technician) are combined into one group because a reclassification moved positions between them during the study period.
- Code `000*` (invalid occupation code) and UNKNOWN (occupation not reported) are kept in all governmentwide and department totals and excluded from occupation-level rankings and statistics.
- **Large groups**: October 2024 employment of at least 1,000. Result: 236 groups, 95.1% of October 2024 employment.

## 5. Measures

- **Staffing index**: October 2026 employment ÷ October 2024 employment × 100.
- **Replacement ratio** (hires per exit): external hires ÷ exits in the same window.
- **Status** (dashboard): staffing below baseline (index < 100) or at or above it, combined with 2026 external hires below exits (replacement ratio < 1: "exits exceed external hires") or not ("hires at or above exits"). The second part describes personnel flows, not a change in headcount.
- **Pooled ratios**: ratios for sets of groups (exemption-related versus other groups, skill-index quartiles) are total external hires ÷ total exits across the set, not averages of the groups' own ratios.
- **Shares of hires**: the exemption-related share of external hires uses the 235 groups in the exemption comparison as its base. The share of all recorded external hires governmentwide is reported alongside it.
- **Exemption-related classification**: the 30 occupational series whose principal function falls within the January 2025 hiring-freeze exemption categories, taken unchanged from the companion study. This is an analytical classification by occupation, not a record of which positions were formally exempted. The combined wildland fire group is classed "mixed" and left out of the exemption comparison. A narrower variant counts the 16 clinical series as exemption-related only at the Department of Veterans Affairs.

## 6. Skill index

- Built from the October 2024 snapshot for each large group: share with a bachelor's degree or higher (among records with education reported), share in OPM-designated STEM occupations, and the logarithm of mean annualized adjusted basic pay (among records with pay reported).
- Each component is standardized (mean 0, standard deviation 1) across the groups that have it; the index is the mean of the standardized components.
- Main version: three components, for the 219 groups with any pay reported. 17 large groups have pay redacted for every employee and are excluded from this version.
- Robustness versions: (a) three components, only groups with pay reported for at least 50% of employees (132 groups); (b) two components (education and STEM), all 236 groups.
- Pay-reporting coverage is published for every group.
- Correlations are Spearman rank correlations across groups.

## 7. Reconciliation and sensitivity checks

- Stock-flow identity: change in employment between October snapshots compared with recorded hires + transfers in − exits − transfers out over November to October. The October-to-September window is also reported.
- The unexplained residual is reported governmentwide, by department and, for Defense, by component.
- Sensitivity checks: excluding Defense and Agriculture from all periods; excluding the Army from snapshots; allocating exits with no reported occupation to occupations within each department in proportion to recorded exits.
- Illustrative scenarios for the unexplained 2025–26 difference, not statistical bounds, because its timing and nature are unknown: (a) ten-twelfths of it as exits in January–October 2026; (b) all of it as exits in January–October 2026; (c) all of it as employees missing from the October 2026 snapshot.
- Transfer-coding check: for each January–October window, the difference between recorded transfers out and transfers in is removed from external hires.
- Defense data gaps: OPM's release notes (releases 1.17.0 and 1.18.0) report about 10,000 Army records missing from September 2026 status data and about 1,700 missing September 2026 personnel actions from a Defense data provider. They do not establish that October 2026 data are affected, so the Army reconciliation difference is treated as consistent with, not equal to, those gaps.

### Effective-month sensitivity (added in v1.2.1)

Recount the 68 monthly accession and separation files (1,330,462 rows including transfers) using the same action definitions in section 2 and the same occupational mapping. For the report-month measure, select rows by the YYYYMM in the file name; for the effective-month alternative, select rows by `personnel_action_effective_date_yyyymm` within January–October of each target year, across all available files. Do not add the historical September-only reference files. All selected external-hire and exit records have six-digit effective months and none are later than their report month. Transfer records remain excluded from both measures. No new employment snapshot is used. The 236 large-group roster remains fixed to October 2024; zero exits produce an undefined ratio.

| Window | Report hires | Report exits | Ratio | Effective hires | Effective exits | Ratio |
|---|---:|---:|---:|---:|---:|---:|
| Jan–Oct 2024 | 226,926 | 155,370 | 1.46 | 224,716 | 152,446 | 1.47 |
| Jan–Oct 2025 | 92,916 | 295,218 | 0.31 | 100,120 | 318,915 | 0.31 |
| Jan–Oct 2026 | 168,726 | 175,591 | 0.96 | 155,560 | 139,157 | 1.12 |

In the 2026 report window, 13,166 external hires and 36,434 exits took effect before 2026. The effective-month alternative finds 107 large groups with hires below exits (122 by report month); 106 of those groups remain below October 2024 staffing (120 by report month). Among the 219 groups below baseline, 113 have effective-month hires at or above exits (99 by report month). The 219-group snapshot count is unchanged. For series 0512 (Internal Revenue Agent), the report-month counts are 3 hires and 611 exits; the effective-month counts are 1 hire and 348 exits. For 1169 (Internal Revenue Officer), those counts are 4/268 and 0/126. These are recorded actions, not proof of a complete census of all actual hiring.

The effective-month window is not equally mature across years: later reporting files contribute records to earlier effective months in 2024 and 2025; reports after October 2026 are unavailable. August–October 2026 personnel-action files are version 1 in this download. Both methods are subject to future revisions. The timing analysis does not adjust for missing occupations, transfer miscoding or stock-flow residuals; these remain separate sensitivities. The published timing comparison covers the workforce total and each of the 236 large groups for all three years. It is not a replacement for the original flow series.

## 8. Rounding

- Ratios to two decimals; percentages and indices to one decimal; counts exact.
- The data files behind the dashboard keep four decimals for indices and ratios, so every displayed figure is rounded from the full value.
- The dashboard, practitioner brief and companion analytical materials use the same underlying statistical outputs.

## 9. Published resources

- [Interactive tracker](https://federalworkforcetracker.org/)
- [Practitioner brief](brief/Recovery_Without_Restoration_Brief_v1.2.1.pdf)
- [Dashboard datasets](data/)
- [Source-data inventory](manifest.csv)
- [Archived OPM source files](https://github.com/aliak123/opm_employment_2024-2026/releases/tag/v2)

- [Timing sensitivity CSV](data/timing_sensitivity.csv)
- [Zenodo releases](https://doi.org/10.5281/zenodo.25137057)
