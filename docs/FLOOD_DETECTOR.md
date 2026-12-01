# ResQFlood flood detector: how it decides, how it was verified, how to run it

## Decision pipeline (resqflood/detect.py)
1. **Input** (`resqflood/sar_io.py`). Accepted:
   - Sentinel-1 GeoTIFF: VV+VH in one file, or two files named …VV… / …VH…. Values may be linear, dB, dB×100 or 16-bit DN.
   - PNG/JPG radar quick-look, located by typed corners `W S E N`, a centre point `lat, lon`, a `.pgw` world file or `<name>.bbox.txt`.
   - Everything is resampled to the 20 m training grid.
   - Optical / colour / multispectral images and empty images are rejected with an explanation.
2. **Radar preparation**: Lee 7×7 speckle filter in linear units, then dB.
3. **Two water detectors**
   - **U-Net** (primary): water probability, with 8-view test-time augmentation and sliding 512 px windows for large scenes.
   - **Fallback**: a radar-darkness threshold on VV (Lee), tuned on validation data. If the model cannot be loaded or fails, the fallback runs alone and the result says *fallback only*.
4. **Fusion**: a pixel is FLOOD if the U-Net probability ≥ `t_high`, or if it is ≥ `t_low` *and* the fallback agrees. "Confirmed by both" is reported separately.
5. **Normal water is never flood**
   - **Permanent water** (blue) comes from JRC Global Surface Water: water all 12 months, or ≥ 80 % of observations since 1984. This needs a location; tiles anywhere in the world are downloaded automatically. Water in an optional **pre-flood image** of the same area also counts as permanent.
   - **Seasonal / river-corridor water** (cyan): areas that are wet part of the year (JRC occurrence ≥ `seasonal_occ`). It is shown as its own class only because validation showed this costs no flood accuracy.
6. **Verdict**: the detector counts flood outside permanent water, the riverbank buffer and the normally-wet zone (JRC occurrence ≥ `verdict_seasonal_occ`), ignoring specks smaller than `min_blob_px`. It answers "FLOOD DETECTED" if that flood covers ≥ `min_frac` of the image or ≥ `min_km2`.
7. **Verdict level** (added 23 Nov 2026, `verdict_level()`): the yes/no verdict above, and every test built on it, is
   unchanged. For people, the result also carries one of four levels with a one-line reason:

   | Level | When | Why |
   |---|---|---|
   | FLOOD DETECTED | verdict yes, counted flood ≥ 5 km² or ≥ 8 % of the image | clear flood |
   | SMALL FLOOD - CHECK | verdict yes, counted flood < 5 km² and < 8 % | just above the limit: a small flood, or standing water in fields (Johi and Jacobabad in the November live test) |
   | RIVER IN HIGH FLOOD | verdict no, but ≥ 5 km² and ≥ 4 % of the image is water inside the river's monsoon corridor | a river spread over its flood plain (Indus at D.I. Khan, 2022 and 2025) |
   | NO FLOOD DETECTED | otherwise | |

   Effect on the live tests (`runs/M2/live_test/levels_*`): 44 dry-season places, 42 NO FLOOD and Johi / Jacobabad
   now SMALL FLOOD - CHECK instead of a plain FLOOD; 12/12 Sindh/Punjab floods FLOOD DETECTED; D.I. Khan 2022 and
   2025 RIVER IN HIGH FLOOD (8.1 and 7.1 km² in the corridor) instead of NO FLOOD; Balochistan 4 FLOOD DETECTED and
   Jhal Magsi 2022 SMALL FLOOD - CHECK. Unit tests: `tests/test_verdict_levels.py`.

All thresholds are chosen by `scripts/tune_detector.py` on validation data only:
- validation chips from the flood season;
- dry-season validation chips;
- April 2022 river/lake scenes from validation areas.

They are stored in `<model>/detector.json`, and the model weights are never changed.

## Single-polarisation input (VV-only GeoTIFF, every PNG/JPG)
- A PNG/JPG is one grey band, so the radar VH band is missing. VH is approximated as VV minus the mean VV/VH ratio of the training data.
- Such input gets its **own detector settings** (`params_vv_only` in `detector.json`), tuned on the same validation scenes with VH removed.
- Optionally it also gets its **own U-Net** (`checkpoints_vv_only`), fine-tuned from M2 on VV-only chips (`train_unet.py --single-pol --init ...`).
- Dual-polarisation (VV+VH) input is not affected: it keeps the M2 U-Net and its own settings.

## Inputs accepted
- GeoTIFF (linear, dB, dB×100, uint16 DN; any CRS; 1 or 2 bands; separate VV/VH files).
- **Sentinel-1 GRD product .zip (SAFE)** as downloaded from the Copernicus Data Space:
  - the measurement tiffs are calibrated to sigma0 with the product's own calibration table;
  - they are georeferenced from the ground control points.
- PNG/JPG with corners, a centre point, a world file or `<name>.bbox.txt`.
- Rejected with a message: optical/colour images, multispectral rasters, empty, corrupted or unknown files.
- Images with large no-data parts: the model only runs on the bounding box of the valid pixels.

## Input checks (added November 2026, before the final FYP-1 evaluation)
Each rule answers a mistake a user or examiner can make. Every case is in `scripts/edge_case_test.py`.

| Situation | What the detector does |
|---|---|
| Two bands or two files with no VV / VH names, stored as VH, VV | Checks the order from the data (VH is several dB weaker than VV), swaps them and shows a WARNING. Named bands and files are trusted. |
| Corners typed as south west north east, or a centre typed as lon, lat | If the typed reading is outside Pakistan and the swapped one is inside, it uses the swapped reading and shows a WARNING. |
| Corners or pixel size that give pixels under 2 m or over 500 m | Refused with the computed pixel size in the message. Above 60 m it runs with a "coarse image" WARNING. |
| Location outside Pakistan | Runs, with a WARNING that the model was trained on Pakistan floods. |
| No JRC tile on disk and no internet | Runs without permanent-water removal and says so. A download that does not start within 20 s is skipped, and `RESQ_OFFLINE=1` turns downloads off. |
| Pre-flood image that is unreadable, a colour photo, a different size, or from another area (under 20 % overlap) | The pre-flood image is ignored with a WARNING and the flood image is still analysed. |
| Image smaller than 32 × 32 pixels | Refused: too little context for the Lee filter and the U-Net. |
| VV and VH files of different size | VH is ignored with a WARNING (single-polarisation mode). |
| A label / mask file (for example `01_chips/<dataset>/labels/<chip>.tif`, same name as the radar chip) | Refused with a message that names the `sar` folder. Before, it was reported as an optical image. |
| Two uploads with the same file name | Both are analysed (the second is renamed `<name>_2`). |
| PNG/JPG of something that is not radar (a grey photo) | Cannot be detected. Every PNG/JPG result carries the note "assumed to be a grey Sentinel-1 radar image". |

## Fallback-only mode (model missing, corrupted, or failing)
- The detector starts anyway and labels every result "fallback only (radar threshold)".
- A radar threshold alone cannot tell dry sand bars from water, so this mode uses a stricter threshold (−16 dB) and a
  wider riverbank buffer (4 px). Both were chosen on validation data only (`FALLBACK_ONLY_PARAMS` in `detect.py`).
- Measured on held-out data: flood scenes 66/75, dry season 43/50, river-only April scenes 18/20
  (validation: 48/71, 48/52, 10/10). With the U-Net the same sets give 74/75, 48/50 and 19/20.
- With no model folder at all, Otsu may only make the threshold stricter than the default, never looser. Before this
  rule, dry land was split into two halves and the darker half was reported as flood.

## Improvements tried in November 2026 (kept only if not worse)
Both were judged on the validation split only, then checked on the held-out test sets. M2 stays the model.

| Improvement | Result on validation | Held-out test | Decision |
|---|---|---|---|
| Average of three trained copies (seeds 42, 7, 123), re-tuned | flood IoU 0.7496 vs 0.7527; flood / no-flood 93.3 % vs 94.3 % (balanced) | IoU 0.901 vs 0.900; Dadu 0.927 vs 0.927; external 2017 0.166 vs 0.187 | Not used: no gain, three times slower |
| Terrain check: ignore water more than X m above the nearest river (`resqflood/hand.py`) | no limit improved validation; 7 m and below remove real flood (5 m: IoU 0.757, 3 m: 0.682) | 10 m or more: unchanged; 5 m: 0.896 | Off. Code kept for hilly areas (`hand_max_m` in detector.json) |

Why the terrain check does not help here: M2's remaining false alarms are in dry desert scenes with no mapped
river within 15 km, where no height above a river can be measured, and the Indus floodplain is flat (0 to 6 m above
the river). Reports: `runs/M3_candidates/hand_eval_M2/HAND_REPORT.md`, `runs/M3_candidates/ensemble3/detector_eval/`.
The third improvement, training on more flood events, is planned for FYP-2 (`docs/FYP2_MORE_FLOOD_EVENTS_PLAN.md`).

## Web app
`resqflood/api/detect_api.py` exposes the same detector to the React prototype (`../resqflood-prototype`), whose
Flood Detection page uploads images and shows the verdict, areas, maps and notes. See `docs/WEB_APP.md`.

## Data used to check the "river only / no flood" case
- 282 dry-season (Jan–May 2022) Sentinel-1 RTC scenes at training, validation and test locations, labelled from 38 years of JRC history:
  - water where JRC shows permanent water;
  - not water where it has never been water;
  - ignored where it is uncertain.
- 30 April 2022 scenes of river and lake locations, used as the river-only scenario test.
- M2 is trained with the dry-season training scenes (`--include-dry`), so it learns that dark dry ground and riverbeds are not water.

## Verification
- `runs/<model>/detector_eval/DETECTOR_REPORT.md`: pixel accuracy (flood IoU) and flood/no-flood accuracy on every held-out set, compared with the U-Net alone, a strict AND of both methods, and the fallback only.
- `scripts/acceptance_test.py`: the demo pack (`outputs/DEMO_IMAGES`, 19 cases) with expected answers. This is the same check as the app's "Demo set" tab.
- `scripts/full_verification.py`: 99 checks over every scenario, input format and invalid input.
- `scripts/edge_case_test.py`: 100 awkward inputs (odd formats, wrong coordinates, broken files, bad pre-flood images,
  missing or corrupted model, no GPU, mixed batches) with internet access switched off. Report in
  `runs/<model>/edge_cases/EDGE_CASE_REPORT.md`.
- `scripts/web_api_test.py`: 44 checks against the running web service with real uploads.
- `scripts/test_cases.py`: a visual sheet of held-out chips.
- `tests/`: unit tests, including "river only → NO FLOOD", "flood next to river → FLOOD" and "no model → fallback only".

## Known limits (stated honestly)
- **PNG/JPG without location or pre-flood image**: permanent water cannot be separated, so all water counts as possible flood. The app says so.
- **PNG/JPG inputs**: they carry only one polarisation, so VH is approximated. GeoTIFF VV+VH is always more accurate. Section 8 of the verification measures this case separately.
- **A grey picture that is not radar** (a black-and-white photo, a grey optical image): it cannot be told apart from a radar quick-look and gets an answer. Colour images are refused.
- **Fallback-only mode**: less accurate than the fused detector, mainly on river beds (see the numbers above).
- **Optical imagery** (Google Earth, Sentinel-2, Landsat): not supported by design. Radar sees through monsoon clouds.
- **Mountains and sandy deserts** (northern KP, Gilgit-Baltistan, Thar, Cholistan, western Balochistan) are not in the training data:
  - radar shadow and dry sand look dark like water, so false alarms are possible there;
  - the model is validated for the Indus floodplain.
- **Raw GRD** is not terrain-corrected. That is fine on the plains; in mountains, use a terrain-corrected (RTC) product.
- **Other countries / years**: the Sen1Floods11 2017 Punjab/KP hand-labelled set is much harder (flood IoU ≈ 0.18 with M1): small rivers, different processing, hand labels.
- **Flooded vegetation and urban flooding**: these do not look dark to radar, so any radar method under-detects them.
