"""In-memory chip datasets, augmentation and sampling for U-Net training.

All chips of a split are read once (float16, ~2 MB per chip for 3 channels), so the GPU is never
waiting on disk and num_workers can stay 0 on Windows.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import os
import time
from pathlib import Path

import numpy as np
import rasterio
import torch
from torch.utils.data import Dataset

from resqflood.sar.dataset import CHANNELS, load_chip, pre_path_for

IGNORE = 255


def read_manifest(root):
    """02_splits/manifest.csv, or another manifest in 02_splits named by the RESQ_MANIFEST setting (e.g. manifest_v2.csv)."""
    return list(csv.DictReader(open(Path(root) / "02_splits" / os.environ.get("RESQ_MANIFEST", "manifest.csv"))))


def select_rows(rows, split, include_aux=False, train_qc=True, include_dry=False):
    keep = {split}
    if include_aux and split == "train":
        keep.add("train_aux_s1f_weak")
    if include_dry and split in ("train", "val"):
        keep.add(split + "_dry")
    out = []
    for r in rows:
        if r["split"] not in keep:
            continue
        if r["split"].startswith("train") and train_qc and r["use_for_training"] != "True":
            continue
        out.append(r)
    return out


class ChipCache:
    """Loads x (C,H,W float16, z-scored), water/flood labels and the permanent-water band for a list of chips."""

    def __init__(self, root, rows, channels="lee", s1f_scale=0.5, verbose=True, use_disk_cache=True):
        self.root = Path(root)
        self.stats = json.load(open(self.root / "02_splits" / "norm_stats.json"))
        self.rows, self.channels = rows, channels
        self.x, self.water, self.flood, self.perm = [], [], [], []
        t = time.time()
        key = hashlib.md5((channels + str(s1f_scale) + "|".join(r["chip_id"] for r in rows)).encode()).hexdigest()[:12]
        cache_f = self.root / "cache" / f"chips_{channels}_{key}.npz"
        if use_disk_cache and cache_f.exists():
            z = np.load(cache_f, allow_pickle=True)
            self.x, self.water, self.flood, self.perm = (list(z[k]) for k in ("x", "water", "flood", "perm"))
            if verbose:
                print(f"  loaded {len(rows)} chips from cache {cache_f.name} ({time.time() - t:.0f}s)", flush=True)
            return
        c = self.root / "01_chips"
        for i, r in enumerate(rows):
            x, _ = load_chip(c / r["sar_file"], None, channels, self.stats,
                             pre_path=pre_path_for(self.root, r) if channels == "lee_bt" else None)
            with rasterio.open(c / r["label_file"]) as s:
                lab = s.read()                       # water, flood, permanent, valid
            nod = np.all(x == 0, axis=0)
            w, f, p = lab[0].copy(), lab[1].copy(), lab[2].copy()
            w[nod] = IGNORE
            f[nod] = IGNORE
            if r["dataset"].startswith("sen1floods11") and s1f_scale != 1:
                # Sen1Floods11 is 10 m; the model is trained on ~20 m pixels -> resample to the same scale
                x, w, f, p = _rescale(x, w, f, p, s1f_scale)
            self.x.append(np.clip(x, -6, 6).astype("float16"))
            self.water.append(w)
            self.flood.append(f)
            self.perm.append(p)
            if verbose and (i + 1) % 100 == 0:
                print(f"  loaded {i + 1}/{len(rows)} chips ({time.time() - t:.0f}s)", flush=True)
        if verbose:
            print(f"  loaded {len(rows)} chips in {time.time() - t:.0f}s", flush=True)
        if use_disk_cache:
            try:
                cache_f.parent.mkdir(exist_ok=True)
                def obj(L):
                    if len({a.shape for a in L}) == 1:
                        return np.stack(L)
                    arr = np.empty(len(L), dtype=object)      # chips of different sizes (e.g. Sen1Floods11 256 px)
                    for i_, a_ in enumerate(L):
                        arr[i_] = a_
                    return arr
                np.savez(cache_f, x=obj(self.x), water=obj(self.water), flood=obj(self.flood), perm=obj(self.perm))
            except Exception as e:
                print("[warn] could not write chip cache:", e)

    def target(self, i, name):
        return self.water[i] if name == "water" else self.flood[i]


def to_single_pol(cache):
    """Turn every chip into what the detector sees for a VV-only input (single-polarisation GeoTIFF, PNG, JPG):
    VH = VV - mean(VV-VH) dB, so the VV-VH band is constant. Used to train the single-polarisation model."""
    if cache.channels != "lee":
        raise SystemExit("--single-pol needs --channels lee")
    st, clip = cache.stats["channels"], cache.stats["clip_db"]
    m = st["VV_minus_VH_lee7_dB"]["mean"]
    s0, s1, s2 = st["VV_lee7_dB"], st["VH_lee7_dB"], st["VV_minus_VH_lee7_dB"]
    for i, x in enumerate(cache.x):
        x = x.astype("float32")
        nod = np.all(x == 0, axis=0)
        vv = x[0] * s0["std"] + s0["mean"]
        vh = np.clip(vv - m, *clip["VH"])
        z1 = (vh - s1["mean"]) / s1["std"]
        z2 = np.full_like(vv, (m - s2["mean"]) / s2["std"])
        out = np.stack([x[0], z1, z2])
        out[:, nod] = 0
        cache.x[i] = np.clip(out, -6, 6).astype("float16")
    return cache


def _rescale(x, w, f, p, s):
    k = int(round(1 / s))
    C, H, W = x.shape
    x2 = x[:, :H // k * k, :W // k * k].reshape(C, H // k, k, W // k, k).mean((2, 4))

    def lab(a):
        return a[: H // k * k: k, : W // k * k: k].copy()
    return x2.astype("float32"), lab(w), lab(f), lab(p)


class TrainChips(Dataset):
    """Random crops with flips/rot90, calibration jitter and water-biased crop centres."""

    def __init__(self, cache: ChipCache, target="water", crop=384, epoch_mult=2, water_bias=0.5,
                 gain_db=1.0, noise=0.03, seed=42, scale=(0.75, 1.33), balance=False, ramp_db=0.0):
        """balance: every dataset (2022 TU Wien, each GFM year, dry season, Sen1Floods11) gets the same total sampling
        weight, so the largest source does not dominate. ramp_db: random smooth brightness ramp of up to +-ramp_db dB
        across the crop (radar brightness changes across a swath with incidence angle)."""
        self.c, self.target, self.crop = cache, target, crop
        self.scale = scale
        self.n = len(cache.rows) * epoch_mult
        self.water_bias, self.gain_db, self.noise, self.ramp_db = water_bias, gain_db, noise, ramp_db
        self.rng = np.random.default_rng(seed)
        st = cache.stats["channels"]
        names = CHANNELS[cache.channels]
        # a calibration offset of d dB shifts VV and VH bands equally (ratio bands unchanged)
        self.gain_vec = np.array([(1.0 / st[n.replace("PRE_", "")]["std"]) if ("minus" not in n) else 0.0 for n in names], "float32")
        flood_frac = np.array([float(r["water_frac"] if target == "water" else r["flood_frac"]) for r in cache.rows])
        w = np.where(flood_frac > 0.01, 2.0, 1.0)
        if balance:
            groups = np.array([r["dataset"] for r in cache.rows])
            for g in np.unique(groups):
                m = groups == g
                w[m] = w[m] / w[m].sum()
        self.chip_p = w / w.sum()

    def __len__(self):
        return self.n

    def __getitem__(self, _):
        rng = self.rng
        i = rng.choice(len(self.chip_p), p=self.chip_p)
        x = self.c.x[i]
        y = self.c.target(i, self.target)
        H, W = y.shape
        out_cs = min(self.crop, H, W)
        # scale augmentation: crop a larger/smaller window and resize to out_cs (robust to 10-30 m pixels)
        sc = rng.uniform(*self.scale) if self.scale and self.scale[1] > self.scale[0] else 1.0
        cs = int(np.clip(round(out_cs / sc), 64, min(H, W)))
        if rng.random() < self.water_bias and (y == 1).any():
            ys, xs = np.nonzero(y == 1)
            j = rng.integers(len(ys))
            r0 = int(np.clip(ys[j] - cs // 2 + rng.integers(-cs // 4, cs // 4 + 1), 0, H - cs))
            c0 = int(np.clip(xs[j] - cs // 2 + rng.integers(-cs // 4, cs // 4 + 1), 0, W - cs))
        else:
            r0, c0 = int(rng.integers(0, H - cs + 1)), int(rng.integers(0, W - cs + 1))
        xc = x[:, r0:r0 + cs, c0:c0 + cs].astype("float32")
        yc = y[r0:r0 + cs, c0:c0 + cs]
        k = int(rng.integers(4))
        xc, yc = np.rot90(xc, k, (1, 2)), np.rot90(yc, k)
        if rng.random() < 0.5:
            xc, yc = xc[:, :, ::-1], yc[:, ::-1]
        if self.gain_db > 0:
            valid = np.any(xc != 0, axis=0)
            xc = xc + (rng.uniform(-self.gain_db, self.gain_db) * self.gain_vec)[:, None, None] * valid
        if self.ramp_db > 0:
            valid = np.any(xc != 0, axis=0)
            ang = rng.uniform(0, 2 * np.pi)
            yy, xx = np.mgrid[0:cs, 0:cs].astype("float32") / max(cs - 1, 1) - 0.5
            ramp = rng.uniform(-self.ramp_db, self.ramp_db) * (np.cos(ang) * xx + np.sin(ang) * yy) * 2
            xc = xc + ramp[None] * self.gain_vec[:, None, None] * valid
        if self.noise > 0:
            xc = xc + rng.normal(0, self.noise, xc.shape).astype("float32")
        xt = torch.from_numpy(np.ascontiguousarray(xc, dtype="float32"))
        yt = torch.from_numpy(np.ascontiguousarray(yc).astype("int64"))
        if cs != out_cs:
            xt = torch.nn.functional.interpolate(xt[None], size=(out_cs, out_cs), mode="bilinear", align_corners=False)[0]
            yt = torch.nn.functional.interpolate(yt[None, None].float(), size=(out_cs, out_cs), mode="nearest")[0, 0].long()
        if out_cs < self.crop:      # smaller chips (e.g. Sen1Floods11 at 20 m = 256 px): pad, padding is ignored by the loss
            pad = self.crop - out_cs
            xt = torch.nn.functional.pad(xt, (0, pad, 0, pad), value=0.0)
            yt = torch.nn.functional.pad(yt, (0, pad, 0, pad), value=IGNORE)
        return xt, yt


def worker_init(_):
    info = torch.utils.data.get_worker_info()
    info.dataset.rng = np.random.default_rng(info.seed % (2 ** 32))


def pad_to(x, mult=32):
    """Pad a (B,C,H,W) tensor so H and W are multiples of `mult` (U-Net needs /32)."""
    H, W = x.shape[-2:]
    ph, pw = (math.ceil(H / mult) * mult - H), (math.ceil(W / mult) * mult - W)
    if ph or pw:
        x = torch.nn.functional.pad(x, (0, pw, 0, ph))
    return x, H, W
