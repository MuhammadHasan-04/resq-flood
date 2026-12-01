# Plan (FYP-2): train the flood model on more flood events

Status: planned, not started. Model M2 stays the evaluated model for FYP-1. Nothing here has been downloaded.

## Why

All flood training labels come from one event: the 2022 monsoon floods in southern Pakistan (TU Wien maps).
The model therefore does very well where it was trained and tested (Dadu IoU 0.927, held-out regions 0.900) and
poorly on a flood from another year and region (Sen1Floods11, Punjab/KP 2017: IoU 0.19, 16/28 scenes correct).
More events are the main way to make it work outside the 2022 Indus floodplain.

## Candidate label sources (to check before choosing; sizes and licences not yet verified)

| Source | What it offers | Points to check |
|---|---|---|
| Sen1Floods11, other countries (Bonafilia 2020) | Hand-labelled Sentinel-1 chips from several countries; the Pakistan part is already used | Licence, how many hand chips, whether non-Pakistan floods help Pakistan |
| MMFlood (Montello 2022) | Sentinel-1 images with flood masks from Copernicus EMS activations worldwide | Download size, whether South Asian events are included, mask quality |
| TU Wien / GFM flood maps for other dates | Same kind of label as the 2022 data, so the existing pipeline applies unchanged | Whether maps for other Pakistan floods (for example later monsoons) are available |

Rule: only sources with a clear licence, labels matched to the exact Sentinel-1 acquisition, and documented methods.

## Steps

1. List the events and chips per source, with download size; agree the list with the supervisor.
2. Download, then run the existing pipeline unchanged: `scripts/sample_tuwien_chips.py` style sampling (or an
   adapter per source), `scripts/build_training_data.py` (Lee 7×7, dB, JRC permanent water, QC), `scripts/make_splits.py`.
3. Keep the current test cells (Dadu/Johi and 69E27N) and validation cells exactly as they are, so new results are
   comparable with M2. New events go to training, plus one held-out new event as an extra external test.
4. Train candidate M3 with the M2 settings (`scripts/train_unet.py ... --include-aux --include-dry`), then
   `scripts/tune_detector.py` on validation only.
5. Accept M3 only if, on the unchanged held-out sets, it is not worse than M2 (test IoU, Dadu IoU, dry and river-only
   accuracy) and it is better on the external sets. Otherwise keep M2.
6. Re-run `scripts/full_verification.py`, `scripts/edge_case_test.py`, `scripts/acceptance_test.py` and
   `scripts/web_api_test.py`, then update the report numbers.

## Effort

The pipeline exists, so most of the work is finding and checking labels. Expect several GB of downloads, an
evening of training per model on the laptop GPU, and a day of verification and write-up.
