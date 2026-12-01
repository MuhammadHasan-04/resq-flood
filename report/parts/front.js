const { h1, p, tbl, ul } = require('./common');

const cover = {
  title: 'ResQFlood: Sentinel-1 SAR Flood Detection and Relief Access Planning for Pakistan, with a Johi–Dadu Pilot',
  kind: 'Final Year Project I: Final Report',
  team: ['Hasan Altaf (23I-0698)', 'Gulsher Khan (23I-0066)', 'Haleema Naeem (22I-1648)'],
  session: 'Session 2023 to 2027',
  supervisor: 'Supervised by: Bushra Mehmood',
  school: 'FAST School of Computing',
  uni: 'National University of Computer and Emerging Sciences',
  city: 'Islamabad, Pakistan',
  date: 'November 2026',
  logo: 'figures/logo.jpg',
  header: 'ResQFlood (F26-163): Final FYP-1 Report',
};

const front = [
  h1('Students’ Submission'),
  p('Hasan Altaf, Gulsher Khan and Haleema Naeem certify that this report is submitted as the final FYP-1 report for the project titled “ResQFlood: Sentinel-1 SAR Flood Detection and Relief Access Planning for Pakistan, with a Johi–Dadu Pilot” (F26-163).'),
  tbl('sign', 'Student signatures', ['Student', 'Roll number', 'Signature'], [
    ['Hasan Altaf', '23I-0698', ''], ['Gulsher Khan', '23I-0066', ''], ['Haleema Naeem', '22I-1648', '']], [3, 2, 3]),

  h1('Anti-Plagiarism Statement'),
  p('The students certify that this report is their own work and that every source used in preparing it is acknowledged and referenced. All datasets used by ResQFlood (TU Wien Pakistan 2022 flood maps, Sentinel-1 data from the Microsoft Planetary Computer, Sen1Floods11, JRC Global Surface Water, Copernicus Global Flood Monitoring, UNOSAT and Copernicus EMS maps, OpenStreetMap, Copernicus DEM and GADM) are cited with their licences in {tab:datasets} and in the References. The use of software tools, including AI-assisted coding and writing tools, is disclosed in {sec:tools}. The report is checked with the university similarity checker before submission.'),

  h1('Authors’ Declaration'),
  p('Hasan Altaf, Gulsher Khan and Haleema Naeem declare that the work documented in this report was completed by the project team during FYP-1. Every result quoted in it was produced by code in the ResQFlood repository and can be traced to a saved result file, whose path is given next to the result or in {sec:logs}. Contributions, tools, external components and data sources are disclosed where they are used.'),

  h1('Abstract'),
  p('Floods in Pakistan arrive under monsoon cloud, so optical satellites see little when relief teams need maps most. Radar from Sentinel-1 sees through cloud. ResQFlood turns a Sentinel-1 radar image into a flood map, removes rivers, lakes and other water that is present anyway, gives a plain answer (flood or no flood, with a confidence level), and uses the result to plan relief routes on the road network. In FYP-1 the team built and tested the data pipeline, the detection model and a working web application. The training data were built from the TU Wien maps of the 2022 flood: 542 chips matched to the exact Sentinel-1 acquisition of each label, plus 558 dry-season and Sen1Floods11 chips, split by geography so that the Dadu–Johi pilot area was never seen in training. A U-Net with a ResNet-34 encoder, fused with a radar threshold as a fallback, reaches an IoU of 0.900 on 75 held-out scenes and 0.927 on 36 Dadu scenes, against 0.794 and 0.802 for the Otsu threshold baseline. Against maps made by other systems on the same days, the agreement (CSI) is 0.803 with a Sentinel-2 optical map (precision 0.97) and 0.852 with two independent Copernicus radar algorithms. A live test fetched new Sentinel-1 passes for 44 places in every province and for 19 real flood passes from 2022 to 2025: all 44 dry-season places were free of false flood alarms (42 no flood, 2 small standing-water cases flagged for a check), and every real flood in Sindh, Punjab and Balochistan was found. The web application accepts any radar format or fetches a live pass, shows the result on a map, exports PDF, GeoTIFF and GeoJSON files, and computes flood-aware road routes. A suite of 99 verification checks, 100 edge and failure cases, 53 web service checks and 38 unit tests passes on the final code.'),

  h1('Acknowledgments'),
  p('The project team thanks the supervisor, Bushra Mehmood, for her guidance throughout FYP-1, and the members of the proposal, re-defense and mid-evaluation panels, whose feedback shaped the scope, the evaluation and this report. The team also thanks the providers of the open data on which ResQFlood depends: TU Wien, the Copernicus programme and the European Space Agency, the Microsoft Planetary Computer, the Sen1Floods11 authors, the European Commission Joint Research Centre, UNOSAT and the OpenStreetMap contributors.'),

  h1('Executive Summary'),
  p('**The problem.** On 30 August 2022 about 1,684 km² of Dadu district was under water and 922.6 km of its roads ran through flooded ground. Relief coordinators need to know where the water is now, as opposed to where water always is, which roads still work, and how to reach a cut-off village. Optical satellites cannot see through monsoon cloud. Existing radar flood products (Copernicus GFM and EMS, TU Wien) give a flood map but stop there: they do not link it to roads and they are not available as an open pipeline that a district office in Pakistan can run on any image.'),
  p('**What was built in FYP-1.** (1) A training dataset of 1,100 Sentinel-1 chips with labels on the same pixel grid, permanent water separated and a geographic split with the Dadu–Johi pilot held out. (2) A flood detector: a U-Net (model M2) fused with a radar threshold, permanent and seasonal water removed with JRC Global Surface Water, a dry-season comparison against dark dry ground, and a four-level verdict. (3) A web application with a FastAPI service and a React page: upload of any radar format, live Sentinel-1 fetch for any place in Pakistan, a map view, downloads, and flood-aware road routing on the detected flood map. (4) A test suite that checks accuracy, edge and failure cases, the web service and live data.'),
  p('**How well it works.** {tab:baselines} compares the model with two threshold baselines on the same held-out scenes: IoU 0.902 against 0.870 (tuned threshold) and 0.794 (Otsu) on the test regions, and 0.928 against 0.906 and 0.802 in Dadu. Independent maps of the same days agree with the detector at CSI 0.795 to 0.852 ({tab:independent}). Live tests on new passes are in {sec:live}, edge and failure cases in {sec:edge}, and processing time and data age in {sec:latency}.'),
  p('**Response to the mid evaluation.** Every remark of the committee is answered in {tab:register} with the section where the evidence is. The main additions are the quantitative evaluation with baselines ({sec:ch_eval}), the documented data source, pre-processing and split ({sec:ch_data}), the edge and failure tests with a list of every wrong answer ({sec:edge} and {sec:wrong}), the research gap ({sec:gap}), the design decision register ({tab:decisions}), execution logs ({sec:logs}) and a demo script ({sec:demo}).'),
  p('**Scope and next steps.** FYP-1 covers detection for all of Pakistan with validated results in the plains of Sindh, Punjab and Balochistan, and road routing on the detected map. FYP-2 completes the crowd report service, the boat path module and the district pilot, and adds more flood events to training ({sec:ch_plan}).'),

  h1('List of Abbreviations'),
  tbl('abbr', 'Abbreviations', ['Term', 'Meaning'], [
    ['AMP', 'Automatic Mixed Precision (training)'], ['API', 'Application Programming Interface'],
    ['COG', 'Cloud-Optimised GeoTIFF'], ['CRS', 'Coordinate Reference System'],
    ['CSI', 'Critical Success Index: correct flood pixels divided by all pixels that either map calls flood (same as IoU)'],
    ['dB', 'Decibel'], ['DDMA / PDMA / NDMA', 'District / Provincial / National Disaster Management Authority'],
    ['DEM', 'Digital Elevation Model'], ['DLR', 'German Aerospace Center (one of the GFM algorithms)'],
    ['EMA', 'Exponential Moving Average (of model weights)'], ['EMS', 'Copernicus Emergency Management Service'],
    ['ENL', 'Equivalent Number of Looks'], ['FR / NFR', 'Functional / Non-Functional Requirement'],
    ['GFM', 'Copernicus Global Flood Monitoring'], ['GRD', 'Ground Range Detected (Sentinel-1 product)'],
    ['IoU', 'Intersection over Union'], ['JRC GSW', 'Joint Research Centre Global Surface Water'],
    ['KP', 'Khyber Pakhtunkhwa'], ['LIST', 'Luxembourg Institute of Science and Technology (GFM algorithm)'],
    ['OSM', 'OpenStreetMap'], ['PKT', 'Pakistan Standard Time (UTC+5)'], ['QC', 'Quality Control'],
    ['RTC', 'Radiometric Terrain Correction (terrain-corrected Sentinel-1 product)'], ['SAR', 'Synthetic Aperture Radar'],
    ['scSE', 'Concurrent spatial and channel squeeze and excitation (attention block)'],
    ['STAC', 'SpatioTemporal Asset Catalog'], ['TTA', 'Test-Time Augmentation'], ['UC', 'Use Case'],
    ['VV / VH', 'Vertical transmit with vertical / horizontal receive polarisation'],
  ], [1, 4]),
];

module.exports = { cover, front };
