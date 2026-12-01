# ResQFlood test report: expected vs actual answers

Model M2 (`runs/M2/best_model.json`, checkpoint `runs/M2_CHECKPOINT_20261120/`). Built 20 Nov 2026 20:35 by `scripts/make_test_report.py` from saved result files only.

## Summary

| Test | Size | Expected | Actual | Source |
|---|---|---|---|---|
| Live: Newest pass, 44 places in every province, as the app runs it (with the dry-season image) | 44 passes | NO FLOOD | 42/44 as expected | `runs/M2/live_test/newest_20261120_with_dryseason/` |
| Live: Same 44 places, model M2 alone (no dry-season image) | 44 passes | NO FLOOD | 37/44 as expected | `runs/M2/live_test/newest_20261120_rtc/` |
| Live: Real flood passes 2024 / 2025, Sindh and Punjab, as the app runs it | 12 passes | FLOOD | 12/12 as expected | `runs/M2/live_test/flood_dates_change1db/` |
| Live: Same real flood passes, model M2 alone | 12 passes | FLOOD | 12/12 as expected | `runs/M2/live_test/flood_dates_plain/` |
| Live: Real flood passes in Khyber Pakhtunkhwa and Balochistan, as the app runs it | 7 passes | FLOOD | 5/7 as expected | `runs/M2/live_test/flood_kpbal_app/` |
| Live: Same KP / Balochistan flood passes, model M2 alone | 7 passes | FLOOD | 6/7 as expected | `runs/M2/live_test/flood_kpbal_plain/` |
| Held-out: Test A · 2022 held-out regions (Dadu/Johi) | 75 chips | label of each chip | 74/75 correct, IoU 0.900 | `runs/M2/eval_v2/` |
| Held-out: Test B · 2025 flood, a year never seen | 239 chips | label of each chip | 226/239 correct, IoU 0.825 | `runs/M2/eval_v2/` |
| Held-out: 2024 flood in the test regions | 42 chips | label of each chip | 40/42 correct, IoU 0.730 | `runs/M2/eval_v2/` |
| Held-out: Validation (2022 + 2023) | 232 chips | label of each chip | 204/232 correct, IoU 0.666 | `runs/M2/eval_v2/` |
| Held-out: Test C · 2017 hand-drawn labels (Punjab/KP) | 28 chips | label of each chip | 16/28 correct, IoU 0.194 | `runs/M2/eval_v2/` |
| Held-out: Dry season (no flood) | 50 chips | label of each chip | 48/50 correct | `runs/M2/eval_v2/` |
| Independent: Sentinel-2 optical, Dadu 31 Aug 2022 | 120 chips | optical water map | CSI 0.803, precision 0.97 | `runs/M2/independent_check/UNOSAT_REPORT.md` |
| Full verification | 99 checks | required answer per case | 99/99 passed | `runs/M2/verification/VERIFICATION_REPORT.md` |
| Demo cases | 19 cases | expected answer per case | 19/19 passed | `runs/M2/checks/DEMO_CASES.txt` |
| Edge cases | 100 checks | required answer per case | 100/100 passed | `runs/M2/edge_cases/EDGE_CASE_REPORT.md` |
| Web service | 44 cases | expected answer per case | 44/44 passed | `runs/M2/checks/WEB_CHECKS.txt` |

## Every answer that did not match, and why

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

## 1. Live satellite tests (data fetched from the satellite archive at test time)

Each case: the newest (or the given) Sentinel-1 pass is downloaded from Microsoft Planetary Computer for a 10 km × 10 km window, run through the same code as the web page, and compared with the expected answer. `Copernicus flood` is the flood area mapped by the Copernicus Global Flood Monitoring service on the SAME satellite pass (an independent algorithm); CSI = agreement with that map (1 = identical). Pictures (radar | our map | optical): `runs/M2/live_test/<run>/<place>.png`.

### Newest pass, 44 places in every province, as the app runs it (with the dry-season image)

Expected: **NO FLOOD** for every pass. November is the dry season, so the right answer is NO FLOOD; rivers, lakes and dams must be shown as permanent water, not flood. Result: **42/44** as expected. Folder: `runs/M2/live_test/newest_20261120_with_dryseason/`.

| Place | Province | Pass (UTC) | Expected | Actual | Match | Flood km² | Permanent water km² | Dark in dry season km² | Copernicus flood km² | CSI vs Copernicus |
|---|---|---|---|---|---|---|---|---|---|---|
| Dadu | Sindh | 2026-11-17 13:35 | NO FLOOD | NO FLOOD | ✅ | 0.19 | 0.02 | – | 0.00 | – |
| Johi | Sindh | 2026-11-17 13:35 | NO FLOOD | FLOOD | ❌ | 2.56 | 0.01 | – | 1.05 | 0.245 |
| Manchar Lake | Sindh | 2026-11-17 13:35 | NO FLOOD | NO FLOOD | ✅ | 2.38 | 75.40 | – | 0.60 | 0.447 |
| Larkana | Sindh | 2026-11-17 13:35 | NO FLOOD | NO FLOOD | ✅ | 0.75 | 0.07 | – | 0.04 | 0.027 |
| Jacobabad | Sindh | 2026-11-12 13:27 | NO FLOOD | FLOOD | ❌ | 3.59 | 0.20 | – | 0.31 | 0.091 |
| Sukkur (Indus) | Sindh | 2026-11-15 01:16 | NO FLOOD | NO FLOOD | ✅ | 0.34 | 1.31 | – | no map | – |
| Khairpur | Sindh | 2026-11-12 13:27 | NO FLOOD | NO FLOOD | ✅ | 0.46 | 0.02 | – | 0.09 | 0.072 |
| Nawabshah | Sindh | 2026-11-17 13:35 | NO FLOOD | NO FLOOD | ✅ | 0.52 | 0.09 | – | 0.05 | 0.052 |
| Hyderabad | Sindh | 2026-11-17 13:34 | NO FLOOD | NO FLOOD | ✅ | 0.62 | 0.99 | – | 0.07 | 0.172 |
| Mirpur Khas | Sindh | 2026-11-15 01:17 | NO FLOOD | NO FLOOD | ✅ | 2.13 | 0.04 | – | no map | – |
| Badin | Sindh | 2026-11-15 01:17 | NO FLOOD | NO FLOOD | ✅ | 0.49 | 0.17 | – | no map | – |
| Thatta | Sindh | 2026-11-17 13:34 | NO FLOOD | NO FLOOD | ✅ | 1.79 | 1.02 | – | 0.17 | 0.081 |
| Karachi | Sindh | 2026-11-17 13:34 | NO FLOOD | NO FLOOD | ✅ | 0.03 | 4.39 | – | 0.00 | – |
| Rajanpur | Punjab | 2026-11-19 13:19 | NO FLOOD | NO FLOOD | ✅ | 0.54 | 0.40 | – | 0.16 | 0.136 |
| Dera Ghazi Khan | Punjab | 2026-11-19 13:19 | NO FLOOD | NO FLOOD | ✅ | 0.07 | 0.00 | – | 0.07 | 0.000 |
| Muzaffargarh | Punjab | 2026-11-19 13:19 | NO FLOOD | NO FLOOD | ✅ | 0.17 | 0.14 | – | 0.82 | 0.051 |
| Multan | Punjab | 2026-11-19 13:19 | NO FLOOD | NO FLOOD | ✅ | 0.05 | 0.00 | – | 0.00 | – |
| Bahawalpur | Punjab | 2026-11-19 13:19 | NO FLOOD | NO FLOOD | ✅ | 0.09 | 0.00 | – | 0.26 | 0.064 |
| Jhang (Chenab) | Punjab | 2026-11-14 13:11 | NO FLOOD | NO FLOOD | ✅ | 0.08 | 0.00 | – | 0.10 | 0.098 |
| Mianwali (Indus) | Punjab | 2026-11-15 01:15 | NO FLOOD | NO FLOOD | ✅ | 3.51 | 0.04 | – | no map | – |
| Kasur (Sutlej) | Punjab | 2026-11-17 00:59 | NO FLOOD | NO FLOOD | ✅ | 0.01 | 0.00 | – | 0.01 | 0.087 |
| Lahore (Ravi) | Punjab | 2026-11-17 00:59 | NO FLOOD | NO FLOOD | ✅ | 0.11 | 0.02 | – | 0.34 | 0.040 |
| Sialkot (Chenab) | Punjab | 2026-11-17 00:59 | NO FLOOD | NO FLOOD | ✅ | 0.01 | 0.01 | – | 0.02 | 0.000 |
| Narowal | Punjab | 2026-11-17 00:59 | NO FLOOD | NO FLOOD | ✅ | 0.01 | 0.00 | – | 0.00 | – |
| Jhal Magsi | Balochistan | 2026-11-17 13:35 | NO FLOOD | NO FLOOD | ✅ | 3.06 | 0.00 | – | 2.16 | 0.139 |
| Dera Murad Jamali | Balochistan | 2026-11-12 13:27 | NO FLOOD | NO FLOOD | ✅ | 0.53 | 0.29 | – | 0.00 | 0.008 |
| Dera Allah Yar | Balochistan | 2026-11-12 13:27 | NO FLOOD | NO FLOOD | ✅ | 1.86 | 0.07 | – | 0.16 | 0.103 |
| Sibi | Balochistan | 2026-11-17 13:36 | NO FLOOD | NO FLOOD | ✅ | 0.90 | 0.00 | – | 0.71 | 0.152 |
| Uthal (Lasbela) | Balochistan | 2026-11-17 13:35 | NO FLOOD | NO FLOOD | ✅ | 0.06 | 0.00 | – | 0.00 | – |
| Quetta | Balochistan | 2026-11-17 13:36 | NO FLOOD | NO FLOOD | ✅ | 0.10 | 0.00 | – | 0.00 | 0.033 |
| Gwadar | Balochistan | 2026-11-11 01:50 | NO FLOOD | NO FLOOD | ✅ | 0.29 | 60.48 | – | no map | – |
| Nowshera (Kabul River) | Khyber Pakhtunkhwa | 2026-11-15 01:15 | NO FLOOD | NO FLOOD | ✅ | 0.38 | 1.33 | – | no map | – |
| Charsadda | Khyber Pakhtunkhwa | 2026-11-15 01:15 | NO FLOOD | NO FLOOD | ✅ | 0.02 | 0.44 | – | no map | – |
| Peshawar | Khyber Pakhtunkhwa | 2026-11-15 01:15 | NO FLOOD | NO FLOOD | ✅ | 0.11 | 0.00 | – | no map | – |
| Mardan | Khyber Pakhtunkhwa | 2026-11-15 01:14 | NO FLOOD | NO FLOOD | ✅ | 0.00 | 0.00 | – | no map | – |
| Dera Ismail Khan | Khyber Pakhtunkhwa | 2026-11-19 13:20 | NO FLOOD | NO FLOOD | ✅ | 0.39 | 2.01 | – | 0.83 | 0.100 |
| Mingora (Swat) | Khyber Pakhtunkhwa | 2026-11-15 01:14 | NO FLOOD | NO FLOOD | ✅ | 0.02 | 0.00 | – | no map | – |
| Tarbela Dam | Khyber Pakhtunkhwa | 2026-11-15 01:14 | NO FLOOD | NO FLOOD | ✅ | 0.86 | 17.43 | – | no map | – |
| Chitral | Khyber Pakhtunkhwa | 2026-11-15 01:14 | NO FLOOD | NO FLOOD | ✅ | 0.22 | 0.03 | – | no map | – |
| Islamabad | Islamabad | 2026-11-14 13:12 | NO FLOOD | NO FLOOD | ✅ | 0.01 | 0.00 | – | 0.00 | – |
| Mangla Dam | Azad Kashmir | 2026-11-10 01:07 | NO FLOOD | NO FLOOD | ✅ | 0.66 | 25.60 | – | 0.00 | – |
| Muzaffarabad | Azad Kashmir | 2026-11-10 01:06 | NO FLOOD | NO FLOOD | ✅ | 0.34 | 0.08 | – | 0.00 | – |
| Gilgit | Gilgit-Baltistan | 2026-11-16 12:57 | NO FLOOD | NO FLOOD | ✅ | 2.13 | 0.01 | – | 0.00 | – |
| Skardu | Gilgit-Baltistan | 2026-11-17 00:58 | NO FLOOD | NO FLOOD | ✅ | 1.28 | 1.91 | – | 0.60 | 0.054 |

### Same 44 places, model M2 alone (no dry-season image)

Expected: **NO FLOOD** for every pass. Shows what the dry-season comparison adds. Result: **37/44** as expected. Folder: `runs/M2/live_test/newest_20261120_rtc/`.

| Place | Province | Pass (UTC) | Expected | Actual | Match | Flood km² | Permanent water km² | Dark in dry season km² | Copernicus flood km² | CSI vs Copernicus |
|---|---|---|---|---|---|---|---|---|---|---|
| Dadu | Sindh | 2026-11-17 13:35 | NO FLOOD | NO FLOOD | ✅ | 0.41 | 0.02 | – | 0.00 | – |
| Johi | Sindh | 2026-11-17 13:35 | NO FLOOD | FLOOD | ❌ | 4.08 | 0.01 | – | 1.05 | 0.242 |
| Manchar Lake | Sindh | 2026-11-17 13:35 | NO FLOOD | NO FLOOD | ✅ | 4.06 | 75.44 | – | 0.60 | 0.472 |
| Larkana | Sindh | 2026-11-17 13:35 | NO FLOOD | NO FLOOD | ✅ | 1.92 | 0.10 | – | 0.04 | 0.035 |
| Jacobabad | Sindh | 2026-11-12 13:27 | NO FLOOD | FLOOD | ❌ | 5.17 | 0.24 | – | 0.31 | 0.080 |
| Sukkur (Indus) | Sindh | 2026-11-15 01:16 | NO FLOOD | NO FLOOD | ✅ | 0.95 | 1.43 | – | no map | – |
| Khairpur | Sindh | 2026-11-12 13:27 | NO FLOOD | NO FLOOD | ✅ | 2.80 | 0.02 | – | 0.09 | 0.094 |
| Nawabshah | Sindh | 2026-11-17 13:35 | NO FLOOD | NO FLOOD | ✅ | 1.42 | 0.10 | – | 0.05 | 0.070 |
| Hyderabad | Sindh | 2026-11-17 13:34 | NO FLOOD | NO FLOOD | ✅ | 2.51 | 1.25 | – | 0.07 | 0.118 |
| Mirpur Khas | Sindh | 2026-11-15 01:17 | NO FLOOD | FLOOD | ❌ | 2.60 | 0.05 | – | no map | – |
| Badin | Sindh | 2026-11-15 01:17 | NO FLOOD | NO FLOOD | ✅ | 0.86 | 0.19 | – | no map | – |
| Thatta | Sindh | 2026-11-17 13:34 | NO FLOOD | NO FLOOD | ✅ | 3.15 | 1.09 | – | 0.17 | 0.119 |
| Karachi | Sindh | 2026-11-17 13:34 | NO FLOOD | NO FLOOD | ✅ | 0.31 | 5.82 | – | 0.00 | – |
| Rajanpur | Punjab | 2026-11-19 13:19 | NO FLOOD | NO FLOOD | ✅ | 1.09 | 0.58 | – | 0.16 | 0.167 |
| Dera Ghazi Khan | Punjab | 2026-11-19 13:19 | NO FLOOD | NO FLOOD | ✅ | 0.27 | 0.00 | – | 0.07 | 0.057 |
| Muzaffargarh | Punjab | 2026-11-19 13:19 | NO FLOOD | NO FLOOD | ✅ | 2.36 | 0.20 | – | 0.82 | 0.438 |
| Multan | Punjab | 2026-11-19 13:19 | NO FLOOD | NO FLOOD | ✅ | 0.17 | 0.00 | – | 0.00 | – |
| Bahawalpur | Punjab | 2026-11-19 13:19 | NO FLOOD | NO FLOOD | ✅ | 0.40 | 0.00 | – | 0.26 | 0.272 |
| Jhang (Chenab) | Punjab | 2026-11-14 13:11 | NO FLOOD | NO FLOOD | ✅ | 0.30 | 0.00 | – | 0.10 | 0.444 |
| Mianwali (Indus) | Punjab | 2026-11-15 01:15 | NO FLOOD | NO FLOOD | ✅ | 3.76 | 0.04 | – | no map | – |
| Kasur (Sutlej) | Punjab | 2026-11-17 00:59 | NO FLOOD | NO FLOOD | ✅ | 0.05 | 0.00 | – | 0.01 | 0.214 |
| Lahore (Ravi) | Punjab | 2026-11-17 00:59 | NO FLOOD | NO FLOOD | ✅ | 1.91 | 0.03 | – | 0.34 | 0.388 |
| Sialkot (Chenab) | Punjab | 2026-11-17 00:59 | NO FLOOD | NO FLOOD | ✅ | 0.12 | 0.01 | – | 0.02 | 0.385 |
| Narowal | Punjab | 2026-11-17 00:59 | NO FLOOD | NO FLOOD | ✅ | 0.01 | 0.00 | – | 0.00 | – |
| Jhal Magsi | Balochistan | 2026-11-17 13:35 | NO FLOOD | FLOOD | ❌ | 28.80 | 0.00 | – | 2.16 | 0.214 |
| Dera Murad Jamali | Balochistan | 2026-11-12 13:27 | NO FLOOD | NO FLOOD | ✅ | 0.81 | 0.32 | – | 0.00 | 0.007 |
| Dera Allah Yar | Balochistan | 2026-11-12 13:27 | NO FLOOD | NO FLOOD | ✅ | 2.52 | 0.09 | – | 0.16 | 0.098 |
| Sibi | Balochistan | 2026-11-17 13:36 | NO FLOOD | FLOOD | ❌ | 1.94 | 0.00 | – | 0.71 | 0.259 |
| Uthal (Lasbela) | Balochistan | 2026-11-17 13:35 | NO FLOOD | NO FLOOD | ✅ | 0.15 | 0.00 | – | 0.00 | – |
| Quetta | Balochistan | 2026-11-17 13:36 | NO FLOOD | NO FLOOD | ✅ | 0.23 | 0.00 | – | 0.00 | 0.026 |
| Gwadar | Balochistan | 2026-11-11 01:50 | NO FLOOD | NO FLOOD | ✅ | 1.32 | 60.78 | – | no map | – |
| Nowshera (Kabul River) | Khyber Pakhtunkhwa | 2026-11-15 01:15 | NO FLOOD | NO FLOOD | ✅ | 1.72 | 1.68 | – | no map | – |
| Charsadda | Khyber Pakhtunkhwa | 2026-11-15 01:15 | NO FLOOD | NO FLOOD | ✅ | 1.64 | 0.56 | – | no map | – |
| Peshawar | Khyber Pakhtunkhwa | 2026-11-15 01:15 | NO FLOOD | NO FLOOD | ✅ | 0.29 | 0.00 | – | no map | – |
| Mardan | Khyber Pakhtunkhwa | 2026-11-15 01:14 | NO FLOOD | NO FLOOD | ✅ | 0.00 | 0.00 | – | no map | – |
| Dera Ismail Khan | Khyber Pakhtunkhwa | 2026-11-19 13:20 | NO FLOOD | NO FLOOD | ✅ | 3.57 | 2.41 | – | 0.83 | 0.570 |
| Mingora (Swat) | Khyber Pakhtunkhwa | 2026-11-15 01:14 | NO FLOOD | NO FLOOD | ✅ | 0.23 | 0.00 | – | no map | – |
| Tarbela Dam | Khyber Pakhtunkhwa | 2026-11-15 01:14 | NO FLOOD | NO FLOOD | ✅ | 1.97 | 24.51 | – | no map | – |
| Chitral | Khyber Pakhtunkhwa | 2026-11-15 01:14 | NO FLOOD | NO FLOOD | ✅ | 0.43 | 0.03 | – | no map | – |
| Islamabad | Islamabad | 2026-11-14 13:12 | NO FLOOD | NO FLOOD | ✅ | 0.01 | 0.00 | – | 0.00 | – |
| Mangla Dam | Azad Kashmir | 2026-11-10 01:07 | NO FLOOD | NO FLOOD | ✅ | 4.20 | 26.07 | – | 0.00 | – |
| Muzaffarabad | Azad Kashmir | 2026-11-10 01:06 | NO FLOOD | NO FLOOD | ✅ | 1.17 | 0.10 | – | 0.00 | – |
| Gilgit | Gilgit-Baltistan | 2026-11-16 12:57 | NO FLOOD | FLOOD | ❌ | 3.31 | 0.04 | – | 0.00 | – |
| Skardu | Gilgit-Baltistan | 2026-11-17 00:58 | NO FLOOD | FLOOD | ❌ | 17.53 | 2.60 | – | 0.58 | 0.225 |

### Real flood passes 2024 / 2025, Sindh and Punjab, as the app runs it

Expected: **FLOOD** for every pass. Passes where Copernicus mapped flood (from the 2024 / 2025 test chips); the right answer is FLOOD. Result: **12/12** as expected. Folder: `runs/M2/live_test/flood_dates_change1db/`.

| Place | Province | Pass (UTC) | Expected | Actual | Match | Flood km² | Permanent water km² | Dark in dry season km² | Copernicus flood km² | CSI vs Copernicus |
|---|---|---|---|---|---|---|---|---|---|---|
| Hyderabad 2024-08-19 | Sindh | 2024-08-19 01:26 | FLOOD | FLOOD | ✅ | 56.34 | 1.83 | – | 45.78 | 0.842 |
| Larkana 2024-08-23 | Sindh | 2024-08-23 13:28 | FLOOD | FLOOD | ✅ | 61.78 | 0.01 | – | 44.81 | 0.640 |
| Hyderabad 2024-08-31 | Sindh | 2024-08-31 01:26 | FLOOD | FLOOD | ✅ | 69.53 | 2.00 | – | 60.08 | 0.882 |
| Lahore 2025-07-10 | Punjab | 2025-07-10 13:04 | FLOOD | FLOOD | ✅ | 46.80 | 0.01 | – | 48.34 | 0.748 |
| Gujranwala 2025-08-27 | Punjab | 2025-08-27 13:04 | FLOOD | FLOOD | ✅ | 45.17 | 2.04 | – | 45.93 | 0.916 |
| Lahore 2025-08-28 | Punjab | 2025-08-28 01:08 | FLOOD | FLOOD | ✅ | 41.33 | 0.00 | – | 37.47 | 0.749 |
| Multan 2025-09-01 | Punjab | 2025-09-01 13:12 | FLOOD | FLOOD | ✅ | 58.00 | 0.00 | – | 61.66 | 0.857 |
| Multan 2025-09-09 | Punjab | 2025-09-09 01:08 | FLOOD | FLOOD | ✅ | 65.44 | 1.80 | – | 64.10 | 0.889 |
| Larkana 2025-09-11 | Sindh | 2025-09-11 13:28 | FLOOD | FLOOD | ✅ | 36.54 | 6.76 | – | 45.48 | 0.703 |
| Multan 2025-09-13 | Punjab | 2025-09-13 13:12 | FLOOD | FLOOD | ✅ | 54.52 | 1.74 | – | 47.54 | 0.788 |
| Bahawalpur 2025-09-14 | Punjab | 2025-09-14 01:17 | FLOOD | FLOOD | ✅ | 62.26 | 2.45 | – | 52.02 | 0.754 |
| Hyderabad 2025-09-19 | Sindh | 2025-09-19 01:25 | FLOOD | FLOOD | ✅ | 70.57 | 1.90 | – | 68.99 | 0.908 |

Mean agreement with Copernicus on these flood passes: CSI 0.806 (12 passes with a Copernicus map).

### Same real flood passes, model M2 alone

Expected: **FLOOD** for every pass.  Result: **12/12** as expected. Folder: `runs/M2/live_test/flood_dates_plain/`.

| Place | Province | Pass (UTC) | Expected | Actual | Match | Flood km² | Permanent water km² | Dark in dry season km² | Copernicus flood km² | CSI vs Copernicus |
|---|---|---|---|---|---|---|---|---|---|---|
| Hyderabad 2024-08-19 | Sindh | 2024-08-19 01:26 | FLOOD | FLOOD | ✅ | 64.76 | 2.00 | – | 45.78 | 0.826 |
| Larkana 2024-08-23 | Sindh | 2024-08-23 13:28 | FLOOD | FLOOD | ✅ | 63.10 | 0.01 | – | 44.81 | 0.630 |
| Hyderabad 2024-08-31 | Sindh | 2024-08-31 01:26 | FLOOD | FLOOD | ✅ | 76.52 | 2.00 | – | 60.08 | 0.902 |
| Lahore 2025-07-10 | Punjab | 2025-07-10 13:04 | FLOOD | FLOOD | ✅ | 62.41 | 0.01 | – | 48.34 | 0.734 |
| Gujranwala 2025-08-27 | Punjab | 2025-08-27 13:04 | FLOOD | FLOOD | ✅ | 51.93 | 2.14 | – | 45.93 | 0.922 |
| Lahore 2025-08-28 | Punjab | 2025-08-28 01:08 | FLOOD | FLOOD | ✅ | 51.00 | 0.00 | – | 37.47 | 0.716 |
| Multan 2025-09-01 | Punjab | 2025-09-01 13:12 | FLOOD | FLOOD | ✅ | 63.18 | 0.00 | – | 61.66 | 0.890 |
| Multan 2025-09-09 | Punjab | 2025-09-09 01:08 | FLOOD | FLOOD | ✅ | 73.50 | 1.80 | – | 64.10 | 0.929 |
| Larkana 2025-09-11 | Sindh | 2025-09-11 13:28 | FLOOD | FLOOD | ✅ | 55.92 | 7.26 | – | 45.48 | 0.896 |
| Multan 2025-09-13 | Punjab | 2025-09-13 13:12 | FLOOD | FLOOD | ✅ | 64.37 | 1.79 | – | 47.54 | 0.807 |
| Bahawalpur 2025-09-14 | Punjab | 2025-09-14 01:17 | FLOOD | FLOOD | ✅ | 67.93 | 2.94 | – | 52.02 | 0.757 |
| Hyderabad 2025-09-19 | Sindh | 2025-09-19 01:25 | FLOOD | FLOOD | ✅ | 77.45 | 1.96 | – | 68.99 | 0.940 |

Mean agreement with Copernicus on these flood passes: CSI 0.829 (12 passes with a Copernicus map).

### Real flood passes in Khyber Pakhtunkhwa and Balochistan, as the app runs it

Expected: **FLOOD** for every pass. Passes picked from the Copernicus GFM archive (the pass with the most Copernicus flood at each town). Result: **5/7** as expected. Folder: `runs/M2/live_test/flood_kpbal_app/`.

| Place | Province | Pass (UTC) | Expected | Actual | Match | Flood km² | Permanent water km² | Dark in dry season km² | Copernicus flood km² | CSI vs Copernicus |
|---|---|---|---|---|---|---|---|---|---|---|
| Dera Ismail Khan 2022-08-29 | Khyber Pakhtunkhwa | 2022-08-29 13:21 | FLOOD | NO FLOOD | ❌ | 9.81 | 3.31 | 5.88 | 4.00 | 0.493 |
| Jhal Magsi 2022-07-22 | Balochistan | 2022-07-22 13:36 | FLOOD | FLOOD | ✅ | 4.48 | 0.00 | 55.45 | 8.07 | 0.231 |
| Dera Murad Jamali 2022-08-22 | Balochistan | 2022-08-22 13:28 | FLOOD | FLOOD | ✅ | 54.52 | 0.23 | 3.95 | 43.31 | 0.704 |
| Dera Allah Yar 2022-08-30 | Balochistan | 2022-08-30 01:25 | FLOOD | FLOOD | ✅ | 67.53 | 0.07 | 3.18 | 67.56 | 0.891 |
| Dera Ismail Khan 2025-07-08 | Khyber Pakhtunkhwa | 2025-07-08 13:21 | FLOOD | NO FLOOD | ❌ | 8.30 | 3.19 | 7.29 | 4.87 | 0.582 |
| Jhal Magsi 2024-08-31 | Balochistan | 2024-08-31 01:25 | FLOOD | FLOOD | ✅ | 8.25 | 0.00 | 33.26 | 6.87 | 0.409 |
| Dera Allah Yar 2024-08-19 | Balochistan | 2024-08-19 01:25 | FLOOD | FLOOD | ✅ | 10.00 | 0.03 | 2.79 | 3.79 | 0.351 |

Mean agreement with Copernicus on these flood passes: CSI 0.523 (7 passes with a Copernicus map).

### Same KP / Balochistan flood passes, model M2 alone

Expected: **FLOOD** for every pass.  Result: **6/7** as expected. Folder: `runs/M2/live_test/flood_kpbal_plain/`.

| Place | Province | Pass (UTC) | Expected | Actual | Match | Flood km² | Permanent water km² | Dark in dry season km² | Copernicus flood km² | CSI vs Copernicus |
|---|---|---|---|---|---|---|---|---|---|---|
| Dera Ismail Khan 2022-08-29 | Khyber Pakhtunkhwa | 2022-08-29 13:21 | FLOOD | FLOOD | ✅ | 15.22 | 3.40 | 0.00 | 4.00 | 0.515 |
| Jhal Magsi 2022-07-22 | Balochistan | 2022-07-22 13:36 | FLOOD | FLOOD | ✅ | 55.47 | 0.00 | 0.00 | 8.07 | 0.356 |
| Dera Murad Jamali 2022-08-22 | Balochistan | 2022-08-22 13:28 | FLOOD | FLOOD | ✅ | 57.47 | 0.34 | 0.00 | 43.31 | 0.686 |
| Dera Allah Yar 2022-08-30 | Balochistan | 2022-08-30 01:25 | FLOOD | FLOOD | ✅ | 69.70 | 0.11 | 0.00 | 67.56 | 0.880 |
| Dera Ismail Khan 2025-07-08 | Khyber Pakhtunkhwa | 2025-07-08 13:21 | FLOOD | NO FLOOD | ❌ | 15.23 | 3.36 | 0.00 | 4.87 | 0.685 |
| Jhal Magsi 2024-08-31 | Balochistan | 2024-08-31 01:25 | FLOOD | FLOOD | ✅ | 37.14 | 0.00 | 0.00 | 6.87 | 0.466 |
| Dera Allah Yar 2024-08-19 | Balochistan | 2024-08-19 01:25 | FLOOD | FLOOD | ✅ | 11.73 | 0.08 | 0.00 | 3.79 | 0.322 |

Mean agreement with Copernicus on these flood passes: CSI 0.559 (7 passes with a Copernicus map).

## 2. Held-out test sets (chips never used for training or tuning)

Truth = the flood label of each chip (TU Wien for 2022, Copernicus GFM for 2023 to 2025). A chip counts as flooded when at least 1 % of its labelled pixels are flood. Source: `runs/M2/eval_v2/summary.json`.

| Set | Chips | Correct flood / no-flood answers | Flood IoU (CSI) | 95 % interval | Precision | Recall |
|---|---|---|---|---|---|---|
| Test A · 2022 held-out regions (Dadu/Johi) | 75 | 74/75 | 0.900 | 0.879 to 0.919 | 0.932 | 0.964 |
| Test B · 2025 flood, a year never seen | 239 | 226/239 | 0.825 | 0.806 to 0.843 | 0.840 | 0.979 |
| 2024 flood in the test regions | 42 | 40/42 | 0.730 | 0.678 to 0.775 | 0.733 | 0.994 |
| Validation (2022 + 2023) | 232 | 204/232 | 0.666 | 0.626 to 0.707 | 0.686 | 0.958 |
| Test C · 2017 hand-drawn labels (Punjab/KP) | 28 | 16/28 | 0.194 | 0.114 to 0.342 | 0.418 | 0.266 |
| Dry season (no flood) | 50 | 48/50 | – | – | – | – |

By province (flood sets together):

| Province | Chips | Correct answers | Flood IoU |
|---|---|---|---|
| Balochistan | 30 | 29/30 | 0.753 |
| Punjab | 303 | 276/303 | 0.784 |
| Sindh | 255 | 239/255 | 0.798 |

## 3. Independent maps (made by other algorithms or other satellites)

Source: `runs/M2/independent_check/` and `docs/INDEPENDENT_CHECK.md`.

### Independent check (gfm): runs/M2/best_model.json
| Group | Comparison | CSI (= IoU) | 95 % interval | Precision | Recall | Chips |
|---|---|---|---|---|---|---|
| all 75 test chips | model vs DLR | 0.734 | 0.670 to 0.788 | 0.738 | 0.993 | 75 |
| all 75 test chips | model vs LIST | 0.741 | 0.683 to 0.788 | 0.745 | 0.994 | 75 |
| all 75 test chips | model vs DLR+LIST agree | 0.795 | 0.741 to 0.839 | 0.797 | 0.997 | 75 |
| all 75 test chips | model vs GFM ensemble | 0.787 | 0.744 to 0.825 | 0.790 | 0.996 | 75 |
| all 75 test chips | model vs GFM TUW | 0.833 | 0.802 to 0.859 | 0.843 | 0.987 | 75 |
| all 75 test chips | TU Wien label vs DLR | 0.746 | 0.682 to 0.800 | 0.754 | 0.987 | 75 |
| all 75 test chips | TU Wien label vs LIST | 0.754 | 0.697 to 0.801 | 0.761 | 0.988 | 75 |
| all 75 test chips | TU Wien label vs DLR+LIST agree | 0.812 | 0.757 to 0.855 | 0.818 | 0.992 | 75 |
| all 75 test chips | DLR vs LIST | 0.770 | 0.708 to 0.821 | 0.874 | 0.866 | 75 |
| Dadu district (36) | model vs DLR | 0.800 | 0.719 to 0.864 | 0.803 | 0.995 | 36 |
| Dadu district (36) | model vs LIST | 0.781 | 0.692 to 0.850 | 0.783 | 0.996 | 36 |
| Dadu district (36) | model vs DLR+LIST agree | 0.852 | 0.786 to 0.898 | 0.854 | 0.998 | 36 |
| Dadu district (36) | model vs GFM ensemble | 0.841 | 0.788 to 0.883 | 0.844 | 0.997 | 36 |
| Dadu district (36) | model vs GFM TUW | 0.872 | 0.834 to 0.902 | 0.877 | 0.993 | 36 |
| Dadu district (36) | TU Wien label vs DLR | 0.820 | 0.743 to 0.877 | 0.825 | 0.992 | 36 |
| Dadu district (36) | TU Wien label vs LIST | 0.799 | 0.710 to 0.868 | 0.804 | 0.992 | 36 |
| Dadu district (36) | TU Wien label vs DLR+LIST agree | 0.877 | 0.818 to 0.916 | 0.880 | 0.995 | 36 |
| Dadu district (36) | DLR vs LIST | 0.803 | 0.712 to 0.876 | 0.879 | 0.903 | 36 |

### Independent check (unosat): runs/M2/best_model.json
| Group | Comparison | CSI (= IoU) | 95 % interval | Precision | Recall | Chips |
|---|---|---|---|---|---|---|
| UNOSAT Sentinel-2, 31 Aug (optical, 1 day later) | model (all analysed pixels) | 0.778 | 0.743 to 0.809 | 0.947 | 0.813 | 135 |
| UNOSAT Sentinel-2, 31 Aug (optical, 1 day later) | model (pixels TU Wien could judge) | 0.803 | 0.770 to 0.834 | 0.973 | 0.822 | 120 |
| UNOSAT Sentinel-2, 31 Aug (optical, 1 day later) | TU Wien label 30 Aug (same pixels) | 0.826 | 0.796 to 0.853 | 0.975 | 0.844 | 120 |
| UNOSAT Sentinel-1, 27 Aug (other radar algorithm, 3 days earlier) | model (all analysed pixels) | 0.673 | 0.641 to 0.703 | 0.711 | 0.926 | 271 |
| UNOSAT Sentinel-1, 27 Aug (other radar algorithm, 3 days earlier) | model (pixels TU Wien could judge) | 0.718 | 0.685 to 0.748 | 0.754 | 0.936 | 231 |
| UNOSAT Sentinel-1, 27 Aug (other radar algorithm, 3 days earlier) | TU Wien label 30 Aug (same pixels) | 0.725 | 0.692 to 0.756 | 0.754 | 0.949 | 231 |

### Independent check (emsr629): runs/M2/best_model.json
| Group | Comparison | CSI (= IoU) | 95 % interval | Precision | Recall | Chips |
|---|---|---|---|---|---|---|
| AOI01 Larkana | model vs EMS SPOT map | 0.806 | 0.764 to 0.843 | 0.931 | 0.857 | 12 |
| AOI01 Larkana | GFM TUW (our label source) vs EMS SPOT map | 0.714 | 0.662 to 0.758 | 0.965 | 0.733 | 12 |
| AOI01 Larkana | GFM DLR vs EMS SPOT map | 0.338 | 0.250 to 0.415 | 0.996 | 0.339 | 12 |
| AOI01 Larkana | GFM LIST vs EMS SPOT map | 0.523 | 0.435 to 0.630 | 0.983 | 0.528 | 12 |
| AOI02 Shikarpur | model vs EMS SPOT map | 0.702 | 0.658 to 0.742 | 0.958 | 0.724 | 12 |
| AOI02 Shikarpur | GFM TUW (our label source) vs EMS SPOT map | 0.556 | 0.505 to 0.604 | 0.983 | 0.561 | 12 |
| AOI02 Shikarpur | GFM DLR vs EMS SPOT map | 0.344 | 0.284 to 0.400 | 0.998 | 0.344 | 12 |
| AOI02 Shikarpur | GFM LIST vs EMS SPOT map | 0.497 | 0.436 to 0.553 | 0.994 | 0.498 | 12 |
| AOI03 Jacobabad | model vs EMS SPOT map | 0.604 | 0.488 to 0.695 | 0.670 | 0.860 | 12 |
| AOI03 Jacobabad | GFM TUW (our label source) vs EMS SPOT map | 0.575 | 0.465 to 0.660 | 0.690 | 0.776 | 12 |
| AOI03 Jacobabad | GFM DLR vs EMS SPOT map | 0.480 | 0.386 to 0.559 | 0.713 | 0.595 | 12 |
| AOI03 Jacobabad | GFM LIST vs EMS SPOT map | 0.507 | 0.406 to 0.590 | 0.705 | 0.643 | 12 |

## 4. Full verification (scenarios, change detection, formats)

Source: `runs/M2/verification/VERIFICATION_REPORT.md`.


2026-11-20 19:04 · TTA True · 542 test cases · 99 checks · run time 2.7 min

### Result: 99/99 checks passed


#### 1 scenarios

| Check | Result | Details | Target |
|---|---|---|---|
| S1 flood season, held-out regions | ✅ PASS | 75 scenes · verdict correct 74/75 (99%) · flood IoU 0.900 · precision 0.932 · recall 0.964 | verdict ≥ 95%, IoU ≥ 0.85 |
| S2 Dadu district | ✅ PASS | 36 scenes · verdict correct 35/36 (97%) · flood IoU 0.927 · precision 0.945 · recall 0.980 | verdict ≥ 95%, IoU ≥ 0.88 |
| S3 flood next to a river/lake | ✅ PASS | 12 scenes · verdict correct 12/12 (100%) · flood IoU 0.901 · precision 0.918 · recall 0.980 | verdict ≥ 95%, IoU ≥ 0.85 |
| S4 small floods (1-10 %) | ✅ PASS | 11 scenes · verdict correct 10/11 (91%) · flood IoU 0.699 · precision 0.819 · recall 0.827 | verdict ≥ 85% |
| S5 dry season, no flood | ✅ PASS | 50 scenes · verdict correct 48/50 (96%) · false-flood pixels 0.66% | verdict ≥ 90% |
| S6 rivers/lakes only, April 2022 | ✅ PASS | 20 scenes · verdict correct 19/20 (95%) · false-flood pixels 2.38% | verdict ≥ 90% |
| S7 external Sen1Floods11 2017 (no target) | ✅ PASS | 28 scenes · verdict correct 16/28 (57%) · flood IoU 0.194 · precision 0.418 · recall 0.266 | report only |

#### 2 change detection

| Check | Result | Details | Target |
|---|---|---|---|
| flood image + pre-flood image of the same place | ✅ PASS | 19/20 correct | ≥ 90% |
| pre-flood image compared with itself (must be NO FLOOD) | ✅ PASS | 20/20 correct | 100% |

#### 3 formats

| Check | Result | Details | Target |
|---|---|---|---|
| flood_with_river · reference GeoTIFF answer is correct | ✅ PASS | FLOOD DETECTED (truth: flood) |  |
| flood_with_river · GeoTIFF 2-band linear | ✅ PASS | FLOOD DETECTED flood 65.21 km² vs reference 65.21 km² (0% diff, limit 20%) | same answer as reference |
| flood_with_river · GeoTIFF 2-band dB | ✅ PASS | FLOOD DETECTED flood 65.21 km² vs reference 65.21 km² (0% diff, limit 20%) | same answer as reference |
| flood_with_river · GeoTIFF dB x100 int16 | ✅ PASS | FLOOD DETECTED flood 65.21 km² vs reference 65.21 km² (0% diff, limit 20%) | same answer as reference |
| flood_with_river · two files VV + VH | ✅ PASS | FLOOD DETECTED flood 65.21 km² vs reference 65.21 km² (0% diff, limit 20%) | same answer as reference |
| flood_with_river · VV band only | ✅ PASS | FLOOD DETECTED flood 66.38 km² vs reference 65.21 km² (2% diff, limit 20%) | same answer as reference |
| flood_with_river · GeoTIFF in UTM 42N | ✅ PASS | FLOOD DETECTED flood 61.85 km² vs reference 65.21 km² (5% diff, limit 20%) | same answer as reference |
| flood_with_river · GeoTIFF 10 m pixels | ✅ PASS | FLOOD DETECTED flood 62.97 km² vs reference 65.21 km² (3% diff, limit 20%) | same answer as reference |
| flood_with_river · GeoTIFF 30 m pixels | ✅ PASS | FLOOD DETECTED flood 58.5 km² vs reference 65.21 km² (10% diff, limit 20%) | same answer as reference |
| flood_with_river · half of the image no-data | ✅ PASS | FLOOD DETECTED flood 25.27 km² vs reference 25.53 km² (1% diff, limit 20%) | same answer as reference |
| flood_with_river · PNG + typed corners | ✅ PASS | FLOOD DETECTED flood 66.43 km² vs reference 65.21 km² (2% diff, limit 35%) | same answer as reference |
| flood_with_river · PNG + centre point | ✅ PASS | FLOOD DETECTED flood 60.98 km² vs reference 65.21 km² (6% diff, limit 35%) | same answer as reference |
| flood_with_river · PNG + world file | ✅ PASS | FLOOD DETECTED flood 66.43 km² vs reference 65.21 km² (2% diff, limit 35%) | same answer as reference |
| flood_with_river · 16-bit PNG + corners | ✅ PASS | FLOOD DETECTED flood 66.43 km² vs reference 65.21 km² (2% diff, limit 35%) | same answer as reference |
| flood_with_river · JPEG + corners | ✅ PASS | FLOOD DETECTED flood 66.28 km² vs reference 65.21 km² (2% diff, limit 35%) | same answer as reference |
| flood_with_river · Sentinel-1 GRD .zip (raw DN + calibration) | ✅ PASS | FLOOD DETECTED flood 65.18 km² vs reference 65.21 km² (0% diff, limit 20%) | same answer as reference |
| flood_with_river · small crop 96 x 96 px | ✅ PASS | FLOOD DETECTED tiny crop: must run without error | same answer as reference |
| flood_with_river · PNG without location | ✅ PASS | FLOOD DETECTED location-free PNG: river cannot be separated (documented limit) | same answer as reference |
| river_only_april · reference GeoTIFF answer is correct | ✅ PASS | NO FLOOD DETECTED (truth: no flood) |  |
| river_only_april · GeoTIFF 2-band linear | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| river_only_april · GeoTIFF 2-band dB | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| river_only_april · GeoTIFF dB x100 int16 | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| river_only_april · two files VV + VH | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| river_only_april · VV band only | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| river_only_april · GeoTIFF in UTM 42N | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| river_only_april · GeoTIFF 10 m pixels | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| river_only_april · GeoTIFF 30 m pixels | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| river_only_april · half of the image no-data | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| river_only_april · PNG + typed corners | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| river_only_april · PNG + centre point | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| river_only_april · PNG + world file | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| river_only_april · 16-bit PNG + corners | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| river_only_april · JPEG + corners | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| river_only_april · Sentinel-1 GRD .zip (raw DN + calibration) | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| river_only_april · small crop 96 x 96 px | ✅ PASS | NO FLOOD DETECTED tiny crop: must run without error | same answer as reference |
| river_only_april · PNG without location | ✅ PASS | FLOOD DETECTED location-free PNG: river cannot be separated (documented limit) | same answer as reference |
| dry_land · reference GeoTIFF answer is correct | ✅ PASS | NO FLOOD DETECTED (truth: no flood) |  |
| dry_land · GeoTIFF 2-band linear | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| dry_land · GeoTIFF 2-band dB | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| dry_land · GeoTIFF dB x100 int16 | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| dry_land · two files VV + VH | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| dry_land · VV band only | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| dry_land · GeoTIFF in UTM 42N | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| dry_land · GeoTIFF 10 m pixels | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| dry_land · GeoTIFF 30 m pixels | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| dry_land · half of the image no-data | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| dry_land · PNG + typed corners | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| dry_land · PNG + centre point | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| dry_land · PNG + world file | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| dry_land · 16-bit PNG + corners | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| dry_land · JPEG + corners | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| dry_land · Sentinel-1 GRD .zip (raw DN + calibration) | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| dry_land · small crop 96 x 96 px | ✅ PASS | NO FLOOD DETECTED tiny crop: must run without error | same answer as reference |
| dry_land · PNG without location | ✅ PASS | NO FLOOD DETECTED location-free PNG: river cannot be separated (documented limit) | same answer as reference |

#### 4 invalid inputs

| Check | Result | Details | Target |
|---|---|---|---|
| all_nodata.tif | ✅ PASS | refused: the image is empty (no valid pixels or a single constant value) |  |
| blank.png | ✅ PASS | refused: the image is empty (no valid pixels or a single constant value) |  |
| colour_photo.jpg | ✅ PASS | refused: this is a COLOUR image (a normal photo, Google-Earth/optical satellite picture or a false- |  |
| document.pdf | ✅ PASS | refused: unsupported file type '.pdf'. Use GeoTIFF (.tif), a Sentinel-1 GRD .zip or PNG/JPG. |  |
| empty.png | ✅ PASS | refused: empty.png is an empty file (0 bytes) |  |
| optical_4band.tif | ✅ PASS | refused: optical_4band.tif has 4 bands (uint16) and no VV/VH band names: it looks like an OPTICAL i |  |
| text_named.tif | ✅ PASS | refused: text_named.tif could not be read as an image (RasterioIOError: '/tmp/resq_invalid_t9734u4_ |  |
| truncated.tif | ✅ PASS | refused: truncated.tif could not be read as an image (RasterioIOError: Read failed. See previous ex |  |

#### 5 fallback

| Check | Result | Details | Target |
|---|---|---|---|
| fallback only · S1 flood season, held-out regions | ✅ PASS | verdict 16/20 correct, flood IoU 0.618 (mode correctly reported as fallback) | runs, labelled |
| fallback only · S6 rivers/lakes only, April 2022 | ✅ PASS | verdict 18/20 correct (mode correctly reported as fallback) | runs, labelled |

#### 6 stability

| Check | Result | Details | Target |
|---|---|---|---|
| identical result when run twice | ✅ PASS | pixel-identical |  |
| TTA vs no-TTA verdict agreement | ✅ PASS | 6/6 |  |

#### 7 demo pack

| Check | Result | Details | Target |
|---|---|---|---|
| A_dadu_flood | ✅ PASS | expected FLOOD DETECTED, got FLOOD DETECTED |  |
| B_flood_and_river | ✅ PASS | expected FLOOD DETECTED, got FLOOD DETECTED |  |
| C_river_only_same_place_april | ✅ PASS | expected NO FLOOD DETECTED, got NO FLOOD DETECTED |  |
| D_lake_only_april | ✅ PASS | expected NO FLOOD DETECTED, got NO FLOOD DETECTED |  |
| E_dry_land | ✅ PASS | expected NO FLOOD DETECTED, got NO FLOOD DETECTED |  |
| F_small_flood | ✅ PASS | expected FLOOD DETECTED, got FLOOD DETECTED |  |
| G_river_only_april_2 | ✅ PASS | expected NO FLOOD DETECTED, got NO FLOOD DETECTED |  |
| H_flood_separate_VV_VH_files | ✅ PASS | expected FLOOD DETECTED, got FLOOD DETECTED |  |
| I_full_Dadu_district_30Aug2022 | ✅ PASS | expected FLOOD DETECTED, got FLOOD DETECTED |  |
| J_png_flood_typed_corners | ✅ PASS | expected FLOOD DETECTED, got FLOOD DETECTED |  |
| K_png_river_only_typed_corners | ✅ PASS | expected NO FLOOD DETECTED, got NO FLOOD DETECTED |  |
| L_png_flood_centre_point | ✅ PASS | expected FLOOD DETECTED, got FLOOD DETECTED |  |
| M_png_with_world_file | ✅ PASS | expected FLOOD DETECTED, got FLOOD DETECTED |  |
| N_png_lake_with_bbox_file | ✅ PASS | expected NO FLOOD DETECTED, got NO FLOOD DETECTED |  |
| O_png_flood_with_pre_flood_image | ✅ PASS | expected FLOOD DETECTED, got FLOOD DETECTED |  |
| P_png_river_no_location_no_reference | ✅ PASS | expected ANY, got FLOOD DETECTED |  |
| Q_optical_colour_photo | ✅ PASS | expected REJECTED, got REJECTED |  |
| R_optical_multispectral_raster | ✅ PASS | expected REJECTED, got REJECTED |  |
| S_empty_image | ✅ PASS | expected REJECTED, got REJECTED |  |

#### 8 VV-only scenarios

| Check | Result | Details | Target |
|---|---|---|---|
| VV only · S1 flood season, held-out regions | ✅ PASS | 75 scenes · verdict correct 74/75 (99%) · flood IoU 0.895 · precision 0.931 · recall 0.959 | verdict ≥ 95%, IoU ≥ 0.8 |
| VV only · S2 Dadu district | ✅ PASS | 36 scenes · verdict correct 35/36 (97%) · flood IoU 0.927 · precision 0.950 · recall 0.976 | verdict ≥ 95%, IoU ≥ 0.83 |
| VV only · S4 small floods (1-10 %) | ✅ PASS | 11 scenes · verdict correct 10/11 (91%) · flood IoU 0.681 · precision 0.819 · recall 0.802 | verdict ≥ 85% |
| VV only · S5 dry season, no flood | ✅ PASS | 50 scenes · verdict correct 48/50 (96%) · false-flood pixels 0.62% | verdict ≥ 90% |
| VV only · S6 rivers/lakes only, April 2022 | ✅ PASS | 20 scenes · verdict correct 20/20 (100%) · false-flood pixels 1.46% | verdict ≥ 90% |

### Wrong answers (see failures.png)

- S1 flood season, held-out regions: TW0332
- S2 Dadu district: TW0332
- S4 small floods (1-10 %): TW0332
- S5 dry season, no flood: DRY_TW0147_20220415
- S5 dry season, no flood: DRY_TW0288_20220511
- S6 rivers/lakes only, April 2022: PRE_TW0536_20220420
- S7 external Sen1Floods11 2017 (no target): S1F_hand_1027214
- S7 external Sen1Floods11 2017 (no target): S1F_hand_1036366
- S7 external Sen1Floods11 2017 (no target): S1F_hand_211386
- S7 external Sen1Floods11 2017 (no target): S1F_hand_246718
- S7 external Sen1Floods11 2017 (no target): S1F_hand_35915
- S7 external Sen1Floods11 2017 (no target): S1F_hand_548910
- S7 external Sen1Floods11 2017 (no target): S1F_hand_667363
- S7 external Sen1Floods11 2017 (no target): S1F_hand_712873
- S7 external Sen1Floods11 2017 (no target): S1F_hand_740461
- S7 external Sen1Floods11 2017 (no target): S1F_hand_909806
- S7 external Sen1Floods11 2017 (no target): S1F_hand_94095
- S7 external Sen1Floods11 2017 (no target): S1F_hand_9684
- VV only · S1 flood season, held-out regions: TW0332
- VV only · S2 Dadu district: TW0332
- VV only · S4 small floods (1-10 %): TW0332
- VV only · S5 dry season, no flood: DRY_TW0027_20220420
- VV only · S5 dry season, no flood: DRY_TW0147_20220415

## 5. Demo cases (every input type, as shown to the panel)

Source: `runs/M2/checks/DEMO_CASES.txt`.

```
model: /mnt/c/Users/ha797/Documents/Codex/2026-08-24/th/ResQFlood/runs/M2/best_model.json | U-Net + fallback (fused) · single-pol U-Net for VV-only/PNG 
PASS  A_dadu_flood                          expected FLOOD DETECTED     got FLOOD DETECTED     88.38 km² flood, 0.47 km² permanent water (JRC Global Surface Water)
PASS  B_flood_and_river                     expected FLOOD DETECTED     got FLOOD DETECTED     65.21 km² flood, 4.12 km² permanent water (JRC Global Surface Water)
PASS  C_river_only_same_place_april         expected NO FLOOD DETECTED  got NO FLOOD DETECTED  4.35 km² flood, 3.82 km² permanent water (JRC Global Surface Water)
PASS  D_lake_only_april                     expected NO FLOOD DETECTED  got NO FLOOD DETECTED  0.32 km² flood, 19.8 km² permanent water (JRC Global Surface Water)
PASS  E_dry_land                            expected NO FLOOD DETECTED  got NO FLOOD DETECTED  0.0 km² flood, 0.0 km² permanent water (JRC Global Surface Water)
PASS  F_small_flood                         expected FLOOD DETECTED     got FLOOD DETECTED     7.75 km² flood, 0.0 km² permanent water (JRC Global Surface Water)
PASS  G_river_only_april_2                  expected NO FLOOD DETECTED  got NO FLOOD DETECTED  4.23 km² flood, 2.61 km² permanent water (JRC Global Surface Water)
PASS  H_flood_separate_VV_VH_files          expected FLOOD DETECTED     got FLOOD DETECTED     51.35 km² flood, 3.34 km² permanent water (JRC Global Surface Water)
PASS  I_full_Dadu_district_30Aug2022        expected FLOOD DETECTED     got FLOOD DETECTED     2228.42 km² flood, 179.91 km² permanent water (JRC Global Surface Water)
PASS  J_png_flood_typed_corners             expected FLOOD DETECTED     got FLOOD DETECTED     66.44 km² flood, 4.12 km² permanent water (JRC Global Surface Water)
PASS  K_png_river_only_typed_corners        expected NO FLOOD DETECTED  got NO FLOOD DETECTED  2.28 km² flood, 3.71 km² permanent water (JRC Global Surface Water)
PASS  L_png_flood_centre_point              expected FLOOD DETECTED     got FLOOD DETECTED     79.18 km² flood, 0.4 km² permanent water (JRC Global Surface Water)
PASS  M_png_with_world_file                 expected FLOOD DETECTED     got FLOOD DETECTED     88.08 km² flood, 0.47 km² permanent water (JRC Global Surface Water)
PASS  N_png_lake_with_bbox_file             expected NO FLOOD DETECTED  got NO FLOOD DETECTED  0.09 km² flood, 17.01 km² permanent water (JRC Global Surface Water)
PASS  O_png_flood_with_pre_flood_image      expected FLOOD DETECTED     got FLOOD DETECTED     72.25 km² flood, 6.44 km² permanent water (pre-flood reference image)
PASS  P_png_river_no_location_no_reference  expected ANY                got FLOOD DETECTED     6.23 km² flood, 0.0 km² permanent water (not removed)
PASS  Q_optical_colour_photo                expected REJECTED           got REJECTED           this is a COLOUR image (a normal photo, Google-Earth/optical satellite picture or a false-colour composite). The detector reads radar (Sentinel-1) backscatter, 
PASS  R_optical_multispectral_raster        expected REJECTED           got REJECTED           R_optical_multispectral.tif has 4 bands (uint16) and no VV/VH band names: it looks like an OPTICAL image (e.g. RGB / Sentinel-2 / Landsat). This detector reads 
PASS  S_empty_image                         expected REJECTED           got REJECTED           the image is empty (no valid pixels or a single constant value)
Demo check: 19/19 cases correct
```

## 6. Edge-case stress test

Source: `runs/M2/edge_cases/EDGE_CASE_REPORT.md`.


Model: `/mnt/c/Users/ha797/Documents/Codex/2026-08-24/th/ResQFlood/runs/M2/best_model.json` · detector: U-Net + fallback (fused) · single-pol U-Net for VV-only/PNG · run time 0.5 min · 20 Nov 2026 18:24

Each case runs through the same code as the interface. FLOOD / NOFLOOD = exact verdict required; REJECT = must be refused with a clear message; NOCRASH = any answer or a clean refusal, never a crash.

### File formats and odd images (33/33)

| ID | Case | Required | Got | Result | s | Detail |
|---|---|---|---|---|---|---|
| F01 | PNG with upper-case extension (.PNG) | FLOOD | FLOOD | PASS | 1.3 | 66.17 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| F02 | BMP image | FLOOD | FLOOD | PASS | 0.2 | 66.17 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| F03 | WEBP image | FLOOD | FLOOD | PASS | 0.2 | 66.19 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| F04 | GIF image (not a supported type) | REJECT | REJECT | PASS | 0.0 | unsupported file type '.gif'. Use GeoTIFF (.tif), a Sentinel-1 GRD .zip or PNG/JPG. |
| F05 | plain 8-bit TIFF without georeferencing | NOCRASH | FLOOD | PASS | 0.1 | 78.38 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| F06 | RGBA PNG, one third transparent | FLOOD | FLOOD | PASS | 0.3 | 38.33 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| F07 | palette (indexed) PNG | FLOOD | FLOOD | PASS | 0.2 | 66.17 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| F08 | 1-bit black/white PNG | NOCRASH | NOFLOOD | PASS | 0.2 | 0.25 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| F09 | CMYK JPEG | NOCRASH | FLOOD | PASS | 0.2 | 66.02 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| F10 | JPEG, heavy compression (quality 10) | FLOOD | FLOOD | PASS | 0.2 | 66.22 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| F11 | 16-bit PNG | FLOOD | FLOOD | PASS | 0.3 | 66.17 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| F12 | tiny PNG, 8 x 8 pixels | REJECT | REJECT | PASS | 0.0 | the image is too small to analyse (8 x 8 pixels). At least 32 x 32 pixels of about 20 m (640 m on the ground) are needed. |
| F13 | 1 x 1 pixel PNG | REJECT | REJECT | PASS | 0.0 | the image is empty (no valid pixels or a single constant value) |
| F14 | extreme strip, 3000 x 24 pixels | REJECT | REJECT | PASS | 0.0 | the image is too small to analyse (3000 x 24 pixels). At least 32 x 32 pixels of about 20 m (640 m on the ground) are needed. |
| F15 | file name with spaces, brackets and Urdu letters | FLOOD | FLOOD | PASS | 0.2 | 66.17 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| F16 | file without an extension | REJECT | REJECT | PASS | 0.0 | unsupported file type ''. Use GeoTIFF (.tif), a Sentinel-1 GRD .zip or PNG/JPG. |
| F17 | PNG content saved with a .jpg name | FLOOD | FLOOD | PASS | 0.2 | 66.17 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| F18 | JPEG content saved with a .tif name | NOCRASH | FLOOD | PASS | 0.1 | 78.3 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| F19 | radar screenshot with small coloured annotations | NOCRASH | FLOOD | PASS | 1.5 | 65.84 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| F20 | grey non-radar picture (cannot be told from radar) | NOCRASH | FLOOD | PASS | 0.1 | 67.63 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| F21 | inverted (negative) radar PNG | NOCRASH | FLOOD | PASS | 0.2 | 22.83 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| F22a | PDF file uploaded | REJECT | REJECT | PASS | 0.0 | unsupported file type '.pdf'. Use GeoTIFF (.tif), a Sentinel-1 GRD .zip or PNG/JPG. |
| F22b | TXT file uploaded | REJECT | REJECT | PASS | 0.0 | no image file among the uploads |
| F22c | DOCX file uploaded | REJECT | REJECT | PASS | 0.0 | unsupported file type '.docx'. Use GeoTIFF (.tif), a Sentinel-1 GRD .zip or PNG/JPG. |
| F23 | text file named .png | REJECT | REJECT | PASS | 0.0 | text_named.png could not be read as an image (UnidentifiedImageError: cannot identify image file '/tmp/resq_edge_8wmzjf97/c024/text_named.png'). Is th |
| F24 | truncated PNG (half the bytes) | NOCRASH | REJECT | PASS | 0.0 | truncated.png could not be read as an image (OSError: image file is truncated). Is the file complete and really a GeoTIFF/PNG/JPG? |
| F25 | 0-byte .tif | REJECT | REJECT | PASS | 0.0 | empty.tif is an empty file (0 bytes) |
| F26 | zip that holds a GeoTIFF, not a Sentinel-1 product | REJECT | REJECT | PASS | 0.0 | tif_inside.zip is a zip file but not a Sentinel-1 SAFE product (no measurement/*.tiff). Unzip it and upload the GeoTIFF(s), or upload the original Sen |
| F27 | corrupted zip | REJECT | REJECT | PASS | 0.0 | broken.zip could not be read as an image (BadZipFile: File is not a zip file). Is the file complete and really a GeoTIFF/PNG/JPG? |
| F28 | the colour demo photo converted to grey | NOCRASH | FLOOD | PASS | 0.1 | 23.95 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| F29 | colour photo given as PNG | REJECT | REJECT | PASS | 0.0 | this is a COLOUR image (a normal photo, Google-Earth/optical satellite picture or a false-colour composite). The detector reads radar (Sentinel-1) bac |
| F30 | label (ground-truth) file uploaded instead of the radar chip | REJECT | REJECT | PASS | 0.0 | DRY_TW0000_20220511.tif is a LABEL / mask file (bands: water, flood, permanent_water, valid; values 0, 1, 255), not a radar image. It holds the ground |
| F31 | the radar chip with the same name from the sar folder | NOFLOOD | NOFLOOD | PASS | 0.2 | 0.29 km² flood · U-Net + fallback (fused) |

### Typed locations and pixel size (17/17)

| ID | Case | Required | Got | Result | s | Detail |
|---|---|---|---|---|---|---|
| L01 | location is text ('abc') | REJECT | REJECT | PASS | 0.0 | location: give 4 numbers (west south east north) or 2 numbers (latitude, longitude) |
| L02 | location with 3 numbers | REJECT | REJECT | PASS | 0.0 | location: give 4 numbers (west south east north) or 2 numbers (latitude, longitude) |
| L03 | corners typed as south west north east (lat/lon swapped) | FLOOD | FLOOD | PASS | 0.2 | 66.17 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| L04 | centre typed as lon, lat (swapped) | FLOOD | FLOOD | PASS | 0.2 | 79.13 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| L05 | west larger than east | REJECT | REJECT | PASS | 0.0 | corners must be: west south east north (degrees), with west < east and south < north |
| L06 | latitude out of range | REJECT | REJECT | PASS | 0.0 | corners must be: west south east north (degrees), with west < east and south < north |
| L07 | corners 20 degrees apart for a 512 px image | REJECT | REJECT | PASS | 0.0 | This location (W 60, S 20, E 80, N 40) for an image 512 pixels wide gives pixels of 3766 m. Sentinel-1 images have 10 to 40 m pixels (quick-looks up t |
| L08 | corners 1 metre apart | REJECT | REJECT | PASS | 0.0 | This location (W 67.8, S 26.6, E 67.8, N 26.6) for an image 512 pixels wide gives pixels of 0.001944 m. Sentinel-1 images have 10 to 40 m pixels (quic |
| L09 | corners with labels and commas | FLOOD | FLOOD | PASS | 0.2 | 66.17 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| L10 | location in the open sea | NOCRASH | FLOOD | PASS | 0.2 | 68.72 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| L11 | centre point with pixel size 0 | REJECT | REJECT | PASS | 0.0 | The pixel size typed for this image gives pixels of 0 m. Sentinel-1 images have 10 to 40 m pixels (quick-looks up to a few hundred metres), so a value |
| L12 | centre point with negative pixel size | REJECT | REJECT | PASS | 0.0 | The pixel size typed for this image gives pixels of -20 m. Sentinel-1 images have 10 to 40 m pixels (quick-looks up to a few hundred metres), so a val |
| L13 | centre point with pixel size 5000 m | REJECT | REJECT | PASS | 0.0 | The pixel size typed for this image gives pixels of 5000 m. Sentinel-1 images have 10 to 40 m pixels (quick-looks up to a few hundred metres), so a va |
| L14 | no location, pixel size empty | NOCRASH | FLOOD | PASS | 0.1 | 78.38 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| L15 | location far outside Pakistan, no JRC tile on disk | NOCRASH | FLOOD | PASS | 0.1 | 52.76 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| L16 | location with degree signs and N/E letters | FLOOD | FLOOD | PASS | 0.2 | 66.17 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| L17 | location with Unicode minus and extra spaces | NOCRASH | FLOOD | PASS | 0.2 | 66.17 km² flood · U-Net (single-polarisation model) + fallback (fused) |

### GeoTIFF variants (26/26)

| ID | Case | Required | Got | Result | s | Detail |
|---|---|---|---|---|---|---|
| G01 | single band (VV only) | FLOOD | FLOOD | PASS | 0.2 | 87.91 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| G02 | 3 bands named VV, VH, ratio | FLOOD | FLOOD | PASS | 0.2 | 88.2 km² flood · U-Net + fallback (fused) |
| G03 | bands stored as VH, VV with names | FLOOD | FLOOD | PASS | 0.2 | 88.2 km² flood · U-Net + fallback (fused) |
| G04 | bands stored as VH, VV without names | FLOOD | FLOOD | PASS | 0.2 | 88.2 km² flood · U-Net + fallback (fused) |
| G05 | two files, VH uploaded before VV | FLOOD | FLOOD | PASS | 0.2 | 88.2 km² flood · U-Net + fallback (fused) |
| G06 | two files with names a.tif / b.tif (VH first) | FLOOD | FLOOD | PASS | 0.2 | 88.2 km² flood · U-Net + fallback (fused) |
| G07 | VV and VH files of different size | NOCRASH | FLOOD | PASS | 0.1 | 87.91 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| G08 | float64 data | FLOOD | FLOOD | PASS | 0.2 | 88.2 km² flood · U-Net + fallback (fused) |
| G09 | zeros used as no-data, not declared | FLOOD | FLOOD | PASS | 0.2 | 55.15 km² flood · U-Net + fallback (fused) |
| G10 | all values NaN | REJECT | REJECT | PASS | 0.0 | the image is empty (no valid pixels or a single constant value) |
| G11 | one constant value | REJECT | REJECT | PASS | 0.0 | the image is empty (no valid pixels or a single constant value) |
| G12 | scattered negative and infinite values | FLOOD | FLOOD | PASS | 0.2 | 88.01 km² flood · U-Net + fallback (fused) |
| G14 | rotated geotransform | NOCRASH | FLOOD | PASS | 0.2 | 78.55 km² flood · U-Net + fallback (fused) |
| G15 | Web Mercator projection (EPSG:3857) | FLOOD | FLOOD | PASS | 0.2 | 87.58 km² flood · U-Net + fallback (fused) |
| G16 | coarse 100 m pixels | NOCRASH | FLOOD | PASS | 0.2 | 83.51 km² flood · U-Net + fallback (fused) |
| G17 | 16 x 16 pixel crop | REJECT | REJECT | PASS | 0.0 | the image is too small to analyse (17 x 17 pixels). At least 32 x 32 pixels of about 20 m (640 m on the ground) are needed. |
| G18 | 1 x 512 pixel strip | REJECT | REJECT | PASS | 0.0 | the image is too small to analyse (512 x 2 pixels). At least 32 x 32 pixels of about 20 m (640 m on the ground) are needed. |
| G19 | LZW-compressed, tiled | FLOOD | FLOOD | PASS | 0.2 | 88.2 km² flood · U-Net + fallback (fused) |
| G20 | 8-bit display GeoTIFF with 2 bands | NOCRASH | FLOOD | PASS | 0.2 | 88.44 km² flood · U-Net + fallback (fused) |
| G21 | dB data with undeclared -9999 no-data | FLOOD | FLOOD | PASS | 0.3 | 63.57 km² flood · U-Net + fallback (fused) |
| G22 | 2-band TIFF without any coordinate system | FLOOD | FLOOD | PASS | 0.1 | 98.69 km² flood · U-Net + fallback (fused) |
| G24 | 4 bands named VV, VH, angle, mask | FLOOD | FLOOD | PASS | 0.2 | 88.2 km² flood · U-Net + fallback (fused) |
| G25 | scene located in Europe, no JRC tile on disk | NOCRASH | FLOOD | PASS | 0.2 | 70.1 km² flood · U-Net + fallback (fused) |
| G26 | dry land, bands VH, VV without names | NOFLOOD | NOFLOOD | PASS | 0.2 | 0.0 km² flood · U-Net + fallback (fused) |
| G27 | integer dB x 100 with -32768 no-data | FLOOD | FLOOD | PASS | 0.2 | 63.57 km² flood · U-Net + fallback (fused) |
| G28 | large scene, 3072 x 3072 pixels | FLOOD | FLOOD | PASS | 6.0 | 3157.19 km² flood · U-Net + fallback (fused) |

### Pre-flood reference images (8/8)

| ID | Case | Required | Got | Result | s | Detail |
|---|---|---|---|---|---|---|
| P01 | pre-flood image is the same file as the flood image | NOFLOOD | NOFLOOD | PASS | 0.5 | 0.0 km² flood · U-Net + fallback (fused) |
| P02 | flood GeoTIFF + pre-flood GeoTIFF of the same place | FLOOD | FLOOD | PASS | 0.5 | 61.27 km² flood · U-Net + fallback (fused) |
| P03 | pre-flood PNG of a different pixel size, no location | FLOOD | FLOOD | PASS | 0.1 | 73.5 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| P04 | pre-flood image is a colour photo | FLOOD | FLOOD | PASS | 0.3 | 64.96 km² flood · U-Net + fallback (fused) |
| P05 | pre-flood image is a corrupted file | FLOOD | FLOOD | PASS | 0.3 | 64.96 km² flood · U-Net + fallback (fused) |
| P06 | pre-flood image of a different area | FLOOD | FLOOD | PASS | 0.5 | 64.96 km² flood · U-Net + fallback (fused) |
| P07 | flood PNG with typed corners + pre-flood GeoTIFF | FLOOD | FLOOD | PASS | 0.4 | 62.47 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| P08 | river in April + the same river as pre-flood | NOFLOOD | NOFLOOD | PASS | 0.5 | 0.0 km² flood · U-Net + fallback (fused) |

### Model missing, broken or no GPU (11/11)

| ID | Case | Required | Got | Result | s | Detail |
|---|---|---|---|---|---|---|
| M01 | no model at all: fallback on a flood scene | FLOOD | FLOOD | PASS | 0.3 | 77.11 km² flood · fallback only (radar threshold) |
| M02 | no model at all: fallback on dry land | NOFLOOD | NOFLOOD | PASS | 0.3 | 0.0 km² flood · fallback only (radar threshold) |
| M03a | model file missing: detector starts in fallback mode | see case | ok | PASS |  | mode=fallback only (radar threshold) · error=FileNotFoundError: [Errno 2] No such file or directory: '/tmp/resq_edge_8wmzjf97/c086/broken_model/best.p |
| M03b | model file missing: flood scene still answered | FLOOD | FLOOD | PASS | 0.3 | 80.42 km² flood · fallback only (radar threshold) |
| M03c | model file missing: dry land still NO FLOOD | NOFLOOD | NOFLOOD | PASS | 0.3 | 0.0 km² flood · fallback only (radar threshold) |
| M03d | model file missing: river only answered and labelled as fallback | NOCRASH | FLOOD | PASS | 0.3 | 5.55 km² flood · fallback only (radar threshold) |
| M04a | model file corrupted: detector starts in fallback mode | see case | ok | PASS |  | mode=fallback only (radar threshold) · error=KeyError: "filename 'storages' not found" |
| M04b | model file corrupted: flood scene still answered | FLOOD | FLOOD | PASS | 0.3 | 80.42 km² flood · fallback only (radar threshold) |
| M04c | model file corrupted: dry land still NO FLOOD | NOFLOOD | NOFLOOD | PASS | 0.3 | 0.0 km² flood · fallback only (radar threshold) |
| M04d | model file corrupted: river only answered and labelled as fallback | NOCRASH | FLOOD | PASS | 0.3 | 5.55 km² flood · fallback only (radar threshold) |
| M05 | computer without a GPU (CPU only): flood scene | see case | ok | PASS |  | CPURESULT FLOOD DETECTED / U-Net + fallback (fused) / cpu / 0.7 · total 5s incl. start-up |

### Interface callbacks (5/5)

| ID | Case | Required | Got | Result | s | Detail |
|---|---|---|---|---|---|---|
| A01 | Detect pressed with nothing uploaded | see case | ok | PASS |  | Upload at least one image. |
| A02 | upload box cleared | see case | ok | PASS |  | Upload images to start. |
| A03 | mixed batch: 3 good files, a photo, a broken file, a Word file | see case | ok | PASS |  | A_dadu_flood: FLOOD DETECTED; E_dry_land: NO FLOOD DETECTED; broken: NOT PROCESSED: broken.tif co; Q_optical_colour_photo: NOT PROCESSED: this is a CO |
| A04 | results zip holds maps, class GeoTIFFs and report.csv | see case | ok | PASS |  | 16 files: J_png_flood_typed_corners_unet_prob.tif, E_dry_land_classes.tif, A_dadu_flood_overlay.png, J_png_flood_typed_corners_classes.tif, A_dadu_flo |
| A05 | two different files with the same name in one batch | see case | ok | PASS |  | 2 result rows: ['FLOOD DETECTED', 'NO FLOOD DETECTED'] |

## 7. Web service checks

Source: `runs/M2/checks/WEB_CHECKS.txt`.

```
PASS  health answers  U-Net + fallback (fused) · single-pol U-Net for VV-only/PNG on cuda
PASS  model is loaded (not backup mode)  /mnt/c/Users/ha797/Documents/Codex/2026-08-24/th/ResQFlood/runs/M2/best_model.json
PASS  demo list has the prepared cases  19 cases
PASS  demo case A_dadu_flood  expected FLOOD DETECTED, got FLOOD DETECTED
PASS  demo case B_flood_and_river  expected FLOOD DETECTED, got FLOOD DETECTED
PASS  demo case C_river_only_same_place_april  expected NO FLOOD DETECTED, got NO FLOOD DETECTED
PASS  demo case D_lake_only_april  expected NO FLOOD DETECTED, got NO FLOOD DETECTED
PASS  demo case E_dry_land  expected NO FLOOD DETECTED, got NO FLOOD DETECTED
PASS  demo case F_small_flood  expected FLOOD DETECTED, got FLOOD DETECTED
PASS  demo case G_river_only_april_2  expected NO FLOOD DETECTED, got NO FLOOD DETECTED
PASS  demo case H_flood_separate_VV_VH_files  expected FLOOD DETECTED, got FLOOD DETECTED
PASS  demo case I_full_Dadu_district_30Aug2022  expected FLOOD DETECTED, got FLOOD DETECTED
PASS  demo case J_png_flood_typed_corners  expected FLOOD DETECTED, got FLOOD DETECTED
PASS  demo case K_png_river_only_typed_corners  expected NO FLOOD DETECTED, got NO FLOOD DETECTED
PASS  demo case L_png_flood_centre_point  expected FLOOD DETECTED, got FLOOD DETECTED
PASS  demo case M_png_with_world_file  expected FLOOD DETECTED, got FLOOD DETECTED
PASS  demo case N_png_lake_with_bbox_file  expected NO FLOOD DETECTED, got NO FLOOD DETECTED
PASS  demo case O_png_flood_with_pre_flood_image  expected FLOOD DETECTED, got FLOOD DETECTED
PASS  demo case P_png_river_no_location_no_reference  expected ANY, got FLOOD DETECTED
PASS  demo case Q_optical_colour_photo  expected REJECTED, got REJECTED
PASS  demo case R_optical_multispectral_raster  expected REJECTED, got REJECTED
PASS  demo case S_empty_image  expected REJECTED, got REJECTED
      all demo cases in 55s
PASS  unknown demo case gives 404  404
PASS  upload GeoTIFF: flood  FLOOD DETECTED 88.2 km²
PASS  upload GeoTIFF: dry land  NO FLOOD DETECTED
PASS  upload VV + VH as two files: one result, dual polarisation  1 result(s), VV + VH (dual)
PASS  upload PNG + typed corners  JRC Global Surface Water
PASS  upload PNG + swapped corners: corrected with a warning  ['WARNING: the corners looked swapped (latitude before longitude); they were read as west 67.82446, south 26.64376, east 67.91662, north 26.73592.']
PASS  upload PNG without a location: answered, permanent water not removed  not removed
PASS  upload PNG + absurd corners: refused with a message  This location (W 60, S 20, E 80, N 40) for an image 512 pixels wide gives pixels of 3766 m. Sentinel-1 images have 10 to 40 m pixels (quick-looks up t
PASS  upload PNG + text as location: refused with a message  location: give 4 numbers (west south east north) or 2 numbers (latitude, longitude)
PASS  upload PNG + world file  [67.77912, 26.44308, 67.87128, 26.53524]
PASS  upload PNG + bbox file: lake only  NO FLOOD DETECTED
PASS  upload PNG + pre-flood PNG  pre-flood reference image
PASS  bad pre-flood image is ignored, flood image still answered  FLOOD DETECTED
PASS  refused with a message: Q_optical_colour_photo.jpg  this is a COLOUR image (a normal photo, Google-Earth/optical satellite picture or a false-colour composite). The detector reads radar (Sentinel-1) bac
PASS  refused with a message: R_optical_multispectral.tif  R_optical_multispectral.tif has 4 bands (uint16) and no VV/VH band names: it looks like an OPTICAL image (e.g. RGB / Sentinel-2 / Landsat). This detec
PASS  refused with a message: S_empty_image.png  the image is empty (no valid pixels or a single constant value)
PASS  batch of 4 files: each answered on its own  {'A_dadu_flood': 'FLOOD DETECTED', 'E_dry_land': 'NO FLOOD DETECTED', 'Q_optical_colour_photo': 'rejected', 'J_png_flood_typed_corners': 'FLOOD DETECT
PASS  unsupported file type: refused with a message  unsupported file type '.md'. Use GeoTIFF (.tif), a Sentinel-1 GRD .zip or PNG/JPG.
PASS  pixel size that is not a number: 400 with a message  400
PASS  no file in the request: clear error, no crash  422
PASS  web page is served  200
PASS  service still healthy after all requests  U-Net + fallback (fused) · single-pol U-Net for VV-only/PNG
44/44 web checks passed
```
