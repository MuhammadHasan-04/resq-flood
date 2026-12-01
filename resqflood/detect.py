"""ResQFlood flood detector: U-Net (primary) + radar-threshold fallback, with permanent / seasonal water handling.

    det = FloodDetector.from_model_file("runs/M2/best_model.json")      # or a run folder (runs/M1_unet_r34_lee)
    res = det.detect(vv_linear, vh_linear, transform=T, crs="EPSG:4326")

Per-pixel classes (res["classes"])
  0 dry · 1 possible flood (weak evidence, NOT counted) · 2 FLOOD · 3 permanent water · 4 seasonal water · 255 no data

Flood map (fusion of the two methods; thresholds tuned on the validation split by scripts/tune_detector.py)
  flood = U-Net probability >= t_high                                  (model is confident)
       OR (U-Net probability >= t_low AND radar threshold says water)  (both methods agree)
  "confirmed by both" statistics are reported separately.
Normal water (never counted as flood)
  * permanent water: JRC seasonality == 12 months or occurrence >= 80 %, and/or water in a pre-flood reference image
  * seasonal water zone (JRC occurrence >= seasonal_occ, not permanent): shown as class 4 only if the tuning showed
    that this does not reduce flood accuracy; otherwise the pixels stay flood and are reported as
    "flood inside the normal seasonal-water zone"
Verdict ("FLOOD DETECTED" / "NO FLOOD DETECTED")
  counts flood pixels outside permanent water, outside a riverbank buffer and (optionally) outside the seasonal
  zone, after removing specks smaller than min_blob_px, and compares them with min_frac / min_km2.
Fallback: if the U-Net cannot be loaded or fails, the radar threshold alone is used and reported as such.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np
from scipy import ndimage

from resqflood.sar import training_data as td

DEFAULT_VV_THR_DB = -15.5
# Fallback-only mode (U-Net missing or failed): the radar threshold alone cannot tell dry sand bars from water, so it
# runs with a stricter threshold and a wider riverbank buffer. Chosen on the validation split only (Nov 2026):
# validation flood 48/71, dry 48/52, river-only 10/10; held-out test flood 66/75, dry 43/50, river-only 18/20.
FALLBACK_VV_THR_DB = -16.0
FALLBACK_ONLY_PARAMS = dict(verdict_buffer_px=4, verdict_exclude_seasonal=True, verdict_seasonal_occ=25,
                            min_blob_px=25, min_frac=0.04, min_km2=2.0)
MIN_SIDE_PX = 32              # smaller images hold too little context for the Lee filter and the U-Net
PAKISTAN_BOX = (60.0, 23.0, 78.0, 37.5)       # west, south, east, north: the area the model was trained for
DEFAULT_PARAMS = dict(t_high=0.5, t_low=0.5, seasonal_occ=0, seasonal_as_class=False, verdict_buffer_px=1,
                      verdict_exclude_seasonal=True, verdict_seasonal_occ=50, min_blob_px=10, min_frac=0.005,
                      min_km2=0.5, perm_occ=80)


def otsu(v):
    v = v[np.isfinite(v)]
    if v.size < 100:
        return DEFAULT_VV_THR_DB
    h, e = np.histogram(v, 256)
    c = (e[:-1] + e[1:]) / 2
    w = np.cumsum(h)
    m = np.cumsum(h * c)
    wf = w[-1] - w
    return float(c[np.argmax(w * wf * (m / np.maximum(w, 1) - (m[-1] - m) / np.maximum(wf, 1)) ** 2)])


def normalise(stack, valid, stats, channels="lee"):
    """stack = [VV, VH, VV_lee, VH_lee] dB -> z-scored model input (C,H,W)."""
    clip = stats["clip_db"]
    spec = {"lee": [("VV_lee7_dB", 2, "VV"), ("VH_lee7_dB", 3, "VH"), ("VV_minus_VH_lee7_dB", None, None)],
            "raw": [("VV_dB", 0, "VV"), ("VH_dB", 1, "VH"), ("VV_minus_VH_dB", None, None)]}[channels]
    out = []
    for name, b, cl in spec:
        v = stack[spec[0][1]] - stack[spec[1][1]] if b is None else np.clip(stack[b], *clip[cl])
        z = (v - stats["channels"][name]["mean"]) / stats["channels"][name]["std"]
        out.append(np.clip(np.where(valid, np.nan_to_num(z), 0), -6, 6))
    return np.stack(out).astype("float32")


def sliding_prob(models, x, device, tile=512, overlap=128, tta=True):
    from resqflood.train.core import predict_prob
    C, H, W = x.shape
    step = tile - overlap

    def starts(n):
        if n <= tile:
            return [0]
        s = list(range(0, n - tile + 1, step))
        return s if s[-1] == n - tile else s + [n - tile]
    acc = np.zeros((H, W), "float32")
    wsum = np.zeros((H, W), "float32")
    w1 = np.hanning(tile + 2)[1:-1].astype("float32")
    win = np.maximum(np.outer(w1, w1), 1e-3)
    for r in starts(H):
        for c in starts(W):
            p = predict_prob(models, x[:, r:r + tile, c:c + tile], device, tta=tta)
            ww = win[:p.shape[0], :p.shape[1]]
            acc[r:r + p.shape[0], c:c + p.shape[1]] += p * ww
            wsum[r:r + p.shape[0], c:c + p.shape[1]] += ww
    return acc / np.maximum(wsum, 1e-6)


def synth_vh(vv_lin, stats=None):
    """Single-polarisation input (VV only, e.g. every PNG/JPG): VH approximated with the mean VV/VH ratio of the training data."""
    ratio = stats["channels"]["VV_minus_VH_lee7_dB"]["mean"] if stats else 6.9
    return vv_lin / (10 ** (ratio / 10))


def jrc_masks(occ, sea, valid, params, verdict_zone=False):
    """occ / sea: JRC layers on the grid (255 = no data) or None.
    Returns permanent, seasonal (map class) and - with verdict_zone=True - the 'normally wet' zone used by the verdict."""
    if occ is None:
        z = np.zeros(valid.shape, bool)
        return (z, z.copy(), z.copy()) if verdict_zone else (z, z.copy())
    perm = ((sea == 12) | ((occ != 255) & (occ >= params["perm_occ"]))) & valid
    so = params.get("seasonal_occ", 0)
    seasonal = ((occ != 255) & (occ >= so) & (occ > 0) & ~perm & valid) if so else np.zeros_like(perm)
    if not verdict_zone:
        return perm, seasonal
    vo = params.get("verdict_seasonal_occ", 50)
    zone = ((occ != 255) & (occ >= vo) & (occ > 0) & ~perm & valid) if vo else np.zeros_like(perm)
    return perm, seasonal, zone


def decide(prob, fb, valid, perm, seasonal, params, px_km2, verdict_zone=None, high_ground=None, no_change=None):
    """Shared decision logic (used by the app, predict_scene, test_cases and tune_detector).
    prob: U-Net probability (None -> fallback only). fb: fallback water mask. Returns classes + statistics.
    high_ground: optional mask of pixels too high above the nearest river to hold floodwater (resqflood/hand.py);
    water seen there is ignored. None (the default) leaves the decision unchanged.
    no_change: optional mask of pixels that already looked like water in the dry-season reference image, or did not
    get darker than in it (dry sand, smooth bare soil, radar shadow, ponds). They cannot be new flood: class 5."""
    p = params
    if prob is not None:
        flood = ((prob >= p["t_high"]) | ((prob >= p["t_low"]) & fb)) & valid
        both = flood & fb & (prob >= p["t_low"])
        weak = (((prob >= min(p["t_low"], 0.3)) | fb) & ~flood) & valid
    else:
        flood, both, weak = fb & valid, fb & valid, np.zeros_like(fb)
    n_high = 0
    if high_ground is not None:
        n_high = int((flood & high_ground & ~perm).sum())
        flood, both, weak = flood & ~high_ground, both & ~high_ground, weak & ~high_ground
    unchanged = np.zeros(valid.shape, bool)
    if no_change is not None:
        unchanged = (flood | weak) & no_change & ~perm
        flood, both, weak = flood & ~no_change, both & ~no_change, weak & ~no_change
    classes = np.zeros(valid.shape, "uint8")
    classes[weak & ~perm] = 1
    classes[flood & ~perm] = 2
    if p.get("seasonal_as_class"):
        classes[flood & seasonal] = 4
    classes[unchanged] = 5
    classes[perm & (flood | weak | fb)] = 3
    classes[~valid] = 255
    # ---- verdict: count only flood outside normal water, riverbank buffer and tiny specks
    cnt = flood & ~perm & valid
    if p.get("verdict_buffer_px", 0) and perm.any():
        cnt &= ~ndimage.binary_dilation(perm, iterations=int(p["verdict_buffer_px"]))
    vz = seasonal if verdict_zone is None else verdict_zone
    if p.get("verdict_exclude_seasonal", False) and vz.any():
        cnt &= ~vz
    if p.get("min_blob_px", 0) and cnt.any():
        lab, n = ndimage.label(cnt)
        sizes = ndimage.sum(cnt, lab, range(1, n + 1))
        keep = np.zeros(n + 1, bool)
        keep[1:] = sizes >= p["min_blob_px"]
        cnt = keep[lab]
    # flood inside the river's normal monsoon corridor (not counted by the verdict, used for "RIVER IN HIGH FLOOD")
    zone_cnt = flood & ~perm & valid & vz if vz.any() else np.zeros(valid.shape, bool)
    if p.get("min_blob_px", 0) and zone_cnt.any():
        lab, n = ndimage.label(zone_cnt)
        sizes = ndimage.sum(zone_cnt, lab, range(1, n + 1))
        keep = np.zeros(n + 1, bool)
        keep[1:] = sizes >= p["min_blob_px"]
        zone_cnt = keep[lab]
    nvalid = max(int(valid.sum()), 1)
    n_flood = int((classes == 2).sum())
    n_cnt = int(cnt.sum())
    frac = n_cnt / nvalid
    verdict = (frac >= p["min_frac"]) or (n_cnt * px_km2 >= p["min_km2"])
    return dict(classes=classes, flood=flood & ~perm, verdict_mask=cnt, verdict=bool(verdict),
                stats=dict(flood_px=n_flood, both_px=int((both & ~perm).sum()), verdict_px=n_cnt,
                           zone_flood_px=int(zone_cnt.sum()),
                           seasonal_flood_px=int((flood & seasonal & ~perm).sum()), nvalid=nvalid,
                           possible_px=int((classes == 1).sum()), perm_px=int((classes == 3).sum()),
                           seasonal_px=int((classes == 4).sum()), high_ground_px=n_high,
                           unchanged_px=int((classes == 5).sum())))


SMALL_FLOOD_KM2 = 5.0          # counted flood below this (and below 2 x min_frac): "SMALL FLOOD - CHECK"
RIVER_FLOOD_KM2 = 5.0          # flood inside the river corridor at least this (and min_frac): "RIVER IN HIGH FLOOD"


def verdict_level(verdict, cnt_km2, cnt_frac, zone_km2, zone_frac, params):
    """Four-level answer for people. The yes/no verdict (and every test built on it) is unchanged:
      FLOOD DETECTED        clear flood outside the river's normal area
      SMALL FLOOD - CHECK   flood just above the limit: could be a small flood or standing water (irrigation, ponds)
      RIVER IN HIGH FLOOD   no flood outside the corridor, but the river has spread widely inside its monsoon corridor
      NO FLOOD DETECTED     nothing of note."""
    if verdict:
        if cnt_km2 < SMALL_FLOOD_KM2 and cnt_frac < 2 * params["min_frac"]:
            return "SMALL FLOOD - CHECK", (
                f"{cnt_km2:.1f} km² of new water, just above the limit. It may be a small flood or standing water in "
                "fields or ponds: check the optical picture or a report from the ground.")
        return "FLOOD DETECTED", f"{cnt_km2:.1f} km² of flood outside the river's normal area."
    if zone_km2 >= RIVER_FLOOD_KM2 and zone_frac >= params["min_frac"]:
        return "RIVER IN HIGH FLOOD", (
            f"{zone_km2:.1f} km² of water inside the river's normal monsoon corridor (water there in 25 % or more of "
            "years). The river is spread over its flood plain; villages on the plain may be cut off.")
    return "NO FLOOD DETECTED", "No flood outside permanent water and the river's normal area."


class FloodDetector:
    def __init__(self, ckpts=(), norm_stats=None, unet_threshold=0.5, vv_threshold_db=None, jrc_dir=None,
                 tta=True, params=None, download_jrc=True, dem_dir=None):
        self.models, self.cfg, self.device, self.error = [], None, None, None
        self.stats = json.load(open(norm_stats)) if norm_stats and Path(norm_stats).exists() else None
        self.vv_threshold_db, self.jrc_dir, self.tta, self.download_jrc = vv_threshold_db, jrc_dir, tta, download_jrc
        from resqflood.hand import DEFAULT_DEM_DIR      # terrain heights; used only when params["hand_max_m"] is set
        self.dem_dir = dem_dir or os.environ.get("RESQ_DEM") or (str(DEFAULT_DEM_DIR) if DEFAULT_DEM_DIR.exists() else None)
        self.params = dict(DEFAULT_PARAMS, t_high=unet_threshold, t_low=unet_threshold)
        if params:
            self.params.update(params)
        # separate settings for single-polarisation input (VV only / PNG / JPG), tuned on validation by tune_detector
        self.params_vv_only, self.vv_threshold_db_vv_only = None, None
        self.models_vv, self.vv_ckpts = [], []         # optional U-Net trained on VV-only input (scripts/train_unet.py --single-pol)
        self.unet_threshold = self.params["t_high"]
        if ckpts and self.stats:
            try:
                import torch
                from resqflood.train.core import build_unet
                self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
                for p in ckpts:
                    ck = torch.load(p, map_location=self.device, weights_only=False)
                    self.cfg = ck["config"]
                    m, _ = build_unet(self.cfg["encoder"], self.cfg["in_channels"], "none", self.cfg.get("attention", "scse"))
                    m.load_state_dict(ck["model"])
                    self.models.append(m.to(self.device).eval())
            except Exception as e:      # model unusable -> fallback-only mode
                self.models, self.error = [], f"{type(e).__name__}: {e}"
        elif ckpts and not self.stats:
            self.error = "norm_stats.json not found"

    def load_vv_models(self, ckpts):
        """Load the single-polarisation U-Net(s); used only for VV-only / PNG / JPG input."""
        import torch
        from resqflood.train.core import build_unet
        if self.device is None:
            self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        try:
            for p in ckpts:
                ck = torch.load(p, map_location=self.device, weights_only=False)
                c = ck["config"]
                m, _ = build_unet(c["encoder"], c["in_channels"], "none", c.get("attention", "scse"))
                m.load_state_dict(ck["model"])
                self.models_vv.append(m.to(self.device).eval())
            self.vv_ckpts = [str(p) for p in ckpts]
        except Exception as e:
            self.models_vv = []
            self.error = f"single-polarisation model not loaded ({type(e).__name__}: {e})"

    @classmethod
    def from_model_file(cls, path, jrc_dir=None, **kw):
        """A model folder (best.pt + eval/metrics.json [+ detector.json]) or a best_model.json (M2)."""
        p = Path(path)
        if p.is_dir():
            mj = p / "eval" / "metrics.json"
            m = json.load(open(mj)) if mj.exists() else {}
            spec = dict(checkpoints=[str(p / "best.pt")], unet_threshold=m.get("threshold", 0.5),
                        vv_threshold_db=m.get("vv_threshold_db"))
            dj = p / "detector.json"
        else:
            spec = json.load(open(p))
            base = p.parent
            spec["checkpoints"] = [c if os.path.isabs(c) else str((base / c).resolve()) for c in spec["checkpoints"]]
            dj = p.parent / "detector.json"
        params, d = None, {}
        if dj.exists():
            d = json.load(open(dj))
            params = d["params"]
            spec["vv_threshold_db"] = d.get("vv_threshold_db", spec.get("vv_threshold_db"))
        ns = kw.pop("norm_stats", None) or spec.get("norm_stats")
        det = cls(spec["checkpoints"], ns, spec.get("unet_threshold", 0.5), spec.get("vv_threshold_db"),
                  jrc_dir or spec.get("jrc_dir"), params=params, **kw)
        vv_ck = [c if os.path.isabs(c) else str((dj.parent / c).resolve()) for c in d.get("checkpoints_vv_only", [])]
        if vv_ck and det.models and all(Path(c).exists() for c in vv_ck):
            det.load_vv_models(vv_ck)
        if d.get("params_vv_only"):
            det.params_vv_only = dict(DEFAULT_PARAMS, **d["params_vv_only"])
            det.vv_threshold_db_vv_only = d.get("vv_threshold_db_vv_only", det.vv_threshold_db)
        return det

    @property
    def mode(self):
        if not self.models:
            return "fallback only (radar threshold)"
        return "U-Net + fallback (fused)" + (" · single-pol U-Net for VV-only/PNG" if self.models_vv else "")

    # ------------------------------------------------------------------ pieces (also used by tune_detector)
    def unet_prob(self, stack, valid, single_pol=False):
        # run the model only on the bounding box of the valid pixels: a large empty (no-data) block would otherwise
        # be seen as "average land" and lower the probabilities in the rest of the image
        prob = np.zeros(valid.shape, "float32")
        rows, cols = np.flatnonzero(valid.any(1)), np.flatnonzero(valid.any(0))
        if rows.size == 0:
            return prob
        r0, r1, c0, c1 = rows[0], rows[-1] + 1, cols[0], cols[-1] + 1
        x = normalise(stack[:, r0:r1, c0:c1], valid[r0:r1, c0:c1], self.stats, self.cfg["channels"])
        models = self.models_vv if (single_pol and self.models_vv) else self.models
        prob[r0:r1, c0:c1] = sliding_prob(models, x, self.device, tta=self.tta)
        return prob

    def jrc_layers(self, transform, crs, shape, notes):
        from rasterio.transform import array_bounds
        from rasterio.warp import transform_bounds
        from resqflood.jrc import ensure_tiles
        H, W = shape
        b = array_bounds(H, W, transform)
        bb = transform_bounds(crs, "EPSG:4326", *b) if str(crs).upper() != "EPSG:4326" else b
        tiles = ensure_tiles(bb, self.jrc_dir, download=self.download_jrc, log=lambda m: notes.append(m))
        if tiles["missing"]:
            notes.append("JRC tiles unavailable: " + ", ".join(tiles["missing"]))
        if tiles["occurrence"] and tiles["seasonality"]:
            return td.JRC(tiles["occurrence"], tiles["seasonality"]).layers(transform, crs, shape)
        return None, None

    def high_ground(self, transform, crs, shape, params, notes):
        """Pixels more than params['hand_max_m'] metres above the nearest river/lake, or None if not available."""
        hmax = params.get("hand_max_m")
        if not hmax or transform is None or crs is None or not self.jrc_dir or not self.dem_dir:
            return None, None
        from rasterio.transform import array_bounds
        from rasterio.warp import transform_bounds
        from resqflood.hand import MARGIN_DEG, hand_on_grid
        from resqflood.jrc import ensure_tiles
        b = array_bounds(*shape, transform)
        w, s, e, n = transform_bounds(crs, "EPSG:4326", *b) if str(crs).upper() != "EPSG:4326" else b
        bb = (w - MARGIN_DEG, s - MARGIN_DEG, e + MARGIN_DEG, n + MARGIN_DEG)
        tiles = ensure_tiles(bb, self.jrc_dir, download=self.download_jrc, log=lambda m: None)
        if not (tiles["occurrence"] and tiles["seasonality"]):
            notes.append("Terrain check not applied: no JRC water map for this place.")
            return None, None
        hand = hand_on_grid(self.dem_dir, td.JRC(tiles["occurrence"], tiles["seasonality"]), transform, crs, shape,
                            drain_occ=params.get("hand_drain_occ", 25), notes=notes)
        if hand is None:
            return None, None
        return np.nan_to_num(hand, nan=-1e9) > hmax, hand

    # ------------------------------------------------------------------ main entry
    def detect(self, vv_lin, vh_lin=None, transform=None, crs=None, pixel_m=20.0, ref_vv_lin=None, ref_vh_lin=None,
               _water_only=False):
        """vv_lin / vh_lin: linear backscatter on one grid (NaN = no data). vh may be None (single polarisation).
        ref_vv_lin / ref_vh_lin: optional PRE-FLOOD image on the same grid; its water is treated as permanent."""
        notes = []
        params, vv_thr = self.params, self.vv_threshold_db
        single_pol = vh_lin is None
        if single_pol:
            vh_lin = synth_vh(vv_lin, self.stats)
            if self.params_vv_only and self.models:
                params, vv_thr = self.params_vv_only, self.vv_threshold_db_vv_only
                notes.append("Only one polarisation (VV, or a greyscale PNG/JPG): VH approximated; "
                             + ("the single-polarisation U-Net and " if self.models_vv else "")
                             + "detector settings tuned for single-polarisation input are used.")
            else:
                notes.append("Only one polarisation (VV) available: VH approximated, U-Net reliability is reduced.")
        from resqflood.sar_io import InputError
        if min(vv_lin.shape) < MIN_SIDE_PX:
            raise InputError(f"the image is too small to analyse ({vv_lin.shape[1]} x {vv_lin.shape[0]} pixels). At least "
                             f"{MIN_SIDE_PX} x {MIN_SIDE_PX} pixels of about 20 m (640 m on the ground) are needed.")
        stack, valid = td.sar_stack(vv_lin.astype("float32"), vh_lin.astype("float32"), enl=4.4)
        if valid.sum() < 100:
            raise InputError("the image contains no valid radar pixels")
        vv_lee = stack[2]
        # No tuned threshold (no model folder at all): Otsu alone would split dry land into two halves and call the
        # darker half water, so it may only make the threshold stricter than the default, never looser.
        thr_db = vv_thr if vv_thr is not None else min(otsu(vv_lee[valid]), DEFAULT_VV_THR_DB)
        prob = None
        if self.models:
            try:
                prob = self.unet_prob(stack, valid, single_pol=single_pol)
            except Exception as e:
                self.error = f"{type(e).__name__}: {e}"
                notes.append(f"U-Net failed ({self.error}); fallback used alone.")
        if prob is None:        # fallback-only: stricter, validation-tuned settings (see FALLBACK_ONLY_PARAMS)
            params = dict(params, **FALLBACK_ONLY_PARAMS)
            thr_db = min(thr_db, FALLBACK_VV_THR_DB)
        fb = (vv_lee < thr_db) & valid
        if _water_only:
            p = params
            return (((prob >= p["t_high"]) | ((prob >= p["t_low"]) & fb)) & valid) if prob is not None else fb
        perm_sources = []
        occ = sea = None
        if transform is not None and crs is not None and self.jrc_dir:
            occ, sea = self.jrc_layers(transform, crs, valid.shape, notes)
            if occ is not None:
                perm_sources.append("JRC Global Surface Water")
        if transform is not None and crs is not None and str(crs).upper().endswith("4326"):
            lon = transform.c + transform.a * valid.shape[1] / 2
            lat = transform.f + transform.e * valid.shape[0] / 2
            w_, s_, e_, n_ = PAKISTAN_BOX
            if not (w_ <= lon <= e_ and s_ <= lat <= n_):
                notes.append(f"WARNING: this location (lat {lat:.3f}, lon {lon:.3f}) is outside Pakistan. The model was "
                             "trained on Pakistan floods, so check the coordinates and treat the result with care.")
        perm, seasonal, vzone = jrc_masks(occ, sea, valid, params, verdict_zone=True)
        no_change = None
        min_drop = params.get("change_min_drop_db")
        if ref_vv_lin is not None:
            same = ref_vv_lin.shape == valid.shape
            common = float((np.isfinite(ref_vv_lin) & valid).sum()) / max(int(valid.sum()), 1) if same else 0.0
            if not same:
                notes.append("WARNING: the pre-flood image has a different size from the flood image; it was ignored.")
            elif common < 0.2:
                notes.append(f"WARNING: the pre-flood image does not overlap the flood image (only {100 * common:.0f}% in "
                             "common); it was ignored.")
            else:
                try:
                    pre = self.detect(ref_vv_lin, ref_vh_lin, None, None, pixel_m, _water_only=True)
                    if min_drop is None:             # original rule: water in the reference counts as permanent
                        perm = perm | (pre & valid)
                    else:
                        # change rule (as Copernicus GFM / TU Wien): flood must be NEW water, i.e. clearly darker than
                        # the dry-season image. Water-looking ground that was already dark is not flood.
                        rvh = ref_vh_lin if ref_vh_lin is not None else synth_vh(ref_vv_lin, self.stats)
                        rstack, rvalid = td.sar_stack(ref_vv_lin.astype("float32"), rvh.astype("float32"), enl=4.4)
                        drop = rstack[2] - vv_lee
                        no_change = valid & rvalid & ((pre & valid) | (drop < float(min_drop)))
                        notes.append(f"Change check with the dry-season image: flood must be new water, at least "
                                     f"{float(min_drop):g} dB darker than in the dry season.")
                    perm_sources.append("pre-flood reference image")
                    if common < 0.9:
                        notes.append(f"The pre-flood image covers {100 * common:.0f}% of the flood image; the rest is "
                                     "judged without it.")
                except InputError as e:
                    notes.append(f"WARNING: the pre-flood image could not be used ({e}); it was ignored.")
        if not perm_sources:
            notes.append("Permanent water NOT removed: give the image a location (GeoTIFF, world file or corner "
                         "coordinates) or a pre-flood reference image. All water is treated as possible flood.")
        if transform is not None and crs is not None and str(crs).upper().endswith("4326"):
            lat = transform.f + transform.e * valid.shape[0] / 2
            px_km2 = abs(transform.a * transform.e) * (111.32 ** 2) * np.cos(np.deg2rad(lat))
        else:
            px_km2 = (pixel_m / 1000) ** 2
        high, _hand = self.high_ground(transform, crs, valid.shape, params, notes)
        d = decide(prob, fb, valid, perm, seasonal, params, px_km2, verdict_zone=vzone, high_ground=high,
                   no_change=no_change)
        if no_change is not None and d["stats"]["unchanged_px"]:
            notes.append(f"{d['stats']['unchanged_px'] * px_km2:.2f} km² looked like water but was already as dark in the "
                         "dry-season image (pond, dry sand or smooth bare soil, or radar shadow): not counted as flood.")
        if high is not None and d["stats"]["high_ground_px"]:
            notes.append(f"Terrain check: {d['stats']['high_ground_px'] * px_km2:.2f} km² of water-looking ground ignored "
                         f"because it lies more than {params['hand_max_m']} m above the nearest river or lake.")
        st = d["stats"]
        nv = st["nvalid"]
        if prob is None:
            notes.append("Fallback-only result: confirm with a second source before acting on it.")
        flood_px = int(d["flood"].sum())
        level, reason = verdict_level(d["verdict"], st["verdict_px"] * px_km2, st["verdict_px"] / nv,
                                      st["zone_flood_px"] * px_km2, st["zone_flood_px"] / nv, params)
        return dict(
            verdict="FLOOD DETECTED" if d["verdict"] else "NO FLOOD DETECTED",
            verdict_level=level, verdict_reason=reason,
            river_corridor_flood_km2=round(st["zone_flood_px"] * px_km2, 2),
            mode=(("U-Net (single-polarisation model) + fallback (fused)" if single_pol and self.models_vv
                   else "U-Net + fallback (fused)") if prob is not None else "fallback only (radar threshold)"),
            flood_pct=round(100 * flood_px / nv, 2), flood_km2=round(flood_px * px_km2, 2),
            confirmed_by_both_pct=round(100 * st["both_px"] / nv, 2),
            flood_in_seasonal_zone_km2=round(st["seasonal_flood_px"] * px_km2, 2),
            verdict_flood_km2=round(st["verdict_px"] * px_km2, 2),
            possible_flood_pct=round(100 * st["possible_px"] / nv, 2),
            high_ground_removed_km2=round(st.get("high_ground_px", 0) * px_km2, 2),
            unchanged_km2=round(st.get("unchanged_px", 0) * px_km2, 2),
            permanent_water_km2=round(st["perm_px"] * px_km2, 2), seasonal_water_km2=round(st["seasonal_px"] * px_km2, 2),
            permanent_water_source=" + ".join(perm_sources) if perm_sources else "not removed",
            valid_pct=round(100 * valid.mean(), 1), vv_threshold_db=round(float(thr_db), 2),
            unet_thresholds=dict(t_high=params["t_high"], t_low=params["t_low"]) if prob is not None else None,
            polarisation="VV only (single)" if single_pol else "VV + VH (dual)",
            notes=notes, classes=d["classes"], prob=prob, fallback=fb, vv_lee_db=vv_lee, valid=valid,
            # backwards-compatible names
            confirmed_flood_pct=round(100 * flood_px / nv, 2), confirmed_flood_km2=round(flood_px * px_km2, 2))
