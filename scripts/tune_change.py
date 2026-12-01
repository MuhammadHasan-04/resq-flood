"""Choose the change rule for a dry-season reference image (detect.py param change_min_drop_db) on VALIDATION chips
only, then report it unchanged on the test sets.

  python scripts/tune_change.py --model runs/M2/best_model.json

Every flood chip that has a separate dry-season (pre-monsoon) image of the same place is run through the full
detector: once with the original rule (water in the reference = permanent water) and once for each candidate
minimum darkening (dB). Scores: flood IoU against the label (255 ignored) and correct flood / no-flood verdicts
(truth: >= 1 % of labelled pixels flooded). Writes <model dir>/change_rule/CHANGE_RULE_REPORT.md and summary.json.
The labels mask dry sand and shadow (TU Wien and GFM cannot judge it), so the false alarms there are measured
separately with scripts/live_test.py.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import rasterio

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
OUT = ROOT.parent / "outputs"
CANDIDATES = [None, 0.0, 1.0, 2.0, 3.0, 4.0, 5.0]
SETS = ["val", "test", "test_unseen_2025", "test_extra_2024"]


def read_lin(path):
    with rasterio.open(path) as s:
        a = s.read().astype("float32")
    nod = (a == -32768).any(0)
    return np.where(nod, np.nan, 10 ** (a[0] / 1000.0)).astype("float32"), np.where(nod, np.nan, 10 ** (a[1] / 1000.0)).astype("float32")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=str(ROOT / "runs" / "M2" / "best_model.json"))
    ap.add_argument("--data", default=str(OUT / "FLOOD_TRAINING_DATA"))
    ap.add_argument("--manifest", default="manifest_v2.csv")
    a = ap.parse_args()
    os.environ["RESQ_MANIFEST"] = a.manifest
    from resqflood.detect import FloodDetector
    from resqflood.sar.dataset import pre_path_for
    from resqflood.train.data import read_manifest
    from test_cases import load_chip
    det = FloodDetector.from_model_file(a.model, jrc_dir=str(OUT / "datasets" / "jrc_global_surface_water_pakistan"),
                                        norm_stats=str(Path(a.data) / "02_splits" / "norm_stats.json"), download_jrc=False)
    base = dict(det.params)
    cache = {}
    orig = det.unet_prob

    def cached(stack, valid, single_pol=False):          # the model runs once per image, not once per candidate
        k = (stack.shape, single_pol, float(np.nansum(stack[2][::17, ::17])))
        if k not in cache:
            cache[k] = orig(stack, valid, single_pol)
        return cache[k]
    det.unet_prob = cached
    rows = [r for r in read_manifest(a.data) if r["split"] in SETS and r["dataset"] != "dry_season_2022"]
    sar = lambda r: (Path(a.data) / "01_chips" / r["sar_file"]).resolve()
    rows = [r for r in rows if (pp := pre_path_for(a.data, r)) and pp.exists() and pp.resolve() != sar(r)]
    print(f"{len(rows)} flood-season chips with a separate dry-season image", flush=True)
    tally = {str(c): {s: dict(tp=0, fp=0, fn=0, ok=0, n=0, removed_km2=0.0) for s in SETS} for c in CANDIDATES}
    t0 = time.time()
    for i, r in enumerate(rows):
        vv, vh, T, crs, lab = load_chip(a.data, r)
        rvv, rvh = read_lin(pre_path_for(a.data, r))
        if rvv.shape != vv.shape:
            continue
        y = lab[1]
        truth = bool((y == 1).sum() >= 0.01 * max((y != 255).sum(), 1))
        cache.clear()
        for c in CANDIDATES:
            det.params = dict(base, change_min_drop_db=c) if c is not None else dict(base)
            d = det.detect(vv, vh, T, crs, ref_vv_lin=rvv, ref_vh_lin=rvh)
            pred = np.isin(d["classes"], (2, 4))
            ok = (y != 255) & d["valid"]
            t = tally[str(c)][r["split"]]
            t["tp"] += int((pred & (y == 1) & ok).sum())
            t["fp"] += int((pred & (y == 0) & ok).sum())
            t["fn"] += int((~pred & (y == 1) & ok).sum())
            t["ok"] += int(truth == (d["verdict"] == "FLOOD DETECTED"))
            t["n"] += 1
            t["removed_km2"] += d.get("unchanged_km2", 0.0)
        if (i + 1) % 25 == 0:
            print(f"  {i + 1}/{len(rows)} ({time.time() - t0:.0f}s)", flush=True)
    det.params = base
    iou = lambda t: t["tp"] / max(t["tp"] + t["fp"] + t["fn"], 1)
    score = {c: iou(tally[c]["val"]) + tally[c]["val"]["ok"] / max(tally[c]["val"]["n"], 1) for c in tally}
    best = max((c for c in tally if c != "None"), key=lambda c: (round(score[c], 4), float(c)))
    out = (Path(a.model).parent if Path(a.model).is_file() else Path(a.model)) / "change_rule"
    out.mkdir(parents=True, exist_ok=True)
    json.dump(dict(tally=tally, chosen=float(best)), open(out / "summary.json", "w"), indent=2)
    L = [f"# Change rule with a dry-season image ({a.model})", "", time.strftime("%d %b %Y %H:%M"), "",
         "Flood IoU / correct flood-no-flood verdicts. `original` = water in the dry-season image counts as permanent "
         "water; a number = flood must be at least that many dB darker than in the dry-season image.",
         f"Chosen on validation only: **{best} dB**.", "",
         "| Rule | " + " | ".join(SETS) + " |", "|---|" + "---|" * len(SETS)]
    for c in tally:
        L.append(f"| {'original' if c == 'None' else c + ' dB'} | " + " | ".join(
            f"{iou(tally[c][s]):.3f} · {tally[c][s]['ok']}/{tally[c][s]['n']}" for s in SETS) + " |")
    (out / "CHANGE_RULE_REPORT.md").write_text("\n".join(L), encoding="utf8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
