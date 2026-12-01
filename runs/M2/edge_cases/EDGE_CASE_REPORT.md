# Edge-case stress test: 100/100 passed

Model: `/mnt/c/Users/ha797/Documents/Codex/2026-08-24/th/ResQFlood/runs/M2/best_model.json` · detector: U-Net + fallback (fused) · single-pol U-Net for VV-only/PNG · run time 0.6 min · 23 Nov 2026 21:58

Each case runs through the same code as the interface. FLOOD / NOFLOOD = exact verdict required; REJECT = must be refused with a clear message; NOCRASH = any answer or a clean refusal, never a crash.

## File formats and odd images (33/33)

| ID | Case | Required | Got | Result | s | Detail |
|---|---|---|---|---|---|---|
| F01 | PNG with upper-case extension (.PNG) | FLOOD | FLOOD | PASS | 2.8 | 66.17 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| F02 | BMP image | FLOOD | FLOOD | PASS | 0.3 | 66.17 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| F03 | WEBP image | FLOOD | FLOOD | PASS | 0.3 | 66.19 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| F04 | GIF image (not a supported type) | REJECT | REJECT | PASS | 0.0 | unsupported file type '.gif'. Use GeoTIFF (.tif), a Sentinel-1 GRD .zip or PNG/JPG. |
| F05 | plain 8-bit TIFF without georeferencing | NOCRASH | FLOOD | PASS | 0.1 | 78.38 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| F06 | RGBA PNG, one third transparent | FLOOD | FLOOD | PASS | 0.4 | 38.33 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| F07 | palette (indexed) PNG | FLOOD | FLOOD | PASS | 0.3 | 66.17 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| F08 | 1-bit black/white PNG | NOCRASH | NOFLOOD | PASS | 0.2 | 0.25 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| F09 | CMYK JPEG | NOCRASH | FLOOD | PASS | 0.3 | 66.02 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| F10 | JPEG, heavy compression (quality 10) | FLOOD | FLOOD | PASS | 0.2 | 66.22 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| F11 | 16-bit PNG | FLOOD | FLOOD | PASS | 0.2 | 66.17 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| F12 | tiny PNG, 8 x 8 pixels | REJECT | REJECT | PASS | 0.0 | the image is too small to analyse (8 x 8 pixels). At least 32 x 32 pixels of about 20 m (640 m on the ground) are needed. |
| F13 | 1 x 1 pixel PNG | REJECT | REJECT | PASS | 0.0 | the image is empty (no valid pixels or a single constant value) |
| F14 | extreme strip, 3000 x 24 pixels | REJECT | REJECT | PASS | 0.0 | the image is too small to analyse (3000 x 24 pixels). At least 32 x 32 pixels of about 20 m (640 m on the ground) are needed. |
| F15 | file name with spaces, brackets and Urdu letters | FLOOD | FLOOD | PASS | 0.2 | 66.17 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| F16 | file without an extension | REJECT | REJECT | PASS | 0.0 | unsupported file type ''. Use GeoTIFF (.tif), a Sentinel-1 GRD .zip or PNG/JPG. |
| F17 | PNG content saved with a .jpg name | FLOOD | FLOOD | PASS | 0.2 | 66.17 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| F18 | JPEG content saved with a .tif name | NOCRASH | FLOOD | PASS | 0.1 | 78.3 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| F19 | radar screenshot with small coloured annotations | NOCRASH | FLOOD | PASS | 0.2 | 65.84 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| F20 | grey non-radar picture (cannot be told from radar) | NOCRASH | FLOOD | PASS | 0.1 | 67.63 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| F21 | inverted (negative) radar PNG | NOCRASH | FLOOD | PASS | 0.2 | 22.83 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| F22a | PDF file uploaded | REJECT | REJECT | PASS | 0.0 | unsupported file type '.pdf'. Use GeoTIFF (.tif), a Sentinel-1 GRD .zip or PNG/JPG. |
| F22b | TXT file uploaded | REJECT | REJECT | PASS | 0.0 | no image file among the uploads |
| F22c | DOCX file uploaded | REJECT | REJECT | PASS | 0.0 | unsupported file type '.docx'. Use GeoTIFF (.tif), a Sentinel-1 GRD .zip or PNG/JPG. |
| F23 | text file named .png | REJECT | REJECT | PASS | 0.1 | text_named.png could not be read as an image (UnidentifiedImageError: cannot identify image file '/tmp/resq_edge_t6ymkir5/c024/text_named.png'). Is th |
| F24 | truncated PNG (half the bytes) | NOCRASH | REJECT | PASS | 0.0 | truncated.png could not be read as an image (OSError: image file is truncated). Is the file complete and really a GeoTIFF/PNG/JPG? |
| F25 | 0-byte .tif | REJECT | REJECT | PASS | 0.0 | empty.tif is an empty file (0 bytes) |
| F26 | zip that holds a GeoTIFF, not a Sentinel-1 product | REJECT | REJECT | PASS | 0.0 | tif_inside.zip is a zip file but not a Sentinel-1 SAFE product (no measurement/*.tiff). Unzip it and upload the GeoTIFF(s), or upload the original Sen |
| F27 | corrupted zip | REJECT | REJECT | PASS | 0.0 | broken.zip could not be read as an image (BadZipFile: File is not a zip file). Is the file complete and really a GeoTIFF/PNG/JPG? |
| F28 | the colour demo photo converted to grey | NOCRASH | FLOOD | PASS | 0.1 | 23.95 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| F29 | colour photo given as PNG | REJECT | REJECT | PASS | 0.0 | this is a COLOUR image (a normal photo, Google-Earth/optical satellite picture or a false-colour composite). The detector reads radar (Sentinel-1) bac |
| F30 | label (ground-truth) file uploaded instead of the radar chip | REJECT | REJECT | PASS | 0.0 | DRY_TW0000_20220511.tif is a LABEL / mask file (bands: water, flood, permanent_water, valid; values 0, 1, 255), not a radar image. It holds the ground |
| F31 | the radar chip with the same name from the sar folder | NOFLOOD | NOFLOOD | PASS | 0.3 | 0.29 km² flood · U-Net + fallback (fused) |

## Typed locations and pixel size (17/17)

| ID | Case | Required | Got | Result | s | Detail |
|---|---|---|---|---|---|---|
| L01 | location is text ('abc') | REJECT | REJECT | PASS | 0.0 | location: give 4 numbers (west south east north) or 2 numbers (latitude, longitude) |
| L02 | location with 3 numbers | REJECT | REJECT | PASS | 0.0 | location: give 4 numbers (west south east north) or 2 numbers (latitude, longitude) |
| L03 | corners typed as south west north east (lat/lon swapped) | FLOOD | FLOOD | PASS | 0.3 | 66.17 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| L04 | centre typed as lon, lat (swapped) | FLOOD | FLOOD | PASS | 0.2 | 79.13 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| L05 | west larger than east | REJECT | REJECT | PASS | 0.0 | corners must be: west south east north (degrees), with west < east and south < north |
| L06 | latitude out of range | REJECT | REJECT | PASS | 0.0 | corners must be: west south east north (degrees), with west < east and south < north |
| L07 | corners 20 degrees apart for a 512 px image | REJECT | REJECT | PASS | 0.0 | This location (W 60, S 20, E 80, N 40) for an image 512 pixels wide gives pixels of 3766 m. Sentinel-1 images have 10 to 40 m pixels (quick-looks up t |
| L08 | corners 1 metre apart | REJECT | REJECT | PASS | 0.0 | This location (W 67.8, S 26.6, E 67.8, N 26.6) for an image 512 pixels wide gives pixels of 0.001944 m. Sentinel-1 images have 10 to 40 m pixels (quic |
| L09 | corners with labels and commas | FLOOD | FLOOD | PASS | 0.3 | 66.17 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| L10 | location in the open sea | NOCRASH | FLOOD | PASS | 0.2 | 68.72 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| L11 | centre point with pixel size 0 | REJECT | REJECT | PASS | 0.0 | The pixel size typed for this image gives pixels of 0 m. Sentinel-1 images have 10 to 40 m pixels (quick-looks up to a few hundred metres), so a value |
| L12 | centre point with negative pixel size | REJECT | REJECT | PASS | 0.0 | The pixel size typed for this image gives pixels of -20 m. Sentinel-1 images have 10 to 40 m pixels (quick-looks up to a few hundred metres), so a val |
| L13 | centre point with pixel size 5000 m | REJECT | REJECT | PASS | 0.0 | The pixel size typed for this image gives pixels of 5000 m. Sentinel-1 images have 10 to 40 m pixels (quick-looks up to a few hundred metres), so a va |
| L14 | no location, pixel size empty | NOCRASH | FLOOD | PASS | 0.1 | 78.38 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| L15 | location far outside Pakistan, no JRC tile on disk | NOCRASH | FLOOD | PASS | 0.2 | 52.76 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| L16 | location with degree signs and N/E letters | FLOOD | FLOOD | PASS | 0.2 | 66.17 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| L17 | location with Unicode minus and extra spaces | NOCRASH | FLOOD | PASS | 0.2 | 66.17 km² flood · U-Net (single-polarisation model) + fallback (fused) |

## GeoTIFF variants (26/26)

| ID | Case | Required | Got | Result | s | Detail |
|---|---|---|---|---|---|---|
| G01 | single band (VV only) | FLOOD | FLOOD | PASS | 0.2 | 87.91 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| G02 | 3 bands named VV, VH, ratio | FLOOD | FLOOD | PASS | 0.2 | 88.2 km² flood · U-Net + fallback (fused) |
| G03 | bands stored as VH, VV with names | FLOOD | FLOOD | PASS | 0.2 | 88.2 km² flood · U-Net + fallback (fused) |
| G04 | bands stored as VH, VV without names | FLOOD | FLOOD | PASS | 0.2 | 88.2 km² flood · U-Net + fallback (fused) |
| G05 | two files, VH uploaded before VV | FLOOD | FLOOD | PASS | 0.2 | 88.2 km² flood · U-Net + fallback (fused) |
| G06 | two files with names a.tif / b.tif (VH first) | FLOOD | FLOOD | PASS | 0.3 | 88.2 km² flood · U-Net + fallback (fused) |
| G07 | VV and VH files of different size | NOCRASH | FLOOD | PASS | 0.2 | 87.91 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| G08 | float64 data | FLOOD | FLOOD | PASS | 0.1 | 88.2 km² flood · U-Net + fallback (fused) |
| G09 | zeros used as no-data, not declared | FLOOD | FLOOD | PASS | 0.2 | 55.15 km² flood · U-Net + fallback (fused) |
| G10 | all values NaN | REJECT | REJECT | PASS | 0.0 | the image is empty (no valid pixels or a single constant value) |
| G11 | one constant value | REJECT | REJECT | PASS | 0.0 | the image is empty (no valid pixels or a single constant value) |
| G12 | scattered negative and infinite values | FLOOD | FLOOD | PASS | 0.2 | 88.01 km² flood · U-Net + fallback (fused) |
| G14 | rotated geotransform | NOCRASH | FLOOD | PASS | 0.2 | 78.55 km² flood · U-Net + fallback (fused) |
| G15 | Web Mercator projection (EPSG:3857) | FLOOD | FLOOD | PASS | 0.2 | 87.58 km² flood · U-Net + fallback (fused) |
| G16 | coarse 100 m pixels | NOCRASH | FLOOD | PASS | 0.2 | 83.51 km² flood · U-Net + fallback (fused) |
| G17 | 16 x 16 pixel crop | REJECT | REJECT | PASS | 0.0 | the image is too small to analyse (17 x 17 pixels). At least 32 x 32 pixels of about 20 m (640 m on the ground) are needed. |
| G18 | 1 x 512 pixel strip | REJECT | REJECT | PASS | 0.0 | the image is too small to analyse (512 x 2 pixels). At least 32 x 32 pixels of about 20 m (640 m on the ground) are needed. |
| G19 | LZW-compressed, tiled | FLOOD | FLOOD | PASS | 0.2 | 88.2 km² flood · U-Net + fallback (fused) |
| G20 | 8-bit display GeoTIFF with 2 bands | NOCRASH | FLOOD | PASS | 0.2 | 88.44 km² flood · U-Net + fallback (fused) |
| G21 | dB data with undeclared -9999 no-data | FLOOD | FLOOD | PASS | 0.3 | 63.57 km² flood · U-Net + fallback (fused) |
| G22 | 2-band TIFF without any coordinate system | FLOOD | FLOOD | PASS | 0.1 | 98.69 km² flood · U-Net + fallback (fused) |
| G24 | 4 bands named VV, VH, angle, mask | FLOOD | FLOOD | PASS | 0.2 | 88.2 km² flood · U-Net + fallback (fused) |
| G25 | scene located in Europe, no JRC tile on disk | NOCRASH | FLOOD | PASS | 0.2 | 70.1 km² flood · U-Net + fallback (fused) |
| G26 | dry land, bands VH, VV without names | NOFLOOD | NOFLOOD | PASS | 0.2 | 0.0 km² flood · U-Net + fallback (fused) |
| G27 | integer dB x 100 with -32768 no-data | FLOOD | FLOOD | PASS | 0.3 | 63.57 km² flood · U-Net + fallback (fused) |
| G28 | large scene, 3072 x 3072 pixels | FLOOD | FLOOD | PASS | 5.5 | 3157.19 km² flood · U-Net + fallback (fused) |

## Pre-flood reference images (8/8)

| ID | Case | Required | Got | Result | s | Detail |
|---|---|---|---|---|---|---|
| P01 | pre-flood image is the same file as the flood image | NOFLOOD | NOFLOOD | PASS | 0.5 | 0.0 km² flood · U-Net + fallback (fused) |
| P02 | flood GeoTIFF + pre-flood GeoTIFF of the same place | FLOOD | FLOOD | PASS | 0.6 | 61.27 km² flood · U-Net + fallback (fused) |
| P03 | pre-flood PNG of a different pixel size, no location | FLOOD | FLOOD | PASS | 0.2 | 73.5 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| P04 | pre-flood image is a colour photo | FLOOD | FLOOD | PASS | 0.3 | 64.96 km² flood · U-Net + fallback (fused) |
| P05 | pre-flood image is a corrupted file | FLOOD | FLOOD | PASS | 0.3 | 64.96 km² flood · U-Net + fallback (fused) |
| P06 | pre-flood image of a different area | FLOOD | FLOOD | PASS | 0.5 | 64.96 km² flood · U-Net + fallback (fused) |
| P07 | flood PNG with typed corners + pre-flood GeoTIFF | FLOOD | FLOOD | PASS | 0.4 | 62.47 km² flood · U-Net (single-polarisation model) + fallback (fused) |
| P08 | river in April + the same river as pre-flood | NOFLOOD | NOFLOOD | PASS | 0.6 | 0.0 km² flood · U-Net + fallback (fused) |

## Model missing, broken or no GPU (11/11)

| ID | Case | Required | Got | Result | s | Detail |
|---|---|---|---|---|---|---|
| M01 | no model at all: fallback on a flood scene | FLOOD | FLOOD | PASS | 0.3 | 77.11 km² flood · fallback only (radar threshold) |
| M02 | no model at all: fallback on dry land | NOFLOOD | NOFLOOD | PASS | 0.3 | 0.0 km² flood · fallback only (radar threshold) |
| M03a | model file missing: detector starts in fallback mode | see case | ok | PASS |  | mode=fallback only (radar threshold) · error=FileNotFoundError: [Errno 2] No such file or directory: '/tmp/resq_edge_t6ymkir5/c086/broken_model/best.p |
| M03b | model file missing: flood scene still answered | FLOOD | FLOOD | PASS | 0.3 | 80.42 km² flood · fallback only (radar threshold) |
| M03c | model file missing: dry land still NO FLOOD | NOFLOOD | NOFLOOD | PASS | 0.3 | 0.0 km² flood · fallback only (radar threshold) |
| M03d | model file missing: river only answered and labelled as fallback | NOCRASH | FLOOD | PASS | 0.3 | 5.55 km² flood · fallback only (radar threshold) |
| M04a | model file corrupted: detector starts in fallback mode | see case | ok | PASS |  | mode=fallback only (radar threshold) · error=KeyError: "filename 'storages' not found" |
| M04b | model file corrupted: flood scene still answered | FLOOD | FLOOD | PASS | 0.3 | 80.42 km² flood · fallback only (radar threshold) |
| M04c | model file corrupted: dry land still NO FLOOD | NOFLOOD | NOFLOOD | PASS | 0.3 | 0.0 km² flood · fallback only (radar threshold) |
| M04d | model file corrupted: river only answered and labelled as fallback | NOCRASH | FLOOD | PASS | 0.3 | 5.55 km² flood · fallback only (radar threshold) |
| M05 | computer without a GPU (CPU only): flood scene | see case | ok | PASS |  | CPURESULT FLOOD DETECTED / U-Net + fallback (fused) / cpu / 0.6 · total 5s incl. start-up |

## Interface callbacks (5/5)

| ID | Case | Required | Got | Result | s | Detail |
|---|---|---|---|---|---|---|
| A01 | Detect pressed with nothing uploaded | see case | ok | PASS |  | Upload at least one image. |
| A02 | upload box cleared | see case | ok | PASS |  | Upload images to start. |
| A03 | mixed batch: 3 good files, a photo, a broken file, a Word file | see case | ok | PASS |  | A_dadu_flood: FLOOD DETECTED; E_dry_land: NO FLOOD DETECTED; broken: NOT PROCESSED: broken.tif co; Q_optical_colour_photo: NOT PROCESSED: this is a CO |
| A04 | results zip holds maps, class GeoTIFFs and report.csv | see case | ok | PASS |  | 16 files: J_png_flood_typed_corners_unet_prob.tif, E_dry_land_classes.tif, A_dadu_flood_overlay.png, J_png_flood_typed_corners_classes.tif, A_dadu_flo |
| A05 | two different files with the same name in one batch | see case | ok | PASS |  | 2 result rows: ['FLOOD DETECTED', 'NO FLOOD DETECTED'] |
