const fs = require('fs');
const path = require('path');
const { h1, h2, p, ul, tbl, fig, code } = require('./common');
const ROOT = path.resolve(__dirname, '..', '..');

function readCsv(rel) {
  const lines = fs.readFileSync(path.join(ROOT, rel), 'utf8').trim().split(/\r?\n/);
  const head = lines[0].split(',');
  return lines.slice(1).map((ln) => {
    const out = []; let cur = ''; let q = false;
    for (const ch of ln) {
      if (ch === '"') q = !q; else if (ch === ',' && !q) { out.push(cur); cur = ''; } else cur += ch;
    }
    out.push(cur);
    return Object.fromEntries(head.map((h, i) => [h, out[i] ?? '']));
  });
}
const f2 = (x) => (x === '' || x === undefined ? '–' : Number(x).toFixed(2));
const lvl = (x) => x.replace('DETECTED', '').replace('NO FLOOD ', 'NO FLOOD').trim();
const dry = readCsv('runs/M2/live_test/levels_dry_med1/live_test.csv');
const flood = [...readCsv('runs/M2/live_test/levels_flood_med1/live_test.csv'), ...readCsv('runs/M2/live_test/levels_kpbal_med1/live_test.csv')];

module.exports = [
  // ---------------------------------------------------------------- A
  h1('Verification Checks', { appendix: 'A', key: 'appx_verif' }),
  p('Full report: `runs/M2/verification/VERIFICATION_REPORT.md` (23 Nov 2026, 99/99 checks, 3.5 min). {tab:verifgroups} summarises the groups; {tab:scenarios} gives the scenario checks with their targets.'),
  tbl('verifgroups', 'Verification check groups', ['Group', 'Checks', 'What is checked', 'Result'], [
    ['Scenarios', '7', 'Held-out flood, Dadu, flood beside water, small floods, dry season, river-only, external 2017', '7/7'],
    ['Change detection', '2', 'Flood + pre-flood image; pre-flood image with itself', '2/2'],
    ['Formats', '54', 'Every input format of a flood and a river-only scene gives the same answer as the reference GeoTIFF', '54/54'],
    ['Invalid inputs', '8', 'Refused with a reason', '8/8'],
    ['Fallback', '2', 'Model removed: threshold alone, labelled as fallback', '2/2'],
    ['Stability', '2', 'Same result twice; test-time augmentation on/off agree', '2/2'],
    ['Demo pack', '19', 'Prepared scenes give their expected answers', '19/19'],
    ['VV-only scenarios', '5', 'PNG/JPG path on held-out, Dadu, small, dry, river-only sets', '5/5'],
  ], [1.8, 0.8, 5, 1]),
  tbl('scenarios', 'Scenario checks and their targets', ['Check', 'Measured', 'Target'], [
    ['S1 Flood season, held-out regions', '75 scenes; verdict 74/75; IoU 0.900; precision 0.932; recall 0.964', 'verdict ≥ 95 %, IoU ≥ 0.85'],
    ['S2 Dadu district', '36 scenes; verdict 35/36; IoU 0.927; precision 0.945; recall 0.980', 'verdict ≥ 95 %, IoU ≥ 0.88'],
    ['S3 Flood next to a river or lake', '12 scenes; 12/12; IoU 0.901', 'verdict ≥ 95 %, IoU ≥ 0.85'],
    ['S4 Small floods (1 to 10 %)', '11 scenes; 10/11; IoU 0.699', 'verdict ≥ 85 %'],
    ['S5 Dry season', '50 scenes; 48/50; 0.66 % false-flood pixels', 'verdict ≥ 90 %'],
    ['S6 Rivers and lakes only, April 2022', '20 scenes; 19/20; 2.38 % false-flood pixels', 'verdict ≥ 90 %'],
    ['S7 External Sen1Floods11 2017', '28 scenes; 16/28; IoU 0.194', 'reported only'],
  ], [2.8, 4, 2]),

  // ---------------------------------------------------------------- B
  h1('Live Test Details', { appendix: 'B', key: 'appx_live' }),
  p('Every pass was fetched from the Microsoft Planetary Computer through the same code as the web page, with the dry-season image (`scripts/live_test.py`, runs `levels_dry_med1`, `levels_flood_med1`, `levels_kpbal_med1`). Areas in km²; CSI against the Copernicus GFM map of the same pass where one exists.'),
  tbl('livedry', 'Newest pass at 44 places, November 2026 (expected: no flood)', ['Place', 'Province', 'Pass (UTC)', 'Verdict level', 'Flood', 'Permanent water'],
    dry.map((r) => [r.place, r.province, r.pass_time.slice(0, 16).replace('T', ' '), lvl(r.verdict_level), f2(r.flood_km2), f2(r.permanent_km2)]),
    [2.4, 1.9, 1.8, 1.8, 0.8, 1.1]),
  tbl('liveflood', 'Real flood passes (expected: flood)', ['Place and date', 'Province', 'Verdict level', 'Flood', 'Counted', 'Corridor', 'CSI'],
    flood.map((r) => [r.place, r.province, lvl(r.verdict_level), f2(r.flood_km2), f2(r.counted_km2), f2(r.corridor_km2), r.csi ? Number(r.csi).toFixed(3) : '–']),
    [2.6, 1.8, 1.8, 0.8, 0.9, 0.9, 0.7]),
  fig('livepic', '../runs/M2/live_test/levels_flood_med1/Multan_2025-09-09.png', 'Live test picture, Multan, 9 Sep 2025 (a year the model never saw): radar image and flood map.', 0.95),

  // ---------------------------------------------------------------- C
  h1('Repository Layout and How to Run', { appendix: 'C', key: 'howto' }),
  code('ResQFlood/',
    '  resqflood/sar/        training_data.py (Lee, dB, labels, JRC), dataset.py (loader)',
    '  resqflood/train/      core.py (model, prediction), data.py (sampling, augmentation)',
    '  resqflood/detect.py   FloodDetector, decide(), verdict_level()',
    '  resqflood/sar_io.py   input formats, units, GRD calibration;   jrc.py  JRC tiles',
    '  resqflood/live_s1.py  live Sentinel-1 search, download, alignment, cache',
    '  resqflood/api/        detect_api.py (FastAPI service), web_extras.py (downloads, routing)',
    '  app/flood_app.py      Gradio backup interface',
    '  scripts/              build, train, tune, evaluate, verify, edge cases, web and live tests',
    '  tests/                unit tests (pytest)',
    '  runs/                 model runs and every evaluation report (weights not in git)',
    '  report/               generator of this report',
    '../outputs/             FLOOD_TRAINING_DATA, DADU_DATA, DEMO_IMAGES, LIVE_FETCH, WEB_RESULTS',
    '../resqflood-prototype/ React web page and routing engine (backend/)'),
  p('All commands run inside WSL from the repository folder after `source ~/resq-venv/bin/activate`:'),
  code('# web app at http://localhost:8000',
    'bash scripts/start_web_app.sh',
    '# 99 verification checks, 100 edge cases, 53 web checks (service running), 19 demo scenes, unit tests',
    'python scripts/full_verification.py --model runs/M2/best_model.json',
    'python scripts/edge_case_test.py',
    'python scripts/web_api_test.py',
    'python scripts/acceptance_test.py',
    'python -m pytest -q',
    '# live passes for all 44 places, compared with Copernicus; save passes for offline demos',
    'python scripts/live_test.py --gfm --before --change-db 1',
    'python scripts/prefetch_live.py --flood-demos'),

  // ---------------------------------------------------------------- D
  h1('Execution Logs', { appendix: 'D', key: 'logs' }),
  p('Excerpts of the console output of the final runs on 23 November 2026 (full reports in the paths shown).'),
  code('$ python -m pytest -q',
    '38 passed, 7 warnings in 8.58s',
    '',
    '$ python scripts/acceptance_test.py',
    'PASS  Q_optical_colour_photo           expected REJECTED   got REJECTED',
    'PASS  R_optical_multispectral_raster   expected REJECTED   got REJECTED',
    'PASS  S_empty_image                    expected REJECTED   got REJECTED',
    'Demo check: 19/19 cases correct',
    '',
    '$ python scripts/edge_case_test.py',
    'PASS  A05  two different files with the same name in one batch   2 result rows',
    '100/100 passed -> runs/M2/edge_cases/EDGE_CASE_REPORT.md',
    '',
    '$ python scripts/full_verification.py --model runs/M2/best_model.json',
    '  PASS  VV only · S2 Dadu district: 36 scenes · verdict correct 35/36 (97%) · flood IoU 0.927',
    '  PASS  VV only · S5 dry season, no flood: 50 scenes · verdict correct 48/50 (96%)',
    '  PASS  VV only · S6 rivers/lakes only, April 2022: 20 scenes · verdict correct 20/20 (100%)',
    '99/99 checks passed -> runs/M2/verification/VERIFICATION_REPORT.md'),
  code('$ python scripts/web_api_test.py',
    'PASS  result has a verdict level and an explanation  FLOOD DETECTED',
    "PASS  download flood_report.pdf  b'%PDF'",
    "PASS  download flood_classes.tif  b'II*\\x00'",
    'PASS  download flood_areas.geojson',
    'PASS  download flood_map.png',
    'PASS  download of an unknown file is refused  404',
    'PASS  relief routes on the detected flood map  Bachal Channa -> Ghulam Muhammad Machhi:',
    '      12.367 km (10.117 km flooded), 13.608 km (9.261 km flooded)',
    'PASS  live job: steps reported and flood found (Dera Allah Yar, 30 Aug 2022)  5 steps, FLOOD DETECTED 67.53 km²',
    'PASS  unknown live job gives 404  404',
    '53/53 web checks passed'),
  code('$ python scripts/prefetch_live.py --flood-demos      (saved passes for the demo)',
    'Real flood passes from flood_points_kp_bal.csv',
    '  Dera Ismail Khan 2022-08-29  10 km · pass 2022-08-29T13:21 (saved)',
    '                               dry-season 2022-05-25 · optical 2022-08-31',
    '  Jhal Magsi 2022-07-22        10 km · pass 2022-07-22T13:36 (saved)',
    '                               dry-season 2022-05-23 · optical 2022-07-20',
    '  Dera Allah Yar 2022-08-30    10 km · pass 2022-08-30T01:25 (saved)',
    '                               dry-season 2022-05-26 · optical 2022-08-31'),
  fig('shot_rejected', 'figures/shot_rejected.png', 'An optical colour photo uploaded to the web page is refused with the reason.', 0.9),

  // ---------------------------------------------------------------- E
  h1('Demo Script', { appendix: 'E', key: 'demo' }),
  p('The demo video and the live demonstration follow these steps (`docs/PANEL_DEMO_CHECKLIST.md`). The evening before, `scripts/prefetch_live.py --flood-demos` saves every pass so the demo also works without internet.'),
  tbl('demo', 'Demo steps', ['Step', 'Action on the Flood Detection page', 'What it shows'], [
    ['1', 'Test scene A (Dadu flood)', 'Verdict, flooded area, share confirmed by both methods, radar beside flood map'],
    ['2', 'Test scene B (flood and river)', 'Flood red, the Indus blue: permanent water never counts as flood'],
    ['3', 'Test scene C (same place, April)', 'Only the river: NO FLOOD DETECTED'],
    ['4', 'Upload a PNG with typed corners, then with swapped corners', 'Single-polarisation model; swapped latitude and longitude corrected with a warning'],
    ['5', 'Upload an optical photo', 'Refused with the reason'],
    ['6', 'Live tab: Dadu, show passes, fetch and detect', 'Pass list from the archive; progress steps; NO FLOOD in the dry season'],
    ['7', 'Live tab: Manchar Lake or Tarbela Dam', 'Large lake shown as permanent water'],
    ['8', 'Live tab: Dera Allah Yar, passes up to 31 Aug 2022', 'FLOOD DETECTED 66.7 km²; map; click start and end; flood-aware route'],
    ['9', 'Live tab: Dera Ismail Khan, passes up to 30 Aug 2022', 'RIVER IN HIGH FLOOD'],
    ['10', 'Download the PDF report and GeoJSON', 'Files a district office can use'],
  ], [0.6, 3.8, 4.4]),

  // ---------------------------------------------------------------- F
  h1('System Walkthrough and Question Bank', { appendix: 'F', key: 'walkthrough' }),
  p('This appendix explains every module in plain language so that each member can present the whole system, and collects the questions the team expects with the answers and the evidence behind them.'),
  h2('Walkthrough'),
  ul('**Data (M0):** TU Wien published flood maps of the 2022 flood. For each map the team downloaded the exact Sentinel-1 image it was made from, cut 512 × 512 chips, removed speckle with a Lee filter, converted to decibels, and put the label on the same pixels. Rivers and lakes come from JRC and are kept apart from flood. Chips were split by 1° cells so the Dadu–Johi area was never used for training.',
    '**Model (M1):** a U-Net learns, from 688 chips, which pixels are water. It sees VV, VH and their difference. The best of six runs (M2) was chosen on validation data only.',
    '**Detector (M2):** the model’s water map is fused with a simple radar threshold, permanent water and the river’s normal corridor are removed, and if an earlier image is available, only water that is new counts. The result is a verdict with four levels.',
    '**Live data:** for any place in Pakistan the service searches the satellite archive, downloads only a 10 km window of the chosen pass and a dry-season pass, and runs the detector. Everything is saved for offline use.',
    '**Web application:** one page for upload or live fetch, with a map, downloads and routes.',
    '**Routing (M3):** OSM roads are scored by how much of each lies under detected flood; Dijkstra finds the shortest and the flood-aware route.',
    '**Boat path and reports (M5, M4):** a cost grid from the DEM and the flood gives a least-cost boat path; the report schema lets field reports change road states in FYP-2.'),
  h2('Question Bank'),
  tbl('qbank', 'Expected questions with answers and evidence', ['Question', 'Answer', 'Evidence'], [
    ['Why radar and not optical images?', 'Monsoon cloud hides the ground during floods; radar sees through cloud. Optical is used only to check results.', '{tab:decisions}'],
    ['What is the baseline and how much better is the model?', 'Otsu and a tuned VV threshold on the same held-out scenes: 0.794 and 0.870 IoU against 0.902 (test); 0.802 and 0.906 against 0.928 (Dadu).', '{tab:baselines}'],
    ['Is 0.900 IoU real accuracy, if the labels come from TU Wien?', 'It is agreement with TU Wien. Against independent maps of the same days the CSI is 0.795 to 0.852, and 0.803 against an optical map with 97 % precision.', '{tab:independent}'],
    ['How is permanent water removed?', 'JRC water history 1984 to 2021: water in all 12 months or ≥ 80 % of years is permanent and never flood; ≥ 25 % is the river corridor, not counted by the verdict.', '{fig:detflow}'],
    ['How is dark dry ground handled?', 'Dry-season training chips, size and area limits, and in live mode a dry-season image: flood must be ≥ 1 dB darker than in the dry season. False alarms 7 to 2 of 44.', '{sec:live}'],
    ['What if the model fails to load?', 'The radar threshold runs alone with stricter settings chosen on validation, and the result says “fallback only”.', '{tab:acceptance}'],
    ['Why was the newer Pakistan-wide model not used?', 'It scored higher on its own label style but lower against optical maps; it did not pass the acceptance rule.', '{tab:m3}'],
    ['How fast is it?', 'About 1.4 s per chip, 41 s for a district; a live 10 km window in a median 36.9 s including downloads. Data age is set by the satellite: hours (GRD) to 2 to 3 days (RTC).', '{tab:latency}'],
    ['Does it work outside Sindh?', 'Live tests in every province: 44 dry places without false flood alarms; real floods found in Sindh, Punjab and Balochistan; KP valley flash floods are not seen by any Sentinel-1 product.', '{tab:livetests}'],
    ['How do the routes use the flood map?', 'Each road segment gets the share of it under detected flood; the flood-aware route minimises a cost that grows with that share.', '{sec:routing}'],
    ['What did the team change after the mid evaluation?', 'Baselines, documented data and split, edge and live tests, logs, decision register, gap analysis and rewritten report.', '{tab:register}'],
  ], [2.6, 4.6, 1.6]),

  // ---------------------------------------------------------------- G
  h1('Meeting Records', { appendix: 'G', key: 'meetings' }),
  tbl('meet', 'Supervisor meetings recorded in FYP-1', ['Date', 'Discussion', 'Decisions', 'Signature'], [
    ['9 Oct 2026', 'Dataset finding and review: TU Wien 2022 flood masks, Sen1Floods11, JRC Global Surface Water; matching each mask to its Sentinel-1 acquisition; dry-season and pre-flood scenes', 'Match every mask to the scene it was made from; download dry-season (January to May 2022) and April 2022 river scenes', ''],
    ['14 Oct 2026', 'Pre-processing algorithms: Lee filter size, dB conversion, permanent-water rule, train/test split, with the research backing each choice', 'Lee 7×7 on linear intensity, raw bands kept; permanent water = JRC seasonality 12 or occurrence ≥ 80 %; geographic split with Dadu–Johi as test', ''],
    ['20 Oct 2026', 'Mid-evaluation report structure, raw and processed image examples, response to the evaluation-plan comment', 'Finalise the mid report with before/after figures and a measurable evaluation plan; start training after the mid evaluation', ''],
  ], [1.2, 3.4, 3.4, 1]),
];
