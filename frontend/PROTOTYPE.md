# ResQFlood Prototype

React + Vite + Tailwind CSS web app for the ResQFlood FYP interface. The **Flood Detection** page runs the trained
U-Net (model M2) on uploaded Sentinel-1 radar images through the detection service in the `ResQFlood` repo.

## Run the whole app (recommended for demos)

The detection service also serves the built pages, so one command is enough. From WSL:

```bash
cd /mnt/c/Users/ha797/Documents/Codex/2026-08-24/th/ResQFlood
bash scripts/start_web_app.sh
```

Open `http://localhost:8000/` and go to **Flood Detection**. The badge must say "Model ready".

## Develop the pages

```bash
npm install
npm run dev          # http://localhost:5173, calls the detection service on http://127.0.0.1:8000
npm run build        # writes dist/, which the detection service serves
```

Set `VITE_DETECT_API` to point the pages at another address.

## Flood Detection page

- Upload a GeoTIFF (VV+VH, or two files named VV / VH), a Sentinel-1 GRD `.zip`, or a PNG/JPG.
- Optional pre-flood image of the same place: its water counts as normal water.
- For PNG/JPG type the location (`west south east north` or `lat, lon`), or upload a `.pgw` / `.bbox.txt` with it.
- "Try a prepared scene" runs one of the 19 demo cases and shows whether it matches the expected answer.
- The result shows the verdict, flooded area, permanent water, four map views and every note of the detector.

Code: `src/components/DetectionRunner.tsx` (styles at the end of `src/index.css`).

## Routing page

The settlement routing proof of concept uses its own backend (`backend/server.py`, port 8001). See
`backend/README.md`.

## Project structure

```text
src/main.tsx                       App entry point
src/App.tsx                        App shell, page navigation, shared state
src/data/prototypeData.ts          Demo districts, routes, layers, bilingual text
src/components/                    UI components (DetectionRunner = live model)
src/pages/                         One page per workflow
src/index.css                      Tailwind import and custom styling
backend/                           Routing proof-of-concept backend
```
