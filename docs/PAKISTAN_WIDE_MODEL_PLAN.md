# Plan: one flood model for all of Pakistan, tested on unseen floods and against independent maps

Written 19 Nov 2026. Replaces `FYP2_MORE_FLOOD_EVENTS_PLAN.md` (same goal, now with sources checked).
Model M2 stays the default in the app until a new model passes every acceptance rule in section 6.

## 1. Where M2 stands today (checked, not assumed)

- M2 is **not** trained on Dadu. Dadu and Johi are reserved for testing. M2 was trained on 2022 chips from 42
  one-degree cells across Sindh, Balochistan, southern Punjab, and weak 2017 labels from northern Punjab / KP.
- All flood labels come from **one event** (2022 monsoon, TU Wien maps, 14 dates, 18 Aug to 23 Sep 2022). Only 542
  chips were cut from the 164 TU Wien masks, although those masks cover 13 large tiles of Pakistan.
- Scores: held-out 2022 regions IoU 0.900, Dadu 0.927, but the 2017 Punjab/KP hand-labelled set only 0.19.
  So M2 knows the 2022 Indus floods very well and other years and regions poorly.
- The 0.900 is agreement with TU Wien labels. TU Wien is also one of the three algorithms in the Copernicus
  Global Flood Monitoring service, so it is not an independent check.

## 2. Data sources found (all open, checked on 19 Nov 2026)

| Source | What it gives | Access | Role |
|---|---|---|---|
| TU Wien Pakistan 2022 masks (doi:10.48436/zvvmh-nan78) | 164 flood masks, 13 tiles, already on disk (`outputs/datasets/tu_wien_pakistan_2022/FLOOD-HM-MASKED.zip`) | on disk | more 2022 chips from every flooded part of Pakistan |
| Copernicus Global Flood Monitoring (GFM) archive | Flood maps for every Sentinel-1 pass, 20 m: ensemble flood extent, separate maps from 3 independent algorithms (TUW, DLR, LIST), likelihood (confidence), exclusion mask, reference water mask | EODC STAC API `https://stac.eodc.eu/api/v1`, collection `GFM`, no account needed (tested) | labels for the 2015 to 2025 monsoons; DLR and LIST maps as an independent-algorithm reference |
| Sentinel-1 RTC on Microsoft Planetary Computer | The radar images, from Oct 2014 onward (tested: 9 to 22 Aug-Sep scenes per year over Dadu) | as used for M2 | input images for every new label |
| UNOSAT water extent, Sindh, 31 Aug 2022 | Water mapped from a **Sentinel-2 optical** image | HDX / UNOSAT shapefile | independent-sensor reference for Dadu |
| Copernicus EMS EMSR629 (30 Aug 2022) | Flood delineation from SPOT 6 m optical images for Larkana, Shikarpur, Jacobabad | 5 vector zips | independent reference (these places lie in training cells, so it checks label quality, not held-out accuracy) |
| Sen1Floods11 Pakistan 2017 hand labels | 28 hand-labelled chips | on disk | unchanged external test |

GFM item counts over Pakistan, July to October: 2015: 2,617 · 2016: 3,130 · 2017 to 2025: 5,566 to 6,452 per year.
Kuro Siwo was dropped: its event list does not confirm any Pakistan flood, and the request is Pakistan only.

## 3. Phase 1: independent check of M2 (evaluation only, no training)

1. **Independent algorithms (GFM DLR and LIST) on the Dadu test cells, 2022.** Read only the windows of the Dadu
   test chips from the GFM tiles. Compare M2 and the TU Wien labels against DLR, LIST and their agreement.
2. **Independent sensor (UNOSAT Sentinel-2, 31 Aug 2022) on Dadu.** Run M2 on the 30 Aug 2022 Dadu radar scene.
   Compare inside the area UNOSAT analysed, with JRC permanent water removed from both sides, one day apart.
3. **EMSR629 SPOT maps (30 Aug 2022).** Run M2 on the matching radar pass for Larkana, Shikarpur and Jacobabad.
4. Report CSI (= IoU), precision, recall and a bootstrap 95 % interval. Report TU Wien against the same
   references too: that shows how good the training labels themselves are, the realistic ceiling for M2.

Known limits of the references: optical maps miss water under crops and clouds; one-day gaps; different pixel sizes.

## 4. Phase 2: a Pakistan-wide, multi-year dataset

1. **2022, all regions.** Cut about 1,000 more chips from the 164 TU Wien masks, stratified by flood cover and
   capped per one-degree cell, so Sindh does not dominate and Punjab, KP and Balochistan are represented.
2. **Other monsoons, 2015 to 2025.** Labels from the GFM ensemble flood extent. Only tiles inside the Pakistan
   border (GADM file on disk) with flooded pixels. Pixels in the GFM exclusion mask or with low GFM likelihood
   become "ignore", so uncertain labels do not teach the model. About 150 to 250 chips per year.
3. **Same processing as M2** (Lee 7×7, dB, JRC permanent water, the "water darker than land" quality check), so
   every chip is comparable.
4. **A before-flood image for every new location** (March to May of the same year): dry-season negatives, and
   the input for the before-and-after experiment (5.4).
5. **Splits by event and region:**
   - Test A: the current 2022 test cells (Dadu/Johi, 69E27N), unchanged, so the new model is compared fairly with M2.
   - Test B, unseen flood: every 2025 chip (the newest monsoon), never used for training or tuning.
   - Test C: Sen1Floods11 2017 hand labels, unchanged.
   - Validation: 2023 chips plus the current validation cells. Everything else trains.
   - Report also by province and by year.

Estimated download: about 10 to 15 GB (radar chips about 2 MB each, before-images about 4 MB). Disk free: 286 GB.

## 5. Phase 3: training for unseen floods

Each change is one experiment, judged on validation only.

1. **M3 baseline:** the M2 recipe on the new multi-year data. Expected to be the largest gain.
2. **Event-balanced sampling:** every year and region gets equal weight, so 2022 does not dominate.
3. **Stronger radar augmentation:** re-simulated speckle, wider calibration shift (±2 dB), smooth brightness
   gradients across the image, to mimic other passes and seasons.
4. **Before-and-after model (M3-BT):** input = flood image + before-flood image. Kept only if it beats the
   single-image model on validation; the single-image model stays for uploads without a before-image.
5. **Self-training (optional):** label extra unlabelled Pakistan scenes with the model where it and GFM are both
   confident, then retrain.
6. **Confidence map:** agreement of three trained copies as an uncertainty layer (like GFM's likelihood).

## 6. Acceptance rule (M2 stays unless all hold)

- Chosen on validation only.
- Test A not worse than M2: IoU ≥ 0.898, Dadu ≥ 0.925, dry ≥ 48/50, river-only ≥ 19/20.
- Better than M2 on Test B (unseen 2025 flood) and Test C (2017).
- Phase 1 independent checks not worse than M2.
- Then: tune the detector on validation, run full verification, stress test, demo cases and web checks, and update
  every number in the docs.

## 7. Order and time

| Step | Needs | Time |
|---|---|---|
| Phase 1 independent check | small downloads (shapefile, 5 zips, windowed GFM reads) | about half a day |
| Phase 2 dataset | about 10 to 15 GB downloads | about a day, mostly downloading |
| Phase 3 experiments | GPU, about 2 to 3 h per training run | several days |
| Acceptance and docs | | half a day |

## 8. Results (20 Nov 2026): M2 stays the default

Four candidates were trained on the Pakistan-wide data (`manifest_v2.csv` with GFM ensemble labels, or
`manifest_v2_tuw.csv` with GFM TU Wien-member labels). Each detector was tuned on validation only
(`scripts/tune_detector.py`), then scored with `scripts/evaluate_v2.py` and `scripts/independent_check.py`.
Reports: `runs/<model>/eval_v2/`, `eval_v2_tuw/`, `detector_eval/`, `independent_check/`.

| Model | Recipe |
|---|---|
| M3a | M2 recipe, GFM ensemble labels |
| M3b | + dataset-balanced sampling, gain ±2 dB, brightness ramp 1.5 dB |
| M3d | M2 recipe, GFM TU Wien-member labels |
| M3c | M3d + before-flood image as extra input (6 channels) |

| Check (flood CSI = IoU) | Rule | M2 | M3a | M3b | M3d |
|---|---|---|---|---|---|
| Test A, 2022 held-out regions | ≥ 0.898 | 0.900 | 0.900 | 0.902 | 0.901 |
| Dadu district | ≥ 0.925 | 0.927 | – | 0.932 | 0.933 |
| Dry season, correct no-flood | ≥ 48/50 | 48/50 | 46/50 | 49/50 | 45/50 |
| River-only scenes | ≥ 19/20 | 19/20 | – | 20/20 | 19/20 |
| Test B 2025, ensemble labels | better | 0.825 | 0.847 | 0.860 | 0.852 |
| Test B 2025, TU Wien-member labels | better | 0.864 | 0.788 | 0.822 | 0.797 |
| Test C 2017 hand labels | better | 0.194 | 0.156 | 0.214 | 0.164 |
| Dadu vs DLR+LIST agree | not worse | 0.852 | 0.886 | 0.885 | 0.884 |
| Dadu vs Sentinel-2 optical (UNOSAT) | not worse | 0.803 | 0.791 | 0.779 | 0.794 |
| EMS optical Larkana / Shikarpur / Jacobabad | not worse | 0.806 / 0.702 / 0.604 | 0.752 / 0.601 / 0.588 | 0.769 / 0.634 / 0.595 | 0.759 / 0.607 / 0.591 |

Findings:
- No candidate passes all rules, so `runs/M2/best_model.json` is unchanged.
- The Pakistan-wide models score higher on 2024/2025 when judged with the GFM labels they learned from, and agree
  more with the DLR and LIST algorithms. Against the optical maps (Sentinel-2, SPOT) they are lower: they became
  stricter (precision about 0.98) and leave out water that optical images show. The gain is in label style, not in
  real accuracy.
- Dataset balancing and stronger augmentation (M3b) fixed the dry-season false alarms of M3a (49/50).
- Before-and-after input (`scripts/eval_bitemporal.py`, `runs/M3c_v2_bitemporal/BITEMPORAL_REPORT.md`, same chips,
  threshold from validation pairs):

  | Set | Chips | Single image (M3d) | Before + after (M3c) |
  |---|---|---|---|
  | Validation | 207 | 0.717 | 0.717 |
  | Test A (pairs) | 50 | 0.904 | 0.894 |
  | 2025 unseen flood | 231 | 0.791 | 0.833 |
  | 2024 in test cells | 41 | 0.749 | 0.752 |

  The before image helps most on the unseen 2025 flood (+0.042), equal on validation, slightly lower on Test A.
  It is kept as an FYP-2 option (the app already accepts a before image for change detection).

Next steps (FYP-2): labels closer to optical truth (TU Wien 2022 style for every year, or hand-checked chips),
before-and-after model with M2's label source, and self-training.
