# Evaluation on manifest_v2: runs/M2/best_model.json

20 Nov 2026 02:51 · detector: U-Net + fallback (fused) · single-pol U-Net for VV-only/PNG

| Set | Chips | Correct flood/no-flood | Flood CSI (= IoU) | 95 % interval | Precision | Recall |
|---|---|---|---|---|---|---|
| Test A · 2022 held-out regions | 75 | 74/75 | 0.900 | 0.879 to 0.919 | 0.932 | 0.964 |
| Test B · 2025 flood (unseen year) | 239 | 226/239 | 0.825 | 0.806 to 0.843 | 0.840 | 0.979 |
| 2024 flood inside the test cells | 42 | 40/42 | 0.730 | 0.678 to 0.775 | 0.733 | 0.994 |
| Validation (2022 val cells + 2023) | 232 | 204/232 | 0.666 | 0.626 to 0.707 | 0.686 | 0.958 |
| Test C · 2017 hand labels (Punjab/KP) | 28 | 16/28 | 0.194 | 0.114 to 0.342 | 0.418 | 0.266 |
| Dry season (no flood) | 50 | 48/50 | – (false flood 0.658 % of pixels) | | | |

**by year** (flood sets: Test A, Test B, 2024 in test cells, validation)

| Group | Chips | Correct flood/no-flood | Flood CSI | 95 % interval | Precision | Recall |
|---|---|---|---|---|---|---|
| val · 2022 | 71 | 65/71 | 0.759 | 0.703 to 0.809 | 0.847 | 0.880 |
| val · 2023 | 161 | 139/161 | 0.642 | 0.592 to 0.686 | 0.647 | 0.986 |

**by province** (flood sets: Test A, Test B, 2024 in test cells, validation)

| Group | Chips | Correct flood/no-flood | Flood CSI | 95 % interval | Precision | Recall |
|---|---|---|---|---|---|---|
| Balochistan | 30 | 29/30 | 0.753 | 0.661 to 0.822 | 0.777 | 0.961 |
| Punjab | 303 | 276/303 | 0.784 | 0.761 to 0.806 | 0.799 | 0.977 |
| Sindh | 255 | 239/255 | 0.798 | 0.767 to 0.825 | 0.820 | 0.967 |