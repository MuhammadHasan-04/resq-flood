# Verification report – runs/M2/best_model.json

2026-11-23 22:02 · TTA True · 542 test cases · 99 checks · run time 3.5 min

## Result: 99/99 checks passed


### 1 scenarios

| Check | Result | Details | Target |
|---|---|---|---|
| S1 flood season, held-out regions | ✅ PASS | 75 scenes · verdict correct 74/75 (99%) · flood IoU 0.900 · precision 0.932 · recall 0.964 | verdict ≥ 95%, IoU ≥ 0.85 |
| S2 Dadu district | ✅ PASS | 36 scenes · verdict correct 35/36 (97%) · flood IoU 0.927 · precision 0.945 · recall 0.980 | verdict ≥ 95%, IoU ≥ 0.88 |
| S3 flood next to a river/lake | ✅ PASS | 12 scenes · verdict correct 12/12 (100%) · flood IoU 0.901 · precision 0.918 · recall 0.980 | verdict ≥ 95%, IoU ≥ 0.85 |
| S4 small floods (1-10 %) | ✅ PASS | 11 scenes · verdict correct 10/11 (91%) · flood IoU 0.699 · precision 0.819 · recall 0.827 | verdict ≥ 85% |
| S5 dry season, no flood | ✅ PASS | 50 scenes · verdict correct 48/50 (96%) · false-flood pixels 0.66% | verdict ≥ 90% |
| S6 rivers/lakes only, April 2022 | ✅ PASS | 20 scenes · verdict correct 19/20 (95%) · false-flood pixels 2.38% | verdict ≥ 90% |
| S7 external Sen1Floods11 2017 (no target) | ✅ PASS | 28 scenes · verdict correct 16/28 (57%) · flood IoU 0.194 · precision 0.418 · recall 0.266 | report only |

### 2 change detection

| Check | Result | Details | Target |
|---|---|---|---|
| flood image + pre-flood image of the same place | ✅ PASS | 19/20 correct | ≥ 90% |
| pre-flood image compared with itself (must be NO FLOOD) | ✅ PASS | 20/20 correct | 100% |

### 3 formats

| Check | Result | Details | Target |
|---|---|---|---|
| flood_with_river · reference GeoTIFF answer is correct | ✅ PASS | FLOOD DETECTED (truth: flood) |  |
| flood_with_river · GeoTIFF 2-band linear | ✅ PASS | FLOOD DETECTED flood 65.21 km² vs reference 65.21 km² (0% diff, limit 20%) | same answer as reference |
| flood_with_river · GeoTIFF 2-band dB | ✅ PASS | FLOOD DETECTED flood 65.21 km² vs reference 65.21 km² (0% diff, limit 20%) | same answer as reference |
| flood_with_river · GeoTIFF dB x100 int16 | ✅ PASS | FLOOD DETECTED flood 65.21 km² vs reference 65.21 km² (0% diff, limit 20%) | same answer as reference |
| flood_with_river · two files VV + VH | ✅ PASS | FLOOD DETECTED flood 65.21 km² vs reference 65.21 km² (0% diff, limit 20%) | same answer as reference |
| flood_with_river · VV band only | ✅ PASS | FLOOD DETECTED flood 66.38 km² vs reference 65.21 km² (2% diff, limit 20%) | same answer as reference |
| flood_with_river · GeoTIFF in UTM 42N | ✅ PASS | FLOOD DETECTED flood 61.85 km² vs reference 65.21 km² (5% diff, limit 20%) | same answer as reference |
| flood_with_river · GeoTIFF 10 m pixels | ✅ PASS | FLOOD DETECTED flood 62.97 km² vs reference 65.21 km² (3% diff, limit 20%) | same answer as reference |
| flood_with_river · GeoTIFF 30 m pixels | ✅ PASS | FLOOD DETECTED flood 58.5 km² vs reference 65.21 km² (10% diff, limit 20%) | same answer as reference |
| flood_with_river · half of the image no-data | ✅ PASS | FLOOD DETECTED flood 25.27 km² vs reference 25.53 km² (1% diff, limit 20%) | same answer as reference |
| flood_with_river · PNG + typed corners | ✅ PASS | FLOOD DETECTED flood 66.43 km² vs reference 65.21 km² (2% diff, limit 35%) | same answer as reference |
| flood_with_river · PNG + centre point | ✅ PASS | FLOOD DETECTED flood 60.98 km² vs reference 65.21 km² (6% diff, limit 35%) | same answer as reference |
| flood_with_river · PNG + world file | ✅ PASS | FLOOD DETECTED flood 66.43 km² vs reference 65.21 km² (2% diff, limit 35%) | same answer as reference |
| flood_with_river · 16-bit PNG + corners | ✅ PASS | FLOOD DETECTED flood 66.43 km² vs reference 65.21 km² (2% diff, limit 35%) | same answer as reference |
| flood_with_river · JPEG + corners | ✅ PASS | FLOOD DETECTED flood 66.28 km² vs reference 65.21 km² (2% diff, limit 35%) | same answer as reference |
| flood_with_river · Sentinel-1 GRD .zip (raw DN + calibration) | ✅ PASS | FLOOD DETECTED flood 65.18 km² vs reference 65.21 km² (0% diff, limit 20%) | same answer as reference |
| flood_with_river · small crop 96 x 96 px | ✅ PASS | FLOOD DETECTED tiny crop: must run without error | same answer as reference |
| flood_with_river · PNG without location | ✅ PASS | FLOOD DETECTED location-free PNG: river cannot be separated (documented limit) | same answer as reference |
| river_only_april · reference GeoTIFF answer is correct | ✅ PASS | NO FLOOD DETECTED (truth: no flood) |  |
| river_only_april · GeoTIFF 2-band linear | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| river_only_april · GeoTIFF 2-band dB | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| river_only_april · GeoTIFF dB x100 int16 | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| river_only_april · two files VV + VH | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| river_only_april · VV band only | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| river_only_april · GeoTIFF in UTM 42N | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| river_only_april · GeoTIFF 10 m pixels | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| river_only_april · GeoTIFF 30 m pixels | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| river_only_april · half of the image no-data | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| river_only_april · PNG + typed corners | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| river_only_april · PNG + centre point | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| river_only_april · PNG + world file | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| river_only_april · 16-bit PNG + corners | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| river_only_april · JPEG + corners | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| river_only_april · Sentinel-1 GRD .zip (raw DN + calibration) | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| river_only_april · small crop 96 x 96 px | ✅ PASS | NO FLOOD DETECTED tiny crop: must run without error | same answer as reference |
| river_only_april · PNG without location | ✅ PASS | FLOOD DETECTED location-free PNG: river cannot be separated (documented limit) | same answer as reference |
| dry_land · reference GeoTIFF answer is correct | ✅ PASS | NO FLOOD DETECTED (truth: no flood) |  |
| dry_land · GeoTIFF 2-band linear | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| dry_land · GeoTIFF 2-band dB | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| dry_land · GeoTIFF dB x100 int16 | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| dry_land · two files VV + VH | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| dry_land · VV band only | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| dry_land · GeoTIFF in UTM 42N | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| dry_land · GeoTIFF 10 m pixels | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| dry_land · GeoTIFF 30 m pixels | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| dry_land · half of the image no-data | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| dry_land · PNG + typed corners | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| dry_land · PNG + centre point | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| dry_land · PNG + world file | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| dry_land · 16-bit PNG + corners | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| dry_land · JPEG + corners | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| dry_land · Sentinel-1 GRD .zip (raw DN + calibration) | ✅ PASS | NO FLOOD DETECTED | same answer as reference |
| dry_land · small crop 96 x 96 px | ✅ PASS | NO FLOOD DETECTED tiny crop: must run without error | same answer as reference |
| dry_land · PNG without location | ✅ PASS | NO FLOOD DETECTED location-free PNG: river cannot be separated (documented limit) | same answer as reference |

### 4 invalid inputs

| Check | Result | Details | Target |
|---|---|---|---|
| all_nodata.tif | ✅ PASS | refused: the image is empty (no valid pixels or a single constant value) |  |
| blank.png | ✅ PASS | refused: the image is empty (no valid pixels or a single constant value) |  |
| colour_photo.jpg | ✅ PASS | refused: this is a COLOUR image (a normal photo, Google-Earth/optical satellite picture or a false- |  |
| document.pdf | ✅ PASS | refused: unsupported file type '.pdf'. Use GeoTIFF (.tif), a Sentinel-1 GRD .zip or PNG/JPG. |  |
| empty.png | ✅ PASS | refused: empty.png is an empty file (0 bytes) |  |
| optical_4band.tif | ✅ PASS | refused: optical_4band.tif has 4 bands (uint16) and no VV/VH band names: it looks like an OPTICAL i |  |
| text_named.tif | ✅ PASS | refused: text_named.tif could not be read as an image (RasterioIOError: '/tmp/resq_invalid_hmopowvd |  |
| truncated.tif | ✅ PASS | refused: truncated.tif could not be read as an image (RasterioIOError: Read failed. See previous ex |  |

### 5 fallback

| Check | Result | Details | Target |
|---|---|---|---|
| fallback only · S1 flood season, held-out regions | ✅ PASS | verdict 16/20 correct, flood IoU 0.618 (mode correctly reported as fallback) | runs, labelled |
| fallback only · S6 rivers/lakes only, April 2022 | ✅ PASS | verdict 18/20 correct (mode correctly reported as fallback) | runs, labelled |

### 6 stability

| Check | Result | Details | Target |
|---|---|---|---|
| identical result when run twice | ✅ PASS | pixel-identical |  |
| TTA vs no-TTA verdict agreement | ✅ PASS | 6/6 |  |

### 7 demo pack

| Check | Result | Details | Target |
|---|---|---|---|
| A_dadu_flood | ✅ PASS | expected FLOOD DETECTED, got FLOOD DETECTED |  |
| B_flood_and_river | ✅ PASS | expected FLOOD DETECTED, got FLOOD DETECTED |  |
| C_river_only_same_place_april | ✅ PASS | expected NO FLOOD DETECTED, got NO FLOOD DETECTED |  |
| D_lake_only_april | ✅ PASS | expected NO FLOOD DETECTED, got NO FLOOD DETECTED |  |
| E_dry_land | ✅ PASS | expected NO FLOOD DETECTED, got NO FLOOD DETECTED |  |
| F_small_flood | ✅ PASS | expected FLOOD DETECTED, got FLOOD DETECTED |  |
| G_river_only_april_2 | ✅ PASS | expected NO FLOOD DETECTED, got NO FLOOD DETECTED |  |
| H_flood_separate_VV_VH_files | ✅ PASS | expected FLOOD DETECTED, got FLOOD DETECTED |  |
| I_full_Dadu_district_30Aug2022 | ✅ PASS | expected FLOOD DETECTED, got FLOOD DETECTED |  |
| J_png_flood_typed_corners | ✅ PASS | expected FLOOD DETECTED, got FLOOD DETECTED |  |
| K_png_river_only_typed_corners | ✅ PASS | expected NO FLOOD DETECTED, got NO FLOOD DETECTED |  |
| L_png_flood_centre_point | ✅ PASS | expected FLOOD DETECTED, got FLOOD DETECTED |  |
| M_png_with_world_file | ✅ PASS | expected FLOOD DETECTED, got FLOOD DETECTED |  |
| N_png_lake_with_bbox_file | ✅ PASS | expected NO FLOOD DETECTED, got NO FLOOD DETECTED |  |
| O_png_flood_with_pre_flood_image | ✅ PASS | expected FLOOD DETECTED, got FLOOD DETECTED |  |
| P_png_river_no_location_no_reference | ✅ PASS | expected ANY, got FLOOD DETECTED |  |
| Q_optical_colour_photo | ✅ PASS | expected REJECTED, got REJECTED |  |
| R_optical_multispectral_raster | ✅ PASS | expected REJECTED, got REJECTED |  |
| S_empty_image | ✅ PASS | expected REJECTED, got REJECTED |  |

### 8 VV-only scenarios

| Check | Result | Details | Target |
|---|---|---|---|
| VV only · S1 flood season, held-out regions | ✅ PASS | 75 scenes · verdict correct 74/75 (99%) · flood IoU 0.895 · precision 0.931 · recall 0.959 | verdict ≥ 95%, IoU ≥ 0.8 |
| VV only · S2 Dadu district | ✅ PASS | 36 scenes · verdict correct 35/36 (97%) · flood IoU 0.927 · precision 0.950 · recall 0.976 | verdict ≥ 95%, IoU ≥ 0.83 |
| VV only · S4 small floods (1-10 %) | ✅ PASS | 11 scenes · verdict correct 10/11 (91%) · flood IoU 0.681 · precision 0.819 · recall 0.802 | verdict ≥ 85% |
| VV only · S5 dry season, no flood | ✅ PASS | 50 scenes · verdict correct 48/50 (96%) · false-flood pixels 0.62% | verdict ≥ 90% |
| VV only · S6 rivers/lakes only, April 2022 | ✅ PASS | 20 scenes · verdict correct 20/20 (100%) · false-flood pixels 1.46% | verdict ≥ 90% |

## Wrong answers (see failures.png)

- S1 flood season, held-out regions: TW0332
- S2 Dadu district: TW0332
- S4 small floods (1-10 %): TW0332
- S5 dry season, no flood: DRY_TW0147_20220415
- S5 dry season, no flood: DRY_TW0288_20220511
- S6 rivers/lakes only, April 2022: PRE_TW0536_20220420
- S7 external Sen1Floods11 2017 (no target): S1F_hand_1027214
- S7 external Sen1Floods11 2017 (no target): S1F_hand_1036366
- S7 external Sen1Floods11 2017 (no target): S1F_hand_211386
- S7 external Sen1Floods11 2017 (no target): S1F_hand_246718
- S7 external Sen1Floods11 2017 (no target): S1F_hand_35915
- S7 external Sen1Floods11 2017 (no target): S1F_hand_548910
- S7 external Sen1Floods11 2017 (no target): S1F_hand_667363
- S7 external Sen1Floods11 2017 (no target): S1F_hand_712873
- S7 external Sen1Floods11 2017 (no target): S1F_hand_740461
- S7 external Sen1Floods11 2017 (no target): S1F_hand_909806
- S7 external Sen1Floods11 2017 (no target): S1F_hand_94095
- S7 external Sen1Floods11 2017 (no target): S1F_hand_9684
- VV only · S1 flood season, held-out regions: TW0332
- VV only · S2 Dadu district: TW0332
- VV only · S4 small floods (1-10 %): TW0332
- VV only · S5 dry season, no flood: DRY_TW0027_20220420
- VV only · S5 dry season, no flood: DRY_TW0147_20220415
