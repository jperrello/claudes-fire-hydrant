# Judge report: hydrant round 2

**Verdict: no score**  (J1: 0 FAIL, 4 WARN; J3 round VOID: ladder order 4/6 < 5)

Bench hash `603724a208f3e440399886ab445e443345dcfb75`, critic prompt `fb53dc84417e`, built 2026-12-18 16:35:55.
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

S = **10.00** on the ladder L0..L10 (95% bootstrap CI 10.00 - 10.00, 1000 resamples; rounds [2]; base fire_hydrant). Free-fit cross-check S = 7.34, rung-order tau 0.38.

**Round VOID**: ladder order 4/6 < 5

| reliability | value | bar |
|---|---|---|
| position consistency, rung pairs >= 4 apart | 1.00 (n 4) | >= 0.8 |
| preference fairness | 0.01 | abs <= 0.2 |
| repetition stability | 0.97 (n 12) | >= 0.85 |
| ladder order, pairs 2 apart (rungs) | 4/6 | >= 5/6 |
| error rate | 0.000 (0/188) | <= 0.05 |
| position consistency, all pairs (info) | 0.96 (n 76) | |
| tie rate (info) | 0.05 | |

Per framing (which views fall short):

| framing | S | CI | ours win rate |
|---|---|---|---|
| crop:top34_1 | 6.45 | 2.29 - 10.00 | 0.59 |
| crop:back_1 | 10.00 | 10.00 - 10.00 | 1.00 |
| crop:front_7 | 10.00 | 10.00 - 10.00 | 1.00 |
| crop:left_6 | 10.00 | 10.00 - 10.00 | 1.00 |
| far | 10.00 | 10.00 - 10.00 | 1.00 |
| whole | 10.00 | 5.87 - 10.00 | 0.82 |

Ours vs each rung (both orders combined, all framings):

| rung | ours score | W/T/L |
|---|---|---|
| L0 | 1.00 | 6/0/0 |
| L1 | 1.00 | 6/0/0 |
| L2 | 0.92 | 5/1/0 |
| L3 | 1.00 | 6/0/0 |
| L4 | 0.83 | 5/0/1 |
| L5 | 0.83 | 5/0/1 |
| L6 | 0.83 | 5/0/1 |
| L7 | 0.83 | 5/0/1 |
| L8 | 0.83 | 5/0/1 |
| L9 | 1.00 | 6/0/0 |
| L10 | 0.83 | 5/0/1 |

Per-knob diagnosis: not judged this round (`make --knobs`).

Defects of OUR images (un-blinded):

- [crop:front_7 vs L10] lower body: dark scratch specks are scattered evenly with similar size and orientation, reading as an overlaid stamp rather than wear driven by shape
- [crop:front_7 vs L10] right edge vertical rib: rib has a razor-hard silhouette edge with no bevel highlight
- [crop:front_7 vs L10] upper left cap nut: rust chipping on the pentagon nut is so heavy and uniform it looks like a noise mask rather than edge wear
- [crop:front_7 vs L10] lower body: uniform dark flecks
- [crop:front_7 vs L10] upper right nozzle nut: uniform rust noise
- [crop:front_7 vs L10] right vertical rib: hard unbevelled edge
- [crop:left_6 vs L1] body surface: dark scratch flecks are evenly distributed everywhere with similar shape, a repetitive overlay
- [crop:left_6 vs L1] right side bolt head: small bolt has a hard faceted hex silhouette and blobby rust cap
- [crop:left_6 vs L1] left silhouette step: step in the casting is a hard angular kink with no bevel highlight
- [crop:left_6 vs L1] body: dark flecks evenly distributed regardless of exposure
- [crop:left_6 vs L1] bolt, right of centre: small bolt is a hard hex with no bevel and a blobby rust top
- [crop:left_6 vs L1] left silhouette step: angular kink without bevel highlight
- [crop:back_1 vs L2] dome surface: dark flecks repeat at uniform density across the whole dome, ignoring top vs side exposure
- [crop:back_1 vs L2] operating nut on top: square nut has crisp unbevelled box edges and only flat rust staining at its corners
- [crop:back_1 vs L2] bonnet rim bolts: rust on rim and bolts is a uniform noisy band rather than drip or crevice-driven
- [crop:back_1 vs L2] dome: dark flecks at uniform density over the whole dome
- [crop:back_1 vs L2] operating nut, top: hard unbevelled box edges
- [crop:back_1 vs L2] rim bolts, bottom edge: uniform rust noise on every bolt
- [crop:front_7 vs L8] lower body: dark scratch specks evenly sprinkled everywhere, not concentrated where handling or water would cause them
- [crop:front_7 vs L8] upper right nozzle nut: rust mottling on the nut is noisy and uniform, reads as a procedural mask
- [crop:front_7 vs L8] right vertical rib: rib has a hard unbevelled silhouette
- [crop:front_7 vs L8] lower body: uniform dark flecks
- [crop:front_7 vs L8] cap nut, upper left: uniform rust over the whole nut
- [crop:front_7 vs L8] right vertical rib: hard unbevelled edge
- [far vs L10] whole object: overall value is quite dark, losing some readability of the red paint at distance
- [far vs L10] bonnet: bonnet and body blend into one dark mass with little highlight on the dome
- [far vs L10] nozzles: side nozzles barely separate from the body silhouette at this distance
- [far vs L10] whole object: dark value loses red saturation
- [far vs L10] side nozzles: merge into body
- [far vs L10] dome top: weak highlight
- [far vs L7] whole object: very dark overall value; red paint saturation is lost
- [far vs L7] body: body and nozzles merge into a single mass
- [far vs L7] top: dome highlight is weak so the form reads flat at distance
- [far vs L7] whole object: overall value dark, red paint saturation lost
- [far vs L7] side nozzles: nozzles merge into the body silhouette
- [far vs L7] dome top: weak highlight so the rounded top reads flat
- [crop:front_7 vs L4] lower body: dark scratch flecks are uniformly distributed, a repeated overlay
- [crop:front_7 vs L4] cap nut, upper left: rust/chipping covers the whole nut evenly instead of concentrating on corners
- [crop:front_7 vs L4] right vertical rib: hard edge with no bevel highlight
- [crop:front_7 vs L4] lower body: dark flecks uniformly scattered with identical density
- [crop:front_7 vs L4] upper right nozzle nut: uniform rust noise covers the whole nut
- [crop:front_7 vs L4] right vertical rib: hard unbevelled edge
- [whole vs L3] bonnet dome: paint chips are evenly scattered small flecks, not concentrated on the top edge or rim
- [whole vs L3] base flange bolts: bolt heads are small hard hex blocks with little bevel
- [whole vs L3] barrel: overall paint is uniformly matte with little roughness variation between worn and painted areas
- [whole vs L3] dome: evenly scattered chip flecks, not edge-driven
- [whole vs L3] base flange bolts: hard hex blocks with no bevel
- [whole vs L3] barrel: uniform matte roughness with no paint/metal contrast
- [crop:left_6 vs L8] body: evenly distributed dark flecks ignoring exposure
- [crop:left_6 vs L8] bolt, right of centre: hard hex bolt with blobby rust cap
- [crop:left_6 vs L8] left silhouette step: angular kink with no bevel highlight
- [crop:left_6 vs L8] body: uniform dark flecks at constant density
- [crop:left_6 vs L8] bolt, right of centre: hard hex with blobby rust cap
- [crop:left_6 vs L8] left silhouette step: no bevel highlight
- [crop:front_7 vs L1] lower body: uniform dark speck overlay, same density everywhere
- [crop:front_7 vs L1] cap nut, upper left: rust covers the whole nut evenly instead of the corners
- [crop:front_7 vs L1] right vertical rib: hard unbevelled edge
- [crop:front_7 vs L1] lower body: uniform dark flecks
- [crop:front_7 vs L1] upper right nozzle nut: uniform rust noise
- [crop:front_7 vs L1] right vertical rib: hard unbevelled edge

## J4 human calibration

J4: not yet run.
