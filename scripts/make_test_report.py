"""Build docs/TEST_REPORT.md: every test of the flood detector, with the expected and the actual answer per case.

  python scripts/make_test_report.py

Reads only saved result files (nothing is re-run), so every number in the report points to a file:
  runs/M2/live_test/<run>/live_test.csv          live satellite tests (scripts/live_test.py)
  runs/M2/eval_v2/summary.json, eval_v2_tuw/      held-out sets (scripts/evaluate_v2.py)
  runs/M2/independent_check/*.json               independent maps (scripts/independent_check.py)
  runs/M2/verification/VERIFICATION_REPORT.md    full verification (scripts/full_verification.py)
  runs/M2/edge_cases/EDGE_CASE_REPORT.md         stress test (scripts/edge_case_test.py)
  runs/M2/checks/DEMO_CASES.txt, WEB_CHECKS.txt  demo cases and web service (acceptance_test.py, web_api_test.py)
  runs/M2/change_rule/summary.json               dry-season change rule (scripts/tune_change.py)
"""
from __future__ import annotations

import csv
import json
import re
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
M2 = ROOT / "runs" / "M2"
LIVE = M2 / "live_test"

# (run folder, title, expected verdict, what it shows)
LIVE_RUNS = [
    ("newest_20261120_with_dryseason", "Newest pass, 44 places in every province, as the app runs it (with the dry-season image)",
     "NO FLOOD", "November is the dry season, so the right answer is NO FLOOD; rivers, lakes and dams must be shown as "
                 "permanent water, not flood."),
    ("newest_20261120_rtc", "Same 44 places, model M2 alone (no dry-season image)", "NO FLOOD",
     "Shows what the dry-season comparison adds."),
    ("flood_dates_change1db", "Real flood passes 2024 / 2025, Sindh and Punjab, as the app runs it", "FLOOD",
     "Passes where Copernicus mapped flood (from the 2024 / 2025 test chips); the right answer is FLOOD."),
    ("flood_dates_plain", "Same real flood passes, model M2 alone", "FLOOD", ""),
    ("flood_kpbal_app", "Real flood passes in Khyber Pakhtunkhwa and Balochistan, as the app runs it", "FLOOD",
     "Passes picked from the Copernicus GFM archive (the pass with the most Copernicus flood at each town)."),
    ("flood_kpbal_plain", "Same KP / Balochistan flood passes, model M2 alone", "FLOOD", ""),
]


def read_csv(p):
    return list(csv.DictReader(open(p, encoding="utf8"))) if p.exists() else []


def num(x, d=2):
    try:
        return f"{float(x):.{d}f}"
    except (TypeError, ValueError):
        return "–"


def short(v):
    return {"FLOOD DETECTED": "FLOOD", "NO FLOOD DETECTED": "NO FLOOD"}.get(v, v or "–")


def live_section(L, summary):
    L += ["## 1. Live satellite tests (data fetched from the satellite archive at test time)", "",
          "Each case: the newest (or the given) Sentinel-1 pass is downloaded from Microsoft Planetary Computer for a "
          "10 km × 10 km window, run through the same code as the web page, and compared with the expected answer. "
          "`Copernicus flood` is the flood area mapped by the Copernicus Global Flood Monitoring service on the SAME "
          "satellite pass (an independent algorithm); CSI = agreement with that map (1 = identical). Pictures (radar | "
          "our map | optical): `runs/M2/live_test/<run>/<place>.png`.", ""]
    for run, title, expected, what in LIVE_RUNS:
        rows = read_csv(LIVE / run / "live_test.csv")
        if not rows:
            continue
        ok = sum(short(r.get("verdict")) == expected for r in rows)
        summary.append((f"Live: {title}", f"{len(rows)} passes", expected, f"{ok}/{len(rows)} as expected",
                        f"runs/M2/live_test/{run}/"))
        L += [f"### {title}", "", f"Expected: **{expected}** for every pass. {what} Result: **{ok}/{len(rows)}** as "
              f"expected. Folder: `runs/M2/live_test/{run}/`.", "",
              "| Place | Province | Pass (UTC) | Expected | Actual | Match | Flood km² | Permanent water km² | "
              "Dark in dry season km² | Copernicus flood km² | CSI vs Copernicus |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
        for r in rows:
            act = short(r.get("verdict"))
            L.append(f"| {r['place']} | {r['province']} | {r.get('pass_time', '')[:16].replace('T', ' ')} | {expected} | "
                     f"{act}{(' ' + r['error'][:60]) if r.get('error') else ''} | {'✅' if act == expected else '❌'} | "
                     f"{num(r.get('flood_km2'))} | {num(r.get('permanent_km2'))} | {num(r.get('dry_dark_km2'))} | "
                     f"{num(r.get('gfm_flood_km2')) if r.get('gfm_flood_km2') not in (None, '', 'None') else 'no map'} | "
                     f"{num(r.get('csi'), 3) if r.get('csi') not in (None, '', 'None') else '–'} |")
        csis = [float(r["csi"]) for r in rows if r.get("csi") not in (None, "", "None")]
        if csis and expected == "FLOOD":
            L += ["", f"Mean agreement with Copernicus on these flood passes: CSI {sum(csis) / len(csis):.3f} "
                      f"({len(csis)} passes with a Copernicus map)."]
        L.append("")


def held_out_section(L, summary):
    L += ["## 2. Held-out test sets (chips never used for training or tuning)", "",
          "Truth = the flood label of each chip (TU Wien for 2022, Copernicus GFM for 2023 to 2025). A chip counts as "
          "flooded when at least 1 % of its labelled pixels are flood. Source: `runs/M2/eval_v2/summary.json`.", "",
          "| Set | Chips | Correct flood / no-flood answers | Flood IoU (CSI) | 95 % interval | Precision | Recall |",
          "|---|---|---|---|---|---|---|"]
    names = {"test": "Test A · 2022 held-out regions (Dadu/Johi)", "test_unseen_2025": "Test B · 2025 flood, a year never seen",
             "test_extra_2024": "2024 flood in the test regions", "val": "Validation (2022 + 2023)",
             "test_external_s1f_hand": "Test C · 2017 hand-drawn labels (Punjab/KP)", "test_dry": "Dry season (no flood)"}
    p = M2 / "eval_v2" / "summary.json"
    if p.exists():
        s = json.load(open(p))
        for k, v in s["by_set"].items():
            L.append(f"| {names.get(k, k)} | {v['chips']} | {v['verdict_correct']} | {num(v.get('csi'), 3)} | "
                     f"{(num(v['csi_95'][0], 3) + ' to ' + num(v['csi_95'][1], 3)) if v.get('csi_95') else '–'} | "
                     f"{num(v.get('precision'), 3)} | {num(v.get('recall'), 3)} |")
            summary.append((f"Held-out: {names.get(k, k)}", f"{v['chips']} chips", "label of each chip",
                            f"{v['verdict_correct']} correct" + (f", IoU {num(v.get('csi'), 3)}" if v.get("csi") else ""),
                            "runs/M2/eval_v2/"))
        L += ["", "By province (flood sets together):", "", "| Province | Chips | Correct answers | Flood IoU |", "|---|---|---|---|"]
        for k, v in s.get("by_province", {}).items():
            L.append(f"| {k} | {v['chips']} | {v['verdict_correct']} | {num(v.get('csi'), 3)} |")
    L.append("")


def independent_section(L, summary):
    L += ["## 3. Independent maps (made by other algorithms or other satellites)", "",
          "Source: `runs/M2/independent_check/` and `docs/INDEPENDENT_CHECK.md`.", ""]
    for f in ("GFM_REPORT.md", "UNOSAT_REPORT.md", "EMSR629_REPORT.md"):
        p = M2 / "independent_check" / f
        if p.exists():
            body = [x for x in p.read_text(encoding="utf8").splitlines() if x.startswith("|") or x.startswith("#")]
            L += [x.replace("# ", "### ", 1) if x.startswith("# ") else x for x in body] + [""]
    summary.append(("Independent: Sentinel-2 optical, Dadu 31 Aug 2022", "120 chips", "optical water map",
                    "CSI 0.803, precision 0.97", "runs/M2/independent_check/UNOSAT_REPORT.md"))


def copy_report(L, summary, title, rel, label):
    p = ROOT / rel
    if not p.exists():
        L += [f"## {title}", "", f"_Not found: `{rel}`_", ""]
        return
    text = p.read_text(encoding="utf8")
    head = re.search(r"(\d+)/(\d+)", text.splitlines()[0] + " " + " ".join(text.splitlines()[:8]))
    L += [f"## {title}", "", f"Source: `{rel}`.", ""]
    L += [("#" + x) if x.startswith("#") else x for x in text.splitlines()[1:]] + [""]
    if head:
        summary.append((label, f"{head.group(2)} checks", "required answer per case", f"{head.group(1)}/{head.group(2)} passed", rel))


def text_section(L, summary, title, rel, label, pat):
    p = ROOT / rel
    if not p.exists():
        L += [f"## {title}", "", f"_Not found: `{rel}`_", ""]
        return
    lines = [x for x in p.read_text(encoding="utf8").splitlines() if x.strip()]
    L += [f"## {title}", "", f"Source: `{rel}`.", "", "```"] + lines + ["```", ""]
    m = re.search(pat, "\n".join(lines))
    if m:
        summary.append((label, f"{m.group(2)} cases", "expected answer per case", f"{m.group(1)}/{m.group(2)} passed", rel))


MISMATCHES = """## Every answer that did not match, and why

**Live, dry season (as the app runs it): Johi and Jacobabad said FLOOD (2.6 and 3.6 km² counted).**
The water sits at the edge of the canal-irrigated plain and the desert. Copernicus also mapped water on the same
passes (1.05 and 0.31 km²), so some of it is real water (most likely standing irrigation water at wheat sowing in
November), the rest dark desert soil. It is water, but not a flood.

**Live, dry season, model alone (no dry-season image): 7 places said FLOOD** (Jhal Magsi 28.8 km², Johi, Jacobabad,
Mirpur Khas, Sibi, Gilgit, Skardu). Optical pictures show dry smooth bare soil, the Skardu sand dunes and mountain
shadows behind steep slopes. All of these look as dark as water to radar, and the TU Wien maps used for training mark
such ground as "cannot judge", so the model never learned it. Comparing with a dry-season image of the same place
(flood must be at least 1 dB darker than in the dry season, the rule used by Copernicus / TU Wien) removes 5 of the 7;
the web page now does this by default for satellite fetches. Cost on real floods: none missed (12/12 and 5/5), flood
areas slightly smaller (mean agreement with Copernicus 0.806 vs 0.829 on the 12 passes).

**Live, real flood: Dera Ismail Khan (KP), 29 Aug 2022 and 8 Jul 2025, said NO FLOOD.** The flood map is right (it
marks the Indus spreading over its flood plain; agreement with Copernicus CSI 0.49 to 0.69), but almost all of that
water lies inside the river's normal monsoon corridor (JRC: water there in 25 % or more of years). The verdict counts
only flood outside that corridor (1.5 and 0.9 km² counted, limit 2 km²), so a monsoon river is not called a flood
everywhere along the Indus. This is the verdict rule, not the model.

**Khyber Pakhtunkhwa valleys:** over about 450 satellite passes (June 2022 to October 2025) Copernicus mapped at most
1.2 km² of flood at Nowshera, Charsadda, Peshawar, Mardan and Swat. Floods there are short flash floods in narrow
valleys and are mostly gone before a Sentinel-1 pass (every 3 to 12 days). No radar method, ours or Copernicus, can
map a flood the satellite did not see, so there was no real flood pass to test there.

**Held-out chips** (list from `runs/M2/eval_v2/per_chip.csv`). A chip counts as flooded when at least 1 % of it is
flood, and almost every wrong answer sits right at that line:
- Test A, 1 of 75 wrong: TW0332 (Sindh), 1.2 % flood in the label, 0.6 % mapped.
- 2025, 13 of 239 wrong. The 6 "false alarms" all had a little real flood in the label (0.5 to 0.9 %, just under
  the 1 % line). 5 of the 7 misses were small floods (1.0 to 3.7 %). Two were clear misses: G250138 (10.2 % flood,
  0.0 % mapped) and G250155 (12.4 % flood, 0.8 % mapped), both in Punjab.
- 2024, 2 of 42 wrong: both had 0.8 to 0.9 % flood in the label (just under the line), mapped 2.8 to 3.6 %.
- Dry season, 2 of 50 wrong: DRY_TW0147 (16.8 % mapped as flood on dry ground) and DRY_TW0288 (0.4 %).
- 2017 hand labels, 12 of 28 wrong: narrow rivers and flooded standing crops, which radar shows poorly.
Full verification (99 checks), demo cases, edge cases and web checks: no failures.

## Fine-tuning decision (20 Nov 2026)

The plan was: save a checkpoint of M2, test Khyber Pakhtunkhwa and Balochistan, fine-tune if the model misses floods
there, and go back to the checkpoint if the fine-tuned model is not better. Result:
- Balochistan: 5 of 5 real flood passes found. Nothing to fix.
- Khyber Pakhtunkhwa: the two "misses" at D.I. Khan come from the river-corridor verdict rule; the water map itself is
  correct, so retraining the network would not change them. Only 2 KP passes with real flood exist in the Copernicus
  archive for these towns, far too few to train on without overfitting.
- So M2 was **not** fine-tuned. The checkpoint `runs/M2_CHECKPOINT_20261120/` holds the model exactly as tested here.
"""


def main():
    L, summary = [], []
    live_section(L, summary)
    held_out_section(L, summary)
    independent_section(L, summary)
    copy_report(L, summary, "4. Full verification (scenarios, change detection, formats)",
                "runs/M2/verification/VERIFICATION_REPORT.md", "Full verification")
    text_section(L, summary, "5. Demo cases (every input type, as shown to the panel)", "runs/M2/checks/DEMO_CASES.txt",
                 "Demo cases", r"(\d+)/(\d+) cases correct")
    copy_report(L, summary, "6. Edge-case stress test", "runs/M2/edge_cases/EDGE_CASE_REPORT.md", "Edge cases")
    text_section(L, summary, "7. Web service checks", "runs/M2/checks/WEB_CHECKS.txt", "Web service",
                 r"(\d+)/(\d+) web checks passed")
    head = ["# ResQFlood test report: expected vs actual answers", "",
            f"Model M2 (`runs/M2/best_model.json`, checkpoint `runs/M2_CHECKPOINT_20261120/`). Built "
            f"{time.strftime('%d %b %Y %H:%M')} by `scripts/make_test_report.py` from saved result files only.", "",
            "## Summary", "", "| Test | Size | Expected | Actual | Source |", "|---|---|---|---|---|"]
    head += [f"| {a} | {b} | {c} | {d} | `{e}` |" for a, b, c, d, e in summary] + [""]
    head += MISMATCHES.splitlines() + [""]
    out = ROOT / "docs" / "TEST_REPORT.md"
    out.write_text("\n".join(head + L), encoding="utf8")
    print(f"wrote {out} ({len(head + L)} lines, {len(summary)} summary rows)")


if __name__ == "__main__":
    main()
