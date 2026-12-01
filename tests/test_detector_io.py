import numpy as np
import pytest

from resqflood.detect import DEFAULT_PARAMS, decide
from resqflood.sar_io import InputError, parse_location


def test_parse_location():
    assert parse_location("67.6 26.6 67.8 26.8") == ("bbox", [67.6, 26.6, 67.8, 26.8])
    assert parse_location("26.7, 67.7")[0] == "center"
    assert parse_location("") is None
    with pytest.raises(InputError):
        parse_location("67.8 26.6 67.6 26.8")       # west > east


def test_river_only_scene_gives_no_flood():
    valid = np.ones((200, 200), bool)
    perm = np.zeros_like(valid)
    perm[:, 90:110] = True                           # river
    prob = np.zeros(valid.shape, "float32")
    prob[perm] = 0.99
    prob[:, 88:90] = 0.9                             # wet bank right next to the river
    fb = prob > 0.5
    p = dict(DEFAULT_PARAMS, t_high=0.5, t_low=0.5, verdict_buffer_px=2, min_blob_px=10, min_frac=0.005, min_km2=1.0)
    d = decide(prob, fb, valid, perm, np.zeros_like(valid), p, px_km2=0.0004)
    assert not d["verdict"]
    assert (d["classes"][:, 95] == 3).all()          # river shown as permanent water


def test_flood_next_to_river_is_detected():
    valid = np.ones((200, 200), bool)
    perm = np.zeros_like(valid)
    perm[:, 90:110] = True
    prob = np.zeros(valid.shape, "float32")
    prob[perm] = 0.99
    prob[20:120, 120:190] = 0.95                     # flooded fields
    fb = prob > 0.5
    p = dict(DEFAULT_PARAMS, t_high=0.5, t_low=0.5, verdict_buffer_px=2, min_blob_px=10, min_frac=0.005, min_km2=1.0)
    d = decide(prob, fb, valid, perm, np.zeros_like(valid), p, px_km2=0.0004)
    assert d["verdict"]
    assert (d["classes"][50, 150] == 2) and (d["classes"][50, 100] == 3)


def test_fallback_only_when_no_model():
    valid = np.ones((100, 100), bool)
    fb = np.zeros_like(valid)
    fb[:50] = True
    d = decide(None, fb, valid, np.zeros_like(valid), np.zeros_like(valid), dict(DEFAULT_PARAMS), px_km2=0.0004)
    assert d["verdict"] and (d["classes"][:50] == 2).all()


def _write_safe(tmp_path, sigma0_vv, sigma0_vh, A=400.0):
    import zipfile
    import rasterio
    from rasterio.control import GroundControlPoint
    H, W = sigma0_vv.shape
    g = [GroundControlPoint(row=i, col=j, x=67.0 + j * 0.0002, y=27.0 - (H - i) * 0.0002, z=0)
         for i in (0, H) for j in (0, W)] + [GroundControlPoint(row=H / 2, col=W / 2, x=67.0 + W * 0.0001, y=27.0 - H * 0.0001, z=0)]
    zp = tmp_path / "S1A_IW_GRDH_TEST.zip"
    with zipfile.ZipFile(zp, "w") as z:
        for pol, s0 in (("vv", sigma0_vv), ("vh", sigma0_vh)):
            n = f"s1a-iw-grd-{pol}-20220830t000000-001"
            f = tmp_path / f"{n}.tiff"
            with rasterio.open(f, "w", driver="GTiff", height=H, width=W, count=1, dtype="uint16") as o:
                o.gcps = (g, "EPSG:4326")
                o.write((np.sqrt(s0) * A).astype("uint16")[::-1], 1)
            z.write(f, f"X.SAFE/measurement/{n}.tiff")
            z.writestr(f"X.SAFE/annotation/calibration/calibration-{n}.xml",
                       "<calibration><calibrationVectorList>" + "".join(
                           f"<calibrationVector><line>{ln}</line><pixel>0 {W - 1}</pixel><sigmaNought>{A} {A}</sigmaNought>"
                           "</calibrationVector>" for ln in (0, H)) + "</calibrationVectorList></calibration>")
    return zp


def test_sentinel1_grd_zip_is_calibrated_and_georeferenced(tmp_path):
    from resqflood.sar_io import load_any
    rng = np.random.default_rng(0)
    vv = (10 ** (rng.uniform(-14, -6, (120, 160)) / 10)).astype("float32")
    zp = _write_safe(tmp_path, vv, vv / 5)
    d = load_any([str(zp)])
    assert d["crs"] == "EPSG:4326" and d["vh"] is not None
    assert abs(np.nanmedian(10 * np.log10(d["vv"])) - np.median(10 * np.log10(vv))) < 0.5      # true sigma0 kept
    assert abs(np.nanmedian(10 * np.log10(d["vv"] / d["vh"])) - 10 * np.log10(5)) < 0.2       # VV/VH ratio kept


def test_zip_that_is_not_sentinel1_is_refused(tmp_path):
    import zipfile
    from resqflood.sar_io import load_any
    zp = tmp_path / "photos.zip"
    with zipfile.ZipFile(zp, "w") as z:
        z.writestr("a.txt", "hello")
    with pytest.raises(InputError):
        load_any([str(zp)])


# ---------------------------------------------------------------- input checks added for the final FYP-1 evaluation
def _speckle(shape, db, seed=0):
    rng = np.random.default_rng(seed)
    return (10 ** (db / 10) * rng.gamma(4.4, 1 / 4.4, shape)).astype("float32")


def _tif(path, bands, desc=None):
    import rasterio
    from rasterio.transform import from_origin
    H, W = bands[0].shape
    with rasterio.open(path, "w", driver="GTiff", height=H, width=W, count=len(bands), dtype="float32",
                       crs="EPSG:4326", transform=from_origin(67.8, 26.7, 0.00018, 0.00018)) as d:
        for i, b in enumerate(bands):
            d.write(b, i + 1)
        if desc:
            d.descriptions = tuple(desc)
    return path


def test_swapped_corners_and_centre_are_corrected():
    from resqflood.sar_io import fix_location_order
    loc, note = fix_location_order(("bbox", [26.6, 67.8, 26.7, 67.9]))          # typed south west north east
    assert loc == ("bbox", [67.8, 26.6, 67.9, 26.7]) and "swapped" in note
    loc, note = fix_location_order(("center", (67.8, 26.5)))                    # typed lon, lat
    assert loc == ("center", (26.5, 67.8)) and "swapped" in note
    assert fix_location_order(("bbox", [67.8, 26.6, 67.9, 26.7])) == (("bbox", [67.8, 26.6, 67.9, 26.7]), None)
    assert fix_location_order(("bbox", [10.0, 45.0, 10.1, 45.1]))[1] is None    # really outside Pakistan: left alone
    assert parse_location("100.5, 13.7") == ("center", (13.7, 100.5))           # longitude first, unambiguous


def test_absurd_corners_and_pixel_sizes_are_refused(tmp_path):
    from PIL import Image
    from resqflood.sar_io import load_image
    f = tmp_path / "radar.png"
    Image.fromarray(np.random.default_rng(0).integers(40, 200, (256, 256), dtype="uint8")).save(f)
    with pytest.raises(InputError):
        load_image(str(f), 20, "60 20 80 40")                # 256 px across 20 degrees: kilometres per pixel
    with pytest.raises(InputError):
        load_image(str(f), 20, "67.80000 26.60000 67.80001 26.60001")
    for bad in (0, -20, 5000):
        with pytest.raises(InputError):
            load_image(str(f), bad, "26.69, 67.87")
    d = load_image(str(f), 20, "67.80 26.60 67.85 26.65")
    assert d["crs"] == "EPSG:4326" and d["vv"].shape[0] >= 32


def test_unnamed_vh_vv_bands_are_put_back_in_order(tmp_path):
    from resqflood.sar_io import load_geotiff
    vv, vh = _speckle((96, 96), -9.0), _speckle((96, 96), -16.0, seed=1)
    d = load_geotiff([str(_tif(tmp_path / "unnamed.tif", [vh, vv]))])
    assert np.nanmedian(d["vv"]) > np.nanmedian(d["vh"]) and any("swapped" in n for n in d["notes"])
    d = load_geotiff([str(_tif(tmp_path / "named.tif", [vh, vv], desc=["VH", "VV"]))])
    assert np.nanmedian(d["vv"]) > np.nanmedian(d["vh"]) and not any("swapped" in n for n in d["notes"])
    d = load_geotiff([str(_tif(tmp_path / "normal.tif", [vv, vh]))])
    assert not any("swapped" in n for n in d["notes"])


def test_too_small_image_is_refused():
    from resqflood.detect import FloodDetector
    with pytest.raises(InputError):
        FloodDetector().detect(_speckle((16, 16), -9.0), _speckle((16, 16), -16.0))


def test_fallback_without_model_does_not_flood_dry_land():
    from resqflood.detect import FloodDetector
    det = FloodDetector()                                    # no model, no tuned threshold
    dry = det.detect(_speckle((200, 200), -9.0), _speckle((200, 200), -16.0))
    assert dry["verdict"] == "NO FLOOD DETECTED" and dry["mode"].startswith("fallback")
    vv = _speckle((200, 200), -9.0)
    vv[:120] = _speckle((120, 200), -21.0, seed=2)           # smooth open water
    wet = det.detect(vv, vv / 5)
    assert wet["verdict"] == "FLOOD DETECTED" and wet["flood_pct"] > 50


def test_pre_flood_image_that_does_not_overlap_is_ignored():
    from resqflood.detect import FloodDetector
    vv = _speckle((200, 200), -9.0)
    vv[:120] = _speckle((120, 200), -21.0, seed=2)
    res = FloodDetector().detect(vv, vv / 5, ref_vv_lin=np.full(vv.shape, np.nan, "float32"))
    assert res["verdict"] == "FLOOD DETECTED" and any("overlap" in n for n in res["notes"])
    same = FloodDetector().detect(vv, vv / 5, ref_vv_lin=vv, ref_vh_lin=vv / 5)
    assert same["verdict"] == "NO FLOOD DETECTED"            # the image compared with itself: nothing new


def test_two_uploads_with_one_name_are_both_kept(tmp_path):
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
    from flood_app import stage
    (tmp_path / "a").mkdir()
    (tmp_path / "b").mkdir()
    (tmp_path / "a" / "scene.tif").write_bytes(b"one")
    (tmp_path / "b" / "scene.tif").write_bytes(b"two!")
    out = stage([str(tmp_path / "a" / "scene.tif"), str(tmp_path / "b" / "scene.tif"), str(tmp_path / "a" / "scene.tif")], tmp_path / "w")
    assert sorted(p.name for p in set(out)) == ["scene.tif", "scene_2.tif"]


# ---------------------------------------------------------------- terrain check (height above nearest river)
def test_high_ground_mask_removes_only_marked_pixels():
    valid = np.ones((100, 100), bool)
    prob = np.zeros(valid.shape, "float32")
    prob[:, :60] = 0.95                                     # water-looking area
    fb = prob > 0.5
    high = np.zeros_like(valid)
    high[:, :20] = True                                     # the left part lies high above any river
    p = dict(DEFAULT_PARAMS, t_high=0.5, t_low=0.5, min_frac=0.01, min_km2=0.1)
    z = np.zeros_like(valid)
    a = decide(prob, fb, valid, z, z, p, px_km2=0.0004)
    b = decide(prob, fb, valid, z, z, p, px_km2=0.0004, high_ground=high)
    assert (a["classes"] == 2).sum() == 6000 and (b["classes"] == 2).sum() == 4000
    assert b["stats"]["high_ground_px"] == 2000 and a["stats"]["high_ground_px"] == 0
    assert (b["classes"][:, :20] == 0).all() and (b["classes"][:, 20:60] == 2).all()


def test_terrain_check_is_off_unless_configured():
    from resqflood.detect import FloodDetector
    det = FloodDetector()
    assert det.high_ground(None, None, (50, 50), dict(det.params), []) == (None, None)
    assert "hand_max_m" not in det.params or not det.params["hand_max_m"]


def test_dem_tile_names_follow_copernicus():
    from resqflood.hand import tile_name
    assert tile_name(26, 67) == "Copernicus_DSM_COG_10_N26_00_E067_00_DEM.tif"
    assert tile_name(-3, -60) == "Copernicus_DSM_COG_10_S03_00_W060_00_DEM.tif"
