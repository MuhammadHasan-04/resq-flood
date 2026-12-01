# Verification report – /home/claude/W/runsM1/M1_unet_r34_lee

2026-10-19 20:32 · TTA False · 347 test cases · 91 checks · run time 5.8 min

## Result: 80/91 checks passed


### 1 scenarios

| Check | Result | Details | Target |
|---|---|---|---|
| S1 flood season, held-out regions | ✅ PASS | 75 scenes · verdict correct 73/75 (97%) · flood IoU 0.896 · precision 0.950 · recall 0.940 | verdict ≥ 95%, IoU ≥ 0.85 |
| S2 Dadu district | ✅ PASS | 36 scenes · verdict correct 35/36 (97%) · flood IoU 0.926 · precision 0.955 · recall 0.969 | verdict ≥ 95%, IoU ≥ 0.88 |
| S3 flood next to a river/lake | ✅ PASS | 12 scenes · verdict correct 12/12 (100%) · flood IoU 0.902 · precision 0.939 · recall 0.958 | verdict ≥ 95%, IoU ≥ 0.85 |
| S4 small floods (1-10 %) | ❌ FAIL | 11 scenes · verdict correct 9/11 (82%) · flood IoU 0.695 · precision 0.908 · recall 0.748 | verdict ≥ 85% |
| S5 dry season, no flood | ❌ FAIL | 50 scenes · verdict correct 40/50 (80%) · false-flood pixels 3.58% | verdict ≥ 90% |
| S6 rivers/lakes only, April 2022 | ❌ FAIL | 20 scenes · verdict correct 15/20 (75%) · false-flood pixels 4.20% | verdict ≥ 90% |
| S7 external Sen1Floods11 2017 (no target) | ✅ PASS | 28 scenes · verdict correct 13/28 (46%) · flood IoU 0.180 · precision 0.312 · recall 0.299 | report only |

### 2 change detection

| Check | Result | Details | Target |
|---|---|---|---|
| flood image + pre-flood image of the same place | ✅ PASS | 19/20 correct | ≥ 90% |
| pre-flood image compared with itself (must be NO FLOOD) | ✅ PASS | 20/20 correct | 100% |

### 3 formats

| Check | Result | Details | Target |
|---|---|---|---|
| flood_with_river · reference GeoTIFF answer is correct | ✅ PASS | FLOOD DETECTED (truth: flood) |  |
| flood_with_river · GeoTIFF 2-band linear | ✅ PASS | FLOOD DETECTED flood 61.56 km² vs reference 61.56 km² (0% diff, limit 20%) | same answer as reference |
| flood_with_river · GeoTIFF 2-band dB | ✅ PASS | FLOOD DETECTED flood 61.56 km² vs reference 61.56 km² (0% diff, limit 20%) | same answer as reference |
| flood_with_river · GeoTIFF dB x100 int16 | ✅ PASS | FLOOD DETECTED flood 61.56 km² vs reference 61.56 km² (0% diff, limit 20%) | same answer as reference |
| flood_with_river · two files VV + VH | ✅ PASS | FLOOD DETECTED flood 61.56 km² vs reference 61.56 km² (0% diff, limit 20%) | same answer as reference |
| flood_with_river · VV band only | ✅ PASS | FLOOD DETECTED flood 59.98 km² vs reference 61.56 km² (3% diff, limit 20%) | same answer as reference |
| flood_with_river · GeoTIFF in UTM 42N | ✅ PASS | FLOOD DETECTED flood 58.05 km² vs reference 61.56 km² (6% diff, limit 20%) | same answer as reference |
| flood_with_river · GeoTIFF 10 m pixels | ✅ PASS | FLOOD DETECTED flood 59.21 km² vs reference 61.56 km² (4% diff, limit 20%) | same answer as reference |
| flood_with_river · GeoTIFF 30 m pixels | ✅ PASS | FLOOD DETECTED flood 55.11 km² vs reference 61.56 km² (10% diff, limit 20%) | same answer as reference |
| flood_with_river · half of the image no-data | ✅ PASS | FLOOD DETECTED flood 23.93 km² vs reference 23.74 km² (1% diff, limit 20%) | same answer as reference |
| flood_with_river · PNG + typed corners | ✅ PASS | FLOOD DETECTED flood 59.9 km² vs reference 61.56 km² (3% diff, limit 35%) | same answer as reference |
| flood_with_river · PNG + centre point | ✅ PASS | FLOOD DETECTED flood 54.33 km² vs reference 61.56 km² (12% diff, limit 35%) | same answer as reference |
| flood_with_river · PNG + world file | ✅ PASS | FLOOD DETECTED flood 59.9 km² vs reference 61.56 km² (3% diff, limit 35%) | same answer as reference |
| flood_with_river · 16-bit PNG + corners | ✅ PASS | FLOOD DETECTED flood 59.9 km² vs reference 61.56 km² (3% diff, limit 35%) | same answer as reference |
| flood_with_river · JPEG + corners | ✅ PASS | FLOOD DETECTED flood 59.88 km² vs reference 61.56 km² (3% diff, limit 35%) | same answer as reference |
| flood_with_river · small crop 96 x 96 px | ✅ PASS | FLOOD DETECTED tiny crop: must run without error | same answer as reference |
| flood_with_river · PNG without location | ✅ PASS | FLOOD DETECTED location-free PNG: river cannot be separated (documented limit) | same answer as reference |
| river_only_april · reference GeoTIFF answer is correct | ❌ FAIL | FLOOD DETECTED (truth: no flood) |  |
| river_only_april · GeoTIFF 2-band linear | ✅ PASS | FLOOD DETECTED flood 11.93 km² vs reference 11.93 km² (0% diff, limit 20%) | same answer as reference |
| river_only_april · GeoTIFF 2-band dB | ✅ PASS | FLOOD DETECTED flood 11.93 km² vs reference 11.93 km² (0% diff, limit 20%) | same answer as reference |
| river_only_april · GeoTIFF dB x100 int16 | ✅ PASS | FLOOD DETECTED flood 11.93 km² vs reference 11.93 km² (0% diff, limit 20%) | same answer as reference |
| river_only_april · two files VV + VH | ✅ PASS | FLOOD DETECTED flood 11.93 km² vs reference 11.93 km² (0% diff, limit 20%) | same answer as reference |
| river_only_april · VV band only | ❌ FAIL | FLOOD DETECTED flood 8.38 km² vs reference 11.93 km² (30% diff, limit 20%) | same answer as reference |
| river_only_april · GeoTIFF in UTM 42N | ❌ FAIL | FLOOD DETECTED flood 6.27 km² vs reference 11.93 km² (47% diff, limit 20%) | same answer as reference |
| river_only_april · GeoTIFF 10 m pixels | ❌ FAIL | FLOOD DETECTED flood 6.88 km² vs reference 11.93 km² (42% diff, limit 20%) | same answer as reference |
| river_only_april · GeoTIFF 30 m pixels | ❌ FAIL | FLOOD DETECTED flood 5.72 km² vs reference 11.93 km² (52% diff, limit 20%) | same answer as reference |
| river_only_april · half of the image no-data | ✅ PASS | FLOOD DETECTED flood 10.29 km² vs reference 9.56 km² (8% diff, limit 20%) | same answer as reference |
| river_only_april · PNG + typed corners | ✅ PASS | FLOOD DETECTED flood 8.38 km² vs reference 11.93 km² (30% diff, limit 35%) | same answer as reference |
| river_only_april · PNG + centre point | ❌ FAIL | FLOOD DETECTED flood 7.33 km² vs reference 11.93 km² (39% diff, limit 35%) | same answer as reference |
| river_only_april · PNG + world file | ✅ PASS | FLOOD DETECTED flood 8.38 km² vs reference 11.93 km² (30% diff, limit 35%) | same answer as reference |
| river_only_april · 16-bit PNG + corners | ✅ PASS | FLOOD DETECTED flood 8.38 km² vs reference 11.93 km² (30% diff, limit 35%) | same answer as reference |
| river_only_april · JPEG + corners | ✅ PASS | FLOOD DETECTED flood 8.65 km² vs reference 11.93 km² (27% diff, limit 35%) | same answer as reference |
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
| dry_land · small crop 96 x 96 px | ✅ PASS | NO FLOOD DETECTED tiny crop: must run without error | same answer as reference |
| dry_land · PNG without location | ✅ PASS | NO FLOOD DETECTED location-free PNG: river cannot be separated (documented limit) | same answer as reference |

### 4 invalid inputs

| Check | Result | Details | Target |
|---|---|---|---|
| all_nodata.tif | ✅ PASS | refused: the image is empty (no valid pixels or a single constant value) |  |
| blank.png | ✅ PASS | refused: the image is empty (no valid pixels or a single constant value) |  |
| colour_photo.jpg | ✅ PASS | refused: this is a COLOUR image (a normal photo, Google-Earth/optical satellite picture or a false- |  |
| document.pdf | ✅ PASS | refused: unsupported file type '.pdf'. Use GeoTIFF (.tif) or PNG/JPG. |  |
| empty.png | ✅ PASS | refused: empty.png is an empty file (0 bytes) |  |
| optical_4band.tif | ✅ PASS | refused: optical_4band.tif has 4 bands (uint16) and no VV/VH band names: it looks like an OPTICAL i |  |
| text_named.tif | ✅ PASS | refused: text_named.tif could not be read as an image (RasterioIOError: '/tmp/resq_invalid_b4riagii |  |
| truncated.tif | ✅ PASS | refused: truncated.tif could not be read as an image (RasterioIOError: Read failed. See previous ex |  |

### 5 fallback

| Check | Result | Details | Target |
|---|---|---|---|
| fallback only · S1 flood season, held-out regions | ✅ PASS | verdict 17/20 correct, flood IoU 0.808 (mode correctly reported as fallback) | runs, labelled |
| fallback only · S6 rivers/lakes only, April 2022 | ✅ PASS | verdict 14/20 correct (mode correctly reported as fallback) | runs, labelled |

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
| C_river_only_same_place_april | ❌ FAIL | expected NO FLOOD DETECTED, got FLOOD DETECTED |  |
| D_lake_only_april | ✅ PASS | expected NO FLOOD DETECTED, got NO FLOOD DETECTED |  |
| E_dry_land | ✅ PASS | expected NO FLOOD DETECTED, got NO FLOOD DETECTED |  |
| F_small_flood | ✅ PASS | expected FLOOD DETECTED, got FLOOD DETECTED |  |
| G_river_only_april_2 | ✅ PASS | expected NO FLOOD DETECTED, got NO FLOOD DETECTED |  |
| H_flood_separate_VV_VH_files | ✅ PASS | expected FLOOD DETECTED, got FLOOD DETECTED |  |
| I_full_Dadu_district_30Aug2022 | ✅ PASS | expected FLOOD DETECTED, got FLOOD DETECTED |  |
| J_png_flood_typed_corners | ✅ PASS | expected FLOOD DETECTED, got FLOOD DETECTED |  |
| K_png_river_only_typed_corners | ❌ FAIL | expected NO FLOOD DETECTED, got FLOOD DETECTED |  |
| L_png_flood_centre_point | ✅ PASS | expected FLOOD DETECTED, got FLOOD DETECTED |  |
| M_png_with_world_file | ✅ PASS | expected FLOOD DETECTED, got FLOOD DETECTED |  |
| N_png_lake_with_bbox_file | ✅ PASS | expected NO FLOOD DETECTED, got NO FLOOD DETECTED |  |
| O_png_flood_with_pre_flood_image | ✅ PASS | expected FLOOD DETECTED, got FLOOD DETECTED |  |
| P_png_river_no_location_no_reference | ✅ PASS | expected ANY, got FLOOD DETECTED |  |
| Q_optical_colour_photo | ✅ PASS | expected REJECTED, got REJECTED |  |
| R_optical_multispectral_raster | ✅ PASS | expected REJECTED, got REJECTED |  |
| S_empty_image | ✅ PASS | expected REJECTED, got REJECTED |  |

## Wrong answers (see failures.png)

- S1 flood season, held-out regions: TW0028
- S1 flood season, held-out regions: TW0332
- S2 Dadu district: TW0332
- S4 small floods (1-10 %): TW0028
- S4 small floods (1-10 %): TW0332
- S5 dry season, no flood: DRY_TW0016_20220420
- S5 dry season, no flood: DRY_TW0027_20220420
- S5 dry season, no flood: DRY_TW0136_20220405
- S5 dry season, no flood: DRY_TW0138_20220408
- S5 dry season, no flood: DRY_TW0146_20220303
- S5 dry season, no flood: DRY_TW0147_20220415
- S5 dry season, no flood: DRY_TW0154_20220526
- S5 dry season, no flood: DRY_TW0234_20220403
- S5 dry season, no flood: DRY_TW0331_20220420
- S5 dry season, no flood: DRY_TW0332_20220216
- S6 rivers/lakes only, April 2022: PRE_TW0138_20220420
- S6 rivers/lakes only, April 2022: PRE_TW0479_20220420
- S6 rivers/lakes only, April 2022: PRE_TW0355_20220420
- S6 rivers/lakes only, April 2022: PRE_TW0536_20220420
- S6 rivers/lakes only, April 2022: PRE_TW0153_20220420
- S7 external Sen1Floods11 2017 (no target): S1F_hand_1027214
- S7 external Sen1Floods11 2017 (no target): S1F_hand_1036366
- S7 external Sen1Floods11 2017 (no target): S1F_hand_167553
- S7 external Sen1Floods11 2017 (no target): S1F_hand_211386
- S7 external Sen1Floods11 2017 (no target): S1F_hand_246718
- S7 external Sen1Floods11 2017 (no target): S1F_hand_35915
- S7 external Sen1Floods11 2017 (no target): S1F_hand_366265
- S7 external Sen1Floods11 2017 (no target): S1F_hand_474121
- S7 external Sen1Floods11 2017 (no target): S1F_hand_548910
- S7 external Sen1Floods11 2017 (no target): S1F_hand_664885
- S7 external Sen1Floods11 2017 (no target): S1F_hand_667363
- S7 external Sen1Floods11 2017 (no target): S1F_hand_712873
- S7 external Sen1Floods11 2017 (no target): S1F_hand_740461
- S7 external Sen1Floods11 2017 (no target): S1F_hand_909806
- S7 external Sen1Floods11 2017 (no target): S1F_hand_9684
- format river_only_april: VV band only
- format river_only_april: GeoTIFF in UTM 42N
- format river_only_april: GeoTIFF 10 m pixels
- format river_only_april: GeoTIFF 30 m pixels
- format river_only_april: PNG + centre point
