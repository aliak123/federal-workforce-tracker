#!/usr/bin/env python3
# Paper figures - palette & specs per dataviz method (validated default palette, slots 1-3)
import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import ticker
import os
from pathlib import Path
B = str(Path(os.environ.get('FWRT_BASE', Path(__file__).resolve().parents[1])).resolve())
O = f'{B}/out2'
BLUE='#257de0'; ORANGE='#f47230'; AQUA='#00b894'
INK='#191919'; INK2='#666666'; GRID='#e7e7e7'; AXIS='#c2c2c2'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.edgecolor':AXIS,
 'axes.linewidth':0.8,'axes.labelcolor':INK2,'xtick.color':INK2,'ytick.color':INK2,
 'text.color':INK,'axes.titlecolor':INK,'figure.facecolor':'white','axes.facecolor':'white'})

def style(ax, ygrid=True):
    for s in ('top','right'): ax.spines[s].set_visible(False)
    if ygrid: ax.grid(axis='y', color=GRID, lw=0.8); ax.set_axisbelow(True)

# ---------- Figure 1: monthly external hires vs exits ----------
G=pd.read_csv(f'{O}/monthly.csv', dtype={'ym':str}).set_index('ym')
x=np.arange(len(G)); lab=[f"{m[4:]}\n'{m[2:4]}" if m[4:] in('01',) else '' for m in G.index]
fig,ax=plt.subplots(figsize=(7.0,3.4), dpi=300)
ax.plot(x, G.hires/1000, color=BLUE, lw=2, label='External hires', solid_capstyle='round')
ax.plot(x, G.exits/1000, color=ORANGE, lw=2, ls=(0,(4,1.6)), label='Exits (excl. transfers)')
style(ax)
pk=int(np.argmax(G.exits.values))
ax.annotate('Sept 2025: %s exits\n(deferred resignation deadline)'%format(int(G.exits.iloc[pk]),','),
            xy=(pk, G.exits.iloc[pk]/1000), xytext=(pk+1.6, G.exits.iloc[pk]/1000-14),
            fontsize=8, color=INK, ha='left',
            arrowprops=dict(arrowstyle='-', color=AXIS, lw=0.8))
ax.legend(frameon=False, fontsize=8.5, loc='upper left', bbox_to_anchor=(0.0,0.98))
months=[i for i,m in enumerate(G.index) if m[4:] in ('01','04','07','10')]
ax.set_xticks(months); ax.set_xticklabels([f"{['Jan','Apr','Jul','Oct'][['01','04','07','10'].index(G.index[i][4:])]} {G.index[i][:4]}" for i in months], fontsize=7.5, rotation=45, ha='right')
ax.set_ylabel('Employees per month (thousands)')
ax.set_xlim(-0.5, len(G)-0.2)
ax.set_title('Monthly external hires and exits, January 2024 – October 2026', fontsize=10, loc='left', pad=10)
fig.tight_layout(); fig.savefig(f'{O}/fig1_monthly.png', bbox_inches='tight'); plt.close(fig)

# ---------- Figure 2: staffing index dot plot (focus + comparison) ----------
M=pd.read_csv(f'{O}/groups_master.csv', dtype={'grp':str}).set_index('grp'); M['E1']=M.cls.eq('E1'); M['skill']=M['skill']
sel=['1530','0343','0201','1102','2210','0801','0602','0610','1811','1560']
F=M.loc[sel].sort_values('idx26')
names={'1530':'Statistics (1530)','0343':'Management & program analysis (0343)','0201':'Human resources (0201)',
 '1102':'Contracting (1102)','2210':'IT management (2210)','0801':'General engineering (0801)',
 '0602':'Medical officer (0602)','0610':'Nurse (0610)','1811':'Criminal investigation (1811)','1560':'Data science (1560)'}
fig,ax=plt.subplots(figsize=(7.0,3.6), dpi=300)
y=np.arange(len(F))
ax.axvline(100, color=AXIS, lw=1, ls=(0,(3,2)), zorder=1)
for i,(occ,r) in enumerate(F.iterrows()):
    c=ORANGE if r.E1 else BLUE
    ax.plot([min(100,r.idx26), max(100,r.idx26)],[i,i], color=c, lw=1.2, alpha=0.45, zorder=2)
    ax.scatter([r.idx26],[i], s=46, color=c, zorder=3)
    off=2.2 if r.idx26>=100 else -2.2
    ax.text(r.idx26+off, i, '%.0f'%r.idx26, va='center', ha='left' if off>0 else 'right', fontsize=8, color=INK)
ax.set_yticks(y); ax.set_yticklabels([names[o] for o in F.index], fontsize=8.5, color=INK)
ax.set_xlabel('October 2026 staffing as % of October 2024')
style(ax, ygrid=False); ax.grid(axis='x', color=GRID, lw=0.8); ax.set_axisbelow(True)
ax.set_xlim(71, 113)
import matplotlib.lines as mlines
ax.legend(handles=[mlines.Line2D([],[],marker='o',ls='',color=BLUE,label='Not exemption-related'),
                   mlines.Line2D([],[],marker='o',ls='',color=ORANGE,label='Exemption-related')],
          frameon=False, fontsize=8, loc='upper left')
ax.set_title('Staffing in ten focus occupations, October 2026 vs October 2024', fontsize=10, loc='left', pad=10)
fig.tight_layout(); fig.savefig(f'{O}/fig2_focus.png', bbox_inches='tight'); plt.close(fig)

# ---------- Figure 3: replacement ratio by skill quartile and year ----------
A=M[M.skill.notna()].copy()
A['q']=pd.qcut(A.skill,4,labels=['Q1 (lowest index)','Q2','Q3','Q4 (highest index)'])
rows=[]
for q,d in A.groupby('q',observed=True):
    rows.append({'q':q,'2024':d.hires_24.sum()/d.exits_24.sum(),
                 '2025':d.hires_25.sum()/d.exits_25.sum(),
                 '2026':d.hires_26.sum()/d.exits_26.sum()})
Q=pd.DataFrame(rows).set_index('q')
fig,ax=plt.subplots(figsize=(7.0,3.2), dpi=300)
xs=np.arange(4); w=0.26
for k,(yr,c) in enumerate((('2024',BLUE),('2025',ORANGE),('2026',AQUA))):
    b=ax.bar(xs+(k-1)*w, Q[yr], width=w-0.03, color=c, label=f'Jan–Oct {yr}')
    for r,v in zip(b,Q[yr]): ax.text(r.get_x()+r.get_width()/2, v+0.04, '%.2f'%v, ha='center', fontsize=7.6, color=INK)
ax.axhline(1.0, color=AXIS, lw=1, ls=(0,(3,2))); ax.text(3.62,1.03,'replacement\n(1.0)',fontsize=7.2,color=INK2)
ax.set_xticks(xs); ax.set_xticklabels(Q.index, fontsize=8.5, color=INK)
ax.set_ylabel('External hires per exit'); style(ax)
ax.legend(frameon=False, fontsize=8, ncol=3, loc='upper center', bbox_to_anchor=(0.5,1.14))
ax.set_title('External hires per exit by skill-index quartile (workforce-weighted)', fontsize=10, loc='left', pad=26)
fig.tight_layout(); fig.savefig(f'{O}/fig3_skill.png', bbox_inches='tight'); plt.close(fig)

# ---------- Figure 4: departments ----------
D=pd.read_csv(f'{O}/departments_full.csv').sort_values('n24',ascending=False).head(15)
D=D.sort_values('idx26')
short={'DEPARTMENT OF DEFENSE':'Defense','DEPARTMENT OF VETERANS AFFAIRS':'Veterans Affairs',
'DEPARTMENT OF HOMELAND SECURITY':'Homeland Security','DEPARTMENT OF JUSTICE':'Justice',
'DEPARTMENT OF THE TREASURY':'Treasury','DEPARTMENT OF AGRICULTURE':'Agriculture',
'DEPARTMENT OF HEALTH AND HUMAN SERVICES':'Health & Human Services','DEPARTMENT OF THE INTERIOR':'Interior',
'SOCIAL SECURITY ADMINISTRATION':'Social Security Admin.','DEPARTMENT OF TRANSPORTATION':'Transportation',
'DEPARTMENT OF COMMERCE':'Commerce','NATIONAL AERONAUTICS AND SPACE ADMINISTRATION':'NASA',
'DEPARTMENT OF ENERGY':'Energy','ENVIRONMENTAL PROTECTION AGENCY':'EPA','DEPARTMENT OF STATE':'State'}
fig,ax=plt.subplots(figsize=(7.0,3.8), dpi=300)
y=np.arange(len(D))
ax.barh(y, D.idx26, height=0.62, color=BLUE)
ax.axvline(100, color=AXIS, lw=1, ls=(0,(3,2)))
for i,v in enumerate(D.idx26): ax.text(v+0.7, i, '%.0f'%v, va='center', fontsize=7.8, color=INK)
ax.set_yticks(y); ax.set_yticklabels([short.get(n,n.title()) for n in D.name], fontsize=8.3, color=INK)
ax.set_xlabel('October 2026 staffing as % of October 2024'); ax.set_xlim(0,112)
style(ax, ygrid=False); ax.grid(axis='x', color=GRID, lw=0.8); ax.set_axisbelow(True)
ax.set_title('Staffing in the fifteen largest departments and agencies, October 2026 vs October 2024', fontsize=10, loc='left', pad=10)
fig.tight_layout(); fig.savefig(f'{O}/fig4_dept.png', bbox_inches='tight'); plt.close(fig)
print('figures done')
EOF_MARKER_NOT_USED=1
