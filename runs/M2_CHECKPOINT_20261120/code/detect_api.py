"""Flood-detection web service for the ResQFlood web app (the React prototype calls it from its Flood Detection page).

  uvicorn resqflood.api.detect_api:app --host 0.0.0.0 --port 8000        # from the repo root, inside the torch env

Endpoints
  GET  /api/health          model and device in use, number of prepared demo cases
  POST /api/detect          multipart upload: files (1..n images), reference (optional pre-flood images),
                            location ("west south east north" or "lat, lon"), pixel_m, tta
                            -> one result per image: verdict, areas, notes and the maps as PNG data URLs
  GET  /api/demo            the prepared demo cases (DEMO_IMAGES/expected.csv)
  POST /api/demo/{case}     run one prepared case and compare with its expected answer
  GET  /api/live/places     places in Pakistan for the live satellite search
  GET  /api/live/passes     Sentinel-1 passes over a place (newest first)
  POST /api/live            fetch a Sentinel-1 pass from Microsoft Planetary Computer and detect floods on it
                            (JSON: place or lat/lon, size_km, when, source rtc|grd, before, optical)
If the built web app is found (RESQ_FRONTEND_DIST or ../resqflood-prototype/dist) it is served at "/", so one
command gives the whole application at http://localhost:8000.

The service uses the same App.run_scene as the Gradio interface and the test scripts, so every input rule
(GeoTIFF units, VV/VH pairs, Sentinel-1 GRD zip, PNG/JPG with a location, pre-flood image, refusals) is identical.
Settings come from environment variables: RESQ_MODEL, RESQ_DATA, RESQ_JRC, RESQ_DEMO, RESQ_FRONTEND_DIST.
"""
from __future__ import annotations

import base64
import io
import os
import re
import shutil
import sys
import tempfile
import threading
import traceback
from pathlib import Path

import numpy as np
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "app"))
sys.path.insert(0, str(ROOT / "scripts"))
from flood_app import App, fb_img, group_scenes, pair_reference, prob_img  # noqa: E402
from resqflood import render  # noqa: E402
from resqflood.sar_io import InputError, is_label_file, load_any  # noqa: E402

OUT = ROOT.parent / "outputs"
MODEL = os.environ.get("RESQ_MODEL") or str(ROOT / "runs" / "M2" / "best_model.json")
DATA = os.environ.get("RESQ_DATA") or str(OUT / "FLOOD_TRAINING_DATA")
JRC = os.environ.get("RESQ_JRC") or str(OUT / "datasets" / "jrc_global_surface_water_pakistan")
DEMO = os.environ.get("RESQ_DEMO") or str(OUT / "DEMO_IMAGES")
DIST = os.environ.get("RESQ_FRONTEND_DIST") or str(ROOT.parent / "resqflood-prototype" / "dist")
MAX_SCENES = 8                       # images per request
MAX_UPLOAD_MB = 2048                 # a full Sentinel-1 GRD zip is about 1 GB
PREVIEW_PX = 1100                    # longest side of the PNG previews sent to the browser
THUMB_PX = 640                       # longest side of the picture shown right after choosing a file

app = FastAPI(title="ResQFlood flood-detection service", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
_state = {}
_gpu = threading.Lock()              # one detection at a time: the GPU has 8 GB


def engine() -> App:
    if "app" not in _state:
        a = App(DATA, JRC, DEMO, MODEL if Path(MODEL).exists() else None)
        a.det()                      # load the model now, so the first request is not slow
        _state["app"] = a
    return _state["app"]


def data_url(rgb, max_px=PREVIEW_PX) -> str | None:
    if rgb is None:
        return None
    from PIL import Image
    im = Image.fromarray(np.asarray(rgb).astype("uint8"))
    if max(im.size) > max_px:
        im.thumbnail((max_px, max_px), Image.BILINEAR)
    buf = io.BytesIO()
    im.save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def result_json(name, res) -> dict:
    notes = [str(n) for n in res["notes"]]
    out = {k: res.get(k) for k in ("verdict", "mode", "flood_km2", "flood_pct", "confirmed_by_both_pct", "verdict_flood_km2",
                               "possible_flood_pct", "permanent_water_km2", "seasonal_water_km2", "permanent_water_source",
                               "flood_in_seasonal_zone_km2", "unchanged_km2", "valid_pct", "vv_threshold_db", "unet_thresholds",
                               "polarisation", "seconds")}
    out.update(name=name, status="ok", flood=res["verdict"] == "FLOOD DETECTED", notes=notes,
               warnings=sum(n.upper().startswith("WARNING") for n in notes),
               fallback_only=res["mode"].startswith("fallback"), bounds=res.get("bounds"),
               size=[int(res["classes"].shape[1]), int(res["classes"].shape[0])],
               images=dict(overlay=data_url(render.overlay(res)), radar=data_url(render.sar_gray(res["vv_lee_db"], res["valid"])),
                           probability=data_url(prob_img(res)), threshold=data_url(fb_img(res))),
               legend=render.LEGEND)
    return out


def run_one(a: App, scene, location, pixel_m, tta, ref) -> dict:
    try:
        with _gpu:
            res = a.run_scene(scene, location or None, pixel_m, tta, ref)
        return result_json(scene["name"], res)
    except InputError as e:
        return dict(name=scene["name"], status="rejected", message=str(e))
    except Exception as e:           # never a stack trace in the browser; the log keeps the details
        traceback.print_exc()
        return dict(name=scene["name"], status="error", message=f"{type(e).__name__}: {str(e)[:200]}")


def save_uploads(files, folder: Path):
    folder.mkdir(parents=True, exist_ok=True)
    out, total = [], 0
    for f in files or []:
        if not f or not f.filename:
            continue
        name = re.sub(r"[\\/:*?\"<>|]", "_", Path(f.filename).name) or "upload"
        dst = folder / name
        k = 2
        while dst.exists():
            dst = folder / f"{Path(name).stem}_{k}{Path(name).suffix}"
            k += 1
        with open(dst, "wb") as w:
            while True:
                chunk = f.file.read(1 << 20)
                if not chunk:
                    break
                total += len(chunk)
                if total > MAX_UPLOAD_MB * (1 << 20):
                    raise HTTPException(413, f"upload larger than {MAX_UPLOAD_MB} MB")
                w.write(chunk)
        out.append(dst)
    return out


@app.get("/api/health")
def health():
    a = engine()
    d = a.det()
    return dict(status="ok", service="ResQFlood flood detection", detector=d.mode, model=str(a.current or "none"),
                model_loaded=bool(d.models), device=str(d.device or "cpu"), error=d.error,
                demo_cases=len(a.demo_cases()), max_images=MAX_SCENES)


@app.post("/api/detect")
def detect(files: list[UploadFile] = File(...), reference: list[UploadFile] = File(default=[]),
           location: str = Form(""), pixel_m: str = Form("20"), tta: bool = Form(True)):
    a = engine()
    try:
        px = float(pixel_m) if str(pixel_m).strip() else 20.0
    except ValueError:
        return JSONResponse(dict(results=[], ignored=[], message="pixel size must be a number (metres)"), 400)
    wd = Path(tempfile.mkdtemp(prefix="resq_api_"))
    try:
        paths, swapped = swap_label_uploads(save_uploads(files, wd / "in"))
        if not paths:
            return JSONResponse(dict(results=[], ignored=[], message="no file was uploaded"), 400)
        scenes, other = group_scenes(paths)
        rscenes, _ = group_scenes(save_uploads(reference, wd / "ref")) if reference else ([], [])
        if not scenes:
            return dict(results=[dict(name=p.name, status="rejected",
                                      message=f"unsupported file type '{p.suffix}'. Use GeoTIFF (.tif), a Sentinel-1 "
                                              "GRD .zip or PNG/JPG.") for p in paths], ignored=[])
        results = []
        for s in scenes[:MAX_SCENES]:
            ref = pair_reference(s, rscenes, len(scenes))
            r = run_one(a, s, location if len(scenes) == 1 or s["kind"] == "image" else None, px, tta, ref)
            results.append(add_truth(r, swapped))
        ignored = list(other) + [f"{s['name']} (more than {MAX_SCENES} images in one request)" for s in scenes[MAX_SCENES:]]
        return dict(results=results, ignored=ignored)
    finally:
        shutil.rmtree(wd, ignore_errors=True)


def chip_file(name, kind):
    """A chip of the prepared dataset by name: kind 'sar' (radar) or 'labels' (ground truth). None if unknown."""
    hits = sorted(Path(DATA).glob(f"01_chips/*/{kind}/{name}.tif")) if DATA and Path(DATA).exists() else []
    return hits[0] if hits else None


def chip_truth(name):
    """Ground truth of a dataset chip from its label file: flood when at least 1 % of the labelled pixels are flood
    (the same rule as scripts/full_verification.py)."""
    f = chip_file(name, "labels")
    if f is None:
        return None
    try:
        import rasterio
        with rasterio.open(f) as s:
            fl = s.read(2)                       # bands: water, flood, permanent_water, valid
        n = int((fl != 255).sum())
        if n == 0:
            return None
        frac = float((fl == 1).sum()) / n
        return dict(flood=bool(frac >= 0.01), flood_pct=round(100 * frac, 2), dataset=f.parent.parent.name)
    except Exception:
        return None


def swap_label_uploads(paths):
    """A label file has the same name as its radar chip. When one is uploaded, the radar chip is analysed instead,
    so the user still gets a flood / no-flood answer. Returns (paths, {scene name: note})."""
    out, notes = [], {}
    for p in paths:
        sar = chip_file(p.stem, "sar") if p.suffix.lower() in (".tif", ".tiff") and is_label_file(p) else None
        if sar is not None:
            out.append(sar)
            notes[p.stem] = (f"You uploaded the label (ground-truth) file of chip {p.stem}. The radar chip with the same "
                             f"name ({sar.parent.parent.name}/sar/{sar.name}) was analysed instead.")
        else:
            out.append(p)
    return out, notes


def add_truth(r, swapped):
    """Attach the known answer of a dataset chip (and the label-upload note) to a result."""
    if r.get("status") != "ok":
        return r
    if r["name"] in swapped:
        r["notes"].insert(0, swapped[r["name"]])
    t = chip_truth(r["name"])
    if t:
        r["truth"] = dict(t, verdict="FLOOD" if t["flood"] else "NO FLOOD", matches=bool(t["flood"] == r["flood"]))
    return r


def preview_one(scene, px) -> dict:
    """Picture of an uploaded radar file (no model): what the browser cannot draw itself for a GeoTIFF."""
    try:
        d = load_any(scene["files"], px, None)
        vv = d["vv"]
        valid = np.isfinite(vv) & (vv > 0)
        db = np.full(vv.shape, -25.0, "float32")
        db[valid] = 10 * np.log10(vv[valid])
        bounds = None
        if d["transform"] is not None:
            from rasterio.transform import array_bounds
            bounds = [round(float(x), 6) for x in array_bounds(*vv.shape, d["transform"])]
        return dict(name=scene["name"], status="ok", image=data_url(render.sar_gray(db, valid), THUMB_PX),
                    size=[int(vv.shape[1]), int(vv.shape[0])], kind=scene.get("kind", ""),
                    polarisation="VV + VH" if d["vh"] is not None else "VV only", bounds=bounds,
                    valid_pct=round(100 * float(valid.mean()), 1), notes=[str(n) for n in d["notes"]])
    except InputError as e:
        return dict(name=scene["name"], status="rejected", message=str(e))
    except Exception as e:
        traceback.print_exc()
        return dict(name=scene["name"], status="error", message=f"{type(e).__name__}: {str(e)[:200]}")


@app.post("/api/preview")
def preview(files: list[UploadFile] = File(...), pixel_m: str = Form("20")):
    """Shows the uploaded images before detection. A typed location is not needed for the picture."""
    try:
        px = float(pixel_m) if str(pixel_m).strip() else 20.0
    except ValueError:
        px = 20.0
    if not (2 <= px <= 500):
        px = 20.0
    wd = Path(tempfile.mkdtemp(prefix="resq_prev_"))
    try:
        paths, swapped = swap_label_uploads(save_uploads(files, wd / "in"))
        scenes, other = group_scenes(paths)
        pv = [preview_one(s, px) for s in scenes[:MAX_SCENES]]
        for p in pv:
            if p["name"] in swapped:
                p["note"] = swapped[p["name"]]
        return dict(previews=pv, ignored=list(other))
    finally:
        shutil.rmtree(wd, ignore_errors=True)


@app.get("/api/demo")
def demo_list():
    return [dict(case=c["case"], type=c["type"], expected=c["expected"], what_it_shows=c["what_it_shows"],
                 location=c.get("location") or "", has_reference=bool(c.get("reference"))) for c in engine().demo_cases()]


@app.post("/api/demo/{case}")
def demo_run(case: str, tta: bool = True):
    a = engine()
    c = next((x for x in a.demo_cases() if x["case"] == case), None)
    if c is None:
        raise HTTPException(404, f"unknown demo case {case}")
    scene = dict(name=c["case"], files=[str(Path(DEMO) / x) for x in c["files"].split(";")])
    ref = dict(name=Path(c["reference"]).stem, files=[str(Path(DEMO) / c["reference"])]) if c.get("reference") else None
    r = run_one(a, scene, c.get("location") or None, float(c.get("pixel_m") or 20), tta, ref)
    got = r.get("verdict") if r["status"] == "ok" else ("REJECTED" if r["status"] == "rejected" else "ERROR")
    exp = c["expected"]
    warned = r["status"] == "ok" and r.get("warnings", 0) > 0
    r.update(expected=exp, got=got, what_it_shows=c["what_it_shows"], input_type=c["type"],
             passed=bool((exp == "ANY" and got != "ERROR") or (exp == "WARNED" and warned) or got == exp))
    return r


# ------------------------------------------------------------------ live satellite data
LIVE_DIR = Path(os.environ.get("RESQ_LIVE_DIR") or str(OUT / "LIVE_FETCH"))
LIVE_CHANGE_DB = 1.0                 # change rule used with the automatic dry-season image (see live_detect)


class LiveRequest(BaseModel):
    place: str = ""                   # a name from /api/live/places, or empty when lat/lon are given
    lat: float | None = None
    lon: float | None = None
    size_km: float = 10               # side of the square window (10 km = 500 x 500 px, the training chip size)
    when: str = ""                    # pass time from /api/live/passes; empty = newest pass
    source: str = "rtc"               # rtc (terrain corrected, 2-3 days old) or grd (raw, hours old)
    days: int = 30                    # how far back to look for a pass
    before: bool = True               # also fetch a dry-season pass of the same place (pre-flood reference)
    optical: bool = False             # also fetch a Sentinel-2 true-colour picture near the same date (for the eye)
    tta: bool = True


def live_place(req) -> tuple[float, float, str, str]:
    from resqflood import live_s1 as L
    if req.place:
        hit = next((k for k in L.PLACES if k.lower() == req.place.strip().lower()), None)
        if not hit:
            raise HTTPException(400, f"unknown place '{req.place}'. Choose one from the list or give latitude and longitude.")
        lon, lat, prov = L.PLACES[hit]
        return lon, lat, hit, prov
    if req.lat is None or req.lon is None:
        raise HTTPException(400, "give a place or a latitude and longitude")
    return float(req.lon), float(req.lat), f"{req.lat:.4f} N, {req.lon:.4f} E", ""


@app.get("/api/live/places")
def live_places():
    from resqflood import live_s1 as L
    return [dict(name=k, lon=v[0], lat=v[1], province=v[2]) for k, v in L.PLACES.items()]


@app.get("/api/live/passes")
def live_passes(lat: float, lon: float, size_km: float = 10, days: int = 30, source: str = "rtc"):
    from resqflood import live_s1 as L
    try:
        return dict(passes=[L.public(p) for p in L.list_passes(lon, lat, size_km, days=days, source=source)])
    except L.FetchError as e:
        return JSONResponse(dict(passes=[], message=str(e)), 400)


@app.post("/api/live")
def live_detect(req: LiveRequest):
    """Fetch a Sentinel-1 pass for the place and run the same detector as /api/detect on it."""
    from resqflood import live_s1 as L
    lon, lat, label, prov = live_place(req)
    if req.source not in ("rtc", "grd"):
        raise HTTPException(400, "source must be rtc or grd")
    a = engine()
    try:
        fact = L.fetch_pass(lon, lat, req.size_km, when=req.when or None, source=req.source, out_dir=LIVE_DIR,
                            label=label, days=req.days)
        ref, before = None, None
        if req.before:
            try:
                before = L.fetch_before(lon, lat, req.size_km, fact, source="rtc", out_dir=LIVE_DIR, label=label)
                ref = dict(name=before["name"], kind="raster", files=[before["path"]])
            except L.FetchError as e:
                before = dict(message=str(e))
    except L.FetchError as e:
        return JSONResponse(dict(status="error", message=str(e)), 400)
    scene = dict(name=fact["name"], kind="raster", files=[fact["path"]])
    if ref is not None:
        # live mode with a dry-season image: flood must be new water, >= LIVE_CHANGE_DB darker than in the dry season.
        # Removed 5 of 7 dry-land false alarms in the Nov 2026 live test and kept 12/12 real flood passes
        # (runs/M2/live_test, runs/M2/change_rule). Uploads keep the original rule.
        d = a.det()
        try:
            with _gpu:
                old = d.params
                d.params = dict(old, change_min_drop_db=LIVE_CHANGE_DB)
                try:
                    res = a.run_scene(scene, None, 20.0, req.tta, ref)
                finally:
                    d.params = old
            r = result_json(scene["name"], res)
        except InputError as e:
            r = dict(name=scene["name"], status="rejected", message=str(e))
        except Exception as e:      # noqa: BLE001
            traceback.print_exc()
            r = dict(name=scene["name"], status="error", message=f"{type(e).__name__}: {str(e)[:200]}")
    else:
        r = run_one(a, scene, None, 20.0, req.tta, ref)
    if r["status"] == "ok" and fact.get("shift_note"):
        r["notes"].insert(0, fact["shift_note"])
        r["warnings"] += fact["shift_note"].upper().startswith("WARNING")
    optical = None
    if req.optical:
        try:
            rgb, info = L.fetch_optical(lon, lat, req.size_km, fact["datetime"])
            optical = dict(info, image=data_url(rgb) if rgb is not None else None)
        except Exception as e:       # noqa: BLE001 - the optical picture is only an extra
            optical = dict(message=f"optical picture not available: {type(e).__name__}: {str(e)[:150]}")
    r.update(live=dict(place=label, province=prov, lat=lat, lon=lon, **{k: fact[k] for k in (
        "datetime", "platform", "relative_orbit", "direction", "source", "age_hours", "size_km", "valid_pct",
        "seconds", "cached", "item_ids", "name")}, before=before and {k: before.get(k) for k in ("datetime", "name", "message")},
        optical=optical))
    return r


if Path(DIST).is_dir() and (Path(DIST) / "index.html").exists():
    from fastapi.staticfiles import StaticFiles
    app.mount("/", StaticFiles(directory=DIST, html=True), name="web")
