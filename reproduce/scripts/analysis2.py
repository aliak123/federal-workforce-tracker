#!/usr/bin/env python3
"""Continuation study, corrected master analysis (v1.1).
Original report-month master analysis; does not implement the v1.2.1 effective-month comparison.
Inputs : agg/emp_{202410,202510,202610}_occ.csv, agg/emp_*_occdept.csv (snapshot aggregates)
         agg/flows_panel2.csv.gz, agg/flows_comp2.csv.gz (all flow records, nothing dropped)
         agg/emp_*_comp.csv (component-level snapshot counts, for reconciliation)
Outputs: out2/*.csv, out2/facts.json
Rules  : see ../../rules.md, especially the original report-month definitions."""
import pandas as pd, numpy as np, json, os
from scipy import stats
from pathlib import Path
B = str(Path(__file__).resolve().parents[1]); O=f'{B}/out2'; os.makedirs(O, exist_ok=True)
occ_t=json.load(open(f'{B}/agg/occ_titles.json')); dept_n=json.load(open(f'{B}/agg/dept_names.json'))
E1={'0006','0007','0083','0085','0081','0456','0132','0180','0185','0602','0603','0610','0620','0621',
    '0630','0631','0633','0644','0645','0647','0649','0660','0661','1801','1802','1811','1895','1896','1825','2152'}
CLIN={'0180','0185','0602','0603','0610','0620','0621','0630','0631','0633','0644','0645','0647','0649','0660','0661'}
FOCUS=['1530','0343','0201','1102','2210']; COMP=['0801','0602','0610','1811','1560']
def grp_of(o):
    if o=='000*': return 'INVALID'
    if o=='UNKN': return 'UNKNOWN'
    if o in ('0456','0462'): return 'WFIRE'
    return o
TITLE=dict(occ_t); TITLE['WFIRE']='WILDLAND FIRE MANAGEMENT AND FORESTRY TECHNICIAN (0456 + 0462 COMBINED)'
TITLE['INVALID']='INVALID OCCUPATION CODE'; TITLE['UNKNOWN']='OCCUPATION NOT REPORTED'
F={}   # facts
def r2(x,d=2): return None if x is None or (isinstance(x,float) and np.isnan(x)) else round(float(x),d)

# ---------------- employment ----------------
def emp(y):
    d=pd.read_csv(f'{B}/agg/emp_{y}_occ.csv', dtype={'occ':str})
    d['grp']=d.occ.map(grp_of); d=d.drop(columns='occ').groupby('grp').sum()
    d['u35']=d[[c for c in d.columns if c in ('AGE_LESS_THAN_20','AGE_20-24','AGE_25-29','AGE_30-34')]].sum(axis=1)
    d['a55']=d[[c for c in d.columns if c in ('AGE_55-59','AGE_60-64','AGE_65_OR_MORE')]].sum(axis=1)
    return d
e24,e25,e26=emp('202410'),emp('202510'),emp('202610')
F['n24'],F['n25'],F['n26']=int(e24.n.sum()),int(e25.n.sum()),int(e26.n.sum())
F['net']=F['n26']-F['n24']; F['net_pct']=r2(100*F['net']/F['n24'],1); F['idx_gov']=r2(100*F['n26']/F['n24'],1)
F['idx25_gov']=r2(100*F['n25']/F['n24'],1); F['chg_2526_pct']=r2(100*(F['n26']-F['n25'])/F['n25'],1)

# ---------------- flows ----------------
P=pd.read_csv(f'{B}/agg/flows_panel2.csv.gz', dtype={'file_ym':str,'occ':str})
assert P['count'].sum()==pd.read_csv(f'{B}/agg/flows_rawcounts.csv').raw_rows.sum()
F['records_all']=int(P['count'].sum()); F['records_2426']=int(P.loc[P.file_ym>='202401','count'].sum())
P['grp']=P.occ.map(grp_of); P['yr']=P.file_ym.str[:4]; P['mo']=P.file_ym.str[4:6]
new=P.category.str.startswith('NEW HIRE'); tro=P.category.str.startswith('TRANSFER OUT')
P['g']=np.where(P.kind.eq('acc')&new,'hire',np.where(P.kind.eq('acc'),'tin',np.where(tro,'tout','exit')))
P=P[P.yr>='2024'].copy()
def win(lo,hi): return (P.file_ym>=lo)&(P.file_ym<=hi)
W={'24':win('202401','202410'),'25':win('202501','202510'),'26':win('202601','202610'),
   't12':win('202511','202610'),'jo24':win('202407','202410'),'jo25':win('202507','202510'),'jo26':win('202607','202610')}
for s in ('24','25','26'):
    h=int(P[W[s]&(P.g=='hire')]['count'].sum()); x=int(P[W[s]&(P.g=='exit')]['count'].sum())
    F['hires_'+s]=h; F['exits_'+s]=x; F['rr_'+s]=r2(h/x)
    F['drp_jo_'+s]=int(P[W[s]&(P.drp=='Y')]['count'].sum())
    F['tin_'+s]=int(P[W[s]&(P.g=='tin')]['count'].sum()); F['tout_'+s]=int(P[W[s]&(P.g=='tout')]['count'].sum())
# transfers out with no matching transfer in: OPM records some moves between agencies (e.g. from excepted-service
# positions) as new hires, and some transfers go to employers outside OPM's coverage. Sensitivity: remove the gap from hires.
F['xfer']={s:{'gap':F['tout_'+s]-F['tin_'+s],'rr_adj':r2((F['hires_'+s]-(F['tout_'+s]-F['tin_'+s]))/F['exits_'+s])} for s in ('24','25','26')}
F['hire_chg_26v24']=r2(100*(F['hires_26']-F['hires_24'])/F['hires_24'],1)
F['exit_chg_26v24']=r2(100*(F['exits_26']-F['exits_24'])/F['exits_24'],1)
F['drp_2025']=int(P[(P.yr=='2025')&(P.drp=='Y')]['count'].sum()); F['drp_2026']=int(P[(P.yr=='2026')&(P.drp=='Y')]['count'].sum())
F['drp_total']=F['drp_2025']+F['drp_2026']
F['unk_occ_exits']={s:int(P[W[s]&(P.g=='exit')&(P.grp=='UNKNOWN')]['count'].sum()) for s in ('24','25','26')}
F['unk_occ_total']=int(P[P.grp=='UNKNOWN']['count'].sum())
F['exits_2025_cal']=int(P[(P.yr=='2025')&(P.g=='exit')]['count'].sum()); F['seps_2025_cal']=int(P[(P.yr=='2025')&(P.kind=='sep')]['count'].sum())
G=P.groupby(['file_ym','g'])['count'].sum().unstack(fill_value=0)
G['drp']=P[P.drp=='Y'].groupby('file_ym')['count'].sum().reindex(G.index).fillna(0).astype(int)
G=G.reset_index().rename(columns={'file_ym':'ym','hire':'hires','exit':'exits','tin':'transfers_in','tout':'transfers_out'})
G[['ym','hires','exits','transfers_in','transfers_out','drp']].to_csv(f'{O}/monthly.csv', index=False)
Gi=G.set_index('ym')
for k,ym in (('sep_exits_sep24','202409'),('sep_exits_sep25','202509'),('exits_dec25','202512'),('exits_jan26','202601'),
             ('hires_oct26','202610'),('exits_oct26','202610'),('hires_mar25','202503')):
    F[k]=int(Gi.loc[ym,'exits' if 'exits' in k else 'hires'])
F['drp_sep25']=int(Gi.loc['202509','drp'])
F['avg_hires_24']=int(round(Gi.loc['202401':'202410','hires'].mean())); F['avg_hires_26']=int(round(Gi.loc['202601':'202610','hires'].mean()))
F['avg_exits_26']=int(round(Gi.loc['202601':'202610','exits'].mean()))

# ---------------- group master ----------------
groups=sorted(set(e24.index)|set(e25.index)|set(e26.index)|set(P.grp))
M=pd.DataFrame(index=pd.Index(groups,name='grp'))
M['title']=[TITLE.get(g,'') for g in groups]
for nm,e in (('n24',e24),('n25',e25),('n26',e26)): M[nm]=e['n'].reindex(groups).fillna(0).astype(int)
M['idx26']=np.where(M.n24>0,100*M.n26/M.n24,np.nan)
M['cls']=['MIXED' if g=='WFIRE' else ('E1' if g in E1 else 'NON') for g in groups]
for s in ('24','25','26','t12','jo24','jo25','jo26'):
    f=P[W[s]].groupby(['grp','g'])['count'].sum().unstack(fill_value=0)
    for c in ('hire','exit','tin','tout'):
        if c not in f: f[c]=0
    M['hires_'+s]=f['hire'].reindex(groups).fillna(0).astype(int); M['exits_'+s]=f['exit'].reindex(groups).fillna(0).astype(int)
    if s in ('24','25','26','t12'): M['rr_'+s]=np.where(M['exits_'+s]>0, M['hires_'+s]/M['exits_'+s], np.nan)
M['drp_25']=P[(P.yr=='2025')&(P.drp=='Y')].groupby('grp')['count'].sum().reindex(groups).fillna(0).astype(int)
for s in ('jo24','jo25','jo26'): M['net_'+s]=M['hires_'+s]-M['exits_'+s]
# composition, Oct 2024 and Oct 2026 stocks
def comp(e,suf):
    c=pd.DataFrame(index=e.index)
    c['ba'+suf]=np.where(e.ek>0,e.ba/e.ek,np.nan); c['stem'+suf]=np.where(e.n>0,e.stem/e.n,np.nan)
    c['pay'+suf]=np.where(e.pay_n>0,e.pay_s/e.pay_n,np.nan); c['paycov'+suf]=np.where(e.n>0,e.pay_n/e.n,np.nan)
    c['edcov'+suf]=np.where(e.n>0,e.ek/e.n,np.nan)
    c['los'+suf]=np.where(e.los_n>0,e.los_s/e.los_n,np.nan); c['gr'+suf]=np.where(e.gr_n>0,e.gr_s/e.gr_n,np.nan)
    c['u35'+suf]=np.where(e.n>0,e.u35/e.n,np.nan); c['a55'+suf]=np.where(e.n>0,e.a55/e.n,np.nan)
    return c
M=M.join(comp(e24,'24')).join(comp(e26,'26'))
L=M[(M.n24>=1000)&~M.index.isin(['INVALID','UNKNOWN'])].copy()
F['nL']=len(L); F['L_emp24']=int(L.n24.sum()); F['L_share']=r2(100*L.n24.sum()/F['n24'],1)
F['nE1']=int((L.cls=='E1').sum()); F['nNON']=int((L.cls=='NON').sum())
F['invalid']={'n24':int(M.loc['INVALID','n24']),'idx26':r2(M.loc['INVALID','idx26'],1)}
F['wfire']={'n24':int(M.loc['WFIRE','n24']),'n26':int(M.loc['WFIRE','n26']),'idx26':r2(M.loc['WFIRE','idx26'],1),
            '0456':[int(e24.n.get('WFIRE',0))]}
for o in ('0456','0462'):
    d24=pd.read_csv(f'{B}/agg/emp_202410_occ.csv',dtype={'occ':str}).set_index('occ').n; d26=pd.read_csv(f'{B}/agg/emp_202610_occ.csv',dtype={'occ':str}).set_index('occ').n
    F['wfire'][o]=[int(d24.get(o,0)),int(d26.get(o,0))]

# ---------------- skill indices ----------------
def zs(s): return (s-s.mean())/s.std(ddof=1)
S3=L[L.ba24.notna()&L.pay24.notna()&(L.paycov24>0)].copy()
L['skill']=np.nan; L.loc[S3.index,'skill']=pd.concat([zs(S3.ba24),zs(S3.stem24),zs(np.log(S3.pay24))],axis=1).mean(axis=1)
for c,src in (('z_ba',S3.ba24),('z_stem',S3.stem24),('z_logpay',np.log(S3.pay24))):
    L[c]=np.nan; L.loc[S3.index,c]=zs(src)
S3c=L[L.ba24.notna()&L.pay24.notna()&(L.paycov24>=0.5)]
L['skill_pc50']=np.nan; L.loc[S3c.index,'skill_pc50']=pd.concat([zs(S3c.ba24),zs(S3c.stem24),zs(np.log(S3c.pay24))],axis=1).mean(axis=1)
S2=L[L.ba24.notna()]
L['skill2']=np.nan; L.loc[S2.index,'skill2']=pd.concat([zs(S2.ba24),zs(S2.stem24)],axis=1).mean(axis=1)
def reason(r):
    if np.isnan(r.skill):
        if not (r.paycov24>0): return 'excluded from 3-component index: pay redacted for all employees'
        return 'excluded: education data missing'
    return 'included'
L['skill_status']=[reason(r) for _,r in L.iterrows()]
F['n_skill']=int(L.skill.notna().sum()); F['n_skill_pc50']=int(L.skill_pc50.notna().sum()); F['n_skill2']=int(L.skill2.notna().sum())
F['pay_redacted_groups']=[[g,TITLE[g].title(),int(L.loc[g,'n24']),L.loc[g,'cls']] for g in L.index[L.skill.isna()]]
F['paycov_median']=r2(L.loc[L.skill.notna(),'paycov24'].median(),2)
F['paycov_lt50']=int(((L.paycov24<0.5)&L.skill.notna()).sum())
def rho(x,y):
    m=x.notna()&y.notna(); r,p=stats.spearmanr(x[m],y[m]); return [r2(r),float(p),int(m.sum())]
RH={}
for sk in ('skill','skill_pc50','skill2'):
    for out in ('rr_26','idx26','rr_25','rr_24','rr_t12'):
        RH[f'{sk}|{out}|all']=rho(L[sk],L[out])
        sub=L[L.cls=='NON']; RH[f'{sk}|{out}|non']=rho(sub[sk],sub[out])
F['rho']=RH
q=L[L.skill.notna()].copy(); q['q']=pd.qcut(q.skill,4,labels=['Q1 (lowest)','Q2','Q3','Q4 (highest)'])
F['quartiles']=[[str(k),len(d),int(d.n24.sum()),r2(100*d.n26.sum()/d.n24.sum(),1),
   r2(d.hires_24.sum()/d.exits_24.sum()),r2(d.hires_25.sum()/d.exits_25.sum()),r2(d.hires_26.sum()/d.exits_26.sum())]
   for k,d in q.groupby('q',observed=True)]
L['skill_q']=q['q'].astype(str).reindex(L.index)

# ---------------- RQ1-RQ4 ----------------
bins=[-1,80,90,95,100,1e9]; labs=['Below 80','80 to below 90','90 to below 95','95 to below 100','100 or above']
L['band']=pd.cut(L.idx26,bins=bins,labels=labs,right=False)
bt=L.groupby('band',observed=True).agg(groups=('n24','size'),emp24=('n24','sum')).reset_index()
F['bands']=[[str(r.band),int(r.groups),int(r.emp24),r2(100*r.emp24/L.n24.sum(),1)] for r in bt.itertuples()]
F['below90_L']=r2(100*L.loc[L.idx26<90,'n24'].sum()/L.n24.sum(),1)
ALLV=M[(M.n24>0)&~M.index.isin(['INVALID','UNKNOWN'])]
F['below90_allvalid']=r2(100*ALLV.loc[ALLV.idx26<90,'n24'].sum()/ALLV.n24.sum(),1)
F['at_above_groups']=int((L.idx26>=100).sum()); F['at_above_share']=r2(100*L.loc[L.idx26>=100,'n24'].sum()/L.n24.sum(),1)
F['losing_groups']=int((L.rr_26<1).sum()); F['rr26_n']=int(L.rr_26.notna().sum())
F['losing_share']=r2(100*L.loc[L.rr_26<1,'n24'].sum()/L.n24.sum(),1)
F['typical_idx']=r2(L.idx26.median(),1)
for s in ('jo24','jo25','jo26'):
    F['netpos_'+s]=int((L['net_'+s]>0).sum()); F['netpos_share_'+s]=r2(100*L.loc[L['net_'+s]>0,'n24'].sum()/L.n24.sum(),1)
    F['net_gov_'+s]=int(P[W[s]&(P.g=='hire')]['count'].sum()-P[W[s]&(P.g=='exit')]['count'].sum())
def quad(r):
    if np.isnan(r.rr_26): return 'No 2026 exits'
    # labels describe personnel flows (external hires vs exits), not changes in headcount
    if r.idx26<100: return 'Below baseline, exits exceed external hires' if r.rr_26<1 else 'Below baseline, hires at or above exits'
    return 'At or above baseline, hires at or above exits' if r.rr_26>=1 else 'At or above baseline, exits exceed external hires'
L['status']=[quad(r) for _,r in L.iterrows()]
F['status']=[[k,int((L.status==k).sum()),r2(100*L.loc[L.status==k,'n24'].sum()/L.n24.sum(),1)] for k in
   ['Below baseline, exits exceed external hires','Below baseline, hires at or above exits','At or above baseline, hires at or above exits','At or above baseline, exits exceed external hires']]

# focus and lists
def row(g): r=L.loc[g]; return [TITLE[g].title(),g,int(r.n24),int(r.n26),r2(r.idx26,1),r2(r.rr_24),r2(r.rr_25),r2(r.rr_26),int(r.hires_26),int(r.exits_26),r.cls]
F['focus']=[row(g) for g in FOCUS+COMP]
BIG=L[L.n24>=5000]
F['worst']=[row(g) for g in BIG.sort_values('idx26').index[:8]]
F['best']=[row(g) for g in BIG.sort_values('idx26',ascending=False).index[:8]]
for g,k in (('0512','irs'),('0592','taxex'),('0301','m0301'),('1165','loan'),('0110','econ'),('1035','pubaff'),('0570','fiexam')):
    r=L.loc[g]; F[k]={'n24':int(r.n24),'n26':int(r.n26),'idx':r2(r.idx26,1),'rr26':r2(r.rr_26),'h26':int(r.hires_26),'x26':int(r.exits_26)}
F['comp_focus']=[[TITLE[g].title(),g,r2(L.loc[g,'los24'],1),r2(L.loc[g,'los26'],1),r2(100*L.loc[g,'u35'+'24'],1),r2(100*L.loc[g,'u3526'],1),
                  r2(100*L.loc[g,'a5524'],1),r2(100*L.loc[g,'a5526'],1)] for g in ['0343','2210','0201','1102','1530','0610','1811']]
def wav(col,w,D=M): d=D[D[col].notna()&(D[w]>0)]; return (d[col]*d[w]).sum()/d[w].sum()
F['gov_los']=[r2(wav('los24','n24'),1),r2(wav('los26','n26'),1)]
F['gov_u35']=[r2(100*wav('u3524','n24'),1),r2(100*wav('u3526','n26'),1)]
F['gov_a55']=[r2(100*wav('a5524','n24'),1),r2(100*wav('a5526','n26'),1)]

# exemption comparison
def grpstats(D):
    return {'groups':len(D),'emp24':int(D.n24.sum()),'idx26':r2(100*D.n26.sum()/D.n24.sum(),1),
            'rr24':r2(D.hires_24.sum()/D.exits_24.sum()),'rr25':r2(D.hires_25.sum()/D.exits_25.sum()),'rr26':r2(D.hires_26.sum()/D.exits_26.sum()),
            'hires26':int(D.hires_26.sum())}
F['E1']=grpstats(L[L.cls=='E1']); F['NON']=grpstats(L[L.cls=='NON'])
LL=L[L.cls!='MIXED']
F['E1_hireshare26']=r2(100*L.loc[L.cls=='E1','hires_26'].sum()/LL.hires_26.sum(),1)
F['E1_empshare']=r2(100*L.loc[L.cls=='E1','n24'].sum()/LL.n24.sum(),1)
F['E1_hireshare25']=r2(100*L.loc[L.cls=='E1','hires_25'].sum()/LL.hires_25.sum(),1)
# the shares above use the groups in the exemption comparison; governmentwide versions use all recorded external hires
F['nCMP']=int(len(LL)); F['E1_hires26']=int(L.loc[L.cls=='E1','hires_26'].sum()); F['cmp_hires26']=int(LL.hires_26.sum())
F['E1_hireshare26_gov']=r2(100*F['E1_hires26']/F['hires_26'],1)
F['E1_hireshare25_gov']=r2(100*L.loc[L.cls=='E1','hires_25'].sum()/F['hires_25'],1)
F['E1_empshare_gov']=r2(100*L.loc[L.cls=='E1','n24'].sum()/F['n24'],1)
# narrower: clinical series exempt only at VA (cell level)
ods={y:pd.read_csv(f'{B}/agg/emp_{y}_occdept.csv',dtype={'occ':str,'dept':str}) for y in ('202410','202510','202610')}
def cellcls(o,d):
    if o in ('0456','0462','000*','UNKN'): return 'EXCL'
    if o in CLIN: return 'E1n' if d=='VA' else 'NONn'
    return 'E1n' if o in E1 else 'NONn'
for y in ods: ods[y]['c']=[cellcls(o,d) for o,d in zip(ods[y].occ,ods[y].dept)]
P['c']=[cellcls(o,d) for o,d in zip(P.occ,P.dept)]
nar={}
for c in ('E1n','NONn'):
    s24=ods['202410'].loc[ods['202410'].c==c,'n'].sum(); s26=ods['202610'].loc[ods['202610'].c==c,'n'].sum()
    h=P[W['26']&(P.c==c)&(P.g=='hire')]['count'].sum(); x=P[W['26']&(P.c==c)&(P.g=='exit')]['count'].sum()
    nar[c]={'emp24':int(s24),'idx26':r2(100*s26/s24,1),'rr26':r2(h/x),'hires26':int(h)}
F['narrow']=nar; F['narrow_hireshare26']=r2(100*nar['E1n']['hires26']/(nar['E1n']['hires26']+nar['NONn']['hires26']),1)

# ---------------- departments ----------------
D=pd.DataFrame({y[2:]:ods[y].groupby('dept')['n'].sum() for y in ('202410','202510','202610')}).fillna(0).astype(int)
D.columns=['n24','n25','n26']
D['idx26']=np.where(D.n24>0,100*D.n26/D.n24,np.nan); D['name']=[dept_n.get(d,'') for d in D.index]
f=P[W['26']].groupby(['dept','g'])['count'].sum().unstack(fill_value=0)
D['hires26']=f['hire'].reindex(D.index).fillna(0).astype(int); D['exits26']=f['exit'].reindex(D.index).fillna(0).astype(int)
D['rr26']=np.where(D.exits26>0,D.hires26/D.exits26,np.nan)
D=D.sort_values('n24',ascending=False); D.to_csv(f'{O}/departments_full.csv')
F['depts']=[[str(r['name']).title(),d,int(r.n24),int(r.n26),r2(r.idx26,1),r2(r.rr26)] for d,r in D.head(15).iterrows()]
for d,k in (('TR','tr'),('EP','epa'),('NN','nasa'),('HS','dhs'),('DOD','dod'),('VA','va'),('AM','usaid'),('ST','state'),('DN','doe'),('AG','usda'),('HE','hhs')):
    F['d_'+k]={'n24':int(D.loc[d,'n24']),'n26':int(D.loc[d,'n26']),'idx':r2(D.loc[d,'idx26'],1),'rr26':r2(D.loc[d,'rr26'])}
F['zero_depts']=[[d,D.loc[d,'name'].title() if D.loc[d,'name'] else d,int(D.loc[d,'n24'])] for d in D.index[(D.n26==0)&(D.n24>0)]]

# ---------------- years of federal service & profiles (matched Jan-Oct windows) ----------------
C=pd.read_csv(f'{B}/agg/flows_comp2.csv.gz', dtype={'file_ym':str,'occ':str})
C['yr']=C.file_ym.str[:4]; C['mo']=C.file_ym.str[4:6]
prof={}
for grp in ('hire','exit'):
    for yr in ('2024','2025','2026'):
        d=C[(C.grp==grp)&(C.yr==yr)&(C.mo<='10')].sum(numeric_only=True)
        prof[f'{grp}_{yr[2:]}']={'n':int(d.n),'yrs_service_M':r2(d.los_s/1e6,2),'mean_service':r2(d.los_s/d.los_n,1),
            'service_cov':r2(d.los_n/d.n,3),'grade':r2(d.gr_s/d.gr_n,1),'ba':r2(100*d.ba/d.ek,1),'edcov':r2(d.ek/d.n,3),
            'u35':r2(100*d.u35/d.n,1),'a55':r2(100*d.a55/d.n,1),'pay':int(round(d.pay_s/d.pay_n)) if d.pay_n>0 else None,'paycov':r2(d.pay_n/d.n,3)}
F['prof']=prof
for yr in ('24','25','26'):
    assert prof[f'exit_{yr}']['n']==F['exits_'+yr], (yr, prof[f'exit_{yr}']['n'], F['exits_'+yr])
    assert prof[f'hire_{yr}']['n']==F['hires_'+yr]

# ---------------- reconciliation ----------------
REC=[]
tot={'2410':F['n24'],'2510':F['n25'],'2610':F['n26']}
for (a,b),wins in ((('2410','2510'),[('202411','202510'),('202410','202509')]),(('2510','2610'),[('202511','202610'),('202510','202609')])):
    for lo,hi in wins:
        w=win(lo,hi); f=P[w].groupby('g')['count'].sum()
        ds=tot[b]-tot[a]; ne=int(f.hire-f.exit); na=int(f.hire+f.tin-f.exit-f.tout)
        REC.append({'stocks':f'Oct 20{a[:2]} to Oct 20{b[:2]}','window':f'{lo}-{hi}','dstock':int(ds),'hires':int(f.hire),'exits':int(f.exit),
                    'tin':int(f.tin),'tout':int(f.tout),'net_ext':ne,'net_all':na,'resid':int(ds-na),'resid_pct_stock':r2(100*(ds-na)/tot[a],2)})
F['recon']=REC
def deptrec(y0,y1,lo,hi):
    s0=ods[y0].groupby('dept')['n'].sum(); s1=ods[y1].groupby('dept')['n'].sum()
    f=P[win(lo,hi)].groupby(['dept','g'])['count'].sum().unstack(fill_value=0)
    R=pd.DataFrame({'s0':s0,'s1':s1}).fillna(0).join(f,how='outer').fillna(0)
    R['net']=R.hire+R.tin-R.exit-R.tout; R['resid']=(R.s1-R.s0)-R.net
    return R.sort_values('resid')
R1=deptrec('202410','202510','202411','202510'); R2=deptrec('202510','202610','202511','202610')
R1.to_csv(f'{O}/recon_dept_y1.csv'); R2.to_csv(f'{O}/recon_dept_y2.csv')
F['recon_dod']={'y1':int(R1.loc['DOD','resid']),'y2':int(R2.loc['DOD','resid']),'y2_share':r2(100*R2.loc['DOD','resid']/R2.resid.sum(),0)}
F['recon_y2_top']=[[dept_n.get(d,d).title(),int(R2.loc[d,'resid']),r2(100*R2.loc[d,'resid']/R2.loc[d,'s0'],1)] for d in R2.index[:6]]
F['recon_y2_nonDOD']=int(R2.drop('DOD').resid.sum())
# component (agency) level, if snapshot component files exist
if all(os.path.exists(f'{B}/agg/emp_{y}_comp.csv') for y in ('202510','202610')):
    cs={y:pd.read_csv(f'{B}/agg/emp_{y}_comp.csv',dtype=str) for y in ('202410','202510','202610') if os.path.exists(f'{B}/agg/emp_{y}_comp.csv')}
    for y in cs: cs[y]['n']=cs[y].n.astype(int)
    def agrec(y0,y1,lo,hi):
        s0=cs[y0][cs[y0].dept=='DOD'].groupby('agency')['n'].sum(); s1=cs[y1][cs[y1].dept=='DOD'].groupby('agency')['n'].sum()
        f=P[win(lo,hi)&(P.dept=='DOD')].groupby(['agency','g'])['count'].sum().unstack(fill_value=0)
        R=pd.DataFrame({'s0':s0,'s1':s1}).fillna(0).join(f,how='outer').fillna(0)
        R['net']=R.hire+R.tin-R.exit-R.tout; R['resid']=(R.s1-R.s0)-R.net
        return R.sort_values('resid')
    RA2=agrec('202510','202610','202511','202610'); RA2.to_csv(f'{O}/recon_dod_agency_y2.csv')
    F['recon_dod_agency_y2']=[[a,int(RA2.loc[a,'s0']),int(RA2.loc[a,'s1']),int(RA2.loc[a,'net']),int(RA2.loc[a,'resid'])] for a in RA2.index[:6]]
    if '202410' in cs:
        RA1=agrec('202410','202510','202411','202510'); RA1.to_csv(f'{O}/recon_dod_agency_y1.csv')
        F['recon_dod_agency_y1']=[[a,int(RA1.loc[a,'s0']),int(RA1.loc[a,'s1']),int(RA1.loc[a,'net']),int(RA1.loc[a,'resid'])] for a in RA1.index[:6]]
# illustrative scenarios for the unexplained 2025-26 difference (not statistical bounds: timing and nature unknown)
res_y2=REC[2]['resid']
F['scen_rr26_prorated']=r2(F['hires_26']/(F['exits_26']+abs(res_y2)*10/12))   # ten-twelfths placed in Jan-Oct 2026, all as exits
F['scen_rr26_all']=r2(F['hires_26']/(F['exits_26']+abs(res_y2)))              # all of it placed in Jan-Oct 2026, all as exits
F['scen_idx26_missing']=r2(100*(F['n26']+abs(res_y2))/F['n24'],1)             # all of it employees missing from the Oct 2026 snapshot

# ---------------- sensitivity: excluding DOD and USDA ----------------
X=P[~P.dept.isin(['DOD','AG'])]
sx={}
for s in ('24','25','26'):
    w=(X.file_ym>=f'20{s}01')&(X.file_ym<=f'20{s}10'); sx['rr'+s]=r2(X[w&(X.g=='hire')]['count'].sum()/X[w&(X.g=='exit')]['count'].sum())
o24=ods['202410'][~ods['202410'].dept.isin(['DOD','AG'])]; o26=ods['202610'][~ods['202610'].dept.isin(['DOD','AG'])]
sx['idx26']=r2(100*o26.n.sum()/o24.n.sum(),1)
gx24=o24.assign(grp=o24.occ.map(grp_of)).groupby('grp').n.sum(); gx26=o26.assign(grp=o26.occ.map(grp_of)).groupby('grp').n.sum()
w26=(X.file_ym>='202601')&(X.file_ym<='202610')
fx=X[w26].groupby(['grp','g'])['count'].sum().unstack(fill_value=0)
L['idx26_x']=100*gx26.reindex(L.index).fillna(0)/gx24.reindex(L.index)
L['rr26_x']=fx['hire'].reindex(L.index)/fx['exit'].reindex(L.index).replace(0,np.nan)
sx['rho_skill_rr26']=rho(L.skill,L.rr26_x); sx['rho_skill_idx26']=rho(L.skill,L.idx26_x)
for c in ('E1','NON'):
    d=L[(L.cls==c)&(gx24.reindex(L.index).fillna(0)>0)]
    sx['idx26_'+c]=r2(100*gx26.reindex(d.index).fillna(0).sum()/gx24.reindex(d.index).fillna(0).sum(),1)
    sx['rr26_'+c]=r2(fx['hire'].reindex(d.index).fillna(0).sum()/fx['exit'].reindex(d.index).fillna(0).sum())
sx['focus']=[[g,r2(L.loc[g,'idx26_x'],1),r2(L.loc[g,'rr26_x'])] for g in FOCUS]
F['sens_noDODAG']=sx

# skill gradient inside vs outside Defense
def rr_sub(mask, minexits=0):
    f=P[W['26']&mask].groupby(['grp','g'])['count'].sum().unstack(fill_value=0)
    ex=f['exit'].reindex(L.index).fillna(0); rr=f['hire'].reindex(L.index)/ex.replace(0,np.nan)
    return rr.where(ex>=minexits)
F['rho_in_dod']=rho(L.skill, rr_sub(P.dept=='DOD', 20)); F['rho_out_dod']=rho(L.skill, rr_sub(P.dept!='DOD'))

# allocation of exits with no reported occupation (department-specific, proportional to recorded exits)
wk=P[W['26']&(P.g=='exit')]
unk=wk[wk.grp=='UNKNOWN'].groupby('dept')['count'].sum()
kn=wk[wk.grp!='UNKNOWN'].groupby(['dept','grp'])['count'].sum().reset_index()
kn['dtot']=kn.groupby('dept')['count'].transform('sum')
kn['alloc']=kn['count']+kn.dept.map(unk).fillna(0)*kn['count']/kn.dtot
ex_alloc=kn.groupby('grp')['alloc'].sum().reindex(L.index)
L['rr26_alloc']=L.hires_26/ex_alloc.replace(0,np.nan)
F['alloc']={'losing':int((L.rr26_alloc<1).sum()),'losing_share':r2(100*L.loc[L.rr26_alloc<1,'n24'].sum()/L.n24.sum(),1),
            'unk_exits_26':int(unk.sum()),'unk_share_26':r2(100*unk.sum()/wk['count'].sum(),1),
            'unk_share_top':[[dept_n.get(d,d).title(),r2(100*unk[d]/(unk[d]+kn[kn.dept==d]['count'].sum()),1)] for d in unk.sort_values(ascending=False).index[:5]],
            'focus':[[g,r2(L.loc[g,'rr_26']),r2(L.loc[g,'rr26_alloc'])] for g in FOCUS+['0512']],
            'flip':[[g,TITLE[g].title(),r2(L.loc[g,'rr_26'],3),r2(L.loc[g,'rr26_alloc'],3)] for g in L.index[(L.rr_26>=1)&(L.rr26_alloc<1)]],
            'rho_skill':rho(L.skill,L.rr26_alloc)}
E1a=L[L.cls=='E1']; NONa=L[L.cls=='NON']
F['alloc']['rr26_E1']=r2(E1a.hires_26.sum()/ex_alloc.reindex(E1a.index).sum()); F['alloc']['rr26_NON']=r2(NONa.hires_26.sum()/ex_alloc.reindex(NONa.index).sum())

# Army-excluded staffing (October 2026 Army status records documented as incomplete)
if os.path.exists(f'{B}/agg/emp_202410_comp.csv'):
    c24=pd.read_csv(f'{B}/agg/emp_202410_comp.csv',dtype=str); c26=pd.read_csv(f'{B}/agg/emp_202610_comp.csv',dtype=str)
    for c in (c24,c26): c['n']=c.n.astype(int); c['grp']=c.occ.map(lambda o: grp_of(str(o).zfill(4)) if o!='000*' else 'INVALID')
    a24=c24[c24.agency!='AR']; a26=c26[c26.agency!='AR']
    F['noArmy']={'idx_gov':r2(100*a26.n.sum()/a24.n.sum(),1),'army_n24':int(c24[c24.agency=='AR'].n.sum()),'army_n26':int(c26[c26.agency=='AR'].n.sum())}
    g24=a24.groupby('grp').n.sum(); g26=a26.groupby('grp').n.sum()
    F['noArmy']['focus']=[[g,r2(100*g26.get(g,0)/g24.get(g,np.nan),1),r2(L.loc[g,'idx26'],1)] for g in FOCUS+COMP]
    for c in ('E1','NON'):
        idx=L.index[L.cls==c]; F['noArmy']['idx_'+c]=r2(100*g26.reindex(idx).fillna(0).sum()/g24.reindex(idx).fillna(0).sum(),1)
    F['noArmy']['below90']=r2(100*sum(g24.get(g,0) for g in L.index if g24.get(g,0)>0 and 100*g26.get(g,0)/g24.get(g,0)<90)/sum(g24.get(g,0) for g in L.index),1)

# ---------------- outputs ----------------
L.to_csv(f'{O}/groups_master.csv')
pub=L[['title','cls','n24','n25','n26','idx26','hires_24','exits_24','rr_24','hires_25','exits_25','rr_25','hires_26','exits_26','rr_26',
       'drp_25','status','ba24','stem24','pay24','paycov24','z_ba','z_stem','z_logpay','skill','skill_pc50','skill2','skill_q','skill_status']].copy()
pub.to_csv(f'{O}/groups_public.csv')
# trend file (dashboard selector)
T=P[P.grp.isin(L.index)&P.g.isin(['hire','exit'])].groupby(['grp','file_ym','g'])['count'].sum().unstack(fill_value=0).reset_index()
T.columns=['grp','ym','exits','hires']; T=T[['grp','ym','hires','exits']]; T.to_csv(f'{O}/trend.csv',index=False)
# occupation x department cells (n24>=100)
cd={y:ods[y].assign(grp=ods[y].occ.map(grp_of)).groupby(['grp','dept']).n.sum() for y in ods}
CD=pd.DataFrame({'n24':cd['202410'],'n26':cd['202610']}).fillna(0).astype(int).reset_index()
CD=CD[CD.grp.isin(L.index)&(CD.n24>=100)]
fc=P[W['26']].groupby(['grp','dept','g'])['count'].sum().unstack(fill_value=0).reset_index()
CD=CD.merge(fc[['grp','dept','hire','exit']],on=['grp','dept'],how='left').fillna({'hire':0,'exit':0})
CD['idx26']=100*CD.n26/CD.n24; CD['rr26']=np.where(CD.exit>0,CD.hire/CD.exit,np.nan)
CD['title']=CD.grp.map(TITLE); CD['dept_name']=CD.dept.map(lambda d: dept_n.get(d,d))
CD.to_csv(f'{O}/occdept.csv',index=False)
F['occdept_cells']=len(CD)
json.dump(F,open(f'{O}/facts.json','w'),indent=1,default=lambda o: o.item() if hasattr(o,'item') else str(o))
print(json.dumps({k:F[k] for k in ['n24','n26','idx_gov','hires_24','exits_24','rr_24','hires_25','exits_25','rr_25','hires_26','exits_26','rr_26',
  'hire_chg_26v24','exit_chg_26v24','drp_total','nL','nE1','nNON','below90_L','below90_allvalid','at_above_groups','losing_groups','losing_share',
  'n_skill','n_skill_pc50','n_skill2','paycov_median','paycov_lt50','E1','NON','narrow','E1_hireshare26','E1_empshare','scen_rr26_prorated','scen_rr26_all','scen_idx26_missing',
  'recon_dod','recon_y2_nonDOD','sens_noDODAG','status','quartiles','bands','netpos_jo24','netpos_jo26','typical_idx','wfire','invalid']},indent=0,default=str)[:6000])
print('RHO:'); [print(k,v) for k,v in RH.items() if '|rr_t12|' not in k]
print('profiles:'); [print(k,v) for k,v in prof.items()]
print('recon:'); [print(r) for r in REC]
print('dod agency y2:', F.get('recon_dod_agency_y2')); print('dod agency y1:', F.get('recon_dod_agency_y1'))
