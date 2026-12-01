# Flood detector evaluation (/home/claude/W/runsM1/M1_unet_r34_lee)

Settings chosen on the validation split only: {"t_high": 0.7, "t_low": 0.5, "seasonal_occ": 50, "seasonal_as_class": true, "verdict_buffer_px": 0, "verdict_exclude_seasonal": true, "verdict_seasonal_occ": 25, "min_blob_px": 25, "min_frac": 0.04, "min_km2": 4.0, "perm_occ": 80}, radar threshold -14.0 dB.

| Split | Chips | Flood IoU | Flood F1 | Precision | Recall | Water IoU | Flood/no-flood verdict accuracy | Flood chips found | No-flood chips correct | River-only chips correct | False-flood % of pixels (no-flood scenes) | U-Net alone flood IoU | Strict AND flood IoU | Fallback only flood IoU |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| val | 71 | **0.747** | 0.855 | 0.893 | 0.821 | 0.751 | **0.859** | 42/51 | 19/20 | 1/1 |  | 0.761 | 0.721 | 0.667 |
| test | 75 | **0.896** | 0.945 | 0.952 | 0.938 | 0.897 | **0.973** | 71/73 | 2/2 | 0/0 |  | 0.897 | 0.872 | 0.830 |
| test_dadu_district | 36 | **0.926** | 0.962 | 0.956 | 0.967 | 0.927 | **0.972** | 33/34 | 2/2 | 0/0 |  | 0.920 | 0.909 | 0.882 |
| test_external_s1f_hand | 28 | **0.178** | 0.302 | 0.310 | 0.295 | 0.272 | **0.536** | 5/14 | 10/14 | 3/3 |  | 0.182 | 0.182 | 0.168 |
| val_dry | 52 | **nan** | nan | nan | nan | nan | **0.808** | 0/0 | 42/52 | 9/9 | 2.526 | nan | nan | nan |
| test_dry | 50 | **nan** | nan | nan | nan | nan | **0.780** | 0/0 | 39/50 | 4/7 | 3.527 | nan | nan | nan |
| river_only_pre_flood (test+other areas) | 20 | **nan** | nan | nan | nan | nan | **0.750** | 0/0 | 15/20 | 15/20 | 3.617 | nan | nan | nan |
