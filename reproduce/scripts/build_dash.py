#!/usr/bin/env python3
# Builds the standalone HTML tracker from the dashboard templates and data.
import pandas as pd, json, re, os
from pathlib import Path
B = str(Path(os.environ.get('FWRT_BASE', Path(__file__).resolve().parents[1])).resolve())
D = f'{B}/out2/dash'
FILES=['totals','monthly','occupations','departments','quartiles','trend','occdept','checks']
data={}
for k in FILES:
    df=pd.read_csv(f'{D}/{k}.csv', dtype=str, keep_default_na=False)
    data[k]=[{c:(v if v!='' else None) for c,v in r.items()} for r in df.to_dict(orient='records')]
payload=json.dumps(data, separators=(',',':')).replace('</','<\\/')
page=open(f'{D}/index.html').read()
# Use the bundled D3 distribution already embedded in the published tracker.
# Preserve its complete copyright and license notice.
site = Path(__file__).resolve().parents[2] / 'index.html'
match = re.search(r'<script>/\*! d3 v7\.9\.0.*?</script>', site.read_text(encoding='utf-8'), re.S)
if match is None:
    raise RuntimeError('Bundled D3 library not found in the repository root index.html')
D3 = match.group(0)
page=re.sub(r'^<meta[^>]*>\n','',page,flags=re.M).replace('<script src="app.js"></script>','')
app=open(f'{D}/app.js').read()
SHIM=r"""
window.dash=(function(){
  var draws={}, calcs={}, order=[];
  function data(id){
    if(calcs[id]){ var s=calcs[id]; return {status:'ok', data:s.fn.apply(null, s.inputs.map(function(i){ return data(i).data; }))}; }
    var d=window.FW_DATA[id]; return d?{status:'ok',data:d}:{status:'missing',data:[]};
  }
  function run(n){ document.querySelectorAll('[data-draw="'+n+'"]').forEach(function(el){ try{ draws[n](el); }catch(e){ console.error('draw '+n, e); } }); }
  return {colors:['#257de0','#f47230','#00b894','#f2a600','#ee7fac'], data:data,
    calc:function(id,s){ calcs[id]=s; }, draw:function(n,fn){ if(fn===undefined){ if(draws[n]) run(n); return; } draws[n]=fn; order.push(n); },
    onData:function(fn){ fn(); }, params:function(){ return {}; }, setParams:function(){}, setLink:function(){},
    _runAll:function(){ order.forEach(run); }};
})();
"""
TOKENS="""
:root{--color-fg:#191919;--color-fg-muted:#666666;--color-bg:#ffffff;--color-panel:#ffffff;--color-border-line:#e7e7e7;--color-ok:#0aac23;--color-warn:#fbb315;--color-bad:#dc3c3d;
--fw-font-sans:system-ui,-apple-system,"Segoe UI",sans-serif;--fw-font-serif:Georgia,"Times New Roman",serif;
--cds-font-size-caption:12px;--cds-font-size-body:14px;--cds-font-size-heading:16px;--cds-font-size-title:26px;--cds-font-weight-medium:600;
--cds-gap-xs:4px;--cds-gap-sm:8px;--cds-gap-md:12px;--cds-gap-lg:20px;--cds-gap-xl:28px;--cds-pad-sm:8px;--cds-pad-md:12px;--cds-pad-lg:16px;--cds-radius:10px;
--cds-chart-muted:#9dc8f7;--cds-chart-grid:#e7e7e7;--cds-chart-axis:#c2c2c2;--cds-chart-reference:#b5b5b5;--cds-chart-status-critical:#dc3c3d;
--cds-text-secondary:#666666;--cds-surface-popover:#ffffff;--cds-border:#e7e7e7;--cds-shadow-popover:0 4px 14px rgba(0,0,0,.12)}
body{margin:0;background:#f9f9f9;color:var(--color-fg);font:14px/1.45 var(--fw-font-sans)}
#dash-root{padding:22px 16px}
.dash-select{background:#fff;color:var(--color-fg);border:1px solid var(--color-border-line);border-radius:8px;padding:6px 10px;font-size:13px;max-width:100%}
.fw-dl{display:flex;flex-wrap:wrap;gap:8px}.fw-dl button{background:#fff;border:1px solid #e7e7e7;border-radius:8px;padding:6px 10px;font-size:13px;cursor:pointer}
.fw-dl button:hover{background:#f2f6fc}
@media print{body{background:#fff}#dash-root{padding:0}.fw-dl-sec{display:none}}
"""
DL="""
<section class="fw-sec fw-card fw-dl-sec" id="downloads" style="max-width:1100px;margin:20px auto">
  <h2>Download the data</h2>
  <p class="fw-note">Each file is the exact table this page draws from (CSV, one row per record). The occupations file includes every skill-index component and the pay-reporting coverage for each group.</p>
  <div class="fw-dl" id="fw-dl"></div>
</section>
<script>
(function(){
  var files={occupations:'Occupations (staffing, flows, status, skill index)',occdept:'Occupation by department',trend:'Monthly hires and exits by occupation',
    monthly:'Governmentwide monthly flows',departments:'Departments',quartiles:'Skill-index quartiles',checks:'Data checks',totals:'Employment totals'};
  function csv(rows){ if(!rows.length) return ''; var cols=Object.keys(rows[0]);
    function q(v){ if(v===null||v===undefined) return ''; v=String(v); return /[",\\n]/.test(v)?'"'+v.replace(/"/g,'""')+'"':v; }
    return cols.join(',')+'\\n'+rows.map(function(r){ return cols.map(function(c){ return q(r[c]); }).join(','); }).join('\\n')+'\\n'; }
  var box=document.getElementById('fw-dl');
  Object.keys(files).forEach(function(k){ var b=document.createElement('button'); b.type='button'; b.textContent=files[k]+' (.csv)';
    b.addEventListener('click',function(){ var blob=new Blob([csv(window.FW_DATA[k])],{type:'text/csv'}); var a=document.createElement('a');
      a.href=URL.createObjectURL(blob); a.download='fwrt_v1.2_'+k+'.csv'; document.body.appendChild(a); a.click(); setTimeout(function(){ URL.revokeObjectURL(a.href); a.remove(); },500); });
    box.appendChild(b); });
})();
</script>
"""
html=f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Federal Workforce Recovery Tracker, 2024-2026 (v1.2)</title>
{D3}
<style>{TOKENS}</style></head>
<body><div id="dash-root">
{page}
</div>
{DL}
<script>window.FW_DATA={payload};</script>
<script>{SHIM}</script>
<script>
{app}
</script>
<script>
(function(){{ function go(){{ if(!window.d3){{ document.getElementById('monthly-chart').textContent='Charts need an internet connection to load the d3 drawing library; the tables and downloads work offline.'; }} dash._runAll(); }}
  go(); var t=null; window.addEventListener('resize',function(){{ clearTimeout(t); t=setTimeout(function(){{ dash._runAll(); }},150); }}); }})();
</script>
</body></html>"""
output_dir = Path(os.environ.get('FWRT_OUTPUT', Path(B)/'outputs')).resolve()
output_dir.mkdir(parents=True, exist_ok=True)
out = output_dir / 'FederalWorkforce_Recovery_Tracker_v1.2.html'
out.write_text(html, encoding='utf-8'); print('standalone', len(html))
