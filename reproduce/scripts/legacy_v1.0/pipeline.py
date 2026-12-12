import pandas as pd, numpy as np, os, subprocess, hashlib, zipfile, glob, json, sys, re
# Historical development pipeline; its flow aggregation is superseded by panel2.py.
from pathlib import Path
B = str(Path(os.environ.get('FWRT_BASE', Path(__file__).resolve().parents[2])).resolve())
URL2='https://github.com/aliak123/opm_employment_2024-2026/releases/download/v2/'
URL1='https://github.com/aliak123/opm_employment_2024-2026/releases/download/v1/'
URLA='https://github.com/aliak123/assen_seperation_2020_2023/releases/download/v1/'
def log(*a):
    print(*a, flush=True)
def dl(url, dest):
    log('DL', url.split('/')[-1])
    r=subprocess.run(['curl','-sSL','--retry','3','-o',dest,url])
    assert r.returncode==0, 'download failed '+url
    h=hashlib.sha256(open(dest,'rb').read(1<<30))
    # full-file hash in chunks
    h=hashlib.sha256()
    with open(dest,'rb') as f:
        for ch in iter(lambda: f.read(1<<24), b''): h.update(ch)
    log('   size %.1fMB sha256 %s' % (os.path.getsize(dest)/1e6, h.hexdigest()))
    return h.hexdigest()

# ---------- Phase A1: flow zips ----------
z2=f'{B}/raw/flows_2024_2026.zip'
dl(URL2+'flows_2024_2026.zip', z2)
with zipfile.ZipFile(z2) as z:
    z.extractall(f'{B}/flows/new')
log('extracted new flows:', len(glob.glob(f'{B}/flows/new/**/*', recursive=True)))
za=f'{B}/raw/assen.zip'
h=dl(URLA+'separations_accessions_2020-2023.zip', za)
assert h=='9c4fe08f4e47bfe1cb1b1b536699b6ab5e5a8c0b45f31a0bd75b2a2335dc1e67', 'assen sha mismatch'
with zipfile.ZipFile(za) as z:
    z.extractall(f'{B}/flows/old')
log('extracted 2020-23 flows:', len(glob.glob(f'{B}/flows/old/*')))
os.remove(z2); os.remove(za)

# ---------- Phase A2: employment snapshots ----------
EMPS=[('202410', URL2+'employment_202410_4_2026-12-12.txt', None),
      ('202510', URL2+'employment_202510_4_2026-12-12.txt', None),
      ('202610', URL2+'employment_202610_1_2026-12-12.txt', None),
      ('202409', URL1+'employment_202409_4_2026-10-21.txt', '3ea20a02c281566fd9a15d222f0be2eab0d4d6a94671e6c5b955e73d7556b316'),
      ('202509', URL1+'employment_202509_4_2026-10-21.txt', 'fc662e7dc7915deb145536fab5f477fac254ea99a7894c87d4aac0f3c7a891b4')]
def agg_emp(path, ym):
    cols=None
    occ_acc={}; od_acc={}; nrows=0
    for ch in pd.read_csv(path, sep='|', dtype=str, chunksize=400000):
        if cols is None:
            cols=set(ch.columns); log('   header:', sorted(cols)[:50])
        nrows+=len(ch)
        ch['occ']=ch['occupational_series_code'].str.zfill(4)
        ch['pay']=pd.to_numeric(ch.get('annualized_adjusted_basic_pay'), errors='coerce')
        ch['los']=pd.to_numeric(ch.get('length_of_service_years'), errors='coerce')
        if 'pay_plan' in cols and 'grade' in cols:
            ch['gr']=np.where(ch['pay_plan']=='GENERAL SCHEDULE', pd.to_numeric(ch['grade'], errors='coerce'), np.nan)
        else: ch['gr']=np.nan
        eb=ch.get('education_level_bracket')
        ch['ba']=eb.isin(['BACHELORS DEGREE','MASTERS OR PROFESSIONAL DEGREE','DOCTORATE DEGREE']) if eb is not None else False
        ch['ma']=eb.isin(['MASTERS OR PROFESSIONAL DEGREE','DOCTORATE DEGREE']) if eb is not None else False
        ch['ek']=(eb!='NO DATA REPORTED') if eb is not None else False
        so=ch.get('stem_occupation')
        ch['stem']=(so=='STEM OCCUPATIONS') if so is not None else False
        ch['health']=(so=='HEALTH OCCUPATIONS') if so is not None else False
        agedum=pd.get_dummies(ch['age_bracket']) if 'age_bracket' in cols else pd.DataFrame(index=ch.index)
        agedum.columns=['AGE_'+re.sub(r'[^0-9A-Za-z<>+-]','_',c) for c in agedum.columns]
        base=pd.DataFrame({'n':1,'ek':ch.ek,'ba':ch.ba,'ma':ch.ma,'stem':ch.stem,'health':ch.health,
                           'pay_s':ch.pay.fillna(0),'pay_n':ch.pay.notna(),
                           'los_s':ch.los.fillna(0),'los_n':ch.los.notna(),
                           'gr_s':ch.gr.fillna(0),'gr_n':ch.gr.notna()})
        base=pd.concat([base,agedum],axis=1)
        g=base.groupby(ch.occ).sum()
        for occ,row in g.iterrows():
            if occ in occ_acc: occ_acc[occ]=occ_acc[occ].add(row, fill_value=0)
            else: occ_acc[occ]=row
        dc=ch.get('department_code')
        if dc is not None:
            g2=pd.DataFrame({'n':1}).groupby([ch.occ, dc]).size() if False else ch.groupby([ch.occ,dc]).size()
            for k,v in g2.items():
                od_acc[k]=od_acc.get(k,0)+int(v)
    occ=pd.DataFrame(occ_acc).T; occ.index.name='occ'
    occ.to_csv(f'{B}/agg/emp_{ym}_occ.csv')
    od=pd.Series(od_acc).rename('n'); od.index.names=['occ','dept']
    od.to_csv(f'{B}/agg/emp_{ym}_occdept.csv')
    log('   AGG %s: rows=%d total=%d occs=%d' % (ym, nrows, int(occ.n.sum()), len(occ)))
for ym,url,sha in EMPS:
    dest=f'{B}/raw/emp_{ym}.txt'
    h=dl(url,dest)
    if sha: assert h==sha, 'sha mismatch '+ym
    agg_emp(dest, ym)
    os.remove(dest)

# ---------- Phase B: flows panel ----------
def flow_rows(path):
    name=os.path.basename(path)
    kind='sep' if 'separation' in name else 'acc'
    out=[]
    cols=None
    for ch in pd.read_csv(path, sep='|', dtype=str, chunksize=500000):
        if cols is None: cols=set(ch.columns)
        ch['occ']=ch['occupational_series_code'].str.zfill(4)
        ym=None
        for c in ['personnel_action_effective_date_yyyymm','effective_date_yyyymm','snapshot_yyyymm']:
            if c in cols: ym=c; break
        catcol=None
        for c in cols:
            if kind=='sep' and c=='separation_category': catcol=c
            if kind=='acc' and ('accession' in c and ('category' in c or 'type' in c)): catcol=c
        keys=[ch.occ]
        names=['occ']
        if 'department_code' in cols: keys.append(ch['department_code']); names.append('dept')
        if catcol: keys.append(ch[catcol]); names.append('category')
        if kind=='sep' and 'drp_indicator' in cols: keys.append(ch['drp_indicator']); names.append('drp')
        g=ch.groupby(keys).size()
        g.index.names=names
        out.append(g)
    tot=pd.concat(out).groupby(level=list(range(len(out[0].index.names)))).sum()
    df=tot.reset_index().rename(columns={0:'count'})
    m=re.search(r'(20\d{4})', name)
    df['file_ym']=m.group(1) if m else ''
    df['kind']=kind
    df['file']=name
    return df
allf=sorted(glob.glob(f'{B}/flows/new/**/*.txt', recursive=True))+sorted(glob.glob(f'{B}/flows/old/**/*.txt', recursive=True))
allf=[f for f in allf if 'separation' in os.path.basename(f) or 'accession' in os.path.basename(f)]
log('flow files found:', len(allf))
panel=[]
for f in allf:
    try:
        panel.append(flow_rows(f))
        log('  panel <-', os.path.basename(f))
    except Exception as e:
        log('  ERROR', os.path.basename(f), repr(e))
P=pd.concat(panel, ignore_index=True)
P.to_csv(f'{B}/agg/flows_panel.csv.gz', index=False, compression='gzip')
log('panel rows:', len(P))
inv=P.groupby(['kind','file_ym'])['count'].sum().reset_index()
inv.to_csv(f'{B}/agg/flows_inventory.csv', index=False)
log(inv.to_string())

# ---------- Phase C: reproduction ----------
log('===== REPRODUCTION vs published =====')
for ym,kind,target in [('202409','sep',20318),('202509','sep',121014),('202409','acc',20941),('202509','acc',12017)]:
    tot=int(P[(P.file_ym==ym)&(P.kind==kind)&(P.file.str.contains('2026-12'))]['count'].sum()) if len(P[(P.file_ym==ym)&(P.kind==kind)&(P.file.str.contains('2026-12'))]) else int(P[(P.file_ym==ym)&(P.kind==kind)]['count'].sum())
    log(f'{ym} {kind}: fresh={tot} published={target} diff={tot-target}')
log('PIPELINE DONE')
