# ResQFlood Backend Routing Engine

This folder contains the settlement-level flood-aware routing backend.

It is not a hardcoded UI demo. It reads:

- a small area bounding box,
- start and destination coordinates,
- the TU Wien SAR-derived flood raster,
- OpenStreetMap Pakistan road and settlement data.

Then it builds a local road graph, samples flood exposure along each road segment, and returns route options.

## Run from Windows

```powershell
cd C:\Users\ha797\Documents\Codex\2026-08-24\th\resqflood-prototype

C:\Users\ha797\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe backend\settlement_route_engine.py --bbox 67.35,26.45,68.05,27.05 --start 67.775,26.735 --end 67.615,26.690 --image-mode frequency --output outputs\routing_backend\johi_dadu_route_result_project.json
```

## Run from WSL

```bash
cd /mnt/c/Users/ha797/Documents/Codex/2026-08-24/th/resqflood-prototype

python3 backend/settlement_route_engine.py \
  --bbox 67.35,26.45,68.05,27.05 \
  --start 67.775,26.735 \
  --end 67.615,26.690 \
  --image-mode frequency \
  --output outputs/routing_backend/johi_dadu_route_result_project.json
```

If WSL is missing the required Python packages:

```bash
python3 -m pip install numpy pillow
```

## Current Pilot Result

| Route | Type | Total distance | Flood-exposed distance |
|---|---|---:|---:|
| route1 | Shortest available route | 18.839 km | 5.725 km |
| route2 | Lower flood-exposure route | 19.861 km | 2.529 km |
| route3 | Alternate corridor | 20.471 km | 2.644 km |

Preferred route: `route2`

## Workflow Logic

1. Clip the selected small settlement area using `--bbox`.
2. Load OSM roads and settlements inside that area.
3. Open the TU Wien flood raster and crop it to the same area.
4. Sample flood pixels along each road segment.
5. Convert road segments into a graph.
6. Snap start and end points to the nearest graph nodes.
7. Calculate route options:
   - shortest route,
   - lower flood-exposure route,
   - alternate corridor.
8. Choose the preferred route based on lower flood-exposed road length.

The important claim is that routing is done on individual road segments, not district-level summaries.
