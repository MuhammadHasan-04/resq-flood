"""Smoke test of a running ResQFlood service, used by the CI/CD pipeline (.github/workflows/ci-cd.yml).

  python scripts/ci_smoke_test.py --url http://localhost:8000                       # any service
  python scripts/ci_smoke_test.py --expect-model --expect-frontend                  # the Docker image

It needs no data folder: it writes two synthetic Sentinel-1 GeoTIFFs (one with a large dark flood area, one dry),
uploads them like the web page does and checks the answers, the downloads and the error handling.
The full checks with real data stay local: scripts/web_api_test.py, full_verification.py, edge_case_test.py.
"""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from web_api_test import call  # noqa: E402  (multipart upload helper)

PIXEL_DEG = 0.00018            # 20 m, the training grid
LON0, LAT0 = 67.70, 26.85      # Dadu district, Sindh


def synthetic_scene(path: Path, flood: bool, size=512, seed=0):
    """Two-band (VV, VH) linear gamma0 GeoTIFF with speckle; a smooth dark water body when flood=True."""
    import rasterio
    from rasterio.transform import from_origin
    from scipy import ndimage
    rng = np.random.default_rng(seed)
    texture = ndimage.gaussian_filter(rng.normal(size=(size, size)), 12)
    texture = 1.0 + 0.6 * texture / np.abs(texture).max()                       # fields of different brightness
    vv = 10 ** (-8 / 10) * texture
    vh = 10 ** (-15 / 10) * texture
    if flood:
        yy, xx = np.mgrid[0:size, 0:size]
        water = ((xx - 0.45 * size) / (0.33 * size)) ** 2 + ((yy - 0.55 * size) / (0.28 * size)) ** 2 < 1
        water |= ndimage.gaussian_filter(rng.normal(size=(size, size)), 25) > 0.012  # irregular flooded fields
        vv = np.where(water, 10 ** (-21 / 10), vv)
        vh = np.where(water, 10 ** (-28 / 10), vh)
    look = 4.4                                                                    # speckle (ENL used in training)
    vv = vv * rng.gamma(look, 1 / look, (size, size))
    vh = vh * rng.gamma(look, 1 / look, (size, size))
    prof = dict(driver="GTiff", height=size, width=size, count=2, dtype="float32", crs="EPSG:4326",
                transform=from_origin(LON0, LAT0, PIXEL_DEG, PIXEL_DEG))
    with rasterio.open(path, "w", **prof) as d:
        d.write(vv.astype("float32"), 1)
        d.write(vh.astype("float32"), 2)
        d.descriptions = ("VV", "VH")
    return path


def fetch(url, timeout=60):
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://localhost:8000")
    ap.add_argument("--expect-model", action="store_true", help="fail if the U-Net is not loaded (Docker image)")
    ap.add_argument("--expect-frontend", action="store_true", help="fail if the web page is not served")
    ap.add_argument("--wait", type=int, default=180, help="seconds to wait for the service to answer")
    a = ap.parse_args()
    U = a.url.rstrip("/")
    rows = []

    def check(name, ok, detail=""):
        rows.append(bool(ok))
        print(f"{'PASS' if ok else 'FAIL'}  {name}  {str(detail)[:160]}", flush=True)

    t0 = time.time()
    while True:                                   # the model loads at start-up
        try:
            s, h = call(f"{U}/api/health", timeout=10)
            if s == 200:
                break
        except Exception:                         # noqa: BLE001 - not up yet
            pass
        if time.time() - t0 > a.wait:
            print(f"FAIL  service did not answer within {a.wait} s")
            return 1
        time.sleep(2)
    check("health answers", h.get("status") == "ok", f"{h.get('detector')} on {h.get('device')}")
    if a.expect_model:
        check("U-Net model is loaded", h.get("model_loaded"), h.get("error") or h.get("model"))
    s, places = call(f"{U}/api/live/places")
    check("live places listed", s == 200 and len(places) >= 40, f"{len(places) if isinstance(places, list) else places}")

    tmp = Path(tempfile.mkdtemp(prefix="resq_ci_"))
    flood_tif = synthetic_scene(tmp / "ci_flood_scene.tif", flood=True, seed=1)
    dry_tif = synthetic_scene(tmp / "ci_dry_scene.tif", flood=False, seed=2)
    bad = tmp / "not_an_image.tif"
    bad.write_text("this is text, not a radar image")

    s, p = call(f"{U}/api/detect", "POST", {"pixel_m": "20"}, [("files", flood_tif)])
    r = (p.get("results") or [{}])[0] if isinstance(p, dict) else {}
    check("flood scene: FLOOD DETECTED", s == 200 and r.get("verdict") == "FLOOD DETECTED",
          f"{r.get('verdict')} {r.get('flood_km2')} km2, mode {r.get('mode')}")
    check("flood scene: flood area plausible (10 to 70 % of the image)", 10 <= (r.get("flood_pct") or 0) <= 70, r.get("flood_pct"))
    dl = r.get("downloads") or {}
    for f, sig in (("flood_report.pdf", b"%PDF"), ("flood_classes.tif", (b"II*", b"MM\x00"))):
        st, body = fetch(U + dl[f]) if f in dl else (0, b"")
        check(f"download {f}", st == 200 and body[:4].startswith(sig), f"HTTP {st}, {len(body)} bytes")

    s, p = call(f"{U}/api/detect", "POST", {"pixel_m": "20"}, [("files", dry_tif)])
    r = (p.get("results") or [{}])[0] if isinstance(p, dict) else {}
    check("dry scene: NO FLOOD DETECTED", s == 200 and r.get("verdict") == "NO FLOOD DETECTED", f"{r.get('verdict')} {r.get('flood_km2')} km2")

    s, p = call(f"{U}/api/detect", "POST", {"pixel_m": "20"}, [("files", bad)])
    r = (p.get("results") or [{}])[0] if isinstance(p, dict) else {}
    check("text file named .tif is refused with a reason", r.get("status") == "rejected", r.get("message"))
    s, _ = call(f"{U}/api/results/000000000000/flood_report.pdf")
    check("unknown result gives 404", s == 404, s)
    s, _ = call(f"{U}/api/live/job/nonexistent")
    check("unknown live job gives 404", s == 404, s)
    if a.expect_frontend:
        st, body = fetch(U + "/")
        check("web page is served", st == 200 and b'<div id="root">' in body, f"HTTP {st}")
    s, h = call(f"{U}/api/health")
    check("service still healthy", s == 200 and h.get("status") == "ok", s)

    print(f"\n{sum(rows)}/{len(rows)} smoke checks passed")
    print(json.dumps({"passed": sum(rows), "total": len(rows)}))
    return 0 if all(rows) else 1


if __name__ == "__main__":
    sys.exit(main())
