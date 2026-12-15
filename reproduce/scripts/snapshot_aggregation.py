#!/usr/bin/env python3
"""Occupation and department snapshot aggregation, extracted from the archived pipeline.
Original aggregation expressions retained; local input verification and output checks added.
"""
import pandas as pd, numpy as np, re, os
from pathlib import Path
from source_inputs import snapshot_inputs
B = str(Path(__file__).resolve().parents[1])
os.makedirs(f'{B}/agg', exist_ok=True)
def log(*args):
    print(*args, flush=True)

def agg_emp(path, ym, expected_rows):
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
            g2=ch.groupby([ch.occ,dc]).size()
            for k,v in g2.items():
                od_acc[k]=od_acc.get(k,0)+int(v)
    occ=pd.DataFrame(occ_acc).T; occ.index.name='occ'
    od=pd.Series(od_acc).rename('n'); od.index.names=['occ','dept']
    if nrows != expected_rows or int(occ.n.sum()) != nrows or int(od.sum()) != nrows:
        raise ValueError(f'{ym}: snapshot aggregates do not reconcile to the source; inspect missing codes before publishing.')
    occ.to_csv(f'{B}/agg/emp_{ym}_occ.csv')
    od.to_csv(f'{B}/agg/emp_{ym}_occdept.csv')
    log('   AGG %s: rows=%d total=%d occs=%d' % (ym, nrows, int(occ.n.sum()), len(occ)))

if __name__ == '__main__':
    for ym, path, expected_rows in snapshot_inputs():
        agg_emp(path, ym, expected_rows)
