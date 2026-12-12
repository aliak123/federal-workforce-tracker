#!/usr/bin/env python3
# Builds manifest.csv (every raw OPM file: size, SHA-256, records) and the reproducibility zip.
import hashlib, os, re, csv, zipfile, glob, pandas as pd
from pathlib import Path
B = str(Path(os.environ.get('FWRT_BASE', Path(__file__).resolve().parents[1])).resolve())
R = B
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for ch in iter(lambda: f.read(1<<20), b''): h.update(ch)
    return h.hexdigest()
raw=pd.read_csv(f'{B}/agg/flows_rawcounts.csv').set_index('file').raw_rows
rows=[]
SRC={'new':'data.opm.gov release 1.18.0; copy in flows_2024_2026.zip (GitHub release v2)','old':'data.opm.gov release 1.18.0; copy in 2020-2023.zip (supplied by the author)'}
for sub,role in (('new','Monthly personnel actions, Jan 2024 to Oct 2026'),('old','September personnel actions 2020-2023 (reference only)')):
    for p in sorted(glob.glob(f'{B}/flows/{sub}/*.txt')):
        n=os.path.basename(p); m=re.match(r'(accessions|separations)_(\d{6})_(\d+)_(\d{4}-\d{2}-\d{2})\.txt',n)
        rows.append({'file':n,'role':role,'kind':m.group(1),'month':m.group(2),'opm_file_version':m.group(3),'opm_date_stamp':m.group(4),
                     'bytes':os.path.getsize(p),'sha256':sha(p),'records':int(raw[n]),'source':SRC[sub]})
SN=[('employment_202410_4_2026-12-12.txt','202410','4',1903683370,'9044d25158a3ced996d101d707fee22690958eefb743d8d6e7df3f7b324f89c4',2313562),
    ('employment_202510_4_2026-12-12.txt','202510','4',1709535566,'0b74ea487dd852b142b7b1358c194fb2ebf2547fc0eaad577033c8d05dc3c11f',2097534),
    ('employment_202610_1_2026-12-12.txt','202610','1',2102246907,'fd2150a2f106bc906a60a64557b333d15be8bbd63a4652a88bbf2d5eaf671986',2020602)]
for n,ym,v,b,h,r in SN:
    rows.append({'file':n,'role':'October employment snapshot','kind':'employment','month':ym,'opm_file_version':v,'opm_date_stamp':'2026-12-12','bytes':b,'sha256':h,'records':r,
                 'source':'data.opm.gov release 1.18.0; copy at https://github.com/aliak123/opm_employment_2024-2026/releases/download/v2/'+n})
z=f'{B}/raw/flows_2024_2026.zip'
rows.append({'file':'flows_2024_2026.zip','role':'Archive of the monthly files as downloaded (also holds a JSON copy of the November 2024 separations and the release notes, neither read)','kind':'archive','month':'','opm_file_version':'','opm_date_stamp':'2026-12-12',
             'bytes':os.path.getsize(z),'sha256':sha(z),'records':'','source':'GitHub release v2'})
za=f'{B}/raw/2020-2023.zip'
if os.path.exists(za):
    rows.append({'file':'2020-2023.zip','role':'Archive of the September 2020-2023 reference files as supplied','kind':'archive','month':'','opm_file_version':'','opm_date_stamp':'2026-12-12',
                 'bytes':os.path.getsize(za),'sha256':sha(za),'records':'','source':'Supplied by the author'})
with open(f'{R}/manifest.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
fl=[r for r in rows if r['kind'] in ('accessions','separations') and r['role'].startswith('Monthly')]
print('manifest rows',len(rows),'monthly files',len(fl),'records in monthly + Sept files',sum(r['records'] for r in rows if r['kind'] in ('accessions','separations')))
output_dir = Path(os.environ.get('FWRT_OUTPUT', Path(B)/'outputs')).resolve()
output_dir.mkdir(parents=True, exist_ok=True)
out = output_dir/'Continuation_Reproducibility_Package_v1.2.zip'
files={'README.md':f'{R}/README.md','rules.md':f'{R}/rules.md','manifest.csv':f'{R}/manifest.csv'}
for s in ('panel2.py','snap_agg.py','analysis2.py','build_dash_data.py','figures2.py','build_docx2.js','build_brief2.js','build_dash.py','build_xlsx2.py','build_pdf.py','make_package.py'):
    files['scripts/'+s]=f'{B}/scripts/{s}'
for s in ('pipeline.py','pipeline2.py','pipeline3.py','pipeline4.py'):
    files['scripts/legacy_v1.0/'+s]=f'{B}/scripts/legacy_v1.0/{s}'
for s in ['flows_panel2.csv.gz','flows_comp2.csv.gz','flows_rawcounts.csv','dept_names.json','occ_titles.json']+[f'emp_{y}_{k}.csv' for y in ('202410','202510','202610') for k in ('occ','occdept','comp')]:
    files['agg/'+s]=f'{B}/agg/{s}'
for p in glob.glob(f'{B}/out2/*'):
    n=os.path.basename(p)
    if os.path.isfile(p): files['out2/'+n]=p
for p in glob.glob(f'{B}/out2/dash/*.csv'): files['out2/dash/'+os.path.basename(p)]=p
files['out2/dash/index.html']=f'{B}/out2/dash/index.html'; files['out2/dash/app.js']=f'{B}/out2/dash/app.js'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as zf:
    for arc,p in sorted(files.items()): zf.write(p,'Recovery_Without_Restoration_v1.2/'+arc)
print('zip', out, os.path.getsize(out), len(files),'files')
