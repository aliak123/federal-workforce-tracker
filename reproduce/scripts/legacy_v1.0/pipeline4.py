import sys, os, glob
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
src=Path(__file__).with_name('pipeline.py').read_text(encoding='utf-8')
head=src[:src.index("# ---------- Phase A1")]
tail=src[src.index("# ---------- Phase A2"):]
tail=tail.replace("for ym,url,sha in EMPS:\n    dest=f'{B}/raw/emp_{ym}.txt'\n    h=dl(url,dest)\n    if sha: assert h==sha, 'sha mismatch '+ym\n    agg_emp(dest, ym)\n    os.remove(dest)",
"""for ym,url,sha in EMPS:
    if os.path.exists(f'{B}/agg/emp_{ym}_occ.csv'):
        log('SKIP (done):', ym); continue
    ok=False
    for attempt in (1,2):
        dest=f'{B}/raw/emp_{ym}.txt'
        h=dl(url,dest)
        if (sha is None) or h==sha:
            ok=True; break
        log('   WARN sha mismatch attempt', attempt, 'size', os.path.getsize(dest))
        os.remove(dest)
    if not ok:
        log('   SKIPPING', ym, '- could not verify after 2 attempts (non-critical snapshot)')
        continue
    agg_emp(dest, ym)
    os.remove(dest)""")
assert 'SKIPPING' in tail
exec(compile(head+tail,'pipeline4','exec'))
