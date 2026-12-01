# Evaluation on manifest_v2: runs/M3a/best_model.json

20 Nov 2026 04:34 · detector: U-Net + fallback (fused) · single-pol U-Net for VV-only/PNG

| Set | Chips | Correct flood/no-flood | Flood CSI (= IoU) | 95 % interval | Precision | Recall |
|---|---|---|---|---|---|---|
| Test B · 2025 flood (unseen year) | 240 | 201/240 | 0.788 | 0.765 to 0.809 | 0.981 | 0.801 |
| 2024 flood inside the test cells | 42 | 41/42 | 0.751 | 0.718 to 0.782 | 0.804 | 0.919 |
| Validation (2022 val cells + 2023) | 232 | 205/232 | 0.726 | 0.701 to 0.751 | 0.819 | 0.866 |

**by year** (flood sets: Test A, Test B, 2024 in test cells, validation)

| Group | Chips | Correct flood/no-flood | Flood CSI | 95 % interval | Precision | Recall |
|---|---|---|---|---|---|---|
| val · 2022 | 71 | 63/71 | 0.750 | 0.684 to 0.805 | 0.897 | 0.821 |
| val · 2023 | 161 | 142/161 | 0.720 | 0.691 to 0.745 | 0.799 | 0.880 |

**by province** (flood sets: Test A, Test B, 2024 in test cells, validation)

| Group | Chips | Correct flood/no-flood | Flood CSI | 95 % interval | Precision | Recall |
|---|---|---|---|---|---|---|
| Balochistan | 29 | 29/29 | 0.774 | 0.718 to 0.814 | 0.825 | 0.926 |
| Punjab | 304 | 262/304 | 0.765 | 0.742 to 0.785 | 0.940 | 0.804 |
| Sindh | 181 | 156/181 | 0.754 | 0.728 to 0.778 | 0.848 | 0.872 |