"""Fetch the newest Sentinel-1 radar pass over any place in Pakistan, ready for the flood detector.

  from resqflood.live_s1 import list_passes, fetch_pass
  passes = list_passes(67.78, 26.73, size_km=20, days=30)          # newest first
  meta = fetch_pass(67.78, 26.73, size_km=20, when=passes[0]["datetime"], out_dir=Path("LIVE_FETCH"))

Two sources on Microsoft Planetary Computer (free, anonymous read token, no account):
  rtc  sentinel-1-rtc: radiometrically terrain-corrected gamma0, the SAME product the model was trained on.
       Available about 2 to 3 days after the satellite pass.
  grd  sentinel-1-grd: the raw Level-1 GRD product, available a few hours after the pass. Calibrated here to
       gamma0 with the product's own calibration table and thermal-noise table, georeferenced from its ground
       control points. On flat ground this is close to rtc; in hills rtc is better (terrain flattening).
Only the window around the place is read from the cloud-optimised GeoTIFFs (no full scene is downloaded).

The window is written as a 2-band float32 GeoTIFF (VV, VH, linear), EPSG:4326, 0.00018 deg pixels (about 20 m),
the format of the training chips, so the normal detector path reads it unchanged.

Optional extras: a dry-season "before" pass of the same place and orbit (March to May), used by the detector as
the pre-flood reference for permanent water; and a Sentinel-2 true-colour picture near the same date, only for
the eye (the detector never uses optical data).
"""
from __future__ import annotations

import json
import time
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

PC = "https://planetarycomputer.microsoft.com/api"
RES = 0.00018                       # degrees per pixel, as the training chips
MAX_KM = 60                         # largest window side (3,300 px); the detector handles it in about 15 s
_TOKENS: dict = {}

# Places for the web page (town centres, approximate). Province = where the place lies.
PLACES = {
    # Sindh
    "Dadu": (67.78, 26.73, "Sindh"), "Johi": (67.61, 26.69, "Sindh"), "Manchar Lake": (67.67, 26.42, "Sindh"),
    "Larkana": (68.21, 27.56, "Sindh"), "Jacobabad": (68.44, 28.28, "Sindh"), "Sukkur (Indus)": (68.86, 27.70, "Sindh"),
    "Khairpur": (68.76, 27.53, "Sindh"), "Nawabshah": (68.41, 26.24, "Sindh"), "Hyderabad": (68.37, 25.39, "Sindh"),
    "Mirpur Khas": (69.01, 25.53, "Sindh"), "Badin": (68.84, 24.66, "Sindh"), "Thatta": (67.92, 24.75, "Sindh"),
    "Karachi": (67.01, 24.86, "Sindh"),
    # Punjab
    "Rajanpur": (70.33, 29.10, "Punjab"), "Dera Ghazi Khan": (70.63, 30.06, "Punjab"),
    "Muzaffargarh": (71.19, 30.07, "Punjab"), "Multan": (71.47, 30.20, "Punjab"), "Bahawalpur": (71.68, 29.40, "Punjab"),
    "Jhang (Chenab)": (72.32, 31.27, "Punjab"), "Mianwali (Indus)": (71.54, 32.58, "Punjab"),
    "Kasur (Sutlej)": (74.45, 31.12, "Punjab"), "Lahore (Ravi)": (74.30, 31.58, "Punjab"),
    "Sialkot (Chenab)": (74.53, 32.49, "Punjab"), "Narowal": (74.87, 32.10, "Punjab"),
    # Balochistan
    "Jhal Magsi": (67.45, 28.28, "Balochistan"), "Dera Murad Jamali": (68.22, 28.55, "Balochistan"),
    "Dera Allah Yar": (68.35, 28.37, "Balochistan"), "Sibi": (67.88, 29.54, "Balochistan"),
    "Uthal (Lasbela)": (66.62, 25.81, "Balochistan"), "Quetta": (67.00, 30.18, "Balochistan"),
    "Gwadar": (62.33, 25.13, "Balochistan"),
    # Khyber Pakhtunkhwa
    "Nowshera (Kabul River)": (71.98, 34.02, "Khyber Pakhtunkhwa"), "Charsadda": (71.74, 34.15, "Khyber Pakhtunkhwa"),
    "Peshawar": (71.56, 34.01, "Khyber Pakhtunkhwa"), "Mardan": (72.04, 34.20, "Khyber Pakhtunkhwa"),
    "Dera Ismail Khan": (70.90, 31.83, "Khyber Pakhtunkhwa"), "Mingora (Swat)": (72.36, 34.78, "Khyber Pakhtunkhwa"),
    "Tarbela Dam": (72.70, 34.09, "Khyber Pakhtunkhwa"), "Chitral": (71.79, 35.85, "Khyber Pakhtunkhwa"),
    # North
    "Islamabad": (73.05, 33.69, "Islamabad"), "Mangla Dam": (73.65, 33.15, "Azad Kashmir"),
    "Muzaffarabad": (73.47, 34.37, "Azad Kashmir"), "Gilgit": (74.31, 35.92, "Gilgit-Baltistan"),
    "Skardu": (75.63, 35.30, "Gilgit-Baltistan"),
}


class FetchError(Exception):
    """A clear message for the user (no scene, no internet, place outside Pakistan ...)."""


# ------------------------------------------------------------------ catalogue
def _http_json(url, body=None, timeout=60, tries=3):
    last = None
    for k in range(tries):
        try:
            req = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None,
                                         headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.load(r)
        except Exception as e:     # noqa: BLE001 - network errors of every kind
            last = e
            time.sleep(2 * (k + 1))
    raise FetchError(f"the satellite catalogue (Microsoft Planetary Computer) could not be reached: {last}")


def token(coll):
    t = _TOKENS.get(coll)
    if not t or time.time() > t[1] - 300:
        d = _http_json(f"{PC}/sas/v1/token/{coll}")
        _TOKENS[coll] = (d["token"], time.time() + 40 * 60)
    return _TOKENS[coll][0]


def signed(href, coll):
    return f"{href}?{token(coll)}"


def search(coll, bbox, start, end, limit=100, query=None):
    body = {"collections": [coll], "bbox": list(bbox), "limit": limit,
            "datetime": f"{start:%Y-%m-%dT%H:%M:%SZ}/{end:%Y-%m-%dT%H:%M:%SZ}",
            "sortby": [{"field": "properties.datetime", "direction": "desc"}]}
    if query:
        body["query"] = query
    return _http_json(f"{PC}/stac/v1/search", body)["features"]


def parse_time(s) -> datetime:
    s = str(s).strip().replace("Z", "+00:00")
    if len(s) == 10:
        s += "T23:59:59+00:00"
    t = datetime.fromisoformat(s)
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def grid(lon, lat, size_km):
    """Square window centred on lon/lat: (transform, (H, W), (west, south, east, north))."""
    from rasterio.transform import from_origin
    size_km = float(min(max(size_km, 5), MAX_KM))
    h = w = int(round(size_km * 1000 / 20))          # same pixel count both ways, as the training chips
    T = from_origin(lon - w / 2 * RES, lat + h / 2 * RES, RES, RES)
    return T, (h, w), (lon - w / 2 * RES, lat - h / 2 * RES, lon + w / 2 * RES, lat + h / 2 * RES)


def _footprint_cover(item, bounds):
    """Share of the window inside the item's footprint (0..1)."""
    try:
        from shapely.geometry import box, shape
        b = box(*bounds)
        return float(shape(item["geometry"]).intersection(b).area / b.area)
    except Exception:          # noqa: BLE001
        return 1.0


def check_location(lon, lat):
    if not (60.5 <= lon <= 77.9 and 23.4 <= lat <= 37.2):
        raise FetchError(f"{lat:.4f} N, {lon:.4f} E is outside Pakistan. Give a place inside Pakistan "
                         "(latitude 23.5 to 37, longitude 60.5 to 78).")


def list_passes(lon, lat, size_km=20, days=30, end=None, source="rtc"):
    """Satellite passes over the window, newest first. Slices of one pass are grouped into one entry."""
    check_location(lon, lat)
    coll = "sentinel-1-rtc" if source == "rtc" else "sentinel-1-grd"
    end = parse_time(end) if end else datetime.now(timezone.utc)
    _, _, b = grid(lon, lat, size_km)
    feats = [f for f in search(coll, b, end - timedelta(days=days), end)
             if {"vv", "vh"} <= set(f["assets"])]
    passes = []
    for f in feats:
        p = f["properties"]
        t = parse_time(p["datetime"])
        same = next((q for q in passes if abs((q["_t"] - t).total_seconds()) < 180
                     and q["relative_orbit"] == p.get("sat:relative_orbit")), None)
        cov = _footprint_cover(f, b)
        if same:
            same["items"].append(f)
            same["cover"] = min(1.0, same["cover"] + cov)
            continue
        passes.append(dict(_t=t, datetime=t.strftime("%Y-%m-%dT%H:%M:%SZ"), platform=p.get("platform", ""),
                           relative_orbit=p.get("sat:relative_orbit"), direction=p.get("sat:orbit_state", ""),
                           source=source, cover=cov, items=[f]))
    now = datetime.now(timezone.utc)
    for q in passes:
        q["cover"] = round(q["cover"], 3)
        q["age_hours"] = round((now - q["_t"]).total_seconds() / 3600, 1)
        q["item_ids"] = [f["id"] for f in q["items"]]
    return passes


def public(p):
    """A pass without the raw STAC items (for JSON)."""
    return {k: v for k, v in p.items() if not k.startswith("_") and k != "items"}


# ------------------------------------------------------------------ reading
def _strips(href, env, w, n=6):
    """Read a window as n horizontal strips in parallel (each its own connection): the cloud files answer many
    small tile requests, so parallel strips are several times faster than one sequential read."""
    import rasterio
    from concurrent.futures import ThreadPoolExecutor
    from rasterio.windows import Window
    r0, h = int(w.row_off), int(w.height)
    cuts = np.linspace(0, h, n + 1).astype(int)

    def part(k):
        with rasterio.Env(**env), rasterio.open(href) as s:
            return s.read(1, window=Window(w.col_off, r0 + cuts[k], w.width, cuts[k + 1] - cuts[k]))
    with ThreadPoolExecutor(n) as ex:
        return np.concatenate(list(ex.map(part, range(n))), axis=0)


def _read_rtc(items, T, shape, bounds):
    import rasterio
    from rasterio.warp import Resampling, reproject, transform_bounds
    from rasterio.windows import Window, from_bounds
    from concurrent.futures import ThreadPoolExecutor
    out = {"vv": np.full(shape, np.nan, "float32"), "vh": np.full(shape, np.nan, "float32")}
    env = dict(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", GDAL_HTTP_MAX_RETRY="5", GDAL_HTTP_RETRY_DELAY="3",
               GDAL_HTTP_MULTIPLEX="YES", GDAL_HTTP_VERSION="2", VSI_CACHE="TRUE")

    def one(href):
        tmp = np.full(shape, np.nan, "float32")
        with rasterio.Env(**env), rasterio.open(href) as s:
            sb = transform_bounds("EPSG:4326", s.crs, *bounds, densify_pts=21)
            w = from_bounds(*sb, s.transform).round_offsets().round_lengths()
            c0, r0 = max(int(w.col_off) - 4, 0), max(int(w.row_off) - 4, 0)
            c1, r1 = min(int(w.col_off + w.width) + 4, s.width), min(int(w.row_off + w.height) + 4, s.height)
            if c1 - c0 < 8 or r1 - r0 < 8:
                return tmp                                   # this slice does not reach the window
            w = Window(c0, r0, c1 - c0, r1 - r0)             # clipped read: much faster than a boundless one
            a = _strips(href, env, w).astype("float32")
            a[~(a > 0)] = np.nan
            reproject(a, tmp, src_transform=s.window_transform(w), src_crs=s.crs, dst_transform=T,
                      dst_crs="EPSG:4326", resampling=Resampling.average, src_nodata=np.nan, dst_nodata=np.nan)
        return tmp

    for it in items:
        with ThreadPoolExecutor(2) as ex:                    # VV and VH at the same time
            got = dict(zip(("vv", "vh"), ex.map(one, [signed(it["assets"][p]["href"], "sentinel-1-rtc") for p in ("vv", "vh")])))
        for pol, tmp in got.items():
            fill = np.isnan(out[pol]) & np.isfinite(tmp)
            out[pol][fill] = tmp[fill]
        if np.isfinite(out["vv"]).mean() > 0.98:
            break
    return out["vv"], out["vh"]


def _vectors(xml_text, tag, value_tag):
    root = ET.fromstring(xml_text)
    lines, pix, vals = [], [], []
    for v in root.iter(tag):
        lines.append(int(v.find("line").text))
        pix.append(np.array(v.find("pixel").text.split(), float))
        vals.append(np.array(v.find(value_tag).text.split(), float))
    return np.array(lines), pix, vals


def _lut(lines, pix, vals, rows, cols):
    """Bilinear look-up table on the window rows x cols from Sentinel-1 annotation vectors."""
    per_vec = np.array([np.interp(cols, p, v) for p, v in zip(pix, vals)])       # (n_vectors, n_cols)
    out = np.empty((rows.size, cols.size), "float32")
    for j in range(cols.size):
        out[:, j] = np.interp(rows, lines, per_vec[:, j])
    return out


def _noise_lut(xml_text, rows, cols, H):
    """Thermal noise power on the window (range vectors x azimuth vectors when present, IPF >= 2.9)."""
    root = ET.fromstring(xml_text)
    if root.find(".//noiseRangeVectorList") is not None:
        tag, val = "noiseRangeVector", "noiseRangeLut"
    elif root.find(".//noiseVectorList") is not None:
        tag, val = "noiseVector", "noiseLut"
    else:
        return np.zeros((rows.size, cols.size), "float32")
    lines, pix, vals = _vectors(xml_text, tag, val)
    n = _lut(lines, pix, vals, rows, cols)
    az = root.find(".//noiseAzimuthVectorList")
    if az is not None and len(az):
        a = np.ones((rows.size, cols.size), "float32")
        for v in az.iter("noiseAzimuthVector"):
            fl, ll = int(v.find("firstRangeSample").text), int(v.find("lastRangeSample").text)
            fa, la = int(v.find("firstAzimuthLine").text), int(v.find("lastAzimuthLine").text)
            li = np.array(v.find("line").text.split(), float)
            lu = np.array(v.find("noiseAzimuthLut").text.split(), float)
            rsel = (rows >= fa) & (rows <= la)
            csel = (cols >= fl) & (cols <= ll)
            if rsel.any() and csel.any():
                a[np.ix_(rsel, csel)] = np.interp(rows[rsel], li, lu)[:, None]
        n = n * a
    return n


def _read_grd(items, T, shape, bounds):
    """Raw GRD window -> gamma0 (linear) on the 20 m grid: DN^2 minus thermal noise, divided by the gamma table."""
    import rasterio
    from rasterio.control import GroundControlPoint
    from rasterio.transform import GCPTransformer
    from rasterio.warp import Resampling, reproject
    from rasterio.windows import Window
    out = {"vv": np.full(shape, np.nan, "float32"), "vh": np.full(shape, np.nan, "float32")}
    env = dict(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", GDAL_HTTP_MAX_RETRY="5", GDAL_HTTP_RETRY_DELAY="3")
    w_, s_, e_, n_ = bounds
    xs = np.r_[np.linspace(w_, e_, 9), np.full(9, e_), np.linspace(e_, w_, 9), np.full(9, w_)]
    ys = np.r_[np.full(9, n_), np.linspace(n_, s_, 9), np.full(9, s_), np.linspace(s_, n_, 9)]
    for it in items:
        for pol in ("vv", "vh"):
            with rasterio.Env(**env), rasterio.open(signed(it["assets"][pol]["href"], "sentinel-1-grd")) as s:
                gcps, gcrs = s.gcps
                if not gcps:
                    continue
                tr = GCPTransformer(gcps)
                r, c = tr.rowcol(xs, ys)
                r0, r1 = max(int(np.min(r)) - 32, 0), min(int(np.max(r)) + 32, s.height)
                c0, c1 = max(int(np.min(c)) - 32, 0), min(int(np.max(c)) + 32, s.width)
                if r1 - r0 < 16 or c1 - c0 < 16:
                    continue                                          # the window is not in this slice
                win = Window(c0, r0, c1 - c0, r1 - r0)
                dn = s.read(1, window=win).astype("float32")
                H = s.height
            rows, cols = np.arange(r0, r1, dtype=float), np.arange(c0, c1, dtype=float)
            cal = _http_json_text(signed(it["assets"][f"schema-calibration-{pol}"]["href"], "sentinel-1-grd"))
            lines, pix, gam = _vectors(cal, "calibrationVector", "gamma")
            A = _lut(lines, pix, gam, rows, cols)
            try:
                noise = _noise_lut(_http_json_text(signed(it["assets"][f"schema-noise-{pol}"]["href"], "sentinel-1-grd")),
                                   rows, cols, H)
            except Exception:        # noqa: BLE001 - noise table missing: keep the signal without noise removal
                noise = np.zeros_like(A)
            # noise removal can go below zero over calm water: floor at -35 dB, darker than any real surface
            lin = np.where(dn > 0, np.maximum((dn ** 2 - noise) / A ** 2, 10 ** -3.5), np.nan).astype("float32")
            near = [g for g in gcps if r0 - 3000 <= g.row <= r1 + 3000 and c0 - 3000 <= g.col <= c1 + 3000] or gcps
            sh = [GroundControlPoint(row=g.row - r0, col=g.col - c0, x=g.x, y=g.y, z=g.z) for g in near]
            tmp = np.full(shape, np.nan, "float32")
            reproject(lin, tmp, gcps=sh, src_crs=gcrs, dst_transform=T, dst_crs="EPSG:4326",
                      resampling=Resampling.average, src_nodata=np.nan, dst_nodata=np.nan)
            fill = np.isnan(out[pol]) & np.isfinite(tmp)
            out[pol][fill] = tmp[fill]
        if np.isfinite(out["vv"]).mean() > 0.98:
            break
    return out["vv"], out["vh"]


def _http_json_text(url, timeout=60):
    for k in range(3):
        try:
            with urllib.request.urlopen(url, timeout=timeout) as r:
                return r.read().decode("utf8")
        except Exception:          # noqa: BLE001
            if k == 2:
                raise
            time.sleep(2 * (k + 1))


def _write(path: Path, vv, vh, T, tags):
    import rasterio
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".part.tif")
    with rasterio.open(tmp, "w", driver="GTiff", height=vv.shape[0], width=vv.shape[1], count=2, dtype="float32",
                       crs="EPSG:4326", transform=T, compress="deflate", predictor=3) as d:
        d.write(vv, 1)
        d.write(vh, 2)
        d.descriptions = ("VV", "VH")
        d.update_tags(**{k: str(v) for k, v in tags.items()})
    tmp.replace(path)
    return path


def safe_name(s):
    return "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in str(s)).strip("_") or "place"


def saved_pass(lon, lat, size_km, source, out_dir, when=None, before=False, max_min=None):
    """A pass of this window downloaded earlier (the one nearest to `when`, else the newest), as fetch_pass facts."""
    import rasterio
    pat = f"S1_*_{lat:.3f}N_{lon:.3f}E_{int(size_km)}km_*_{source}.tif"
    files = [f for f in Path(out_dir).glob(pat) if ("_BEFORE_" in f.name) == before and "_BEFOREMED" not in f.name]
    stamps = []
    for f in files:
        try:
            stamps.append((datetime.strptime(f.stem.split("_")[-2], "%Y%m%dT%H%M").replace(tzinfo=timezone.utc), f))
        except ValueError:
            pass
    if not stamps:
        return None
    if when:
        t = parse_time(when)
        st, f = min(stamps, key=lambda x: abs((x[0] - t).total_seconds()))
        if max_min is not None and abs((st - t).total_seconds()) > max_min * 60:
            return None
    else:
        st, f = max(stamps)
    with rasterio.open(f) as s:
        tags = s.tags()
        valid = float(np.isfinite(s.read(1)).mean())
    t = parse_time(tags.get("datetime", f"{st:%Y-%m-%dT%H:%M:%S}Z"))
    _, _, b = grid(lon, lat, size_km)
    ro = tags.get("relative_orbit")
    return dict(path=str(f), name=f.stem, bounds=[round(x, 6) for x in b], size_km=size_km, _t=t,
                datetime=t.strftime("%Y-%m-%dT%H:%M:%SZ"), platform=tags.get("platform", ""),
                relative_orbit=int(ro) if ro and ro.isdigit() else ro, direction=tags.get("direction", ""),
                source=source, cover=1.0, age_hours=round((datetime.now(timezone.utc) - t).total_seconds() / 3600, 1),
                item_ids=tags.get("items", "").split(";"), valid_pct=round(100 * valid, 1), seconds=0.0, cached=True,
                shift_note=tags.get("shift_note", ""))


def fetch_pass(lon, lat, size_km=20, when=None, source="rtc", out_dir: Path = Path("LIVE_FETCH"), label=None,
               days=30, passes=None):
    """Download the window of one pass (the newest one when `when` is None) -> dict with the GeoTIFF path and facts."""
    check_location(lon, lat)
    T, shape, b = grid(lon, lat, size_km)
    if when and passes is None:     # this exact pass saved before: no catalogue search, works without internet
        hit = saved_pass(lon, lat, size_km, source, out_dir, when=when, before="BEFORE" in str(label or ""), max_min=10)
        if hit:
            return hit
    if passes is None:
        try:
            passes = list_passes(lon, lat, size_km, days=days,
                                 end=(parse_time(when) + timedelta(minutes=5)) if when else None, source=source)
        except FetchError as e:     # no internet: fall back to the newest saved pass of this place
            hit = saved_pass(lon, lat, size_km, source, out_dir, when=when, before="BEFORE" in str(label or ""))
            if hit:
                hit["offline_note"] = (f"No connection to the satellite catalogue ({str(e)[:80]}); the newest SAVED "
                                       f"pass of this place was used ({hit['datetime'][:16]} UTC).")
                return hit
            raise
    if when:
        t = parse_time(when)
        passes = sorted(passes, key=lambda q: abs((q["_t"] - t).total_seconds()))
    passes = [q for q in passes if q["cover"] >= 0.3]
    if not passes:
        raise FetchError(f"no Sentinel-1 pass ({source.upper()}) covers this place in the {days} days before "
                         f"{when or 'today'}. Try a longer search or the other source.")
    p = passes[0]
    t0 = time.time()
    name = (f"S1_{safe_name(label or 'place')}_{lat:.3f}N_{lon:.3f}E_{int(size_km)}km_"
            f"{p['_t']:%Y%m%dT%H%M}_{source}")
    path = Path(out_dir) / f"{name}.tif"
    facts = dict(path=str(path), name=name, bounds=[round(x, 6) for x in b], size_km=size_km, **public(p))
    if path.exists():               # fetched before: no download (also works offline)
        import rasterio
        with rasterio.open(path) as s:
            tags = s.tags()
            valid = float(np.isfinite(s.read(1)).mean())
        return dict(facts, valid_pct=round(100 * valid, 1), seconds=0.0, cached=True,
                    shift_note=tags.get("shift_note", ""))
    reader = _read_rtc if source == "rtc" else _read_grd
    vv, vh = reader(p["items"], T, shape, b)
    valid = float(np.isfinite(vv).mean())
    if valid < 0.3:
        raise FetchError(f"the pass of {p['datetime']} covers only {valid:.0%} of this window "
                         "(the place is at the edge of the satellite swath). Choose another pass.")
    shift_note = ""
    if source == "grd":
        vv, vh, shift_note = coregister_grd(lon, lat, size_km, p, vv, vh, out_dir, label)
    _write(path, vv, vh, T,
           dict(source=f"Microsoft Planetary Computer sentinel-{'1-rtc gamma0 (terrain corrected)' if source == 'rtc' else '1-grd, calibrated to gamma0 here'}",
                items=";".join(p["item_ids"]), datetime=p["datetime"], platform=p["platform"],
                relative_orbit=p["relative_orbit"], direction=p["direction"], centre=f"{lat},{lon}",
                size_km=size_km, shift_note=shift_note))
    return dict(facts, valid_pct=round(100 * valid, 1), seconds=round(time.time() - t0, 1), cached=False,
                shift_note=shift_note)


def estimate_shift(a, b, max_px=15):
    """Integer pixel shift (rows, cols) that moves image b onto image a, from the cross-correlation of the
    smoothed dB images; also the correlation before and after."""
    from scipy import ndimage
    f = lambda x: ndimage.uniform_filter(np.nan_to_num(10 * np.log10(np.where(x > 0, x, np.nan)), nan=-10.0), 5)
    A, B = f(a), f(b)
    A, B = A - A.mean(), B - B.mean()
    c = np.fft.ifft2(np.fft.fft2(A) * np.conj(np.fft.fft2(B))).real
    H, W = c.shape
    i, j = np.unravel_index(c.argmax(), c.shape)
    dy, dx = (i if i < H / 2 else i - H), (j if j < W / 2 else j - W)
    m = (slice(max_px * 2, -max_px * 2),) * 2
    before = float(np.corrcoef(A[m].ravel(), B[m].ravel())[0, 1])
    after = float(np.corrcoef(A[m].ravel(), np.roll(B, (dy, dx), (0, 1))[m].ravel())[0, 1])
    return int(dy), int(dx), before, after


def apply_shift(x, dy, dx):
    out = np.full_like(x, np.nan)
    H, W = x.shape
    out[max(dy, 0):H + min(dy, 0), max(dx, 0):W + min(dx, 0)] = x[max(-dy, 0):H + min(-dy, 0), max(-dx, 0):W + min(-dx, 0)]
    return out


def coregister_grd(lon, lat, size_km, p, vv, vh, out_dir, label):
    """The raw GRD is placed from its ground control points, which sit on a smooth height model, so the image can
    be off by tens of metres. The newest terrain-corrected (RTC) pass of the SAME relative orbit has the same
    viewing geometry, so its offset to the GRD is measured by correlation and removed."""
    try:
        cand = [q for q in list_passes(lon, lat, size_km, days=60, end=p["_t"] + timedelta(minutes=5), source="rtc")
                if q["relative_orbit"] == p["relative_orbit"] and q["cover"] >= 0.8]
        if not cand:
            return vv, vh, ("WARNING: newest raw (GRD) pass; no terrain-corrected pass of the same orbit in the last "
                            "60 days to check its position, so the map may be off by up to about 100 m.")
        ref = fetch_pass(lon, lat, size_km, when=cand[0]["datetime"], source="rtc", out_dir=out_dir, label=label,
                         passes=cand[:1])
        import rasterio
        with rasterio.open(ref["path"]) as s:
            rv = s.read(1)
        dy, dx, c0, c1 = estimate_shift(rv, vv)
        if abs(dy) > 15 or abs(dx) > 15 or c1 < 0.5 or c1 < c0:
            return vv, vh, (f"WARNING: newest raw (GRD) pass; its position could not be checked against the "
                            f"terrain-corrected pass of {ref['datetime'][:10]} (correlation {c1:.2f}).")
        return apply_shift(vv, dy, dx), apply_shift(vh, dy, dx), (
            f"Raw (GRD) pass aligned to the terrain-corrected pass of {ref['datetime'][:10]} (same orbit): moved "
            f"{dy * 20} m north-south, {dx * 20} m east-west; image match {c0:.2f} -> {c1:.2f}.")
    except FetchError as e:
        return vv, vh, f"WARNING: newest raw (GRD) pass; its position could not be checked ({e})."


def fetch_before(lon, lat, size_km, flood_pass, source="rtc", out_dir: Path = Path("LIVE_FETCH"), label=None, n=1):
    """Dry-season pass (March to May) of the same place, same relative orbit, before the flood pass.
    n > 1: the n passes are spread over the dry season and combined by a per-pixel median, so one unusual day
    (rain, wet soil after irrigation) does not make the reference too dark. Saved as ..._BEFOREMED<n>_...tif."""
    t = parse_time(flood_pass["datetime"])
    year = t.year if t.month >= 6 else t.year - 1
    start = datetime(year, 3, 1, tzinfo=timezone.utc)
    end = datetime(year, 5, 31, 23, 59, tzinfo=timezone.utc)
    lab = f"{label or 'place'}_BEFORE"
    try:
        cand = list_passes(lon, lat, size_km, days=(end - start).days + 1, end=end, source=source)
    except FetchError:              # no internet: a dry-season reference of this place saved earlier
        hit = (saved_median(lon, lat, size_km, source, out_dir, n) if n > 1 else None) or \
            saved_pass(lon, lat, size_km, source, out_dir, before=True)
        if hit:
            return hit
        raise
    same = [q for q in cand if q["relative_orbit"] == flood_pass.get("relative_orbit") and q["cover"] >= 0.6]
    cand = same or [q for q in cand if q["cover"] >= 0.6]
    if not cand:
        raise FetchError(f"no dry-season pass (March to May {year}) found for this place")
    if n <= 1 or len(cand) < 2:
        return fetch_pass(lon, lat, size_km, when=cand[0]["datetime"], source=source, out_dir=out_dir,
                          label=lab, passes=cand[:1])
    # newest first; pick n passes spread evenly over the season (first = newest, as the single-pass rule)
    idx = sorted({round(k * (len(cand) - 1) / (n - 1)) for k in range(n)})
    picks = [cand[i] for i in idx]
    T, shape, b = grid(lon, lat, size_km)
    name = (f"S1_{safe_name(lab)}MED{len(picks)}_{lat:.3f}N_{lon:.3f}E_{int(size_km)}km_"
            f"{picks[0]['_t']:%Y%m%dT%H%M}_{source}")
    path = Path(out_dir) / f"{name}.tif"
    members = [fetch_pass(lon, lat, size_km, when=q["datetime"], source=source, out_dir=out_dir, label=lab,
                          passes=[q]) for q in picks]
    if not path.exists():
        import rasterio
        vv, vh = [], []
        for m in members:
            with rasterio.open(m["path"]) as s:
                vv.append(s.read(1))
                vh.append(s.read(2))
        with np.errstate(all="ignore"):
            mvv, mvh = np.nanmedian(np.stack(vv), 0), np.nanmedian(np.stack(vh), 0)
        _write(path, mvv.astype("float32"), mvh.astype("float32"), T,
               dict(source=f"median of {len(picks)} dry-season passes", items=";".join(m["name"] for m in members),
                    datetime=picks[0]["datetime"], dates=";".join(m["datetime"] for m in members),
                    platform=picks[0]["platform"], relative_orbit=picks[0]["relative_orbit"],
                    direction=picks[0]["direction"], centre=f"{lat},{lon}", size_km=size_km))
    out = dict(members[0], path=str(path), name=name, cached=all(m.get("cached") for m in members),
               seconds=round(sum(m.get("seconds", 0) for m in members), 1),
               dates=[m["datetime"] for m in members])
    return out


def saved_median(lon, lat, size_km, source, out_dir, n):
    """A median dry-season reference saved earlier (offline use)."""
    import rasterio
    pat = f"S1_*_BEFOREMED*_{lat:.3f}N_{lon:.3f}E_{int(size_km)}km_*_{source}.tif"
    files = sorted(Path(out_dir).glob(pat))
    if not files:
        return None
    f = files[-1]
    with rasterio.open(f) as s:
        tags = s.tags()
    t = parse_time(tags["datetime"])
    _, _, b = grid(lon, lat, size_km)
    return dict(path=str(f), name=f.stem, bounds=[round(x, 6) for x in b], size_km=size_km, _t=t,
                datetime=tags["datetime"], platform=tags.get("platform", ""), relative_orbit=tags.get("relative_orbit"),
                direction=tags.get("direction", ""), source=source, cover=1.0, age_hours=0.0, item_ids=[],
                valid_pct=100.0, seconds=0.0, cached=True, dates=tags.get("dates", "").split(";"))


def _fetch_optical(lon, lat, size_km, when, days=15, max_cloud=40):
    """Sentinel-2 true-colour picture near `when` (only for the eye) -> (rgb uint8 array or None, facts)."""
    import rasterio
    from rasterio.warp import Resampling, reproject, transform_bounds
    from rasterio.windows import from_bounds
    T, shape, b = grid(lon, lat, size_km)
    t = parse_time(when)
    feats = search("sentinel-2-l2a", b, t - timedelta(days=days), t + timedelta(days=days), limit=50,
                   query={"eo:cloud_cover": {"lt": max_cloud}})
    feats = [f for f in feats if _footprint_cover(f, b) > 0.6 and "visual" in f["assets"]]
    if not feats:
        return None, dict(message=f"no Sentinel-2 picture with less than {max_cloud} % cloud within {days} days")
    feats.sort(key=lambda f: (abs((parse_time(f["properties"]["datetime"]) - t).days) // 4,
                              f["properties"]["eo:cloud_cover"]))
    f = feats[0]
    h = min(shape[0], 1100)
    sc = h / shape[0]
    from rasterio.transform import Affine
    T2 = T * Affine.scale(1 / sc)
    rgb = np.zeros((3, h, int(round(shape[1] * sc))), "uint8")
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR"), \
            rasterio.open(signed(f["assets"]["visual"]["href"], "sentinel-2-l2a")) as s:
        sb = transform_bounds("EPSG:4326", s.crs, *b, densify_pts=21)
        w = from_bounds(*sb, s.transform).round_offsets().round_lengths()
        a = s.read(window=w, boundless=True, fill_value=0)
        for k in range(3):
            reproject(a[k], rgb[k], src_transform=s.window_transform(w), src_crs=s.crs, dst_transform=T2,
                      dst_crs="EPSG:4326", resampling=Resampling.bilinear)
    p = f["properties"]
    return rgb.transpose(1, 2, 0), dict(id=f["id"], datetime=p["datetime"][:19] + "Z",
                                        cloud_pct=round(float(p["eo:cloud_cover"]), 1),
                                        days_from_radar=round((parse_time(p["datetime"]) - t).total_seconds() / 86400, 1))


def fetch_optical(lon, lat, size_km, when, days=15, max_cloud=40, cache_dir=None):
    """Sentinel-2 true-colour picture near `when` (only for the eye). With cache_dir the picture is saved once
    (OPT_<lat>N_<lon>E_<size>km_<date>.png + .json) and reused, also without internet."""
    if cache_dir is None:
        return _fetch_optical(lon, lat, size_km, when, days, max_cloud)
    from PIL import Image
    t = parse_time(when)
    stem = Path(cache_dir) / f"OPT_{lat:.3f}N_{lon:.3f}E_{int(size_km)}km_{t:%Y%m%dT%H%M}"
    png, meta = Path(str(stem) + ".png"), Path(str(stem) + ".json")      # not with_suffix: the name has dots
    if meta.exists():
        info = json.loads(meta.read_text())
        return (np.asarray(Image.open(png).convert("RGB")) if png.exists() else None), info
    rgb, info = _fetch_optical(lon, lat, size_km, when, days, max_cloud)
    stem.parent.mkdir(parents=True, exist_ok=True)
    if rgb is not None:
        Image.fromarray(rgb).save(png)
    meta.write_text(json.dumps(info))
    return rgb, info
