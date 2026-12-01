const { h1, h2, h3, p, ul, tbl, fig, box } = require('./common');

module.exports = [
  // ================================================================ CHAPTER 1
  h1('Introduction', { key: 'ch_intro' }),
  h2('Project Overview'),
  p('ResQFlood is a decision-support system for flood response in Pakistan. Its input is a Sentinel-1 synthetic aperture radar (SAR) image with VV and VH polarisation, either uploaded by the user or fetched from the satellite archive at the moment of the request. ResQFlood finds the water in the image, separates new flood water from rivers, lakes and other water that is present in a normal year, reports the flooded area with a plain verdict, and passes the flood map to a routing module that finds roads which avoid the water. Detection works for any place in Pakistan; the routing and field modules are developed first for one pilot sector, Johi–Dadu in Dadu district, Sindh (67.35 to 68.05°E, 26.45 to 27.05°N, 3,653 km²), which the 2022 flood hit hard and for which every data layer is openly available.'),
  p('This report covers all of FYP-1. Iteration 1 (reported at the mid evaluation) built the training data. Iteration 2 trained and selected the detection model, wrapped it in a detector that handles real inputs, built the web application, tested the system on live satellite data across Pakistan and joined the road routing to the detected flood map. The report also answers each remark of the mid-evaluation committee ({sec:ch_feedback}).'),

  h2('Problem Statement', 'problem'),
  box('**Problem statement.** During a flood, disaster managers in Pakistan need, within hours, a reliable map of where the water is now (excluding water that is always there), a measure of how much land is flooded, and the roads that still reach affected settlements. Optical satellites are blocked by monsoon cloud, and published radar flood maps are either one-off archives (TU Wien 2022) or global products that are not linked to roads and cannot be run on an arbitrary image. ResQFlood addresses this by building an open, tested pipeline that detects flood water in any Sentinel-1 image of Pakistan, separates it from permanent and seasonal water, states how sure the result is, and computes flood-aware relief routes on the detected map.'),
  p('Three properties make the problem hard. Radar images carry multiplicative speckle and look dark over calm water, but also over smooth dry soil, sand and mountain shadow. Labels must match the radar acquisition in time and on the pixel grid, otherwise the model learns wrong water. And an honest evaluation needs test regions and dates that the model never saw, plus comparison with maps made by other systems.'),

  h2('Problem Context and Motivation'),
  p('The 2022 monsoon flood affected about 33 million people in Pakistan {cite:ndma2022}. In Dadu district alone, the TU Wien Sentinel-1 maps {cite:roth2023,tuwien_data} put 1,684 km² under water on 30 August, 1,986 km² on 8 September and 2,432 km² under water at least once during August and September. Gulsher Khan laid the 30 August map over OpenStreetMap {cite:osm}: 922.6 km of the district’s 4,665 km of roads, in 1,317 segments, and 49 bridges lie on flooded pixels (`DADU_DATA/08_Routing_and_CostGrid_Results`). A relief planner thinks in terms of “this road” and “that village”; the satellite delivers 20 m pixels. Closing that gap, quickly and with a stated level of confidence, is the purpose of ResQFlood.'),
  p('The users are district and provincial disaster management staff (DDMA Dadu, PDMA Sindh), NGO relief coordinators and, from FYP-2, field reporters. Most of them have no remote-sensing training, so the system must answer in plain words and show its evidence.'),

  h2('Project Vision'),
  p('A relief planner in any flood-hit district of Pakistan opens one page, chooses a place or uploads an image, and within a minute sees where the flood water is, how large it is, which roads it covers and which route avoids it, built only from open radar and map data, with the source date and the uncertainty of every result shown on the page.'),

  h2('Project Objectives', 'objectives'),
  p('The objectives were fixed at the proposal stage and refined after the re-defense. Each has a measurable target. {tab:objectives} gives the status at the end of FYP-1; the evidence for each status is in the section named in the last column.'),
  tbl('objectives', 'Project objectives, targets and status at the end of FYP-1', ['#', 'Objective', 'Measurable target', 'Status (evidence)'], [
    ['O1', 'Build a Sentinel-1 flood dataset for Pakistan with matched labels, permanent water separated and a geographic split', '≥ 500 matched chips; 0 time gap; no train/test overlap', 'Done: 542 matched + 558 extra chips, 17 overlapping chips removed ({sec:ch_data})'],
    ['O2', 'Train a flood segmentation model that beats threshold baselines on held-out regions', 'IoU ≥ 0.85 on held-out test, ≥ 0.88 on Dadu; higher than Otsu and tuned threshold', 'Done: 0.900 and 0.927; baselines 0.794 / 0.870 and 0.802 / 0.906 ({tab:baselines})'],
    ['O3', 'Make the detector usable on real inputs anywhere in Pakistan, with permanent water removed and a fallback', 'Verdict correct ≥ 95 % on held-out flood scenes, ≥ 90 % on dry and river-only scenes; every input type handled or refused with a reason', 'Done: 74/75, 48/50, 19/20; 100/100 edge cases ({sec:ch_eval})'],
    ['O4', 'Deliver a web application with upload, live satellite fetch, map view and downloads', 'All endpoints pass automated checks', 'Done: 53/53 web checks ({sec:webapp})'],
    ['O5', 'Compute flood-aware road routes on the detected flood map', 'Route with less flooded length than the shortest route, in the web app', 'Done for roads ({sec:routing}); boat paths are prototyped (FYP-2)'],
    ['O6', 'Crowd passability reports and an end-to-end district pilot', 'Report API with validation; 10 to 20 fixed pilot cases', 'Schema and targets ready; service in FYP-2 ({sec:ch_plan})'],
  ], [0.5, 3, 2.6, 3]),

  h2('Project Scope', 'scope'),
  p('The scope was narrowed at the re-defense to one routing pilot sector, and widened for detection during FYP-1 because the panel and the project title promise flood detection for Pakistan. {tab:scope} states the boundary plainly.'),
  tbl('scope', 'Scope of ResQFlood', ['In scope for FYP-1 (delivered)', 'Planned for FYP-2', 'Outside the project'], [
    ['Flood detection on any Sentinel-1 image of Pakistan (GeoTIFF, GRD .zip, PNG/JPG with a location, live pass)', 'Crowd passability reports: API, validation and review states', 'Water depth estimation'],
    ['Permanent and seasonal water separated (JRC); dry-season comparison', 'Boat least-cost paths in the web app', 'Flood forecasting (Google Flood Hub covers this)'],
    ['Verdict with four levels, km² figures, notes and warnings', 'District pilot with 10 to 20 fixed route cases', 'Optical images as model input (cloud blocks them in floods)'],
    ['Web app: upload, live fetch, map, PDF / GeoTIFF / GeoJSON', 'More flood events in training (2010, 2014, 2023 to 2025)', 'Flash floods in narrow KP valleys that end before a satellite pass'],
    ['Flood-aware road routing on the detected map (OSM roads)', 'Before-and-after model (two-image input)', ''],
  ], [3, 3, 2.5]),

  h2('Project Modules'),
  tbl('modules', 'ResQFlood modules, owners and status at the end of FYP-1', ['Module', 'Owner', 'Responsibility', 'Status'], [
    ['M0 Data acquisition and pre-processing', 'Hasan Altaf', 'Download, calibrate, filter, align, label, QC, split', 'Complete'],
    ['M1 SAR flood detection model', 'Hasan Altaf', 'U-Net training, model search, evaluation against baselines', 'Complete (model M2)'],
    ['M2 Detector and permanent-water filter', 'Hasan Altaf', 'Fusion, JRC water, dry-season check, verdict, input handling', 'Complete'],
    ['M3 Road routing', 'Gulsher Khan', 'OSM road graph, flood exposure, flood-aware route', 'District prototype + web app integration'],
    ['M4 Crowd passability reports', 'Haleema Naeem', 'Report schema, credibility rules, verification targets', 'Schema and targets ready; API in FYP-2'],
    ['M5 Boat path', 'Haleema Naeem', 'DEM cost grid and least-cost path', 'Prototype on Dadu data'],
    ['M6 Interface and integration', 'Haleema Naeem, Hasan Altaf', 'React web app, FastAPI service, Gradio backup app', 'Complete for detection and roads'],
  ], [2.6, 1.5, 3.2, 2.2]),

  h2('Stakeholders and User Classes'),
  ul('**Disaster managers (DDMA, PDMA, NDMA):** need a map, an area figure and one plain line about how sure the system is. They use the verdict, the map view and the PDF report.',
    '**Relief coordinators (NGOs):** need routes and the reason each one is suggested. They use the routing panel and the GeoJSON export in their own GIS.',
    '**Field reporters (FYP-2):** will send passability reports in Urdu, Sindhi or English.',
    '**Analysts and maintainers:** need documented formats, scripts that rebuild everything, and tests. They use the repository, the test suite and the reports in `runs/`.'),

  h2('Success Criteria', 'success'),
  p('The criteria in {tab:success} were fixed before the model was trained, with numeric targets. All targets were met on the final code (verification run of 23 November 2026).'),
  tbl('success', 'Measurable success criteria and measured results', ['#', 'Criterion', 'Target', 'Measured'], [
    ['S1', 'Matched TU Wien chips', '≥ 500, 0 time gap', '542, all matched'],
    ['S2', 'Label/radar agreement (water ≥ 2 dB darker)', '100 % or logged exclusion', '542/542'],
    ['S3', 'No geographic leakage', '0 overlapping footprints', '17 removed, 0 left'],
    ['S4', 'Flood IoU, held-out regions (75 scenes)', '≥ 0.85 and above baselines', '0.900'],
    ['S5', 'Flood IoU, Dadu district (36 scenes)', '≥ 0.88', '0.927'],
    ['S6', 'Verdict on dry-season scenes', '≥ 90 %', '48/50 (96 %)'],
    ['S7', 'Verdict on river-only scenes', '≥ 90 %', '19/20 (95 %)'],
    ['S8', 'Edge and failure cases handled', '100 % (no crash, correct refusal)', '100/100'],
    ['S9', 'Processing time for a 10 km × 10 km window', '< 60 s including download', 'median 36.9 s (44 live places)'],
  ], [0.5, 3.4, 2.4, 2.2]),

  h2('Constraints and Assumptions'),
  p('All training and inference run on a student laptop with an NVIDIA RTX 5060 (8 GB) through WSL Ubuntu, which is why chips are 512 × 512 pixels and stored as int16. Sentinel-1 data come from the Microsoft Planetary Computer {cite:planetary}, a third-party service; every download is cached so the system also works offline with saved passes. Label sources are limited to TU Wien for 2022 {cite:tuwien_data}, Sen1Floods11 for 2017 {cite:bonafilia} and the Copernicus GFM product {cite:gfm_data,salamon2021} for later years. JRC Global Surface Water {cite:pekel} covers 1984 to 2021.'),
  p('The team assumes that the TU Wien product is a reasonable reference label (its authors report agreement with Copernicus EMS maps of up to 80 % CSI {cite:roth2023}), that the γ⁰ and σ⁰ backscatter difference is small on the flat Indus plain, and that a split by 1° cells with a spatial buffer prevents leakage between neighbouring chips. The first assumption is tested in {sec:independent}, where the model is compared with maps that do not come from TU Wien.'),

  h2('Ethical, Legal and Inclusion Considerations'),
  p('Flood information affects safety, so every output is labelled as an automatic radar result to be confirmed on the ground, and pixels that cannot be judged are shown as “no data”, never as dry. All data are open; each licence is listed in {tab:datasets}. FYP-1 handles no personal data. The FYP-2 crowd report schema stores only the fields the system needs and hides phone numbers. Rural areas are thinly mapped in OSM and radar cannot judge some ground (TU Wien masks 52 % of Dadu’s pixels as hills, sand or shadow); ResQFlood marks such areas instead of presenting them as safe.'),

  h2('Organisation of the Report'),
  p('{sec:ch_lit} reviews the literature and states the research gap. {sec:ch_feedback} answers the committee’s remarks and describes the iterations. {sec:ch_req} gives the requirements and {sec:ch_design} the design as implemented. {sec:ch_data} documents the data sources, pre-processing and split. {sec:ch_impl} describes the model, the detector, the web application and routing. {sec:ch_eval} reports the testing procedure and all quantitative results. {sec:ch_pm} gives project management evidence, {sec:ch_plan} the FYP-2 plan, and {sec:ch_conc} concludes.'),

  // ================================================================ CHAPTER 2
  h1('Literature Review and Research Gap', { key: 'ch_lit' }),
  h2('Review Method'),
  p('The team searched IEEE Xplore, Google Scholar and the documentation of operational services for SAR flood mapping, flood datasets, permanent-water references, deep segmentation models, rescue routing and crowdsourced disaster information. A source was kept if it described a method or dataset that ResQFlood could use or had to be compared with, and if its claims could be checked against a paper, a dataset or a running service. Every citation was checked against the publisher’s page. The review is organised by the question each group of work answers for ResQFlood, and ends with a comparison ({tab:litcompare}) and the gap ({sec:gap}).'),

  h2('Mapping Flood Water in SAR Images'),
  h3('Thresholding'),
  p('Calm water reflects the radar pulse away from the sensor, so it appears dark. The simplest detector is a threshold on VV backscatter. Otsu’s method {cite:otsu1979} picks the threshold that best separates two classes in the histogram; it works when water and land are both well represented in the image and fails when one class is small. Split-based methods {cite:martinis2015,twele2016,chini2017} apply the threshold in tiles where both classes are present and are the basis of the DLR and LIST algorithms of Copernicus GFM. UN-SPIDER recommends a Lee speckle filter {cite:lee1980} before thresholding Sentinel-1 data {cite:unspider}. Thresholds are fast and need no training, but they confuse water with any other dark surface (dry smooth soil, sand, radar shadow) and give no measure of confidence.'),
  h3('Change detection and Bayesian methods'),
  p('Change detection compares the flood image with a reference image of the same place: flood is water that was not there before. The TU Wien algorithm {cite:bauer2022} models the expected backscatter of every pixel from a multi-year data cube and decides by Bayesian inference whether the new value is more likely water; it is one of the three algorithms of the Copernicus GFM product {cite:salamon2021}, which flags a pixel as flood when at least two of the three agree. These methods remove permanently dark ground well, but they need a long, consistent image archive for every pixel, which a district office cannot run itself.'),
  h3('Deep learning segmentation'),
  p('Sen1Floods11 {cite:bonafilia} showed that convolutional networks trained on Sentinel-1 chips can map flood water, and later work added attention and fusion blocks {cite:yadav2022}. The U-Net {cite:ronneberger}, an encoder-decoder with skip connections, is the most used architecture; it uses the shape and context of water bodies instead of single pixel values, which helps on rough water and flooded fields. Larger multi-event datasets such as MMFlood {cite:montello2022} exist, but Pakistan is represented only by 277 Sen1Floods11 chips from 2017. Published models are therefore trained mostly on other countries and are evaluated with random splits, which places neighbouring chips in both training and test sets and overstates accuracy.'),

  h2('Reference Data for Training and Testing'),
  p('The TU Wien maps of the 2022 Pakistan flood {cite:roth2023,tuwien_data} cover the whole event at 20 m from 10 August to 23 September 2022, but they were published without the radar images they came from. JRC Global Surface Water {cite:pekel} records, for every 30 m pixel, how often it was water between 1984 and 2021 and is the standard reference for permanent water. Copernicus GFM {cite:gfm_data} publishes a flood map for every Sentinel-1 pass since 2021, which makes it an independent reference for any date; UNOSAT {cite:unosat} and the Copernicus EMS rapid mapping activation EMSR629 {cite:emsr629} provide optical flood maps of the 2022 event made by analysts.'),

  h2('Operational Services'),
  p('Copernicus EMS produces analyst-made maps on request and GFM produces automatic maps for every pass. Both give flood extent only; they do not score roads, propose routes or accept field reports, and GFM is not designed to run on a user’s own image. Google Flood Hub forecasts river floods and sends alerts but does not map observed water. NDMA and PDMA situation reports {cite:ndma2022} are the main public source in Pakistan, but the data behind them are not released in a reusable form.'),

  h2('Relief Routing and Crowdsourced Information'),
  p('Road routing on a weighted graph uses Dijkstra’s algorithm {cite:dijkstra1959} or A* {cite:hart1968}. Ozkan et al. {cite:ozkan2019} compare A*, genetic algorithms and probabilistic roadmaps for rescue boats, and Xu et al. {cite:xu2022} plan rescue paths over trafficability grids where roads are missing. Both need a local flood layer and terrain as input, which they assume is given. Goodchild and Glennon {cite:goodchild} describe the value and risks of volunteered information in disasters, and Safariallahkheili and Malek {cite:safari2022} propose credibility scoring for flood reports, which informs Haleema Naeem’s report schema.'),

  h2('Critical Comparison'),
  p('{tab:litcompare} compares the main approaches on the questions that matter for relief work in Pakistan. A “–” means the work does not provide the capability.'),
  tbl('litcompare', 'Critical comparison of existing work against the needs of flood relief in Pakistan', ['Work', 'Method', 'Strength', 'Limitation for this use', 'Taken into ResQFlood'], [
    ['Otsu, fixed thresholds {cite:otsu1979,unspider}', 'Histogram threshold on VV', 'Fast, no training', 'Dark dry soil, sand and shadow read as water; no confidence', 'Baselines; fallback when the model is unavailable'],
    ['Split-based (DLR, LIST) {cite:martinis2015,chini2017}', 'Tile thresholds, region growing', 'Automatic, global', 'CSI 0.34 to 0.52 on EMSR629 areas ({tab:emsr})', 'Independent reference in testing'],
    ['TU Wien Bayesian {cite:bauer2022}', 'Data-cube change detection', 'Handles dark dry ground', 'Needs a long per-pixel archive; one-event release for Pakistan', 'Labels (2022); dry-season comparison idea'],
    ['Copernicus GFM {cite:salamon2021}', 'Ensemble of three algorithms', 'Every pass, global', 'Extent only; no routing; not runnable on own image', 'Independent reference for live tests'],
    ['Sen1Floods11, U-Net {cite:bonafilia,ronneberger}', 'Deep segmentation', 'Uses shape and context', '277 Pakistan chips (2017); random splits', 'Architecture; external test set'],
    ['Ozkan, Xu {cite:ozkan2019,xu2022}', 'Path planning', 'Rescue-specific costs', 'Assume a flood layer exists; other regions', 'Cost ideas for the boat module'],
    ['Goodchild, Safariallahkheili {cite:goodchild,safari2022}', 'Volunteered information', 'Ground truth from people', 'Needs credibility rules and a map to attach to', 'Report schema and credibility rules (FYP-2)'],
  ], [2.2, 1.6, 1.5, 2.4, 2.2]),

  h2('Research Gap', 'gap'),
  p('The comparison shows five gaps. Each is addressed by a specific part of ResQFlood and evaluated in a named section ({tab:gaps}).'),
  tbl('gaps', 'Research gaps and how ResQFlood addresses them', ['Gap', 'Evidence from the review', 'ResQFlood’s answer', 'Evaluated in'], [
    ['G1 No analysis-ready Sentinel-1 training set for the 2022 Pakistan flood', 'TU Wien maps released without radar chips; Sen1Floods11 has 277 Pakistan chips from 2017', 'Each TU Wien mask matched to its exact Sentinel-1 acquisition; 1,100 chips with QC', '{sec:ch_data}'],
    ['G2 Accuracy of published models is overstated by random splits and own-label testing', 'Random splits in most deep-learning papers; tests against the training label source only', 'Geographic split with Dadu–Johi held out; tests against GFM, UNOSAT and EMS maps of other systems', '{sec:independent}'],
    ['G3 Dark dry ground and permanent water are confused with flood', 'Threshold methods; TU Wien masks such ground as “cannot judge”', 'JRC permanent and seasonal water; dry-season comparison; verdict levels', '{sec:live}'],
    ['G4 No open tool runs on any radar input a district office has', 'GFM and EMS are products, not tools', 'Detector accepts GeoTIFF, GRD, PNG/JPG, live passes; refuses wrong inputs with a reason', '{sec:edge}'],
    ['G5 Flood maps are not linked to roads and relief routes in Pakistan', 'No service scores roads against an observed flood map', 'Flood-aware routing on the detected map in the web app', '{sec:routing}'],
  ], [2.4, 2.6, 2.8, 1.4]),

  h2('Research Findings and Design Decisions'),
  p('Where the literature did not settle a question, the team tested the options on ResQFlood’s own data and let the result decide. {tab:findings} lists the findings and the decisions they led to; the full decision register with alternatives is {tab:decisions}.'),
  tbl('findings', 'Research findings and the design decisions they led to', ['Finding (source)', 'Decision'], [
    ['Models need calibrated numeric bands with pixel labels {cite:bonafilia}', 'Input is VV and VH backscatter in dB from terrain-corrected GeoTIFFs; screenshots are never used for training'],
    ['TU Wien masks come from specific Sentinel-1 acquisitions {cite:roth2023}', 'Download the same acquisition for every mask (0 time gap)'],
    ['UN-SPIDER recommends Lee 7×7 {cite:unspider}; Lee preserves edges {cite:lee1980}. Measured: the same Otsu threshold matches the label better after Lee in 92 % of chips (median IoU 0.42 to 0.55)', 'Lee 7×7 on linear intensity is the model input; raw dB stored for comparison'],
    ['JRC: permanent = water in all 12 months or ≥ 80 % of observations {cite:pekel}', 'Permanent water never counts as flood; corridor water (≥ 25 %) is not counted by the verdict'],
    ['Random splits leak neighbouring chips', '1° cell geographic split, Dadu–Johi as test, spatial buffer'],
    ['Pretrained encoders and attention improve small-data segmentation {cite:he2016,roy2018}', 'U-Net with ImageNet ResNet-34 encoder and scSE blocks'],
    ['A model trained only on flood scenes calls every dark river a flood (seen in model M1, 213,404 false-alarm pixels on dry validation chips)', 'Dry-season and pre-flood chips added; false-alarm pixels fell to 10,695 (M2, {tab:leaderboard})'],
    ['Change detection removes permanently dark ground {cite:bauer2022}', 'Live mode compares with a dry-season image of the same orbit; flood must be ≥ 1 dB darker'],
  ], [4.5, 4]),

  // ================================================================ CHAPTER 3
  h1('Response to Mid-Evaluation Feedback and Iteration Plan', { key: 'ch_feedback' }),
  h2('Mid-Evaluation Feedback'),
  p('The FYP committee sent the supervisor’s mid-evaluation feedback on 4 November 2026. It recognised a clear problem statement, a logical architecture and a working prototype. It asked for quantitative results with baselines, documentation of the data source, pre-processing, split and testing procedure, edge-case and failure testing with stated limitations, proof of implementation, and that every member can explain the whole system. For the report it asked for consistent formatting, complete references, a clear problem statement with objectives and scope, a literature review that identifies the gap, a detailed methodology, diagrams that match the implemented system, and a similarity check.'),
  h2('Action Register', 'register_sec'),
  p('{tab:register} takes each remark in turn and states what was done and where the evidence is.'),
  tbl('register', 'Action register for the mid-evaluation remarks', ['#', 'Remark', 'Action taken', 'Evidence'], [
    ['P1', 'No quantitative results (accuracy, precision/recall, alert latency)', 'IoU, F1, precision, recall, verdict accuracy and CSI on every held-out set; processing time and data age measured', '{sec:metrics}, {tab:detector}, {tab:latency}'],
    ['P2', 'No baseline comparison', 'Otsu and tuned VV threshold on the same held-out scenes; three Copernicus algorithms on the same pass', '{tab:baselines}, {fig:baselines}, {tab:independent}'],
    ['P3', 'Dataset or sensor source not documented', 'Every source with sensor, product, dates, licence and role; acquisition matching described', '{tab:datasets}, {sec:ch_data}'],
    ['P4', 'Testing procedure not documented', 'Test levels, environment, procedure and pass rules written out; scripts named', '{sec:teststrategy}, {tab:testlevels}'],
    ['P5', 'Testing only in controlled conditions; no edge or failure cases', 'Live satellite passes from 44 places and 19 real floods; 100 edge and failure cases; every wrong answer explained', '{sec:live}, {sec:edge}, {sec:wrong}'],
    ['P6', 'Some members could not justify design choices', 'Decision register with alternatives and evidence; module walkthrough and question bank for all members', '{tab:decisions}, {sec:walkthrough}'],
    ['P7', 'Demo video or logs as proof', 'Execution logs and screenshots; demo script for the recorded video', '{sec:logs}, {sec:demo}, {fig:shot_live}'],
    ['P8', 'All members explain the full system', 'Walkthrough of every module in plain language, shared by the team', '{sec:walkthrough}'],
    ['P9', 'Report limitations', 'Known limits stated as scope with evidence and the planned extension', '{sec:limits}'],
    ['R1', 'Formatting inconsistencies, figure and table numbering, captions', 'Report generated from one source: chapter-based numbering, captions under figures and above tables, lists of figures and tables', 'Front matter'],
    ['R2', 'Grammatical errors', 'Text proof-read; one style throughout', 'Whole report'],
    ['R3', 'Complete and correct references', 'IEEE style, numbered by first citation, with DOI or URL and access date; every entry cited in the text', 'References'],
    ['R4', 'Clear problem statement, objectives and scope', 'Boxed problem statement; objectives with targets and status; scope table', '{sec:problem}, {tab:objectives}, {tab:scope}'],
    ['R5', 'Literature review descriptive, no research gap', 'Review organised by question; critical comparison; five gaps mapped to the solution and its test', '{tab:litcompare}, {tab:gaps}'],
    ['R6', 'Methodology lacks dataset, design decisions and testing detail', 'Data chapter, decision register, training settings, testing chapter', '{sec:ch_data}, {tab:decisions}, {tab:train}, {sec:ch_eval}'],
    ['R7', 'Diagrams should match the implemented system', 'Architecture, use case, detector flow and live sequence redrawn from the running code', '{fig:arch}, {fig:usecases}, {fig:detflow}, {fig:liveseq}'],
    ['R8', 'Check similarity before submission', 'Report text written by the team; similarity check with the university tool before submission', 'Anti-plagiarism statement'],
  ], [0.5, 2.6, 3.6, 2.2]),

  h2('Earlier Feedback'),
  p('The re-defense panel approved the project with one open comment, that the evaluation plan was ambiguous. The measurable plan written for the mid report (targets per check, fixed before training) was applied in FYP-1; its results are {tab:success} and {sec:ch_eval}. Earlier requests (one verified pilot sector for routing, real local data behind every module, measured baselines, checked citations) remain met.'),

  h2('Iteration Strategy and Iterations Completed'),
  p('ResQFlood is built in short iterations, each ending with a measurable result that the next one uses. {tab:iterations} lists the iterations of FYP-1 with the dates recorded in the repository and in the saved result files.'),
  tbl('iterations', 'Iterations completed in FYP-1', ['Iteration', 'Dates', 'Output', 'Evidence'], [
    ['1. Data and pre-processing', '13 to 22 Oct 2026', '1,100 chips, manifest, splits, pre-processing report', 'commits b0568fc, 4db824b, 1c37f7a'],
    ['2a. Model training and selection', '18 to 19 Oct 2026', 'U-Net runs M1, M2 (5 variants); model M2 selected', 'commits 5ef1525, 86fe92a; `runs/leaderboard.csv`'],
    ['2b. Detector hardening, edge cases, web app', 'to 16 Nov 2026', 'Input checks, fallback tuning, FastAPI + React page', '`runs/M2/edge_cases`, `scripts/web_api_test.py`'],
    ['2c. Improvement trials', '19 to 20 Nov 2026', 'Seed ensemble, terrain check, Pakistan-wide models M3a to M3d; M2 kept', '`docs/PAKISTAN_WIDE_MODEL_PLAN.md`'],
    ['2d. Live satellite data', '20 Nov 2026', 'Live Sentinel-1 fetch, dry-season rule, live tests, test report', '`runs/M2/live_test`, `docs/TEST_REPORT.md`'],
    ['2e. Integration', '23 Nov 2026', 'Verdict levels, map view, downloads, routing on the detected map', '`runs/M2/live_test/levels_*`; 53/53 web checks'],
  ], [2.4, 1.6, 3.2, 2.4]),

  h2('Work Breakdown and Responsibilities'),
  tbl('work', 'Work breakdown and ownership in FYP-1', ['Member', 'Owned modules', 'FYP-1 work'], [
    ['Hasan Altaf', 'M0, M1, M2, service', 'Dataset audit and build; Lee/dB pipeline; labels and QC; geographic split; U-Net training and model search; detector (fusion, permanent water, fallback, verdict levels); input handling; live Sentinel-1 fetch; FastAPI service; verification, edge-case and live tests'],
    ['Gulsher Khan', 'M3', 'OSM extraction for Dadu (5,248 roads, 268 bridges, 782 places); road graph (52,615 nodes); flood exposure of roads on 30 Aug 2022; shortest and flood-aware route prototype (Johi to Dadu); routing engine used by the web app'],
    ['Haleema Naeem', 'M4, M5, M6', 'Crowd report schema bound to OSM road ids; verification targets (49 flooded bridges, 550 blocked-candidate segments); Copernicus DEM; boat cost grid and least-cost path; React interface design'],
  ], [1.4, 1.6, 6]),

  h2('Progress Against Plan'),
  tbl('progress', 'Final FYP-1 deliverables planned at the mid evaluation and their status', ['Planned deliverable', 'Status', 'Result'], [
    ['U-Net trained and compared with threshold baselines on held-out regions', 'Done', 'IoU 0.900 vs 0.870 and 0.794 ({tab:baselines})'],
    ['Detector with fallback and permanent-water removal', 'Done', '99/99 verification checks'],
    ['Interface that accepts SAR GeoTIFF and PNG', 'Done, extended', 'Also GRD .zip, live passes, map, downloads'],
    ['10 to 20 fixed sector route cases', 'Partly', 'Johi to Dadu case and web routing on any result; fixed case set in FYP-2'],
    ['Crowd report endpoint', 'Moved to FYP-2', 'Schema and targets ready; endpoint built with the routing module that reads it'],
  ], [3.8, 1.4, 3.6]),

  h2('Deviations and Recovery'),
  p('Three changes to the plan improved the result. First, the detection scope grew from the pilot sector to the whole of Pakistan, with live satellite tests in every province ({sec:live}), because the project promises country-wide detection. Second, four Pakistan-wide model candidates were trained on newer data; none beat M2 against optical references, so M2 was kept and the experiment is reported as evidence for the choice ({sec:m3}). Third, the crowd report endpoint moved to FYP-2 so that it is built together with the routing module that consumes it; the schema and verification targets are ready.'),
];
