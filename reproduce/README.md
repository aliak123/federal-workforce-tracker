# Reproduce the original report-month analysis

This folder restores the report-month analytical pipeline and aggregate inputs from the earlier version 1.2 repository archive. The original analytical expressions are retained. Local file paths, input verification and execution instructions were updated with AI-assisted development; the supplied aggregates remain unchanged. The separate [timing review](../timing_review/) is a retrospective implementation of the version 1.2.1 timing comparison, not the original production script or an independent expert review.

## Quick start: reproduce the eight published report-month CSVs

From the repository root, use Python 3.11 or 3.12 in an isolated environment. The dependency versions in `requirements.txt` are those used for this check. For example:

```sh
python -m venv .venv
```

Activate the environment (Windows PowerShell: `.venv\Scripts\Activate.ps1`; macOS/Linux: `source .venv/bin/activate`), then run from the repository root:

```sh
python -m pip install -r reproduce/requirements.txt
python reproduce/scripts/analysis2.py
python reproduce/scripts/build_dash_data.py
python reproduce/scripts/figures2.py
```

Generated tables, dashboard CSVs and figures are written under `reproduce/out2/`; the public `data/` folder is not overwritten. The bundled `agg/` files are the inputs for this route. Figure rendering may vary with system fonts and software versions.

## Optional: reconstruct personnel-action aggregates from the archived source files

Obtain the exact personnel-action archives described in the repository [manifest](../manifest.csv) and [methods](../rules.md). The 2024–2026 archive is available from the linked [OPM data archive](https://github.com/aliak123/opm_employment_2024-2026/releases/tag/v2); the separate September 2020–2023 reference archive is also required for the original pipeline. Archive filenames may differ locally. These files are not bundled here.

```sh
python reproduce/scripts/prepare_flows.py "path/to/flows_2024_2026.zip" "path/to/2020-2023.zip"
python reproduce/scripts/panel2.py
python reproduce/scripts/analysis2.py
python reproduce/scripts/build_dash_data.py
```

The extractor checks individual source-file sizes and SHA-256 hashes against the manifest. `panel2.py` verifies the extracted input set again, then rewrites the three personnel-action aggregates in `reproduce/agg/`. Run this optional route in a local copy if you want to retain the original aggregate files separately. Several gigabytes of disk space may be needed.

## Optional: reconstruct the employment snapshot aggregates

Place the three exact October employment snapshot text files listed in the root manifest in `reproduce/raw/`, then run:

```sh
python reproduce/scripts/snapshot_aggregation.py
python reproduce/scripts/snap_agg.py
```

These scripts use the archived occupation/department and component aggregation routines with local input checks. The original raw employment snapshots were not supplied for this check, so this optional route has **not** been tested end-to-end against those snapshots. The delivered snapshot aggregates are copied unchanged from the earlier archive. If any snapshot aggregation fails reconciliation, investigate rather than publishing its output. The reference roster in the timing review is taken from the published occupational table, not newly reconstructed from raw snapshots.

## Validation results for this package

- All 76 archived personnel-action files verified against the manifest (68 monthly files for 2024–2026 and 8 historical reference files).
- 1,523,592 personnel-action records processed, including 1,330,462 rows in the timing-review window's source archive before filtering.
- Three rebuilt personnel-action aggregate tables matched the earlier archive cell-for-cell.
- Eight generated report-month dashboard CSVs matched the currently published CSVs byte-for-byte.
- The figure-generation script ran successfully.
- The separate timing check reproduced all four counts in all 711 reference rows; the reference counts, roster and source checksums also matched the current published timing table, occupational table and manifest.

These are reproducibility checks on the supplied data and code, not independent expert validation or a guarantee that the chosen definitions are appropriate for every research question. See [rules.md](../rules.md) for coverage, data-quality, counting and interpretation limits.
