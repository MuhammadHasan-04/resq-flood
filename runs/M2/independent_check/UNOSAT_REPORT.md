# Independent check (unosat): runs/M2/best_model.json

19 Nov 2026 23:33

Model run on the Sentinel-1 pass of 30 Aug 2022 over Dadu district (the held-out test area).
References: UNOSAT flood extents (flood = water outside normal water), compared only inside UNOSAT's analysed area (clouds excluded) and outside JRC permanent water. Bootstrap unit: 256 x 256 px blocks.
Optical maps miss water under crops and can differ by a day of water movement; the TU Wien row shows how close the training labels themselves come to the same reference.

| Group | Comparison | CSI (= IoU) | 95 % interval | Precision | Recall | Chips |
|---|---|---|---|---|---|---|
| UNOSAT Sentinel-2, 31 Aug (optical, 1 day later) | model (all analysed pixels) | 0.778 | 0.743 to 0.809 | 0.947 | 0.813 | 135 |
| UNOSAT Sentinel-2, 31 Aug (optical, 1 day later) | model (pixels TU Wien could judge) | 0.803 | 0.770 to 0.834 | 0.973 | 0.822 | 120 |
| UNOSAT Sentinel-2, 31 Aug (optical, 1 day later) | TU Wien label 30 Aug (same pixels) | 0.826 | 0.796 to 0.853 | 0.975 | 0.844 | 120 |
| UNOSAT Sentinel-1, 27 Aug (other radar algorithm, 3 days earlier) | model (all analysed pixels) | 0.673 | 0.641 to 0.703 | 0.711 | 0.926 | 271 |
| UNOSAT Sentinel-1, 27 Aug (other radar algorithm, 3 days earlier) | model (pixels TU Wien could judge) | 0.718 | 0.685 to 0.748 | 0.754 | 0.936 | 231 |
| UNOSAT Sentinel-1, 27 Aug (other radar algorithm, 3 days earlier) | TU Wien label 30 Aug (same pixels) | 0.725 | 0.692 to 0.756 | 0.754 | 0.949 | 231 |