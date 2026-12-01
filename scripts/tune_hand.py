"""Choose the ground-height limit of the terrain check (resqflood/hand.py) on VALIDATION data, then report test data.

  python scripts/tune_hand.py --model runs/M2/best_model.json

For every validation / test / external chip and every April pre-flood chip the model runs once (8-view TTA) and the
height above the nearest river is computed once. Then the detector decision is repeated for each candidate limit
(water higher than X m above the nearest river is ignored). The limit is chosen on validation only:
  * the validation flood IoU may not drop by more than 0.002, and
  * the flood / no-flood accuracy on all validation chips (flood season + dry season + April rivers) may not drop;
  * among those, the best accuracy wins, then the best IoU, then the LARGEST limit (the gentlest rule);
  * if no limit beats "off" on validation, the check stays off.
Writes <out>/HAND_REPORT.md and <out>/hand_choice.json. The model and its detector.json are not changed.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import rasterio

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from resqflood.detect import FloodDetector, decide  # noqa: E402
from resqflood.sar import training_data as td  # noqa: E402
from resqflood.train.core import Confusion  # noqa: E402
from resqflood.train.data import read_manifest  # noqa: E402
from test_cases import load_chip  # noqa: E402
from tune_detector import chip_scores, masks_for, river_only, truth_flood  # noqa: E402

GRID = [None, 100, 50, 30, 20, 15, 10, 7, 5, 3]
SETS = {"val": "Validation, flood season", "val_dry": "Validation, dry season", "pre_val": "Validation, April rivers",
        "test": "TEST, flood season (held-out regions)", "test_dry": "TEST, dry season",
        "pre_test": "TEST, April rivers/lakes", "test_external_s1f_hand": "External, Sen1Floods11 2017"}


def collect(det, data, pre_dir, cache_f):
    if cache_f.exists():
        return np.load(cache_f, allow_pickle=True)["chips"].tolist()
    items = [(r["split"], r) for r in read_manifest(data)
             if r["split"] in ("val", "val_dry", "test", "test_dry", "test_external_s1f_hand")]
    meta = {m[0]: m for m in json.load(open(Path(pre_dir) / "pre_flood_meta.json"))}
    for f in sorted(Path(pre_dir).glob("PRE_*.tif")):
        m = meta.get(f.stem.split("_")[1])
        items.append(("pre_val" if m and m[1] == "val" else "pre_test", f))
    chips, t0 = [], time.time()
    for i, (split, r) in enumerate(items):
        if split.startswith("pre_"):
            with rasterio.open(r) as s:
                a = s.read().astype("float32")
                T, crs = s.transform, s.crs
            a[a <= -30000] = np.nan
            vv, vh = a[0], a[1]
            cid = r.stem
            flood_lab = None
        else:
            vv, vh, T, crs, lab = load_chip(data, r)
            cid, flood_lab = r["chip_id"], lab[1]
        stack, valid = td.sar_stack(vv, vh, enl=4.4)
        if flood_lab is None:
            flood_lab = np.where(valid, 0, 255).astype("uint8")
        prob = det.unet_prob(stack, valid)
        occ, sea = det.jrc_layers(T, crs, valid.shape, [])
        _, hand = det.high_ground(T, crs, valid.shape, dict(hand_max_m=1e9), [])
        lat = T.f + T.e * valid.shape[0] / 2
        chips.append(dict(id=cid, split=split, prob=prob.astype("float16"), vv=stack[2].astype("float16"), valid=valid,
                          occ=occ, sea=sea, flood=flood_lab, perm_lab=np.zeros(valid.shape, "uint8"),
                          hand=None if hand is None else hand.astype("float16"),
                          px_km2=abs(T.a * T.e) * 111.32 ** 2 * np.cos(np.deg2rad(lat))))
        if (i + 1) % 25 == 0:
            print(f"  {i + 1}/{len(items)} chips ({time.time() - t0:.0f}s)", flush=True)
    cache_f.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(cache_f, chips=np.array(chips, dtype=object))
    return chips


def evaluate(chips, params, vv_thr, hmax):
    cf, out = Confusion(), []
    removed_km2 = 0.0
    for c in chips:
        fb = (c["vv"].astype("float32") < vv_thr) & c["valid"]
        perm, seas, zone = masks_for(c, params, zone=True)
        high = None if (hmax is None or c["hand"] is None) else (np.nan_to_num(c["hand"].astype("float32"), nan=-1e9) > hmax)
        d = decide(c["prob"].astype("float32"), fb, c["valid"], perm, seas, params, c["px_km2"], verdict_zone=zone,
                   high_ground=high)
        cf.add((d["classes"] == 2) | (d["classes"] == 4), c["flood"])
        removed_km2 += d["stats"]["high_ground_px"] * c["px_km2"]
        out.append(dict(id=c["id"], truth=bool(truth_flood(c)), pred=d["verdict"], river_only=bool(river_only(c, perm))))
    m = cf.result()
    s = chip_scores(out)
    s.update(flood_iou=m["iou"] if m["tp"] + m["fn"] else None, precision=m["precision"], recall=m["recall"],
             false_flood_pct=round(100 * m["fp"] / max(m["fp"] + m["tn"], 1), 3), removed_km2=round(removed_km2, 1),
             n=len(chips))
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=str(ROOT / "runs" / "M2" / "best_model.json"))
    ap.add_argument("--data", default=str(ROOT.parent / "outputs" / "FLOOD_TRAINING_DATA"))
    ap.add_argument("--jrc-dir", default=str(ROOT.parent / "outputs" / "datasets" / "jrc_global_surface_water_pakistan"))
    ap.add_argument("--pre-flood", default=str(ROOT.parent / "outputs" / "FLOOD_TRAINING_DATA" / "00_raw_downloads" /
                                               "sentinel1_rtc_pre_flood_2022"))
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    mp = Path(a.model)
    out = Path(a.out or ((mp if mp.is_dir() else mp.parent) / "hand_eval"))
    norm = str(Path(a.data) / "02_splits" / "norm_stats.json")
    det = FloodDetector.from_model_file(a.model, jrc_dir=a.jrc_dir, norm_stats=norm, download_jrc=False)
    print("detector:", det.mode, "| terrain folder:", det.dem_dir, flush=True)
    chips = collect(det, a.data, a.pre_flood, out / "cache_chips.npz")
    by = {k: [c for c in chips if c["split"] == k] for k in SETS}
    have = {k: sum(c["hand"] is not None for c in v) for k, v in by.items()}
    print("chips with terrain heights:", {k: f"{have[k]}/{len(v)}" for k, v in by.items()}, flush=True)
    params, thr = det.params, det.vv_threshold_db
    val_all = by["val"] + by["val_dry"] + by["pre_val"]
    res = {}
    for h in GRID:
        res[h] = {k: evaluate(v, params, thr, h) for k, v in by.items() if v}
        res[h]["val_all"] = evaluate(val_all, params, thr, h)
        r = res[h]
        print(f"limit {str(h) + ' m' if h else 'off':>6}: val IoU {r['val']['flood_iou']} · val chips "
              f"{r['val_all']['balanced_accuracy']} · test IoU {r['test']['flood_iou']} · test dry "
              f"{r['test_dry']['no_flood_chips_correct']} · test rivers {r['pre_test']['no_flood_chips_correct']} · "
              f"removed val {r['val_all']['removed_km2']} km²", flush=True)
    base = res[None]
    ok = [h for h in GRID[1:] if res[h]["val"]["flood_iou"] >= base["val"]["flood_iou"] - 0.002
          and res[h]["val_all"]["balanced_accuracy"] >= base["val_all"]["balanced_accuracy"]]
    better = [h for h in ok if res[h]["val_all"]["balanced_accuracy"] > base["val_all"]["balanced_accuracy"]
              or res[h]["val"]["flood_iou"] > base["val"]["flood_iou"] + 0.001]
    choice = max(better, key=lambda h: (res[h]["val_all"]["balanced_accuracy"], res[h]["val"]["flood_iou"], h)) if better else None
    ch = res[choice]
    test_not_worse = (ch["test"]["flood_iou"] >= base["test"]["flood_iou"] - 0.002 and
                      all(ch[k]["chip_accuracy"] >= base[k]["chip_accuracy"] for k in ("test", "test_dry", "pre_test")))
    summary = dict(model=str(a.model), chosen_hand_max_m=choice, chosen_on="validation only", test_not_worse=test_not_worse,
                   chips_with_terrain=have, results={str(k): v for k, v in res.items()})
    json.dump(summary, open(out / "hand_choice.json", "w"), indent=2)
    L = [f"# Terrain check (height above nearest river): tuning report", "",
         f"Model `{a.model}` · {time.strftime('%d %b %Y %H:%M')} · chips with terrain heights: "
         + ", ".join(f"{SETS[k]} {have[k]}/{len(by[k])}" for k in SETS if by[k]), "",
         f"**Chosen on validation only: {'limit ' + str(choice) + ' m' if choice else 'check stays OFF (no limit improved validation)'}.** "
         f"Held-out test with this choice is {'not worse' if test_not_worse else 'WORSE'} than without the check.", "",
         "| Limit | Set | Chips | Correct flood/no-flood | Flood IoU | False-flood pixels | Water ignored (km²) |",
         "|---|---|---|---|---|---|---|"]
    for h in GRID:
        for k in ("val", "val_dry", "pre_val", "test", "test_dry", "pre_test", "test_external_s1f_hand"):
            if k not in res[h]:
                continue
            r = res[h][k]
            L.append(f"| {str(h) + ' m' if h else 'off'} | {SETS[k]} | {r['n']} | {r['chip_accuracy'] * 100:.1f}% | "
                     f"{r['flood_iou'] if r['flood_iou'] is not None else '–'} | {r['false_flood_pct']}% | {r['removed_km2']} |")
    (out / "HAND_REPORT.md").write_text("\n".join(L), encoding="utf8")
    print(f"\nchosen: {choice} m (validation) · test not worse: {test_not_worse} -> {out / 'HAND_REPORT.md'}")


if __name__ == "__main__":
    main()
