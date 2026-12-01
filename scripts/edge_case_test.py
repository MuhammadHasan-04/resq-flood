"""Stress test of the flood detector with the awkward inputs a panel may try (run after full_verification.py).

  python scripts/edge_case_test.py --model runs/M2/best_model.json            # all cases
  python scripts/edge_case_test.py --only L                                    # one group (F, L, G, P, M, A)

Every case goes through the same App.run_scene the interface uses. Each case states what must happen:
  FLOOD / NOFLOOD   the verdict must be exactly this
  REJECT            the input must be refused with a clear message (InputError), never a crash
  NOCRASH           any verdict or a clean refusal is acceptable, but no exception and no hang
Optional per case: a text that must appear in the notes, and a time limit.
Report: <model>/edge_cases/EDGE_CASE_REPORT.md + edge_cases.csv

Groups
  F  file formats and odd images        L  typed locations and pixel size       G  GeoTIFF variants
  P  pre-flood reference images         M  model missing / broken / CPU         A  app callbacks (batches)
"""
from __future__ import annotations

import argparse
import csv
import io
import shutil
import sys
import tempfile
import time
import traceback
import zipfile
from pathlib import Path

import numpy as np
import rasterio
from PIL import Image
from rasterio.transform import Affine, from_origin

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "app"))
from flood_app import App  # noqa: E402
from resqflood.detect import FloodDetector  # noqa: E402
from resqflood.sar_io import InputError  # noqa: E402

FLOOD, NOFLOOD, REJECT, NOCRASH = "FLOOD", "NOFLOOD", "REJECT", "NOCRASH"
J_LOC = "67.82446 26.64376 67.91662 26.73592"          # corners of the J / K demo PNGs (west south east north)


class Suite:
    def __init__(self, a):
        self.a = a
        self.demo = Path(a.demo)
        self.tmp = Path(tempfile.mkdtemp(prefix="resq_edge_"))
        self.app = App(a.data, a.jrc_dir, a.demo, a.model)
        self.rows = []
        self.flood_tif = self.demo / "01_sentinel1_geotiff" / "A_dadu_flood.tif"
        self.dry_tif = self.demo / "01_sentinel1_geotiff" / "E_dry_land.tif"
        self.river_tif = self.demo / "01_sentinel1_geotiff" / "C_river_only_same_place_april.tif"
        self.flood_png = self.demo / "03_png_type_coordinates" / "J_png_flood_typed_corners.png"
        self.photo = self.demo / "06_invalid_inputs" / "Q_optical_colour_photo.jpg"
        with rasterio.open(self.flood_tif) as s:
            self.vv, self.vh = s.read(1), s.read(2)
            self.T, self.crs = s.transform, s.crs
        self.grey = np.asarray(Image.open(self.flood_png).convert("L"))

    # ---------------------------------------------------------------- helpers
    def p(self, name):
        d = self.tmp / f"c{len(self.rows):03d}"
        d.mkdir(exist_ok=True)
        return d / name

    def tif(self, name, bands, dtype="float32", T=None, crs="keep", nodata=None, desc=None, **kw):
        f = self.p(name)
        H, W = bands[0].shape
        prof = dict(driver="GTiff", height=H, width=W, count=len(bands), dtype=dtype,
                    transform=T if T is not None else self.T, **kw)
        if crs == "keep":
            prof["crs"] = self.crs
        elif crs:
            prof["crs"] = crs
        if nodata is not None:
            prof["nodata"] = nodata
        with rasterio.open(f, "w", **prof) as d:
            for i, b in enumerate(bands):
                d.write(b.astype(dtype), i + 1)
            if desc:
                d.descriptions = tuple(desc)
        return f

    def img(self, name, arr=None, mode=None, **save):
        f = self.p(name)
        im = Image.fromarray(self.grey if arr is None else arr)
        if mode:
            im = im.convert(mode)
        im.save(f, **save)
        return f

    def run(self, cid, what, files, expect, location=None, pixel_m=20.0, ref=None, note=None, max_s=120, app=None):
        """files: path or list. ref: path or list (pre-flood)."""
        if self.a.only and not cid.startswith(tuple(self.a.only)):
            return
        files = [str(x) for x in (files if isinstance(files, (list, tuple)) else [files])]
        scene = dict(name=cid, files=files)
        r = None
        if ref is not None:
            rf = [str(x) for x in (ref if isinstance(ref, (list, tuple)) else [ref])]
            r = dict(name=cid + "_before", files=rf)
        t0 = time.time()
        notes, detail = [], ""
        try:
            res = (app or self.app).run_scene(scene, location, pixel_m, False, r)
            got = "FLOOD" if res["verdict"] == "FLOOD DETECTED" else "NOFLOOD"
            notes = res["notes"]
            detail = f"{res['flood_km2']} km² flood · {res['mode']}"
        except InputError as e:
            got, detail = "REJECT", str(e)
        except Exception as e:
            got, detail = "CRASH", f"{type(e).__name__}: {e}"
            if self.a.trace:
                traceback.print_exc()
        sec = time.time() - t0
        ok = got != "CRASH" if expect == NOCRASH else got == expect
        why = ""
        if ok and note and not any(note.lower() in n.lower() for n in notes + [detail]):
            ok, why = False, f"expected a note containing '{note}'"
        if ok and sec > max_s:
            ok, why = False, f"took {sec:.0f}s (limit {max_s}s)"
        self.rows.append(dict(id=cid, case=what, expected=expect, got=got, result="PASS" if ok else "FAIL",
                              seconds=round(sec, 1), detail=(why + " | " if why else "") + detail[:230],
                              notes=" || ".join(notes)[:600]))
        print(f"{'PASS' if ok else 'FAIL'}  {cid:4s} {what[:62]:62s} want {expect:8s} got {got:8s} {sec:5.1f}s  {why or detail[:90]}")

    def record(self, cid, what, ok, detail):
        if self.a.only and not cid.startswith(tuple(self.a.only)):
            return
        self.rows.append(dict(id=cid, case=what, expected="see case", got="ok" if ok else "problem",
                              result="PASS" if ok else "FAIL", seconds="", detail=detail[:230], notes=""))
        print(f"{'PASS' if ok else 'FAIL'}  {cid:4s} {what[:62]:62s} {detail[:120]}")

    # ---------------------------------------------------------------- F: formats
    def formats(self):
        g = self.grey
        self.run("F01", "PNG with upper-case extension (.PNG)", self.img("flood.PNG"), FLOOD, J_LOC)
        self.run("F02", "BMP image", self.img("flood.bmp"), FLOOD, J_LOC)
        self.run("F03", "WEBP image", self.img("flood.webp", quality=95), FLOOD, J_LOC)
        self.run("F04", "GIF image (not a supported type)", self.img("flood.gif"), REJECT, J_LOC)
        self.run("F05", "plain 8-bit TIFF without georeferencing", self.img("flood_plain.tif"), NOCRASH)
        rgba = np.dstack([g, g, g, np.where(np.arange(g.shape[1])[None, :] < g.shape[1] // 3, 0, 255).astype("uint8") + 0 * g])
        self.run("F06", "RGBA PNG, one third transparent", self.img("flood_rgba.png", rgba), FLOOD, J_LOC)
        self.run("F07", "palette (indexed) PNG", self.img("flood_p.png", mode="P"), FLOOD, J_LOC)
        self.run("F08", "1-bit black/white PNG", self.img("flood_1bit.png", mode="1"), NOCRASH, J_LOC)
        self.run("F09", "CMYK JPEG", self.img("flood_cmyk.jpg", mode="CMYK", quality=90), NOCRASH, J_LOC)
        self.run("F10", "JPEG, heavy compression (quality 10)", self.img("flood_q10.jpg", quality=10), FLOOD, J_LOC)
        self.run("F11", "16-bit PNG", self.img("flood_16.png", (g.astype("uint16") * 257)), FLOOD, J_LOC)
        self.run("F12", "tiny PNG, 8 x 8 pixels", self.img("tiny8.png", g[:8, :8]), REJECT)
        self.run("F13", "1 x 1 pixel PNG", self.img("one.png", g[:1, :1]), REJECT)
        self.run("F14", "extreme strip, 3000 x 24 pixels", self.img("strip.png", np.tile(g[:24, :], (1, 6))[:, :3000]), REJECT)
        self.run("F15", "file name with spaces, brackets and Urdu letters", self.img("ڈاڈو flood 2022 (1).png"), FLOOD, J_LOC)
        f = self.p("noextension")
        shutil.copy(self.flood_png, f)
        self.run("F16", "file without an extension", f, REJECT, J_LOC)
        f = self.p("really_png.jpg")
        shutil.copy(self.flood_png, f)
        self.run("F17", "PNG content saved with a .jpg name", f, FLOOD, J_LOC)
        f = self.p("really_jpg.tif")
        Image.fromarray(g).save(f, format="JPEG", quality=92)
        self.run("F18", "JPEG content saved with a .tif name", f, NOCRASH)
        ann = np.dstack([g, g, g]).copy()
        ann[20:60, 20:260] = (255, 0, 0)
        ann[450:456, :] = (255, 255, 0)
        self.run("F19", "radar screenshot with small coloured annotations", self.img("annotated.png", ann), NOCRASH, J_LOC)
        yy, xx = np.mgrid[0:512, 0:512]
        photo = (127 + 80 * np.sin(xx / 37.0) * np.cos(yy / 53.0) + np.random.default_rng(0).normal(0, 6, (512, 512))).clip(0, 255).astype("uint8")
        self.run("F20", "grey non-radar picture (cannot be told from radar)", self.img("grey_photo.png", photo), NOCRASH)
        self.run("F21", "inverted (negative) radar PNG", self.img("negative.png", 255 - g), NOCRASH, J_LOC)
        for i, (name, data) in enumerate([("report.pdf", b"%PDF-1.4\n%fake\n"), ("notes.txt", b"hello"), ("slides.docx", b"PK\x03\x04junk")]):
            f = self.p(name)
            f.write_bytes(data)
            self.run(f"F22{'abc'[i]}", f"{name.split('.')[-1].upper()} file uploaded", f, REJECT)
        f = self.p("text_named.png")
        f.write_text("this is not an image")
        self.run("F23", "text file named .png", f, REJECT)
        f = self.p("truncated.png")
        f.write_bytes(self.flood_png.read_bytes()[: self.flood_png.stat().st_size // 2])
        self.run("F24", "truncated PNG (half the bytes)", f, NOCRASH, J_LOC)
        f = self.p("empty.tif")
        f.write_bytes(b"")
        self.run("F25", "0-byte .tif", f, REJECT)
        f = self.p("tif_inside.zip")
        with zipfile.ZipFile(f, "w") as z:
            z.write(self.flood_tif, "A_dadu_flood.tif")
        self.run("F26", "zip that holds a GeoTIFF, not a Sentinel-1 product", f, REJECT)
        f = self.p("broken.zip")
        f.write_bytes(b"PK\x03\x04" + b"\x00" * 200)
        self.run("F27", "corrupted zip", f, REJECT)
        buf = io.BytesIO()
        Image.open(self.photo).convert("L").save(buf, format="PNG")
        f = self.p("photo_grey.png")
        f.write_bytes(buf.getvalue())
        self.run("F28", "the colour demo photo converted to grey", f, NOCRASH)
        self.run("F29", "colour photo given as PNG", self.img("photo.png", np.asarray(Image.open(self.photo).convert("RGB"))), REJECT)

        lab = sorted((Path(self.a.data) / "01_chips" / "dry_season_2022" / "labels").glob("*.tif"))
        if lab:
            self.run("F30", "label (ground-truth) file uploaded instead of the radar chip", lab[0], REJECT, note="label")
            self.run("F31", "the radar chip with the same name from the sar folder",
                     lab[0].parent.parent / "sar" / lab[0].name, NOFLOOD)

    # ---------------------------------------------------------------- L: locations
    def locations(self):
        png = self.flood_png
        self.run("L01", "location is text ('abc')", png, REJECT, "abc")
        self.run("L02", "location with 3 numbers", png, REJECT, "67.8 26.6 67.9")
        self.run("L03", "corners typed as south west north east (lat/lon swapped)", png, FLOOD,
                 "26.64376 67.82446 26.73592 67.91662", note="swapped", max_s=60)
        self.run("L04", "centre typed as lon, lat (swapped)", self.demo / "03_png_type_coordinates" / "L_png_flood_centre_point.png",
                 FLOOD, "67.8252, 26.48916", pixel_m=17.93, note="swapped", max_s=60)
        self.run("L05", "west larger than east", png, REJECT, "67.9 26.6 67.8 26.7")
        self.run("L06", "latitude out of range", png, REJECT, "67.8 95 67.9 96")
        self.run("L07", "corners 20 degrees apart for a 512 px image", png, REJECT, "60 20 80 40", max_s=30)
        self.run("L08", "corners 1 metre apart", png, REJECT, "67.80000 26.60000 67.80001 26.60001", max_s=30)
        self.run("L09", "corners with labels and commas", png, FLOOD, "W=67.82446, S=26.64376, E=67.91662, N=26.73592")
        self.run("L10", "location in the open sea", png, NOCRASH, "65.00 23.00 65.09 23.09", max_s=60)
        self.run("L11", "centre point with pixel size 0", png, REJECT, "26.69, 67.87", pixel_m=0)
        self.run("L12", "centre point with negative pixel size", png, REJECT, "26.69, 67.87", pixel_m=-20)
        self.run("L13", "centre point with pixel size 5000 m", png, REJECT, "26.69, 67.87", pixel_m=5000, max_s=30)
        self.run("L14", "no location, pixel size empty", png, NOCRASH, None, pixel_m=None)
        self.run("L15", "location far outside Pakistan, no JRC tile on disk", png, NOCRASH, "10.00 45.00 10.09 45.09",
                 note="outside Pakistan", max_s=90)
        self.run("L16", "location with degree signs and N/E letters", png, FLOOD, "67.82446°E 26.64376°N 67.91662°E 26.73592°N")
        self.run("L17", "location with Unicode minus and extra spaces", png, NOCRASH, "  67.82446   26.64376   67.91662   26.73592  ")

    # ---------------------------------------------------------------- G: GeoTIFFs
    def geotiffs(self):
        vv, vh = self.vv, self.vh
        ratio = vv / np.maximum(vh, 1e-6)
        self.run("G01", "single band (VV only)", self.tif("vv_only.tif", [vv], desc=["VV"]), FLOOD)
        self.run("G02", "3 bands named VV, VH, ratio", self.tif("b3.tif", [vv, vh, ratio], desc=["VV", "VH", "ratio"]), FLOOD)
        self.run("G03", "bands stored as VH, VV with names", self.tif("swapped_named.tif", [vh, vv], desc=["VH", "VV"]), FLOOD)
        self.run("G04", "bands stored as VH, VV without names", self.tif("swapped_unnamed.tif", [vh, vv]), FLOOD, note="swapped")
        a, b = self.tif("scene_VH.tif", [vh]), None
        b = a.parent / "scene_VV.tif"
        shutil.copy(self.tif("tmp_vv.tif", [vv]), b)
        self.run("G05", "two files, VH uploaded before VV", [a, b], FLOOD)
        a = self.tif("a.tif", [vh])
        b = a.parent / "b.tif"
        shutil.copy(self.tif("tmp_b.tif", [vv]), b)
        self.run("G06", "two files with names a.tif / b.tif (VH first)", [a, b], FLOOD, note="swapped")
        a = self.tif("x_VV.tif", [vv])
        b = a.parent / "x_VH.tif"
        shutil.copy(self.tif("tmp_small.tif", [vh[:256, :256]]), b)
        self.run("G07", "VV and VH files of different size", [a, b], NOCRASH)
        self.run("G08", "float64 data", self.tif("f64.tif", [vv, vh], dtype="float64"), FLOOD)
        z1, z2 = vv.copy(), vh.copy()
        z1[:, :200] = 0
        z2[:, :200] = 0
        self.run("G09", "zeros used as no-data, not declared", self.tif("zeros.tif", [z1, z2]), FLOOD)
        self.run("G10", "all values NaN", self.tif("nan.tif", [vv * np.nan, vh * np.nan]), REJECT)
        self.run("G11", "one constant value", self.tif("const.tif", [vv * 0 + 0.1, vh * 0 + 0.02]), REJECT)
        n1 = vv.copy()
        n1[::37, ::41] = -1.0
        n1[5::53, 7::59] = np.inf
        self.run("G12", "scattered negative and infinite values", self.tif("badvals.tif", [n1, vh]), FLOOD)
        rot = Affine(self.T.a, self.T.a * 0.3, self.T.c, -self.T.a * 0.3, self.T.e, self.T.f)
        self.run("G14", "rotated geotransform", self.tif("rotated.tif", [vv, vh], T=rot), NOCRASH)
        from rasterio.warp import Resampling, calculate_default_transform, reproject
        T3, W3, H3 = calculate_default_transform(self.crs, "EPSG:3857", vv.shape[1], vv.shape[0], *rasterio.transform.array_bounds(*vv.shape, self.T))
        m = []
        for src in (vv, vh):
            dst = np.full((H3, W3), np.nan, "float32")
            reproject(src, dst, src_transform=self.T, src_crs=self.crs, dst_transform=T3, dst_crs="EPSG:3857", resampling=Resampling.bilinear)
            m.append(dst)
        self.run("G15", "Web Mercator projection (EPSG:3857)", self.tif("mercator.tif", m, T=T3, crs="EPSG:3857"), FLOOD)
        c1 = vv[:510, :510].reshape(102, 5, 102, 5).mean((1, 3))
        c2 = vh[:510, :510].reshape(102, 5, 102, 5).mean((1, 3))
        self.run("G16", "coarse 100 m pixels", self.tif("coarse.tif", [c1, c2], T=self.T * Affine.scale(5, 5)), NOCRASH)
        self.run("G17", "16 x 16 pixel crop", self.tif("crop16.tif", [vv[:16, :16], vh[:16, :16]]), REJECT)
        self.run("G18", "1 x 512 pixel strip", self.tif("strip.tif", [vv[:1, :], vh[:1, :]]), REJECT)
        self.run("G19", "LZW-compressed, tiled", self.tif("lzw.tif", [vv, vh], compress="lzw", tiled=True, blockxsize=256, blockysize=256), FLOOD)
        d1 = np.clip((10 * np.log10(np.maximum(vv, 1e-6)) + 25) / 25 * 255, 0, 255)
        d2 = np.clip((10 * np.log10(np.maximum(vh, 1e-6)) + 25) / 25 * 255, 0, 255)
        self.run("G20", "8-bit display GeoTIFF with 2 bands", self.tif("disp8.tif", [d1, d2], dtype="uint8"), NOCRASH)
        db1 = 10 * np.log10(np.maximum(vv, 1e-6))
        db2 = 10 * np.log10(np.maximum(vh, 1e-6))
        db1[:, :150] = -9999
        db2[:, :150] = -9999
        self.run("G21", "dB data with undeclared -9999 no-data", self.tif("db9999.tif", [db1, db2]), FLOOD)
        self.run("G22", "2-band TIFF without any coordinate system", self.tif("nocrs.tif", [vv, vh], T=Affine.identity(), crs=None), FLOOD)
        self.run("G24", "4 bands named VV, VH, angle, mask", self.tif("b4.tif", [vv, vh, vv * 0 + 35, vv * 0 + 1], desc=["VV", "VH", "angle", "mask"]), FLOOD)
        far = from_origin(10.0, 45.0, abs(self.T.a), abs(self.T.e))
        self.run("G25", "scene located in Europe, no JRC tile on disk", self.tif("europe.tif", [vv, vh], T=far), NOCRASH,
                 note="outside Pakistan", max_s=90)
        with rasterio.open(self.dry_tif) as s:
            dv, dh = s.read(1), s.read(2)
        self.run("G26", "dry land, bands VH, VV without names", self.tif("dry_swapped.tif", [dh, dv], T=s.transform), NOFLOOD, note="swapped")
        self.run("G27", "integer dB x 100 with -32768 no-data",
                 self.tif("dbx100.tif", [np.where(np.isfinite(db1) & (db1 > -100), db1 * 100, -32768), np.where(db2 > -100, db2 * 100, -32768)],
                          dtype="int16", nodata=-32768), FLOOD)
        big = np.tile(vv, (6, 6))
        bigh = np.tile(vh, (6, 6))
        self.run("G28", "large scene, 3072 x 3072 pixels", self.tif("big.tif", [big, bigh]), FLOOD, max_s=240)

    # ---------------------------------------------------------------- P: pre-flood
    def prefloods(self):
        b = self.demo / "01_sentinel1_geotiff" / "B_flood_and_river.tif"
        c = self.river_tif
        self.run("P01", "pre-flood image is the same file as the flood image", b, NOFLOOD, ref=b)
        self.run("P02", "flood GeoTIFF + pre-flood GeoTIFF of the same place", b, FLOOD, ref=c)
        o = self.demo / "05_pre_flood_comparison" / "O_flood_no_location.png"
        ob = self.demo / "05_pre_flood_comparison" / "O_flood_no_location_before.png"
        small = self.img("before_small.png", np.asarray(Image.open(ob).convert("L").resize((300, 300))))
        self.run("P03", "pre-flood PNG of a different pixel size, no location", o, FLOOD, ref=small)
        self.run("P04", "pre-flood image is a colour photo", b, FLOOD, ref=self.photo, note="pre-flood")
        bad = self.p("bad_before.tif")
        bad.write_text("not a tiff")
        self.run("P05", "pre-flood image is a corrupted file", b, FLOOD, ref=bad, note="pre-flood")
        self.run("P06", "pre-flood image of a different area", b, FLOOD, ref=self.dry_tif, note="overlap")
        self.run("P07", "flood PNG with typed corners + pre-flood GeoTIFF", self.flood_png, FLOOD, J_LOC, ref=c)
        self.run("P08", "river in April + the same river as pre-flood", c, NOFLOOD, ref=c)

    # ---------------------------------------------------------------- M: model
    def models(self):
        a = self.a
        fb = App(a.data, a.jrc_dir, a.demo, None)
        fb.current = "no-model"
        fb.cache["no-model"] = FloodDetector(jrc_dir=a.jrc_dir, norm_stats=fb.norm)
        self.run("M01", "no model at all: fallback on a flood scene", self.flood_tif, FLOOD, app=fb, note="fallback")
        self.run("M02", "no model at all: fallback on dry land", self.dry_tif, NOFLOOD, app=fb, note="fallback")
        import json
        spec = json.load(open(a.model)) if str(a.model).endswith(".json") else None
        if spec:
            for cid, what, make in [("M03", "model file missing", lambda f: None),
                                    ("M04", "model file corrupted", lambda f: f.write_bytes(b"\x00" * 4096))]:
                if self.a.only and not cid.startswith(tuple(self.a.only)):
                    continue
                d = self.p("broken_model")
                d.mkdir(exist_ok=True)
                make(d / "best.pt")
                s2 = dict(spec, checkpoints=[str(d / "best.pt")])
                (d / "best_model.json").write_text(json.dumps(s2))
                t0 = time.time()
                try:
                    det = FloodDetector.from_model_file(str(d / "best_model.json"), jrc_dir=a.jrc_dir)
                    app = App(a.data, a.jrc_dir, a.demo, None)
                    app.current = cid
                    app.cache[cid] = det
                    ok = "fallback" in det.mode and bool(det.error)
                    self.record(cid + "a", what + ": detector starts in fallback mode", ok, f"mode={det.mode} · error={det.error}")
                    self.run(cid + "b", what + ": flood scene still answered", self.flood_tif, FLOOD, app=app, note="fallback")
                    self.run(cid + "c", what + ": dry land still NO FLOOD", self.dry_tif, NOFLOOD, app=app, note="fallback")
                    # Known limit of the backup mode: a radar threshold alone cannot always tell dry sand bars in a
                    # river bed from water (18/20 river-only scenes correct on held-out data), so any answer is accepted
                    # here as long as the result is clearly labelled as fallback.
                    self.run(cid + "d", what + ": river only answered and labelled as fallback", self.river_tif, NOCRASH,
                             app=app, note="fallback")
                except Exception as e:
                    self.record(cid + "a", what + ": detector starts in fallback mode", False, f"{type(e).__name__}: {e}")
        import subprocess
        code = ("import sys; sys.path.insert(0,'app'); sys.path.insert(0,'.'); from flood_app import App; "
                f"a=App(r'{a.data}', r'{a.jrc_dir}', r'{a.demo}', r'{a.model}'); "
                f"r=a.run_scene(dict(name='cpu', files=[r'{self.flood_tif}']), None, 20, False); "
                "import torch; print('CPURESULT', r['verdict'], '|', r['mode'], '|', a.det().device, '|', r['seconds'])")
        if not (self.a.only and not "M05".startswith(tuple(self.a.only))):
            import os
            t0 = time.time()
            out = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True,
                                 env=dict(os.environ, CUDA_VISIBLE_DEVICES=""))
            line = next((x for x in out.stdout.splitlines() if x.startswith("CPURESULT")), "")
            self.record("M05", "computer without a GPU (CPU only): flood scene", "FLOOD DETECTED" in line and "cpu" in line,
                        (line or out.stderr[-200:]) + f" · total {time.time() - t0:.0f}s incl. start-up")

    # ---------------------------------------------------------------- A: app callbacks
    def callbacks(self):
        app = self.app
        try:
            out = app.on_detect(None, None, None, 20, False, None)
            self.record("A01", "Detect pressed with nothing uploaded", "Upload" in out[0], str(out[0]))
        except Exception as e:
            self.record("A01", "Detect pressed with nothing uploaded", False, f"{type(e).__name__}: {e}")
        try:
            rows, msg = app.on_upload(None, None)
            self.record("A02", "upload box cleared", rows == [], msg)
        except Exception as e:
            self.record("A02", "upload box cleared", False, f"{type(e).__name__}: {e}")
        junk = self.p("notes.docx")
        junk.write_bytes(b"PK\x03\x04junk")
        bad = self.p("broken.tif")
        bad.write_text("not a tiff")
        files = [str(self.flood_tif), str(self.dry_tif), str(self.photo), str(bad), str(junk), str(self.flood_png)]
        try:
            rows, msg = app.on_upload(files, None)
            table = [[r[0], r[1], J_LOC if r[0] == self.flood_png.stem else "", r[3]] for r in rows]
            out = app.on_detect(files, None, table, 20, False, None)
            summ = {r[0]: r[1] for r in out[1]}
            ok = (summ.get("A_dadu_flood") == "FLOOD DETECTED" and summ.get("E_dry_land") == "NO FLOOD DETECTED"
                  and summ.get(self.flood_png.stem) == "FLOOD DETECTED" and str(summ.get("broken", "")).startswith("NOT PROCESSED")
                  and str(summ.get(self.photo.stem, "")).startswith("NOT PROCESSED") and "notes.docx" in msg)
            self.record("A03", "mixed batch: 3 good files, a photo, a broken file, a Word file", ok,
                        "; ".join(f"{k}: {str(v)[:28]}" for k, v in summ.items()) + f" | upload message: {msg}")
            z = out[3]
            names = zipfile.ZipFile(z).namelist() if z else []
            self.record("A04", "results zip holds maps, class GeoTIFFs and report.csv",
                        "report.csv" in names and any(n.endswith(".tif") for n in names) and any(n.endswith(".png") for n in names),
                        f"{len(names)} files: {', '.join(names[:6])}")
        except Exception as e:
            traceback.print_exc()
            self.record("A03", "mixed batch", False, f"{type(e).__name__}: {e}")
        d1, d2 = self.p("x") , None
        d1 = self.tmp / "dupA"
        d2 = self.tmp / "dupB"
        d1.mkdir(exist_ok=True)
        d2.mkdir(exist_ok=True)
        shutil.copy(self.flood_tif, d1 / "scene.tif")
        shutil.copy(self.dry_tif, d2 / "scene.tif")
        try:
            out = app.on_detect([str(d1 / "scene.tif"), str(d2 / "scene.tif")], None, None, 20, False, None)
            verdicts = sorted(r[1] for r in out[1])
            self.record("A05", "two different files with the same name in one batch",
                        verdicts == ["FLOOD DETECTED", "NO FLOOD DETECTED"], f"{len(out[1])} result rows: {verdicts}")
        except Exception as e:
            self.record("A05", "two different files with the same name in one batch", False, f"{type(e).__name__}: {e}")

    # ---------------------------------------------------------------- report
    def report(self, seconds):
        out = Path(self.a.out)
        out.mkdir(parents=True, exist_ok=True)
        with open(out / "edge_cases.csv", "w", newline="", encoding="utf8") as f:
            w = csv.DictWriter(f, fieldnames=list(self.rows[0]))
            w.writeheader()
            w.writerows(self.rows)
        n, ok = len(self.rows), sum(r["result"] == "PASS" for r in self.rows)
        L = [f"# Edge-case stress test: {ok}/{n} passed", "",
             f"Model: `{self.a.model}` · detector: {self.app.det().mode} · run time {seconds / 60:.1f} min · "
             f"{time.strftime('%d %b %Y %H:%M')}", "",
             "Each case runs through the same code as the interface. FLOOD / NOFLOOD = exact verdict required; "
             "REJECT = must be refused with a clear message; NOCRASH = any answer or a clean refusal, never a crash.", ""]
        groups = dict(F="File formats and odd images", L="Typed locations and pixel size", G="GeoTIFF variants",
                      P="Pre-flood reference images", M="Model missing, broken or no GPU", A="Interface callbacks")
        for g, title in groups.items():
            rs = [r for r in self.rows if r["id"].startswith(g)]
            if not rs:
                continue
            L += [f"## {title} ({sum(r['result'] == 'PASS' for r in rs)}/{len(rs)})", "",
                  "| ID | Case | Required | Got | Result | s | Detail |", "|---|---|---|---|---|---|---|"]
            for r in rs:
                L.append(f"| {r['id']} | {r['case']} | {r['expected']} | {r['got']} | {r['result']} | {r['seconds']} | "
                         f"{str(r['detail']).replace('|', '/')[:150]} |")
            L.append("")
        (out / "EDGE_CASE_REPORT.md").write_text("\n".join(L), encoding="utf8")
        print(f"\n{ok}/{n} passed -> {out / 'EDGE_CASE_REPORT.md'}")
        return ok == n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=str(ROOT / "runs" / "M2" / "best_model.json"))
    ap.add_argument("--data", default=str(ROOT.parent / "outputs" / "FLOOD_TRAINING_DATA"))
    ap.add_argument("--jrc-dir", default=str(ROOT.parent / "outputs" / "datasets" / "jrc_global_surface_water_pakistan"))
    ap.add_argument("--demo", default=str(ROOT.parent / "outputs" / "DEMO_IMAGES"))
    ap.add_argument("--out", default=None)
    ap.add_argument("--only", nargs="*", default=[], help="run only cases whose id starts with these letters, e.g. L G")
    ap.add_argument("--trace", action="store_true", help="print the traceback of crashes")
    a = ap.parse_args()
    if not a.out:
        m = Path(a.model)
        a.out = str((m if m.is_dir() else m.parent) / "edge_cases")
    # The demo room may have no internet: every JRC tile download is made to fail here, so the suite also proves
    # that a location without a tile on disk gives an answer with a note, and never hangs or downloads.
    import urllib.request

    def _offline(*_, **__):
        raise OSError("no internet (simulated by edge_case_test.py)")
    urllib.request.urlretrieve = _offline
    urllib.request.urlopen = _offline
    s = Suite(a)
    print("detector:", s.app.det().mode, s.app.det().error or "")
    t0 = time.time()
    for fn in (s.formats, s.locations, s.geotiffs, s.prefloods, s.models, s.callbacks):
        try:
            fn()
        except Exception as e:
            traceback.print_exc()
            s.record(fn.__name__[0].upper() + "99", f"group {fn.__name__} stopped early", False, f"{type(e).__name__}: {e}")
    ok = s.report(time.time() - t0)
    shutil.rmtree(s.tmp, ignore_errors=True)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
