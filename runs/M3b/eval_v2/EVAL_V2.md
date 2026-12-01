# Evaluation on manifest_v2: runs/M3b/best_model.json

20 Nov 2026 05:18 · detector: U-Net + fallback (fused) · single-pol U-Net for VV-only/PNG

| Set | Chips | Correct flood/no-flood | Flood CSI (= IoU) | 95 % interval | Precision | Recall |
|---|---|---|---|---|---|---|
| Test A · 2022 held-out regions | 75 | 74/75 | 0.902 | 0.881 to 0.919 | 0.958 | 0.939 |
| Test B · 2025 flood (unseen year) | 239 | 217/239 | 0.860 | 0.843 to 0.873 | 0.930 | 0.919 |
| 2024 flood inside the test cells | 42 | 41/42 | 0.853 | 0.822 to 0.878 | 0.889 | 0.954 |
| Validation (2022 val cells + 2023) | 232 | 212/232 | 0.790 | 0.764 to 0.814 | 0.852 | 0.915 |
| Test C · 2017 hand labels (Punjab/KP) | 28 | 15/28 | 0.214 | 0.119 to 0.400 | 0.581 | 0.253 |
| Dry season (no flood) | 50 | 49/50 | – (false flood 0.674 % of pixels) | | | |

**by year** (flood sets: Test A, Test B, 2024 in test cells, validation)

| Group | Chips | Correct flood/no-flood | Flood CSI | 95 % interval | Precision | Recall |
|---|---|---|---|---|---|---|
| val · 2022 | 71 | 62/71 | 0.741 | 0.669 to 0.800 | 0.887 | 0.818 |
| val · 2023 | 161 | 150/161 | 0.806 | 0.779 to 0.831 | 0.842 | 0.950 |

**by province** (flood sets: Test A, Test B, 2024 in test cells, validation)

| Group | Chips | Correct flood/no-flood | Flood CSI | 95 % interval | Precision | Recall |
|---|---|---|---|---|---|---|
| Balochistan | 30 | 30/30 | 0.830 | 0.760 to 0.883 | 0.863 | 0.956 |
| Punjab | 303 | 278/303 | 0.840 | 0.823 to 0.853 | 0.911 | 0.915 |
| Sindh | 255 | 236/255 | 0.865 | 0.847 to 0.880 | 0.921 | 0.933 |