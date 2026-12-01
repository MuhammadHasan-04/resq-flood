# Independent check (emsr629): runs/M3b/best_model.json

20 Nov 2026 05:30

Model run on the Sentinel-1 pass of 30 Aug 2022 (descending orbit 78, 20220830T012600), the day the SPOT images were taken. Reference: Copernicus EMS rapid-mapping 'flooded area' polygons (delineation products).
Counted only inside each area of interest, outside EMS hydrography (normal water), JRC permanent water and GFM reference water, where all GFM algorithms gave an answer. Bootstrap unit: 512 x 512 px chips.
These three towns lie in model training cells (68E27N, 68E28N): this checks agreement with an independent optical map, not held-out accuracy.

| Group | Comparison | CSI (= IoU) | 95 % interval | Precision | Recall | Chips |
|---|---|---|---|---|---|---|
| AOI01 Larkana | model vs EMS SPOT map | 0.769 | 0.720 to 0.813 | 0.954 | 0.799 | 12 |
| AOI01 Larkana | GFM TUW (our label source) vs EMS SPOT map | 0.714 | 0.662 to 0.758 | 0.965 | 0.733 | 12 |
| AOI01 Larkana | GFM DLR vs EMS SPOT map | 0.338 | 0.250 to 0.415 | 0.996 | 0.339 | 12 |
| AOI01 Larkana | GFM LIST vs EMS SPOT map | 0.523 | 0.435 to 0.630 | 0.983 | 0.528 | 12 |
| AOI02 Shikarpur | model vs EMS SPOT map | 0.634 | 0.581 to 0.684 | 0.976 | 0.644 | 12 |
| AOI02 Shikarpur | GFM TUW (our label source) vs EMS SPOT map | 0.556 | 0.505 to 0.604 | 0.983 | 0.561 | 12 |
| AOI02 Shikarpur | GFM DLR vs EMS SPOT map | 0.344 | 0.284 to 0.400 | 0.998 | 0.344 | 12 |
| AOI02 Shikarpur | GFM LIST vs EMS SPOT map | 0.497 | 0.436 to 0.553 | 0.994 | 0.498 | 12 |
| AOI03 Jacobabad | model vs EMS SPOT map | 0.595 | 0.476 to 0.685 | 0.689 | 0.813 | 12 |
| AOI03 Jacobabad | GFM TUW (our label source) vs EMS SPOT map | 0.575 | 0.465 to 0.660 | 0.690 | 0.776 | 12 |
| AOI03 Jacobabad | GFM DLR vs EMS SPOT map | 0.480 | 0.386 to 0.559 | 0.713 | 0.595 | 12 |
| AOI03 Jacobabad | GFM LIST vs EMS SPOT map | 0.507 | 0.406 to 0.590 | 0.705 | 0.643 | 12 |