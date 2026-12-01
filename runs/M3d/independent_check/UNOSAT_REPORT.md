# Independent check (unosat): runs/M3d/best_model.json

20 Nov 2026 06:34

Model run on the Sentinel-1 pass of 30 Aug 2022 over Dadu district (the held-out test area).
References: UNOSAT flood extents (flood = water outside normal water), compared only inside UNOSAT's analysed area (clouds excluded) and outside JRC permanent water. Bootstrap unit: 256 x 256 px blocks.
Optical maps miss water under crops and can differ by a day of water movement; the TU Wien row shows how close the training labels themselves come to the same reference.

| Group | Comparison | CSI (= IoU) | 95 % interval | Precision | Recall | Chips |
|---|---|---|---|---|---|---|
| UNOSAT Sentinel-2, 31 Aug (optical, 1 day later) | model (all analysed pixels) | 0.768 | 0.732 to 0.799 | 0.950 | 0.800 | 135 |
| UNOSAT Sentinel-2, 31 Aug (optical, 1 day later) | model (pixels TU Wien could judge) | 0.794 | 0.760 to 0.825 | 0.976 | 0.809 | 120 |
| UNOSAT Sentinel-2, 31 Aug (optical, 1 day later) | TU Wien label 30 Aug (same pixels) | 0.826 | 0.796 to 0.853 | 0.975 | 0.844 | 120 |
| UNOSAT Sentinel-1, 27 Aug (other radar algorithm, 3 days earlier) | model (all analysed pixels) | 0.677 | 0.645 to 0.708 | 0.721 | 0.917 | 271 |
| UNOSAT Sentinel-1, 27 Aug (other radar algorithm, 3 days earlier) | model (pixels TU Wien could judge) | 0.723 | 0.690 to 0.753 | 0.766 | 0.927 | 231 |
| UNOSAT Sentinel-1, 27 Aug (other radar algorithm, 3 days earlier) | TU Wien label 30 Aug (same pixels) | 0.725 | 0.692 to 0.756 | 0.754 | 0.949 | 231 |