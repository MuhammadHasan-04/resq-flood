"""Ground-height check: height above the nearest river or lake (an approximation of HAND).

Floodwater collects in low ground next to rivers; it does not stand on hills. Radar, however, can show dry
ground as dark as water (sand, rock, radar shadow behind hills). This module gives every pixel its height in
metres above the nearest mapped water, so the detector can ignore "water" that sits high above any river.

How it is computed (no extra software needed)
  1. Terrain heights from Copernicus DEM GLO-30 tiles (1 x 1 degree, Copernicus_DSM_COG_10_N26_00_E067_00_DEM.tif),
     averaged onto a ~55 m working grid that extends MARGIN_DEG beyond the image, so a river just outside the
     image still counts.
  2. Drainage = water in JRC Global Surface Water (occurrence >= drain_occ % or water all 12 months).
  3. For each pixel: its height minus the height of the nearest drainage pixel.
This is an approximation of HAND (Height Above Nearest Drainage, Renno et al. 2008; Tupas et al. 2023): proper HAND
follows the flow path downhill to a stream, this version uses the straight-line nearest mapped water. On the flat
Indus plain the difference is small. GLO-30 is a surface model (it includes buildings and trees), and its height
error is a few metres, so only large heights are used.
Returns NaN where heights are unknown; the detector then leaves those pixels unchanged.
"""
from __future__ import annotations

import glob
import math
import os
from pathlib import Path

import numpy as np
from scipy import ndimage

STEP_DEG = 0.0005             # working grid, about 55 m
MARGIN_DEG = 0.15             # about 15 km around the image
DEFAULT_DEM_DIR = Path(__file__).resolve().parents[2] / "outputs" / "DADU_DATA" / "05_DEM_Copernicus_GLO30"


def tile_name(lat: int, lon: int) -> str:
    return (f"Copernicus_DSM_COG_10_{'N' if lat >= 0 else 'S'}{abs(lat):02d}_00_"
            f"{'E' if lon >= 0 else 'W'}{abs(lon):03d}_00_DEM.tif")


def find_tiles(dem_dir, west, south, east, north):
    found, missing = [], []
    for lat in range(math.floor(south), math.ceil(north)):
        for lon in range(math.floor(west), math.ceil(east)):
            name = tile_name(lat, lon)
            hits = glob.glob(os.path.join(str(dem_dir), "**", name), recursive=True)
            (found if hits else missing).append(hits[0] if hits else name)
    return found, missing


def hand_on_grid(dem_dir, jrc, transform, crs, shape, drain_occ=25, notes=None):
    """Height (m) above the nearest mapped water on the image grid, NaN where unknown; None if no terrain data.
    jrc: a resqflood.sar.training_data.JRC object whose tiles cover the image plus MARGIN_DEG."""
    import rasterio
    from rasterio.transform import array_bounds, from_origin
    from rasterio.warp import Resampling, reproject, transform_bounds
    notes = notes if notes is not None else []
    H, W = shape
    b = array_bounds(H, W, transform)
    w, s, e, n = transform_bounds(crs, "EPSG:4326", *b) if str(crs).upper() != "EPSG:4326" else b
    w, s, e, n = w - MARGIN_DEG, s - MARGIN_DEG, e + MARGIN_DEG, n + MARGIN_DEG
    tiles, missing = find_tiles(dem_dir, w, s, e, n) if dem_dir else ([], ["no terrain folder"])
    if not tiles:
        notes.append("Terrain check not applied: no elevation data for this place.")
        return None
    Wd, Hd = int(math.ceil((e - w) / STEP_DEG)), int(math.ceil((n - s) / STEP_DEG))
    Tw = from_origin(w, n, STEP_DEG, STEP_DEG)
    dem = np.full((Hd, Wd), np.nan, "float32")
    for t in tiles:
        with rasterio.open(t) as src:
            tmp = np.full((Hd, Wd), np.nan, "float32")
            reproject(rasterio.band(src, 1), tmp, dst_transform=Tw, dst_crs="EPSG:4326", resampling=Resampling.average,
                      src_nodata=src.nodata, dst_nodata=np.nan)
        dem = np.where(np.isnan(dem), tmp, dem)
    occ, sea = jrc.layers(Tw, "EPSG:4326", (Hd, Wd))
    drain = (((occ != 255) & (occ >= drain_occ)) | (sea == 12)) & np.isfinite(dem)
    if drain.sum() < 5:
        notes.append("Terrain check not applied: no mapped river or lake within about 15 km.")
        return None
    _, (ii, jj) = ndimage.distance_transform_edt(~drain, return_indices=True)
    hand = (dem - dem[ii, jj]).astype("float32")
    out = np.full((H, W), np.nan, "float32")
    reproject(hand, out, src_transform=Tw, src_crs="EPSG:4326", dst_transform=transform, dst_crs=crs,
              resampling=Resampling.bilinear, src_nodata=np.nan, dst_nodata=np.nan)
    if missing:
        notes.append(f"Terrain data covers only part of the area (missing tiles: {', '.join(missing[:4])}).")
    return out
