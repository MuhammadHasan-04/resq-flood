"""Check the running detection service (the one the web app calls) with real uploads, the way a browser sends them.

  uvicorn resqflood.api.detect_api:app --port 8000        # in one terminal
  python scripts/web_api_test.py                          # in another (add --url http://localhost:8000)

Covers: health, the demo list, verdict levels, downloads, relief routing, the live job, every prepared demo case, uploads of each input type (GeoTIFF, VV+VH pair, PNG with
typed corners, PNG with a world file, PNG with a pre-flood image), a batch, refusals, bad form values and the
served web page. Prints PASS/FAIL per check and exits with 1 if anything fails.
"""
from __future__ import annotations

import argparse
import json
import mimetypes
import sys
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def call(url, method="GET", fields=None, files=None, timeout=600):
    """files: list of (form field, path). Returns (status, parsed JSON or text)."""
    data, headers = None, {}
    if fields is not None or files is not None:
        b = uuid.uuid4().hex
        parts = []
        for k, v in (fields or {}).items():
            parts.append(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
        for k, p in files or []:
            p = Path(p)
            ct = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
            parts.append(f'--{b}\r\nContent-Disposition: form-data; name="{k}"; filename="{p.name}"\r\n'
                         f"Content-Type: {ct}\r\n\r\n".encode() + p.read_bytes() + b"\r\n")
        data = b"".join(parts) + f"--{b}--\r\n".encode()
        headers["Content-Type"] = f"multipart/form-data; boundary={b}"
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body, status = r.read(), r.status
    except urllib.error.HTTPError as e:
        body, status = e.read(), e.code
    try:
        return status, json.loads(body)
    except ValueError:
        return status, body.decode("utf8", "replace")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://localhost:8000")
    ap.add_argument("--demo", default=str(ROOT.parent / "outputs" / "DEMO_IMAGES"))
    a = ap.parse_args()
    U, D = a.url.rstrip("/"), Path(a.demo)
    rows = []

    def check(name, ok, detail=""):
        ok = bool(ok)
        rows.append(ok)
        print(f"{'PASS' if ok else 'FAIL'}  {name}  {str(detail)[:150]}")

    def detect(files, refs=(), **fields):
        return call(f"{U}/api/detect", "POST", fields, [("files", f) for f in files] + [("reference", f) for f in refs])

    def first(payload):
        return payload["results"][0] if isinstance(payload, dict) and payload.get("results") else {}

    s, h = call(f"{U}/api/health")
    check("health answers", s == 200 and h.get("status") == "ok", h if s != 200 else f"{h['detector']} on {h['device']}")
    check("model is loaded (not backup mode)", bool(h.get("model_loaded")), h.get("error") or h.get("model"))
    s, demos = call(f"{U}/api/demo")
    check("demo list has the prepared cases", s == 200 and len(demos) >= 19, f"{len(demos)} cases")

    t0 = time.time()
    for c in demos:
        s, r = call(f"{U}/api/demo/{c['case']}", "POST")
        check(f"demo case {c['case']}", s == 200 and r.get("passed"), f"expected {c['expected']}, got {r.get('got')}")
    print(f"      all demo cases in {time.time() - t0:.0f}s")
    s, r = call(f"{U}/api/demo/no_such_case", "POST")
    check("unknown demo case gives 404", s == 404, s)

    g = D / "01_sentinel1_geotiff"
    s, p = detect([g / "A_dadu_flood.tif"])
    r = first(p)
    check("upload GeoTIFF: flood", r.get("verdict") == "FLOOD DETECTED" and r.get("bounds") and r["images"]["overlay"].startswith("data:image/png"),
          f"{r.get('verdict')} {r.get('flood_km2')} km²")
    check("result has a verdict level and an explanation", r.get("verdict_level") in
          ("FLOOD DETECTED", "SMALL FLOOD - CHECK") and len(r.get("verdict_reason") or "") > 10, r.get("verdict_level"))
    dl = r.get("downloads") or {}
    for f, want in (("flood_report.pdf", b"%PDF"), ("flood_classes.tif", b"II*"), ("flood_areas.geojson", b"{"),
                    ("flood_map.png", b"\x89PNG")):
        try:
            with urllib.request.urlopen(U + dl[f], timeout=60) as resp:
                ok, head = resp.status == 200, resp.read(4)
        except (KeyError, urllib.error.URLError) as e:
            ok, head = False, str(e).encode()
        check(f"download {f}", ok and head.startswith(want), head[:4])
    s, x = call(f"{U}/api/results/{r.get('result_id')}/../../secret", "GET")
    check("download of an unknown file is refused", s == 404, s)
    if r.get("result_id"):
        req = urllib.request.Request(f"{U}/api/route", data=json.dumps({"result_id": r["result_id"]}).encode(),
                                     method="POST", headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=300) as resp:
                rt = json.loads(resp.read())
        except urllib.error.HTTPError as e:
            rt = json.loads(e.read())
        check("relief routes on the detected flood map", rt.get("routes") and rt["evidence"]["roads_in_window"] > 0,
              f"{rt.get('start', {}).get('name')} -> {rt.get('end', {}).get('name')}: "
              + ", ".join(f"{q['stats']['length_km']} km ({q['stats']['flood_exposed_km']} km flooded)" for q in rt.get("routes", []))
              if rt.get("routes") else rt)
    s, p = detect([g / "E_dry_land.tif"])
    check("upload GeoTIFF: dry land", first(p).get("verdict") == "NO FLOOD DETECTED", first(p).get("verdict"))
    s, p = detect([g / "H_flood_separate_files_VH.tif", g / "H_flood_separate_files_VV.tif"])
    check("upload VV + VH as two files: one result, dual polarisation",
          len(p.get("results", [])) == 1 and first(p).get("polarisation", "").startswith("VV + VH") and first(p).get("flood"),
          f"{len(p.get('results', []))} result(s), {first(p).get('polarisation')}")
    png = D / "03_png_type_coordinates" / "J_png_flood_typed_corners.png"
    s, p = detect([png], location="67.82446 26.64376 67.91662 26.73592")
    check("upload PNG + typed corners", first(p).get("flood") and "JRC" in first(p).get("permanent_water_source", ""), first(p).get("permanent_water_source"))
    s, p = detect([png], location="26.64376 67.82446 26.73592 67.91662")
    check("upload PNG + swapped corners: corrected with a warning", first(p).get("flood") and first(p).get("warnings", 0) >= 1,
          [n for n in first(p).get("notes", []) if "swapped" in n])
    s, p = detect([png])
    check("upload PNG without a location: answered, permanent water not removed",
          first(p).get("status") == "ok" and first(p).get("permanent_water_source") == "not removed", first(p).get("permanent_water_source"))
    s, p = detect([png], location="60 20 80 40")
    check("upload PNG + absurd corners: refused with a message", first(p).get("status") == "rejected", first(p).get("message"))
    s, p = detect([png], location="hello")
    check("upload PNG + text as location: refused with a message", first(p).get("status") == "rejected", first(p).get("message"))
    w = D / "04_png_with_world_or_bbox_file"
    s, p = detect([w / "M_dadu_flood_worldfile.png", w / "M_dadu_flood_worldfile.pgw"])
    check("upload PNG + world file", first(p).get("flood") and first(p).get("bounds"), first(p).get("bounds"))
    s, p = detect([w / "N_lake_only.png", w / "N_lake_only.bbox.txt"])
    check("upload PNG + bbox file: lake only", first(p).get("verdict") == "NO FLOOD DETECTED", first(p).get("verdict"))
    c5 = D / "05_pre_flood_comparison"
    s, p = detect([c5 / "O_flood_no_location.png"], refs=[c5 / "O_flood_no_location_before.png"])
    check("upload PNG + pre-flood PNG", first(p).get("flood") and "pre-flood" in first(p).get("permanent_water_source", ""),
          first(p).get("permanent_water_source"))
    bad = D / "06_invalid_inputs"
    s, p = detect([g / "B_flood_and_river.tif"], refs=[bad / "Q_optical_colour_photo.jpg"])
    check("bad pre-flood image is ignored, flood image still answered", first(p).get("flood") and first(p).get("warnings", 0) >= 1,
          first(p).get("verdict"))
    for f in ("Q_optical_colour_photo.jpg", "R_optical_multispectral.tif", "S_empty_image.png"):
        s, p = detect([bad / f])
        check(f"refused with a message: {f}", s == 200 and first(p).get("status") == "rejected" and len(first(p).get("message", "")) > 20,
              first(p).get("message"))
    s, p = detect([g / "A_dadu_flood.tif", g / "E_dry_land.tif", bad / "Q_optical_colour_photo.jpg", png],
                  location="67.82446 26.64376 67.91662 26.73592")
    got = {r["name"]: (r.get("verdict") or r["status"]) for r in p.get("results", [])}
    check("batch of 4 files: each answered on its own",
          got.get("A_dadu_flood") == "FLOOD DETECTED" and got.get("E_dry_land") == "NO FLOOD DETECTED"
          and got.get("Q_optical_colour_photo") == "rejected" and got.get(png.stem) == "FLOOD DETECTED", got)
    s, p = detect([ROOT / "README.md"])
    check("unsupported file type: refused with a message", first(p).get("status") == "rejected", first(p).get("message"))
    s, p = detect([png], pixel_m="abc")
    check("pixel size that is not a number: 400 with a message", s == 400 and "pixel" in str(p), s)
    s, p = call(f"{U}/api/detect", "POST", {"location": ""}, [])
    check("no file in the request: clear error, no crash", s in (400, 422), s)
    s, page = call(f"{U}/")
    check("web page is served", s == 200 and "<div id=\"root\">" in str(page), s)
    # live satellite fetch as a background job with progress steps (a saved pass: no internet needed)
    req = urllib.request.Request(f"{U}/api/live/start", method="POST", headers={"Content-Type": "application/json"},
                                 data=json.dumps({"place": "Dera Allah Yar", "when": "2022-08-30T01:25:00Z",
                                                  "optical": False}).encode())
    with urllib.request.urlopen(req, timeout=60) as resp:
        jid = json.loads(resp.read()).get("job")
    job, t0 = {}, time.time()
    while time.time() - t0 < 600:
        time.sleep(1)
        s, job = call(f"{U}/api/live/job/{jid}")
        if job.get("done"):
            break
    lr = job.get("result") or {}
    check("live job: steps reported and flood found (Dera Allah Yar, 30 Aug 2022)",
          len(job.get("steps", [])) >= 3 and lr.get("verdict") == "FLOOD DETECTED" and lr.get("live", {}).get("datetime"),
          f"{len(job.get('steps', []))} steps, {lr.get('verdict_level')} {lr.get('flood_km2')} km²")
    s, x = call(f"{U}/api/live/job/nonexistent")
    check("unknown live job gives 404", s == 404, s)
    s, h = call(f"{U}/api/health")
    check("service still healthy after all requests", s == 200 and h.get("model_loaded"), h.get("detector"))

    print(f"\n{sum(rows)}/{len(rows)} web checks passed")
    sys.exit(0 if all(rows) else 1)


if __name__ == "__main__":
    main()
