"""Build the poster graphics from the real Dadu data pack (run in WSL with the resq venv).

    python poster/make_graphics.py <DADU_DATA folder> <poster/assets folder>

Outputs
  d_sar.jpg, d_flood.png, d_perm.png, d_land.png   district frame, 2160 x 3312 (poster aspect)
  r_sar.jpg, r_flood.png, r_perm.png               Johi-Dadu access frame, 2160 x 1420
  ../map.js                                        vector roads, routes, boat path, towns (SVG strings)
The PNG layers are white with an alpha channel, so each poster can tint them with CSS masks.
"""
import json
import sys
from pathlib import Path

import numpy as np
import rasterio
from PIL import Image
from rasterio.enums import Resampling
from rasterio.windows import from_bounds

DATA = Path(sys.argv[1])
OUT = Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)

SAR = DATA / "02_Sentinel1_SAR/a_Dadu_2022-08-30_RTC_VV_VH/dadu_S1A_20220830_RTC_VV_dB.tif"
MASK = DATA / "03_TU_Wien_Flood_Masks/d_flood_vs_permanent_water/dadu_new_flood_vs_permanent_20220830.tif"
R = DATA / "08_Routing_and_CostGrid_Results"

FRAMES = {  # name: (west, south, east, north, width, height)
    "d": (67.318, 26.330, 68.035, 27.430, 2160, 3312),
    "r": (67.555, 26.572, 67.905, 26.802, 2160, 1420),
}


def read(path, frame, resampling, fill):
    w, s, e, n, width, height = frame
    with rasterio.open(path) as d:
        win = from_bounds(w, s, e, n, d.transform)
        return d.read(1, window=win, out_shape=(height, width), resampling=resampling,
                      boundless=True, fill_value=fill)


def layer(mask, path):
    a = np.where(mask, 255, 0).astype(np.uint8)
    Image.merge("LA", (Image.fromarray(np.full_like(a, 255)), Image.fromarray(a))).save(path, optimize=True)


for name, frame in FRAMES.items():
    db = read(SAR, frame, Resampling.cubic, -9999.0)
    valid = db > -100
    g = np.clip((db + 25.0) / 22.0, 0, 1) ** 0.9
    g = np.where(valid, 18 + g * 237, 0).astype(np.uint8)
    Image.fromarray(g, "L").save(OUT / f"{name}_sar.jpg", quality=90)
    m = read(MASK, frame, Resampling.nearest, 255)
    layer(m == 1, OUT / f"{name}_flood.png")
    layer(m == 2, OUT / f"{name}_perm.png")
    if name == "d":
        layer(valid, OUT / "d_land.png")
    print(name, "flood px %.1f%%" % (100 * (m == 1).mean()), "valid sar %.1f%%" % (100 * valid.mean()))


def proj(frame):
    w, s, e, n, width, height = frame
    return lambda lon, lat: ((lon - w) / (e - w) * width, (n - lat) / (n - s) * height)


def path_d(coords, p, frame, step=1):
    pts = [p(x, y) for x, y in coords[::step]] + ([p(*coords[-1])] if (len(coords) - 1) % step else [])
    return "M" + "L".join("%.1f %.1f" % q for q in pts)


def line(name):
    return json.load(open(R / f"{name}.geojson"))["features"][0]["geometry"]["coordinates"]


short, aware, boat = (line("route_shortest_johi_dadu_20220830"), line("route_flood_aware_johi_dadu_20220830"),
                      line("boat_path_costgrid_20220830"))
roads = json.load(open(R / "dadu_roads_flood_exposure_20220830.geojson"))["features"]
TOWNS = {"Johi": short[0], "Dadu": short[-1], "Jhandiani": boat[-1]}
CLS = {"open_candidate": "open", "unknown": "open", "risky": "risky", "blocked_candidate": "blocked"}


def svg(name, with_roads):
    frame = FRAMES[name]
    w, s, e, n, width, height = frame
    p = proj(frame)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" preserveAspectRatio="xMidYMid slice">' % (width, height)]
    if with_roads:
        groups = {"open": [], "risky": [], "blocked": []}
        for f in roads:
            c = f["geometry"]["coordinates"]
            xs, ys = [q[0] for q in c], [q[1] for q in c]
            if max(xs) < w or min(xs) > e or max(ys) < s or min(ys) > n:
                continue
            groups[CLS[f["properties"]["state"]]].append(path_d(c, p, frame))
        for k in ("open", "risky", "blocked"):
            out.append('<path class="rd rd-%s" d="%s"/>' % (k, "".join(groups[k])))
    else:
        b = json.load(open(DATA / "01_Boundary/dadu_district_boundary_gadm41.geojson"))["features"][0]["geometry"]
        polys = b["coordinates"] if b["type"] == "MultiPolygon" else [b["coordinates"]]
        d = "".join(path_d(ring, p, frame, 2) + "Z" for poly in polys for ring in poly)
        out.append('<path class="bnd" d="%s"/>' % d)
        x0, y0 = p(67.35, 27.05)
        x1, y1 = p(68.05, 26.45)
        out.append('<rect class="sector" x="%.1f" y="%.1f" width="%.1f" height="%.1f"/>' % (x0, y0, x1 - x0, y1 - y0))
    out.append('<path class="rt rt-short" d="%s"/>' % path_d(short, p, frame))
    out.append('<path class="rt rt-aware" d="%s"/>' % path_d(aware, p, frame))
    out.append('<path class="rt rt-boat" d="%s"/>' % path_d(boat, p, frame))
    for t, (lon, lat) in TOWNS.items():
        x, y = p(lon, lat)
        out.append('<g class="town town-%s" transform="translate(%.1f %.1f)"><circle class="t-o" r="1"/><circle class="t-i" r="1"/>'
                   '<text class="t-l">%s</text></g>' % (t.lower(), x, y, t))
    out.append("</svg>")
    return "".join(out)


js = "window.RQ_MAP=" + json.dumps({"route": svg("r", True), "district": svg("d", False)}) + ";"
(OUT.parent / "map.js").write_text(js, encoding="utf8")
print("map.js %.0f KB" % (len(js) / 1024))
