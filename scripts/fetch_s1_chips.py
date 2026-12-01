"""Download Sentinel-1 RTC chips (VV, VH, linear gamma0) from Microsoft Planetary Computer for a list of chips.

  python scripts/fetch_s1_chips.py --chips new_chips.csv --out <folder> [--workers 6]

The CSV needs: chip_id, ts (radar pass time, e.g. 20230828T012610 or ISO), lon, lat (chip centre).
Optional: orbit (e.g. D078) to prefer the same relative orbit.
Each chip is written as <out>/<chip_id>_<ts>.tif: 2 bands float32 (VV, VH), EPSG:4326, 512 x 512 px of 0.00018 deg
(about 20 m), centred on lon/lat. This is the same format as the raw chips behind model M2
(00_raw_downloads/sentinel1_rtc_chips_tuwien), so scripts/build_training_data.py can process them unchanged.

Only the window of each chip is read from the cloud-optimised GeoTIFFs (no full scenes are downloaded). The 10 m
RTC pixels are averaged onto the 20 m grid. Where a chip crosses two scene slices, gaps are filled from the next one.
No account is needed: Planetary Computer gives an anonymous read token for the collection.
"""
from __future__ import annotations

import argparse
import csv
import json
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import rasterio
from rasterio.transform import from_origin
from rasterio.warp import Resampling, reproject, transform_bounds
from rasterio.windows import Window, from_bounds

PC = "https://planetarycomputer.microsoft.com/api"
COLL = "sentinel-1-rtc"
RES, N = 0.00018, 512
_TOKEN = {"t": None, "exp": 0}
RESAMPLING = [Resampling.average]      # set by --resampling; must match the raw chips behind M2


def token():
    if not _TOKEN["t"] or time.time() > _TOKEN["exp"] - 300:
        with urllib.request.urlopen(f"{PC}/sas/v1/token/{COLL}", timeout=60) as r:
            d = json.load(r)
        _TOKEN["t"] = d["token"]
        _TOKEN["exp"] = time.time() + 45 * 60
    return _TOKEN["t"]


def post(url, body, tries=4):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)
        except Exception:
            if k == tries - 1:
                raise
            time.sleep(3 * (k + 1))


def parse_ts(ts):
    ts = str(ts).replace("Z", "")
    for f in ("%Y%m%dT%H%M%S", "%Y-%m-%dT%H:%M:%S.%f", "%Y-%m-%dT%H:%M:%S"):
        try:
            return datetime.strptime(ts[:26] if "." in ts else ts[:19], f)
        except ValueError:
            pass
    raise ValueError(f"cannot read time {ts}")


def chip_grid(lon, lat):
    T = from_origin(lon - N / 2 * RES, lat + N / 2 * RES, RES, RES)
    return T, (lon - N / 2 * RES, lat - N / 2 * RES, lon + N / 2 * RES, lat + N / 2 * RES)


def find_items(bounds, t, orbit=None, minutes=3):
    body = {"collections": [COLL], "bbox": list(bounds), "limit": 20,
            "datetime": f"{(t - timedelta(minutes=minutes)):%Y-%m-%dT%H:%M:%SZ}/{(t + timedelta(minutes=minutes)):%Y-%m-%dT%H:%M:%SZ}"}
    feats = post(f"{PC}/stac/v1/search", body)["features"]
    if orbit:
        o = int(str(orbit)[1:])
        feats = [f for f in feats if f["properties"].get("sat:relative_orbit") == o] or feats
    return sorted(feats, key=lambda f: abs((parse_ts(f["properties"]["datetime"]) - t).total_seconds()))


def read_band(href, T, bounds):
    out = np.full((N, N), np.nan, "float32")
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", GDAL_HTTP_MAX_RETRY="5", GDAL_HTTP_RETRY_DELAY="3"):
        with rasterio.open(f"{href}?{token()}") as s:
            sb = transform_bounds("EPSG:4326", s.crs, *bounds, densify_pts=21)
            w = from_bounds(*sb, s.transform).round_offsets().round_lengths()
            w = Window(w.col_off - 4, w.row_off - 4, w.width + 8, w.height + 8)
            a = s.read(1, window=w, boundless=True, fill_value=0).astype("float32")
            a[a <= 0] = np.nan
            reproject(a, out, src_transform=s.window_transform(w), src_crs=s.crs, dst_transform=T, dst_crs="EPSG:4326",
                      resampling=RESAMPLING[0], src_nodata=np.nan, dst_nodata=np.nan)
    return out


def fetch_one(r, out_dir: Path):
    t = parse_ts(r["ts"])
    stamp = f"{t:%Y%m%dT%H%M%S}"
    dst = out_dir / f"{r['chip_id']}_{stamp}.tif"
    if dst.exists():
        return r["chip_id"], "exists", ""
    lon, lat = float(r["lon"]), float(r["lat"])
    T, b = chip_grid(lon, lat)
    items = find_items(b, t, r.get("orbit") or None)
    if not items:
        return r["chip_id"], "no_scene", ""
    vv = np.full((N, N), np.nan, "float32")
    vh = vv.copy()
    used = []
    for it in items[:3]:
        if "vv" not in it["assets"] or "vh" not in it["assets"]:
            continue
        a = read_band(it["assets"]["vv"]["href"], T, b)
        c = read_band(it["assets"]["vh"]["href"], T, b)
        fill = np.isnan(vv) & np.isfinite(a)
        vv[fill], vh[fill] = a[fill], c[fill]
        used.append(it["id"])
        if np.isfinite(vv).mean() > 0.98:
            break
    valid = float(np.isfinite(vv).mean())
    if valid < 0.5:
        return r["chip_id"], "mostly_empty", f"{valid:.2f}"
    with rasterio.open(dst.with_suffix(".part.tif"), "w", driver="GTiff", height=N, width=N, count=2, dtype="float32",
                       crs="EPSG:4326", transform=T, nodata=None, compress="deflate", predictor=3) as d:
        d.write(vv, 1)
        d.write(vh, 2)
        d.descriptions = ("VV", "VH")
        d.update_tags(source="Microsoft Planetary Computer sentinel-1-rtc (gamma0, linear)", items=";".join(used),
                      requested_time=stamp)
    dst.with_suffix(".part.tif").replace(dst)
    return r["chip_id"], "ok", f"{valid:.2f}"


def find_pre_item(bounds, year, orbit=None):
    """A dry-season (pre-monsoon, March to May) scene of the same place, preferring the flood pass's relative orbit
    so the radar looks from the same side, and the latest date (closest to the flood season)."""
    body = {"collections": [COLL], "bbox": list(bounds), "limit": 100,
            "datetime": f"{year}-03-01T00:00:00Z/{year}-05-31T23:59:59Z"}
    feats = post(f"{PC}/stac/v1/search", body)["features"]
    if orbit:
        o = int(str(orbit)[1:]) if str(orbit)[0] in "AD" else int(orbit)
        feats = [f for f in feats if f["properties"].get("sat:relative_orbit") == o] or feats
    return sorted(feats, key=lambda f: f["properties"]["datetime"], reverse=True)


def fetch_pre(r, out_dir: Path):
    """Before-flood chip on the same grid as the flood chip: <out>/PRE_<chip_id>_<date>.tif."""
    if next(out_dir.glob(f"PRE_{r['chip_id']}_*.tif"), None):
        return r["chip_id"], "exists", ""
    lon, lat = float(r["lon"]), float(r["lat"])
    T, b = chip_grid(lon, lat)
    year = parse_ts(r["ts"]).year
    orbit = r.get("orbit") or r.get("relative_orbit") or None
    for it in find_pre_item(b, year, orbit)[:4]:
        if "vv" not in it["assets"] or "vh" not in it["assets"]:
            continue
        vv = read_band(it["assets"]["vv"]["href"], T, b)
        if np.isfinite(vv).mean() < 0.9:
            continue
        vh = read_band(it["assets"]["vh"]["href"], T, b)
        stamp = parse_ts(it["properties"]["datetime"]).strftime("%Y%m%d")
        dst = out_dir / f"PRE_{r['chip_id']}_{stamp}.tif"
        with rasterio.open(dst.with_suffix(".part.tif"), "w", driver="GTiff", height=N, width=N, count=2, dtype="float32",
                           crs="EPSG:4326", transform=T, compress="deflate", predictor=3) as d:
            d.write(vv, 1)
            d.write(vh, 2)
            d.descriptions = ("VV", "VH")
            d.update_tags(source="Microsoft Planetary Computer sentinel-1-rtc, pre-monsoon", items=it["id"],
                          relative_orbit=str(it["properties"].get("sat:relative_orbit")))
        dst.with_suffix(".part.tif").replace(dst)
        return r["chip_id"], "ok", stamp
    return r["chip_id"], "no_pre_scene", ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chips", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    rows = list(csv.DictReader(open(a.chips)))
    if a.limit:
        rows = rows[: a.limit]
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    log = open(out / "fetch_log.csv", "a", newline="")
    w = csv.writer(log)
    t0, counts = time.time(), {}
    with ThreadPoolExecutor(a.workers) as ex:
        futs = {ex.submit(fetch_one, r, out): r for r in rows}
        for i, f in enumerate(as_completed(futs), 1):
            try:
                cid, status, info = f.result()
            except Exception as e:
                cid, status, info = futs[f]["chip_id"], "error", f"{type(e).__name__}: {str(e)[:120]}"
            counts[status] = counts.get(status, 0) + 1
            w.writerow([cid, status, info])
            log.flush()
            if i % 25 == 0 or i == len(rows):
                print(f"  {i}/{len(rows)} ({time.time() - t0:.0f}s) {counts}", flush=True)
    print("done:", counts)


if __name__ == "__main__":
    main()
