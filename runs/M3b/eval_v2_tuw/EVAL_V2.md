# Evaluation on manifest_v2: runs/M3b/best_model.json

20 Nov 2026 05:21 · detector: U-Net + fallback (fused) · single-pol U-Net for VV-only/PNG

| Set | Chips | Correct flood/no-flood | Flood CSI (= IoU) | 95 % interval | Precision | Recall |
|---|---|---|---|---|---|---|
| Test B · 2025 flood (unseen year) | 240 | 197/240 | 0.822 | 0.802 to 0.839 | 0.973 | 0.841 |
| 2024 flood inside the test cells | 42 | 41/42 | 0.747 | 0.714 to 0.778 | 0.800 | 0.918 |
| Validation (2022 val cells + 2023) | 232 | 200/232 | 0.724 | 0.698 to 0.749 | 0.800 | 0.885 |

**by year** (flood sets: Test A, Test B, 2024 in test cells, validation)

| Group | Chips | Correct flood/no-flood | Flood CSI | 95 % interval | Precision | Recall |
|---|---|---|---|---|---|---|
| val · 2022 | 71 | 62/71 | 0.741 | 0.669 to 0.800 | 0.887 | 0.818 |
| val · 2023 | 161 | 138/161 | 0.720 | 0.693 to 0.745 | 0.779 | 0.905 |

**by province** (flood sets: Test A, Test B, 2024 in test cells, validation)

| Group | Chips | Correct flood/no-flood | Flood CSI | 95 % interval | Precision | Recall |
|---|---|---|---|---|---|---|
| Balochistan | 29 | 29/29 | 0.765 | 0.703 to 0.810 | 0.813 | 0.928 |
| Punjab | 304 | 256/304 | 0.792 | 0.771 to 0.810 | 0.926 | 0.845 |
| Sindh | 181 | 153/181 | 0.757 | 0.731 to 0.781 | 0.840 | 0.885 |