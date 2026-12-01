"""Save satellite passes for the live demo, so the web page answers instantly and also without internet.

  python scripts/prefetch_live.py                     # newest pass + dry-season image + optical picture, all places
  python scripts/prefetch_live.py --places Dadu "Manchar Lake" --size-km 10 20
  python scripts/prefetch_live.py --flood-demos       # also the real flood passes used in docs/TEST_REPORT.md

Run it the evening before a presentation. Everything goes to outputs/LIVE_FETCH (the folder the web service
reads). When the internet is down, the page falls back to the newest saved pass of the chosen place and says so.
"""
from __future__ import annotations

import argparse
import csv
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT.parent / "outputs" / "LIVE_FETCH"
FLOOD_DEMOS = ["flood_points_2024_2025.csv", "flood_points_kp_bal.csv"]


def one(L, name, lon, lat, size, when=None):
    t0 = time.time()
    fact = L.fetch_pass(lon, lat, size, when=when, out_dir=OUT, label=name, days=45 if not when else 2)
    msg = [f"pass {fact['datetime'][:16]}{' (saved)' if fact.get('cached') else ''}"]
    try:
        bf = L.fetch_before(lon, lat, size, fact, out_dir=OUT, label=name)
        msg.append(f"dry-season {bf['datetime'][:10]}")
    except L.FetchError as e:
        msg.append(f"no dry-season image ({str(e)[:60]})")
    try:
        rgb, info = L.fetch_optical(lon, lat, size, fact["datetime"], cache_dir=OUT)
        msg.append(f"optical {info.get('datetime', '')[:10]}" if rgb is not None else "no optical picture")
    except Exception as e:     # noqa: BLE001
        msg.append(f"optical failed ({type(e).__name__})")
    print(f"  {name:28s} {size:>3g} km · " + " · ".join(msg) + f" ({time.time() - t0:.0f} s)", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--places", nargs="*")
    ap.add_argument("--size-km", nargs="*", type=float, default=[10])
    ap.add_argument("--flood-demos", action="store_true")
    a = ap.parse_args()
    from resqflood import live_s1 as L
    names = a.places or list(L.PLACES)
    print(f"Newest passes for {len(names)} places -> {OUT}")
    for n in names:
        lon, lat, _ = L.PLACES[n]
        for s in a.size_km:
            try:
                one(L, n, lon, lat, s)
            except Exception as e:  # noqa: BLE001
                print(f"  {n:28s} FAILED: {type(e).__name__}: {str(e)[:120]}", flush=True)
    if a.flood_demos:
        for f in FLOOD_DEMOS:
            p = OUT / f
            if not p.exists():
                continue
            print(f"Real flood passes from {f}")
            for r in csv.DictReader(open(p)):
                try:
                    one(L, r["name"], float(r["lon"]), float(r["lat"]), 10, when=r["when"])
                except Exception as e:  # noqa: BLE001
                    print(f"  {r['name']:28s} FAILED: {type(e).__name__}: {str(e)[:120]}", flush=True)


if __name__ == "__main__":
    main()
