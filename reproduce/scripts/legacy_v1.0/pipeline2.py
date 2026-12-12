import sys
sys.path.insert(0,'/home/claude/cont')
# Reuse pipeline.py's functions by exec, but run only remaining phases
src=open('pipeline.py').read()
# cut: run everything after the assen section (employment + panel + repro)
start=src.index("# ---------- Phase A2")
head=src[:src.index("# ---------- Phase A1")]
code=head+src[start:]
exec(compile(code,'pipeline2','exec'))
