#!/usr/bin/env python3
# Re-download October snapshots (verified against recorded sha256) and aggregate by
# occupation x department x agency x subelement x NSFTP indicator. Resumable; deletes raw after.
import pandas as pd, hashlib, os, subprocess, sys, time
from pathlib import Path
B = str(Path(os.environ.get('FWRT_BASE', Path(__file__).resolve().parents[1])).resolve()); os.makedirs(f'{B}/raw',exist_ok=True)
URL='https://github.com/aliak123/opm_employment_2024-2026/releases/download/v2/'
SNAPS=[('202610','employment_202610_1_2026-12-12.txt','fd2150a2f106bc906a60a64557b333d15be8bbd63a4652a88bbf2d5eaf671986'),
       ('202510','employment_202510_4_2026-12-12.txt','0b74ea487dd852b142b7b1358c194fb2ebf2547fc0eaad577033c8d05dc3c11f'),
       ('202410','employment_202410_4_2026-12-12.txt','9044d25158a3ced996d101d707fee22690958eefb743d8d6e7df3f7b324f89c4')]
def log(*a):
    print(time.strftime('%H:%M:%S'),*a, flush=True)
for ym,name,sha in SNAPS:
    out=f'{B}/agg/emp_{ym}_comp.csv'
    if os.path.exists(out): log('SKIP', ym); continue
    dest=f'{B}/raw/{name}'
    for attempt in (1,2):
        subprocess.run(['curl','-sSL','--retry','3','-o',dest,URL+name], check=True)
        h=hashlib.sha256()
        with open(dest,'rb') as f:
            for ch in iter(lambda: f.read(1<<24), b''): h.update(ch)
        ok=h.hexdigest()==sha
        log(ym,'size %.1fMB sha_ok=%s'%(os.path.getsize(dest)/1e6, ok))
        if ok: break
    if not ok: log('FAILED sha', ym); os.remove(dest); continue
    acc=None; n=0
    keys=['occupational_series_code','department_code','agency_code','agency_subelement_code','nsftp_indicator']
    for ch in pd.read_csv(dest, sep='|', dtype=str, chunksize=500000, usecols=keys):
        n+=len(ch)
        ch=ch.fillna('NA')
        g=ch.groupby(keys).size()
        acc=g if acc is None else acc.add(g, fill_value=0)
    df=acc.astype(int).rename('n').reset_index()
    df.columns=['occ','dept','agency','sub','nsftp','n']
    assert df.n.sum()==n, (df.n.sum(), n)
    df.to_csv(out, index=False)
    os.remove(dest)
    log('AGG', ym, 'rows', n, 'cells', len(df))
log('SNAPS DONE')
