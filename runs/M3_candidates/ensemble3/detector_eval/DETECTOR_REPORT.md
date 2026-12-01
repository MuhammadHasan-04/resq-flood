# Flood detector evaluation (runs/M3_candidates/ensemble3/best_model.json)

Settings chosen on the validation split only: {"t_high": 0.4, "t_low": 0.4, "seasonal_occ": 50, "seasonal_as_class": true, "verdict_buffer_px": 0, "verdict_exclude_seasonal": true, "verdict_seasonal_occ": 10, "min_blob_px": 0, "min_frac": 0.02, "min_km2": 2.0, "perm_occ": 80}, radar threshold -14.0 dB.

Single-polarisation input (VV only, PNG/JPG; rows 'VV only · ...'): {"t_high": 0.5, "t_low": 0.5, "seasonal_occ": 50, "seasonal_as_class": true, "verdict_buffer_px": 0, "verdict_exclude_seasonal": true, "verdict_seasonal_occ": 25, "min_blob_px": 25, "min_frac": 0.04, "min_km2": 2.0, "perm_occ": 80}, radar threshold -14.0 dB.

| Split | Chips | Flood IoU | Flood F1 | Precision | Recall | Water IoU | Flood/no-flood verdict accuracy | Flood chips found | No-flood chips correct | River-only chips correct | False-flood % of pixels (no-flood scenes) | U-Net alone flood IoU | Strict AND flood IoU | Fallback only flood IoU |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| val | 71 | **0.756** | 0.861 | 0.847 | 0.876 | 0.762 | **0.901** | 46/51 | 18/20 | 1/1 |  | 0.757 | 0.718 | 0.667 |
| test | 75 | **0.901** | 0.948 | 0.935 | 0.961 | 0.902 | **0.987** | 72/73 | 2/2 | 0/0 |  | 0.901 | 0.872 | 0.830 |
| test_dadu_district | 36 | **0.927** | 0.962 | 0.947 | 0.978 | 0.928 | **0.972** | 33/34 | 2/2 | 0/0 |  | 0.928 | 0.909 | 0.882 |
| test_external_s1f_hand | 28 | **0.166** | 0.284 | 0.391 | 0.224 | 0.290 | **0.500** | 4/14 | 10/14 | 3/3 |  | 0.172 | 0.171 | 0.154 |
| val_dry | 52 | **nan** | nan | nan | nan | nan | **1.000** | 0/0 | 52/52 | 9/9 | 0.137 | nan | nan | nan |
| test_dry | 50 | **nan** | nan | nan | nan | nan | **0.960** | 0/0 | 48/50 | 7/7 | 0.91 | nan | nan | nan |
| river_only_pre_flood (test+other areas) | 20 | **nan** | nan | nan | nan | nan | **0.950** | 0/0 | 19/20 | 19/20 | 1.829 | nan | nan | nan |
| VV only · val | 71 | **0.745** | 0.854 | 0.846 | 0.862 | 0.750 | **0.930** | 47/51 | 19/20 | 1/1 |  | 0.745 | 0.713 | 0.667 |
| VV only · val_dry | 52 | **nan** | nan | nan | nan | nan | **1.000** | 0/0 | 52/52 | 9/9 | 0.123 | nan | nan | nan |
| VV only · test | 75 | **0.895** | 0.945 | 0.931 | 0.959 | 0.896 | **0.987** | 72/73 | 2/2 | 0/0 |  | 0.892 | 0.871 | 0.830 |
| VV only · test_dadu_district | 36 | **0.927** | 0.962 | 0.950 | 0.975 | 0.928 | **0.972** | 33/34 | 2/2 | 0/0 |  | 0.924 | 0.909 | 0.882 |
| VV only · test_dry | 50 | **nan** | nan | nan | nan | nan | **0.960** | 0/0 | 48/50 | 7/7 | 0.618 | nan | nan | nan |
| VV only · river_only_pre_flood (test+other areas) | 20 | **nan** | nan | nan | nan | nan | **1.000** | 0/0 | 20/20 | 20/20 | 1.038 | nan | nan | nan |
