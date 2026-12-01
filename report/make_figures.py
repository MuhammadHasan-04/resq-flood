"""Diagrams and charts for the final FYP-1 report (report/figures/*.png). Every number is read from a saved result\nfile or quoted from one (path given next to it).\n\n  python report/make_figures.py\n"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent / "figures"
OUT.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})

C = dict(data="#dbeafe", proc="#dcfce7", model="#fef3c7", app="#fce7f3", ext="#e5e7eb", plan="#ffffff",
         edge="#334155", red="#b91c1c", blue="#1d4ed8", green="#047857")


def box(ax, x, y, w, h, text, fc, dashed=False, bold=False, fs=8.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=C["edge"],
                                lw=1.1, ls="--" if dashed else "-"))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, wrap=True,
            fontweight="bold" if bold else "normal")


def arrow(ax, x1, y1, x2, y2, text="", color=None, ls="-"):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=11, lw=1.1,
                                 color=color or C["edge"], ls=ls))
    if text:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2, text, fontsize=7, ha="center", va="center",
                bbox=dict(fc="white", ec="none", pad=0.5))


def canvas(w, h, xmax, ymax):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, xmax)
    ax.set_ylim(0, ymax)
    ax.axis("off")
    return fig, ax


def save(fig, name):
    fig.savefig(OUT / name, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", name)


def architecture():
    fig, ax = canvas(10.5, 7.4, 21, 14.8)
    for y, h, lab in [(0.2, 3.4, "Data layer (files: GeoTIFF, CSV, JSON)"), (3.9, 5.1, "Processing and model layer (Python)"),
                      (9.3, 5.2, "Service and presentation layer")]:
        ax.add_patch(FancyBboxPatch((0.1, y), 20.8, h, boxstyle="round,pad=0.02,rounding_size=0.15", fc="#f8fafc",
                                    ec="#cbd5e1", lw=0.8))
        ax.text(0.9, y + h - 0.35, lab, fontsize=8, color="#475569", fontweight="bold")
    fs = 7.8
    # data layer
    box(ax, 0.9, 0.5, 3.5, 2.4, "Sentinel-1 RTC / GRD\nPlanetary Computer\n(STAC API)", C["ext"], fs=fs)
    box(ax, 4.7, 0.5, 2.9, 2.4, "TU Wien 2022\nflood masks,\nSen1Floods11", C["ext"], fs=fs)
    box(ax, 7.9, 0.5, 3.0, 2.4, "JRC Global\nSurface Water", C["ext"], fs=fs)
    box(ax, 11.2, 0.5, 3.0, 2.4, "OpenStreetMap\nroads, places", C["ext"], fs=fs)
    box(ax, 14.5, 0.5, 2.8, 2.4, "Copernicus DEM\nGLO-30", C["ext"], fs=fs)
    box(ax, 17.6, 0.5, 3.0, 2.4, "Training data\n1,100 chips,\nmanifest, splits", C["data"], fs=fs)
    # processing layer
    box(ax, 0.9, 4.3, 3.7, 3.7, "M0 Pre-processing\nLee 7x7, dB, labels,\nQC, geographic\nsplit (Hasan)", C["proc"], fs=fs)
    box(ax, 5.2, 4.3, 3.3, 3.7, "M1 U-Net\ntraining\nResNet-34 + scSE\nmodel M2 (Hasan)", C["model"], fs=fs)
    box(ax, 9.1, 4.3, 4.4, 3.7, "M2 Flood detector\nU-Net + threshold fusion,\npermanent water,\ndry-season check,\nverdict level (Hasan)", C["model"], fs=fs)
    box(ax, 14.1, 4.3, 3.1, 3.7, "M3 Road routing\nflood-aware\nDijkstra on OSM\n(Gulsher)", C["proc"], fs=fs)
    box(ax, 17.6, 4.3, 3.0, 3.7, "M5 Boat path\ncost grid,\nleast-cost path\n(Haleema)", C["proc"], dashed=True, fs=fs)
    # service layer
    box(ax, 0.9, 9.7, 5.4, 3.7, "FastAPI service\n/api/detect, /api/preview,\n/api/live (job + progress),\n/api/route, /api/results", C["app"], fs=fs)
    box(ax, 6.9, 9.7, 6.6, 3.7, "React web app (Flood Detection page)\nupload a radar image or fetch a live\nSentinel-1 pass; map view, verdict level,\nPDF / GeoTIFF / GeoJSON downloads,\nrelief routes on the detected flood", C["app"], fs=fs)
    box(ax, 14.1, 9.7, 3.1, 3.7, "Gradio app\n(backup\ninterface)", C["app"], fs=fs)
    box(ax, 17.6, 9.7, 3.0, 3.7, "M4 Crowd\nreports: schema,\ntargets (Haleema)", C["plan"], dashed=True, fs=fs)
    # arrows: data -> processing
    arrow(ax, 2.6, 2.9, 2.6, 4.3)
    arrow(ax, 6.1, 2.9, 3.6, 4.3)
    arrow(ax, 9.4, 2.9, 4.2, 4.3)
    arrow(ax, 9.9, 2.9, 10.6, 4.3)
    arrow(ax, 19.1, 2.9, 7.3, 4.3)
    arrow(ax, 12.7, 2.9, 15.2, 4.3)
    arrow(ax, 15.9, 2.9, 18.6, 4.3)
    # processing chain
    arrow(ax, 4.6, 6.1, 5.2, 6.1)
    arrow(ax, 8.5, 6.1, 9.1, 6.1)
    arrow(ax, 13.5, 6.1, 14.1, 6.1)
    ax.text(8.8, 6.55, "best.pt", fontsize=6.8, ha="center")
    ax.text(13.8, 6.55, "flood map", fontsize=6.8, ha="center")
    # processing -> service
    arrow(ax, 11.3, 8.0, 4.4, 9.7)
    arrow(ax, 15.6, 8.0, 5.6, 9.7)
    arrow(ax, 6.3, 11.55, 6.9, 11.55)
    # live pass lane on the far left
    ax.add_patch(FancyArrowPatch((0.9, 10.6), (0.45, 10.6), arrowstyle="-", lw=1.1, color=C["blue"], ls="--"))
    ax.add_patch(FancyArrowPatch((0.45, 10.6), (0.45, 1.7), arrowstyle="-", lw=1.1, color=C["blue"], ls="--"))
    ax.add_patch(FancyArrowPatch((0.45, 1.7), (0.9, 1.7), arrowstyle="-|>", mutation_scale=11, lw=1.1, color=C["blue"], ls="--"))
    ax.text(0.3, 7.1, "live Sentinel-1 pass", rotation=90, fontsize=6.8, color=C["blue"], va="center", ha="center")
    ax.text(20.9, -0.15, "Solid boxes: built and tested.  Dashed: prototype or schema, completed in FYP-2.", ha="right",
            va="top", fontsize=7, color="#475569")
    save(fig, "fig_architecture.png")


def detector_flow():
    fig, ax = canvas(9, 8.6, 18, 17.2)
    fs = 8
    box(ax, 0.2, 14.6, 5.4, 2.4, "1. Input\nGeoTIFF, GRD .zip,\nPNG/JPG + location,\nor a live pass", C["ext"], fs=fs)
    box(ax, 6.3, 14.6, 5.4, 2.4, "2. Input checks\nunits, band order, lat/lon\nswap, size; optical and\nlabel files refused", C["proc"], fs=fs)
    box(ax, 12.4, 14.6, 5.4, 2.4, "3. Lee 7x7 on linear\nintensity, then dB;\nresampled to 20 m", C["proc"], fs=fs)
    arrow(ax, 5.6, 15.8, 6.3, 15.8)
    arrow(ax, 11.7, 15.8, 12.4, 15.8)
    box(ax, 3.0, 11.2, 5.6, 2.4, "4a. U-Net M2\n8-view TTA, sliding\n512 px windows -> p", C["model"], fs=fs)
    box(ax, 9.6, 11.2, 5.6, 2.4, "4b. Radar threshold\nVV (Lee) < -15 dB\n(the fallback)", C["model"], fs=fs)
    arrow(ax, 15.1, 14.6, 6.4, 13.6)
    arrow(ax, 15.1, 14.6, 12.4, 13.6)
    box(ax, 1.0, 8.0, 16.0, 2.3, "5. Fusion: flood if p >= 0.4, or p >= 0.2 and the threshold agrees.\n"
                                 "Model missing or broken: threshold alone (-16 dB, wider bank buffer), marked 'fallback only'.",
        C["model"], fs=fs)
    arrow(ax, 5.8, 11.2, 7.0, 10.3)
    arrow(ax, 12.4, 11.2, 11.0, 10.3)
    box(ax, 1.0, 4.9, 16.0, 2.3, "6. Normal water removed: JRC permanent water (12 months or >= 80 % of years) and the river\n"
                                 "corridor (>= 25 %); with an earlier image, flood must be new water (>= 1 dB darker)",
        C["data"], fs=fs)
    arrow(ax, 9.0, 8.0, 9.0, 7.2)
    box(ax, 1.0, 0.5, 8.0, 3.6, "7. Verdict\nflood outside normal water, specks < 25 px\nremoved; FLOOD if >= 4 % or >= 2 km2\n"
                                "Levels: FLOOD DETECTED, SMALL FLOOD -\nCHECK, RIVER IN HIGH FLOOD, NO FLOOD", "#fee2e2", fs=fs)
    box(ax, 9.8, 0.5, 7.2, 3.6, "8. Outputs\nclass map and km2 figures, notes\nand warnings; PDF, GeoTIFF,\n"
                                "GeoJSON; relief routes", C["app"], fs=fs)
    arrow(ax, 5.0, 4.9, 5.0, 4.1)
    arrow(ax, 9.0, 2.3, 9.8, 2.3)
    save(fig, "fig_detector_flow.png")


def live_sequence():
    fig, ax = canvas(8.2, 5.6, 20, 10)
    cols = [(1.5, "User (browser)"), (6.0, "FastAPI service"), (10.5, "Planetary Computer\n(STAC + COG)"),
            (15.0, "Detector (GPU)"), (18.7, "Copernicus GFM\n(test only)")]
    for x, t in cols:
        ax.text(x, 9.5, t, ha="center", va="center", fontsize=8.5, fontweight="bold",
                bbox=dict(fc="#f1f5f9", ec=C["edge"], boxstyle="round,pad=0.3"))
        ax.plot([x, x], [0.3, 9.0], color="#94a3b8", lw=0.8, ls="--")
    msgs = [(1.5, 6.0, 8.5, "POST /api/live/start (place, date)"), (6.0, 1.5, 8.0, "job id (instant)"),
            (6.0, 10.5, 7.4, "search passes (bbox, dates)"), (10.5, 6.0, 6.9, "items, signed URLs"),
            (6.0, 10.5, 6.3, "read 10 km window, VV + VH (+ dry-season pass)"), (10.5, 6.0, 5.8, "GeoTIFF window (cached)"),
            (6.0, 15.0, 5.1, "detect(flood pass, dry-season reference)"), (15.0, 6.0, 4.5, "classes, km2, verdict level"),
            (1.5, 6.0, 3.8, "GET /api/live/job/{id} every 1 s"), (6.0, 1.5, 3.3, "steps done + result"),
            (1.5, 6.0, 2.5, "POST /api/route (start, end)"), (6.0, 1.5, 2.0, "routes, flooded roads"),
            (15.0, 18.7, 1.2, "scripts/live_test.py --gfm: CSI vs same pass")]
    for x1, x2, y, t in msgs:
        arrow(ax, x1, y, x2, y, color=C["blue"] if x2 < x1 else C["edge"])
        ax.text((x1 + x2) / 2, y + 0.15, t, ha="center", va="bottom", fontsize=8)
    save(fig, "fig_live_sequence.png")


def use_cases():
    fig, ax = canvas(10, 6.6, 20, 13.2)
    ax.add_patch(FancyBboxPatch((4.2, 0.3), 11.6, 12.6, boxstyle="round,pad=0.02,rounding_size=0.2", fc="#f8fafc",
                                ec=C["edge"]))
    ax.text(10, 12.5, "ResQFlood (final FYP-1)", ha="center", fontweight="bold")
    ucs = [("UC-01..10 Build and inspect the dataset", 11.3, False), ("UC-11 Detect floods in an uploaded image", 10.1, False),
           ("UC-14 Fetch a live Sentinel-1 pass and detect", 8.9, False), ("UC-15 View result on the map, download", 7.7, False),
           ("UC-12 Plan flood-aware road routes", 6.5, False), ("UC-16 Run tests and the verification suite", 5.3, False),
           ("UC-17 Train / evaluate a model candidate", 4.1, False), ("UC-12b Boat path on a cost grid", 2.9, True),
           ("UC-13 Submit and review a passability report", 1.7, True)]
    for t, y, d in ucs:
        ax.add_patch(matplotlib.patches.Ellipse((10, y), 10.2, 1.0, fc="white", ec=C["edge"], ls="--" if d else "-"))
        ax.text(10, y, t, ha="center", va="center", fontsize=8)
    actors = [(1.8, 10.0, "Disaster manager\n(DDMA / PDMA)", [10.1, 8.9, 7.7]), (1.8, 6.0, "Relief\ncoordinator / NGO", [6.5, 2.9, 7.7]),
              (1.8, 2.0, "Field reporter\n(FYP-2)", [1.7]), (18.2, 10.6, "Data analyst /\nML engineer", [11.3, 5.3, 4.1]),
              (18.2, 6.5, "Planetary\nComputer", [8.9]), (18.2, 3.0, "OSM, JRC,\nDEM data", [6.5, 2.9])]
    for x, y, t, links in actors:
        ax.add_patch(matplotlib.patches.Circle((x, y + 0.6), 0.3, fc="white", ec=C["edge"]))
        ax.plot([x, x], [y - 0.3, y + 0.3], color=C["edge"])
        ax.text(x, y - 0.9, t, ha="center", va="center", fontsize=7.5)
        for ly in links:
            ax.plot([x + (0.4 if x < 10 else -0.4), 10 + (-5.1 if x < 10 else 5.1)], [y + 0.2, ly], color="#64748b", lw=0.8)
    ax.text(19.8, 0.0, "Dashed: planned for FYP-2", ha="right", fontsize=7, color="#475569")
    save(fig, "fig_use_cases.png")


def baselines():
    """runs/M2/eval/summary.md (U-Net water IoU, VV threshold IoU, Otsu IoU) and runs/M2/detector_eval (fused)."""
    rows = {"Validation (71)": (0.354, 0.708, 0.762), "Test, held-out (75)": (0.794, 0.870, 0.902),
            "Dadu district (36)": (0.802, 0.906, 0.928), "Sen1Floods11 hand (28)": (0.115, 0.208, 0.191)}
    fig, ax = plt.subplots(figsize=(8, 3.4))
    names = list(rows)
    w = 0.26
    for k, (lab, col) in enumerate([("Otsu threshold (baseline)", "#94a3b8"), ("Tuned VV threshold (baseline)", "#60a5fa"),
                                    ("U-Net M2 (this project)", "#047857")]):
        vals = [rows[n][k] for n in names]
        b = ax.bar([i + (k - 1) * w for i in range(len(names))], vals, w, label=lab, color=col)
        for r, v in zip(b, vals):
            ax.text(r.get_x() + r.get_width() / 2, v + 0.015, f"{v:.2f}", ha="center", fontsize=7)
    ax.set_xticks(range(len(names)))
    ax.set_xticklabels(names)
    ax.set_ylabel("Water IoU")
    ax.set_ylim(0, 1.05)
    ax.legend(fontsize=7.5, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    save(fig, "fig_baselines.png")


def live_results():
    """runs/M2/live_test/*/live_test.csv: verdict levels per test group."""
    groups = [("44 places, dry season\n(Nov 2026)", "levels_dry_med1", "NO FLOOD DETECTED"),
              ("12 flood passes\nSindh / Punjab", "levels_flood_med1", "FLOOD DETECTED"),
              ("7 flood passes\nKP / Balochistan", "levels_kpbal_med1", None)]
    colors = {"FLOOD DETECTED": "#b91c1c", "SMALL FLOOD - CHECK": "#d97706", "RIVER IN HIGH FLOOD": "#1d4ed8",
              "NO FLOOD DETECTED": "#047857"}
    fig, ax = plt.subplots(figsize=(8, 2.6))
    for i, (lab, run, _) in enumerate(groups):
        rows = list(csv.DictReader(open(ROOT / "runs/M2/live_test" / run / "live_test.csv")))
        left = 0
        for lev, col in colors.items():
            n = sum(r["verdict_level"] == lev for r in rows)
            if n:
                ax.barh(i, n, left=left, color=col)
                ax.text(left + n / 2, i, str(n), ha="center", va="center", color="white", fontsize=8, fontweight="bold")
                left += n
    ax.set_yticks(range(len(groups)))
    ax.set_yticklabels([g[0] for g in groups], fontsize=8)
    ax.invert_yaxis()
    ax.set_xlabel("Satellite passes")
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=c, label=l) for l, c in colors.items()], fontsize=7, ncol=4, loc="lower center",
              bbox_to_anchor=(0.5, 1.0), frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    save(fig, "fig_live_results.png")


def timeline():
    """Milestones with documented dates only: git commits (git log), saved reports and result files."""
    import datetime as dt
    ms = [("2026-10-13", "Repository set-up, pre-processing\n(commits b0568fc, 4db824b)"),
          ("2026-10-18", "U-Net training code (5ef1525)"),
          ("2026-10-19", "Detector v2, model M2 (86fe92a)"),
          ("2026-10-22", "Mid report, previews (1c37f7a)"),
          ("2026-11-04", "Mid-evaluation feedback received"),
          ("2026-11-16", "Input hardening, edge cases,\nweb app (100/100, 44/44)"),
          ("2026-11-19", "Ensemble, terrain check tried;\nM2 kept"),
          ("2026-11-20", "Pakistan-wide data, live\nSentinel-1 fetch, test report"),
          ("2026-11-23", "Verdict levels, map, downloads,\nrouting in the web app")]
    fig, ax = plt.subplots(figsize=(8.5, 3.2))
    d = [dt.date.fromisoformat(a).toordinal() for a, _ in ms]
    ax.plot([min(d) - 2, max(d) + 2], [0, 0], color="#334155", lw=1.2)
    for k, (x, (a, t)) in enumerate(zip(d, ms)):
        up = 1 if k % 2 == 0 else -1
        ax.plot([x, x], [0, 0.55 * up], color="#94a3b8", lw=0.8)
        ax.scatter([x], [0], s=28, color="#047857", zorder=3)
        ax.text(x, 0.62 * up, f"{dt.date.fromisoformat(a):%d %b}\n{t}", ha="center",
                va="bottom" if up > 0 else "top", fontsize=6.6)
    ax.set_ylim(-1.6, 1.6)
    ax.axis("off")
    save(fig, "fig_timeline.png")


if __name__ == "__main__":
    architecture()
    detector_flow()
    live_sequence()
    use_cases()
    baselines()
    live_results()
    timeline()
