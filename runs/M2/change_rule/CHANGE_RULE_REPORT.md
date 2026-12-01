# Change rule with a dry-season image (/mnt/c/Users/ha797/Documents/Codex/2026-08-24/th/ResQFlood/runs/M2/best_model.json)

20 Nov 2026 18:01

Flood IoU / correct flood-no-flood verdicts. `original` = water in the dry-season image counts as permanent water; a number = flood must be at least that many dB darker than in the dry-season image.
Chosen on validation only: **3.0 dB**.

| Rule | val | test | test_unseen_2025 | test_extra_2024 |
|---|---|---|---|---|
| original | 0.642 · 182/207 | 0.897 · 49/50 | 0.775 · 208/231 | 0.719 · 39/41 |
| 0.0 dB | 0.659 · 184/207 | 0.896 · 48/50 | 0.791 · 207/231 | 0.745 · 39/41 |
| 1.0 dB | 0.676 · 183/207 | 0.890 · 47/50 | 0.797 · 207/231 | 0.766 · 39/41 |
| 2.0 dB | 0.699 · 185/207 | 0.874 · 46/50 | 0.791 · 203/231 | 0.787 · 39/41 |
| 3.0 dB | 0.719 · 184/207 | 0.844 · 46/50 | 0.761 · 198/231 | 0.791 · 40/41 |
| 4.0 dB | 0.714 · 181/207 | 0.798 · 45/50 | 0.700 · 190/231 | 0.753 · 41/41 |
| 5.0 dB | 0.655 · 171/207 | 0.735 · 43/50 | 0.606 · 180/231 | 0.653 · 40/41 |