# Flood detector evaluation (runs/M2/best_model.json)

Settings chosen on the validation split only: {"t_high": 0.4, "t_low": 0.2, "seasonal_occ": 50, "seasonal_as_class": true, "verdict_buffer_px": 2, "verdict_exclude_seasonal": true, "verdict_seasonal_occ": 25, "min_blob_px": 25, "min_frac": 0.04, "min_km2": 2.0, "perm_occ": 80}, radar threshold -15.0 dB.

Single-polarisation input (VV only, PNG/JPG; rows 'VV only · ...'): {"t_high": 0.5, "t_low": 0.5, "seasonal_occ": 50, "seasonal_as_class": true, "verdict_buffer_px": 0, "verdict_exclude_seasonal": true, "verdict_seasonal_occ": 25, "min_blob_px": 25, "min_frac": 0.04, "min_km2": 2.0, "perm_occ": 80}, radar threshold -15.0 dB.

| Split | Chips | Flood IoU | Flood F1 | Precision | Recall | Water IoU | Flood/no-flood verdict accuracy | Flood chips found | No-flood chips correct | River-only chips correct | False-flood % of pixels (no-flood scenes) | U-Net alone flood IoU | Strict AND flood IoU | Fallback only flood IoU |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| val | 71 | **0.758** | 0.863 | 0.847 | 0.878 | 0.764 | **0.915** | 47/51 | 18/20 | 1/1 |  | 0.756 | 0.662 | 0.591 |
| test | 75 | **0.900** | 0.948 | 0.932 | 0.963 | 0.901 | **0.987** | 72/73 | 2/2 | 0/0 |  | 0.900 | 0.831 | 0.768 |
| test_dadu_district | 36 | **0.927** | 0.962 | 0.945 | 0.979 | 0.928 | **0.972** | 33/34 | 2/2 | 0/0 |  | 0.927 | 0.882 | 0.837 |
| test_external_s1f_hand | 28 | **0.187** | 0.315 | 0.410 | 0.256 | 0.317 | **0.571** | 4/14 | 12/14 | 3/3 |  | 0.184 | 0.175 | 0.160 |
| val_dry | 52 | **nan** | nan | nan | nan | nan | **0.981** | 0/0 | 51/52 | 8/9 | 0.115 | nan | nan | nan |
| test_dry | 50 | **nan** | nan | nan | nan | nan | **0.960** | 0/0 | 48/50 | 7/7 | 0.657 | nan | nan | nan |
| river_only_pre_flood (test+other areas) | 20 | **nan** | nan | nan | nan | nan | **0.950** | 0/0 | 19/20 | 19/20 | 1.832 | nan | nan | nan |
| VV only · val | 71 | **0.745** | 0.854 | 0.846 | 0.862 | 0.750 | **0.930** | 47/51 | 19/20 | 1/1 |  | 0.745 | 0.658 | 0.591 |
| VV only · val_dry | 52 | **nan** | nan | nan | nan | nan | **1.000** | 0/0 | 52/52 | 9/9 | 0.123 | nan | nan | nan |
| VV only · test | 75 | **0.895** | 0.945 | 0.931 | 0.959 | 0.896 | **0.987** | 72/73 | 2/2 | 0/0 |  | 0.892 | 0.830 | 0.768 |
| VV only · test_dadu_district | 36 | **0.927** | 0.962 | 0.950 | 0.975 | 0.928 | **0.972** | 33/34 | 2/2 | 0/0 |  | 0.924 | 0.882 | 0.837 |
| VV only · test_dry | 50 | **nan** | nan | nan | nan | nan | **0.960** | 0/0 | 48/50 | 7/7 | 0.618 | nan | nan | nan |
| VV only · river_only_pre_flood (test+other areas) | 20 | **nan** | nan | nan | nan | nan | **1.000** | 0/0 | 20/20 | 20/20 | 1.038 | nan | nan | nan |
