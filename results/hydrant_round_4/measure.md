# J1 measure: props/hydrant

GLB `godot/assets/gen/props/hydrant.glb` sha256 `6a0226c98de93a0b`, metrics j1-1, DISTS backend vgg16, masked: True.
Overall: **WARN** {'PASS': 208, 'INFO': 28, 'WARN': 17} (42.9 s)

## Materials

| material | surface (category) | tile m | tris | area m2 | px/m checked | UV P10 / P50 |
|---|---|---|---|---|---|---|
| surf_paint_clean | paint_clean (painted_metal) | 1.0 | 2604 | 0.278 | 1024 | 891 / 987 |
| surf_paint_clean_gloss | paint_clean (painted_metal) | 1.0 | 1132 | 0.5015 | 1024 | 893 / 984 |
| surf_paint_vehicle | paint (painted_metal) | 1.0 | 1568 | 0.0453 | 1024 | 882 / 1000 |
| surf_rust_metal | rust_metal (rusted_metal) | 2.0 | 1078 | 0.0091 | 512 | 419 / 446 |
| kit_cutout | - (-) | - | 6 | 0.0268 | 3048 | 3048 / 3048 |

## surf_paint_clean tint #9C4834 (83% of its area): **WARN**

refs: `assetgen/judge/refs/stats/painted_metal.json`; params {'tint': '#FFFFFF', 'albedo_mul': 1.0, 'rough_mul': 1.8, 'metal_mul': 1.0, 'normal_strength': 1.55, 'rough_mid': 0.2601, 'rough_spread': 1.0, 'detail_strength': 0.6, 'detail_normal_k': 0.0659, 'wet': 0.0, 'dirt': 0.0, 'wear': 0.0, 'fade': 0.0}

normal slope variance per octave band (cycles/m): 1: 1.16e-06, 2: 1.14e-05, 4: 5.90e-05, 8: 2.07e-04, 16: 5.11e-04, 32: 8.89e-04, 64: 9.40e-04, 128: 1.03e-03, 256: 1.22e-03, 512: 7.15e-04, 1024: 1.02e-05
(of which shared detail normal, weight 0.061: 2: 8.87e-13, 4: 7.07e-12, 8: 2.71e-11, 16: 1.61e-10, 32: 1.66e-09, 64: 2.08e-08, 128: 2.27e-04, 256: 2.53e-04, 512: 3.02e-05)



| check | value | ref P10 | ref P90 | floor | status | why |
|---|---|---|---|---|---|---|
| normal.band_512 | 0.000715 | 0.000725 | 0.05941 | 0.1241 | **WARN** | below ref P10-P90 by 0.0055 dex (noise floor 0.124 dex) |
| roughness.hist_w1 | 0.03599 | 0.000964 | 0.1077 | 0.01813 | **WARN** | 1.98x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref green_metal_rust |
| swd.albedo | 0.1566 | 0.006008 | 0.1399 | 0.08338 | **WARN** | 1.88x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref PaintedMetal016 |
| normal.band_1 | 1.16e-06 | - | - | - | **INFO** | no reference resolves band 1 c/m (>= 4 cycles per ref tile, <= ref Nyquist) |
| normal.band_1024 | 1.02e-05 | - | - | - | **INFO** | too few refs (1 < 6): distribution check not counted |
| normal.band_2 | 1.14e-05 | - | - | - | **INFO** | too few refs (2 < 6): distribution check not counted |
| normal.band_2048 | 0 | - | - | - | **INFO** | no reference resolves band 2048 c/m (>= 4 cycles per ref tile, <= ref Nyquist) |
| albedo.class_band | 0.07784 | 0.03 | 0.8 | - | **PASS** | luminance p50 0.078 linear vs painted_metal band (0.03, 0.8) (pbr-guide req. 5) |
| albedo.dielectric_dark | 0.00185 | - | - | - | **PASS** | 0.19% dielectric texels < 50 sRGB (pbr-guide A2) |
| albedo.dielectric_range | 0 | - | - | - | **PASS** | dielectric texels out of 30-240 sRGB: 0.00% < 30, 0.00% > 240; FAIL above 1% (pbr-guide A1/A3) |
| albedo.lum_cv | 0.1487 | 0.1431 | 0.7374 | 0.04461 | **PASS** | inside ref P10-P90 |
| albedo.ref_p50 | 0.07784 | 0.05094 | 0.3568 | - | **PASS** | nearest ref p50 differs by 0.013 linear (<= 0.1, pbr-guide req. 5; tint-dependent: WARN only) |
| density.albedo | 1024 | 512 | 1024 | - | **PASS** | albedo 1024 px/m: floor 512, hero 1024 (C23, paper_vistexres R3) |
| density.normal | 1024 | - | - | - | **PASS** | normal 1024 px/m >= 512 (one octave under albedo, vistexres R4) |
| dists.albedo | 0.3558 | 0.1285 | 0.2496 | 0.2424 | **PASS** | 1.47x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref green_metal_rust |
| dists.normal | 0.2687 | 0.09644 | 0.2098 | 0.1808 | **PASS** | 1.49x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref PaintedMetal004 |
| metallic.binary | 0 | - | - | - | **PASS** | 0.00% grey metallic texels (0.1-0.92), max 5% (pbr-guide M2) |
| metallic.dielectric_class | 0.0025 | - | - | - | **PASS** | painted_metal mean metallic 0.002 < 0.05 (pbr-guide M4) |
| normal.band_128 | 0.001028 | 8.2e-05 | 0.03356 | 0.1744 | **PASS** | inside ref P10-P90 |
| normal.band_16 | 0.000511 | 5.05e-05 | 0.00595 | 0.1415 | **PASS** | inside ref P10-P90 |
| normal.band_256 | 0.001216 | 6.4e-05 | 0.06365 | 0.1537 | **PASS** | inside ref P10-P90 |
| normal.band_32 | 0.000889 | 0.000205 | 0.01453 | 0.1456 | **PASS** | inside ref P10-P90 |
| normal.band_4 | 5.9e-05 | 4.63e-06 | 0.001436 | 0.1992 | **PASS** | inside ref P10-P90 |
| normal.band_64 | 0.00094 | 0.000176 | 0.02247 | 0.1871 | **PASS** | inside ref P10-P90 |
| normal.band_8 | 0.000207 | 1.41e-05 | 0.004993 | 0.2084 | **PASS** | inside ref P10-P90 |
| normal.detail_share | 0.221 | - | - | - | **PASS** | shared detail normal (0.6 m 'stucco', weight 0.061) is 22% of the slope variance in band 128 c/m (inside the scan's own resolution): a generic layer should not dominate the scan's relief (code_matlib.md section 3; OURS) |
| normal.total | 0.005565 | 0.001358 | 0.2468 | 0.1348 | **PASS** | bands 4-512 c/m: inside ref P10-P90 |
| normal.unit_length | 0.0008 | - | - | - | **PASS** | mean | |n| - 1 | = 0.001 (< 0.05, pbr-guide N1) |
| roughness.not_flat | 0.04383 | - | - | - | **PASS** | std 0.044 >= 0.25 x ref median std = 0.012 (pbr-guide R2) |
| roughness.p50 | 0.4659 | 0.2094 | 0.6231 | 0.00608 | **PASS** | inside ref P10-P90 |
| roughness.std | 0.04383 | 0.01487 | 0.2359 | 0.00856 | **PASS** | inside ref P10-P90 |
| swd.normal | 0.02183 | 0.003363 | 0.08553 | 0.05486 | **PASS** | 0.40x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref green_metal_rust |
| swd.roughness | 0.04527 | 0.001622 | 0.1911 | 0.03726 | **PASS** | 1.21x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref green_metal_rust |
| texstats.albedo | 0.8092 | 0.5768 | 1.49 | 1.11 | **PASS** | 0.73x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref container_side |
| texstats.normal | 1.033 | 0.6067 | 1.301 | 1.118 | **PASS** | 0.92x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref PaintedMetal006 |
| texstats.roughness | 0.7692 | 0.5409 | 1.528 | 1.057 | **PASS** | 0.73x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref PaintedMetal002 |

## surf_paint_clean tint #AD5D4B (12% of its area): **WARN**

refs: `assetgen/judge/refs/stats/painted_metal.json`; params {'tint': '#FFFFFF', 'albedo_mul': 1.0, 'rough_mul': 1.8, 'metal_mul': 1.0, 'normal_strength': 1.55, 'rough_mid': 0.2601, 'rough_spread': 1.0, 'detail_strength': 0.6, 'detail_normal_k': 0.0659, 'wet': 0.0, 'dirt': 0.0, 'wear': 0.0, 'fade': 0.0}

normal slope variance per octave band (cycles/m): 1: 1.16e-06, 2: 1.14e-05, 4: 5.90e-05, 8: 2.07e-04, 16: 5.11e-04, 32: 8.89e-04, 64: 9.40e-04, 128: 1.03e-03, 256: 1.22e-03, 512: 7.15e-04, 1024: 1.02e-05
(of which shared detail normal, weight 0.061: 2: 8.87e-13, 4: 7.07e-12, 8: 2.71e-11, 16: 1.61e-10, 32: 1.66e-09, 64: 2.08e-08, 128: 2.27e-04, 256: 2.53e-04, 512: 3.02e-05)



| check | value | ref P10 | ref P90 | floor | status | why |
|---|---|---|---|---|---|---|
| normal.band_512 | 0.000715 | 0.000725 | 0.05941 | 0.1241 | **WARN** | below ref P10-P90 by 0.0055 dex (noise floor 0.124 dex) |
| roughness.hist_w1 | 0.03599 | 0.000964 | 0.1077 | 0.01813 | **WARN** | 1.98x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref green_metal_rust |
| swd.albedo | 0.1577 | 0.006008 | 0.1399 | 0.08338 | **WARN** | 1.89x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref worn_corrugated_iron |
| normal.band_1 | 1.16e-06 | - | - | - | **INFO** | no reference resolves band 1 c/m (>= 4 cycles per ref tile, <= ref Nyquist) |
| normal.band_1024 | 1.02e-05 | - | - | - | **INFO** | too few refs (1 < 6): distribution check not counted |
| normal.band_2 | 1.14e-05 | - | - | - | **INFO** | too few refs (2 < 6): distribution check not counted |
| normal.band_2048 | 0 | - | - | - | **INFO** | no reference resolves band 2048 c/m (>= 4 cycles per ref tile, <= ref Nyquist) |
| albedo.class_band | 0.1121 | 0.03 | 0.8 | - | **PASS** | luminance p50 0.112 linear vs painted_metal band (0.03, 0.8) (pbr-guide req. 5) |
| albedo.dielectric_dark | 0 | - | - | - | **PASS** | 0.00% dielectric texels < 50 sRGB (pbr-guide A2) |
| albedo.dielectric_range | 0 | - | - | - | **PASS** | dielectric texels out of 30-240 sRGB: 0.00% < 30, 0.00% > 240; FAIL above 1% (pbr-guide A1/A3) |
| albedo.lum_cv | 0.1488 | 0.1431 | 0.7374 | 0.04461 | **PASS** | inside ref P10-P90 |
| albedo.ref_p50 | 0.1121 | 0.05094 | 0.3568 | - | **PASS** | nearest ref p50 differs by 0.027 linear (<= 0.1, pbr-guide req. 5; tint-dependent: WARN only) |
| density.albedo | 1024 | 512 | 1024 | - | **PASS** | albedo 1024 px/m: floor 512, hero 1024 (C23, paper_vistexres R3) |
| density.normal | 1024 | - | - | - | **PASS** | normal 1024 px/m >= 512 (one octave under albedo, vistexres R4) |
| dists.albedo | 0.357 | 0.1285 | 0.2496 | 0.2424 | **PASS** | 1.47x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref green_metal_rust |
| dists.normal | 0.2687 | 0.09644 | 0.2098 | 0.1808 | **PASS** | 1.49x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref PaintedMetal004 |
| metallic.binary | 0 | - | - | - | **PASS** | 0.00% grey metallic texels (0.1-0.92), max 5% (pbr-guide M2) |
| metallic.dielectric_class | 0.0025 | - | - | - | **PASS** | painted_metal mean metallic 0.002 < 0.05 (pbr-guide M4) |
| normal.band_128 | 0.001028 | 8.2e-05 | 0.03356 | 0.1744 | **PASS** | inside ref P10-P90 |
| normal.band_16 | 0.000511 | 5.05e-05 | 0.00595 | 0.1415 | **PASS** | inside ref P10-P90 |
| normal.band_256 | 0.001216 | 6.4e-05 | 0.06365 | 0.1537 | **PASS** | inside ref P10-P90 |
| normal.band_32 | 0.000889 | 0.000205 | 0.01453 | 0.1456 | **PASS** | inside ref P10-P90 |
| normal.band_4 | 5.9e-05 | 4.63e-06 | 0.001436 | 0.1992 | **PASS** | inside ref P10-P90 |
| normal.band_64 | 0.00094 | 0.000176 | 0.02247 | 0.1871 | **PASS** | inside ref P10-P90 |
| normal.band_8 | 0.000207 | 1.41e-05 | 0.004993 | 0.2084 | **PASS** | inside ref P10-P90 |
| normal.detail_share | 0.221 | - | - | - | **PASS** | shared detail normal (0.6 m 'stucco', weight 0.061) is 22% of the slope variance in band 128 c/m (inside the scan's own resolution): a generic layer should not dominate the scan's relief (code_matlib.md section 3; OURS) |
| normal.total | 0.005565 | 0.001358 | 0.2468 | 0.1348 | **PASS** | bands 4-512 c/m: inside ref P10-P90 |
| normal.unit_length | 0.0008 | - | - | - | **PASS** | mean | |n| - 1 | = 0.001 (< 0.05, pbr-guide N1) |
| roughness.not_flat | 0.04383 | - | - | - | **PASS** | std 0.044 >= 0.25 x ref median std = 0.012 (pbr-guide R2) |
| roughness.p50 | 0.4659 | 0.2094 | 0.6231 | 0.00608 | **PASS** | inside ref P10-P90 |
| roughness.std | 0.04383 | 0.01487 | 0.2359 | 0.00856 | **PASS** | inside ref P10-P90 |
| swd.normal | 0.02183 | 0.003363 | 0.08553 | 0.05486 | **PASS** | 0.40x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref green_metal_rust |
| swd.roughness | 0.04527 | 0.001622 | 0.1911 | 0.03726 | **PASS** | 1.21x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref green_metal_rust |
| texstats.albedo | 0.7987 | 0.5768 | 1.49 | 1.11 | **PASS** | 0.72x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref container_side |
| texstats.normal | 1.033 | 0.6067 | 1.301 | 1.118 | **PASS** | 0.92x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref PaintedMetal006 |
| texstats.roughness | 0.7692 | 0.5409 | 1.528 | 1.057 | **PASS** | 0.73x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref PaintedMetal002 |

## surf_paint_clean_gloss tint #A13F26 (95% of its area): **WARN**

refs: `assetgen/judge/refs/stats/painted_metal.json`; params {'tint': '#FFFFFF', 'albedo_mul': 1.0, 'rough_mul': 1.25, 'metal_mul': 1.0, 'normal_strength': 1.55, 'rough_mid': 0.2601, 'rough_spread': 1.0, 'detail_strength': 0.6, 'detail_normal_k': 0.0659, 'wet': 0.0, 'dirt': 0.0, 'wear': 0.0, 'fade': 0.0}

normal slope variance per octave band (cycles/m): 1: 1.16e-06, 2: 1.14e-05, 4: 5.90e-05, 8: 2.07e-04, 16: 5.11e-04, 32: 8.89e-04, 64: 9.40e-04, 128: 1.03e-03, 256: 1.22e-03, 512: 7.15e-04, 1024: 1.02e-05
(of which shared detail normal, weight 0.061: 2: 8.87e-13, 4: 7.07e-12, 8: 2.71e-11, 16: 1.61e-10, 32: 1.66e-09, 64: 2.08e-08, 128: 2.27e-04, 256: 2.53e-04, 512: 3.02e-05)



| check | value | ref P10 | ref P90 | floor | status | why |
|---|---|---|---|---|---|---|
| dists.albedo | 0.3699 | 0.1285 | 0.2496 | 0.2424 | **WARN** | 1.53x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref green_metal_rust |
| normal.band_512 | 0.000715 | 0.000725 | 0.05941 | 0.1241 | **WARN** | below ref P10-P90 by 0.0055 dex (noise floor 0.124 dex) |
| roughness.hist_w1 | 0.04133 | 0.000964 | 0.1077 | 0.01813 | **WARN** | 2.28x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref blue_metal_plate |
| swd.albedo | 0.1567 | 0.006008 | 0.1399 | 0.08338 | **WARN** | 1.88x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref PaintedMetal016 |
| swd.roughness | 0.05836 | 0.001622 | 0.1911 | 0.03726 | **WARN** | 1.57x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref blue_metal_plate |
| normal.band_1 | 1.16e-06 | - | - | - | **INFO** | no reference resolves band 1 c/m (>= 4 cycles per ref tile, <= ref Nyquist) |
| normal.band_1024 | 1.02e-05 | - | - | - | **INFO** | too few refs (1 < 6): distribution check not counted |
| normal.band_2 | 1.14e-05 | - | - | - | **INFO** | too few refs (2 < 6): distribution check not counted |
| normal.band_2048 | 0 | - | - | - | **INFO** | no reference resolves band 2048 c/m (>= 4 cycles per ref tile, <= ref Nyquist) |
| albedo.class_band | 0.07444 | 0.03 | 0.8 | - | **PASS** | luminance p50 0.074 linear vs painted_metal band (0.03, 0.8) (pbr-guide req. 5) |
| albedo.dielectric_dark | 0.0037 | - | - | - | **PASS** | 0.37% dielectric texels < 50 sRGB (pbr-guide A2) |
| albedo.dielectric_range | 0 | - | - | - | **PASS** | dielectric texels out of 30-240 sRGB: 0.00% < 30, 0.00% > 240; FAIL above 1% (pbr-guide A1/A3) |
| albedo.lum_cv | 0.1485 | 0.1431 | 0.7374 | 0.04461 | **PASS** | inside ref P10-P90 |
| albedo.ref_p50 | 0.07444 | 0.05094 | 0.3568 | - | **PASS** | nearest ref p50 differs by 0.009 linear (<= 0.1, pbr-guide req. 5; tint-dependent: WARN only) |
| density.albedo | 1024 | 512 | 1024 | - | **PASS** | albedo 1024 px/m: floor 512, hero 1024 (C23, paper_vistexres R3) |
| density.normal | 1024 | - | - | - | **PASS** | normal 1024 px/m >= 512 (one octave under albedo, vistexres R4) |
| dists.normal | 0.2687 | 0.09644 | 0.2098 | 0.1808 | **PASS** | 1.49x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref PaintedMetal004 |
| metallic.binary | 0 | - | - | - | **PASS** | 0.00% grey metallic texels (0.1-0.92), max 5% (pbr-guide M2) |
| metallic.dielectric_class | 0.0025 | - | - | - | **PASS** | painted_metal mean metallic 0.002 < 0.05 (pbr-guide M4) |
| normal.band_128 | 0.001028 | 8.2e-05 | 0.03356 | 0.1744 | **PASS** | inside ref P10-P90 |
| normal.band_16 | 0.000511 | 5.05e-05 | 0.00595 | 0.1415 | **PASS** | inside ref P10-P90 |
| normal.band_256 | 0.001216 | 6.4e-05 | 0.06365 | 0.1537 | **PASS** | inside ref P10-P90 |
| normal.band_32 | 0.000889 | 0.000205 | 0.01453 | 0.1456 | **PASS** | inside ref P10-P90 |
| normal.band_4 | 5.9e-05 | 4.63e-06 | 0.001436 | 0.1992 | **PASS** | inside ref P10-P90 |
| normal.band_64 | 0.00094 | 0.000176 | 0.02247 | 0.1871 | **PASS** | inside ref P10-P90 |
| normal.band_8 | 0.000207 | 1.41e-05 | 0.004993 | 0.2084 | **PASS** | inside ref P10-P90 |
| normal.detail_share | 0.221 | - | - | - | **PASS** | shared detail normal (0.6 m 'stucco', weight 0.061) is 22% of the slope variance in band 128 c/m (inside the scan's own resolution): a generic layer should not dominate the scan's relief (code_matlib.md section 3; OURS) |
| normal.total | 0.005565 | 0.001358 | 0.2468 | 0.1348 | **PASS** | bands 4-512 c/m: inside ref P10-P90 |
| normal.unit_length | 0.0008 | - | - | - | **PASS** | mean | |n| - 1 | = 0.001 (< 0.05, pbr-guide N1) |
| roughness.not_flat | 0.03044 | - | - | - | **PASS** | std 0.030 >= 0.25 x ref median std = 0.012 (pbr-guide R2) |
| roughness.p50 | 0.3235 | 0.2094 | 0.6231 | 0.00608 | **PASS** | inside ref P10-P90 |
| roughness.std | 0.03044 | 0.01487 | 0.2359 | 0.00856 | **PASS** | inside ref P10-P90 |
| swd.normal | 0.02183 | 0.003363 | 0.08553 | 0.05486 | **PASS** | 0.40x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref green_metal_rust |
| texstats.albedo | 0.8102 | 0.5768 | 1.49 | 1.11 | **PASS** | 0.73x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref container_side |
| texstats.normal | 1.033 | 0.6067 | 1.301 | 1.118 | **PASS** | 0.92x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref PaintedMetal006 |
| texstats.roughness | 0.7186 | 0.5409 | 1.528 | 1.057 | **PASS** | 0.68x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref PaintedMetal002 |

## surf_paint_vehicle tint #934230 (77% of its area): **WARN**

refs: `assetgen/judge/refs/stats/painted_metal.json`; params {'tint': '#FFFFFF', 'albedo_mul': 1.0, 'rough_mul': 0.85, 'metal_mul': 1.0, 'normal_strength': 1.0, 'rough_mid': 0.2749, 'rough_spread': 1.0, 'detail_strength': 0.6, 'detail_normal_k': 0.1235, 'wet': 0.0, 'dirt': 0.0, 'wear': 0.0, 'fade': 0.0}

normal slope variance per octave band (cycles/m): 1: 5.23e-06, 2: 2.09e-05, 4: 7.03e-05, 8: 1.85e-04, 16: 4.24e-04, 32: 7.75e-04, 64: 9.22e-04, 128: 1.50e-03, 256: 2.20e-03, 512: 1.60e-03, 1024: 2.98e-05
(of which shared detail normal, weight 0.074: 2: 1.30e-12, 4: 1.03e-11, 8: 3.96e-11, 16: 2.35e-10, 32: 2.42e-09, 64: 3.04e-08, 128: 3.32e-04, 256: 3.70e-04, 512: 4.42e-05)



| check | value | ref P10 | ref P90 | floor | status | why |
|---|---|---|---|---|---|---|
| albedo.dielectric_dark | 0.0386 | - | - | - | **WARN** | 3.86% dielectric texels < 50 sRGB (pbr-guide A2) |
| swd.albedo | 0.1541 | 0.006008 | 0.1399 | 0.08338 | **WARN** | 1.85x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref green_metal_rust |
| normal.band_1 | 5.23e-06 | - | - | - | **INFO** | no reference resolves band 1 c/m (>= 4 cycles per ref tile, <= ref Nyquist) |
| normal.band_1024 | 2.98e-05 | - | - | - | **INFO** | too few refs (1 < 6): distribution check not counted |
| normal.band_2 | 2.09e-05 | - | - | - | **INFO** | too few refs (2 < 6): distribution check not counted |
| normal.band_2048 | 0 | - | - | - | **INFO** | no reference resolves band 2048 c/m (>= 4 cycles per ref tile, <= ref Nyquist) |
| albedo.class_band | 0.06898 | 0.03 | 0.8 | - | **PASS** | luminance p50 0.069 linear vs painted_metal band (0.03, 0.8) (pbr-guide req. 5) |
| albedo.dielectric_range | 0 | - | - | - | **PASS** | dielectric texels out of 30-240 sRGB: 0.00% < 30, 0.00% > 240; FAIL above 1% (pbr-guide A1/A3) |
| albedo.lum_cv | 0.1711 | 0.1431 | 0.7374 | 0.04461 | **PASS** | inside ref P10-P90 |
| albedo.ref_p50 | 0.06898 | 0.05094 | 0.3568 | - | **PASS** | nearest ref p50 differs by 0.004 linear (<= 0.1, pbr-guide req. 5; tint-dependent: WARN only) |
| density.albedo | 1024 | 512 | 1024 | - | **PASS** | albedo 1024 px/m: floor 512, hero 1024 (C23, paper_vistexres R3) |
| density.normal | 1024 | - | - | - | **PASS** | normal 1024 px/m >= 512 (one octave under albedo, vistexres R4) |
| dists.albedo | 0.3354 | 0.1285 | 0.2496 | 0.2424 | **PASS** | 1.38x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref green_metal_rust |
| dists.normal | 0.2643 | 0.09644 | 0.2098 | 0.1808 | **PASS** | 1.46x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref container_side |
| metallic.binary | 1e-05 | - | - | - | **PASS** | 0.00% grey metallic texels (0.1-0.92), max 5% (pbr-guide M2) |
| metallic.dielectric_class | 0.0034 | - | - | - | **PASS** | painted_metal mean metallic 0.003 < 0.05 (pbr-guide M4) |
| normal.band_128 | 0.001503 | 8.2e-05 | 0.03356 | 0.1744 | **PASS** | inside ref P10-P90 |
| normal.band_16 | 0.000424 | 5.05e-05 | 0.00595 | 0.1415 | **PASS** | inside ref P10-P90 |
| normal.band_256 | 0.002203 | 6.4e-05 | 0.06365 | 0.1537 | **PASS** | inside ref P10-P90 |
| normal.band_32 | 0.000775 | 0.000205 | 0.01453 | 0.1456 | **PASS** | inside ref P10-P90 |
| normal.band_4 | 7.03e-05 | 4.63e-06 | 0.001436 | 0.1992 | **PASS** | inside ref P10-P90 |
| normal.band_512 | 0.001604 | 0.000725 | 0.05941 | 0.1241 | **PASS** | inside ref P10-P90 |
| normal.band_64 | 0.000922 | 0.000176 | 0.02247 | 0.1871 | **PASS** | inside ref P10-P90 |
| normal.band_8 | 0.000185 | 1.41e-05 | 0.004993 | 0.2084 | **PASS** | inside ref P10-P90 |
| normal.detail_share | 0.221 | - | - | - | **PASS** | shared detail normal (0.6 m 'stucco', weight 0.074) is 22% of the slope variance in band 128 c/m (inside the scan's own resolution): a generic layer should not dominate the scan's relief (code_matlib.md section 3; OURS) |
| normal.total | 0.007687 | 0.001358 | 0.2468 | 0.1348 | **PASS** | bands 4-512 c/m: inside ref P10-P90 |
| normal.unit_length | 0.0008 | - | - | - | **PASS** | mean | |n| - 1 | = 0.001 (< 0.05, pbr-guide N1) |
| roughness.hist_w1 | 0.01391 | 0.000964 | 0.1077 | 0.01813 | **PASS** | 0.77x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref PaintedMetal001 |
| roughness.not_flat | 0.05858 | - | - | - | **PASS** | std 0.059 >= 0.25 x ref median std = 0.012 (pbr-guide R2) |
| roughness.p50 | 0.2233 | 0.2094 | 0.6231 | 0.00608 | **PASS** | inside ref P10-P90 |
| roughness.std | 0.05858 | 0.01487 | 0.2359 | 0.00856 | **PASS** | inside ref P10-P90 |
| swd.normal | 0.02335 | 0.003363 | 0.08553 | 0.05486 | **PASS** | 0.43x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref green_metal_rust |
| swd.roughness | 0.0199 | 0.001622 | 0.1911 | 0.03726 | **PASS** | 0.53x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref PaintedMetal001 |
| texstats.albedo | 0.8949 | 0.5768 | 1.49 | 1.11 | **PASS** | 0.81x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref container_side |
| texstats.normal | 1.006 | 0.6067 | 1.301 | 1.118 | **PASS** | 0.90x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref PaintedMetal006 |
| texstats.roughness | 1.125 | 0.5409 | 1.528 | 1.057 | **PASS** | 1.07x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref green_metal_rust |

## surf_paint_vehicle tint #AC5745 (23% of its area): **WARN**

refs: `assetgen/judge/refs/stats/painted_metal.json`; params {'tint': '#FFFFFF', 'albedo_mul': 1.0, 'rough_mul': 0.85, 'metal_mul': 1.0, 'normal_strength': 1.0, 'rough_mid': 0.2749, 'rough_spread': 1.0, 'detail_strength': 0.6, 'detail_normal_k': 0.1235, 'wet': 0.0, 'dirt': 0.0, 'wear': 0.0, 'fade': 0.0}

normal slope variance per octave band (cycles/m): 1: 5.23e-06, 2: 2.09e-05, 4: 7.03e-05, 8: 1.85e-04, 16: 4.24e-04, 32: 7.75e-04, 64: 9.22e-04, 128: 1.50e-03, 256: 2.20e-03, 512: 1.60e-03, 1024: 2.98e-05
(of which shared detail normal, weight 0.074: 2: 1.30e-12, 4: 1.03e-11, 8: 3.96e-11, 16: 2.35e-10, 32: 2.42e-09, 64: 3.04e-08, 128: 3.32e-04, 256: 3.70e-04, 512: 4.42e-05)



| check | value | ref P10 | ref P90 | floor | status | why |
|---|---|---|---|---|---|---|
| swd.albedo | 0.1726 | 0.006008 | 0.1399 | 0.08338 | **WARN** | 2.07x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref worn_corrugated_iron |
| normal.band_1 | 5.23e-06 | - | - | - | **INFO** | no reference resolves band 1 c/m (>= 4 cycles per ref tile, <= ref Nyquist) |
| normal.band_1024 | 2.98e-05 | - | - | - | **INFO** | too few refs (1 < 6): distribution check not counted |
| normal.band_2 | 2.09e-05 | - | - | - | **INFO** | too few refs (2 < 6): distribution check not counted |
| normal.band_2048 | 0 | - | - | - | **INFO** | no reference resolves band 2048 c/m (>= 4 cycles per ref tile, <= ref Nyquist) |
| albedo.class_band | 0.1076 | 0.03 | 0.8 | - | **PASS** | luminance p50 0.108 linear vs painted_metal band (0.03, 0.8) (pbr-guide req. 5) |
| albedo.dielectric_dark | 2e-05 | - | - | - | **PASS** | 0.00% dielectric texels < 50 sRGB (pbr-guide A2) |
| albedo.dielectric_range | 0 | - | - | - | **PASS** | dielectric texels out of 30-240 sRGB: 0.00% < 30, 0.00% > 240; FAIL above 1% (pbr-guide A1/A3) |
| albedo.lum_cv | 0.1725 | 0.1431 | 0.7374 | 0.04461 | **PASS** | inside ref P10-P90 |
| albedo.ref_p50 | 0.1076 | 0.05094 | 0.3568 | - | **PASS** | nearest ref p50 differs by 0.032 linear (<= 0.1, pbr-guide req. 5; tint-dependent: WARN only) |
| density.albedo | 1024 | 512 | 1024 | - | **PASS** | albedo 1024 px/m: floor 512, hero 1024 (C23, paper_vistexres R3) |
| density.normal | 1024 | - | - | - | **PASS** | normal 1024 px/m >= 512 (one octave under albedo, vistexres R4) |
| dists.albedo | 0.3412 | 0.1285 | 0.2496 | 0.2424 | **PASS** | 1.41x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref green_metal_rust |
| dists.normal | 0.2643 | 0.09644 | 0.2098 | 0.1808 | **PASS** | 1.46x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref container_side |
| metallic.binary | 1e-05 | - | - | - | **PASS** | 0.00% grey metallic texels (0.1-0.92), max 5% (pbr-guide M2) |
| metallic.dielectric_class | 0.0034 | - | - | - | **PASS** | painted_metal mean metallic 0.003 < 0.05 (pbr-guide M4) |
| normal.band_128 | 0.001503 | 8.2e-05 | 0.03356 | 0.1744 | **PASS** | inside ref P10-P90 |
| normal.band_16 | 0.000424 | 5.05e-05 | 0.00595 | 0.1415 | **PASS** | inside ref P10-P90 |
| normal.band_256 | 0.002203 | 6.4e-05 | 0.06365 | 0.1537 | **PASS** | inside ref P10-P90 |
| normal.band_32 | 0.000775 | 0.000205 | 0.01453 | 0.1456 | **PASS** | inside ref P10-P90 |
| normal.band_4 | 7.03e-05 | 4.63e-06 | 0.001436 | 0.1992 | **PASS** | inside ref P10-P90 |
| normal.band_512 | 0.001604 | 0.000725 | 0.05941 | 0.1241 | **PASS** | inside ref P10-P90 |
| normal.band_64 | 0.000922 | 0.000176 | 0.02247 | 0.1871 | **PASS** | inside ref P10-P90 |
| normal.band_8 | 0.000185 | 1.41e-05 | 0.004993 | 0.2084 | **PASS** | inside ref P10-P90 |
| normal.detail_share | 0.221 | - | - | - | **PASS** | shared detail normal (0.6 m 'stucco', weight 0.074) is 22% of the slope variance in band 128 c/m (inside the scan's own resolution): a generic layer should not dominate the scan's relief (code_matlib.md section 3; OURS) |
| normal.total | 0.007687 | 0.001358 | 0.2468 | 0.1348 | **PASS** | bands 4-512 c/m: inside ref P10-P90 |
| normal.unit_length | 0.0008 | - | - | - | **PASS** | mean | |n| - 1 | = 0.001 (< 0.05, pbr-guide N1) |
| roughness.hist_w1 | 0.01391 | 0.000964 | 0.1077 | 0.01813 | **PASS** | 0.77x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref PaintedMetal001 |
| roughness.not_flat | 0.05858 | - | - | - | **PASS** | std 0.059 >= 0.25 x ref median std = 0.012 (pbr-guide R2) |
| roughness.p50 | 0.2233 | 0.2094 | 0.6231 | 0.00608 | **PASS** | inside ref P10-P90 |
| roughness.std | 0.05858 | 0.01487 | 0.2359 | 0.00856 | **PASS** | inside ref P10-P90 |
| swd.normal | 0.02335 | 0.003363 | 0.08553 | 0.05486 | **PASS** | 0.43x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref green_metal_rust |
| swd.roughness | 0.0199 | 0.001622 | 0.1911 | 0.03726 | **PASS** | 0.53x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref PaintedMetal001 |
| texstats.albedo | 0.8854 | 0.5768 | 1.49 | 1.11 | **PASS** | 0.80x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref container_side |
| texstats.normal | 1.006 | 0.6067 | 1.301 | 1.118 | **PASS** | 0.90x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref PaintedMetal006 |
| texstats.roughness | 1.125 | 0.5409 | 1.528 | 1.057 | **PASS** | 1.07x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref green_metal_rust |

## surf_rust_metal tint #C3BBB7 (73% of its area): **WARN**

refs: `assetgen/judge/refs/stats/rusted_metal.json`; params {'tint': '#FFFFFF', 'albedo_mul': 1.0, 'rough_mul': 1.0, 'metal_mul': 1.0, 'normal_strength': 1.0, 'rough_mid': 0.7798, 'rough_spread': 1.0, 'detail_strength': 0.6, 'detail_normal_k': 0.0628, 'wet': 0.0, 'dirt': 0.0, 'wear': 0.0, 'fade': 0.0}

normal slope variance per octave band (cycles/m): 1: 5.53e-07, 2: 2.27e-06, 4: 1.16e-05, 8: 6.10e-05, 16: 1.93e-04, 32: 3.45e-04, 64: 5.07e-04, 128: 7.34e-04, 256: 4.29e-04, 512: 1.40e-05
(of which shared detail normal, weight 0.038: 2: 3.35e-13, 4: 2.67e-12, 8: 1.02e-11, 16: 6.07e-11, 32: 6.26e-10, 64: 7.86e-09, 128: 8.58e-05, 256: 9.57e-05, 512: 1.14e-05)



| check | value | ref P10 | ref P90 | floor | status | why |
|---|---|---|---|---|---|---|
| albedo.dielectric_dark | 0.0187 | - | - | - | **WARN** | 1.87% dielectric texels < 50 sRGB (pbr-guide A2) |
| density.albedo | 512 | 512 | 1024 | - | **WARN** | albedo 512 px/m: floor 512, hero 1024 (C23, paper_vistexres R3) |
| normal.band_1 | 5.53e-07 | - | - | - | **INFO** | no reference resolves band 1 c/m (>= 4 cycles per ref tile, <= ref Nyquist) |
| normal.band_1024 | 0 | - | - | - | **INFO** | too few refs (1 < 6): distribution check not counted |
| normal.band_2048 | 0 | - | - | - | **INFO** | no reference resolves band 2048 c/m (>= 4 cycles per ref tile, <= ref Nyquist) |
| normal.band_512 | 1.4e-05 | 0.000189 | 0.01534 | 0.112 | **INFO** | above the resolvable band (would be FAIL): below ref P10-P90 by 1.13 dex (noise floor 0.112 dex) |
| albedo.class_band | 0.05637 | 0.03 | 0.2 | - | **PASS** | luminance p50 0.056 linear vs rusted_metal band (0.03, 0.2) (pbr-guide req. 5) |
| albedo.dielectric_range | 0.00012 | - | - | - | **PASS** | dielectric texels out of 30-240 sRGB: 0.01% < 30, 0.00% > 240; FAIL above 1% (pbr-guide A1/A3) |
| albedo.lum_cv | 0.2584 | 0.2028 | 0.8554 | 0.03196 | **PASS** | inside ref P10-P90 |
| albedo.ref_p50 | 0.05637 | 0.0275 | 0.1619 | - | **PASS** | nearest ref p50 differs by 0.001 linear (<= 0.1, pbr-guide req. 5; tint-dependent: WARN only) |
| density.normal | 512 | - | - | - | **PASS** | normal 512 px/m >= 256 (one octave under albedo, vistexres R4) |
| dists.albedo | 0.2519 | 0.1117 | 0.2347 | 0.1853 | **PASS** | 1.36x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref Rust004 |
| dists.normal | 0.1726 | 0.0322 | 0.2244 | 0.1358 | **PASS** | 1.27x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref rusty_metal_02 |
| metallic.binary | 0 | - | - | - | **PASS** | 0.00% grey metallic texels (0.1-0.92), max 5% (pbr-guide M2) |
| metallic.dielectric_class | 0.0042 | - | - | - | **PASS** | rusted_metal mean metallic 0.004 < 0.05 (pbr-guide M4) |
| normal.band_128 | 0.000734 | 0.000135 | 0.01299 | 0.1037 | **PASS** | inside ref P10-P90 |
| normal.band_16 | 0.000193 | 6.6e-06 | 0.001123 | 0.162 | **PASS** | inside ref P10-P90 |
| normal.band_2 | 2.27e-06 | 4.6e-07 | 2.9e-05 | 0.2059 | **PASS** | inside ref P10-P90 |
| normal.band_256 | 0.000429 | 0.00031 | 0.03292 | 0.1006 | **PASS** | inside ref P10-P90 |
| normal.band_32 | 0.000345 | 7.91e-06 | 0.00234 | 0.1252 | **PASS** | inside ref P10-P90 |
| normal.band_4 | 1.16e-05 | 1.38e-06 | 0.000123 | 0.2333 | **PASS** | inside ref P10-P90 |
| normal.band_64 | 0.000507 | 2.64e-05 | 0.005476 | 0.1056 | **PASS** | inside ref P10-P90 |
| normal.band_8 | 6.1e-05 | 2.23e-06 | 0.00055 | 0.217 | **PASS** | inside ref P10-P90 |
| normal.detail_share | 0.223 | - | - | - | **PASS** | shared detail normal (0.6 m 'stucco', weight 0.038) is 22% of the slope variance in band 256 c/m (inside the scan's own resolution): a generic layer should not dominate the scan's relief (code_matlib.md section 3; OURS) |
| normal.total | 0.002282 | 0.000539 | 0.05372 | 0.09878 | **PASS** | bands 2-256 c/m: inside ref P10-P90 |
| normal.unit_length | 0.0009 | - | - | - | **PASS** | mean | |n| - 1 | = 0.001 (< 0.05, pbr-guide N1) |
| roughness.hist_w1 | 0.03576 | 0.003725 | 0.05704 | 0.03638 | **PASS** | 0.98x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref rusty_metal_03 |
| roughness.not_flat | 0.05825 | - | - | - | **PASS** | std 0.058 >= 0.25 x ref median std = 0.019 (pbr-guide R2) |
| roughness.p50 | 0.7765 | 0.4314 | 0.9541 | 0.01448 | **PASS** | inside ref P10-P90 |
| roughness.std | 0.05825 | 0.03777 | 0.1134 | 0.00912 | **PASS** | inside ref P10-P90 |
| swd.albedo | 0.0289 | 0.008768 | 0.1146 | 0.06238 | **PASS** | 0.46x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref Rust006 |
| swd.normal | 0.01852 | 0.001026 | 0.052 | 0.03133 | **PASS** | 0.59x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref rusty_metal_03 |
| swd.roughness | 0.04271 | 0.008092 | 0.1236 | 0.09586 | **PASS** | 0.45x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref rusty_metal_03 |
| texstats.albedo | 1.219 | 0.6519 | 1.476 | 1.137 | **PASS** | 1.07x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref rust_coarse_01 |
| texstats.normal | 0.8701 | 0.504 | 1.753 | 0.9254 | **PASS** | 0.94x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref rusty_metal_02 |
| texstats.roughness | 1.078 | 0.6527 | 1.574 | 1.136 | **PASS** | 0.95x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref Rust006 |

## surf_rust_metal tint #FFFFFF (27% of its area): **WARN**

refs: `assetgen/judge/refs/stats/rusted_metal.json`; params {'tint': '#FFFFFF', 'albedo_mul': 1.0, 'rough_mul': 1.0, 'metal_mul': 1.0, 'normal_strength': 1.0, 'rough_mid': 0.7798, 'rough_spread': 1.0, 'detail_strength': 0.6, 'detail_normal_k': 0.0628, 'wet': 0.0, 'dirt': 0.0, 'wear': 0.0, 'fade': 0.0}

normal slope variance per octave band (cycles/m): 1: 5.53e-07, 2: 2.27e-06, 4: 1.16e-05, 8: 6.10e-05, 16: 1.93e-04, 32: 3.45e-04, 64: 5.07e-04, 128: 7.34e-04, 256: 4.29e-04, 512: 1.40e-05
(of which shared detail normal, weight 0.038: 2: 3.35e-13, 4: 2.67e-12, 8: 1.02e-11, 16: 6.07e-11, 32: 6.26e-10, 64: 7.86e-09, 128: 8.58e-05, 256: 9.57e-05, 512: 1.14e-05)



| check | value | ref P10 | ref P90 | floor | status | why |
|---|---|---|---|---|---|---|
| density.albedo | 512 | 512 | 1024 | - | **WARN** | albedo 512 px/m: floor 512, hero 1024 (C23, paper_vistexres R3) |
| normal.band_1 | 5.53e-07 | - | - | - | **INFO** | no reference resolves band 1 c/m (>= 4 cycles per ref tile, <= ref Nyquist) |
| normal.band_1024 | 0 | - | - | - | **INFO** | too few refs (1 < 6): distribution check not counted |
| normal.band_2048 | 0 | - | - | - | **INFO** | no reference resolves band 2048 c/m (>= 4 cycles per ref tile, <= ref Nyquist) |
| normal.band_512 | 1.4e-05 | 0.000189 | 0.01534 | 0.112 | **INFO** | above the resolvable band (would be FAIL): below ref P10-P90 by 1.13 dex (noise floor 0.112 dex) |
| albedo.class_band | 0.1079 | 0.03 | 0.2 | - | **PASS** | luminance p50 0.108 linear vs rusted_metal band (0.03, 0.2) (pbr-guide req. 5) |
| albedo.dielectric_dark | 0.00035 | - | - | - | **PASS** | 0.03% dielectric texels < 50 sRGB (pbr-guide A2) |
| albedo.dielectric_range | 1e-05 | - | - | - | **PASS** | dielectric texels out of 30-240 sRGB: 0.00% < 30, 0.00% > 240; FAIL above 1% (pbr-guide A1/A3) |
| albedo.lum_cv | 0.2586 | 0.2028 | 0.8554 | 0.03196 | **PASS** | inside ref P10-P90 |
| albedo.ref_p50 | 0.1079 | 0.0275 | 0.1619 | - | **PASS** | nearest ref p50 differs by 0.015 linear (<= 0.1, pbr-guide req. 5; tint-dependent: WARN only) |
| density.normal | 512 | - | - | - | **PASS** | normal 512 px/m >= 256 (one octave under albedo, vistexres R4) |
| dists.albedo | 0.273 | 0.1117 | 0.2347 | 0.1853 | **PASS** | 1.47x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref Rust006 |
| dists.normal | 0.1726 | 0.0322 | 0.2244 | 0.1358 | **PASS** | 1.27x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref rusty_metal_02 |
| metallic.binary | 0 | - | - | - | **PASS** | 0.00% grey metallic texels (0.1-0.92), max 5% (pbr-guide M2) |
| metallic.dielectric_class | 0.0042 | - | - | - | **PASS** | rusted_metal mean metallic 0.004 < 0.05 (pbr-guide M4) |
| normal.band_128 | 0.000734 | 0.000135 | 0.01299 | 0.1037 | **PASS** | inside ref P10-P90 |
| normal.band_16 | 0.000193 | 6.6e-06 | 0.001123 | 0.162 | **PASS** | inside ref P10-P90 |
| normal.band_2 | 2.27e-06 | 4.6e-07 | 2.9e-05 | 0.2059 | **PASS** | inside ref P10-P90 |
| normal.band_256 | 0.000429 | 0.00031 | 0.03292 | 0.1006 | **PASS** | inside ref P10-P90 |
| normal.band_32 | 0.000345 | 7.91e-06 | 0.00234 | 0.1252 | **PASS** | inside ref P10-P90 |
| normal.band_4 | 1.16e-05 | 1.38e-06 | 0.000123 | 0.2333 | **PASS** | inside ref P10-P90 |
| normal.band_64 | 0.000507 | 2.64e-05 | 0.005476 | 0.1056 | **PASS** | inside ref P10-P90 |
| normal.band_8 | 6.1e-05 | 2.23e-06 | 0.00055 | 0.217 | **PASS** | inside ref P10-P90 |
| normal.detail_share | 0.223 | - | - | - | **PASS** | shared detail normal (0.6 m 'stucco', weight 0.038) is 22% of the slope variance in band 256 c/m (inside the scan's own resolution): a generic layer should not dominate the scan's relief (code_matlib.md section 3; OURS) |
| normal.total | 0.002282 | 0.000539 | 0.05372 | 0.09878 | **PASS** | bands 2-256 c/m: inside ref P10-P90 |
| normal.unit_length | 0.0009 | - | - | - | **PASS** | mean | |n| - 1 | = 0.001 (< 0.05, pbr-guide N1) |
| roughness.hist_w1 | 0.03576 | 0.003725 | 0.05704 | 0.03638 | **PASS** | 0.98x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref rusty_metal_03 |
| roughness.not_flat | 0.05825 | - | - | - | **PASS** | std 0.058 >= 0.25 x ref median std = 0.019 (pbr-guide R2) |
| roughness.p50 | 0.7765 | 0.4314 | 0.9541 | 0.01448 | **PASS** | inside ref P10-P90 |
| roughness.std | 0.05825 | 0.03777 | 0.1134 | 0.00912 | **PASS** | inside ref P10-P90 |
| swd.albedo | 0.07397 | 0.008768 | 0.1146 | 0.06238 | **PASS** | 1.19x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref rusty_metal_03 |
| swd.normal | 0.01852 | 0.001026 | 0.052 | 0.03133 | **PASS** | 0.59x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref rusty_metal_03 |
| swd.roughness | 0.04271 | 0.008092 | 0.1236 | 0.09586 | **PASS** | 0.45x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref rusty_metal_03 |
| texstats.albedo | 1.235 | 0.6519 | 1.476 | 1.137 | **PASS** | 1.09x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref rust_coarse_01 |
| texstats.normal | 0.8701 | 0.504 | 1.753 | 0.9254 | **PASS** | 0.94x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref rusty_metal_02 |
| texstats.roughness | 1.078 | 0.6527 | 1.574 | 1.136 | **PASS** | 0.95x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref Rust006 |

### kit_cutout

| check | value | ref P10 | ref P90 | floor | status | why |
|---|---|---|---|---|---|---|
| density.atlas | 3048 | - | - | - | **PASS** | atlas regions P10 3048 px/m (C23 floor 512, hero 1024; lettering wants >= 2000 for hero close-ups, materials skill) |

## Wear masks

`godot/assets/gen/props/hydrant_masks.png` [1024, 1024] px, texel 1.3 mm, UV2 coverage 0.4998

- convex-edge core (> 0.5) band width: 8.4 mm (6.4 texels); full extent (> 0.1): 16.1 mm (bake edge_width_m 0.015)
- coverage of UV2 islands: edge_core 12.4%, edge_any 24.4%, cavity 28.9%, occluded_ao_lt_0.5 22.7%, streak 41.2%



| check | value | ref P10 | ref P90 | floor | status | why |
|---|---|---|---|---|---|---|
| wear.edge_coverage | 0.1244 | 0.0432 | 0.1727 | - | **PASS** | edge-core coverage 12.4% of UV2 vs worn coverage 8.6% on the reference (within x2; WARN only, OURS) |
| wear.edge_resolved | 6.432 | - | - | - | **PASS** | core edge band >= 3 mask texels across (else under-resolved, code_matlib.md section 4; OURS) |
| wear.edge_width_mm | 8.36 | 1.847 | 10.53 | - | **PASS** | mask convex-edge core band 8.4 mm vs worn-patch widths on the worn reference 1.8-10.5 mm (different quantities: band = where chips may go; WARN only) |
