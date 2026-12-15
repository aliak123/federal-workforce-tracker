# Which staffing signals depend on the date we count?

**A reproducibility check for Federal Workforce Recovery Tracker v1.2.1.**
This is a new, retrospective implementation of the timing comparison, not the original tracker code, an outside review, or a replication with independent source data. It was prepared with AI-assisted development and recomputes results from the archived monthly OPM personnel-action records. The statistics describe OPM-covered actions, not individuals, vacancies, staffing needs or lost skills.

## Run locally

1. Put `reference.json` and `timing_review.py` together. Use Python 3.10 or later. No packages, network calls or credentials are required to run the script.
2. Obtain the personnel-action ZIP (`flows_2024_2026.zip`, or your local copy under another name) from the [source archive identified in the tracker rules](https://github.com/aliak123/opm_employment_2024-2026/releases/tag/v2). Keep it zipped. Do not use the smaller processed data download as the input. The script checks the exact file versions by SHA-256; newer OPM downloads may differ.
3. From this directory run:

    python timing_review.py "/path/to/flows_2024_2026.zip"

On systems where Python 3 is invoked as `python3`, use that instead. See `example_output.txt` for a reference run. The script reads the ZIP in memory one monthly file at a time. It does not write personnel records. The archive is not included.

## What to inspect

- Use the January through October window in each of 2024, 2025 and 2026. Count an accession whose category begins NEW HIRE as an external hire; exclude separations whose category begins TRANSFER OUT. These are the release's operational definitions. Do not equate external hires with specific backfills.
- For **report month**, count actions in files labeled January through October of the year. For **effective month**, include actions with effective dates during that window in any of the 68 January 2024 to October 2026 files. All selected actions in this extract have effective months no later than the report month. The 2026 effective counts are provisional; later submissions are unavailable.
- **Sensitivity question:** holding that effective window fixed, what changes if we admit only files through October of that same year? This approximates the difference in follow-up time. It uses the same revised files, not historical data vintages. It does not reconstruct what analysts knew then. In 2025, adding later report months changes the hires-at-least-exits classification in 3 groups; in 2026 there are no later report files with which to test this.
- **Result to challenge:** in 2026 the report vs. effective rule changes which side of hires ≥ exits 17 of 236 groups fall on. Of those, 16 move to at least as many hires as exits and 1 moves the other way. For IT Management (2210), 4,762 / 5,491 becomes 4,577 / 3,897. Statistics (1530) remains below by either rule. This is a descriptive count comparison, not a statistical test, a prediction of recovery, or a recommendation to hire. A tie counts as meeting the threshold. No division is needed.
- Two additional drill-downs use series 0343 and department codes TD (Transportation) and HE (Health and Human Services). Compare these separately with the program analysts field note; they are not part of the 711 reference rows.

## Inputs, provenance and limits

The [v1.2.1 release](https://doi.org/10.5281/zenodo.25138713) identifies the OPM 1.18.0 extract. The bundled `reference.json` contains names and checksums from manifest.csv, the fixed October 2024 roster from occupations.csv (236 groups with at least 1,000 staff), and expected counts from timing_sensitivity.csv in report hires, report exits, effective hires, effective exits order. The script uses expected counts only after counting, and checks every group plus the covered total for each year. Codes 0456 and 0462 are pooled as WFIRE. Unreported and out-of-roster occupations remain in the total. It does not rebuild the roster from employment snapshots, verify the rest of the tracker, or correct for missing codes, transfers recorded as hires, or later revisions. See [OPM data quality](https://data.opm.gov/resources/data-quality).

## For a reviewer

What would you change about the treatment of delayed reports or the cutoff? If you run it, please note the version, results you checked and any discrepancies. If you only read the code, comments on the logic are equally welcome. No endorsement is requested.
