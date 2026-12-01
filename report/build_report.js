// Builds the final FYP-1 report (Word) from report/content.js.
//   node report/build_report.js            -> report/ResQFlood_FYP1_Final_Report.docx
// Chapter, section, figure and table numbers and the reference numbers are assigned here, so they are always in
// order: text refers to {fig:key}, {tab:key}, {sec:key} and {cite:key1,key2}.
const fs = require('fs');
const path = require('path');
const NM = process.env.NODE_MODULES || 'C:/Users/ha797/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules';
const D = require(path.join(NM, 'docx'));
const sizeOf = require(path.join(NM, 'image-size'));
const C = require('./content.js');

const FONT = 'Times New Roman';
const PAGE_W = 11906, PAGE_H = 16838, M_L = 1701, M_R = 1417, M_T = 1417, M_B = 1417;
const TEXT_W = PAGE_W - M_L - M_R; // 8788 DXA
const MAX_IMG_PX = 590;            // 6.15 in at 96 dpi

// ------------------------------------------------------------------ pass 1: numbering
const blocks = C.body;
const num = { fig: {}, tab: {}, sec: {} };
const citeOrder = [];
let ch = 0, s2 = 0, s3 = 0, fN = 0, tN = 0, appx = null;
function chapLabel() { return appx || String(ch); }
for (const b of blocks) {
  if (b.t === 'h1') {
    if (b.appendix) { appx = b.appendix; } else if (!b.unnumbered) { ch += 1; appx = null; }
    s2 = 0; s3 = 0; fN = 0; tN = 0;
    if (b.key) num.sec[b.key] = b.appendix ? `Appendix ${b.appendix}` : `Chapter ${ch}`;
  } else if (b.t === 'h2') {
    s2 += 1; s3 = 0;
    b.num = `${chapLabel()}.${s2}`;
    if (b.key) num.sec[b.key] = `Section ${b.num}`;
  } else if (b.t === 'h3') {
    s3 += 1;
    b.num = `${chapLabel()}.${s2}.${s3}`;
    if (b.key) num.sec[b.key] = `Section ${b.num}`;
  } else if (b.t === 'fig') {
    fN += 1; b.num = `${chapLabel()}.${fN}`; num.fig[b.key] = b.num;
  } else if (b.t === 'table') {
    tN += 1; b.num = `${chapLabel()}.${tN}`; num.tab[b.key] = b.num;
  }
}
// chapter numbers for h1
ch = 0;
for (const b of blocks) if (b.t === 'h1' && !b.appendix && !b.unnumbered) { ch += 1; b.chap = ch; }

function scanCites(text) {
  for (const m of String(text).matchAll(/\{cite:([^}]+)\}/g))
    for (const k of m[1].split(',').map((x) => x.trim())) {
      if (!C.refs[k]) throw new Error('unknown reference ' + k);
      if (!citeOrder.includes(k)) citeOrder.push(k);
    }
}
function walkText(b, f) {
  for (const k of ['text', 'caption']) if (b[k]) f(b[k]);
  for (const it of b.items || []) f(it);
  for (const r of b.rows || []) for (const c of r) f(c);
  for (const c of b.head || []) f(c);
}
for (const b of [...C.front, ...blocks]) walkText(b, scanCites);

function resolve(text) {
  return String(text)
    .replace(/\{fig:([\w-]+)\}/g, (_, k) => { if (!num.fig[k]) throw new Error('fig ' + k); return `Figure ${num.fig[k]}`; })
    .replace(/\{tab:([\w-]+)\}/g, (_, k) => { if (!num.tab[k]) throw new Error('tab ' + k); return `Table ${num.tab[k]}`; })
    .replace(/\{sec:([\w-]+)\}/g, (_, k) => { if (!num.sec[k]) throw new Error('sec ' + k); return num.sec[k]; })
    .replace(/\{cite:([^}]+)\}/g, (_, ks) => '[' + ks.split(',').map((k) => citeOrder.indexOf(k.trim()) + 1).join(', ') + ']');
}

// ------------------------------------------------------------------ pass 2: rendering
function runs(text, opt = {}) {
  // **bold** and `code` inline
  const out = [];
  const parts = resolve(text).split(/(\*\*[^*]+\*\*|`[^`]+`)/);
  for (const p of parts) {
    if (!p) continue;
    if (p.startsWith('**')) out.push(new D.TextRun({ text: p.slice(2, -2), bold: true, font: FONT, size: opt.size }));
    else if (p.startsWith('`')) out.push(new D.TextRun({ text: p.slice(1, -1), font: 'Consolas', size: (opt.size || 24) - 3 }));
    else out.push(new D.TextRun({ text: p, font: FONT, size: opt.size, bold: opt.bold, italics: opt.italics, color: opt.color }));
  }
  return out;
}

function para(text, opt = {}) {
  return new D.Paragraph({
    children: runs(text, opt),
    alignment: opt.align || D.AlignmentType.JUSTIFIED,
    spacing: { before: opt.before ?? 0, after: opt.after ?? 140, line: opt.line ?? 300 },
    style: opt.style,
    keepNext: opt.keepNext,
    indent: opt.indent,
  });
}

const border = { style: D.BorderStyle.SINGLE, size: 4, color: '7F8C8D' };
const borders = { top: border, bottom: border, left: border, right: border };

function table(b) {
  const n = b.head.length;
  const together = b.rows.length <= 14;
  let w = b.widths || Array(n).fill(1);
  const tot = w.reduce((a, c) => a + c, 0);
  w = w.map((x) => Math.floor((x / tot) * TEXT_W));
  w[w.length - 1] += TEXT_W - w.reduce((a, c) => a + c, 0);
  const cell = (text, i, head) => new D.TableCell({
    width: { size: w[i], type: D.WidthType.DXA },
    borders,
    shading: head ? { fill: 'DCE6F0', type: D.ShadingType.CLEAR, color: 'auto' } : undefined,
    margins: { top: 50, bottom: 50, left: 90, right: 90 },
    children: String(text).split('\n').map((ln) => new D.Paragraph({
      children: runs(ln, { size: 19, bold: head }),
      alignment: D.AlignmentType.LEFT,
      spacing: { before: 0, after: 0, line: 240 },
      keepNext: together,
    })),
  });
  return [
    new D.Paragraph({
      style: b.num ? 'TableCaption' : undefined,   // front-matter tables are not numbered or listed
      children: b.num ? [new D.TextRun({ text: `Table ${b.num}: `, bold: true, font: FONT, size: 21 }), ...runs(b.caption, { size: 21 })]
        : runs(b.caption, { size: 21, bold: true }),
      keepNext: true,
      alignment: D.AlignmentType.CENTER,
      spacing: { before: 160, after: 80 },
    }),
    new D.Table({
      width: { size: TEXT_W, type: D.WidthType.DXA },
      columnWidths: w,
      rows: [
        new D.TableRow({ tableHeader: true, cantSplit: true, children: b.head.map((h, i) => cell(h, i, true)) }),
        ...b.rows.map((r) => new D.TableRow({ cantSplit: true, children: r.map((c, i) => cell(c, i, false)) })),
      ],
    }),
    new D.Paragraph({ children: [], spacing: { before: 0, after: 120 } }),
  ];
}

function figure(b) {
  const file = path.resolve(__dirname, b.path);
  const buf = fs.readFileSync(file);
  const dim = sizeOf(buf);
  let w = Math.min(MAX_IMG_PX * (b.width || 1), MAX_IMG_PX);
  let h = (dim.height / dim.width) * w;
  const maxH = b.maxH || 720;
  if (h > maxH) { w = (w * maxH) / h; h = maxH; }
  const type = file.toLowerCase().endsWith('.png') ? 'png' : 'jpg';
  return [
    new D.Paragraph({
      alignment: D.AlignmentType.CENTER,
      keepNext: true,
      spacing: { before: 120, after: 60 },
      children: [new D.ImageRun({ type, data: buf, transformation: { width: Math.round(w), height: Math.round(h) },
        altText: { title: `Figure ${b.num}`, description: resolve(b.caption), name: `fig${b.num}` } })],
    }),
    new D.Paragraph({
      style: 'FigureCaption',
      alignment: D.AlignmentType.CENTER,
      spacing: { before: 40, after: 200 },
      children: [new D.TextRun({ text: `Figure ${b.num}: `, bold: true, font: FONT, size: 21 }), ...runs(b.caption, { size: 21 })],
    }),
  ];
}

function heading(b) {
  if (b.t === 'h1') {
    const label = b.appendix ? `Appendix ${b.appendix}: ${b.text}` : b.unnumbered ? b.text : `Chapter ${b.chap}: ${b.text}`;
    return [new D.Paragraph({ heading: D.HeadingLevel.HEADING_1, pageBreakBefore: true, children: [new D.TextRun({ text: label, font: FONT })] })];
  }
  const lvl = b.t === 'h2' ? D.HeadingLevel.HEADING_2 : D.HeadingLevel.HEADING_3;
  return [new D.Paragraph({ heading: lvl, children: [new D.TextRun({ text: `${b.num} ${b.text}`, font: FONT })] })];
}

function render(b) {
  switch (b.t) {
    case 'h1': case 'h2': case 'h3': return heading(b);
    case 'p': return [para(b.text, b)];
    case 'bullets': return b.items.map((it) => new D.Paragraph({
      numbering: { reference: b.numbered ? 'nums' : 'bullets', level: 0, instance: b.numbered ? (b.instance || 1) : undefined },
      children: runs(it), alignment: D.AlignmentType.JUSTIFIED, spacing: { before: 0, after: 80, line: 290 } }));
    case 'table': return table(b);
    case 'fig': return figure(b);
    case 'code': return b.lines.map((ln, i) => new D.Paragraph({
      children: [new D.TextRun({ text: ln || ' ', font: 'Consolas', size: 17 })],
      shading: { fill: 'F3F4F6', type: D.ShadingType.CLEAR, color: 'auto' },
      spacing: { before: i ? 0 : 80, after: i === b.lines.length - 1 ? 160 : 0, line: 230 }, keepLines: true }));
    case 'box': return [new D.Paragraph({
      children: runs(b.text),
      border: { top: { style: D.BorderStyle.SINGLE, size: 8, color: '1F4E79', space: 6 }, bottom: { style: D.BorderStyle.SINGLE, size: 8, color: '1F4E79', space: 6 },
        left: { style: D.BorderStyle.SINGLE, size: 8, color: '1F4E79', space: 6 }, right: { style: D.BorderStyle.SINGLE, size: 8, color: '1F4E79', space: 6 } },
      shading: { fill: 'EEF4FA', type: D.ShadingType.CLEAR, color: 'auto' },
      alignment: D.AlignmentType.JUSTIFIED, spacing: { before: 160, after: 200, line: 300 }, indent: { left: 120, right: 120 } })];
    case 'pb': return [new D.Paragraph({ children: [new D.PageBreak()] })];
    default: throw new Error('block ' + b.t);
  }
}

// ------------------------------------------------------------------ cover and front matter
const logo = fs.readFileSync(path.resolve(__dirname, C.cover.logo));
const center = (text, size, bold, after = 160) => new D.Paragraph({ alignment: D.AlignmentType.CENTER, spacing: { after },
  children: [new D.TextRun({ text, font: FONT, size, bold })] });
const cover = [
  new D.Paragraph({ spacing: { before: 600 } }),
  center(C.cover.title, 36, true, 300),
  center(C.cover.kind, 30, true, 400),
  ...C.cover.team.map((t) => center(t, 24, false, 60)),
  center(C.cover.session, 24, false, 300),
  center(C.cover.supervisor, 24, true, 400),
  new D.Paragraph({ alignment: D.AlignmentType.CENTER, spacing: { after: 400 },
    children: [new D.ImageRun({ type: 'jpg', data: logo, transformation: { width: 150, height: 150 }, altText: { title: 'Logo', description: 'FAST-NUCES logo', name: 'logo' } })] }),
  center(C.cover.school, 24, true, 60),
  center(C.cover.uni, 24, false, 60),
  center(C.cover.city, 24, false, 300),
  center(C.cover.date, 24, true, 0),
];

const front = [];
for (const b of C.front) {
  if (b.t === 'h1') front.push(new D.Paragraph({ heading: D.HeadingLevel.HEADING_1, pageBreakBefore: true, children: [new D.TextRun({ text: b.text, font: FONT })] }));
  else front.push(...render(b));
}

function tocBlock(title, opts) {
  return [
    new D.Paragraph({ heading: D.HeadingLevel.HEADING_1, pageBreakBefore: true, children: [new D.TextRun({ text: title, font: FONT })] }),
    new D.TableOfContents(title, opts),
  ];
}
const lists = [
  ...tocBlock('Table of Contents', { hyperlink: true, headingStyleRange: '1-3' }),
  ...tocBlock('List of Figures', { hyperlink: true, stylesWithLevels: [new D.StyleLevel('Figure Caption', 1)] }),
  ...tocBlock('List of Tables', { hyperlink: true, stylesWithLevels: [new D.StyleLevel('Table Caption', 1)] }),
];

// ------------------------------------------------------------------ references
const refs = [
  new D.Paragraph({ heading: D.HeadingLevel.HEADING_1, pageBreakBefore: true, children: [new D.TextRun({ text: 'References', font: FONT })] }),
  ...citeOrder.map((k, i) => new D.Paragraph({
    children: [new D.TextRun({ text: `[${i + 1}]\t`, font: FONT, size: 22 }), new D.TextRun({ text: C.refs[k], font: FONT, size: 22 })],
    tabStops: [{ type: D.TabStopType.LEFT, position: 600 }],
    indent: { left: 600, hanging: 600 },
    alignment: D.AlignmentType.LEFT,
    spacing: { after: 100, line: 276 },
  })),
];
const unused = Object.keys(C.refs).filter((k) => !citeOrder.includes(k));
if (unused.length) console.log('references never cited (left out):', unused.join(', '));

// main body; references go before the appendices
const firstAppx = blocks.findIndex((b) => b.t === 'h1' && b.appendix);
const mainBlocks = firstAppx < 0 ? blocks : blocks.slice(0, firstAppx);
const appxBlocks = firstAppx < 0 ? [] : blocks.slice(firstAppx);
const body = [...mainBlocks.flatMap(render), ...refs, ...appxBlocks.flatMap(render)];

// ------------------------------------------------------------------ document
const footer = (fmt) => new D.Footer({ children: [new D.Paragraph({ alignment: D.AlignmentType.CENTER,
  children: [new D.TextRun({ children: [D.PageNumber.CURRENT], font: FONT, size: 20 })] })] });
const header = new D.Header({ children: [new D.Paragraph({ alignment: D.AlignmentType.RIGHT,
  border: { bottom: { style: D.BorderStyle.SINGLE, size: 4, color: 'A0A0A0', space: 2 } },
  children: [new D.TextRun({ text: C.cover.header, font: FONT, size: 18, color: '606060' })] })] });
const page = (fmt, start) => ({
  size: { width: PAGE_W, height: PAGE_H },
  margin: { top: M_T, bottom: M_B, left: M_L, right: M_R, header: 700, footer: 700 },
  pageNumbers: { start, formatType: fmt },
});

const doc = new D.Document({
  creator: 'Hasan Altaf, Gulsher Khan, Haleema Naeem',
  title: C.cover.title,
  description: 'ResQFlood final FYP-1 report',
  features: { updateFields: true },
  styles: {
    default: { document: { run: { font: FONT, size: 24 } } },
    paragraphStyles: [
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true,
        run: { font: FONT, size: 34, bold: true, color: '1F3B57' }, paragraph: { spacing: { before: 0, after: 300 }, keepNext: true, outlineLevel: 0 } },
      { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true,
        run: { font: FONT, size: 28, bold: true, color: '1F3B57' }, paragraph: { spacing: { before: 300, after: 140 }, keepNext: true, outlineLevel: 1 } },
      { id: 'Heading3', name: 'Heading 3', basedOn: 'Normal', next: 'Normal', quickFormat: true,
        run: { font: FONT, size: 25, bold: true, color: '1F3B57' }, paragraph: { spacing: { before: 220, after: 100 }, keepNext: true, outlineLevel: 2 } },
      { id: 'FigureCaption', name: 'Figure Caption', basedOn: 'Normal', next: 'Normal', run: { font: FONT, size: 21 }, paragraph: { spacing: { before: 40, after: 200 } } },
      { id: 'TableCaption', name: 'Table Caption', basedOn: 'Normal', next: 'Normal', run: { font: FONT, size: 21 }, paragraph: { spacing: { before: 160, after: 80 }, keepNext: true } },
    ],
  },
  numbering: { config: [
    { reference: 'bullets', levels: [{ level: 0, format: D.LevelFormat.BULLET, text: '\u2022', alignment: D.AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 540, hanging: 270 } } } }] },
    { reference: 'nums', levels: [{ level: 0, format: D.LevelFormat.DECIMAL, text: '%1.', alignment: D.AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 540, hanging: 360 } } } }] },
  ] },
  sections: [
    { properties: { page: page(D.NumberFormat.LOWER_ROMAN, 1), titlePage: true }, footers: { default: footer() }, children: [...cover, ...front, ...lists] },
    { properties: { page: page(D.NumberFormat.DECIMAL, 1) }, headers: { default: header }, footers: { default: footer() }, children: body },
  ],
});

const out = path.join(__dirname, process.env.OUT_NAME || 'ResQFlood_FYP1_Final_Report.docx');
D.Packer.toBuffer(doc).then((b) => {
  fs.writeFileSync(out, b);
  console.log('wrote', out, `(${Object.keys(num.fig).length} figures, ${Object.keys(num.tab).length} tables, ${citeOrder.length} references)`);
});
