# Evaluation on manifest_v2: runs/M3d/best_model.json

20 Nov 2026 06:26 · detector: U-Net + fallback (fused) · single-pol U-Net for VV-only/PNG

| Set | Chips | Correct flood/no-flood | Flood CSI (= IoU) | 95 % interval | Precision | Recall |
|---|---|---|---|---|---|---|
| Test A · 2022 held-out regions | 75 | 74/75 | 0.901 | 0.879 to 0.919 | 0.959 | 0.937 |
| Test B · 2025 flood (unseen year) | 239 | 229/239 | 0.852 | 0.834 to 0.867 | 0.945 | 0.896 |
| 2024 flood inside the test cells | 42 | 40/42 | 0.856 | 0.828 to 0.880 | 0.888 | 0.960 |
| Validation (2022 val cells + 2023) | 232 | 209/232 | 0.796 | 0.772 to 0.820 | 0.862 | 0.913 |
| Test C · 2017 hand labels (Punjab/KP) | 28 | 15/28 | 0.164 | 0.076 to 0.303 | 0.583 | 0.186 |
| Dry season (no flood) | 50 | 45/50 | – (false flood 1.028 % of pixels) | | | |

**by year** (flood sets: Test A, Test B, 2024 in test cells, validation)

| Group | Chips | Correct flood/no-flood | Flood CSI | 95 % interval | Precision | Recall |
|---|---|---|---|---|---|---|
| val · 2022 | 71 | 65/71 | 0.753 | 0.687 to 0.808 | 0.891 | 0.830 |
| val · 2023 | 161 | 144/161 | 0.811 | 0.782 to 0.835 | 0.853 | 0.942 |

**by province** (flood sets: Test A, Test B, 2024 in test cells, validation)

| Group | Chips | Correct flood/no-flood | Flood CSI | 95 % interval | Precision | Recall |
|---|---|---|---|---|---|---|
| Balochistan | 30 | 30/30 | 0.836 | 0.767 to 0.885 | 0.871 | 0.954 |
| Punjab | 303 | 280/303 | 0.837 | 0.822 to 0.852 | 0.929 | 0.895 |
| Sindh | 255 | 242/255 | 0.864 | 0.846 to 0.879 | 0.923 | 0.931 |