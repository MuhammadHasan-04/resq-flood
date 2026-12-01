"""Does the before-flood image help? Compare a single-image U-Net with a before-and-after U-Net on the SAME chips.

  python scripts/eval_bitemporal.py --single runs/M3b_v2_balanced_aug/best.pt --bitemporal runs/M3c_v2_bitemporal/best.pt

Only chips that have a before-flood image are used, so both models see identical scenes. For each model the water
threshold is chosen on the validation pairs only (best flood IoU), then applied unchanged to the test sets.
Flood = predicted water outside permanent water (label band 3), scored against the flood label (255 ignored).
Writes runs/<bitemporal run>/BITEMPORAL_REPORT.md.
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
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT.parent / "outputs"
SETS = ["val", "test", "test_unseen_2025", "test_extra_2024"]


def load_models(ckpt, device):
    from resqflood.train.core import build_unet
    ck = torch.load(ckpt, map_location=device, weights_only=False)
    c = ck["config"]
    m, _ = build_unet(c["encoder"], c["in_channels"], "none", c.get("attention", "scse"))
    m.load_state_dict(ck["model"])
    return [m.to(device).eval()], c["channels"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--single", required=True)
    ap.add_argument("--bitemporal", required=True)
    ap.add_argument("--data", default=str(OUT / "FLOOD_TRAINING_DATA"))
    ap.add_argument("--manifest", default="manifest_v2.csv")
    a = ap.parse_args()
    os.environ["RESQ_MANIFEST"] = a.manifest
    from resqflood.sar.dataset import load_chip, pre_path_for
    from resqflood.train.core import predict_prob
    from resqflood.train.data import read_manifest
    stats = json.load(open(Path(a.data) / "02_splits" / "norm_stats.json"))
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    models = {"single image": load_models(a.single, device), "before + after": load_models(a.bitemporal, device)}
    rows = [r for r in read_manifest(a.data) if r["split"] in SETS and pre_path_for(a.data, r) and pre_path_for(a.data, r).exists()]
    print(f"{len(rows)} chips with a before-flood image", flush=True)
    c = Path(a.data) / "01_chips"
    grid = np.round(np.arange(0.2, 0.86, 0.05), 2)
    tally = {name: {s: np.zeros((len(grid), 3)) for s in SETS} for name in models}
    t0 = time.time()
    for i, r in enumerate(rows):
        with rasterio.open(c / r["label_file"]) as s:
            lab = s.read()
        y, perm = lab[1], lab[2] == 1
        ok = y != 255
        for name, (ms, ch) in models.items():
            x, _ = load_chip(c / r["sar_file"], None, ch, stats, pre_path=pre_path_for(a.data, r))
            x = np.clip(x, -6, 6)
            p = predict_prob(ms, x, device, tta=True)
            for k, t in enumerate(grid):
                f = (p >= t) & ~perm
                tally[name][r["split"]][k] += [(f & (y == 1) & ok).sum(), (f & (y == 0) & ok).sum(), (~f & (y == 1) & ok).sum()]
        if (i + 1) % 50 == 0:
            print(f"  {i + 1}/{len(rows)} ({time.time() - t0:.0f}s)", flush=True)
    iou = lambda v: v[:, 0] / np.maximum(v.sum(1), 1)
    L = ["# Before-and-after model vs single-image model (same chips)", "",
         f"single: `{a.single}` · before+after: `{a.bitemporal}` · {time.strftime('%d %b %Y %H:%M')}",
         "Water threshold chosen on the validation pairs only, then applied to the test sets. Flood IoU.", "",
         "| Set | Chips | Single image | Before + after |", "|---|---|---|---|"]
    best = {name: int(np.argmax(iou(tally[name]["val"]))) for name in models}
    res = {}
    for s in SETS:
        n = sum(r["split"] == s for r in rows)
        vals = {name: float(iou(tally[name][s])[best[name]]) for name in models}
        res[s] = dict(chips=n, **vals)
        L.append(f"| {s} | {n} | {vals['single image']:.3f} | {vals['before + after']:.3f} |")
    L.append("")
    L.append("Thresholds: " + ", ".join(f"{name} {grid[best[name]]}" for name in models))
    out = Path(a.bitemporal).parent / "BITEMPORAL_REPORT.md"
    out.write_text("\n".join(L), encoding="utf8")
    json.dump(res, open(out.with_suffix(".json"), "w"), indent=2)
    print("\n".join(L))


if __name__ == "__main__":
    main()
