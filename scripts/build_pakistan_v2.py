"""Pakistan-wide, multi-year training data (docs/PAKISTAN_WIDE_MODEL_PLAN.md, Phase 2).

Steps (run in order; each step can be repeated, finished chips are skipped):
  python scripts/build_pakistan_v2.py sample-2022 --n 900            # more 2022 chips from all 164 TU Wien masks
  python scripts/build_pakistan_v2.py sample-gfm --year 2024 --n 400  # GFM-labelled chips of another monsoon
  python scripts/build_pakistan_v2.py fetch --source tuwien2022x       # radar chips from Planetary Computer
  python scripts/build_pakistan_v2.py build --source tuwien2022x       # Lee filter, dB, labels, QC (same as M2 data)
  python scripts/build_pakistan_v2.py split                            # writes 02_splits/manifest_v2.csv

Sources
  tuwien2022x : 2022 monsoon, TU Wien FLOOD-HM-MASKED (the same label family as M2), blocks not used before,
                outside the test and validation cells and their buffer, capped per one-degree cell so that
                Punjab, KP and Balochistan are not drowned out by Sindh.
  gfm<year>   : Copernicus Global Flood Monitoring ensemble flood extent (TUW + DLR + LIST majority vote) of
                the same Sentinel-1 pass. Pixels that GFM excludes, pixels with an uncertain GFM likelihood
                (35-65), and GFM normal water that JRC does not call permanent are set to "ignore".
Splits (manifest_v2.csv keeps every M2 row unchanged)
  2022 extra -> train · 2024 -> train (chips inside test/val cells or their buffer become test_extra_2024 /
  val_extra_2024) · 2023 -> val (validation of a second flood year) · 2025 -> test_unseen_2025 (never trained or tuned).
"""
from __future__ import annotations

import argparse
import csv
import glob
import json
import os
import re
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np
import rasterio
from rasterio.warp import Resampling, reproject
from rasterio.warp import transform as wtransform

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from resqflood.sar import training_data as td  # noqa: E402

OUT = ROOT.parent / "outputs"
DATA = OUT / "FLOOD_TRAINING_DATA"
V2 = DATA / "00_raw_downloads" / "pakistan_v2"
MASKS = OUT / "datasets" / "tu_wien_pakistan_2022" / "masks"
GADM = OUT / "datasets" / "gadm_pakistan_boundaries" / "gadm41_PAK_shp.zip"
JRC_DIR = OUT / "datasets" / "jrc_global_surface_water_pakistan"
STAC = "https://stac.eodc.eu/api/v1/search"
PAK_BBOX = [60.8, 23.6, 77.9, 37.1]
TEST_CELLS = {(67, 26), (67, 27), (69, 27)}            # = scripts/make_splits.py
VAL_CELLS = {(68, 25), (70, 28), (70, 29), (71, 29), (66, 25), (66, 26)}
CHIP_DEG = 512 * 0.00018
B = 512
DATASET = {"tuwien2022x": "tuwien_pakistan_2022_extra", "gfm2023": "gfm_pakistan_2023", "gfm2024": "gfm_pakistan_2024",
           "gfm2025": "gfm_pakistan_2025"}
BIN_SHARE = {"none": 0.15, "low": 0.30, "mid": 0.30, "high": 0.25}
LIKELY_LOW, LIKELY_HIGH = 35, 65                        # GFM likelihood band treated as uncertain


def cell_of(lon, lat):
    return int(np.floor(lon)), int(np.floor(lat))


def bin_of(f):
    return "none" if f < 0.005 else "low" if f < 0.1 else "mid" if f < 0.4 else "high"


def held_out_centres():
    rows = list(csv.DictReader(open(DATA / "02_splits" / "manifest.csv")))
    return np.array([(float(r["lon"]), float(r["lat"])) for r in rows
                     if r["split"] in ("val", "test", "val_dry", "test_dry", "test_external_s1f_hand")])


def near_held_out(lon, lat, held, margin=0.01):
    if not len(held):
        return False
    d = np.abs(held - np.array([lon, lat]))
    return bool(((d[:, 0] < CHIP_DEG + margin) & (d[:, 1] < CHIP_DEG + margin)).any())


def pakistan():
    import geopandas as gpd
    for name in ("gadm41_PAK_0.shp",):
        try:
            return gpd.read_file(f"zip://{GADM}!{name}").to_crs(4326).geometry.union_all()
        except Exception:
            pass
    return gpd.read_file(f"zip://{GADM}").to_crs(4326).geometry.union_all()


def choose(cands, n, cap_per_cell, rng):
    """Fill flood-cover bins to their share of n, round-robin over one-degree cells, at most cap_per_cell per cell."""
    order = rng.permutation(len(cands))
    by_bin = {k: [cands[i] for i in order if cands[i]["bin"] == k] for k in BIN_SHARE}
    taken, per_cell = [], {}
    for k, share in BIN_SHARE.items():
        want = int(round(n * share))
        pool = by_bin[k]
        cells = sorted({c["cell"] for c in pool})
        queues = {c: [x for x in pool if x["cell"] == c] for c in cells}
        got = 0
        while got < want and any(queues.values()):
            for c in cells:
                if got >= want:
                    break
                q = queues[c]
                while q and per_cell.get(c, 0) >= cap_per_cell:
                    q.clear()
                if q:
                    taken.append(q.pop(0))
                    per_cell[c] = per_cell.get(c, 0) + 1
                    got += 1
    return taken


# ------------------------------------------------------------------ sampling
def sample_2022(a):
    rng = np.random.default_rng(2022)
    used = {(r["mask_file"], int(r["bi"]), int(r["bj"])) for r in csv.DictReader(open(DATA / "00_raw_downloads" / "chip_candidates.csv"))}
    held = held_out_centres()
    pak = pakistan()
    from shapely.geometry import Point
    cands, t0 = [], time.time()
    files = sorted(glob.glob(str(MASKS / "*.tif")))
    for i, f in enumerate(files):
        n = os.path.basename(f)
        ts, orb, tile = re.search(r"MASKED_(\d{8}T\d{6})__VV_([AD]\d{3})_(E\d{3}N\d{3}T3)", n).groups()
        with rasterio.open(f) as s:
            k = 8                                              # decimated read: 64 x 64 cells per 512-px block
            a8 = s.read(1, out_shape=(s.height // k, s.width // k), resampling=Resampling.nearest)
            nb, b8 = (s.height // B), B // k
            blk = a8[:nb * b8, :nb * b8].reshape(nb, b8, nb, b8).transpose(0, 2, 1, 3).reshape(nb, nb, -1)
            valid = (blk != 255).mean(-1)
            flood = (blk == 1).sum(-1) / np.maximum(1, (blk != 255).sum(-1))
            for bi, bj in zip(*np.nonzero(valid >= 0.7)):
                if (n, int(bi), int(bj)) in used:
                    continue
                x, y = s.transform * ((bj + 0.5) * B, (bi + 0.5) * B)
                lon, lat = (v[0] for v in wtransform(s.crs, "EPSG:4326", [x], [y]))
                c = cell_of(lon, lat)
                if c in TEST_CELLS or c in VAL_CELLS or near_held_out(lon, lat, held) or not pak.contains(Point(lon, lat)):
                    continue
                cands.append(dict(ts=ts, orbit=orb, tile=tile, mask_file=n, bi=int(bi), bj=int(bj),
                                  valid=round(float(valid[bi, bj]), 3), flood_frac=round(float(flood[bi, bj]), 4),
                                  bin=bin_of(flood[bi, bj]), lon=round(lon, 5), lat=round(lat, 5), cell=f"{c[0]}E_{c[1]}N"))
        if (i + 1) % 20 == 0:
            print(f"  {i + 1}/{len(files)} masks, {len(cands)} candidate blocks ({time.time() - t0:.0f}s)", flush=True)
    # one block position per date: avoid near-identical repeats of the same place on the same day
    seen, uniq = set(), []
    for c in cands:
        key = (c["ts"][:8], round(c["lon"] / 0.05), round(c["lat"] / 0.05))
        if key not in seen:
            seen.add(key)
            uniq.append(c)
    take = choose(uniq, a.n, a.cap, rng)
    for j, c in enumerate(take):
        c["chip_id"] = f"TX{j:04d}"
    write_csv(V2 / "candidates_tuwien2022x.csv", take)
    summarise(take)


def stac_items(year, min_flooded):
    feats, body = [], {"collections": ["GFM"], "bbox": PAK_BBOX, "limit": 200,
                       "datetime": f"{year}-07-01T00:00:00Z/{year}-10-31T23:59:59Z"}
    url, method = STAC, "POST"
    while url:
        req = urllib.request.Request(url, data=json.dumps(body).encode() if method == "POST" else None,
                                     headers={"Content-Type": "application/json"})
        r = json.load(urllib.request.urlopen(req, timeout=180))
        feats += [f for f in r["features"] if (f["properties"].get("flooded_pixels") or 0) >= min_flooded]
        nxt = next((lk for lk in r.get("links", []) if lk.get("rel") == "next"), None)
        if not nxt:
            break
        url, method = nxt["href"], nxt.get("method", "GET")
        body = nxt.get("body", body)
    return feats


def sample_gfm(a):
    from rasterio.windows import Window
    from shapely.geometry import Point, shape
    rng = np.random.default_rng(a.year)
    pak = pakistan()
    held = held_out_centres() if a.year == 2024 else np.zeros((0, 2))
    feats = stac_items(a.year, a.min_flooded)
    feats = [f for f in feats if shape(f["geometry"]).intersects(pak)]
    print(f"{a.year}: {len(feats)} GFM items over Pakistan with >= {a.min_flooded} flooded pixels", flush=True)
    # spread over passes: at most 2 items per (date, tile), largest floods first, at most a.max_items items
    feats.sort(key=lambda f: -f["properties"]["flooded_pixels"])
    picked, per = [], {}
    for f in feats:
        key = (f["properties"]["datetime"][:10], f["properties"]["Equi7Tile"])
        if per.get(key, 0) < 2 and per.get(key[0], 0) < 6:
            picked.append(f)
            per[key] = per.get(key, 0) + 1
            per[key[0]] = per.get(key[0], 0) + 1
        if len(picked) >= a.max_items:
            break
    cands, t0 = [], time.time()
    for i, f in enumerate(picked):
        hrefs = {k: f["assets"][k]["href"] for k in ("ensemble_flood_extent", "ensemble_likelihood", "exclusion_mask",
                                                     "reference_water_mask") if k in f["assets"]}
        try:
            with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", GDAL_HTTP_MAX_RETRY="5"):
                with rasterio.open(hrefs["ensemble_flood_extent"]) as s:
                    k = 16
                    fl = s.read(1, out_shape=(s.height // k, s.width // k), resampling=Resampling.nearest)
                    T, crs, H = s.transform, s.crs, s.height
                with rasterio.open(hrefs["exclusion_mask"]) as s:
                    ex = s.read(1, out_shape=(s.height // k, s.width // k), resampling=Resampling.nearest)
        except Exception as e:
            print("  skip", f["id"], type(e).__name__, flush=True)
            continue
        nb, b16 = H // B, B // k
        sub = lambda x: x[:nb * b16, :nb * b16].reshape(nb, b16, nb, b16).transpose(0, 2, 1, 3).reshape(nb, nb, -1)
        F, E = sub(fl), sub(ex)
        ok = (F != 255) & (E != 1)
        valid, flood = ok.mean(-1), ((F == 1) & ok).sum(-1) / np.maximum(1, ok.sum(-1))
        local = []
        for bi, bj in zip(*np.nonzero(valid >= 0.7)):
            x, y = T * ((bj + 0.5) * B, (bi + 0.5) * B)
            lon, lat = (v[0] for v in wtransform(crs, "EPSG:4326", [x], [y]))
            if not pak.contains(Point(lon, lat)):
                continue
            c = cell_of(lon, lat)
            local.append(dict(ts=f["properties"]["datetime"].replace("-", "").replace(":", "")[:15], orbit="",
                              tile=f["properties"]["Equi7Tile"], item=f["id"], bi=int(bi), bj=int(bj),
                              valid=round(float(valid[bi, bj]), 3), flood_frac=round(float(flood[bi, bj]), 4),
                              bin=bin_of(flood[bi, bj]), lon=round(lon, 5), lat=round(lat, 5), cell=f"{c[0]}E_{c[1]}N",
                              near_held_out=near_held_out(lon, lat, held), **{f"href_{k}": v for k, v in hrefs.items()}))
        want = {"none": 1, "low": 2, "mid": 3, "high": 3}
        for b, m in want.items():
            pool = [c for c in local if c["bin"] == b]
            for j in rng.permutation(len(pool))[:m]:
                cands.append(pool[j])
        print(f"  {i + 1}/{len(picked)} items, {len(cands)} candidates ({time.time() - t0:.0f}s)", flush=True)
    take = choose(cands, a.n, a.cap, rng)
    for j, c in enumerate(take):
        c["chip_id"] = f"G{a.year % 100:02d}{j:04d}"
    write_csv(V2 / f"candidates_gfm{a.year}.csv", take)
    summarise(take)


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    print("wrote", path, len(rows), "chips")


def summarise(rows):
    from collections import Counter
    print("bins:", dict(Counter(r["bin"] for r in rows)))
    print("cells:", dict(sorted(Counter(r["cell"] for r in rows).items())))
    print("dates:", len({r["ts"][:8] for r in rows}))


# ------------------------------------------------------------------ fetch + build
def fetch(a):
    import fetch_s1_chips as F
    rows = list(csv.DictReader(open(V2 / f"candidates_{a.source}.csv")))
    out = V2 / f"s1_{a.source}"
    out.mkdir(parents=True, exist_ok=True)
    from concurrent.futures import ThreadPoolExecutor, as_completed
    t0, counts = time.time(), {}
    with ThreadPoolExecutor(a.workers) as ex, open(out / "fetch_log.csv", "a", newline="") as log:
        w = csv.writer(log)
        futs = {ex.submit(F.fetch_one, dict(chip_id=r["chip_id"], ts=r["ts"], lon=r["lon"], lat=r["lat"], orbit=r.get("orbit", "")), out): r
                for r in rows}
        for i, f in enumerate(as_completed(futs), 1):
            try:
                cid, st, info = f.result()
            except Exception as e:
                cid, st, info = futs[f]["chip_id"], "error", f"{type(e).__name__}: {str(e)[:100]}"
            counts[st] = counts.get(st, 0) + 1
            w.writerow([cid, st, info])
            if i % 25 == 0 or i == len(rows):
                print(f"  {i}/{len(rows)} ({time.time() - t0:.0f}s) {counts}", flush=True)


def relative_orbit(item_id):
    """Sentinel-1 relative orbit from a Planetary Computer item id (absolute orbit is the 7th field)."""
    p = item_id.split("_")
    try:
        sat, absolute = p[0], int(p[6])
    except (IndexError, ValueError):
        return None
    return ((absolute - 73) % 175 + 1) if sat == "S1A" else ((absolute - 27) % 175 + 1) if sat == "S1B" else None


def fetch_pre(a):
    """Before-flood (March to May, same year, same relative orbit if possible) chip for every downloaded flood chip."""
    import fetch_s1_chips as F
    from concurrent.futures import ThreadPoolExecutor, as_completed
    rows = list(csv.DictReader(open(V2 / f"candidates_{a.source}.csv")))
    src, out = V2 / f"s1_{a.source}", V2 / f"pre_{a.source}"
    out.mkdir(parents=True, exist_ok=True)
    todo = []
    for r in rows:
        f = next(src.glob(f"{r['chip_id']}_*T*.tif"), None)
        if f is None:
            continue
        with rasterio.open(f) as s:
            items = s.tags().get("items", "")
        orb = relative_orbit(items.split(";")[0]) if items else None
        todo.append(dict(chip_id=r["chip_id"], ts=r["ts"], lon=r["lon"], lat=r["lat"], orbit=str(orb) if orb else ""))
    t0, counts = time.time(), {}
    with ThreadPoolExecutor(a.workers) as ex, open(out / "fetch_log.csv", "a", newline="") as log:
        w = csv.writer(log)
        futs = {ex.submit(F.fetch_pre, r, out): r for r in todo}
        for i, f in enumerate(as_completed(futs), 1):
            try:
                cid, st, info = f.result()
            except Exception as e:
                cid, st, info = futs[f]["chip_id"], "error", f"{type(e).__name__}: {str(e)[:100]}"
            counts[st] = counts.get(st, 0) + 1
            w.writerow([cid, st, info])
            if i % 25 == 0 or i == len(todo):
                print(f"  {i}/{len(todo)} ({time.time() - t0:.0f}s) {counts}", flush=True)


def write_pre(source, cid, out, ds, T, crs):
    """Process the before-flood chip exactly like the flood chip (Lee 7x7, dB, int16) into <dataset>/pre/<id>.tif."""
    f = next((V2 / f"pre_{source}").glob(f"PRE_{cid}_*.tif"), None)
    if f is None:
        return ""
    with rasterio.open(f) as s:
        lin = s.read().astype("float32")
        tags = s.tags()
        if s.transform != T:
            return ""
    lin[~np.isfinite(lin) | (lin <= 0)] = np.nan
    stack, _ = td.sar_stack(lin[0], lin[1], 4.4)
    (out / "pre").mkdir(exist_ok=True)
    with rasterio.open(out / "pre" / f"{cid}.tif", "w", driver="GTiff", height=stack.shape[1], width=stack.shape[2], count=4,
                       dtype="int16", nodata=td.NODATA_I16, crs=crs, transform=T, compress="deflate", predictor=2,
                       tiled=True, blockxsize=256, blockysize=256) as o:
        o.write(td.db_to_i16(stack))
        o.descriptions = tuple(td.SAR_BANDS)
        o.update_tags(source="before-flood Sentinel-1 RTC (pre-monsoon)", date=f.stem.split("_")[-1], items=tags.get("items", ""))
    return f"{ds}/pre/{cid}.tif"


_ITEM_CACHE = {}


def item_hrefs(item_id):
    """All asset links of one GFM item (looked up once per item)."""
    if item_id not in _ITEM_CACHE:
        url = f"https://stac.eodc.eu/api/v1/collections/GFM/items/{item_id}"
        with urllib.request.urlopen(url, timeout=120) as f:
            _ITEM_CACHE[item_id] = {k: v["href"] for k, v in json.load(f)["assets"].items()}
    return _ITEM_CACHE[item_id]


def gfm_label(r, T, crs, shape, member="ensemble"):
    """member 'ensemble' = GFM majority vote of TUW, DLR and LIST; 'tuw' = the TU Wien algorithm alone (the same
    algorithm family as the 2022 TU Wien training labels)."""
    from independent_check import read_on_grid
    if member == "ensemble":
        h_fl, h_lk = r["href_ensemble_flood_extent"], r["href_ensemble_likelihood"]
    else:
        h = item_hrefs(r["item"])
        h_fl, h_lk = h[f"{member}_flood_extent"], h[f"{member}_likelihood"]
    fl = read_on_grid(h_fl, T, crs, shape)
    lk = read_on_grid(h_lk, T, crs, shape)
    ex = read_on_grid(r["href_exclusion_mask"], T, crs, shape)
    rw = read_on_grid(r["href_reference_water_mask"], T, crs, shape) if r.get("href_reference_water_mask") else np.zeros(shape, "uint8")
    uncertain = (lk != 255) & (lk > LIKELY_LOW) & (lk < LIKELY_HIGH)
    return fl, (fl != 255) & (ex != 1) & ~uncertain, np.isin(rw, (1, 2))


def build(a):
    from build_training_data import qc
    rows = list(csv.DictReader(open(V2 / f"candidates_{a.source}.csv")))
    ds = DATASET[a.source] + ("" if a.label == "ensemble" or not a.source.startswith("gfm") else f"_{a.label}")
    out = DATA / "01_chips" / ds
    (out / "sar").mkdir(parents=True, exist_ok=True)
    (out / "labels").mkdir(parents=True, exist_ok=True)
    jrc = td.JRC(sorted(glob.glob(str(JRC_DIR / "**" / "occurrence_*.tif"), recursive=True)),
                 sorted(glob.glob(str(JRC_DIR / "**" / "seasonality_*.tif"), recursive=True)))
    res, t0 = [], time.time()
    srcs = {r["chip_id"]: next((V2 / f"s1_{a.source}").glob(f"{r['chip_id']}_*T*.tif"), None) for r in rows}
    labels_gfm = {}
    if a.source.startswith("gfm"):              # read the GFM label windows in parallel (network bound)
        from concurrent.futures import ThreadPoolExecutor

        def job(r):
            with rasterio.open(srcs[r["chip_id"]]) as s:
                T_, crs_, sh = s.transform, s.crs, (s.height, s.width)
            try:
                return r["chip_id"], gfm_label(r, T_, crs_, sh, a.label)
            except Exception as e:
                return r["chip_id"], e
        with ThreadPoolExecutor(a.workers) as ex:
            for k, (cid, v) in enumerate(ex.map(job, [r for r in rows if srcs[r["chip_id"]]]), 1):
                labels_gfm[cid] = v
                if k % 50 == 0:
                    print(f"  {k} GFM label windows read ({time.time() - t0:.0f}s)", flush=True)
    for i, r in enumerate(rows):
        cid = r["chip_id"]
        src = srcs[cid]
        if src is None:
            continue
        with rasterio.open(src) as s:
            lin = s.read().astype("float32")
            T, crs = s.transform, s.crs
        lin[~np.isfinite(lin) | (lin <= 0)] = np.nan
        stack, sar_ok = td.sar_stack(lin[0], lin[1], 4.4)
        perm, _ = jrc.permanent(T, crs, lin.shape[1:])
        if a.source == "tuwien2022x":
            src_lab = td.tuwien_label_on_grid(str(MASKS / r["mask_file"]), int(r["bi"]), int(r["bj"]), T, crs, lin.shape[1:])
            lab_ok = (src_lab != 255) | (perm == 1)
            label_type, source = "tuwien_auto", "TU Wien FLOOD-HM-MASKED"
        else:
            got = labels_gfm.get(cid)
            if got is None or isinstance(got, Exception):
                print("  label read failed", cid, type(got).__name__, flush=True)
                continue
            src_lab, ok, gfm_water = got
            lab_ok = (ok & ~(gfm_water & (perm != 1))) | (perm == 1)
            label_type, source = f"gfm_{a.label}", f"Copernicus GFM {a.label} flood extent"
        labels = td.make_labels(src_lab, lab_ok, sar_ok, perm, label_includes_permanent=False)
        tags = dict(source=f"Sentinel-1 RTC gamma0 (Planetary Computer) + {source}", acquisition=r["ts"],
                    orbit=r.get("orbit", ""), equi7_tile=r["tile"], gfm_item=r.get("item", ""))
        td.write_chip(out / "sar" / f"{cid}.tif", out / "labels" / f"{cid}.tif", stack, labels, T, crs, tags)
        st = td.chip_stats(labels)
        pre_rel = write_pre(a.source, cid, out, ds, T, crs)
        res.append(dict(chip_id=cid, dataset=ds, label_type=label_type, date=r["ts"][:8], acquisition=r["ts"],
                        orbit=r.get("orbit", ""), tile=r["tile"], lon=r["lon"], lat=r["lat"], sample_bin=r["bin"],
                        perm_source="JRC_GSW_v1.4", sar_file=f"{ds}/sar/{cid}.tif", label_file=f"{ds}/labels/{cid}.tif",
                        near_held_out=r.get("near_held_out", "False"), pre_file=pre_rel, **st, **qc(stack, labels)))
        if (i + 1) % 50 == 0:
            print(f"  {i + 1}/{len(rows)} built ({time.time() - t0:.0f}s)", flush=True)
    write_csv(DATA / "01_chips" / f"{ds}_chips.csv", res)


def build_pre(a):
    """Attach before-flood chips to already built chips (no label re-read): fills <dataset>/pre/ and pre_file."""
    import pandas as pd
    ds = DATASET[a.source]
    f = DATA / "01_chips" / f"{ds}_chips.csv"
    d = pd.read_csv(f)
    out = DATA / "01_chips" / ds
    got = []
    for _, r in d.iterrows():
        with rasterio.open(DATA / "01_chips" / r.sar_file) as s:
            T, crs = s.transform, s.crs
        got.append(write_pre(a.source, r.chip_id, out, ds, T, crs))
    d["pre_file"] = got
    d.to_csv(f, index=False)
    print(ds, "chips with a before-flood image:", sum(bool(x) for x in got), "of", len(d))


# ------------------------------------------------------------------ split
def split(a):
    import pandas as pd
    m = pd.read_csv(DATA / "02_splits" / "manifest.csv")
    parts = [m]
    for src, ds in DATASET.items():
        if src.startswith("gfm") and a.label != "ensemble":
            ds = f"{ds}_{a.label}"
        f = DATA / "01_chips" / f"{ds}_chips.csv"
        if not f.exists():
            continue
        d = pd.read_csv(f)
        cells = [cell_of(x, y) for x, y in zip(d.lon, d.lat)]
        d["cell"] = [f"{c[0]}E_{c[1]}N" for c in cells]
        near = d.get("near_held_out", pd.Series(False, index=d.index)).astype(str).eq("True")
        if src == "tuwien2022x":
            d["split"] = "train"
        elif src == "gfm2024":
            d["split"] = ["test_extra_2024" if c in TEST_CELLS else "val_extra_2024" if c in VAL_CELLS
                          else "excluded_buffer" if nh else "train" for c, nh in zip(cells, near)]
        elif src == "gfm2023":
            d["split"] = "val"
            d["dataset_role"] = "val_2023"
        elif src == "gfm2025":
            d["split"] = "test_unseen_2025"
        parts.append(d)
    df = pd.concat(parts, ignore_index=True)
    new = df.index >= len(m)
    flags = []
    for _, r in df[new].iterrows():
        f = []
        if r.valid_frac < 0.5:
            f.append("low_valid")
        if r.water_frac > 0.01 and pd.notna(r.vv_water_mean_db) and r.vv_water_mean_db > r.vv_land_mean_db - 2:
            f.append("label_sar_disagree")
        flags.append(";".join(f))
    df.loc[new, "qc_flags"] = flags
    df.loc[new, "use_for_training"] = df.loc[new, "split"].eq("train") & ~df.loc[new, "qc_flags"].str.contains("low_valid|label_sar_disagree")
    df.to_csv(DATA / "02_splits" / ("manifest_v2.csv" if a.label == "ensemble" else f"manifest_v2_{a.label}.csv"), index=False)
    print(df.groupby(["dataset", "split"]).size().to_string())
    print("new chips failing QC:", int(df[new].qc_flags.str.contains("label_sar_disagree").sum()))


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("sample-2022")
    p.add_argument("--n", type=int, default=900)
    p.add_argument("--cap", type=int, default=60, help="max new chips per one-degree cell")
    p = sp.add_parser("sample-gfm")
    p.add_argument("--year", type=int, required=True)
    p.add_argument("--n", type=int, default=300)
    p.add_argument("--cap", type=int, default=40)
    p.add_argument("--min-flooded", type=int, default=50000, help="GFM flooded pixels per item (20 m: 50000 = 20 km2)")
    p.add_argument("--max-items", type=int, default=60)
    for name in ("fetch", "fetch-pre", "build", "build-pre"):
        p = sp.add_parser(name)
        p.add_argument("--source", required=True, choices=list(DATASET))
        p.add_argument("--workers", type=int, default=6)
        p.add_argument("--label", default="ensemble", choices=["ensemble", "tuw"],
                       help="GFM label: 3-algorithm ensemble (default) or the TU Wien member alone")
    p = sp.add_parser("split")
    p.add_argument("--label", default="ensemble", choices=["ensemble", "tuw"],
                   help="tuw: GFM chips use their TU Wien-member labels; writes manifest_v2_tuw.csv")
    a = ap.parse_args()
    {"sample-2022": sample_2022, "sample-gfm": sample_gfm, "fetch": fetch, "fetch-pre": fetch_pre, "build": build, "build-pre": build_pre,
     "split": split}[a.cmd](a)


if __name__ == "__main__":
    main()
