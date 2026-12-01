# Evaluation on manifest_v2: runs/M3a/best_model.json

20 Nov 2026 04:08 · detector: U-Net + fallback (fused) · single-pol U-Net for VV-only/PNG

| Set | Chips | Correct flood/no-flood | Flood CSI (= IoU) | 95 % interval | Precision | Recall |
|---|---|---|---|---|---|---|
| Test A · 2022 held-out regions | 75 | 74/75 | 0.900 | 0.879 to 0.917 | 0.961 | 0.934 |
| Test B · 2025 flood (unseen year) | 239 | 218/239 | 0.847 | 0.830 to 0.863 | 0.947 | 0.890 |
| 2024 flood inside the test cells | 42 | 41/42 | 0.858 | 0.829 to 0.881 | 0.894 | 0.954 |
| Validation (2022 val cells + 2023) | 232 | 213/232 | 0.799 | 0.774 to 0.822 | 0.875 | 0.902 |
| Test C · 2017 hand labels (Punjab/KP) | 28 | 15/28 | 0.156 | 0.087 to 0.260 | 0.510 | 0.184 |
| Dry season (no flood) | 50 | 46/50 | – (false flood 1.289 % of pixels) | | | |

**by year** (flood sets: Test A, Test B, 2024 in test cells, validation)

| Group | Chips | Correct flood/no-flood | Flood CSI | 95 % interval | Precision | Recall |
|---|---|---|---|---|---|---|
| val · 2022 | 71 | 63/71 | 0.750 | 0.684 to 0.805 | 0.897 | 0.821 |
| val · 2023 | 161 | 150/161 | 0.816 | 0.787 to 0.839 | 0.868 | 0.931 |

**by province** (flood sets: Test A, Test B, 2024 in test cells, validation)

| Group | Chips | Correct flood/no-flood | Flood CSI | 95 % interval | Precision | Recall |
|---|---|---|---|---|---|---|
| Balochistan | 30 | 30/30 | 0.848 | 0.789 to 0.891 | 0.882 | 0.956 |
| Punjab | 303 | 281/303 | 0.833 | 0.817 to 0.847 | 0.933 | 0.886 |
| Sindh | 255 | 235/255 | 0.864 | 0.846 to 0.879 | 0.928 | 0.925 |