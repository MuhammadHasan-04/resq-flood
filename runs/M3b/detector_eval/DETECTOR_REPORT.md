# Flood detector evaluation (runs/M3b/best_model.json)

Settings chosen on the validation split only: {"t_high": 0.8, "t_low": 0.5, "seasonal_occ": 50, "seasonal_as_class": true, "verdict_buffer_px": 0, "verdict_exclude_seasonal": true, "verdict_seasonal_occ": 10, "min_blob_px": 50, "min_frac": 0.02, "min_km2": 2.0, "perm_occ": 80}, radar threshold -14.0 dB.

Single-polarisation input (VV only, PNG/JPG; rows 'VV only · ...'): {"t_high": 1.01, "t_low": 0.5, "seasonal_occ": 50, "seasonal_as_class": true, "verdict_buffer_px": 0, "verdict_exclude_seasonal": true, "verdict_seasonal_occ": 10, "min_blob_px": 0, "min_frac": 0.02, "min_km2": 2.0, "perm_occ": 80}, radar threshold -14.0 dB.

| Split | Chips | Flood IoU | Flood F1 | Precision | Recall | Water IoU | Flood/no-flood verdict accuracy | Flood chips found | No-flood chips correct | River-only chips correct | False-flood % of pixels (no-flood scenes) | U-Net alone flood IoU | Strict AND flood IoU | Fallback only flood IoU |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| val | 232 | **0.790** | 0.883 | 0.853 | 0.915 | 0.792 | **0.914** | 160/175 | 52/57 | 5/5 |  | 0.745 | 0.773 | 0.763 |
| test | 75 | **0.901** | 0.948 | 0.958 | 0.939 | 0.902 | **0.987** | 72/73 | 2/2 | 0/0 |  | 0.901 | 0.873 | 0.830 |
| test_dadu_district | 36 | **0.932** | 0.965 | 0.970 | 0.960 | 0.933 | **0.972** | 33/34 | 2/2 | 0/0 |  | 0.930 | 0.911 | 0.882 |
| test_external_s1f_hand | 28 | **0.207** | 0.343 | 0.579 | 0.243 | 0.354 | **0.536** | 2/14 | 13/14 | 2/3 |  | 0.235 | 0.220 | 0.154 |
| val_dry | 52 | **nan** | nan | nan | nan | nan | **1.000** | 0/0 | 52/52 | 9/9 | 0.063 | nan | nan | nan |
| test_dry | 50 | **nan** | nan | nan | nan | nan | **0.980** | 0/0 | 49/50 | 7/7 | 0.674 | nan | nan | nan |
| river_only_pre_flood (test+other areas) | 20 | **nan** | nan | nan | nan | nan | **1.000** | 0/0 | 20/20 | 20/20 | 2.144 | nan | nan | nan |
| VV only · val | 232 | **0.769** | 0.869 | 0.885 | 0.854 | 0.771 | **0.905** | 160/175 | 50/57 | 3/5 |  | 0.678 | 0.748 | 0.763 |
| VV only · val_dry | 52 | **nan** | nan | nan | nan | nan | **1.000** | 0/0 | 52/52 | 9/9 | 0.117 | nan | nan | nan |
| VV only · test | 75 | **0.830** | 0.907 | 0.976 | 0.847 | 0.831 | **0.973** | 71/73 | 2/2 | 0/0 |  | 0.892 | 0.871 | 0.830 |
| VV only · test_dadu_district | 36 | **0.881** | 0.937 | 0.982 | 0.896 | 0.883 | **0.972** | 33/34 | 2/2 | 0/0 |  | 0.924 | 0.909 | 0.882 |
| VV only · test_dry | 50 | **nan** | nan | nan | nan | nan | **0.960** | 0/0 | 48/50 | 7/7 | 0.615 | nan | nan | nan |
| VV only · river_only_pre_flood (test+other areas) | 20 | **nan** | nan | nan | nan | nan | **1.000** | 0/0 | 20/20 | 20/20 | 0.938 | nan | nan | nan |
