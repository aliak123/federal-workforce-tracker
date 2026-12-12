#!/usr/bin/env python3
# Writes the dashboard data files (out2/dash/*.csv) from analysis2.py's outputs. Nothing is typed by hand:
# every value comes from out2/*.csv, out2/facts.json or agg/flows_rawcounts.csv.
import pandas as pd, numpy as np, json, os, sys
from pathlib import Path
B = str(Path(os.environ.get('FWRT_BASE', Path(__file__).resolve().parents[1])).resolve()); O = f'{B}/out2'
D = sys.argv[1] if len(sys.argv) > 1 else f'{O}/dash'
os.makedirs(D, exist_ok=True)
F = json.load(open(f'{O}/facts.json'))
SMALL = {'and', 'of', 'the', 'for', 'in', 'on', 'to', 'a', 'an', 'or', 'by', 'with', 'at', 'as', 'vs', 'from', 'into', 'per'}
def tc(s):
    w = str(s).lower().split(' ')
    t = ' '.join(x if (i > 0 and x in SMALL) else x[:1].upper() + x[1:] for i, x in enumerate(w))
    return t.replace('U.s.', 'U.S.').replace(' Combined)', ' combined)')
r4 = lambda s: s.astype(float).round(4)
CLS = {'E1': 'Exemption-related', 'NON': 'Other', 'MIXED': 'Mixed (reclassified)'}

# totals
pd.DataFrame({'snapshot': ['2024-10', '2025-10', '2026-10'], 'employment': [F['n24'], F['n25'], F['n26']]}).to_csv(f'{D}/totals.csv', index=False)

# monthly (every record, governmentwide)
pd.read_csv(f'{O}/monthly.csv', dtype={'ym': str}).to_csv(f'{D}/monthly.csv', index=False)

# occupations (large groups)
M = pd.read_csv(f'{O}/groups_master.csv', dtype={'grp': str}).set_index('grp')
P = pd.read_csv(f'{O}/groups_public.csv', dtype={'grp': str})
occ = pd.DataFrame({'occ': P.grp, 'title': P.title.map(tc), 'exemption': P.cls.map(CLS), 'n24': P.n24, 'n25': P.n25, 'n26': P.n26,
    'idx26': r4(P.idx26), 'hires24': P.hires_24, 'exits24': P.exits_24, 'rr24': r4(P.rr_24), 'hires25': P.hires_25, 'exits25': P.exits_25,
    'rr25': r4(P.rr_25), 'hires26': P.hires_26, 'exits26': P.exits_26, 'rr26': r4(P.rr_26), 'rr26_alloc': r4(M.loc[P.grp, 'rr26_alloc'].values),
    'status': P.status, 'drp25': P.drp_25, 'ba_share24': r4(P.ba24), 'stem_share24': r4(P.stem24), 'mean_pay24': P.pay24.astype(float).round(0),
    'pay_coverage24': r4(P.paycov24), 'z_ba': r4(P.z_ba), 'z_stem': r4(P.z_stem), 'z_logpay': r4(P.z_logpay), 'skill_index': r4(P.skill),
    'skill_index_pc50': r4(P.skill_pc50), 'skill_index_2comp': r4(P.skill2), 'skill_quartile': P.skill_q, 'skill_status': P.skill_status})
assert len(occ) == 236 and occ.n24.sum() == F['L_emp24']
occ.to_csv(f'{D}/occupations.csv', index=False)

# departments (25 largest by October 2024 employment)
DF = pd.read_csv(f'{O}/departments_full.csv').sort_values('n24', ascending=False).head(25)
pd.DataFrame({'dept': DF.dept, 'name': DF.name.map(tc), 'n24': DF.n24, 'n25': DF.n25, 'n26': DF.n26, 'idx26': r4(DF.idx26),
              'hires26': DF.hires26, 'exits26': DF.exits26, 'rr26': r4(DF.rr26)}).to_csv(f'{D}/departments.csv', index=False)

# skill-index quartiles
pd.DataFrame(F['quartiles'], columns=['quartile', 'groups', 'emp24', 'idx26', 'rr24', 'rr25', 'rr26']).to_csv(f'{D}/quartiles.csv', index=False)

# monthly flows by occupation: every group-month, zero where a group had no hires or exits
T = pd.read_csv(f'{O}/trend.csv', dtype={'grp': str, 'ym': str}).rename(columns={'grp': 'occ'})
months = sorted(T.ym.unique()); assert len(months) == 34
full = pd.MultiIndex.from_product([sorted(occ.occ), months], names=['occ', 'ym']).to_frame(index=False)
T2 = full.merge(T, on=['occ', 'ym'], how='left').fillna({'hires': 0, 'exits': 0})
T2[['hires', 'exits']] = T2[['hires', 'exits']].astype(int)
assert T2.hires.sum() == T.hires.sum() and T2.exits.sum() == T.exits.sum()
T2.to_csv(f'{D}/trend.csv', index=False)

# occupation by department (cells with at least 100 employees in October 2024)
C = pd.read_csv(f'{O}/occdept.csv', dtype={'grp': str})
pd.DataFrame({'occ': C.grp, 'title': C.title.map(tc), 'dept': C.dept, 'dept_name': C.dept_name.map(tc), 'n24': C.n24, 'n26': C.n26,
              'idx26': r4(C.idx26), 'hires26': C.hire.astype(int), 'exits26': C.exit.astype(int), 'rr26': r4(C.rr26)}).to_csv(f'{D}/occdept.csv', index=False)

# data checks
rec = F['recon']; y2 = [r for r in rec if r['window'] == '202511-202610'][0]
army = [a for a in F['recon_dod_agency_y2'] if a[0] == 'AR'][0][4]
raw = int(pd.read_csv(f'{B}/agg/flows_rawcounts.csv').raw_rows.sum())
checks = [('gap_2425_abs_pct', abs(rec[0]['resid_pct_stock'])), ('gap_2526_abs_pct', abs(y2['resid_pct_stock'])),
          ('gap_2526_dod_share', int(round(F['recon_dod']['y2_share']))), ('army_gap', army), ('unk_exit_share_26', F['alloc']['unk_share_26']),
          ('losing_alloc', F['alloc']['losing']), ('below90_noarmy', F['noArmy']['below90']), ('drp_flagged', F['drp_total']),
          ('rr26_scenario_prorated', F['scen_rr26_prorated']), ('rr26_scenario_all', F['scen_rr26_all']),
          ('idx26_scenario_missing', F['scen_idx26_missing']), ('rr26_transfer_adjusted', F['xfer']['26']['rr_adj']), ('records_counted', raw),
          ('rho_skill_rr26', F['rho']['skill|rr_26|all'][0]), ('rho_skill_rr24', F['rho']['skill|rr_24|all'][0]), ('rho_skill_idx26', F['rho']['skill|idx26|all'][0])]
pd.DataFrame([(k, str(v)) for k, v in checks], columns=['metric', 'value']).to_csv(f'{D}/checks.csv', index=False)  # str() keeps 71 and 5.0 as written
print('dashboard data written to', D)
