# Before-and-after model vs single-image model (same chips)

single: `runs/M3d_v2_tuwlabels/best.pt` · before+after: `runs/M3c_v2_bitemporal/best.pt` · 20 Nov 2026 07:22
Water threshold chosen on the validation pairs only, then applied to the test sets. Flood IoU.

| Set | Chips | Single image | Before + after |
|---|---|---|---|
| val | 207 | 0.717 | 0.717 |
| test | 50 | 0.904 | 0.894 |
| test_unseen_2025 | 231 | 0.791 | 0.833 |
| test_extra_2024 | 41 | 0.749 | 0.752 |

Thresholds: single image 0.7, before + after 0.7