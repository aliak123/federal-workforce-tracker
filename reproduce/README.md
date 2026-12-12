# Recovery Without Restoration: reproducibility package (version 1.2)

Ali Akram, Data Scientist, Workforce Analytics, Minneapolis, MN. ORCID 0009-0004-2728-4127. December 12, 2026.

This package rebuilds every number, table, figure and data file in the paper, the two-page brief, the Federal Workforce Recovery Tracker (dashboard) and the Tableau workbook from the public OPM files.

## What is inside

| Folder or file | What it holds |
|---|---|
| `rules.md` | The counting rules, written to match the code exactly. Read this first. |
| `manifest.csv` | Every raw OPM file used: name, role, month, OPM file version, size in bytes, SHA-256 hash and number of records. |
| `scripts/` | The code, in the order it runs (below). |
| `scripts/legacy_v1.0/` | Version 1.0 code kept for the record. `pipeline.py` built the October snapshot aggregates (Phase A2, `agg_emp`), which versions 1.1 and later still use. Its flow aggregation (Phase B) dropped personnel actions with a blank occupation code and is **not** used from version 1.1 on. `pipeline2.py` to `pipeline4.py` only resumed interrupted runs of `pipeline.py`. |
| `agg/` | Aggregates built from the raw files (about 5 MB). With these, `analysis2.py` reruns in seconds without downloading 5.7 GB of snapshots. |
| `out2/` | Everything `analysis2.py` writes: `facts.json` (every statistic in the paper) and the group, department, reconciliation, monthly and trend tables, plus the four figures. `out2/dash/` holds the dashboard data files written by `build_dash_data.py` and the page files `index.html` and `app.js`, used both in the Claude dashboard and in the standalone file. |

## Where the raw data are

- OPM Federal Workforce Data, https://data.opm.gov, release 1.18.0 (downloaded December 11, 2026, Central Time; file names carry the UTC stamp 2026-12-12).
- A copy of the exact monthly and snapshot files used is attached to the GitHub release https://github.com/aliak123/opm_employment_2024-2026/releases/tag/v2. The September 2020 to 2023 reference files (same OPM release) are in `2020-2023.zip`, also listed in `manifest.csv`; post that archive with the others before sharing this package. Check each file against `manifest.csv` before running.

## How to rerun

Each script sets a base folder near the top (`B = '/home/claude/cont'`, or `O`/`D` paths under it). Change it to the folder where you unzipped this package; the folder names `agg/` and `out2/` already match what the scripts expect. The build scripts in step 6 write to `/mnt/user-data/outputs/`; change `OUT` to any folder.

1. `panel2.py` reads every monthly accession and separation file (from `flows/new/` and `flows/old/` under the base folder) and writes `agg/flows_panel2.csv.gz`, `flows_comp2.csv.gz` and `flows_rawcounts.csv`. It stops with an error unless its total equals the raw row count (1,523,592).
2. `snap_agg.py` downloads the three October snapshots, checks each SHA-256 hash, and writes `emp_*_comp.csv`. The occupation and department snapshot aggregates (`emp_*_occ.csv`, `emp_*_occdept.csv`) come from `legacy_v1.0/pipeline.py`, Phase A2.
3. `analysis2.py` writes everything in `out2/`, including `facts.json`. Then `build_dash_data.py` writes the dashboard data files (`out2/dash/`) from those outputs. Starting from the `agg/` files in this package, these two steps reproduce the shipped `out2/` files exactly.
4. `figures2.py` draws the four figures. (`build_dash_data.py`, step 3, can run before or after it.)
5. `build_docx2.js` and `build_brief2.js` build the paper and the brief (Node.js with the `docx` package).
6. `build_dash.py` builds the standalone tracker page; `build_xlsx2.py` builds the Tableau workbook; `build_pdf.py` prints the snapshot PDF.

Software: see section 10 of `rules.md`.

## Checks you can run

- Raw record count: the sum of `raw_rows` in `agg/flows_rawcounts.csv` is 1,523,592 (1,330,462 for January 2024 to October 2026 plus 193,130 in the September 2020 to 2023 reference files), the same as `records_counted` in `out2/dash/checks.csv` and `records_all` in `out2/facts.json`.
- Snapshot totals: 2,313,562 (October 2024), 2,097,534 (October 2025) and 2,020,602 (October 2026), the record counts in `manifest.csv`.
- Headline ratio: in `out2/monthly.csv`, January to October 2026 hires (168,726) divided by exits (175,591) is 0.96.

## Version history

- 1.2 (December 12, 2026): states the base of every share, labels statuses by personnel flows, describes Defense data gaps precisely, presents reconciliation figures as illustrative scenarios, adds the transfer-coding check and the coverage note. Counts and data are unchanged.
- 1.1 (December 12, 2026): counts 15,263 personnel actions with no reported occupation that version 1.0 dropped; combines series 0456 and 0462; removes the invalid occupation code from rankings; adds reconciliation, sensitivity checks and this package.
- 1.0 (December 11, 2026): initial development version, not publicly released.

## Citation

Akram, A. (2026). Federal Workforce Recovery Tracker, 2024-2026 (Version 1.2) [Data set and code]. https://github.com/aliak123/federal-workforce-tracker
