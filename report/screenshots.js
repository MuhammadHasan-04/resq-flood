// Screenshots of the running web app for the report (report/figures/shot_*.png).
// Needs the service on http://localhost:8000 and Microsoft Edge.  node report/screenshots.js
const path = require('path');
const { chromium } = require(process.env.PW || 'playwright-core');
const OUT = path.join(__dirname, 'figures');
const URL = 'http://localhost:8000';

async function openDetection(page) {
  await page.goto(URL);
  await page.getByRole('button', { name: 'Flood Detection' }).click();
  await page.waitForSelector('.detect-runner');
  // sticky headers would be drawn over element screenshots
  await page.evaluate(() => document.querySelectorAll('*').forEach((el) => {
    const p = getComputedStyle(el).position;
    if (p === 'sticky' || p === 'fixed') el.style.position = 'static';
  }));
}

async function shotOf(page, selector, file) {
  const el = await page.$(selector);
  await el.screenshot({ path: path.join(OUT, file) });
  console.log('wrote', file);
}

(async () => {
  const browser = await chromium.launch({ channel: 'msedge', headless: true });
  const page = await browser.newPage({ viewport: { width: 1400, height: 1000 }, deviceScaleFactor: 1.5 });

  // 1. test scene with flood next to a river
  await openDetection(page);
  await page.selectOption('.detect-actions select', 'B_flood_and_river');
  await page.waitForSelector('.detect-verdict', { timeout: 120000 });
  await page.waitForTimeout(2500);
  await shotOf(page, '.detect-result', 'shot_upload_result.png');
  await shotOf(page, '.detect-pair', 'shot_upload_pair.png');

  // 2. refused optical photo
  await page.selectOption('.detect-actions select', 'Q_optical_colour_photo');
  await page.waitForSelector('.detect-rejected', { timeout: 120000 });
  await shotOf(page, '.detect-rejected', 'shot_rejected.png');

  // 3. live satellite fetch: Dera Allah Yar, 30 Aug 2022 (saved pass), with progress, then routes
  await openDetection(page);
  await page.getByRole('tab', { name: /Fetch from the satellite/ }).click();
  await page.selectOption('.detect-live select >> nth=0', 'Dera Allah Yar');
  await page.fill('.detect-date input', '2022-08-31');
  await page.getByRole('button', { name: 'Fetch and detect' }).click();
  await page.waitForSelector('.detect-steps li', { timeout: 60000 });
  await page.waitForTimeout(1500);
  await shotOf(page, '.detect-steps', 'shot_live_progress.png');
  await page.waitForSelector('.detect-verdict', { timeout: 600000 });
  await page.waitForTimeout(3000);
  // start in the town, end at the south-west corner of the window (chosen on the map, as a user would)
  const frame = page.locator('.flood-map-frame');
  const fb = await frame.boundingBox();
  await frame.click({ position: { x: fb.width * 0.45, y: fb.height * 0.47 } });
  await frame.click({ position: { x: fb.width * 0.17, y: fb.height * 0.84 } });
  await page.waitForTimeout(500);
  await page.getByRole('button', { name: /Plan relief routes/ }).click();
  await page.waitForSelector('.detect-route-table', { timeout: 300000 });
  await page.waitForTimeout(3000);
  await shotOf(page, '.detect-summary', 'shot_live_result_routes.png');
  await shotOf(page, '.flood-map', 'shot_map_routes.png');

  // 4. river in high flood: D.I. Khan, 29 Aug 2022
  await openDetection(page);
  await page.getByRole('tab', { name: /Fetch from the satellite/ }).click();
  await page.selectOption('.detect-live select >> nth=0', 'Dera Ismail Khan');
  await page.fill('.detect-date input', '2022-08-30');
  await page.getByRole('button', { name: 'Fetch and detect' }).click();
  await page.waitForSelector('.detect-verdict', { timeout: 600000 });
  await page.waitForTimeout(3000);
  await shotOf(page, '.detect-summary', 'shot_river_high_flood.png');
  await browser.close();
})().catch((e) => { console.error(e); process.exit(1); });
