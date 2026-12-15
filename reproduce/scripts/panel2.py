#!/usr/bin/env python3
# Corrected flow panel: no silent drops (blank keys filled), agency added, composition sums.
import pandas as pd, numpy as np, glob, os, re, time
from pathlib import Path
B = str(Path(__file__).resolve().parents[1])
def log(*a): print(time.strftime('%H:%M:%S'),*a, flush=True)
files=sorted(glob.glob(f'{B}/flows/new/*.txt'))+sorted(glob.glob(f'{B}/flows/old/*.txt'))
files=[f for f in files if re.match(r'(accessions|separations)_\d{6}_', os.path.basename(f))]
if not files:
    raise SystemExit('No source files found. Run scripts/prepare_flows.py with the two archived ZIPs first.')
from source_inputs import verify_flow_files
verify_flow_files(files)
os.makedirs(f'{B}/agg', exist_ok=True)
panel=[]; comp=[]; check=[]
U35={'LESS THAN 20','20-24','25-29','30-34'}; A55={'55-59','60-64','65 OR MORE'}
for f in files:
    name=os.path.basename(f); kind='sep' if name.startswith('separations') else 'acc'
    ym=re.search(r'_(\d{6})_', name).group(1)
    catc='separation_category' if kind=='sep' else 'accession_category'
    nraw=0
    for ch in pd.read_csv(f, sep='|', dtype=str, chunksize=400000):
        nraw+=len(ch)
        cnt=pd.to_numeric(ch['count'], errors='raise')
        assert (cnt==1).all()
        occ=ch['occupational_series_code'].fillna('UNKN').str.zfill(4)
        dept=ch['department_code'].fillna('UNKN'); ag=ch['agency_code'].fillna('UNKN')
        cat=ch[catc].fillna('UNKN')
        drp=ch['drp_indicator'].fillna('NA') if (kind=='sep' and 'drp_indicator' in ch.columns) else pd.Series('NA',index=ch.index)
        k=pd.DataFrame({'occ':occ,'dept':dept,'agency':ag,'category':cat,'drp':drp})
        g=k.groupby(['occ','dept','agency','category','drp'], dropna=False).size().rename('count').reset_index()
        g['file_ym']=ym; g['kind']=kind; panel.append(g)
        # composition for new hires / non-transfer exits
        grp=np.where((kind=='acc')&cat.str.startswith('NEW HIRE'),'hire',
             np.where((kind=='sep')&~cat.str.startswith('TRANSFER OUT'),'exit','other'))
        m=grp!='other'
        if m.any():
            x=ch[m]; o=occ[m]
            pay=pd.to_numeric(x['annualized_adjusted_basic_pay'],errors='coerce')
            los=pd.to_numeric(x['length_of_service_years'],errors='coerce')
            gr=pd.to_numeric(x['grade'],errors='coerce').where(x['pay_plan']=='GENERAL SCHEDULE')
            eb=x['education_level_bracket']
            ab=x['age_bracket']
            d=pd.DataFrame({'n':1,'los_s':los.fillna(0),'los_n':los.notna(),'pay_s':pay.fillna(0),'pay_n':pay.notna(),
                'gr_s':gr.fillna(0),'gr_n':gr.notna(),
                'ba':eb.isin(['BACHELORS DEGREE','MASTERS OR PROFESSIONAL DEGREE','DOCTORATE DEGREE']),
                'ek':eb.notna()&(eb!='NO DATA REPORTED'),'u35':ab.isin(U35),'a55':ab.isin(A55)})
            d['occ']=o.values; d['grp']=grp[m]; d['dept']=dept[m].values
            c=d.groupby(['grp','occ','dept'],dropna=False).sum().reset_index(); c['file_ym']=ym; comp.append(c)
    check.append((name,nraw))
    log(name, nraw)
PN=pd.concat(panel,ignore_index=True)
PN=PN.groupby(['file_ym','kind','occ','dept','agency','category','drp'],dropna=False)['count'].sum().reset_index()
CP=pd.concat(comp,ignore_index=True).groupby(['file_ym','grp','occ','dept'],dropna=False).sum().reset_index()
CK=pd.DataFrame(check,columns=['file','raw_rows'])
tot_panel=PN.groupby(PN.file_ym+'_'+PN.kind)['count'].sum()
assert PN['count'].sum()==CK.raw_rows.sum(), (PN['count'].sum(), CK.raw_rows.sum())
PN.to_csv(f'{B}/agg/flows_panel2.csv.gz',index=False); CP.to_csv(f'{B}/agg/flows_comp2.csv.gz',index=False)
CK.to_csv(f'{B}/agg/flows_rawcounts.csv',index=False)
log('PANEL2 rows', len(PN), 'records', PN['count'].sum(), '== raw', CK.raw_rows.sum())
