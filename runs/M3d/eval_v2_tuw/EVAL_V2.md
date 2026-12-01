# Evaluation on manifest_v2: runs/M3d/best_model.json

20 Nov 2026 06:29 · detector: U-Net + fallback (fused) · single-pol U-Net for VV-only/PNG

| Set | Chips | Correct flood/no-flood | Flood CSI (= IoU) | 95 % interval | Precision | Recall |
|---|---|---|---|---|---|---|
| Test B · 2025 flood (unseen year) | 240 | 212/240 | 0.797 | 0.776 to 0.816 | 0.981 | 0.810 |
| 2024 flood inside the test cells | 42 | 42/42 | 0.751 | 0.718 to 0.781 | 0.799 | 0.925 |
| Validation (2022 val cells + 2023) | 232 | 215/232 | 0.729 | 0.704 to 0.753 | 0.808 | 0.880 |

**by year** (flood sets: Test A, Test B, 2024 in test cells, validation)

| Group | Chips | Correct flood/no-flood | Flood CSI | 95 % interval | Precision | Recall |
|---|---|---|---|---|---|---|
| val · 2022 | 71 | 65/71 | 0.753 | 0.687 to 0.808 | 0.891 | 0.830 |
| val · 2023 | 161 | 150/161 | 0.722 | 0.695 to 0.747 | 0.788 | 0.896 |

**by province** (flood sets: Test A, Test B, 2024 in test cells, validation)

| Group | Chips | Correct flood/no-flood | Flood CSI | 95 % interval | Precision | Recall |
|---|---|---|---|---|---|---|
| Balochistan | 29 | 29/29 | 0.769 | 0.711 to 0.811 | 0.820 | 0.926 |
| Punjab | 304 | 269/304 | 0.772 | 0.751 to 0.791 | 0.937 | 0.815 |
| Sindh | 181 | 171/181 | 0.757 | 0.732 to 0.781 | 0.841 | 0.883 |