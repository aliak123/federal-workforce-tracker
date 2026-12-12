import sys, os
sys.path.insert(0,'/home/claude/cont')
src=open('pipeline.py').read()
head=src[:src.index("# ---------- Phase A1")]
tail=src[src.index("# ---------- Phase A2"):]
# add resume-skip: wrap the EMPS loop
tail=tail.replace("for ym,url,sha in EMPS:\n    dest=f'{B}/raw/emp_{ym}.txt'\n    h=dl(url,dest)\n    if sha: assert h==sha, 'sha mismatch '+ym\n    agg_emp(dest, ym)\n    os.remove(dest)",
"""for ym,url,sha in EMPS:
    if os.path.exists(f'{B}/agg/emp_{ym}_occ.csv'):
        log('SKIP (done):', ym); continue
    dest=f'{B}/raw/emp_{ym}.txt'
    h=dl(url,dest)
    if sha: assert h==sha, 'sha mismatch '+ym
    agg_emp(dest, ym)
    os.remove(dest)""")
assert 'SKIP (done)' in tail
exec(compile(head+tail,'pipeline3','exec'))
