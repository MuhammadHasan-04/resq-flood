"""Independent accuracy check of the flood model against references that are NOT the TU Wien training labels.

  python scripts/independent_check.py gfm      --model runs/M2/best_model.json   # 1. other algorithms, test chips
  python scripts/independent_check.py unosat   --model runs/M2/best_model.json   # 2. Sentinel-2 optical, Dadu 31 Aug 2022
  python scripts/independent_check.py emsr629  --model runs/M2/best_model.json   # 3. SPOT optical, Larkana/Shikarpur/Jacobabad

1. gfm: Copernicus Global Flood Monitoring runs three separate flood algorithms on every Sentinel-1 pass:
   TUW (TU Wien, the source of our labels), DLR and LIST. DLR and LIST are independent of our labels. For every
   held-out test chip the GFM maps of the SAME radar pass are read (only the chip window, over HTTP) and compared
   with the model and with the TU Wien label.
2. unosat: UNOSAT water extent from a Sentinel-2 optical image of 31 Aug 2022 (independent sensor, one day after
   the 30 Aug radar pass), compared over the Dadu test cells.
3. emsr629: Copernicus EMS rapid-mapping flood delineation from SPOT 6 m optical imagery (30 Aug 2022).

Fair comparison: only pixels that every map can judge are counted. Permanent water (JRC) and GFM reference water
are left out (they are not flood), as are GFM exclusion pixels (radar cannot see water there) and no-data.
Scores: CSI (= IoU of the flood class), precision, recall, with a 95 % bootstrap interval over chips.
Reports go to <model dir>/independent_check/.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import rasterio
from rasterio.warp import Resampling, reproject, transform_bounds
from rasterio.windows import Window, from_bounds

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from resqflood.detect import FloodDetector  # noqa: E402
from resqflood.train.data import read_manifest  # noqa: E402
from test_cases import DADU, load_chip  # noqa: E402

OUT = ROOT.parent / "outputs"
STAC = "https://stac.eodc.eu/api/v1/search"
GFM_LAYERS = ("tuw_flood_extent", "dlr_flood_extent", "list_flood_extent", "ensemble_flood_extent",
              "exclusion_mask", "reference_water_mask")


# ------------------------------------------------------------------ scoring
class Tally:
    """Pixel counts per chip, so totals and bootstrap intervals come from the same numbers."""

    def __init__(self):
        self.rows = []

    def add(self, chip, pred, ref, ok):
        p, r = pred[ok].astype(bool), ref[ok].astype(bool)
        self.rows.append((chip, int((p & r).sum()), int((p & ~r).sum()), int((~p & r).sum()), int(ok.sum())))

    @staticmethod
    def _score(a):
        tp, fp, fn = a[:, 0].sum(), a[:, 1].sum(), a[:, 2].sum()
        return tp / max(tp + fp + fn, 1), tp / max(tp + fp, 1), tp / max(tp + fn, 1)

    def result(self, n_boot=2000, seed=0):
        if not self.rows:
            return None
        a = np.array([r[1:4] for r in self.rows], float)
        csi, prec, rec = self._score(a)
        rng = np.random.default_rng(seed)
        boots = [self._score(a[rng.integers(0, len(a), len(a))])[0] for _ in range(n_boot)]
        lo, hi = np.percentile(boots, [2.5, 97.5])
        return dict(csi=round(float(csi), 4), csi_95=[round(float(lo), 4), round(float(hi), 4)],
                    precision=round(float(prec), 4), recall=round(float(rec), 4), chips=len(self.rows),
                    flood_px_ref=int(a[:, 0].sum() + a[:, 2].sum()), px=int(sum(r[4] for r in self.rows)))


# ------------------------------------------------------------------ GFM access (anonymous STAC + windowed reads)
def gfm_items(ts: str, tile: str, cache: dict):
    """GFM items of the radar pass that starts at ts (e.g. 20220830T012550) on Equi7 tile E015N027T3."""
    key = (ts, tile)
    if key not in cache:
        t = datetime.strptime(ts, "%Y%m%dT%H%M%S")
        body = {"collections": ["GFM"], "limit": 50,
                "datetime": f"{(t - timedelta(seconds=90)):%Y-%m-%dT%H:%M:%SZ}/{(t + timedelta(seconds=90)):%Y-%m-%dT%H:%M:%SZ}",
                "query": {"Equi7Tile": {"eq": f"AS020M_{tile}"}}}
        req = urllib.request.Request(STAC, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
        feats = json.load(urllib.request.urlopen(req, timeout=120))["features"]
        feats = [f for f in feats if f["properties"].get("Equi7Tile") == f"AS020M_{tile}"]
        cache[key] = sorted(feats, key=lambda f: abs((datetime.strptime(f["properties"]["datetime"][:19], "%Y-%m-%dT%H:%M:%S") - t).total_seconds()))
    return cache[key]


def read_on_grid(href, T, crs, shape):
    """Read only the window of a remote COG that covers the chip, then put it on the chip grid (nearest)."""
    H, W = shape
    b = rasterio.transform.array_bounds(H, W, T)
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", GDAL_HTTP_MAX_RETRY="4", GDAL_HTTP_RETRY_DELAY="2"):
        with rasterio.open(href) as s:
            sb = transform_bounds(crs, s.crs, *b, densify_pts=21)
            w = from_bounds(*sb, s.transform).round_offsets().round_lengths()
            w = Window(w.col_off - 2, w.row_off - 2, w.width + 4, w.height + 4)
            a = s.read(1, window=w, boundless=True, fill_value=255)
            wt = s.window_transform(w)
            out = np.full(shape, 255, "uint8")
            reproject(a, out, src_transform=wt, src_crs=s.crs, dst_transform=T, dst_crs=crs,
                      resampling=Resampling.nearest, src_nodata=255, dst_nodata=255)
    return out


def gfm_layers(row, T, crs, shape, cache_dir: Path, stac_cache: dict):
    f = cache_dir / f"{row['chip_id']}.npz"
    if f.exists():
        z = np.load(f)
        return {k: z[k] for k in z.files}
    items = gfm_items(str(row["acquisition"])[:15], row["tile"], stac_cache)
    out = {}
    for it in items:                         # the pass may be split over several items; fill gaps from the next one
        for k in GFM_LAYERS:
            if k not in it["assets"]:
                continue
            a = read_on_grid(it["assets"][k]["href"], T, crs, shape)
            out[k] = a if k not in out else np.where(out[k] == 255, a, out[k])
        if all(k in out and (out[k] != 255).mean() > 0.95 for k in GFM_LAYERS[:4]):
            break
    out["n_items"] = np.array(len(items))
    cache_dir.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(f, **out)
    return out


# ------------------------------------------------------------------ 1. GFM algorithms on the test chips
def run_gfm(a, det):
    rows = [r for r in read_manifest(a.data) if r["split"] == "test"]
    cache_dir = OUT / "INDEPENDENT_REFERENCE" / "gfm_test_chips"
    pairs = {"model vs DLR": ("model", "dlr"), "model vs LIST": ("model", "list"),
             "model vs DLR+LIST agree": ("model", "consensus"), "model vs GFM ensemble": ("model", "ensemble"),
             "model vs GFM TUW": ("model", "tuw"),
             "TU Wien label vs DLR": ("label", "dlr"), "TU Wien label vs LIST": ("label", "list"),
             "TU Wien label vs DLR+LIST agree": ("label", "consensus"), "DLR vs LIST": ("dlr", "list")}
    groups = {"all 75 test chips": lambda r: True,
              "Dadu district (36)": lambda r: DADU[0] <= float(r["lon"]) <= DADU[2] and DADU[1] <= float(r["lat"]) <= DADU[3]}
    tallies = {(g, p): Tally() for g in groups for p in pairs}
    stac_cache, t0, missing = {}, time.time(), []
    for i, r in enumerate(rows):
        vv, vh, T, crs, lab = load_chip(a.data, r)
        g = gfm_layers(r, T, crs, vv.shape, cache_dir, stac_cache)
        if not all(k in g for k in GFM_LAYERS[:4]):
            missing.append(r["chip_id"])
            continue
        res = det.detect(vv, vh, T, crs)
        m = {"model": np.isin(res["classes"], (2, 4)), "label": lab[1] == 1,
             "tuw": g["tuw_flood_extent"] == 1, "dlr": g["dlr_flood_extent"] == 1, "list": g["list_flood_extent"] == 1,
             "ensemble": g["ensemble_flood_extent"] == 1}
        m["consensus"] = m["dlr"]
        both_known = (g["dlr_flood_extent"] != 255) & (g["list_flood_extent"] != 255)
        ok = (res["valid"] & (lab[1] != 255) & (lab[3] == 1) & both_known & (g["tuw_flood_extent"] != 255)
              & (g["ensemble_flood_extent"] != 255)
              & (g.get("exclusion_mask", np.zeros_like(lab[0])) != 1) & ~np.isin(g.get("reference_water_mask", np.zeros_like(lab[0])), (1, 2)))
        agree = m["dlr"] == m["list"]
        for gname, sel in groups.items():
            if not sel(r):
                continue
            for pname, (x, y) in pairs.items():
                tallies[(gname, pname)].add(r["chip_id"], m[x], m[y], ok & agree if y == "consensus" else ok)
        if (i + 1) % 10 == 0:
            print(f"  {i + 1}/{len(rows)} chips ({time.time() - t0:.0f}s)", flush=True)
    results = {g: {p: tallies[(g, p)].result() for p in pairs} for g in groups}
    return dict(results=results, missing_gfm=missing)


# ------------------------------------------------------------------ 2. UNOSAT optical maps over Dadu, 29-31 Aug 2022
UNOSAT_GDB = OUT / "INDEPENDENT_REFERENCE" / "unosat_sindh_31aug2022" / "FL20220808PAK.gdb"
UNOSAT_REFS = {
    "UNOSAT Sentinel-2, 31 Aug (optical, 1 day later)": ("S2_20220831_FloodExtent_Sindh", "S2_20220831_AnalysisExtent_Sindh"),
    "UNOSAT Landsat-8, 29 Aug (optical, 1 day earlier)": ("LS8_20220829_FloodExtent_Punjab_Sindh", "LS8_20220829_AnalysisExtent_Punjab_Sindh"),
    "UNOSAT Sentinel-1, 27 Aug (other radar algorithm, 3 days earlier)": ("S1_20220827_FloodExtent_Sindh_Balochistan",
                                                                         "S1_20220827_AnalysisExtent_Sindh_Balochistan"),
}
DADU_SCENE = [OUT / "DEMO_IMAGES" / "02_full_scene_dadu" / "dadu_district_20220830_VV_dB.tif",
              OUT / "DEMO_IMAGES" / "02_full_scene_dadu" / "dadu_district_20220830_VH_dB.tif"]
TUW_DADU_30AUG = OUT / "DADU_DATA" / "03_TU_Wien_Flood_Masks" / "a_daily_masks_clipped_to_Dadu" / "dadu_tuwien_flood_20220830_D078.tif"
BLOCK = 256                                   # bootstrap unit: 256 x 256 px blocks (about 5 x 5 km)


def rasterize_layer(gdb, layer, T, shape):
    import pyogrio
    from rasterio.features import rasterize
    b = rasterio.transform.array_bounds(*shape, T)
    df = pyogrio.read_dataframe(gdb, layer=layer, bbox=(b[0], b[1], b[2], b[3]))
    if df.empty:
        return np.zeros(shape, bool)
    df = df.set_crs("EPSG:4326", allow_override=True)
    return rasterize(((g, 1) for g in df.geometry if g is not None and not g.is_empty), out_shape=shape, transform=T,
                     fill=0, dtype="uint8").astype(bool)


def block_tally(pred, ref, ok):
    t = Tally()
    H, W = ok.shape
    for i in range(0, H, BLOCK):
        for j in range(0, W, BLOCK):
            s = (slice(i, i + BLOCK), slice(j, j + BLOCK))
            if ok[s].sum() > 0.2 * BLOCK * BLOCK:
                t.add(f"{i}_{j}", pred[s], ref[s], ok[s])
    return t.result()


def run_unosat(a, det):
    from resqflood.sar_io import load_any
    data = load_any([str(p) for p in DADU_SCENE])
    res = det.detect(data["vv"], data["vh"], data["transform"], data["crs"])
    T, crs, shape = data["transform"], data["crs"], res["classes"].shape
    model = np.isin(res["classes"], (2, 4))
    occ, sea = det.jrc_layers(T, crs, shape, [])
    perm = (sea == 12) | ((occ != 255) & (occ >= 80))
    tuw = np.full(shape, 255, "uint8")
    with rasterio.open(TUW_DADU_30AUG) as s:
        reproject(rasterio.band(s, 1), tuw, dst_transform=T, dst_crs=crs, resampling=Resampling.nearest,
                  src_nodata=255, dst_nodata=255)
    base = res["valid"] & ~perm
    results = {}
    for name, (flood_l, extent_l) in UNOSAT_REFS.items():
        ref = rasterize_layer(str(UNOSAT_GDB), flood_l, T, shape)
        ext = rasterize_layer(str(UNOSAT_GDB), extent_l, T, shape)
        ok = base & ext
        ok_tuw = ok & (tuw != 255)
        results[name] = {
            "model (all analysed pixels)": block_tally(model, ref, ok),
            "model (pixels TU Wien could judge)": block_tally(model, ref, ok_tuw),
            "TU Wien label 30 Aug (same pixels)": block_tally(tuw == 1, ref, ok_tuw),
        }
        cov = 100 * ok.sum() / max(res["valid"].sum(), 1)
        print(f"{name}: {cov:.0f}% of the Dadu scene analysed by UNOSAT and usable", flush=True)
    return dict(results=results, scene_flood_km2=res["flood_km2"], mode=res["mode"])


# ------------------------------------------------------------------ 3. Copernicus EMS EMSR629 (SPOT optical, 30 Aug 2022)
EMS_DIR = OUT / "INDEPENDENT_REFERENCE" / "cems_emsr629"
EMS_AOIS = {"AOI01 Larkana": "EMSR629_AOI01_DEL_PRODUCT_r1_RTP01_v2_vector",
            "AOI02 Shikarpur": "EMSR629_AOI02_DEL_PRODUCT_r1_RTP01_v1_vector",
            "AOI03 Jacobabad": "EMSR629_AOI03_DEL_PRODUCT_r1_RTP01_v1_vector"}
EMS_PASS = "20220830T012600"                 # Sentinel-1A descending orbit 78 over upper Sindh, 30 Aug 2022


def gfm_by_bbox(bounds, t, T, crs, shape):
    body = {"collections": ["GFM"], "bbox": list(bounds), "limit": 20,
            "datetime": f"{(t - timedelta(minutes=3)):%Y-%m-%dT%H:%M:%SZ}/{(t + timedelta(minutes=3)):%Y-%m-%dT%H:%M:%SZ}"}
    req = urllib.request.Request(STAC, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    feats = json.load(urllib.request.urlopen(req, timeout=120))["features"]
    out = {}
    for it in feats:
        for k in GFM_LAYERS:
            if k in it["assets"]:
                a = read_on_grid(it["assets"][k]["href"], T, crs, shape)
                out[k] = a if k not in out else np.where(out[k] == 255, a, out[k])
    return out


def run_emsr629(a, det):
    import geopandas as gpd
    from rasterio.features import rasterize
    sys.path.insert(0, str(ROOT / "scripts"))
    import fetch_s1_chips as F
    s1_dir = OUT / "INDEPENDENT_REFERENCE" / "s1_20220830_emsr629"
    s1_dir.mkdir(parents=True, exist_ok=True)
    pairs = ("model", "GFM TUW (our label source)", "GFM DLR", "GFM LIST")
    results, t = {}, F.parse_ts(EMS_PASS)
    for aoi, folder in EMS_AOIS.items():
        d = EMS_DIR / folder
        poly = gpd.read_file(next(d.glob("*areaOfInterestA*.shp"))).to_crs(4326)
        flood = gpd.read_file(next(d.glob("*observedEventA*.shp"))).to_crs(4326)
        hydro = gpd.read_file(next(d.glob("*hydrographyA*.shp"))).to_crs(4326)
        w, s, e, n = poly.total_bounds
        step = F.N * F.RES
        tallies = {p: Tally() for p in pairs}
        for lat in np.arange(n - step / 2, s, -step):
            for lon in np.arange(w + step / 2, e, step):
                cid = f"EMS_{aoi[:5]}_{lon:.4f}_{lat:.4f}"
                r = dict(chip_id=cid, ts=EMS_PASS, lon=f"{lon:.5f}", lat=f"{lat:.5f}", orbit="D078")
                F.fetch_one(r, s1_dir)
                f = next(s1_dir.glob(f"{cid}_*.tif"), None)
                if f is None:
                    continue
                with rasterio.open(f) as src:
                    x = src.read().astype("float32")
                    T, crs = src.transform, src.crs
                shape = x.shape[1:]
                res = det.detect(x[0], x[1], T, crs)
                aoi_m = rasterize(((g, 1) for g in poly.geometry), out_shape=shape, transform=T, fill=0).astype(bool)
                ref = rasterize(((g, 1) for g in flood.geometry if g is not None), out_shape=shape, transform=T, fill=0).astype(bool)
                hyd = rasterize(((g, 1) for g in hydro.geometry if g is not None), out_shape=shape, transform=T, fill=0).astype(bool) \
                    if len(hydro) else np.zeros(shape, bool)
                occ, sea = det.jrc_layers(T, crs, shape, [])
                perm = (sea == 12) | ((occ != 255) & (occ >= 80))
                g = gfm_by_bbox(rasterio.transform.array_bounds(*shape, T)[::-1][::-1], t, T, crs, shape)
                known = all(k in g for k in GFM_LAYERS[:3])
                ok = res["valid"] & aoi_m & ~hyd & ~perm
                if known:
                    ok &= (g["tuw_flood_extent"] != 255) & (g["dlr_flood_extent"] != 255) & (g["list_flood_extent"] != 255)
                    ok &= ~np.isin(g.get("reference_water_mask", np.zeros(shape, "uint8")), (1, 2))
                if ok.sum() < 1000:
                    continue
                maps = {"model": np.isin(res["classes"], (2, 4))}
                if known:
                    maps.update({"GFM TUW (our label source)": g["tuw_flood_extent"] == 1, "GFM DLR": g["dlr_flood_extent"] == 1,
                                 "GFM LIST": g["list_flood_extent"] == 1})
                for p, m in maps.items():
                    tallies[p].add(cid, m, ref, ok)
        results[aoi] = {f"{p} vs EMS SPOT map": tallies[p].result() for p in pairs}
        print(aoi, {p: (tallies[p].result() or {}).get("csi") for p in pairs}, flush=True)
    return dict(results=results)


# ------------------------------------------------------------------ report
def write_report(kind, a, res, extra_lines=()):
    mp = Path(a.model)
    out = (mp if mp.is_dir() else mp.parent) / "independent_check"
    out.mkdir(parents=True, exist_ok=True)
    json.dump(res, open(out / f"{kind}.json", "w"), indent=2)
    L = [f"# Independent check ({kind}): {a.model}", "", f"{time.strftime('%d %b %Y %H:%M')}", "", *extra_lines, "",
         "| Group | Comparison | CSI (= IoU) | 95 % interval | Precision | Recall | Chips |", "|---|---|---|---|---|---|---|"]
    for g, d in res["results"].items():
        for p, s in d.items():
            if s:
                L.append(f"| {g} | {p} | {s['csi']:.3f} | {s['csi_95'][0]:.3f} to {s['csi_95'][1]:.3f} | {s['precision']:.3f} | "
                         f"{s['recall']:.3f} | {s['chips']} |")
    if res.get("missing_gfm"):
        L += ["", f"Chips without GFM maps for the same pass: {', '.join(res['missing_gfm'])}"]
    (out / f"{kind.upper()}_REPORT.md").write_text("\n".join(L), encoding="utf8")
    print("\n".join(L))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("check", choices=["gfm", "unosat", "emsr629"])
    ap.add_argument("--model", default=str(ROOT / "runs" / "M2" / "best_model.json"))
    ap.add_argument("--data", default=str(OUT / "FLOOD_TRAINING_DATA"))
    ap.add_argument("--jrc-dir", default=str(OUT / "datasets" / "jrc_global_surface_water_pakistan"))
    a = ap.parse_args()
    det = FloodDetector.from_model_file(a.model, jrc_dir=a.jrc_dir, norm_stats=str(Path(a.data) / "02_splits" / "norm_stats.json"),
                                        download_jrc=False)
    print("detector:", det.mode, flush=True)
    if a.check == "gfm":
        res = run_gfm(a, det)
        write_report("gfm", a, res, [
            "References: Copernicus Global Flood Monitoring maps of the same Sentinel-1 pass. DLR and LIST are algorithms "
            "independent of TU Wien (our label source). 'DLR+LIST agree' counts only pixels where both agree.",
            "Pixels counted: valid in all maps, not permanent water (JRC), not GFM reference water, not GFM exclusion."])
    elif a.check == "unosat":
        res = run_unosat(a, det)
        write_report("unosat", a, res, [
            "Model run on the Sentinel-1 pass of 30 Aug 2022 over Dadu district (the held-out test area).",
            "References: UNOSAT flood extents (flood = water outside normal water), compared only inside UNOSAT's analysed "
            "area (clouds excluded) and outside JRC permanent water. Bootstrap unit: 256 x 256 px blocks.",
            "Optical maps miss water under crops and can differ by a day of water movement; the TU Wien row shows how "
            "close the training labels themselves come to the same reference."])
    else:
        res = run_emsr629(a, det)
        write_report("emsr629", a, res, [
            f"Model run on the Sentinel-1 pass of 30 Aug 2022 (descending orbit 78, {EMS_PASS}), the day the SPOT images "
            "were taken. Reference: Copernicus EMS rapid-mapping 'flooded area' polygons (delineation products).",
            "Counted only inside each area of interest, outside EMS hydrography (normal water), JRC permanent water and GFM "
            "reference water, where all GFM algorithms gave an answer. Bootstrap unit: 512 x 512 px chips.",
            "These three towns lie in model training cells (68E27N, 68E28N): this checks agreement with an independent "
            "optical map, not held-out accuracy."])


if __name__ == "__main__":
    main()
