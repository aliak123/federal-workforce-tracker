# Prints a 3-page snapshot of the standalone tracker (interactive tables left out; they are in the live page and data files).
import asyncio, os
from pathlib import Path
from playwright.async_api import async_playwright
B = str(Path(os.environ.get('FWRT_BASE', Path(__file__).resolve().parents[1])).resolve())
OUTPUT_DIR = Path(os.environ.get('FWRT_OUTPUT', Path(B)/'outputs')).resolve()
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
SRC = (OUTPUT_DIR/'FederalWorkforce_Recovery_Tracker_v1.2.html').as_uri()
OUT = str(OUTPUT_DIR/'FederalWorkforce_Recovery_Tracker_v1.2_Snapshot.pdf')
CSS="""
@media print{
  #dept-explorer,#explorer,.fw-dl-sec,.fw-ctl{display:none !important}
  .fw-card,.fw-sec,.fw-tile{break-inside:avoid}
  #dash-root{padding:0}
  .fw-defs summary{list-style:none}
  .fw-printnote{display:block !important}
}
.fw-printnote{display:none;color:#666;font-size:12px;margin:6px 0 14px}
"""
async def main():
    async with async_playwright() as p:
        browser_path = os.environ.get('FWRT_CHROMIUM')
        b=await p.chromium.launch(**({'executable_path': browser_path} if browser_path else {}))
        pg=await b.new_page(viewport={'width':1040,'height':1200})
        await pg.goto(SRC); await pg.wait_for_timeout(1200)
        await pg.add_style_tag(content=CSS)
        await pg.evaluate("""()=>{
          document.querySelectorAll('details.fw-defs').forEach(d=>d.open=true);
          const n=document.createElement('p'); n.className='fw-printnote';
          n.textContent='Printed snapshot of the interactive tracker. The searchable tables for all 236 large occupational groups and for each department are in the interactive version and its data files.';
          const sub=document.querySelector('.fw-sub'); if(sub) sub.after(n);
          const t=document.querySelector('#trend-card h2'); if(t) t.textContent='Monthly trend for one occupation: Management and Program Analysis (0343)';
        }""")
        await pg.emulate_media(media='print'); await pg.wait_for_timeout(600)
        await pg.pdf(path=OUT, format='Letter', print_background=True, scale=0.72, margin={'top':'0.45in','bottom':'0.5in','left':'0.5in','right':'0.5in'},
                     display_header_footer=True, header_template='<span></span>',
                     footer_template='<div style="font-size:8px;color:#888;width:100%;text-align:center;font-family:system-ui">Federal Workforce Recovery Tracker, 2024–2026 · Version 1.2 · Page <span class="pageNumber"></span> of <span class="totalPages"></span></div>')
        await b.close()
asyncio.run(main())
