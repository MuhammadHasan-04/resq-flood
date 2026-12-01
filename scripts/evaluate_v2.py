"""Score a flood model (the full detector, exactly as the app runs it) on every held-out set of manifest_v2,
by year and by province, so different models are compared on identical chips.

  python scripts/evaluate_v2.py --model runs/M2/best_model.json
  python scripts/evaluate_v2.py --model runs/M3_v2/best_model.json

Sets: Test A = test (2022, Dadu/Johi + 69E27N, the M2 test set), Test B = test_unseen_2025 (a flood year never
used for training or tuning), test_extra_2024 (2024 floods inside the test cells), val (2022 val cells + 2023),
Test C = test_external_s1f_hand (2017 hand labels), test_dry (no-flood season).
Scores: flood CSI (= IoU) with a 95 % bootstrap interval over chips, precision, recall, and the share of chips
with the correct flood / no-flood verdict (truth: >= 1 % of labelled pixels flooded).
Writes <model dir>/eval_v2/EVAL_V2.md, per_chip.csv and summary.json.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
OUT = ROOT.parent / "outputs"
SETS = ["test", "test_unseen_2025", "test_extra_2024", "val", "test_external_s1f_hand", "test_dry"]
NAMES = {"test": "Test A · 2022 held-out regions", "test_unseen_2025": "Test B · 2025 flood (unseen year)",
         "test_extra_2024": "2024 flood inside the test cells", "val": "Validation (2022 val cells + 2023)",
         "test_external_s1f_hand": "Test C · 2017 hand labels (Punjab/KP)", "test_dry": "Dry season (no flood)"}


def provinces():
    import geopandas as gpd
    z = OUT / "datasets" / "gadm_pakistan_boundaries" / "gadm41_PAK_shp.zip"
    try:
        g = gpd.read_file(f"zip://{z}!gadm41_PAK_1.shp").to_crs(4326)
        return g[["NAME_1", "geometry"]]
    except Exception:
        return None


def province_of(prov, lon, lat):
    if prov is None:
        return ""
    from shapely.geometry import Point
    p = Point(lon, lat)
    hit = prov[prov.contains(p)]
    return hit.NAME_1.iloc[0] if len(hit) else "outside"


def bootstrap(rows, n=2000, seed=0):
    a = np.array([[r["tp"], r["fp"], r["fn"]] for r in rows], float)
    if not len(a) or a[:, 0].sum() + a[:, 2].sum() == 0:
        return None
    f = lambda x: x[:, 0].sum() / max(x[:, 0].sum() + x[:, 1].sum() + x[:, 2].sum(), 1)
    rng = np.random.default_rng(seed)
    b = [f(a[rng.integers(0, len(a), len(a))]) for _ in range(n)]
    return round(float(f(a)), 4), [round(float(x), 4) for x in np.percentile(b, [2.5, 97.5])]


def summarise(rows):
    out = dict(chips=len(rows), verdict_correct=f"{sum(r['correct'] for r in rows)}/{len(rows)}",
               verdict_acc=round(float(np.mean([r["correct"] for r in rows])), 4) if rows else None)
    tp, fp, fn = (sum(r[k] for r in rows) for k in ("tp", "fp", "fn"))
    b = bootstrap(rows)
    if b:
        out.update(csi=b[0], csi_95=b[1], precision=round(tp / max(tp + fp, 1), 4), recall=round(tp / max(tp + fn, 1), 4))
    else:
        tn = sum(r["tn"] for r in rows)
        out.update(false_flood_pct=round(100 * fp / max(fp + tn, 1), 3))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--data", default=str(OUT / "FLOOD_TRAINING_DATA"))
    ap.add_argument("--manifest", default="manifest_v2.csv")
    ap.add_argument("--jrc-dir", default=str(OUT / "datasets" / "jrc_global_surface_water_pakistan"))
    ap.add_argument("--sets", nargs="*", default=SETS)
    a = ap.parse_args()
    os.environ["RESQ_MANIFEST"] = a.manifest
    from resqflood.detect import FloodDetector
    from resqflood.train.data import read_manifest
    from test_cases import load_chip
    det = FloodDetector.from_model_file(a.model, jrc_dir=a.jrc_dir, norm_stats=str(Path(a.data) / "02_splits" / "norm_stats.json"),
                                        download_jrc=False)
    print("detector:", det.mode, flush=True)
    mp = Path(a.model)
    out = (mp if mp.is_dir() else mp.parent) / ("eval_v2" if a.manifest == "manifest_v2.csv" else "eval_" + a.manifest.replace(".csv", "").replace("manifest_", ""))
    out.mkdir(parents=True, exist_ok=True)
    prov = provinces()
    rows = [r for r in read_manifest(a.data) if r["split"] in a.sets]
    res, t0 = [], time.time()
    for i, r in enumerate(rows):
        vv, vh, T, crs, lab = load_chip(a.data, r)
        d = det.detect(vv, vh, T, crs)
        pred = np.isin(d["classes"], (2, 4))
        y = lab[1]
        ok = (y != 255) & d["valid"]
        t = (y == 1) & ok
        p = pred & ok
        truth = bool((y == 1).sum() >= 0.01 * max((y != 255).sum(), 1))
        year = r.get("date", "")[:4]
        res.append(dict(chip_id=r["chip_id"], split=r["split"], dataset=r["dataset"], year=year,
                        province=province_of(prov, float(r["lon"]), float(r["lat"])), lon=r["lon"], lat=r["lat"],
                        tp=int((p & t).sum()), fp=int((p & ~t).sum()), fn=int((~p & t).sum()), tn=int((~p & ~t & ok).sum()),
                        truth=truth, pred=d["verdict"] == "FLOOD DETECTED", correct=truth == (d["verdict"] == "FLOOD DETECTED")))
        if (i + 1) % 50 == 0:
            print(f"  {i + 1}/{len(rows)} chips ({time.time() - t0:.0f}s)", flush=True)
    with open(out / "per_chip.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(res[0]))
        w.writeheader()
        w.writerows(res)
    summary = {"by_set": {s: summarise([r for r in res if r["split"] == s]) for s in a.sets if any(r["split"] == s for r in res)}}
    summary["by_year"] = {f"{s} · {y}": summarise([r for r in res if r["split"] == s and r["year"] == y])
                          for s in ("val",) for y in sorted({r["year"] for r in res if r["split"] == s})}
    flood_sets = [r for r in res if r["split"] in ("test", "test_unseen_2025", "test_extra_2024", "val")]
    summary["by_province"] = {p: summarise([r for r in flood_sets if r["province"] == p])
                              for p in sorted({r["province"] for r in flood_sets})}
    json.dump(summary, open(out / "summary.json", "w"), indent=2)
    L = [f"# Evaluation on manifest_v2: {a.model}", "", f"{time.strftime('%d %b %Y %H:%M')} · detector: {det.mode}", "",
         "| Set | Chips | Correct flood/no-flood | Flood CSI (= IoU) | 95 % interval | Precision | Recall |", "|---|---|---|---|---|---|---|"]
    for grp in ("by_set", "by_year", "by_province"):
        if grp != "by_set":
            L += ["", f"**{grp.replace('_', ' ')}** (flood sets: Test A, Test B, 2024 in test cells, validation)", "",
                  "| Group | Chips | Correct flood/no-flood | Flood CSI | 95 % interval | Precision | Recall |", "|---|---|---|---|---|---|---|"]
        for k, s in summary[grp].items():
            if "csi" in s:
                L.append(f"| {NAMES.get(k, k)} | {s['chips']} | {s['verdict_correct']} | {s['csi']:.3f} | {s['csi_95'][0]:.3f} to "
                         f"{s['csi_95'][1]:.3f} | {s['precision']:.3f} | {s['recall']:.3f} |")
            else:
                L.append(f"| {NAMES.get(k, k)} | {s['chips']} | {s['verdict_correct']} | – (false flood {s.get('false_flood_pct')} % of pixels) | | | |")
    (out / "EVAL_V2.md").write_text("\n".join(L), encoding="utf8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
