// Renders pages of the report PDF to PNG for proof-reading (pdf.js in headless Edge).
//   node report/render_pages.js <pdf> <outdir> [first] [last] [scale]
const http = require('http');
const fs = require('fs');
const path = require('path');
const NM = process.env.NODE_MODULES || 'C:/Users/ha797/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules';
const { chromium } = require(path.join(NM, 'playwright-core'));
const [pdf, outdir, first = '1', last = '999', scale = '1.2'] = process.argv.slice(2);
fs.mkdirSync(outdir, { recursive: true });
const PDFJS = path.join(NM, 'pdfjs-dist', 'build');
const page = `<!doctype html><html><body style="margin:0;background:#fff">
<canvas id="c"></canvas>
<script type="module">
import * as pdfjs from '/pdfjs/pdf.mjs';
pdfjs.GlobalWorkerOptions.workerSrc = '/pdfjs/pdf.worker.mjs';
window.doc = await pdfjs.getDocument('/doc.pdf').promise;
window.renderPage = async (n, s) => {
  const p = await window.doc.getPage(n);
  const v = p.getViewport({ scale: s });
  const c = document.getElementById('c');
  c.width = v.width; c.height = v.height;
  await p.render({ canvasContext: c.getContext('2d'), viewport: v }).promise;
  return window.doc.numPages;
};
window.ready = true;
</script></body></html>`;
const server = http.createServer((req, res) => {
  const u = decodeURIComponent(req.url.split('?')[0]);
  let file = null, type = 'text/html';
  if (u === '/' || u === '/index.html') { res.writeHead(200, { 'Content-Type': type }); return res.end(page); }
  if (u === '/doc.pdf') { file = pdf; type = 'application/pdf'; }
  else if (u.startsWith('/pdfjs/')) { file = path.join(PDFJS, path.basename(u)); type = 'text/javascript'; }
  if (!file || !fs.existsSync(file)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': type });
  fs.createReadStream(file).pipe(res);
});
server.listen(0, '127.0.0.1', async () => {
  const port = server.address().port;
  const browser = await chromium.launch({ channel: 'msedge', headless: true });
  const pg = await browser.newPage();
  await pg.goto(`http://127.0.0.1:${port}/`);
  await pg.waitForFunction(() => window.ready === true, null, { timeout: 60000 });
  const n = await pg.evaluate(() => window.doc.numPages);
  for (let i = Number(first); i <= Math.min(Number(last), n); i++) {
    await pg.evaluate(([k, s]) => window.renderPage(k, s), [i, Number(scale)]);
    await (await pg.$('#c')).screenshot({ path: path.join(outdir, `page-${String(i).padStart(3, '0')}.png`) });
  }
  console.log(`rendered pages ${first} to ${Math.min(Number(last), n)} of ${n}`);
  await browser.close();
  server.close();
});
