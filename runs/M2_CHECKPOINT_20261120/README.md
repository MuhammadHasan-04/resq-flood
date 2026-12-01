# Checkpoint of model M2 (20 Nov 2026)

Saved before any fine-tuning for Khyber Pakhtunkhwa / Balochistan, so the working model can always be restored
byte for byte. `SHA256SUMS` holds the fingerprint of every file; the two weight files match the originals:

| File | SHA-256 (first 16) |
|---|---|
| `M2_C6_r34_lee_plus_weak/best.pt` (main U-Net, VV+VH) | a33aae561c4c6c44 |
| `M2_VV_single_pol/best.pt` (VV-only U-Net for PNG/JPG and single-band input) | a6d53ce4696da0d3 |
| `M2/best_model.json`, `M2/detector.json` (pointer and tuned detector settings) | 36f029733ed40331, 249f16feb89da9e6 |
| `norm_stats.json` (input normalisation) | 526295f88fe8cfc4 |
| `code/` detect.py, sar_io.py, live_s1.py, detect_api.py as on 20 Nov | see SHA256SUMS |

State verified on 20 Nov 2026 with these files: demo 19/19, edge cases 100/100, web service 44/44, 16 detector unit
tests; live test 12/12 real flood passes detected, 42/44 dry-season places correct with the dry-season comparison.

## Restore

From the repo root, inside WSL:

```bash
cd runs/M2_CHECKPOINT_20261120 && sha256sum -c SHA256SUMS && cd ../..
cp runs/M2_CHECKPOINT_20261120/M2/best_model.json runs/M2_CHECKPOINT_20261120/M2/detector.json runs/M2/
cp runs/M2_CHECKPOINT_20261120/M2_C6_r34_lee_plus_weak/best.pt runs/M2_C6_r34_lee_plus_weak/
cp runs/M2_CHECKPOINT_20261120/M2_VV_single_pol/best.pt runs/M2_VV_single_pol/
```

A fine-tuned candidate is written to its own folder (never over these files), so a restore is only needed if a
pointer file was changed.
