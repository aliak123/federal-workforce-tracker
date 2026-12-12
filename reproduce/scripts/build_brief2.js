// Practitioner brief v1.2 — two balanced pages: findings on page 1; chart, planning steps, links and limits on page 2.
// Every number comes from out2/facts.json; the chart is the paper's Figure 1 (figures2.py).
const fs = require('fs');
const path = require('path');
const base = path.resolve(process.env.FWRT_BASE || path.join(__dirname, '..'));
const outputDir = path.resolve(process.env.FWRT_OUTPUT || path.join(base, 'outputs'));
fs.mkdirSync(outputDir, { recursive: true });
const dx = require('docx');
const {Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, AlignmentType, BorderStyle, ShadingType,
       LevelFormat, ImageRun, ExternalHyperlink} = dx;
const F = JSON.parse(fs.readFileSync(path.join(base, 'out2/facts.json'), 'utf8'));
const FIG = path.join(base, 'out2/fig1_monthly.png');
const TRACKER = 'https://aliak123.github.io/federal-workforce-tracker/';
const METHODS = 'https://github.com/aliak123/federal-workforce-tracker';
const c = n => Number(n).toLocaleString('en-US');
const f1 = x => Number(x).toFixed(1), f2 = x => Number(x).toFixed(2);
const SMALL = new Set(['and','of','the','for','in','on','to','a','an','at','by','or']);
const tc = t => String(t).toLowerCase().split(' ').map((w,i) => (i>0 && SMALL.has(w)) ? w : w.charAt(0).toUpperCase()+w.slice(1)).join(' ');
const FONT = 'Calibri', BODY = 21, W = 10224;   // 10.5 pt body; text width 7.1 in
const BLUE = '1F4E79', GREY = '595959';
function P(text, o = {}) {
  return new Paragraph({spacing: {line: o.line ?? 252, after: o.after ?? 80}, keepNext: !!o.keepNext, keepLines: true,
    children: [new TextRun({text, font: FONT, size: o.size ?? BODY, bold: o.bold, color: o.color, italics: o.ital})]});
}
function H(t, o = {}) {
  return new Paragraph({spacing: {before: o.before ?? 110, after: 40}, keepNext: true, pageBreakBefore: !!o.pageBreak,
    children: [new TextRun({text: t, font: FONT, size: 23, bold: true, color: BLUE})]});
}
function Step(text) { return new Paragraph({numbering: {reference: 'steps', level: 0}, spacing: {line: 245, after: 25}, keepLines: true,
  children: [new TextRun({text, font: FONT, size: BODY})]}); }
function Limit(label, text) { return new Paragraph({numbering: {reference: 'dots', level: 0}, spacing: {line: 245, after: 30}, keepLines: true,
  children: [new TextRun({text: label + ' ', font: FONT, size: BODY, bold: true}), new TextRun({text, font: FONT, size: BODY})]}); }
function Link(label, url, shown) {
  return new Paragraph({spacing: {line: 250, after: 30}, children: [
    new TextRun({text: label + ' ', font: FONT, size: BODY, bold: true}),
    new ExternalHyperlink({link: url, children: [new TextRun({text: shown, font: FONT, size: BODY, color: '0563C1', underline: {}})]})]});
}
const NB = {style: BorderStyle.NONE, size: 0, color: 'FFFFFF'}, TB = {style: BorderStyle.SINGLE, size: 4, color: '999999'};
function stat(big, small, w) {
  return new TableCell({width: {size: w, type: WidthType.DXA}, borders: {top: NB, bottom: NB, left: NB, right: NB},
    shading: {type: ShadingType.CLEAR, fill: 'EEF3F9'}, margins: {top: 80, bottom: 80, left: 100, right: 100},
    children: [new Paragraph({spacing: {after: 20}, children: [new TextRun({text: big, font: FONT, size: 28, bold: true, color: BLUE})]}),
               new Paragraph({children: [new TextRun({text: small, font: FONT, size: 16, color: '444444'})]})]});
}
function tcell(t, w, head, right) {
  return new TableCell({width: {size: w, type: WidthType.DXA}, borders: {top: head ? TB : NB, bottom: head ? TB : NB, left: NB, right: NB},
    margins: {top: 25, bottom: 25, left: 60, right: 60}, shading: head ? {type: ShadingType.CLEAR, fill: 'EEF3F9'} : undefined,
    children: [new Paragraph({alignment: right ? AlignmentType.RIGHT : AlignmentType.LEFT,
      children: [new TextRun({text: t, font: FONT, size: 18, bold: !!head})]})]});
}
const fx = F.focus.reduce((a, r) => { a[r[1]] = r; return a; }, {});
const best = F.best.reduce((a, r) => { a[r[1]] = r; return a; }, {});
const alloc = F.alloc.focus.reduce((a, r) => { a[r[0]] = r; return a; }, {});
const P_ = F.prof;
const kids = [];

// ---------------- page 1: findings ----------------
kids.push(new Paragraph({spacing: {after: 20}, children: [new TextRun({text: 'PRACTITIONER BRIEF · DECEMBER 2026 · VERSION 1.2', font: FONT, size: 16, color: '666666', bold: true})]}));
kids.push(new Paragraph({spacing: {after: 30}, children: [new TextRun({text: 'Recovery Without Restoration: The Federal Workforce One Year After the 2025 Reductions', font: FONT, size: 30, bold: true})]}));
kids.push(new Paragraph({spacing: {after: 70}, children: [new TextRun({text: 'Ali Akram · Data Scientist, Workforce Analytics · Minneapolis, Minnesota', font: FONT, size: 18, color: GREY})]}));
kids.push(P(`Federal hiring has moved back toward balance with departures. Staffing has not returned to its earlier level. This brief summarizes what the Office of Personnel Management's public personnel data, through October 2026, show about which occupations regained staffing, which did not, and what workforce planners can watch.`, {ital: true, after: 100}));
kids.push(new Table({columnWidths: [2556, 2556, 2556, 2556], width: {size: W, type: WidthType.DXA}, rows: [new TableRow({children: [
  stat(`−${Math.abs(F.net_pct).toFixed(1)}%`, `Employees recorded in OPM's data, October 2024 to October 2026 (${c(F.n24)} to ${c(F.n26)})`, 2556),
  stat(`${f2(F.rr_25)} → ${f2(F.rr_26)}`, 'External hires per exit, January to October 2025 and 2026: close to, but below, one for one', 2556),
  stat(`${Math.abs(F.hire_chg_26v24).toFixed(0)}% lower`, '2026 external hiring compared with the same months of 2024', 2556),
  stat(`${Math.round(F.below90_L)}%`, `of employment in ${F.nL} large occupational groups sits in groups at least 10% below their 2024 staffing (${Math.round(F.noArmy.below90)}% excluding the Army)`, 2556)]})]}));
kids.push(P('', {size: 4, after: 20}));
kids.push(H('What happened'));
kids.push(P(`In January to October 2024 agencies made ${f2(F.rr_24)} external hires for every exit. In 2025 hiring fell sharply (${c(F.hires_mar25)} hires in March) while ${c(F.exits_25)} people left in ten months, including ${c(F.sep_exits_sep25)} in September alone, when the deferred resignation program ended. In 2026 both flows settled at about ${c(Math.round(F.avg_hires_26 / 100) * 100)} hires and ${c(Math.round(F.exits_26 / 10 / 100) * 100)} exits a month. Hiring is close to balance with exits, but a quarter below its 2024 volume, so the workforce has stayed near its reduced size.`));
kids.push(H('Staffing returned first in exemption-related occupations'));
kids.push(P(`The January 2025 hiring freeze published exemption categories for public safety, border, national security and related work. Occupations in those categories have largely regained their earlier staffing: border patrol at ${Math.round(best['1896'][4])}% of its 2024 level, air traffic control at ${Math.round(best['2152'][4])}%, criminal investigation at ${Math.round(fx['1811'][4])}% and nurses at ${Math.round(fx['0610'][4])}%. Other large occupational groups stand at ${Math.round(F.NON.idx26)}% as a whole. Among the ${F.nCMP} large groups compared, exemption-related groups accounted for ${f1(F.E1_hireshare26)}% of 2026 external hires (${f1(F.E1_hireshare25)}% in 2025) while representing ${f1(F.E1_empshare)}% of October 2024 employment.`));
kids.push(H('Analytical and administrative occupations remain below their earlier levels'));
kids.push(P(`Of ${F.nL} large occupational groups, ${F.losing_groups}, holding ${Math.round(F.losing_share)}% of their employment, recorded fewer external hires than exits in 2026; ${F.alloc.losing} groups do so if exits with no recorded occupation are assigned within each department in proportion to recorded exits. Internal revenue agents stood at ${Math.round(F.irs.idx)}% of 2024 staffing and recorded ${F.irs.h26} external hires against ${c(F.irs.x26)} exits through October; the IRS announced in October that it will hire about 1,000 employees for its small business and large business divisions, which these data cannot yet show.`));
const widths = [3424, 1360, 1360, 1300, 1460, 1320];
const rows = ['0343', '2210', '0201', '1102', '1530', '0610', '1811'].map(g => fx[g]).map(r => [tc(r[0]), c(r[2]), c(r[3]), Math.round(r[4]) + '%', f2(r[7]), r[10] === 'E1' ? 'Yes' : 'No']);
kids.push(new Table({columnWidths: widths, width: {size: W, type: WidthType.DXA}, rows: [
  new TableRow({tableHeader: true, children: ['Occupation', 'Oct 2024', 'Oct 2026', '% of 2024', 'Hires per exit, 2026', 'Exemption-related'].map((h, i) => tcell(h, widths[i], true, i > 0))}),
  ...rows.map(r => new TableRow({children: r.map((v, i) => tcell(v, widths[i], false, i > 0))}))]}));
kids.push(P('External hires exclude transfers in; exits exclude transfers out. Hires per exit cover January to October 2026.', {size: 16, color: '666666', after: 70}));
kids.push(P(`Contracting shows why two numbers matter: it is hiring at about one person per exit (${f2(fx['1102'][7])} as recorded; ${f2(alloc['1102'][2])} if exits with no recorded occupation are assigned), yet its staffing is still ${Math.round(100 - fx['1102'][4])}% below 2024.`));
kids.push(H('Fewer people, longer-serving, fewer early-career employees'));
kids.push(P(`Departures in January to October 2025 carried ${f1(P_.exit_25.yrs_service_M)} million years of federal service, compared with ${f1(P_.exit_24.yrs_service_M)} million in the same months of 2024. The 2026 intake looks like the 2024 intake in grade and education, just smaller and in different occupations. In management and program analysis, average federal service rose from ${f1(F.comp_focus[0][2])} to ${f1(F.comp_focus[0][3])} years in two years, and the share of federal statisticians under 35 fell from ${Math.round(F.comp_focus[4][4])}% to ${Math.round(F.comp_focus[4][5])}%.`, {after: 0}));

// ---------------- page 2: chart, planning, links, limits ----------------
const png = fs.readFileSync(FIG); const pw = png.readUInt32BE(16), ph = png.readUInt32BE(20);
const imgW = 610, imgH = Math.round(imgW * ph / pw);   // pixels at 96 per inch: about 6.35 x 3.05 in
kids.push(new Paragraph({pageBreakBefore: true, alignment: AlignmentType.CENTER, spacing: {after: 30}, keepNext: true,
  children: [new ImageRun({type: 'png', data: png, transformation: {width: imgW, height: imgH},
    altText: {title: 'Monthly external hires and exits', description: 'Line chart of monthly external hires and exits, January 2024 to October 2026, with the September 2025 deferred resignation peak of 119,461 exits.', name: 'fig1'}})]}));
kids.push(P(`Hiring fell through 2025 while exits peaked at the deferred resignation deadline. In 2026 the two lines run close together, at a lower level than in 2024. Source: OPM Federal Workforce Data; every record counted, transfers excluded.`, {size: 17, color: GREY, after: 60}));
kids.push(H('Using the tracker for workforce planning', {before: 60}));
kids.push(P(`OPM's October 2026 rule asks agencies to build annual staffing plans that address skills gaps and succession, and to review them quarterly. Public data cannot set an agency's staffing needs, but they can show where to look:`, {after: 40}));
['Find occupations well below their 2024 staffing.',
 'Check whether recent external hires exceed exits, compared with the same months of an earlier year.',
 'See whether the pattern differs by department or agency.',
 'Look at length of service and early-career share for succession risk.',
 'Compare all of this with internal workload, mission requirements and authorized staffing before acting.'].forEach(t => kids.push(Step(t)));
kids.push(P('', {size: 4, after: 30}));
kids.push(Link('Interactive tracker, all 236 groups and every department:', TRACKER, 'aliak123.github.io/federal-workforce-tracker'));
kids.push(Link('Methods, data and code:', METHODS, 'github.com/aliak123/federal-workforce-tracker'));
kids.push(H('What these data cannot tell you'));
kids.push(Limit('Need.', 'The data show headcounts and personnel flows, not workload, vacancies or whether a staffing level is right.'));
kids.push(Limit('Missing occupation codes.', `${f1(F.alloc.unk_share_26)}% of 2026 exits have no occupation code, so occupation-level ratios run slightly high, as the contracting example shows.`));
kids.push(Limit('Defense records.', `For 2025 to 2026, employment and personnel-action records leave ${f1(Math.abs(F.recon[2].resid_pct_stock))}% of employment unexplained, mostly in Defense, where OPM has documented recent reporting gaps. The findings hold when Defense is excluded.`));
kids.push(Limit('Coding.', `OPM records some moves between agencies as new hires. Adjusting for this lowers the 2026 ratio from ${f2(F.rr_26)} to ${f2(F.xfer['26'].rr_adj)}.`));
kids.push(Limit('Coverage.', 'The data cover the executive branch except the Postal Service, the intelligence agencies and a few other organizations, and OPM revises earlier months.'));
kids.push(H('Bottom line'));
kids.push(P(`Balanced hiring is not the same as regained staffing. The workforce is about an eighth smaller than in 2024, whole in most exemption-related occupations and still below its earlier level in many analytical, administrative and financial ones. Whether staffing should return to earlier levels depends on mission and workload, which these data do not measure. Where it should, hiring in those occupations would have to run above one for one for a sustained period.`, {after: 90}));
kids.push(P(`Data: OPM Federal Workforce Data (data.opm.gov), release 1.18.0, downloaded December 11, 2026: employment snapshots for October 2024, 2025 and 2026 and all monthly accession and separation files from January 2024 to October 2026. Every record is counted. Full method and occupation-level results: companion research paper, interactive tracker and methods page. Ali Akram, Data Scientist, Workforce Analytics, Minneapolis, Minnesota. ORCID 0009-0004-2728-4127.`, {size: 15, color: '666666', after: 0}));

const doc = new Document({creator: 'Ali Akram', title: 'Recovery Without Restoration - Practitioner Brief v1.2',
  numbering: {config: [
    {reference: 'steps', levels: [{level: 0, format: LevelFormat.DECIMAL, text: '%1.', alignment: AlignmentType.LEFT, style: {paragraph: {indent: {left: 360, hanging: 260}}}}]},
    {reference: 'dots', levels: [{level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT, style: {paragraph: {indent: {left: 360, hanging: 260}}}}]}]},
  styles: {default: {document: {run: {font: FONT, size: BODY}}}},
  sections: [{properties: {page: {size: {width: 12240, height: 15840}, margin: {top: 860, bottom: 760, left: 1008, right: 1008}}}, children: kids}]});
Packer.toBuffer(doc).then(b => { fs.writeFileSync(path.join(outputDir, 'Continuation_PractitionerBrief_v1.2.docx'), b); console.log('brief written', b.length); });
