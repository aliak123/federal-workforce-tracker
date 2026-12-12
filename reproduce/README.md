# Federal Workforce Recovery Tracker — Supporting Data and Methods

Version 1.2 | December 12, 2026

Ali Akram | Data Scientist, Workforce Analytics | Minneapolis, Minnesota

## Overview

This repository contains the supporting data, analytical scripts, methodology and statistical outputs underlying the Federal Workforce Recovery Tracker, the research paper Recovery Without Restoration, and the accompanying practitioner brief.

The analysis examines federal occupational staffing, hiring, departures and workforce replacement patterns using publicly available data from the U.S. Office of Personnel Management (OPM).

## Repository Contents

| File or folder | Description |
|---|---|
| `rules.md` | Analytical methodology, counting rules, definitions and limitations. |
| `manifest.csv` | Source-data inventory, including file versions, record counts and SHA-256 checksums. |
| `scripts/` | Analytical and data-processing scripts. |
| `agg/` | Intermediate aggregated workforce datasets. |
| `out2/` | Statistical outputs, occupational and departmental analyses, reconciliation tables, figures and dashboard datasets. |

## Data Sources

The analysis uses OPM Federal Workforce Data, release 1.18.0, downloaded December 11, 2026.

Official data source:
https://data.opm.gov

Archived source files:
https://github.com/aliak123/opm_employment_2024-2026/releases/tag/v2

The archive includes:

- October 2024, 2025 and 2026 employment snapshots.
- Monthly personnel-action records for January 2024 through October 2026.
- September 2020 through 2023 historical reference files.

Individual source files are documented in `manifest.csv` to support independent verification.

## Data Validation

The analysis includes:

- 1,523,592 personnel-action records, including 1,330,462 for January 2024 through October 2026 and 193,130 in the historical reference files.
- 2,313,562 employees recorded in October 2024.
- 2,097,534 employees recorded in October 2025.
- 2,020,602 employees recorded in October 2026.

Between January and October 2026, 168,726 external hires and 175,591 exits were recorded, resulting in a replacement ratio of 0.96.

Detailed methodology, coverage limitations, reconciliation checks and sensitivity analyses are documented in `rules.md`.

## Technical notes

The current analytical scripts use the package folder by default; `FWRT_BASE` and `FWRT_OUTPUT` can override input and output locations. The historical `scripts/legacy_v1.0/` files are retained for methodological provenance, not as the current flow-processing pipeline.

## Interactive Tracker

https://aliak123.github.io/federal-workforce-tracker/

## Suggested Citation

Akram, A. (2026). Federal Workforce Recovery Tracker, 2024–2026 (Version 1.2) [Data set and code]. https://github.com/aliak123/federal-workforce-tracker

## Author

Ali Akram
Data Scientist, Workforce Analytics
Minneapolis, Minnesota, United States

ORCID: https://orcid.org/0009-0004-2728-4127
