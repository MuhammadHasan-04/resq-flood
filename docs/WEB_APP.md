# ResQFlood web app: flood detection in the browser

The React prototype shown at the defense (`../resqflood-prototype`) now runs the trained model. Its **Flood
Detection** page sends the uploaded images to a small service in this repo, which uses the same detector as the
Gradio interface and the test scripts.

```
browser (React page)  ──upload──►  resqflood/api/detect_api.py  ──►  App.run_scene  ──►  FloodDetector (M2 U-Net + fallback)
                      ◄─verdict, areas, notes, maps (PNG)──
```

## Start it

One command starts the service and serves the web pages. The model needs the torch environment, so it runs in WSL.

```bash
bash scripts/start_web_app.sh              # inside WSL
```

```powershell
.\scripts\start_web_app.ps1                # from Windows PowerShell
```

Open `http://localhost:8000/` and click **Flood Detection**. The badge at the top right of the panel shows
"Model ready · GPU". If it shows "Backup mode", the model file was not found and only the radar threshold runs.

The pages are served from `../resqflood-prototype/dist`. After changing the React code, rebuild them there with
`npm run build`.

## Use it

1. **Flood image**: a GeoTIFF (VV+VH, or two files named VV / VH), a Sentinel-1 GRD `.zip`, or a PNG/JPG. Several
   images can be chosen at once (up to 8); each gets its own result tab.
2. **Pre-flood image** (optional): the same place before the flood. Water in it counts as normal water.
3. **Location** (PNG/JPG only): `west south east north`, or `lat, lon` with the pixel size. A `.pgw` world file or
   `<name>.bbox.txt` chosen together with the image works too. GeoTIFFs carry their own location.
4. Press **Detect floods**, or pick one of the 19 prepared scenes from the list. A prepared scene also shows whether
   the answer matches the expected one.

As soon as a file is chosen, the page shows a picture of it with its size, polarisation and whether it carries a
location. A browser cannot draw a radar GeoTIFF itself, so the service renders it. A file that cannot be used
(for example a label file from a `labels` folder) is marked there with the reason, before Detect is pressed.

The result shows the uploaded radar image beside the flood map, the verdict, the flooded area and its share of the image, the share confirmed by both methods,
permanent water and where it came from, three views for the right-hand picture (flood map, model confidence,
radar threshold), and every note of the detector. Warnings are shown in bold.

## Service endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/health` | detector mode, model file, device, number of demo cases |
| POST | `/api/detect` | multipart: `files`, optional `reference`, `location`, `pixel_m`, `tta` |
| POST | `/api/preview` | multipart: `files`; returns a picture of each uploaded image (no model run) |
| GET | `/api/demo` | the prepared cases from `DEMO_IMAGES/expected.csv` |
| POST | `/api/demo/{case}` | run one prepared case and compare with its expected answer |
| GET | `/docs` | interactive API page (FastAPI) |

A refused input comes back with HTTP 200, `status: "rejected"` and the reason in `message`, so the page can show it
next to the other images of a batch.

Settings (environment variables): `RESQ_MODEL`, `RESQ_DATA`, `RESQ_JRC`, `RESQ_DEMO`, `RESQ_FRONTEND_DIST`,
and `RESQ_OFFLINE=1` to forbid JRC tile downloads.

## Test it

```bash
python scripts/web_api_test.py             # service must be running; 44 checks with real uploads
```

It runs all 19 prepared cases, uploads every input type, a batch of four files, the refusals and bad form values,
and checks that the service is still healthy at the end.

## If something goes wrong

| What you see | Cause and fix |
|---|---|
| "Detection service offline" on the page | The service is not running. Start it, then press Reconnect. |
| "Backup mode: radar threshold only" | `runs/M2/best_model.json` or its checkpoint is missing. Results are still given, labelled as fallback. |
| Page loads but shows the old screen | The pages were not rebuilt. Run `npm run build` in `../resqflood-prototype`. |
| First detection is slow | The model loads at start-up; the first image also warms up the GPU. Later images take about 1.4 s for a 512 px chip. |
| Whole-district scene takes long | The full Dadu scene is about 35 million pixels. It takes about 40 s on the laptop GPU. |
| Port 8000 is busy | `PORT=8010 bash scripts/start_web_app.sh` and open that port. |

## Scope

- One detection runs at a time (the GPU has 8 GB); other requests wait.
- Uploads are deleted after each request. The result files (maps, PDF, GeoJSON) are kept in
  `outputs/WEB_RESULTS` for the downloads and routing; that folder can be emptied at any time.
- The Routing page of the prototype still uses its own backend on port 8001 (`resqflood-prototype/backend`).
  Since 23 Nov the Flood Detection page can also route on its own result (see below).

## Result page additions (23 Nov 2026)

- **Verdict level** in the verdict box: FLOOD DETECTED (red), SMALL FLOOD - CHECK (orange), RIVER IN HIGH FLOOD
  (blue) or NO FLOOD DETECTED (green), with a one-line reason (see `docs/FLOOD_DETECTOR.md`, step 7).
- **On the map**: a result with a location is drawn over OpenStreetMap (`FloodResultMap.tsx`; the browser fetches the
  tiles, without internet only the flood map shows). Opacity slider, base map on/off. "Side by side" shows the
  pictures as before.
- **Downloads** (`resqflood/api/web_extras.py`, saved in `outputs/WEB_RESULTS/<id>/`): one-page PDF report, flood
  map GeoTIFF (class values), flood areas GeoJSON (flood, river-corridor flood, permanent water polygons), PNG.
- **Plan relief routes on this flood map**: OpenStreetMap roads of the window are scored against the detected
  flood and two routes are computed with the routing engine of `resqflood-prototype/backend`
  (shortest; flood-aware). Click the map to choose a start and an end, or leave it to route between the two main
  settlements. Shows km under water for each route, flooded roads (black), flooded bridges. First time about 8 s
  (roads are read from the OSM file), then about 0.1 s.
  Example, Dera Allah Yar 30 Aug 2022, start in town, end to the south-west: shortest 13.98 km with 2.95 km under
  water; flood-aware 14.76 km with 1.22 km under water (recommended).
- **Progress steps** for a live fetch: the page shows each step (catalogue and radar pass, dry-season image, optical
  picture, detection) with the seconds it took.

| Endpoint | What it does |
|---|---|
| `POST /api/live/start` | same JSON as `/api/live`; returns `{job}` at once |
| `GET /api/live/job/{job}` | steps done so far, and the result when `done` |
| `GET /api/results/{id}/{file}` | `flood_report.pdf`, `flood_classes.tif`, `flood_areas.geojson`, `flood_map.png` |
| `POST /api/route` | JSON `{result_id, start: [lon, lat]?, end: [lon, lat]?}`: routes, flooded roads, evidence |

## Live satellite fetch (20 Nov 2026)

Tab **"Fetch from the satellite (Sentinel-1, live)"** on the Flood Detection page. Code: `resqflood/live_s1.py`
(catalogue search, windowed download, GRD calibration and alignment, dry-season image, optical picture, saved copies)
and the endpoints below in `resqflood/api/detect_api.py`.

| Endpoint | What it does |
|---|---|
| `GET /api/live/places` | 44 places in every province (name, lon, lat, province) |
| `GET /api/live/passes?lat=&lon=&size_km=&days=&source=&end=` | Sentinel-1 passes over the window, newest first, up to `end` (a date) |
| `POST /api/live` | JSON `{place or lat/lon, size_km, when, source rtc/grd, before, optical}`: fetch the pass and detect |

- Source: Microsoft Planetary Computer (anonymous read token). `rtc` = terrain-corrected gamma0, the product the model
  was trained on, ready 2 to 3 days after the pass; `grd` = raw product, ready a few hours after the pass, calibrated to
  gamma0 with its own calibration and noise tables, and moved onto the terrain-corrected pass of the same orbit
  (measured offsets 120 to 140 m east-west; image match 0.61 -> 0.99 after the move).
- `before` (default on): a dry-season pass (March to May, same orbit) is fetched; with it a pixel counts as flood only
  if it is at least 1 dB darker than in the dry season (`change_min_drop_db`, `LIVE_CHANGE_DB`). Ground that was
  already as dark (sand, bare soil, shadow, ponds) is shown brown (class 5) and not counted.
- `optical`: a Sentinel-2 true-colour picture within 15 days, only for the eye.
- Every download is saved in `outputs/LIVE_FETCH`; the same pass is never downloaded twice, and without internet the
  newest saved pass of the place is used with a warning. `scripts/prefetch_live.py` saves all places before a demo.
- Tests: `scripts/live_test.py` (any places or a CSV of points, optional Copernicus comparison),
  `scripts/find_flood_passes.py` (real flood passes from the Copernicus GFM archive), results in
  `runs/M2/live_test/` and `docs/TEST_REPORT.md`.
