import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
# Reuse pipeline.py's functions by exec, but run only remaining phases
src=Path(__file__).with_name('pipeline.py').read_text(encoding='utf-8')
# cut: run everything after the assen section (employment + panel + repro)
start=src.index("# ---------- Phase A2")
head=src[:src.index("# ---------- Phase A1")]
code=head+src[start:]
exec(compile(code,'pipeline2','exec'))
