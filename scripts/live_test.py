"""Real-world test: fetch fresh Sentinel-1 passes for places all over Pakistan and run the detector on each.

  python scripts/live_test.py                          # newest pass for every place in resqflood.live_s1.PLACES
  python scripts/live_test.py --when 2025-08-30 --days 6 --places "Kasur (Sutlej)" "Jhang (Chenab)"
  python scripts/live_test.py --gfm                    # also compare with Copernicus GFM's map of the same pass

For every place: verdict, flood km2, permanent and seasonal water km2, the pass facts, and a picture
(radar | flood map | optical Sentinel-2 when available) in runs/<model>/live_test/<run>/.
With --gfm the flood map is scored against the Copernicus Global Flood Monitoring ensemble map of the same
Sentinel-1 pass (an independent algorithm), on pixels both can judge.
Downloads are saved in outputs/LIVE_FETCH and reused (a second run needs no internet).
"""
from __future__ import annotations

import argparse
import csv
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "app"))
sys.path.insert(0, str(ROOT / "scripts"))
OUT = ROOT.parent / "outputs"


def picture(res, rgb, title, path):
    from PIL import Image, ImageDraw
    from resqflood import render
    tiles = [render.sar_gray(res["vv_lee_db"], res["valid"]), render.overlay(res)]
    if rgb is not None:
        tiles.append(rgb)
    h = 360
    ims = [Image.fromarray(np.asarray(t).astype("uint8")).resize((h, h), Image.BILINEAR) for t in tiles]
    canvas = Image.new("RGB", (h * len(ims) + 10 * (len(ims) - 1), h + 30), "white")
    for k, im in enumerate(ims):
        canvas.paste(im, (k * (h + 10), 30))
    ImageDraw.Draw(canvas).text((6, 8), title, fill=(20, 30, 25))
    canvas.save(path)


def gfm_score(res, T, fact):
    """CSI of our flood map against GFM's ensemble flood extent of the same pass (None if GFM has no map)."""
    from datetime import timedelta
    from independent_check import read_on_grid
    from resqflood.live_s1 import _http_json, parse_time
    t = parse_time(fact["datetime"])
    b = fact["bounds"]
    body = {"collections": ["GFM"], "bbox": b, "limit": 50,
            "datetime": f"{t - timedelta(minutes=10):%Y-%m-%dT%H:%M:%SZ}/{t + timedelta(minutes=10):%Y-%m-%dT%H:%M:%SZ}"}
    items = [it for it in _http_json("https://stac.eodc.eu/api/v1/search", body)["features"]
             if "ensemble_flood_extent" in it["assets"]]
    if not items:
        return None
    shape = res["classes"].shape
    flood = np.full(shape, 255, "uint8")
    excl = np.zeros(shape, bool)
    for it in items:
        a = it["assets"]
        f = read_on_grid(a["ensemble_flood_extent"]["href"], T, "EPSG:4326", shape)
        fill = (flood == 255) & (f != 255)
        flood[fill] = f[fill]
        if "exclusion_mask" in a:
            excl |= read_on_grid(a["exclusion_mask"]["href"], T, "EPSG:4326", shape) == 1
        if "reference_water_mask" in a:
            excl |= np.isin(read_on_grid(a["reference_water_mask"]["href"], T, "EPSG:4326", shape), (1, 2))
    ok = (flood != 255) & ~excl & res["valid"] & (res["classes"] != 3)      # not permanent water
    p = np.isin(res["classes"], (2, 4)) & ok                               # flood (also inside the river corridor)
    g = (flood == 1) & ok
    tp, fp, fn = int((p & g).sum()), int((p & ~g).sum()), int((~p & g).sum())
    return dict(gfm_flood_km2=round(float(g.sum()) * 0.0004, 2), csi=round(tp / max(tp + fp + fn, 1), 3) if tp + fn else None,
                gfm_says_flood=bool(g.sum() * 0.0004 >= 2 or g.sum() >= 0.04 * max(ok.sum(), 1)), tp=tp, fp=fp, fn=fn)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=str(ROOT / "runs" / "M2" / "best_model.json"))
    ap.add_argument("--places", nargs="*")
    ap.add_argument("--when", default="")
    ap.add_argument("--days", type=int, default=30)
    ap.add_argument("--size-km", type=float, default=10)
    ap.add_argument("--source", default="rtc", choices=["rtc", "grd"])
    ap.add_argument("--no-optical", action="store_true")
    ap.add_argument("--gfm", action="store_true")
    ap.add_argument("--before", action="store_true", help="also fetch a dry-season pass as the pre-flood reference")
    ap.add_argument("--before-n", type=int, default=1, help="dry-season passes combined by median (1 = single pass)")
    ap.add_argument("--change-db", type=float, default=None, help="detector change rule (change_min_drop_db) for this run")
    ap.add_argument("--name", default="")
    ap.add_argument("--points", help="CSV with name, lon, lat, province, when (pass time) instead of --places")
    a = ap.parse_args()
    from flood_app import App
    from resqflood import live_s1 as L
    app = App(str(OUT / "FLOOD_TRAINING_DATA"), str(OUT / "datasets" / "jrc_global_surface_water_pakistan"),
              str(OUT / "DEMO_IMAGES"), a.model)
    if a.change_db is not None:
        app.det().params["change_min_drop_db"] = a.change_db
    # targets: (name, lon, lat, province, pass time or None)
    if a.points:
        targets = [(r["name"], float(r["lon"]), float(r["lat"]), r.get("province", ""), r.get("when") or None)
                   for r in csv.DictReader(open(a.points))]
    else:
        targets = [(n, *L.PLACES[n], a.when or None) for n in (a.places or list(L.PLACES))]
    run = a.name or (f"{a.when[:10]}_{a.source}" if a.when else f"newest_{time.strftime('%Y%m%d')}_{a.source}")
    mp = Path(a.model)
    out = (mp if mp.is_dir() else mp.parent) / "live_test" / run
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for name, lon, lat, prov, when in targets:
        row = dict(place=name, province=prov, lat=lat, lon=lon)
        t0 = time.time()
        try:
            fact = L.fetch_pass(lon, lat, a.size_km, when=when, source=a.source, out_dir=OUT / "LIVE_FETCH",
                                label=name, days=a.days)
            ref = None
            if a.before:
                bf = L.fetch_before(lon, lat, a.size_km, fact, out_dir=OUT / "LIVE_FETCH", label=name, n=a.before_n)
                ref = dict(name=bf["name"], kind="raster", files=[bf["path"]])
                row["before"] = bf["datetime"]
            res = app.run_scene(dict(name=fact["name"], kind="raster", files=[fact["path"]]), None, 20, True, ref)
            row.update(pass_time=fact["datetime"], platform=fact["platform"], orbit=f"{fact['direction']} {fact['relative_orbit']}",
                       age_days=round(fact["age_hours"] / 24, 1), valid_pct=fact["valid_pct"], verdict=res["verdict"],
                       verdict_level=res.get("verdict_level", ""), corridor_km2=res.get("river_corridor_flood_km2", 0.0),
                       flood_km2=round(res["flood_km2"], 2), counted_km2=round(res["verdict_flood_km2"], 2),
                       permanent_km2=round(res["permanent_water_km2"], 2), seasonal_km2=round(res["seasonal_water_km2"], 2),
                       dry_dark_km2=res.get("unchanged_km2", 0.0),
                       shift_note=fact.get("shift_note", ""), download_s=fact["seconds"])
            rgb = None
            if not a.no_optical:
                try:
                    rgb, info = L.fetch_optical(lon, lat, a.size_km, fact["datetime"])
                    row["optical"] = f"{info.get('datetime', '')[:10]} ({info.get('cloud_pct', '')} % cloud)" if rgb is not None else info["message"]
                except Exception as e:  # noqa: BLE001
                    row["optical"] = f"not available ({type(e).__name__})"
            if a.gfm:
                from rasterio.transform import from_origin
                T, _, _ = L.grid(lon, lat, a.size_km)
                try:
                    row.update(gfm_score(res, T, fact) or dict(gfm_flood_km2=None))
                except Exception as e:  # noqa: BLE001
                    row["gfm_error"] = f"{type(e).__name__}: {str(e)[:80]}"
            picture(res, rgb, f"{name} ({prov}) · {fact['datetime'][:16]} UTC · {res['verdict']} · flood {res['flood_km2']:.1f} km2 "
                              f"· permanent water {res['permanent_water_km2']:.1f} km2", out / f"{L.safe_name(name)}.png")
        except Exception as e:  # noqa: BLE001 - one bad place must not stop the run
            row.update(verdict="ERROR", error=f"{type(e).__name__}: {str(e)[:160]}")
        row["seconds"] = round(time.time() - t0, 1)
        rows.append(row)
        print(f"{name:24s} {prov:20s} {row.get('pass_time', '')[:16]:16s} {row.get('verdict', ''):18s} {row.get('verdict_level', ''):20s} "
              f"flood {row.get('flood_km2', '–')} perm {row.get('permanent_km2', '–')} seas {row.get('seasonal_km2', '–')} "
              f"{('GFM ' + str(row.get('gfm_flood_km2'))) if a.gfm else ''} {row.get('error', '')} ({row['seconds']} s)", flush=True)
    keys = sorted({k for r in rows for k in r}, key=lambda k: list(rows[0]).index(k) if k in rows[0] else 99)
    with open(out / "live_test.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    L_ = [f"# Live satellite test: {run}", "", f"Model `{a.model}` · {time.strftime('%d %b %Y %H:%M')} · source {a.source} · "
          f"{a.size_km:g} km windows · {'pass nearest ' + a.when if a.when else 'newest pass'}", "",
          "| Place | Province | Pass (UTC) | Verdict | Flood km² | Counted km² | Permanent water km² | Seasonal km² |"
          + (" GFM flood km² | CSI vs GFM |" if a.gfm else ""),
          "|---|---|---|---|---|---|---|---|" + ("---|---|" if a.gfm else "")]
    for r in rows:
        L_.append(f"| {r['place']} | {r['province']} | {r.get('pass_time', '')[:16]} | {r.get('verdict', '')} {r.get('error', '')} | "
                  f"{r.get('flood_km2', '')} | {r.get('counted_km2', '')} | {r.get('permanent_km2', '')} | {r.get('seasonal_km2', '')} |"
                  + (f" {r.get('gfm_flood_km2', '')} | {r.get('csi', '')} |" if a.gfm else ""))
    (out / "LIVE_TEST_REPORT.md").write_text("\n".join(L_), encoding="utf8")
    print(f"\nwrote {out}")


if __name__ == "__main__":
    main()
