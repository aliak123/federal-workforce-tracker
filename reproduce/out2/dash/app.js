// Federal Workforce Recovery Tracker v1.2 — runs in the Claude dashboard and, through a small shim, as a standalone page.
window.fw = window.fw || {};
fw.fmt = function(n){ return Number(n).toLocaleString('en-US'); };
fw.num = function(v){ return (v === null || v === undefined || v === '') ? null : +v; };
fw.mon = function(ym){ var m = {'01':'Jan','02':'Feb','03':'Mar','04':'Apr','05':'May','06':'Jun','07':'Jul','08':'Aug','09':'Sep','10':'Oct','11':'Nov','12':'Dec'};
  return m[String(ym).slice(4,6)] + ' ' + String(ym).slice(0,4); };
fw.state = fw.state || {occ: '0343', dept: 'TR', sort: {key: 'n24', dir: -1}, dsort: {key: 'n24', dir: -1}};
fw.clear = function(el){ while (el.firstChild) el.removeChild(el.firstChild); };
fw.ready = function(g, el){
  el.classList.remove('dash-skeleton');
  if (!window.d3){ fw.clear(el); el.textContent = 'This chart needs the d3 drawing library, which loads from the internet. The tables below work without it.'; return false; }
  if (g.status === 'loading'){ el.classList.add('dash-skeleton'); return false; }
  fw.clear(el);
  if (g.status === 'error'){ el.textContent = 'This part could not load its data.'; return false; }
  if (g.status !== 'ok' || !g.data || !g.data.length){ el.textContent = '—'; return false; }
  return true;
};
fw.tip = function(el){ var t = document.createElement('div'); t.className = 'fw-tip'; el.appendChild(t); return t; };
fw.setTip = function(tip, title, lines){ tip.replaceChildren(); var b = document.createElement('b'); b.textContent = title; tip.appendChild(b);
  lines.forEach(function(l){ var d = document.createElement('div'); d.textContent = l; tip.appendChild(d); }); tip.style.display = 'block'; };
fw.axisText = function(sel){ return sel.style('fill','var(--cds-text-secondary)').style('font-size','11px'); };
fw.textW = function(svg, texts, size){ var t = svg.append('text').style('font-size', size).style('visibility','hidden'), mx = 0;
  texts.forEach(function(s){ t.text(s); mx = Math.max(mx, t.node().getComputedTextLength ? t.node().getComputedTextLength() : s.length*6); }); t.remove(); return mx; };

// ---------- calcs ----------
dash.calc('headline', {
  title: 'Headline figures',
  description: 'Governmentwide totals and shares computed from the attached OPM extracts.',
  inputs: ['totals','monthly','occupations'],
  fn: function(totals, monthly, occupations){
    var e24 = null, e26 = null;
    totals.forEach(function(r){ if (r.snapshot === '2024-10') e24 = +r.employment; if (r.snapshot === '2026-10') e26 = +r.employment; });
    function sums(year){ var h = 0, x = 0; monthly.forEach(function(r){ var ym = String(r.ym);
      if (ym.slice(0,4) === year && +ym.slice(4,6) <= 10){ h += +r.hires; x += +r.exits; } }); return [h, x]; }
    var s24 = sums('2024'), s25 = sums('2025'), s26 = sums('2026');
    var n24 = 0, b90 = 0, losing = 0, N = 0;
    occupations.forEach(function(r){ var v = +r.n24; n24 += v; N += 1; if (+r.idx26 < 90) b90 += v;
      if (r.rr26 !== null && r.rr26 !== '' && +r.rr26 < 1) losing += 1; });
    var chg = e26 - e24;
    return [{ emp26: e26, emp26txt: fw.fmt(e26), chgAbs: chg, chgAbsTxt: fw.fmt(chg), chgPctTxt: Math.abs(100*chg/e24).toFixed(1) + '%',
      rr24: (s24[0]/s24[1]).toFixed(2), rr25: (s25[0]/s25[1]).toFixed(2), rr26: (s26[0]/s26[1]).toFixed(2),
      hireChgTxt: Math.abs(Math.round(100*(s26[0]-s24[0])/s24[0])) + '% lower',
      below90Txt: (100*b90/n24).toFixed(0) + '%', losing: losing, losingTxt: losing + ' of ' + N, N: N }];
  }
});
dash.calc('status_summary', {
  title: 'Status of large occupational groups',
  description: 'Counts of groups by staffing index (below 100 or not) and 2026 hires per exit (below 1 or not), with their share of October 2024 employment.',
  inputs: ['occupations'],
  fn: function(occupations){
    var order = ['Below baseline, exits exceed external hires','Below baseline, hires at or above exits','At or above baseline, hires at or above exits','At or above baseline, exits exceed external hires'];
    var tot = 0, g = {}, e = {};
    occupations.forEach(function(r){ tot += +r.n24; g[r.status] = (g[r.status] || 0) + 1; e[r.status] = (e[r.status] || 0) + (+r.n24); });
    return order.map(function(s){ return {status: s, groups: g[s] || 0, share: +(100*(e[s] || 0)/tot).toFixed(1)}; });
  }
});

// ---------- text drawings ----------
['s-emp','s-chg','s-rr','s-b90','t-rr','t-rr25','t-rr24','t-hirechg','t-losing','t-empchg'].forEach(function(name){
  var field = {'s-emp':'emp26txt','s-chg':'chgPctTxt','s-rr':'rr26','s-b90':'below90Txt','t-rr':'rr26','t-rr25':'rr25','t-rr24':'rr24',
               't-hirechg':'hireChgTxt','t-losing':'losingTxt','t-empchg':'chgAbsTxt'}[name];
  dash.draw(name, function(el){ var g = dash.data('headline');
    el.textContent = (g.status === 'ok' && g.data && g.data[0]) ? String(g.data[0][field]) : '—'; });
});
dash.draw('t-emp', function(el){ var g = dash.data('totals');
  if (g.status !== 'ok'){ el.textContent = '—'; return; }
  var r = g.data.filter(function(x){ return x.snapshot === '2026-10'; })[0]; el.textContent = r ? fw.fmt(r.employment) : '—'; });
[['c-gap1','gap_2425_abs_pct'],['c-gap2','gap_2526_abs_pct'],['c-dod','gap_2526_dod_share'],['c-noarmy','below90_noarmy'],['c-unk','unk_exit_share_26'],['c-alloc','losing_alloc'],['c-xfer','rr26_transfer_adjusted']].forEach(function(p){
  dash.draw(p[0], function(el){ var g = dash.data('checks');
    if (g.status !== 'ok'){ el.textContent = '—'; return; }
    var r = g.data.filter(function(x){ return x.metric === p[1]; })[0]; el.textContent = r ? String(r.value).replace('-', '−') : '—'; });
});

// ---------- monthly chart ----------
dash.draw('chart-monthly', function(el){
  var g = dash.data('monthly'); if (!fw.ready(g, el)) return;
  var rows = g.data.map(function(r){ return {ym: String(r.ym), hires: +r.hires, exits: +r.exits}; }).sort(function(a,b){ return a.ym < b.ym ? -1 : 1; });
  var W = el.clientWidth || 600, H = Math.max(260, Math.min(340, W*0.45)), m = {top: 14, right: 16, bottom: 28, left: 44};
  var svg = d3.select(el).append('svg').attr('width', W).attr('height', H).attr('role','img')
    .attr('aria-label','Line chart of monthly external hires and exits from January 2024 to October 2026.');
  var x = d3.scalePoint().domain(rows.map(function(r){ return r.ym; })).range([m.left, W - m.right]);
  var y = d3.scaleLinear().domain([0, d3.max(rows, function(r){ return Math.max(r.hires, r.exits); })*1.06]).nice().range([H - m.bottom, m.top]);
  y.ticks(5).forEach(function(t){
    svg.append('line').attr('x1', m.left).attr('x2', W - m.right).attr('y1', y(t)).attr('y2', y(t)).style('stroke','var(--cds-chart-grid)');
    fw.axisText(svg.append('text').attr('x', m.left - 6).attr('y', y(t)).attr('dy','0.32em').attr('text-anchor','end')).text(d3.format('~s')(t)); });
  var step = W < 520 ? ['01'] : ['01','07'];
  rows.filter(function(r){ return step.indexOf(r.ym.slice(4)) >= 0; }).forEach(function(r){
    fw.axisText(svg.append('text').attr('x', x(r.ym)).attr('y', H - 8).attr('text-anchor','middle')).text(fw.mon(r.ym)); });
  function line(k){ return d3.line().x(function(r){ return x(r.ym); }).y(function(r){ return y(r[k]); }); }
  svg.append('path').datum(rows).attr('d', line('exits')).attr('fill','none').style('stroke', dash.colors[1]).style('stroke-width', 2).style('stroke-dasharray','5 3');
  svg.append('path').datum(rows).attr('d', line('hires')).attr('fill','none').style('stroke', dash.colors[0]).style('stroke-width', 2);
  var pk = rows.reduce(function(a,b){ return b.exits > a.exits ? b : a; }, rows[0]);
  svg.append('circle').attr('cx', x(pk.ym)).attr('cy', y(pk.exits)).attr('r', 3.5).style('fill', dash.colors[1]);
  var pkLab = fw.mon(pk.ym) + ': ' + fw.fmt(pk.exits) + ' exits', pkW = fw.textW(svg, [pkLab], '11px'), pkEnd = x(pk.ym) + 8 + pkW > W - 4;
  svg.append('text').attr('x', pkEnd ? x(pk.ym) - 8 : x(pk.ym) + 8).attr('y', pkEnd ? Math.max(y(pk.exits) + 4, m.top + 40) : y(pk.exits) + 4).attr('text-anchor', pkEnd ? 'end' : 'start')
    .style('fill','var(--color-fg)').style('font-size','11px').text(pkLab);
  var leg = svg.append('g').attr('transform','translate(' + (m.left + 6) + ',' + (m.top + 4) + ')');
  [['External hires', dash.colors[0], 0, null], ['Exits', dash.colors[1], 16, '5 3']].forEach(function(s){
    leg.append('line').attr('x1',0).attr('x2',18).attr('y1',s[2]).attr('y2',s[2]).style('stroke',s[1]).style('stroke-width',2).style('stroke-dasharray',s[3]);
    leg.append('text').attr('x',24).attr('y',s[2]).attr('dy','0.32em').style('font-size','11px').style('fill','var(--color-fg)').text(s[0]); });
  var tip = fw.tip(el);
  svg.append('rect').attr('x', m.left).attr('y', m.top).attr('width', W - m.left - m.right).attr('height', H - m.top - m.bottom).attr('fill','transparent')
    .on('mousemove', function(ev){ var px = d3.pointer(ev, this)[0], best = rows[0], bd = 1e9;
      rows.forEach(function(r){ var d = Math.abs(x(r.ym) - px); if (d < bd){ bd = d; best = r; } });
      fw.setTip(tip, fw.mon(best.ym), ['External hires: ' + fw.fmt(best.hires), 'Exits: ' + fw.fmt(best.exits)]);
      tip.style.left = Math.min(x(best.ym) + 10, el.clientWidth - 160) + 'px'; tip.style.top = (y(Math.max(best.hires, best.exits)) - 10) + 'px'; })
    .on('mouseleave', function(){ tip.style.display = 'none'; });
});

// ---------- focus occupations ----------
fw.focus = ['1560','1811','0610','0602','0801','2210','1102','0201','0343','1530'];
fw.short = {'1560':'Data science','1811':'Criminal investigation','0610':'Nurse','0602':'Medical officer','0801':'General engineering',
  '2210':'IT management','1102':'Contracting','0201':'Human resources','0343':'Mgmt & program analysis','1530':'Statistics'};
dash.draw('chart-focus', function(el){
  var g = dash.data('occupations'); if (!fw.ready(g, el)) return;
  var by = {}; g.data.forEach(function(r){ by[String(r.occ)] = r; });
  var rows = fw.focus.map(function(o){ return by[o]; }).filter(Boolean)
    .map(function(r){ return {occ: String(r.occ), idx: +r.idx26, ex: r.exemption === 'Exemption-related'}; }).sort(function(a,b){ return b.idx - a.idx; });
  var W = el.clientWidth || 420, rowH = 27, m = {top: 26, right: 44, bottom: 24, left: 150};
  var H = m.top + m.bottom + rowH*rows.length;
  var svg = d3.select(el).append('svg').attr('width', W).attr('height', H).attr('role','img')
    .attr('aria-label','Dot plot of October 2026 staffing as a percentage of October 2024 for ten focus occupations.');
  m.left = Math.ceil(fw.textW(svg, rows.map(function(r){ return fw.short[r.occ] || r.occ; }), '11px')) + 16;
  var x = d3.scaleLinear().domain([Math.min(72, d3.min(rows, function(r){ return r.idx; }) - 4), Math.max(112, d3.max(rows, function(r){ return r.idx; }) + 4)]).range([m.left, W - m.right]);
  svg.append('line').attr('x1', x(100)).attr('x2', x(100)).attr('y1', m.top).attr('y2', H - m.bottom).style('stroke','var(--cds-chart-reference)').style('stroke-dasharray','4 3');
  fw.axisText(svg.append('text').attr('x', x(100)).attr('y', H - 6).attr('text-anchor','middle')).text('100 = October 2024');
  rows.forEach(function(r, i){ var cy = m.top + rowH*i + rowH/2, col = r.ex ? dash.colors[1] : dash.colors[0];
    svg.append('text').attr('x', m.left - 8).attr('y', cy).attr('dy','0.32em').attr('text-anchor','end').style('fill','var(--color-fg)').style('font-size','11px').text(fw.short[r.occ] || r.occ);
    svg.append('line').attr('x1', x(Math.min(100, r.idx))).attr('x2', x(Math.max(100, r.idx))).attr('y1', cy).attr('y2', cy).style('stroke', col).style('stroke-opacity', 0.45).style('stroke-width', 1.4);
    svg.append('circle').attr('cx', x(r.idx)).attr('cy', cy).attr('r', 5).style('fill', col);
    svg.append('text').attr('x', x(r.idx) + (r.idx >= 100 ? 9 : -9)).attr('y', cy).attr('dy','0.32em').attr('text-anchor', r.idx >= 100 ? 'start' : 'end')
      .style('fill','var(--color-fg)').style('font-size','11px').text(r.idx.toFixed(0)); });
  var leg = svg.append('g').attr('transform','translate(' + m.left + ',10)');
  [['Other', dash.colors[0], 0], ['Exemption-related', dash.colors[1], 70]].forEach(function(s){
    leg.append('circle').attr('cx', s[2] + 4).attr('cy', 0).attr('r', 4).style('fill', s[1]);
    fw.axisText(leg.append('text').attr('x', s[2] + 12).attr('y', 0).attr('dy','0.32em')).text(s[0]); });
});

// ---------- skill quartiles ----------
dash.draw('chart-quartiles', function(el){
  var g = dash.data('quartiles'); if (!fw.ready(g, el)) return;
  var rows = g.data.map(function(r){ return {q: String(r.quartile), rr24: +r.rr24, rr25: +r.rr25, rr26: +r.rr26}; });
  var W = el.clientWidth || 420, H = 300, m = {top: 30, right: 10, bottom: 40, left: 34};
  var svg = d3.select(el).append('svg').attr('width', W).attr('height', H).attr('role','img')
    .attr('aria-label','Grouped bars of external hires per exit by skill-index quartile for 2024, 2025 and 2026.');
  var x0 = d3.scaleBand().domain(rows.map(function(r){ return r.q; })).range([m.left, W - m.right]).paddingInner(0.25).paddingOuter(0.08);
  var keys = ['rr24','rr25','rr26'], x1 = d3.scaleBand().domain(keys).range([0, x0.bandwidth()]).paddingInner(0.12);
  var y = d3.scaleLinear().domain([0, d3.max(rows, function(r){ return Math.max(r.rr24, r.rr25, r.rr26); })*1.15]).range([H - m.bottom, m.top]);
  svg.append('line').attr('x1', m.left).attr('x2', W - m.right).attr('y1', y(1)).attr('y2', y(1)).style('stroke','var(--cds-chart-reference)').style('stroke-dasharray','4 3');
  rows.forEach(function(r){ keys.forEach(function(k, ki){ var bx = x0(r.q) + x1(k), bw = x1.bandwidth();
      svg.append('rect').attr('x', bx).attr('y', y(r[k])).attr('width', bw).attr('height', y(0) - y(r[k])).attr('rx', 2).style('fill', dash.colors[ki]);
      if (bw >= 18) svg.append('text').attr('x', bx + bw/2).attr('y', y(r[k]) - 4).attr('text-anchor','middle').style('fill','var(--color-fg)').style('font-size','10px').text(r[k].toFixed(2)); });
    fw.axisText(svg.append('text').attr('x', x0(r.q) + x0.bandwidth()/2).attr('y', H - m.bottom + 16).attr('text-anchor','middle')).text(r.q); });
  var leg = svg.append('g').attr('transform','translate(' + m.left + ',12)'), lx = 0;
  [['Jan–Oct 2024',0],['Jan–Oct 2025',1],['Jan–Oct 2026',2]].forEach(function(s){
    leg.append('rect').attr('x', lx).attr('y', -8).attr('width', 10).attr('height', 10).attr('rx', 2).style('fill', dash.colors[s[1]]);
    fw.axisText(leg.append('text').attr('x', lx + 14).attr('y', 0).attr('dy','-0.1em')).text(s[0]); lx += 98; });
});

// ---------- status table ----------
dash.draw('status-rows', function(tb){
  var g = dash.data('status_summary'); fw.clear(tb); if (g.status !== 'ok' || !g.data) return;
  g.data.forEach(function(r){ var tr = document.createElement('tr'); tr.setAttribute('data-key', r.status);
    [r.status, String(r.groups), (+r.share).toFixed(1)].forEach(function(v, i){ var td = document.createElement('td'); td.textContent = v; tr.appendChild(td); });
    tb.appendChild(tr); });
});

// ---------- monthly trend for one occupation ----------
dash.draw('trend-select', function(sel){
  var g = dash.data('occupations'); fw.clear(sel); if (g.status !== 'ok') return;
  g.data.slice().sort(function(a,b){ return String(a.title).localeCompare(String(b.title)); }).forEach(function(r){
    sel.appendChild(new Option(String(r.title) + ' (' + String(r.occ) + ')', String(r.occ))); });
  sel.value = fw.state.occ;
  sel.onchange = function(){ fw.state.occ = sel.value; dash.draw('trend-chart'); dash.draw('trend-stats'); };
});
dash.draw('trend-chart', function(el){
  var g = dash.data('trend'); if (!fw.ready(g, el)) return;
  var rows = g.data.filter(function(r){ return String(r.occ) === fw.state.occ; })
    .map(function(r){ return {ym: String(r.ym), hires: +r.hires, exits: +r.exits}; }).sort(function(a,b){ return a.ym < b.ym ? -1 : 1; });
  if (!rows.length){ el.textContent = 'No monthly records for this group.'; return; }
  var W = el.clientWidth || 600, H = Math.max(220, Math.min(300, W*0.4)), m = {top: 12, right: 16, bottom: 28, left: 44};
  var svg = d3.select(el).append('svg').attr('width', W).attr('height', H).attr('role','img').attr('aria-label','Monthly external hires and exits for the selected occupation.');
  var x = d3.scalePoint().domain(rows.map(function(r){ return r.ym; })).range([m.left, W - m.right]);
  var y = d3.scaleLinear().domain([0, Math.max(1, d3.max(rows, function(r){ return Math.max(r.hires, r.exits); }))*1.08]).nice().range([H - m.bottom, m.top]);
  y.ticks(4).forEach(function(t){ svg.append('line').attr('x1', m.left).attr('x2', W - m.right).attr('y1', y(t)).attr('y2', y(t)).style('stroke','var(--cds-chart-grid)');
    fw.axisText(svg.append('text').attr('x', m.left - 6).attr('y', y(t)).attr('dy','0.32em').attr('text-anchor','end')).text(d3.format('~s')(t)); });
  var step = W < 520 ? ['01'] : ['01','07'];
  rows.filter(function(r){ return step.indexOf(r.ym.slice(4)) >= 0; }).forEach(function(r){ fw.axisText(svg.append('text').attr('x', x(r.ym)).attr('y', H - 8).attr('text-anchor','middle')).text(fw.mon(r.ym)); });
  function line(k){ return d3.line().x(function(r){ return x(r.ym); }).y(function(r){ return y(r[k]); }); }
  svg.append('path').datum(rows).attr('d', line('exits')).attr('fill','none').style('stroke', dash.colors[1]).style('stroke-width', 2).style('stroke-dasharray','5 3');
  svg.append('path').datum(rows).attr('d', line('hires')).attr('fill','none').style('stroke', dash.colors[0]).style('stroke-width', 2);
  var leg = svg.append('g').attr('transform','translate(' + (m.left + 6) + ',' + (m.top + 4) + ')');
  [['External hires', dash.colors[0], 0, null], ['Exits', dash.colors[1], 16, '5 3']].forEach(function(s){
    leg.append('line').attr('x1',0).attr('x2',18).attr('y1',s[2]).attr('y2',s[2]).style('stroke',s[1]).style('stroke-width',2).style('stroke-dasharray',s[3]);
    leg.append('text').attr('x',24).attr('y',s[2]).attr('dy','0.32em').style('font-size','11px').style('fill','var(--color-fg)').text(s[0]); });
  var tip = fw.tip(el);
  svg.append('rect').attr('x', m.left).attr('y', m.top).attr('width', W - m.left - m.right).attr('height', H - m.top - m.bottom).attr('fill','transparent')
    .on('mousemove', function(ev){ var px = d3.pointer(ev, this)[0], best = rows[0], bd = 1e9;
      rows.forEach(function(r){ var d = Math.abs(x(r.ym) - px); if (d < bd){ bd = d; best = r; } });
      fw.setTip(tip, fw.mon(best.ym), ['External hires: ' + fw.fmt(best.hires), 'Exits: ' + fw.fmt(best.exits)]);
      tip.style.left = Math.min(x(best.ym) + 10, el.clientWidth - 160) + 'px'; tip.style.top = (y(Math.max(best.hires, best.exits)) - 10) + 'px'; })
    .on('mouseleave', function(){ tip.style.display = 'none'; });
});
dash.draw('trend-stats', function(el){
  var g = dash.data('occupations'); if (g.status !== 'ok'){ el.textContent = '—'; return; }
  var r = g.data.filter(function(x){ return String(x.occ) === fw.state.occ; })[0]; fw.clear(el);
  if (!r){ el.textContent = '—'; return; }
  var parts = [['Staffing: ', (+r.idx26).toFixed(1) + '% of October 2024'], [' · Hires per exit, Jan–Oct: 2024 ', fw.num(r.rr24) === null ? '–' : (+r.rr24).toFixed(2)],
    [', 2025 ', fw.num(r.rr25) === null ? '–' : (+r.rr25).toFixed(2)], [', 2026 ', fw.num(r.rr26) === null ? '–' : (+r.rr26).toFixed(2)], [' · ', String(r.status)]];
  parts.forEach(function(p){ el.appendChild(document.createTextNode(p[0])); var b = document.createElement('b'); b.textContent = p[1]; el.appendChild(b); });
});

// ---------- departments chart ----------
fw.shortDept = function(n){ var s = String(n).replace(/^Department of (the )?/,''); return {'National Aeronautics and Space Administration':'NASA',
  'Environmental Protection Agency':'EPA','Social Security Administration':'Social Security Admin.','Health and Human Services':'Health & Human Services'}[s] || s; };
dash.draw('chart-depts', function(el){
  var g = dash.data('departments'); if (!fw.ready(g, el)) return;
  var rows = g.data.map(function(r){ return {name: String(r.name), n24: +r.n24, n26: +r.n26, idx: +r.idx26, rr: fw.num(r.rr26)}; })
    .sort(function(a,b){ return b.n24 - a.n24; }).slice(0, 15).sort(function(a,b){ return b.idx - a.idx; });
  var W = el.clientWidth || 600, rowH = 24, m = {top: 6, right: 40, bottom: 22, left: 165};
  var H = m.top + m.bottom + rowH*rows.length;
  var svg = d3.select(el).append('svg').attr('width', W).attr('height', H).attr('role','img').attr('aria-label','Bars of October 2026 staffing as a percentage of October 2024 for the fifteen largest departments and agencies.');
  m.left = Math.ceil(fw.textW(svg, rows.map(function(r){ return fw.shortDept(r.name); }), '11px')) + 16;
  var x = d3.scaleLinear().domain([0, 112]).range([m.left, W - m.right]);
  svg.append('line').attr('x1', x(100)).attr('x2', x(100)).attr('y1', m.top).attr('y2', H - m.bottom).style('stroke','var(--cds-chart-reference)').style('stroke-dasharray','4 3');
  fw.axisText(svg.append('text').attr('x', x(100)).attr('y', H - 6).attr('text-anchor','middle')).text('100');
  var tip = fw.tip(el);
  rows.forEach(function(r, i){ var cy = m.top + rowH*i;
    svg.append('text').attr('x', m.left - 8).attr('y', cy + rowH/2).attr('dy','0.32em').attr('text-anchor','end').style('fill','var(--color-fg)').style('font-size','11px').text(fw.shortDept(r.name));
    svg.append('rect').attr('x', x(0)).attr('y', cy + 4).attr('width', x(r.idx) - x(0)).attr('height', rowH - 9).attr('rx', 2).style('fill', dash.colors[0])
      .on('mousemove', function(ev){ fw.setTip(tip, fw.shortDept(r.name), [fw.fmt(r.n24) + ' → ' + fw.fmt(r.n26) + ' employees', 'Hires per exit, Jan–Oct 2026: ' + (r.rr === null ? '–' : r.rr.toFixed(2))]);
        tip.style.left = Math.min(d3.pointer(ev, el)[0] + 12, el.clientWidth - 200) + 'px'; tip.style.top = (cy - 6) + 'px'; })
      .on('mouseleave', function(){ tip.style.display = 'none'; });
    svg.append('text').attr('x', x(r.idx) + 5).attr('y', cy + rowH/2).attr('dy','0.32em').style('fill','var(--color-fg)').style('font-size','11px').text(r.idx.toFixed(0)); });
});

// ---------- tables ----------
fw.sortRows = function(rows, s){ var k = s.key, d = s.dir; rows.sort(function(a,b){ var va = a[k], vb = b[k];
  if (va === null) return 1; if (vb === null) return -1; if (typeof va === 'string') return d*va.localeCompare(vb); return d*(va - vb); }); return rows; };
fw.idxCell = function(v){ var td = document.createElement('td'), bar = document.createElement('span'); bar.className = 'fw-bar';
  bar.style.width = Math.max(2, Math.min(60, v*0.5)) + 'px';
  bar.style.background = v >= 100 ? 'var(--color-ok)' : (v < 80 ? 'var(--color-bad)' : 'var(--cds-chart-muted)');
  td.appendChild(bar); td.appendChild(document.createTextNode(v.toFixed(1))); return td; };
fw.td = function(t, left){ var c = document.createElement('td'); c.textContent = t; if (left) c.className = 'fw-l'; return c; };
fw.occRows = function(data){
  var q = '', f = ''; var si = document.getElementById('occ-search'); if (si) q = si.value.trim().toLowerCase();
  var fs = document.getElementById('occ-filter'); if (fs) f = fs.value;
  var rows = data.map(function(r){ return {occ: String(r.occ), title: String(r.title), n24: +r.n24, n26: +r.n26, idx26: +r.idx26,
    hires26: +r.hires26, exits26: +r.exits26, rr26: fw.num(r.rr26), status: String(r.status), exemption: String(r.exemption)}; });
  if (q) rows = rows.filter(function(r){ return r.title.toLowerCase().indexOf(q) >= 0 || r.occ.indexOf(q) >= 0; });
  if (f === 'exempt') rows = rows.filter(function(r){ return r.exemption === 'Exemption-related'; });
  else if (f === 'other') rows = rows.filter(function(r){ return r.exemption === 'Other'; });
  else if (f === 'below80') rows = rows.filter(function(r){ return r.idx26 < 80; });
  else if (f) rows = rows.filter(function(r){ return r.status === f; });
  return rows;
};
dash.draw('occ-rows', function(tb){
  var g = dash.data('occupations'); fw.clear(tb); if (g.status !== 'ok') return;
  fw.sortRows(fw.occRows(g.data), fw.state.sort).forEach(function(r){ var tr = document.createElement('tr'); tr.setAttribute('data-key', r.occ);
    tr.appendChild(fw.td(r.title)); tr.appendChild(fw.td(r.occ)); tr.appendChild(fw.td(fw.fmt(r.n24))); tr.appendChild(fw.td(fw.fmt(r.n26)));
    tr.appendChild(fw.idxCell(r.idx26)); tr.appendChild(fw.td(fw.fmt(r.hires26))); tr.appendChild(fw.td(fw.fmt(r.exits26)));
    tr.appendChild(fw.td(r.rr26 === null ? '–' : r.rr26.toFixed(2))); tr.appendChild(fw.td(r.status, true)); tr.appendChild(fw.td(r.exemption, true));
    tb.appendChild(tr); });
});
dash.draw('occ-count', function(el){ var g = dash.data('occupations'); el.textContent = g.status === 'ok' ? fw.occRows(g.data).length + ' shown' : '—'; });
dash.draw('dept-select', function(sel){
  var g = dash.data('departments'); fw.clear(sel); if (g.status !== 'ok') return;
  g.data.slice().sort(function(a,b){ return String(a.name).localeCompare(String(b.name)); }).forEach(function(r){ sel.appendChild(new Option(String(r.name), String(r.dept))); });
  sel.value = fw.state.dept;
  sel.onchange = function(){ fw.state.dept = sel.value; dash.draw('dept-rows'); dash.draw('dept-count'); };
});
fw.deptRows = function(data){ return data.filter(function(r){ return String(r.dept) === fw.state.dept; }).map(function(r){
  return {occ: String(r.occ), dept: String(r.dept), title: String(r.title), n24: +r.n24, n26: +r.n26, idx26: +r.idx26, hires26: +r.hires26, exits26: +r.exits26, rr26: fw.num(r.rr26)}; }); };
dash.draw('dept-rows', function(tb){
  var g = dash.data('occdept'); fw.clear(tb); if (g.status !== 'ok') return;
  fw.sortRows(fw.deptRows(g.data), fw.state.dsort).forEach(function(r){ var tr = document.createElement('tr'); tr.setAttribute('data-key', r.occ + ',' + r.dept);
    tr.appendChild(fw.td(r.title)); tr.appendChild(fw.td(r.occ)); tr.appendChild(fw.td(fw.fmt(r.n24))); tr.appendChild(fw.td(fw.fmt(r.n26)));
    tr.appendChild(fw.idxCell(r.idx26)); tr.appendChild(fw.td(fw.fmt(r.hires26))); tr.appendChild(fw.td(fw.fmt(r.exits26)));
    tr.appendChild(fw.td(r.rr26 === null ? '–' : r.rr26.toFixed(2))); tb.appendChild(tr); });
});
dash.draw('dept-count', function(el){ var g = dash.data('occdept'); el.textContent = g.status === 'ok' ? fw.deptRows(g.data).length + ' groups' : '—'; });

// ---------- listeners (controls in the HTML) ----------
(function(){
  function redrawOcc(){ dash.draw('occ-rows'); dash.draw('occ-count'); }
  var si = document.getElementById('occ-search'); if (si) si.addEventListener('input', redrawOcc);
  var fs = document.getElementById('occ-filter'); if (fs) fs.addEventListener('change', redrawOcc);
  function bindSort(tableId, stateKey, drawName){
    document.querySelectorAll('#' + tableId + ' th[data-sort]').forEach(function(th){
      th.addEventListener('click', function(){ var k = th.getAttribute('data-sort'), s = fw.state[stateKey];
        if (s.key === k) s.dir = -s.dir; else { s.key = k; s.dir = (k === 'title' || k === 'occ' || k === 'status' || k === 'exemption') ? 1 : -1; }
        dash.draw(drawName); }); });
  }
  bindSort('occ-table', 'sort', 'occ-rows'); bindSort('dept-table', 'dsort', 'dept-rows');
})();
