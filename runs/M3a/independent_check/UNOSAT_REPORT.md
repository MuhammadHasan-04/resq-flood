# Independent check (unosat): runs/M3a/best_model.json

20 Nov 2026 04:14

Model run on the Sentinel-1 pass of 30 Aug 2022 over Dadu district (the held-out test area).
References: UNOSAT flood extents (flood = water outside normal water), compared only inside UNOSAT's analysed area (clouds excluded) and outside JRC permanent water. Bootstrap unit: 256 x 256 px blocks.
Optical maps miss water under crops and can differ by a day of water movement; the TU Wien row shows how close the training labels themselves come to the same reference.

| Group | Comparison | CSI (= IoU) | 95 % interval | Precision | Recall | Chips |
|---|---|---|---|---|---|---|
| UNOSAT Sentinel-2, 31 Aug (optical, 1 day later) | model (all analysed pixels) | 0.765 | 0.728 to 0.796 | 0.951 | 0.796 | 135 |
| UNOSAT Sentinel-2, 31 Aug (optical, 1 day later) | model (pixels TU Wien could judge) | 0.791 | 0.756 to 0.822 | 0.976 | 0.806 | 120 |
| UNOSAT Sentinel-2, 31 Aug (optical, 1 day later) | TU Wien label 30 Aug (same pixels) | 0.826 | 0.796 to 0.853 | 0.975 | 0.844 | 120 |
| UNOSAT Sentinel-1, 27 Aug (other radar algorithm, 3 days earlier) | model (all analysed pixels) | 0.675 | 0.641 to 0.706 | 0.722 | 0.911 | 271 |
| UNOSAT Sentinel-1, 27 Aug (other radar algorithm, 3 days earlier) | model (pixels TU Wien could judge) | 0.720 | 0.687 to 0.750 | 0.766 | 0.922 | 231 |
| UNOSAT Sentinel-1, 27 Aug (other radar algorithm, 3 days earlier) | TU Wien label 30 Aug (same pixels) | 0.725 | 0.692 to 0.756 | 0.754 | 0.949 | 231 |