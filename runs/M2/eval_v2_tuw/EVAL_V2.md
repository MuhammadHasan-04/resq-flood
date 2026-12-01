# Evaluation on manifest_v2: runs/M2/best_model.json

20 Nov 2026 04:31 · detector: U-Net + fallback (fused) · single-pol U-Net for VV-only/PNG

| Set | Chips | Correct flood/no-flood | Flood CSI (= IoU) | 95 % interval | Precision | Recall |
|---|---|---|---|---|---|---|
| Test B · 2025 flood (unseen year) | 240 | 217/240 | 0.864 | 0.848 to 0.877 | 0.914 | 0.940 |
| 2024 flood inside the test cells | 42 | 42/42 | 0.691 | 0.653 to 0.727 | 0.698 | 0.986 |
| Validation (2022 val cells + 2023) | 232 | 210/232 | 0.664 | 0.631 to 0.697 | 0.687 | 0.953 |

**by year** (flood sets: Test A, Test B, 2024 in test cells, validation)

| Group | Chips | Correct flood/no-flood | Flood CSI | 95 % interval | Precision | Recall |
|---|---|---|---|---|---|---|
| val · 2022 | 71 | 65/71 | 0.759 | 0.703 to 0.809 | 0.847 | 0.880 |
| val · 2023 | 161 | 145/161 | 0.642 | 0.606 to 0.678 | 0.653 | 0.975 |

**by province** (flood sets: Test A, Test B, 2024 in test cells, validation)

| Group | Chips | Correct flood/no-flood | Flood CSI | 95 % interval | Precision | Recall |
|---|---|---|---|---|---|---|
| Balochistan | 29 | 28/29 | 0.733 | 0.660 to 0.786 | 0.758 | 0.956 |
| Punjab | 304 | 269/304 | 0.806 | 0.782 to 0.827 | 0.846 | 0.944 |
| Sindh | 181 | 172/181 | 0.713 | 0.679 to 0.746 | 0.736 | 0.958 |