# Independent check (unosat): runs/M3b/best_model.json

20 Nov 2026 05:26

Model run on the Sentinel-1 pass of 30 Aug 2022 over Dadu district (the held-out test area).
References: UNOSAT flood extents (flood = water outside normal water), compared only inside UNOSAT's analysed area (clouds excluded) and outside JRC permanent water. Bootstrap unit: 256 x 256 px blocks.
Optical maps miss water under crops and can differ by a day of water movement; the TU Wien row shows how close the training labels themselves come to the same reference.

| Group | Comparison | CSI (= IoU) | 95 % interval | Precision | Recall | Chips |
|---|---|---|---|---|---|---|
| UNOSAT Sentinel-2, 31 Aug (optical, 1 day later) | model (all analysed pixels) | 0.753 | 0.716 to 0.787 | 0.950 | 0.784 | 135 |
| UNOSAT Sentinel-2, 31 Aug (optical, 1 day later) | model (pixels TU Wien could judge) | 0.779 | 0.743 to 0.812 | 0.977 | 0.793 | 120 |
| UNOSAT Sentinel-2, 31 Aug (optical, 1 day later) | TU Wien label 30 Aug (same pixels) | 0.826 | 0.796 to 0.853 | 0.975 | 0.844 | 120 |
| UNOSAT Sentinel-1, 27 Aug (other radar algorithm, 3 days earlier) | model (all analysed pixels) | 0.672 | 0.639 to 0.703 | 0.731 | 0.893 | 271 |
| UNOSAT Sentinel-1, 27 Aug (other radar algorithm, 3 days earlier) | model (pixels TU Wien could judge) | 0.713 | 0.681 to 0.744 | 0.770 | 0.905 | 231 |
| UNOSAT Sentinel-1, 27 Aug (other radar algorithm, 3 days earlier) | TU Wien label 30 Aug (same pixels) | 0.725 | 0.692 to 0.756 | 0.754 | 0.949 | 231 |