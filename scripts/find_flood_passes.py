"""Find real flood passes for a place from the Copernicus Global Flood Monitoring (GFM) archive.

  python scripts/find_flood_passes.py --places "Charsadda" "Jhal Magsi" --start 2022-06-15 --end 2022-10-15 --out points.csv

For every place (resqflood.live_s1.PLACES, or --point name,lon,lat,province) the GFM items of every Sentinel-1
pass over a window around it are searched (EODC STAC, anonymous), the GFM ensemble flood extent is read for the
window only, and the pass with the most flooded area is kept. The output CSV (name, lon, lat, province, when,
gfm_flood_km2) feeds scripts/live_test.py --points. The flood truth used to pick the pass is Copernicus's map,
never our model, so the test that follows is fair.
"""
from __future__ import annotations

import argparse
import csv
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
EODC = "https://stac.eodc.eu/api/v1/search"


def gfm_passes(bounds, start, end):
    from resqflood.live_s1 import _http_json
    feats, t = [], start
    while t < end:                                  # month by month keeps every answer small
        t2 = min(t + timedelta(days=31), end)
        body = {"collections": ["GFM"], "bbox": list(bounds), "limit": 200,
                "datetime": f"{t:%Y-%m-%dT%H:%M:%SZ}/{t2:%Y-%m-%dT%H:%M:%SZ}"}
        feats += [f for f in _http_json(EODC, body)["features"] if "ensemble_flood_extent" in f["assets"]]
        t = t2
    passes = {}
    for f in feats:                                  # one pass can have several Equi7 tiles
        k = f["properties"]["datetime"][:16]
        passes.setdefault(k, []).append(f)
    return passes


def flood_km2(items, T, shape):
    from independent_check import read_on_grid
    fl = np.full(shape, 255, "uint8")
    for it in items:
        a = read_on_grid(it["assets"]["ensemble_flood_extent"]["href"], T, "EPSG:4326", shape)
        fill = (fl == 255) & (a != 255)
        fl[fill] = a[fill]
    valid = (fl != 255).mean()
    return float((fl == 1).sum()) * 0.0004, float(valid)          # 20 m pixels


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--places", nargs="*", default=[])
    ap.add_argument("--point", action="append", default=[], help="name,lon,lat,province")
    ap.add_argument("--start", required=True)
    ap.add_argument("--end", required=True)
    ap.add_argument("--size-km", type=float, default=10)
    ap.add_argument("--min-km2", type=float, default=2.0)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    from resqflood import live_s1 as L
    targets = [(n, *L.PLACES[n]) for n in a.places]
    for p in a.point:
        n, lo, la, pr = p.split(",")
        targets.append((n, float(lo), float(la), pr))
    start = datetime.fromisoformat(a.start).replace(tzinfo=timezone.utc)
    end = datetime.fromisoformat(a.end).replace(tzinfo=timezone.utc)
    rows = []
    for name, lon, lat, prov in targets:
        T, shape, b = L.grid(lon, lat, a.size_km)
        try:
            passes = gfm_passes(b, start, end)
        except Exception as e:               # noqa: BLE001
            print(f"{name}: GFM search failed ({e})", flush=True)
            continue
        best = None
        for k, items in sorted(passes.items()):
            try:
                km2, valid = flood_km2(items, T, shape)
            except Exception:                # noqa: BLE001
                continue
            if valid >= 0.5 and (best is None or km2 > best[1]):
                best = (k, km2, valid, items[0]["properties"]["datetime"])
        if best and best[1] >= a.min_km2:
            rows.append(dict(name=f"{name} {best[0][:10]}", lon=lon, lat=lat, province=prov, when=best[3][:19] + "Z",
                             gfm_flood_km2=round(best[1], 2), passes_checked=len(passes)))
            print(f"{name:24s} {len(passes):3d} passes · most flood {best[1]:.1f} km² on {best[0]}", flush=True)
        else:
            print(f"{name:24s} {len(passes):3d} passes · no pass with >= {a.min_km2} km² of Copernicus flood "
                  f"(max {best[1] if best else 0:.1f})", flush=True)
    if rows:
        with open(a.out, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    print(f"{len(rows)} flood passes -> {a.out}")


if __name__ == "__main__":
    main()
