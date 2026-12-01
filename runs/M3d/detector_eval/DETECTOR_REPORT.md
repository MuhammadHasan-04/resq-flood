# Flood detector evaluation (runs/M3d/best_model.json)

Settings chosen on the validation split only: {"t_high": 0.8, "t_low": 0.4, "seasonal_occ": 50, "seasonal_as_class": true, "verdict_buffer_px": 0, "verdict_exclude_seasonal": true, "verdict_seasonal_occ": 10, "min_blob_px": 25, "min_frac": 0.02, "min_km2": 1.0, "perm_occ": 80}, radar threshold -14.0 dB.

Single-polarisation input (VV only, PNG/JPG; rows 'VV only · ...'): {"t_high": 0.8, "t_low": 0.3, "seasonal_occ": 50, "seasonal_as_class": true, "verdict_buffer_px": 0, "verdict_exclude_seasonal": true, "verdict_seasonal_occ": 10, "min_blob_px": 0, "min_frac": 0.04, "min_km2": 2.0, "perm_occ": 80}, radar threshold -14.0 dB.

| Split | Chips | Flood IoU | Flood F1 | Precision | Recall | Water IoU | Flood/no-flood verdict accuracy | Flood chips found | No-flood chips correct | River-only chips correct | False-flood % of pixels (no-flood scenes) | U-Net alone flood IoU | Strict AND flood IoU | Fallback only flood IoU |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| val | 232 | **0.728** | 0.843 | 0.809 | 0.880 | 0.732 | **0.927** | 179/185 | 36/47 | 1/2 |  | 0.711 | 0.716 | 0.698 |
| test | 75 | **0.900** | 0.948 | 0.959 | 0.937 | 0.901 | **0.987** | 72/73 | 2/2 | 0/0 |  | 0.902 | 0.873 | 0.830 |
| test_dadu_district | 36 | **0.933** | 0.965 | 0.969 | 0.961 | 0.934 | **0.972** | 33/34 | 2/2 | 0/0 |  | 0.931 | 0.911 | 0.882 |
| test_external_s1f_hand | 28 | **0.158** | 0.272 | 0.576 | 0.178 | 0.302 | **0.536** | 2/14 | 13/14 | 3/3 |  | 0.188 | 0.176 | 0.154 |
| val_dry | 52 | **nan** | nan | nan | nan | nan | **0.962** | 0/0 | 50/52 | 8/9 | 0.181 | nan | nan | nan |
| test_dry | 50 | **nan** | nan | nan | nan | nan | **0.900** | 0/0 | 45/50 | 6/7 | 1.028 | nan | nan | nan |
| river_only_pre_flood (test+other areas) | 20 | **nan** | nan | nan | nan | nan | **0.950** | 0/0 | 19/20 | 19/20 | 1.65 | nan | nan | nan |
| VV only · val | 232 | **0.709** | 0.830 | 0.767 | 0.904 | 0.713 | **0.897** | 168/185 | 40/47 | 1/2 |  | 0.666 | 0.702 | 0.698 |
| VV only · val_dry | 52 | **nan** | nan | nan | nan | nan | **0.981** | 0/0 | 51/52 | 9/9 | 0.216 | nan | nan | nan |
| VV only · test | 75 | **0.889** | 0.941 | 0.957 | 0.926 | 0.890 | **0.973** | 71/73 | 2/2 | 0/0 |  | 0.892 | 0.871 | 0.830 |
| VV only · test_dadu_district | 36 | **0.924** | 0.960 | 0.969 | 0.952 | 0.925 | **0.972** | 33/34 | 2/2 | 0/0 |  | 0.924 | 0.909 | 0.882 |
| VV only · test_dry | 50 | **nan** | nan | nan | nan | nan | **0.960** | 0/0 | 48/50 | 7/7 | 0.813 | nan | nan | nan |
| VV only · river_only_pre_flood (test+other areas) | 20 | **nan** | nan | nan | nan | nan | **1.000** | 0/0 | 20/20 | 20/20 | 1.227 | nan | nan | nan |
