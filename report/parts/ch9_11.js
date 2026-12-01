const { h1, h2, h3, p, ul, tbl } = require('./common');

module.exports = [
  // ================================================================ CHAPTER 9
  h1('Project Management and Development Evidence', { key: 'ch_pm' }),
  h2('Work Completed and Contributions'),
  p('{tab:contrib} summarises each member’s work in FYP-1 and the agreed share of the effort.'),
  tbl('contrib', 'Contribution of each member', ['Member', 'Main work in FYP-1', 'Share'], [
    ['Hasan Altaf (23I-0698)', 'Data pipeline and dataset; model training, search and selection; detector; input handling; live Sentinel-1 module; detection service; verification, edge-case, web and live test suites; independent validation; Pakistan-wide trials', '34 %'],
    ['Gulsher Khan (23I-0066)', 'OSM road network and graph for Dadu; flood exposure of roads; shortest and flood-aware route prototype; routing engine used by the web application', '33 %'],
    ['Haleema Naeem (22I-1648)', 'Crowd report schema and verification targets; Copernicus DEM; boat cost grid and least-cost path; interface design of the web application', '33 %'],
  ], [2.2, 5.8, 0.8]),

  h2('Repository and Version Control'),
  p('The code is kept in the public repository https://github.com/MuhammadHasan-04/resq-flood (branch main). Data and model weights are kept outside the repository because of their size; their locations are documented in the README and in {sec:howto}. {tab:commits} lists the commits up to the mid evaluation; the November 2026 work (detector hardening, web service, live module, tests and this report’s generator) is committed with the final submission.'),
  tbl('commits', 'Commit history of the main branch', ['Commit', 'Date', 'Content'], [
    ['b0568fc', '13 Oct 2026', 'Repository set-up'],
    ['4db824b', '13 Oct 2026', 'SAR pre-processing: Lee 7×7, permanent-water labels, geographic splits, dataset loader'],
    ['5ef1525', '18 Oct 2026', 'U-Net training, evaluation, scene prediction, training plan'],
    ['86fe92a', '19 Oct 2026', 'Detector v2: fused U-Net and fallback, permanent and seasonal water, tuned verdict, dry-season data, model search, demo pack, app'],
    ['1c37f7a', '22 Oct 2026', 'Mid FYP-1: pre-processing pipeline, before/after previews, detector and app updates'],
    ['7a6fa98', '22 Oct 2026', 'Sampling and figure scripts take input and output paths as arguments'],
  ], [1.2, 1.4, 6.2]),

  h2('Milestones'),
  tbl('milestones', 'Milestones of FYP-1 with documented dates', ['Date', 'Milestone', 'Evidence'], [
    ['13 to 22 Oct 2026', 'Iteration 1: dataset built and documented', 'Commits; `03_report/`'],
    ['18 to 19 Oct 2026', 'Model M2 trained and selected; detector v2', 'Commits; `runs/leaderboard.csv`'],
    ['22 Oct 2026', 'Mid report submitted', 'Mid report'],
    ['4 Nov 2026', 'Mid-evaluation feedback received', 'Committee e-mail'],
    ['16 Nov 2026', 'Input hardening, edge cases (100/100), web app', '`runs/M2/edge_cases/`'],
    ['19 to 20 Nov 2026', 'Improvement trials; Pakistan-wide models; live fetch; test report', '`docs/PAKISTAN_WIDE_MODEL_PLAN.md`, `docs/TEST_REPORT.md`'],
    ['23 Nov 2026', 'Verdict levels, map view, downloads, routing on detected maps; final checks re-run', 'Verification report of 23 Nov; 53/53 web checks'],
  ], [1.8, 4.4, 2.6]),

  h2('Supervision and Meetings'),
  p('Supervisor meetings are recorded in {sec:meetings} with the decisions taken. The meetings of October fixed the data pipeline, the algorithms and the structure of the mid report; the feedback of November is answered in {tab:register}.'),

  h2('External Components and Dependencies'),
  tbl('deps', 'Software components used and their licences', ['Component', 'Use', 'Licence'], [
    ['PyTorch {cite:paszke2019}', 'Model training and inference', 'BSD-3'],
    ['segmentation_models_pytorch', 'U-Net with ResNet-34 encoder and scSE', 'MIT'],
    ['rasterio, GDAL, NumPy, SciPy', 'Raster reading, reprojection, filtering', 'BSD / MIT'],
    ['FastAPI, Uvicorn, Pydantic', 'Detection service', 'MIT / BSD'],
    ['React, Vite, TypeScript', 'Web page', 'MIT / Apache-2.0'],
    ['Gradio', 'Backup interface', 'Apache-2.0'],
    ['Matplotlib, Pillow', 'Figures, PDF report', 'PSF-based / HPND'],
    ['OpenStreetMap tiles', 'Base map in the browser', 'ODbL (attribution shown)'],
  ], [3, 4, 1.8]),

  h2('Tools and Tool-Assisted Development', 'tools'),
  p('The team used VS Code, Git, WSL Ubuntu, QGIS for visual checks, and Microsoft Word. AI coding assistants (OpenAI Codex and Anthropic Claude Code) were used to draft code, test scripts and parts of the documentation. The team set every design decision, ran every experiment, and checked every result against the saved output files; no number in this report comes from an assistant without a result file behind it.'),

  h2('Risks and Mitigation'),
  tbl('risks', 'Risks and their mitigation', ['Risk', 'Effect', 'Mitigation'], [
    ['Planetary Computer unavailable during a demo', 'No live passes', 'Every pass saved; offline fallback with a warning; `scripts/prefetch_live.py` the day before'],
    ['Model file missing or GPU unavailable', 'No U-Net', 'Threshold fallback tuned on validation; CPU mode tested'],
    ['Labels biased towards one source', 'Over-stated accuracy', 'Independent tests against GFM, UNOSAT and EMS maps'],
    ['New flood types not in training', 'Missed floods', 'Live tests every province; Pakistan-wide data and before-and-after model in FYP-2'],
    ['OSM gaps in rural areas', 'Routes miss real tracks', 'Routes advisory, evidence shown; crowd reports in FYP-2'],
    ['Data loss', 'Lost work', 'Git repository; checkpoint of M2 with SHA-256 sums (`runs/M2_CHECKPOINT_20261120/`)'],
  ], [2.6, 1.8, 4.4]),

  h2('Security and Privacy'),
  p('The service stores no credentials; Planetary Computer access tokens are anonymous and requested at run time. Uploaded files are deleted after each request; only the result files needed for downloads and routing are kept, and that folder can be emptied at any time. FYP-1 handles no personal data. The FYP-2 report service will store only the fields needed and hide phone numbers.'),

  // ================================================================ CHAPTER 10
  h1('Remaining Work: FYP-2 Plan', { key: 'ch_plan' }),
  h2('Remaining Scope'),
  p('FYP-2 completes the relief side of ResQFlood on top of the detector delivered in FYP-1: crowd passability reports, boat paths in the web application, a fixed set of pilot route cases, and a broader training set for detection.'),
  h2('Remaining Modules and Plan'),
  tbl('fyp2', 'FYP-2 work plan', ['Iteration', 'Months (2027)', 'Work', 'Owner', 'Measurable target'], [
    ['3', 'January to February', 'Crowd report API with validation and review states; reports shown on the map; routing reads report states', 'Haleema, Gulsher', 'All schema rules enforced by tests; report changes a route in a test case'],
    ['4', 'February to March', 'Boat least-cost path in the web app on the detected flood; fixed set of 10 to 20 pilot route cases', 'Haleema, Gulsher', 'Every case reproducible; flooded length of the recommended route lower than the shortest'],
    ['5', 'March to April', 'More flood events in training (2010, 2014, 2023 to 2025); before-and-after model', 'Hasan', 'Accepted only if not worse than M2 on every check of {tab:m3}'],
    ['6', 'April to May', 'District pilot, usability test with users, deployment, final report', 'All', 'Pilot cases pass; user tasks completed without help'],
  ], [0.9, 1.6, 3.4, 1.4, 2.4]),
  h2('Testing and Validation Plan'),
  p('The FYP-1 suites stay in place and run after every change: unit tests, scenario verification, edge cases, web checks and live tests. A new model is accepted only through the rule of {tab:m3}, which includes optical references. The routing module adds route-case tests with fixed start and end points, and the report service adds schema and abuse tests.'),
  h2('Deployment Plan'),
  p('The service and the page run from one command on a laptop with or without a GPU. For the pilot, the same container image is planned on a cloud virtual machine with the model and the JRC tiles for Pakistan preloaded, so that a district office needs only a browser.'),
  h2('Expected Final Deliverables'),
  ul('Web application with flood detection, live satellite fetch, road and boat routing, and crowd reports.',
    'Trained models with their evaluation reports and checkpoints.',
    'Test suites and their reports; pilot case results.',
    'Final report, user guide and demo video.'),

  // ================================================================ CHAPTER 11
  h1('Conclusion', { key: 'ch_conc' }),
  p('FYP-1 set out to detect floods in Sentinel-1 radar images of Pakistan reliably enough for relief work, and to link the result to roads. The team built a matched and quality-checked training set from the 2022 flood, trained a U-Net that beats threshold baselines on regions it never saw (IoU 0.900 on 75 held-out scenes and 0.927 in Dadu, against 0.794 and 0.802 for Otsu), and wrapped it in a detector that removes permanent water, handles every common radar format and refuses wrong inputs with a reason.'),
  p('The evaluation goes beyond the training labels. Against maps made by other systems on the same days, the detector agrees at CSI 0.795 to 0.852, with 97 % precision against an optical map. On new passes fetched from the satellite archive it raised no false flood alarm at 44 places across all provinces and found every real flood in Sindh, Punjab and Balochistan, and it now gives the right message for a river spread over its flood plain and for small standing water. All 99 verification checks, 100 edge and failure cases, 53 web checks and 38 unit tests pass.'),
  p('The web application brings this to users: upload or live fetch, a map, downloads in standard formats, and flood-aware routes that, in the Dera Allah Yar example, cut the flooded length of a trip from 2.95 km to 1.22 km. FYP-2 completes the crowd reports, the boat paths and the district pilot, and widens the training data, with the same rule that every claim is backed by a saved result.'),
];
