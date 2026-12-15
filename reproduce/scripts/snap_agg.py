#!/usr/bin/env python3
# Aggregate locally supplied, checksum-verified October employment snapshots by
# occupation x department x agency x subelement x NSFTP indicator. Raw files are retained.
import pandas as pd, os, time
from pathlib import Path
from source_inputs import snapshot_inputs
B = str(Path(__file__).resolve().parents[1])
os.makedirs(f'{B}/agg', exist_ok=True)
def log(*a):
    print(time.strftime('%H:%M:%S'),*a, flush=True)
for ym, dest, expected_rows in snapshot_inputs():
    out = f'{B}/agg/emp_{ym}_comp.csv'
    acc=None; n=0
    keys=['occupational_series_code','department_code','agency_code','agency_subelement_code','nsftp_indicator']
    for ch in pd.read_csv(dest, sep='|', dtype=str, chunksize=500000, usecols=keys):
        n+=len(ch)
        ch=ch.fillna('NA')
        g=ch.groupby(keys).size()
        acc=g if acc is None else acc.add(g, fill_value=0)
    df=acc.astype(int).rename('n').reset_index()
    df.columns=['occ','dept','agency','sub','nsftp','n']
    assert df.n.sum()==n==expected_rows, (df.n.sum(), n, expected_rows)
    df.to_csv(out, index=False)
    log('AGG', ym, 'rows', n, 'cells', len(df))
log('SNAPS DONE')
