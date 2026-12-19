# Judge report: hydrant round 1

**Verdict: no score**  (J1: 0 FAIL, 4 WARN; J3 round VOID: position consistency on far rung pairs 0.75 < 0.8; ladder order 1/6 < 5)

Bench hash `083cc96558e90016f382efc136d9940b5cc689a0`, critic prompt `fb53dc84417e`, built 2026-12-18 13:30:29.
Rule (C23): 10/10 = every J1 check PASS and J3 valid with S >= 9.5 and CI lower bound >= 9.

## J1 measurements

48 PASS, 4 WARN, 0 FAIL.

| check | status | value | ref P10-P90 | why |
|---|---|---|---|---|
| materials/0/tints/0/checks/albedo.dielectric_range | PASS | 0.000 |  | dielectric texels out of 30-240 sRGB: 0.00% < 30, 0.00% > 240; FAIL above 1% (pbr-guide A1/A3) |
| materials/0/tints/0/checks/albedo.dielectric_dark | PASS | 0.000 |  | 0.00% dielectric texels < 50 sRGB (pbr-guide A2) |
| materials/0/tints/0/checks/albedo.class_band | PASS | 0.077 | [0.03, 0.8] | luminance p50 0.077 linear vs painted_metal band (0.03, 0.8) (pbr-guide req. 5) |
| materials/0/tints/0/checks/metallic.binary | PASS | 0.000 |  | 0.00% grey metallic texels (0.1-0.92), max 5% (pbr-guide M2) |
| materials/0/tints/0/checks/metallic.dielectric_class | PASS | 0.003 |  | painted_metal mean metallic 0.002 < 0.05 (pbr-guide M4) |
| materials/0/tints/0/checks/density.albedo | PASS | 1024.000 | [512, 1024] | albedo 1024 px/m: floor 512, hero 1024 (C23, paper_vistexres R3) |
| materials/0/tints/0/checks/density.normal | PASS | 1024.000 |  | normal 1024 px/m >= 512 (one octave under albedo, vistexres R4) |
| materials/0/tints/0/checks/normal.unit_length | PASS | 0.001 |  | mean | |n| - 1 | = 0.000 (< 0.05, pbr-guide N1) |
| materials/0/tints/0/checks/normal.detail_share | PASS | 0.202 |  | shared detail normal (0.6 m 'stucco', weight 0.037) is 20% of the slope variance in band 128 c/m (inside the scan's own resolution): a generic layer should not dominate the scan's relief (code_matlib.md section 3; OURS) |
| materials/0/tints/1/checks/albedo.dielectric_range | PASS | 0.000 |  | dielectric texels out of 30-240 sRGB: 0.00% < 30, 0.00% > 240; FAIL above 1% (pbr-guide A1/A3) |
| materials/0/tints/1/checks/albedo.dielectric_dark | PASS | 0.000 |  | 0.00% dielectric texels < 50 sRGB (pbr-guide A2) |
| materials/0/tints/1/checks/albedo.class_band | PASS | 0.110 | [0.03, 0.8] | luminance p50 0.110 linear vs painted_metal band (0.03, 0.8) (pbr-guide req. 5) |
| materials/0/tints/1/checks/metallic.binary | PASS | 0.000 |  | 0.00% grey metallic texels (0.1-0.92), max 5% (pbr-guide M2) |
| materials/0/tints/1/checks/metallic.dielectric_class | PASS | 0.003 |  | painted_metal mean metallic 0.002 < 0.05 (pbr-guide M4) |
| materials/0/tints/1/checks/density.albedo | PASS | 1024.000 | [512, 1024] | albedo 1024 px/m: floor 512, hero 1024 (C23, paper_vistexres R3) |
| materials/0/tints/1/checks/density.normal | PASS | 1024.000 |  | normal 1024 px/m >= 512 (one octave under albedo, vistexres R4) |
| materials/0/tints/1/checks/normal.unit_length | PASS | 0.001 |  | mean | |n| - 1 | = 0.000 (< 0.05, pbr-guide N1) |
| materials/0/tints/1/checks/normal.detail_share | PASS | 0.202 |  | shared detail normal (0.6 m 'stucco', weight 0.037) is 20% of the slope variance in band 128 c/m (inside the scan's own resolution): a generic layer should not dominate the scan's relief (code_matlib.md section 3; OURS) |
| materials/1/tints/0/checks/albedo.dielectric_range | PASS | 0.000 |  | dielectric texels out of 30-240 sRGB: 0.00% < 30, 0.00% > 240; FAIL above 1% (pbr-guide A1/A3) |
| materials/1/tints/0/checks/albedo.dielectric_dark | PASS | 0.000 |  | 0.00% dielectric texels < 50 sRGB (pbr-guide A2) |
| materials/1/tints/0/checks/albedo.class_band | PASS | 0.072 | [0.03, 0.8] | luminance p50 0.072 linear vs painted_metal band (0.03, 0.8) (pbr-guide req. 5) |
| materials/1/tints/0/checks/metallic.binary | PASS | 0.000 |  | 0.00% grey metallic texels (0.1-0.92), max 5% (pbr-guide M2) |
| materials/1/tints/0/checks/metallic.dielectric_class | PASS | 0.003 |  | painted_metal mean metallic 0.002 < 0.05 (pbr-guide M4) |
| materials/1/tints/0/checks/density.albedo | PASS | 1024.000 | [512, 1024] | albedo 1024 px/m: floor 512, hero 1024 (C23, paper_vistexres R3) |
| materials/1/tints/0/checks/density.normal | PASS | 1024.000 |  | normal 1024 px/m >= 512 (one octave under albedo, vistexres R4) |
| materials/1/tints/0/checks/normal.unit_length | PASS | 0.001 |  | mean | |n| - 1 | = 0.000 (< 0.05, pbr-guide N1) |
| materials/1/tints/0/checks/normal.detail_share | PASS | 0.202 |  | shared detail normal (0.6 m 'stucco', weight 0.037) is 20% of the slope variance in band 128 c/m (inside the scan's own resolution): a generic layer should not dominate the scan's relief (code_matlib.md section 3; OURS) |
| materials/2/tints/0/checks/albedo.dielectric_range | PASS | 0.000 |  | dielectric texels out of 30-240 sRGB: 0.00% < 30, 0.00% > 240; FAIL above 1% (pbr-guide A1/A3) |
| materials/2/tints/0/checks/albedo.dielectric_dark | PASS | 0.010 |  | 0.96% dielectric texels < 50 sRGB (pbr-guide A2) |
| materials/2/tints/0/checks/albedo.class_band | PASS | 0.065 | [0.03, 0.8] | luminance p50 0.065 linear vs painted_metal band (0.03, 0.8) (pbr-guide req. 5) |
| materials/2/tints/0/checks/metallic.binary | PASS | 0.000 |  | 0.00% grey metallic texels (0.1-0.92), max 5% (pbr-guide M2) |
| materials/2/tints/0/checks/metallic.dielectric_class | PASS | 0.003 |  | painted_metal mean metallic 0.003 < 0.05 (pbr-guide M4) |
| materials/2/tints/0/checks/density.albedo | PASS | 1024.000 | [512, 1024] | albedo 1024 px/m: floor 512, hero 1024 (C23, paper_vistexres R3) |
| materials/2/tints/0/checks/density.normal | PASS | 1024.000 |  | normal 1024 px/m >= 512 (one octave under albedo, vistexres R4) |
| materials/2/tints/0/checks/normal.unit_length | PASS | 0.001 |  | mean | |n| - 1 | = 0.001 (< 0.05, pbr-guide N1) |
| materials/2/tints/0/checks/normal.detail_share | PASS | 0.201 |  | shared detail normal (0.6 m 'stucco', weight 0.070) is 20% of the slope variance in band 128 c/m (inside the scan's own resolution): a generic layer should not dominate the scan's relief (code_matlib.md section 3; OURS) |
| materials/2/tints/1/checks/albedo.dielectric_range | PASS | 0.000 |  | dielectric texels out of 30-240 sRGB: 0.00% < 30, 0.00% > 240; FAIL above 1% (pbr-guide A1/A3) |
| materials/2/tints/1/checks/albedo.dielectric_dark | PASS | 0.000 |  | 0.00% dielectric texels < 50 sRGB (pbr-guide A2) |
| materials/2/tints/1/checks/albedo.class_band | PASS | 0.101 | [0.03, 0.8] | luminance p50 0.101 linear vs painted_metal band (0.03, 0.8) (pbr-guide req. 5) |
| materials/2/tints/1/checks/metallic.binary | PASS | 0.000 |  | 0.00% grey metallic texels (0.1-0.92), max 5% (pbr-guide M2) |
| materials/2/tints/1/checks/metallic.dielectric_class | PASS | 0.003 |  | painted_metal mean metallic 0.003 < 0.05 (pbr-guide M4) |
| materials/2/tints/1/checks/density.albedo | PASS | 1024.000 | [512, 1024] | albedo 1024 px/m: floor 512, hero 1024 (C23, paper_vistexres R3) |
| materials/2/tints/1/checks/density.normal | PASS | 1024.000 |  | normal 1024 px/m >= 512 (one octave under albedo, vistexres R4) |
| materials/2/tints/1/checks/normal.unit_length | PASS | 0.001 |  | mean | |n| - 1 | = 0.001 (< 0.05, pbr-guide N1) |
| materials/2/tints/1/checks/normal.detail_share | PASS | 0.201 |  | shared detail normal (0.6 m 'stucco', weight 0.070) is 20% of the slope variance in band 128 c/m (inside the scan's own resolution): a generic layer should not dominate the scan's relief (code_matlib.md section 3; OURS) |
| materials/3/tints/0 | WARN | n/a |  |  |
| materials/3/tints/1 | WARN | n/a |  |  |
| materials/4/checks/density.atlas | PASS | 3047.600 |  | atlas regions P10 3048 px/m (C23 floor 512, hero 1024; lettering wants >= 2000 for hero close-ups, materials skill) |
| masks/checks/wear.edge_width_mm | WARN | 11.730 | [1.847, 10.528] | mask convex-edge core band 11.7 mm vs worn-patch widths on the worn reference 1.8-10.5 mm (different quantities: band = where chips may go; WARN only) |
| masks/checks/wear.edge_resolved | PASS | 9.021 |  | core edge band >= 3 mask texels across (else under-resolved, code_matlib.md section 4; OURS) |
| masks/checks/wear.edge_coverage | PASS | 0.161 | [0.0432, 0.1727] | edge-core coverage 16.1% of UV2 vs worn coverage 8.6% on the reference (within x2; WARN only, OURS) |
| summary | WARN | n/a |  |  |

## J3 pairwise ladder position

S = **10.00** on the ladder L0..L10 (95% bootstrap CI 8.72 - 10.00, 1000 resamples; rounds [1]; base fire_hydrant). Free-fit cross-check S = 7.94, rung-order tau 0.71.

**Round VOID**: position consistency on far rung pairs 0.75 < 0.8; ladder order 1/6 < 5

| reliability | value | bar |
|---|---|---|
| position consistency, rung pairs >= 4 apart | 0.75 (n 4) | >= 0.8 |
| preference fairness | -0.04 | abs <= 0.2 |
| repetition stability | 0.97 (n 12) | >= 0.85 |
| ladder order, pairs 2 apart | 1/6 | >= 5/6 |
| error rate | 0.000 (0/188) | <= 0.05 |
| position consistency, all pairs (info) | 0.93 (n 76) | |
| tie rate (info) | 0.21 | |

Per framing (which views fall short):

| framing | S | CI | ours win rate |
|---|---|---|---|
| crop:back_0 | 7.17 | 4.25 - 10.00 | 0.64 |
| crop:top34_2 | 8.76 | 5.56 - 10.00 | 0.73 |
| far | 9.65 | 6.42 - 10.00 | 0.77 |
| crop:front_7 | 10.00 | 10.00 - 10.00 | 1.00 |
| crop:right_7 | 10.00 | 10.00 - 10.00 | 1.00 |
| whole | 10.00 | 5.14 - 10.00 | 0.82 |

Ours vs each rung (both orders combined, all framings):

| rung | ours score | W/T/L |
|---|---|---|
| L0 | 1.00 | 6/0/0 |
| L1 | 0.92 | 5/1/0 |
| L2 | 0.92 | 5/1/0 |
| L3 | 1.00 | 6/0/0 |
| L4 | 1.00 | 6/0/0 |
| L5 | 0.83 | 5/0/1 |
| L6 | 0.67 | 4/0/2 |
| L7 | 0.75 | 4/1/1 |
| L8 | 0.75 | 4/1/1 |
| L9 | 0.58 | 3/1/2 |
| L10 | 0.67 | 4/0/2 |

Per-knob diagnosis: not judged this round (`make --knobs`).

Defects of OUR images (un-blinded):

- [crop:top34_2 vs L0] dome and upper barrel: paint chips are flat colour patches with almost no depth in the normal render; the dome reads as a clean CG shell between them
- [crop:top34_2 vs L0] bonnet flange hex nuts: nut and flange corners are hard CG edges with no bevel highlight; rust on the nuts is a uniform speckle
- [crop:top34_2 vs L0] lower barrel toward base: no water-run streaks or grime build-up near the base; paint roughness is a uniform satin over the whole body
- [crop:top34_2 vs L0] dome and upper barrel: paint chips are flat colour patches with almost no depth in the normal render; the dome reads as a clean CG shell between them
- [crop:top34_2 vs L0] bonnet flange hex nuts: nut and flange corners are hard CG edges with no bevel highlight; rust on the nuts is a uniform speckle
- [crop:top34_2 vs L0] lower barrel toward base: no water-run streaks or grime build-up near the base; paint roughness is a uniform satin over the whole body
- [crop:top34_2 vs L4] dome and upper barrel: paint chips are flat colour patches with almost no depth in the normal render; the dome reads as a clean CG shell between them
- [crop:top34_2 vs L4] bonnet flange hex nuts: nut and flange corners are hard CG edges with no bevel highlight; rust on the nuts is a uniform speckle
- [crop:top34_2 vs L4] lower barrel toward base: no water-run streaks or grime build-up near the base; paint roughness is a uniform satin over the whole body
- [crop:top34_2 vs L4] dome and upper barrel: paint chips are flat colour patches with almost no depth in the normal render; the dome reads as a clean CG shell between them
- [crop:top34_2 vs L4] bonnet flange hex nuts: nut and flange corners are hard CG edges with no bevel highlight; rust on the nuts is a uniform speckle
- [crop:top34_2 vs L4] lower barrel toward base: no water-run streaks or grime build-up near the base; paint roughness is a uniform satin over the whole body
- [crop:front_7 vs L10] dome and upper barrel: paint chips are flat colour patches with almost no depth in the normal render; the dome reads as a clean CG shell between them
- [crop:front_7 vs L10] bonnet flange hex nuts: nut and flange corners are hard CG edges with no bevel highlight; rust on the nuts is a uniform speckle
- [crop:front_7 vs L10] lower barrel toward base: no water-run streaks or grime build-up near the base; paint roughness is a uniform satin over the whole body
- [crop:front_7 vs L10] dome and upper barrel: paint chips are flat colour patches with almost no depth in the normal render; the dome reads as a clean CG shell between them
- [crop:front_7 vs L10] bonnet flange hex nuts: nut and flange corners are hard CG edges with no bevel highlight; rust on the nuts is a uniform speckle
- [crop:front_7 vs L10] lower barrel toward base: no water-run streaks or grime build-up near the base; paint roughness is a uniform satin over the whole body
- [crop:right_7 vs L9] dome and upper barrel: paint chips are flat colour patches with almost no depth in the normal render; the dome reads as a clean CG shell between them
- [crop:right_7 vs L9] bonnet flange hex nuts: nut and flange corners are hard CG edges with no bevel highlight; rust on the nuts is a uniform speckle
- [crop:right_7 vs L9] lower barrel toward base: no water-run streaks or grime build-up near the base; paint roughness is a uniform satin over the whole body
- [crop:right_7 vs L9] dome and upper barrel: paint chips are flat colour patches with almost no depth in the normal render; the dome reads as a clean CG shell between them
- [crop:right_7 vs L9] bonnet flange hex nuts: nut and flange corners are hard CG edges with no bevel highlight; rust on the nuts is a uniform speckle
- [crop:right_7 vs L9] lower barrel toward base: no water-run streaks or grime build-up near the base; paint roughness is a uniform satin over the whole body
- [crop:right_7 vs L4] dome and upper barrel: paint chips are flat colour patches with almost no depth in the normal render; the dome reads as a clean CG shell between them
- [crop:right_7 vs L4] bonnet flange hex nuts: nut and flange corners are hard CG edges with no bevel highlight; rust on the nuts is a uniform speckle
- [crop:right_7 vs L4] lower barrel toward base: no water-run streaks or grime build-up near the base; paint roughness is a uniform satin over the whole body
- [crop:right_7 vs L4] dome and upper barrel: paint chips are flat colour patches with almost no depth in the normal render; the dome reads as a clean CG shell between them
- [crop:right_7 vs L4] bonnet flange hex nuts: nut and flange corners are hard CG edges with no bevel highlight; rust on the nuts is a uniform speckle
- [crop:right_7 vs L4] lower barrel toward base: no water-run streaks or grime build-up near the base; paint roughness is a uniform satin over the whole body
- [far vs L3] whole silhouette at 20 m: very dark, low-saturation red merges with its own shadow; bonnet detail disappears
- [far vs L3] base flange: dark base and body run together, little value separation
- [far vs L3] top dome: no readable highlight on the dome at this distance
- [far vs L3] whole silhouette at 20 m: very dark, low-saturation red merges with its own shadow; bonnet detail disappears
- [far vs L3] base flange: dark base and body run together, little value separation
- [far vs L3] top dome: no readable highlight on the dome at this distance
- [crop:right_7 vs L6] dome and upper barrel: paint chips are flat colour patches with almost no depth in the normal render; the dome reads as a clean CG shell between them
- [crop:right_7 vs L6] bonnet flange hex nuts: nut and flange corners are hard CG edges with no bevel highlight; rust on the nuts is a uniform speckle
- [crop:right_7 vs L6] lower barrel toward base: no water-run streaks or grime build-up near the base; paint roughness is a uniform satin over the whole body
- [crop:right_7 vs L6] dome and upper barrel: paint chips are flat colour patches with almost no depth in the normal render; the dome reads as a clean CG shell between them
- [crop:right_7 vs L6] bonnet flange hex nuts: nut and flange corners are hard CG edges with no bevel highlight; rust on the nuts is a uniform speckle
- [crop:right_7 vs L6] lower barrel toward base: no water-run streaks or grime build-up near the base; paint roughness is a uniform satin over the whole body
- [crop:back_0 vs L2] dome and upper barrel: paint chips are flat colour patches with almost no depth in the normal render; the dome reads as a clean CG shell between them
- [crop:back_0 vs L2] bonnet flange hex nuts: nut and flange corners are hard CG edges with no bevel highlight; rust on the nuts is a uniform speckle
- [crop:back_0 vs L2] lower barrel toward base: no water-run streaks or grime build-up near the base; paint roughness is a uniform satin over the whole body
- [crop:back_0 vs L2] dome and upper barrel: paint chips are flat colour patches with almost no depth in the normal render; the dome reads as a clean CG shell between them
- [crop:back_0 vs L2] bonnet flange hex nuts: nut and flange corners are hard CG edges with no bevel highlight; rust on the nuts is a uniform speckle
- [crop:back_0 vs L2] lower barrel toward base: no water-run streaks or grime build-up near the base; paint roughness is a uniform satin over the whole body
- [crop:top34_2 vs L2] dome and upper barrel: paint chips are flat colour patches with almost no depth in the normal render; the dome reads as a clean CG shell between them
- [crop:top34_2 vs L2] bonnet flange hex nuts: nut and flange corners are hard CG edges with no bevel highlight; rust on the nuts is a uniform speckle
- [crop:top34_2 vs L2] lower barrel toward base: no water-run streaks or grime build-up near the base; paint roughness is a uniform satin over the whole body
- [crop:top34_2 vs L2] dome and upper barrel: paint chips are flat colour patches with almost no depth in the normal render; the dome reads as a clean CG shell between them
- [crop:top34_2 vs L2] bonnet flange hex nuts: nut and flange corners are hard CG edges with no bevel highlight; rust on the nuts is a uniform speckle
- [crop:top34_2 vs L2] lower barrel toward base: no water-run streaks or grime build-up near the base; paint roughness is a uniform satin over the whole body
- [crop:back_0 vs L7] dome and upper barrel: paint chips are flat colour patches with almost no depth in the normal render; the dome reads as a clean CG shell between them
- [crop:back_0 vs L7] bonnet flange hex nuts: nut and flange corners are hard CG edges with no bevel highlight; rust on the nuts is a uniform speckle
- [crop:back_0 vs L7] lower barrel toward base: no water-run streaks or grime build-up near the base; paint roughness is a uniform satin over the whole body
- [crop:back_0 vs L7] dome and upper barrel: paint chips are flat colour patches with almost no depth in the normal render; the dome reads as a clean CG shell between them
- [crop:back_0 vs L7] bonnet flange hex nuts: nut and flange corners are hard CG edges with no bevel highlight; rust on the nuts is a uniform speckle
- [crop:back_0 vs L7] lower barrel toward base: no water-run streaks or grime build-up near the base; paint roughness is a uniform satin over the whole body

## J4 human calibration

J4: not yet run.
