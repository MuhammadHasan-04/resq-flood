# Final FYP-1 evaluation: demo checklist and prepared answers

Every number below was measured with model M2 on the project laptop (RTX 5060, WSL); the checks were re-run on
20 November 2026 on the final code. The full list of every test case with the expected and the actual answer is
`docs/TEST_REPORT.md` (built by `scripts/make_test_report.py`). Other sources: `runs/M2/verification/VERIFICATION_REPORT.md`,
`runs/M2/edge_cases/EDGE_CASE_REPORT.md`, `runs/M2/checks/`, `runs/M2/live_test/`.

## 1. Before the panel arrives

| # | Do this | Expected |
|---|---|---|
| 1 | Laptop on mains power, WSL started | |
| 2 | `bash scripts/start_web_app.sh` (inside WSL) | prints `GPU available: True`, then "Uvicorn running on http://0.0.0.0:8000" |
| 3 | Open http://localhost:8000 and click **Flood Detection** | badge "Model ready · GPU" |
| 4 | In a second WSL terminal: `python scripts/web_api_test.py` | `44/44 web checks passed` (about 75 seconds) |
| 5 | Keep `outputs/DEMO_IMAGES` open in File Explorer | files to upload by hand |
| 6 | Optional backup interface: `python app/flood_app.py --model runs/M2/best_model.json` | http://localhost:7860 |
| 7 | The evening before: `python scripts/prefetch_live.py --flood-demos` (inside WSL, about 30 min) | every place gets its newest pass, dry-season image and optical picture saved in `outputs/LIVE_FETCH` |

No internet is needed for uploads in Pakistan: the JRC water tiles for the country are on disk. The live satellite
tab needs internet for NEW passes; without internet it uses the newest saved pass of the chosen place and says so
(tested by switching the connection off in software, 20 Nov).

## 2. Demo order (about 8 minutes)

| Step | Action on the Flood Detection page | What to say |
|---|---|---|
| 1 | Prepared scene **A dadu flood** | Real Sentinel-1 image of Dadu, 8 Sep 2022. Verdict, flooded area, share confirmed by both methods. The uploaded image is shown beside the flood map; switch the three views. |
| 2 | Prepared scene **B flood and river** | Flood is red, the Indus is blue. Permanent water is never counted as flood. |
| 3 | Prepared scene **C river only same place april** | The same place in April: only the river, so NO FLOOD DETECTED. |
| 4 | Upload `03_png_type_coordinates/J_png_flood_typed_corners.png`, type `67.82446 26.64376 67.91662 26.73592` | A PNG has no coordinates, so they are typed. The single-polarisation model is used. |
| 5 | Same PNG, type the corners in the wrong order `26.64376 67.82446 26.73592 67.91662` | The detector notices latitude and longitude were swapped, corrects them and shows a warning. |
| 6 | Upload `05_pre_flood_comparison/O_flood_no_location.png` with `O_flood_no_location_before.png` as pre-flood image | No coordinates at all: the pre-flood image tells normal water from flood. |
| 7 | Upload `06_invalid_inputs/Q_optical_colour_photo.jpg` | Refused with the reason: the detector reads radar, not colour photos. |
| 8 | Upload A, E, Q and J together | A batch: each image gets its own tab and its own answer. |
| 9 | Prepared scene **I full Dadu district** (takes about 40 s) | A whole district scene, 2,228 km² flood. Start it and keep talking. |

If the panel hands over its own file, upload it as it is. Every supported and unsupported type has been tried
(section 4).

### Live satellite part (tab "Fetch from the satellite (Sentinel-1, live)", about 4 minutes)

| Step | Action | What to say |
|---|---|---|
| L1 | Place **Dadu**, press **Show satellite passes** | The list comes from the satellite archive right now: date and time (PKT), satellite, orbit, how old. |
| L2 | **Fetch and detect** (newest pass, optical picture and dry-season image ticked) | The window is downloaded now, the model runs: NO FLOOD in the dry season. Radar, flood map and the optical photo of the same area side by side. |
| L3 | Place **Manchar Lake** or **Tarbela Dam** | A large lake: shown blue as permanent water, not flood. |
| L4 | Place **Skardu** or **Jhal Magsi** | Sand and bare soil look dark like water to radar; the dry-season image shows it was already dark, so it is shown brown and not counted. |
| L5 | Other place, type `30.635, 71.821`, set **Passes up to** 10 Sep 2025, Show satellite passes, choose **9 Sep 2025, 06:08 PKT** | A real flood (Punjab, 2025, a year the model never saw): FLOOD DETECTED, about 66 km². |
| L6 | Let a panel member name any place | Type its latitude, longitude. A new place takes about 15 to 60 s to download. |

## 3. Results to quote

| Question | Measured answer |
|---|---|
| Accuracy on held-out regions | 75 scenes: verdict 74/75, flood IoU 0.900, precision 0.932, recall 0.964 (target IoU ≥ 0.85) |
| Accuracy on the Dadu / Johi pilot | 36 scenes: verdict 35/36, flood IoU 0.927 (target ≥ 0.88) |
| Flood next to a river or lake | 12/12, IoU 0.901 |
| Small floods (1 to 10 % of the image) | 10/11, IoU 0.699 |
| Dry season, no flood | 48/50 correct, 0.66 % false-flood pixels |
| Rivers and lakes only (April 2022) | 19/20 correct |
| Flood image with a pre-flood image | 19/20 correct; a pre-flood image compared with itself: 20/20 NO FLOOD |
| PNG/JPG or VV-only input | 74/75 on held-out regions, IoU 0.895; Dadu 35/36, IoU 0.927 |
| Baselines on the 28 hand-labelled chips | Otsu 0.12, fixed −18 dB 0.21, pixel model 0.22 (from the saved pre-processing report) |
| Same result twice? | Pixel-identical when run twice |
| Speed | about 1.4 s for a 512 × 512 image, about 41 s for the whole Dadu district, on the laptop GPU |
| Without a GPU | Works on CPU; one 512 × 512 image took about 1 s of detection time in the CPU test |
| Total checks | 99/99 verification checks, 100/100 awkward-input cases, 19/19 demo cases, 44/44 web-service checks (re-run 20 Nov) |
| Live satellite, dry season, 44 places in every province (Nov 2026) | 42/44 NO FLOOD as expected (with the dry-season image); 37/44 without it |
| Live satellite, real flood passes 2024 / 2025, Sindh and Punjab | 12/12 FLOOD; agreement with Copernicus's map of the same pass CSI 0.81 on average |
| Live satellite, real flood passes in Balochistan (2022, 2024) | 5/5 FLOOD |
| Live satellite, Indus at D.I. Khan in flood (KP, 2022 and 2025) | water mapped correctly (CSI 0.49 to 0.69 vs Copernicus) but verdict NO FLOOD: the water is inside the river's normal monsoon corridor, which the verdict does not count |
| Unseen flood year 2025 (239 chips, mostly Punjab) | 226/239 correct, IoU 0.825 |
| Independent optical map, Dadu 31 Aug 2022 | CSI 0.803, precision 0.97 |

## 4. "What if I give it …" (all tried, see the edge-case report)

| Input | What happens |
|---|---|
| GeoTIFF in dB, dB × 100, linear, 16-bit numbers, float64, compressed, UTM or Web Mercator | Units and projection are detected; same verdict |
| VV and VH as two files, in any upload order | Paired by file name |
| Two bands or files with no VV / VH names, in the wrong order | Order is checked from the data and corrected with a warning |
| Only one band (VV) | Single-polarisation model and its own settings |
| Sentinel-1 GRD `.zip` as downloaded | Calibrated with its own table and georeferenced |
| PNG, JPG (even quality 10), BMP, WEBP, 16-bit, palette, CMYK, with transparency | Works |
| File name with spaces or Urdu letters, upper-case extension, wrong extension | Works |
| GIF, PDF, Word, text file, file with no extension | Refused: unsupported type |
| Colour photo, 4-band optical raster, blank image, all no-data, constant image | Refused with the reason |
| A label (ground-truth) file from a `labels` folder | Refused: it is a label file, upload the chip from the `sar` folder |
| Truncated or corrupted file, 0-byte file, broken zip, zip that is not Sentinel-1 | Refused with the reason, no crash |
| Image smaller than 32 × 32 pixels | Refused: too small to analyse |
| Location typed as text, 3 numbers, west larger than east, latitude 95 | Refused with the expected format |
| Latitude and longitude swapped | Corrected with a warning |
| Corners 20° apart, or 1 m apart, or pixel size 0, negative or 5000 m | Refused with the computed pixel size |
| Location outside Pakistan | Answers with a warning that the model was trained on Pakistan |
| No internet and no water tile for the place | Answers, says permanent water was not removed, no hang |
| Pre-flood image that is corrupted, a colour photo, or from another place | Ignored with a warning; the flood image is still analysed |
| Pre-flood image identical to the flood image | NO FLOOD DETECTED (nothing new) |
| Model file missing or corrupted | Starts in backup mode, every result is labelled "fallback only" |
| Many files at once, two files with the same name, a bad file in the batch | Each gets its own answer |

## 5. Questions the panel may ask

**Which model is this, and was it retrained for the demo?**
Model M2: a U-Net with a ResNet-34 encoder, trained in October on 379 flood chips plus dry-season and weak-label
chips. It was not retrained. Only the input checks around it changed.

**Why two methods?**
The U-Net is the main detector. A radar-darkness threshold runs beside it. A pixel is flood when the model is
confident, or when the model is fairly sure and the threshold agrees. If the model cannot load, the threshold runs
alone and the result says so.

**How do you know a river is not a flood?**
Permanent water comes from 38 years of JRC Global Surface Water, or from a pre-flood image of the same place. It is
drawn blue and never counted. Scene C shows the same place in April with NO FLOOD.

**Is the test data separate from the training data?**
Yes. The split is geographic, by 1° cells. Dadu and Johi were reserved for testing before any training, and 17
training chips next to test or validation chips were removed.

**How were the thresholds chosen?**
On the validation split only (`scripts/tune_detector.py`). The test sets were never used for a decision.

**What changed since the mid evaluation?**
Iteration 2 is delivered: the trained model, the fused detector with permanent and seasonal water, the verification
suite, and the web app that runs the model.

**Is the satellite data really fetched live?**
Yes. The page asks the Microsoft Planetary Computer catalogue for the passes over the place at the moment of the
click and downloads only that window of the newest one. Sentinel-1 passes over a place every 3 to 12 days, so
"newest" is the latest pass that exists, not a picture of this minute. The terrain-corrected product (the one the
model learned from) is ready 2 to 3 days after the pass; the raw product a few hours after it, and its position is
corrected automatically against the terrain-corrected pass of the same orbit.

**Does it work for all of Pakistan?**
It runs on any place in Pakistan. Tested live on 44 places in every province and on 19 real flood passes in Sindh,
Punjab, Balochistan and Khyber Pakhtunkhwa (`docs/TEST_REPORT.md`). Flash floods in narrow KP valleys usually pass
before a satellite does: over about 450 passes at five KP towns, Copernicus also mapped almost no flood there.

**Why does it need a dry-season image?**
Dry sand, smooth bare soil and mountain shadow are as dark as water on radar. A flood is NEW water, so the ground
must be darker than in the dry season. This is the rule Copernicus / TU Wien use; it removed 5 of 7 false alarms in
the live test and missed none of the real floods.

**What does IoU 0.90 mean?**
Of all pixels that either the model or the reference calls flood, 90 % are called flood by both.

## 6. Scope to state plainly if asked

- Backup mode (no model) is weaker: flood scenes 66/75, dry season 43/50, river-only 18/20. It exists so the system
  still answers and labels itself.
- A PNG/JPG without a location and without a pre-flood image cannot have its rivers removed. The result says so.
- A grey picture that is not radar cannot be told from a radar quick-look. Colour pictures are refused.
- The external Sen1Floods11 2017 set (other region, year and labelling) scores 16/28, IoU 0.19. The model is
  validated for the 2022 Indus floodplain; more regions and seasons are planned training data.
- Flooded vegetation and flooded streets are not dark in radar, so any radar method under-detects them.
- Routing on the model output, crowd reports and boat routing are FYP-2 work. The Routing page of the web app still
  runs the proof of concept shown at the defense.

## 7. If something fails during the demo

| Symptom | Action |
|---|---|
| Badge says "Detection service offline" | Check the WSL terminal, restart `bash scripts/start_web_app.sh`, press Reconnect |
| Badge says "Backup mode" | The model file was not found; say so, results are labelled fallback |
| Page looks frozen on a big scene | The whole-district scene takes about 40 s; small images about 1.4 s |
| Web page will not load at all | Use the Gradio interface on port 7860; it uses the same detector |
| Live tab says "No connection to the satellite catalogue" | The saved pass is used automatically; say the internet is down and show a saved place |
| A new place downloads slowly | Choose the 10 km area; or show a place saved by `prefetch_live.py` |
