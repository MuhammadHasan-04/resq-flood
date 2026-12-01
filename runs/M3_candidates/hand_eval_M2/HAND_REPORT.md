# Terrain check (height above nearest river): tuning report

Model `runs/M2/best_model.json` · 19 Nov 2026 20:57 · chips with terrain heights: Validation, flood season 68/71, Validation, dry season 49/52, Validation, April rivers 10/10, TEST, flood season (held-out regions) 75/75, TEST, dry season 50/50, TEST, April rivers/lakes 12/20, External, Sen1Floods11 2017 28/28

**Chosen on validation only: check stays OFF (no limit improved validation).** Held-out test with this choice is not worse than without the check.

| Limit | Set | Chips | Correct flood/no-flood | Flood IoU | False-flood pixels | Water ignored (km²) |
|---|---|---|---|---|---|---|
| off | Validation, flood season | 71 | 91.5% | 0.7588 | 1.764% | 0.0 |
| off | Validation, dry season | 52 | 98.1% | – | 0.127% | 0.0 |
| off | Validation, April rivers | 10 | 100.0% | – | 2.305% | 0.0 |
| off | TEST, flood season (held-out regions) | 75 | 98.7% | 0.9005 | 4.918% | 0.0 |
| off | TEST, dry season | 50 | 96.0% | – | 0.658% | 0.0 |
| off | TEST, April rivers/lakes | 20 | 95.0% | – | 2.383% | 0.0 |
| off | External, Sen1Floods11 2017 | 28 | 57.1% | 0.1939 | 2.449% | 0.0 |
| 100 m | Validation, flood season | 71 | 91.5% | 0.7588 | 1.764% | 0.0 |
| 100 m | Validation, dry season | 52 | 98.1% | – | 0.127% | 0.0 |
| 100 m | Validation, April rivers | 10 | 100.0% | – | 2.305% | 0.0 |
| 100 m | TEST, flood season (held-out regions) | 75 | 98.7% | 0.9005 | 4.918% | 0.0 |
| 100 m | TEST, dry season | 50 | 96.0% | – | 0.658% | 0.0 |
| 100 m | TEST, April rivers/lakes | 20 | 95.0% | – | 2.383% | 0.0 |
| 100 m | External, Sen1Floods11 2017 | 28 | 57.1% | 0.1939 | 2.449% | 0.0 |
| 50 m | Validation, flood season | 71 | 91.5% | 0.7588 | 1.764% | 0.0 |
| 50 m | Validation, dry season | 52 | 98.1% | – | 0.127% | 0.0 |
| 50 m | Validation, April rivers | 10 | 100.0% | – | 2.305% | 0.0 |
| 50 m | TEST, flood season (held-out regions) | 75 | 98.7% | 0.9005 | 4.918% | 0.0 |
| 50 m | TEST, dry season | 50 | 96.0% | – | 0.658% | 0.0 |
| 50 m | TEST, April rivers/lakes | 20 | 95.0% | – | 2.383% | 0.0 |
| 50 m | External, Sen1Floods11 2017 | 28 | 57.1% | 0.1939 | 2.448% | 0.0 |
| 30 m | Validation, flood season | 71 | 91.5% | 0.7588 | 1.764% | 0.0 |
| 30 m | Validation, dry season | 52 | 98.1% | – | 0.127% | 0.0 |
| 30 m | Validation, April rivers | 10 | 100.0% | – | 2.305% | 0.0 |
| 30 m | TEST, flood season (held-out regions) | 75 | 98.7% | 0.9005 | 4.918% | 0.0 |
| 30 m | TEST, dry season | 50 | 96.0% | – | 0.658% | 0.0 |
| 30 m | TEST, April rivers/lakes | 20 | 95.0% | – | 2.383% | 0.0 |
| 30 m | External, Sen1Floods11 2017 | 28 | 57.1% | 0.1939 | 2.448% | 0.1 |
| 20 m | Validation, flood season | 71 | 91.5% | 0.7588 | 1.764% | 0.0 |
| 20 m | Validation, dry season | 52 | 98.1% | – | 0.127% | 0.0 |
| 20 m | Validation, April rivers | 10 | 100.0% | – | 2.305% | 0.0 |
| 20 m | TEST, flood season (held-out regions) | 75 | 98.7% | 0.9005 | 4.918% | 1.9 |
| 20 m | TEST, dry season | 50 | 96.0% | – | 0.643% | 0.5 |
| 20 m | TEST, April rivers/lakes | 20 | 95.0% | – | 2.383% | 0.0 |
| 20 m | External, Sen1Floods11 2017 | 28 | 57.1% | 0.194 | 2.441% | 0.1 |
| 15 m | Validation, flood season | 71 | 91.5% | 0.7588 | 1.764% | 0.1 |
| 15 m | Validation, dry season | 52 | 98.1% | – | 0.116% | 0.5 |
| 15 m | Validation, April rivers | 10 | 100.0% | – | 2.305% | 0.0 |
| 15 m | TEST, flood season (held-out regions) | 75 | 98.7% | 0.9005 | 4.918% | 7.5 |
| 15 m | TEST, dry season | 50 | 96.0% | – | 0.606% | 1.7 |
| 15 m | TEST, April rivers/lakes | 20 | 95.0% | – | 2.383% | 0.0 |
| 15 m | External, Sen1Floods11 2017 | 28 | 57.1% | 0.1942 | 2.436% | 0.1 |
| 10 m | Validation, flood season | 71 | 91.5% | 0.7588 | 1.764% | 0.2 |
| 10 m | Validation, dry season | 52 | 98.1% | – | 0.103% | 1.1 |
| 10 m | Validation, April rivers | 10 | 100.0% | – | 2.305% | 0.0 |
| 10 m | TEST, flood season (held-out regions) | 75 | 98.7% | 0.9006 | 4.909% | 34.6 |
| 10 m | TEST, dry season | 50 | 96.0% | – | 0.433% | 7.2 |
| 10 m | TEST, April rivers/lakes | 20 | 95.0% | – | 2.383% | 0.0 |
| 10 m | External, Sen1Floods11 2017 | 28 | 53.6% | 0.1997 | 2.133% | 1.6 |
| 7 m | Validation, flood season | 71 | 91.5% | 0.7587 | 1.764% | 0.8 |
| 7 m | Validation, dry season | 52 | 98.1% | – | 0.098% | 1.3 |
| 7 m | Validation, April rivers | 10 | 100.0% | – | 2.305% | 0.0 |
| 7 m | TEST, flood season (held-out regions) | 75 | 98.7% | 0.8978 | 4.886% | 70.5 |
| 7 m | TEST, dry season | 50 | 96.0% | – | 0.26% | 12.7 |
| 7 m | TEST, April rivers/lakes | 20 | 95.0% | – | 2.383% | 0.0 |
| 7 m | External, Sen1Floods11 2017 | 28 | 50.0% | 0.217 | 1.392% | 5.2 |
| 5 m | Validation, flood season | 71 | 91.5% | 0.7565 | 1.754% | 3.7 |
| 5 m | Validation, dry season | 52 | 98.1% | – | 0.095% | 1.4 |
| 5 m | Validation, April rivers | 10 | 100.0% | – | 2.305% | 0.0 |
| 5 m | TEST, flood season (held-out regions) | 75 | 97.3% | 0.8955 | 4.814% | 104.3 |
| 5 m | TEST, dry season | 50 | 98.0% | – | 0.154% | 16.1 |
| 5 m | TEST, April rivers/lakes | 20 | 95.0% | – | 2.372% | 0.2 |
| 5 m | External, Sen1Floods11 2017 | 28 | 53.6% | 0.2245 | 1.028% | 6.8 |
| 3 m | Validation, flood season | 71 | 90.1% | 0.6816 | 1.559% | 77.1 |
| 3 m | Validation, dry season | 52 | 98.1% | – | 0.089% | 1.9 |
| 3 m | Validation, April rivers | 10 | 100.0% | – | 2.269% | 0.3 |
| 3 m | TEST, flood season (held-out regions) | 75 | 97.3% | 0.8414 | 4.371% | 303.1 |
| 3 m | TEST, dry season | 50 | 98.0% | – | 0.104% | 17.9 |
| 3 m | TEST, April rivers/lakes | 20 | 95.0% | – | 2.328% | 1.0 |
| 3 m | External, Sen1Floods11 2017 | 28 | 53.6% | 0.2282 | 0.86% | 7.6 |