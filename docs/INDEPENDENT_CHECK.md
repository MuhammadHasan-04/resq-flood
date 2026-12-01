# Independent accuracy check of model M2 (Phase 1 of `PAKISTAN_WIDE_MODEL_PLAN.md`)

Run on 19 to 20 November 2026 with `scripts/independent_check.py` (`gfm`, `unosat`, `emsr629`). Full tables:
`runs/M2/independent_check/GFM_REPORT.md`, `UNOSAT_REPORT.md`, `EMSR629_REPORT.md`.

## Why

M2's test score (IoU 0.900) measures agreement with the TU Wien flood maps it was trained on. Here M2 is compared
with maps made by other algorithms and other satellites, which never touched its training.

CSI (critical success index) is the score used by Copernicus; for the flood class it is the same formula as IoU:
correct flood pixels divided by all pixels that either map calls flood. Every comparison counts only pixels that
both maps can judge (no permanent water, no clouds or excluded areas, no missing data). 95 % intervals come from
bootstrapping over chips or 5 km blocks.

## Results

### 1. Other radar algorithms, same Sentinel-1 pass, held-out test chips (2022)
Copernicus Global Flood Monitoring runs three algorithms on every pass: TUW (TU Wien, our label source), DLR and LIST.

| Held-out chips | M2 vs DLR+LIST where both agree | TU Wien label vs the same | DLR vs LIST |
|---|---|---|---|
| All 75 test chips | 0.795 (0.741 to 0.839) | 0.812 | 0.770 |
| Dadu district, 36 chips | 0.852 (0.786 to 0.898) | 0.877 | 0.803 |

M2 agrees with the independent algorithms almost as well as its own training labels do, and better than the two
independent algorithms agree with each other. Recall is about 0.99 and precision about 0.80: M2 marks some flood
that DLR and LIST leave out, as the TU Wien maps also do.

### 2. Optical satellite, Dadu district (held-out), UNOSAT
| Reference | M2 | TU Wien label (same pixels) |
|---|---|---|
| Sentinel-2, 31 Aug 2022 (1 day after the radar pass), cloud-free part of Dadu | 0.803 (0.770 to 0.834), precision 0.97 | 0.826 |
| Same, every analysed pixel (including those TU Wien could not judge) | 0.778 (0.743 to 0.809) | – |
| UNOSAT's own Sentinel-1 map, 27 Aug (3 days earlier) | 0.718 | 0.725 |

When M2 says flood, the optical image shows water 97 % of the time. The water M2 misses is mostly where optical
sees water that radar shows poorly (shallow water in crops) or where the water moved during the one-day gap.

### 3. Copernicus EMS rapid mapping, SPOT 6 m optical, 30 Aug 2022 (EMSR629)
| Area | M2 | TUW | DLR | LIST |
|---|---|---|---|---|
| Larkana | 0.806 | 0.714 | 0.338 | 0.523 |
| Shikarpur | 0.702 | 0.556 | 0.344 | 0.497 |
| Jacobabad | 0.604 | 0.575 | 0.480 | 0.507 |

M2 is closer to these professional emergency maps than any of the three Copernicus algorithms. These towns lie
in M2's training cells, so this shows agreement with an independent map, not held-out accuracy.

## What this means for the evaluation

- M2's held-out accuracy against independent references is CSI about 0.78 to 0.85 in Dadu. The Copernicus service
  target is 70 to 80 %, and it scored 80.4 % on the August 2022 Pakistan floods in its own quality report.
- M2 is about as close to independent maps as the TU Wien maps it learned from: it has not just copied its teacher's
  mistakes, and in the EMS areas it is closer to the optical truth than its teacher.
- The 0.900 test IoU should be presented as "agreement with the TU Wien reference", and these numbers as the
  independent accuracy.

## Data used
- GFM: EODC STAC `https://stac.eodc.eu/api/v1`, collection `GFM`, layers tuw/dlr/list/ensemble flood extent,
  exclusion mask, reference water mask; only the chip windows were read. Cache: `outputs/INDEPENDENT_REFERENCE/gfm_test_chips/`.
- UNOSAT FL20220808PAK geodatabase (HDX, 180 MB): `outputs/INDEPENDENT_REFERENCE/unosat_sindh_31aug2022/`.
- Copernicus EMS EMSR629 delineation vector packages: `outputs/INDEPENDENT_REFERENCE/cems_emsr629/`; radar chips of the
  30 Aug 2022 pass for those areas: `outputs/INDEPENDENT_REFERENCE/s1_20220830_emsr629/`.
