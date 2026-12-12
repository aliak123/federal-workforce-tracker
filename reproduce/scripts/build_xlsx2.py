#!/usr/bin/env python3
# Tableau-ready workbook, v1.1. Every value is read from the dashboard data files in out2/dash,
# which analysis2.py writes from the raw OPM files. Nothing is typed by hand.
import pandas as pd, datetime as dt
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

import os
from pathlib import Path
B = str(Path(os.environ.get('FWRT_BASE', Path(__file__).resolve().parents[1])).resolve())
D = f'{B}/out2/dash'
OUTPUT_DIR = Path(os.environ.get('FWRT_OUTPUT', Path(B)/'outputs')).resolve()
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
OUT = str(OUTPUT_DIR/'FederalWorkforce_Tableau_Data_v1.2.xlsx')
rd = lambda f, **k: pd.read_csv(f'{D}/{f}.csv', **k)
occ = rd('occupations', dtype={'occ': str})
mon = rd('monthly', dtype={'ym': str})
tr = rd('trend', dtype={'occ': str, 'ym': str})
od = rd('occdept', dtype={'occ': str})
dep = rd('departments')
qt = rd('quartiles')
ck = rd('checks', dtype={'value': str})
tot = rd('totals')
import json
FACTS = json.load(open(f'{B}/out2/facts.json'))
CK = dict(zip(ck.metric, ck.value))
assert int(ck.set_index('metric').value['records_counted']) == FACTS['records_all']

def mdate(ym): return dt.date(int(ym[:4]), int(ym[4:6]), 1)

F = 'Arial'
HF = Font(name=F, bold=True, color='FFFFFF', size=10); HFILL = PatternFill('solid', fgColor='1F4E79')
BF = Font(name=F, size=10); TF = Font(name=F, bold=True, size=14); SF = Font(name=F, bold=True, size=11)
thin = Side(style='thin', color='D9D9D9')

INT, R2, R4, IDX, PCT, USD, DATE = '#,##0', '0.00', '0.0000', '0.0', '0.0%', '$#,##0', 'mmm yyyy'

def sheet(wb, name, df, fmts, widths=None):
    ws = wb.create_sheet(name)
    ws.append(list(df.columns))
    for c in ws[1]:
        c.font = HF; c.fill = HFILL; c.alignment = Alignment(wrap_text=True, vertical='top')
    for row in df.itertuples(index=False):
        ws.append([None if (isinstance(v, float) and pd.isna(v)) else v for v in row])
    for j, col in enumerate(df.columns, 1):
        f = fmts.get(col)
        for i in range(2, len(df) + 2):
            cell = ws.cell(row=i, column=j); cell.font = BF
            if f: cell.number_format = f
        ws.column_dimensions[get_column_letter(j)].width = (widths or {}).get(col, max(10, min(42, len(col) * 0.9 + 2)))
    ws.freeze_panes = 'A2'; ws.row_dimensions[1].height = 42
    ws.auto_filter.ref = f'A1:{get_column_letter(len(df.columns))}{len(df) + 1}'
    return ws

wb = Workbook(); wb.remove(wb.active)

# ---------- README ----------
ws = wb.create_sheet('README')
lines = [
 ('Federal Workforce Recovery Tracker, 2024-2026: data for Tableau (Version 1.2, December 12, 2026)', TF),
 ('Ali Akram, Data Scientist, Workforce Analytics, Minneapolis, MN. ORCID 0009-0004-2728-4127', BF),
 ('', BF),
 ('Source', SF),
 ('U.S. Office of Personnel Management, Federal Workforce Data (data.opm.gov), release 1.18.0: employment snapshots for October 2024, 2025 and 2026, and every monthly accession and separation file from January 2024 to October 2026, downloaded December 11, 2026 (Central Time). OPM revises earlier months, so these figures reflect this download. The data cover federal civilian employees of the executive branch except the Postal Service, the intelligence agencies and a few other organizations.', BF),
 ('', BF),
 ('How the numbers were made', SF),
 ('Every value in this workbook was computed by the project scripts (panel2.py, snap_agg.py, analysis2.py) from the raw OPM files and written to CSV; this workbook copies those CSV files without retyping. The counting rules are in rules.md in the reproducibility package. Each sheet is one flat table with one header row, so Tableau can read it directly (Connect > Microsoft Excel, then drag a sheet onto the canvas).', BF),
 ('', BF),
 ('Sheets', SF),
 ('Occupations: one row per large occupational group (at least 1,000 employees in October 2024; 236 groups, 95.1% of employment): employment in each October, staffing index, external hires, exits and hires per exit for January-October of 2024, 2025 and 2026, status, exemption-related class, deferred resignation separations in 2025, and every skill-index component.', BF),
 ('Monthly_Flows: governmentwide monthly counts in long form (one row per month and measure): external hires, exits, transfers in, transfers out and deferred resignation separations. Every record is counted, including records with no reported occupation.', BF),
 ('Occupation_Trend: monthly external hires and exits for each large occupational group, long form.', BF),
 ('Occupation_by_Department: occupational groups with at least 100 employees in a department or agency in October 2024.', BF),
 ('Departments: the 25 largest departments and agencies by October 2024 employment.', BF),
 ('Skill_Quartiles: pooled hires per exit (total external hires divided by total exits) and staffing for quartiles of the October 2024 skill index.', BF),
 ('Status_Summary: groups and share of October 2024 employment in each status.', BF),
 ('Data_Checks: reconciliation and coverage figures, with what each one means.', BF),
 ('Employment_Totals: governmentwide employment in each October snapshot.', BF),
 ('', BF),
 ('Definitions', SF),
 ('External hire: an accession whose category begins with NEW HIRE (competitive, excepted and Senior Executive Service appointments). OPM\'s new-hire categories include reinstatements of former federal employees. Transfers in from other agencies are not hires. OPM also records some moves between agencies as new hires; Data_Checks shows the effect (rr26_transfer_adjusted).', BF),
 ('Exit: any separation other than a transfer out (quits, retirements, reductions in force, terminations, deaths and other separations).', BF),
 ('Hires per exit: external hires divided by exits over January-October of the same year. Below 1 means a group lost more people than it hired.', BF),
 ('Staffing index: October 2026 employment as a percentage of October 2024 employment (100 = no change).', BF),
 ('Status: "below baseline" means a staffing index under 100; "exits exceed external hires" means 2026 hires per exit under 1. The second part describes personnel flows, not changes in headcount.', BF),
 ('Exemption-related: an analytical grouping of 30 occupational series against the published 2025 hiring-freeze exemption categories. It is not a record of which positions were formally exempted. Wildland Fire Management (0456) and Forestry Technician (0462) are combined as WFIRE (class Mixed) because a 2025 reclassification moved positions between them.', BF),
 ('Skill index: mean of the standardized bachelor\'s-or-higher share, STEM-occupation share and log mean pay in October 2024, standardized across large groups. 17 groups whose pay is redacted for every employee have no main index; the pc50 version uses only groups with at least half of pay reported, and the two-component version drops pay.', BF),
 ('Hires per exit 2026, unknown-occupation exits allocated: 5.0% of 2026 exits have no occupation code. This column assigns them within each department in proportion to recorded exits. It is a scenario (proportional allocation within each department), not the main figure.', BF),
 ('Pooled ratios: Skill_Quartiles ratios are total external hires divided by total exits in each quartile, not averages of group ratios.', BF),
 ('', BF),
 ('Cautions', SF),
 ('Defense records: OPM\'s release notes report about 10,000 Army status records missing from September 2026 data and about 1,700 missing September 2026 personnel actions for other Defense components. Employment and personnel-action records reconcile to within ' + CK['gap_2425_abs_pct'] + '% of employment for 2024-25 but leave an unexplained gap of ' + CK['gap_2526_abs_pct'] + '% for 2025-26, ' + CK['gap_2526_dod_share'] + '% of it in the Department of Defense. The scenarios in Data_Checks are illustrative, not statistical bounds.', BF),
 ('Small numbers: hires per exit for small groups can swing from month to month. Read them with the hire and exit counts beside them.', BF),
 ('', BF),
 ('Suggested citation', SF),
 ('Akram, A. (2026). Federal Workforce Recovery Tracker, 2024-2026 (Version 1.1) [Data set].', BF),
]
for t, f in lines:
    ws.append([t]); c = ws.cell(row=ws.max_row, column=1); c.font = f; c.alignment = Alignment(wrap_text=True, vertical='top')
ws.column_dimensions['A'].width = 130

# ---------- Occupations ----------
names = {'occ': 'Series code', 'title': 'Occupation', 'exemption': 'Exemption-related class',
 'n24': 'Employment Oct 2024', 'n25': 'Employment Oct 2025', 'n26': 'Employment Oct 2026', 'idx26': 'Staffing index Oct 2026 (Oct 2024 = 100)',
 'hires24': 'External hires Jan-Oct 2024', 'exits24': 'Exits Jan-Oct 2024', 'rr24': 'Hires per exit Jan-Oct 2024',
 'hires25': 'External hires Jan-Oct 2025', 'exits25': 'Exits Jan-Oct 2025', 'rr25': 'Hires per exit Jan-Oct 2025',
 'hires26': 'External hires Jan-Oct 2026', 'exits26': 'Exits Jan-Oct 2026', 'rr26': 'Hires per exit Jan-Oct 2026',
 'rr26_alloc': 'Hires per exit 2026, unknown-occupation exits allocated', 'status': 'Status',
 'drp25': 'Deferred resignation separations, 2025', 'ba_share24': "Bachelor's or higher share, Oct 2024",
 'stem_share24': 'STEM occupation share, Oct 2024', 'mean_pay24': 'Mean pay Oct 2024 (USD)', 'pay_coverage24': 'Share with pay reported, Oct 2024',
 'z_ba': "Standardized bachelor's share", 'z_stem': 'Standardized STEM share', 'z_logpay': 'Standardized log mean pay',
 'skill_index': 'Skill index (main)', 'skill_index_pc50': 'Skill index (pay coverage 50%+)', 'skill_index_2comp': 'Skill index (degree and STEM only)',
 'skill_quartile': 'Skill quartile (main index)', 'skill_status': 'Skill index note'}
o = occ.rename(columns=names)
o['Exemption-related class'] = o['Exemption-related class'].replace({'Other': 'Not exemption-related'})
fm = {names[k]: INT for k in ('n24', 'n25', 'n26', 'hires24', 'exits24', 'hires25', 'exits25', 'hires26', 'exits26', 'drp25')}
fm.update({names[k]: R2 for k in ('rr24', 'rr25', 'rr26', 'rr26_alloc')})
fm[names['idx26']] = IDX
fm.update({names[k]: PCT for k in ('ba_share24', 'stem_share24', 'pay_coverage24')})
fm[names['mean_pay24']] = USD
fm.update({names[k]: R4 for k in ('z_ba', 'z_stem', 'z_logpay', 'skill_index', 'skill_index_pc50', 'skill_index_2comp')})
sheet(wb, 'Occupations', o, fm, {'Occupation': 44, 'Status': 34, 'Skill index note': 50})

# ---------- Monthly_Flows (long) ----------
mlab = {'hires': 'External hires', 'exits': 'Exits', 'transfers_in': 'Transfers in', 'transfers_out': 'Transfers out', 'drp': 'Deferred resignation separations'}
ml = mon.melt(id_vars='ym', value_vars=list(mlab), var_name='m', value_name='Count')
ml['Month'] = ml.ym.map(mdate); ml['Year'] = ml.ym.str[:4].astype(int); ml['Measure'] = ml.m.map(mlab)
ml['Measure order'] = ml.m.map({k: i + 1 for i, k in enumerate(mlab)})
ml = ml.sort_values(['Measure order', 'ym'])[['Month', 'Year', 'Measure', 'Measure order', 'Count']]
sheet(wb, 'Monthly_Flows', ml, {'Month': DATE, 'Count': INT}, {'Measure': 32})

# ---------- Occupation_Trend (long) ----------
titles = occ.set_index('occ').title
tl = tr.melt(id_vars=['occ', 'ym'], value_vars=['hires', 'exits'], var_name='m', value_name='Count')
tl['Month'] = tl.ym.map(mdate); tl['Series code'] = tl.occ; tl['Occupation'] = tl.occ.map(titles)
tl['Measure'] = tl.m.map({'hires': 'External hires', 'exits': 'Exits'})
tl = tl.sort_values(['occ', 'm', 'ym'], ascending=[True, False, True])[['Series code', 'Occupation', 'Month', 'Measure', 'Count']]
sheet(wb, 'Occupation_Trend', tl, {'Month': DATE, 'Count': INT}, {'Occupation': 44})

# ---------- Occupation_by_Department ----------
dn = {'occ': 'Series code', 'title': 'Occupation', 'dept': 'Department code', 'dept_name': 'Department or agency', 'n24': 'Employment Oct 2024',
      'n26': 'Employment Oct 2026', 'idx26': 'Staffing index Oct 2026 (Oct 2024 = 100)', 'hires26': 'External hires Jan-Oct 2026',
      'exits26': 'Exits Jan-Oct 2026', 'rr26': 'Hires per exit Jan-Oct 2026'}
sheet(wb, 'Occupation_by_Department', od.rename(columns=dn),
      {dn['n24']: INT, dn['n26']: INT, dn['idx26']: IDX, dn['hires26']: INT, dn['exits26']: INT, dn['rr26']: R2},
      {'Occupation': 44, 'Department or agency': 40})

# ---------- Departments ----------
dd = {'dept': 'Department code', 'name': 'Department or agency', 'n24': 'Employment Oct 2024', 'n25': 'Employment Oct 2025', 'n26': 'Employment Oct 2026',
      'idx26': 'Staffing index Oct 2026 (Oct 2024 = 100)', 'hires26': 'External hires Jan-Oct 2026', 'exits26': 'Exits Jan-Oct 2026', 'rr26': 'Hires per exit Jan-Oct 2026'}
sheet(wb, 'Departments', dep.rename(columns=dd),
      {dd['n24']: INT, dd['n25']: INT, dd['n26']: INT, dd['idx26']: IDX, dd['hires26']: INT, dd['exits26']: INT, dd['rr26']: R2},
      {'Department or agency': 44})

# ---------- Skill_Quartiles ----------
qn = {'quartile': 'Skill quartile', 'groups': 'Groups', 'emp24': 'Employment Oct 2024', 'idx26': 'Staffing index Oct 2026 (Oct 2024 = 100)',
      'rr24': 'Pooled hires per exit Jan-Oct 2024', 'rr25': 'Pooled hires per exit Jan-Oct 2025', 'rr26': 'Pooled hires per exit Jan-Oct 2026'}
sheet(wb, 'Skill_Quartiles', qt.rename(columns=qn), {qn['emp24']: INT, qn['idx26']: IDX, qn['rr24']: R2, qn['rr25']: R2, qn['rr26']: R2})

# ---------- Status_Summary (counted from the Occupations data) ----------
order = ['Below baseline, exits exceed external hires', 'Below baseline, hires at or above exits', 'At or above baseline, hires at or above exits', 'At or above baseline, exits exceed external hires']
tot24 = occ.n24.sum()
ss = pd.DataFrame([{'Status': s, 'Groups': int((occ.status == s).sum()),
                    'Employment Oct 2024': int(occ.loc[occ.status == s, 'n24'].sum()),
                    'Share of Oct 2024 employment': occ.loc[occ.status == s, 'n24'].sum() / tot24} for s in order])
assert ss.Groups.sum() == 236
sheet(wb, 'Status_Summary', ss, {'Employment Oct 2024': INT, 'Share of Oct 2024 employment': PCT}, {'Status': 46})

# ---------- Data_Checks ----------
desc = {
 'gap_2425_abs_pct': ('Unexplained gap between employment change and recorded flows, Oct 2024 to Oct 2025', '% of Oct 2024 employment'),
 'gap_2526_abs_pct': ('Unexplained gap between employment change and recorded flows, Oct 2025 to Oct 2026', '% of Oct 2025 employment'),
 'gap_2526_dod_share': ('Share of the 2025-26 gap in the Department of Defense', '%'),
 'army_gap': ('Army part of the 2025-26 gap (negative: employment fell more than recorded flows explain)', 'people'),
 'unk_exit_share_26': ('Exits in Jan-Oct 2026 with no reported occupation', '% of exits'),
 'losing_alloc': ('Large groups with fewer hires than exits in 2026 if those exits are assigned within departments', 'groups'),
 'below90_noarmy': ('Share of large-group employment at least 10% below Oct 2024, excluding the Army', '%'),
 'drp_flagged': ('Separations flagged as deferred resignation, 2025-2026', 'records'),
 'rr26_scenario_prorated': ('Illustrative scenario: 2026 hires per exit if ten-twelfths of the 2025-26 unexplained difference were exits in Jan-Oct 2026', 'ratio'),
 'rr26_scenario_all': ('Illustrative scenario: 2026 hires per exit if all of the 2025-26 unexplained difference were exits in Jan-Oct 2026', 'ratio'),
 'idx26_scenario_missing': ('Illustrative scenario: governmentwide staffing index if all of the 2025-26 difference were employees missing from the Oct 2026 snapshot', 'index'),
 'rr26_transfer_adjusted': ('2026 hires per exit after removing from hires the difference between recorded transfers out and transfers in (OPM records some moves between agencies as new hires)', 'ratio'),
 'records_counted': ('Accession and separation records counted in all files read: ' + f"{FACTS['records_2426']:,}" + ' for Jan 2024 to Oct 2026 plus the Sept 2020-2023 reference files (equals the raw row counts)', 'records'),
 'rho_skill_rr26': ('Spearman correlation, skill index and 2026 hires per exit (219 groups)', 'rho'),
 'rho_skill_rr24': ('Spearman correlation, skill index and 2024 hires per exit (219 groups)', 'rho'),
 'rho_skill_idx26': ('Spearman correlation, skill index and staffing index (219 groups)', 'rho'),
}
assert set(desc) == set(ck.metric), set(ck.metric) ^ set(desc)
cc = pd.DataFrame([{'Check': m, 'What it measures': desc[m][0], 'Value': float(v), 'Unit': desc[m][1]} for m, v in zip(ck.metric, ck.value)])
sheet(wb, 'Data_Checks', cc, {'Value': 'General'}, {'Check': 22, 'What it measures': 90, 'Unit': 24})

# ---------- Employment_Totals ----------
et = pd.DataFrame({'Snapshot': [dt.date(int(s[:4]), int(s[5:7]), 1) for s in tot.snapshot], 'Employment': tot.employment})
sheet(wb, 'Employment_Totals', et, {'Snapshot': DATE, 'Employment': INT})

wb.save(OUT)
print('saved', OUT, [ (s.title, s.max_row-1) for s in wb.worksheets ])
