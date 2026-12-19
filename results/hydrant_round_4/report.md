# Judge report: hydrant round 4

**Verdict: 9.9/10**  (J1: 0 FAIL, 8 WARN)

Bench hash `603724a208f3e440399886ab445e443345dcfb75`, critic prompt `fb53dc84417e`, built 2026-12-18 19:41:17.
Rule (C23): 10/10 = every J1 check PASS and J3 valid with S >= 9.5 and CI lower bound >= 9.

## J1 measurements

4 PASS, 8 WARN, 0 FAIL.

| check | status | value | ref P10-P90 | why |
|---|---|---|---|---|
| materials/0/tints/0 | WARN | n/a |  |  |
| materials/0/tints/1 | WARN | n/a |  |  |
| materials/1/tints/0 | WARN | n/a |  |  |
| materials/2/tints/0 | WARN | n/a |  |  |
| materials/2/tints/1 | WARN | n/a |  |  |
| materials/3/tints/0 | WARN | n/a |  |  |
| materials/3/tints/1 | WARN | n/a |  |  |
| materials/4/checks/density.atlas | PASS | 3047.600 |  | atlas regions P10 3048 px/m (C23 floor 512, hero 1024; lettering wants >= 2000 for hero close-ups, materials skill) |
| masks/checks/wear.edge_width_mm | PASS | 8.360 | [1.847, 10.528] | mask convex-edge core band 8.4 mm vs worn-patch widths on the worn reference 1.8-10.5 mm (different quantities: band = where chips may go; WARN only) |
| masks/checks/wear.edge_resolved | PASS | 6.432 |  | core edge band >= 3 mask texels across (else under-resolved, code_matlib.md section 4; OURS) |
| masks/checks/wear.edge_coverage | PASS | 0.124 | [0.0432, 0.1727] | edge-core coverage 12.4% of UV2 vs worn coverage 8.6% on the reference (within x2; WARN only, OURS) |
| summary | WARN | n/a |  |  |

## J3 pairwise ladder position

**At or above the ladder top (ref fire_hydrant)**: ours beat the top level in every framing (both orders agree), so S = 10.

S = **10.00** on the validated ladder (6 levels, run 0; lowest level = 0, top level = 10) (95% bootstrap CI 10.00 - 10.00, 1000 resamples; rounds [4]; base fire_hydrant). Free-fit cross-check S = 10.00, rung-order tau 1.00.

Valid levels (merged rungs the judge cannot tell apart; `python -m assetgen.judge.pairwise.ladder`):

| level | rungs | opponent | position |
|---|---|---|---|
| V0 | L0 | L0 | 0.00 |
| V1 | L1 | L1 | 5.40 |
| V2 | L2+L3 | L3 | 6.81 |
| V3 | L4+L5 | L5 | 8.18 |
| V4 | L6+L7 | L6 | 9.12 |
| V5 | L8+L9+L10 | L9 | 10.00 |

| reliability | value | bar |
|---|---|---|
| position consistency, rung pairs >= 4 apart | 1.00 (n 4) | >= 0.8 |
| preference fairness | 0.00 | flag above 0.2 |
| repetition stability | 1.00 (n 12) | >= 0.85 |
| ladder order, pairs 2 apart (valid levels) | 6/6 | >= 5/6 |
| error rate | 0.000 (0/128) | <= 0.05 |
| position consistency, all pairs (info) | 1.00 (n 46) | |
| tie rate (info) | 0.02 | |

Per framing (which views fall short):

| framing | S | CI | ours win rate |
|---|---|---|---|
| crop:back_2 | 10.00 | 9.33 - 10.00 | 1.00 |
| crop:low34_7 | 10.00 | 9.33 - 10.00 | 1.00 |
| crop:right_4 | 10.00 | 10.00 - 10.00 | 1.00 |
| crop:top34_2 | 10.00 | 10.00 - 10.00 | 1.00 |
| far | 10.00 | 9.33 - 10.00 | 1.00 |
| whole | 10.00 | 10.00 - 10.00 | 1.00 |

Ours vs each rung (both orders combined, all framings):

| rung | ours score | W/T/L |
|---|---|---|
| L0 | 1.00 | 6/0/0 |
| L1 | 1.00 | 6/0/0 |
| L3 | 1.00 | 6/0/0 |
| L5 | 1.00 | 6/0/0 |
| L6 | 1.00 | 6/0/0 |
| L9 | 1.00 | 6/0/0 |

Per-knob diagnosis: not judged this round (`make --knobs`).

Defects of OUR images (un-blinded):

- [crop:top34_2 vs L1] dome, top: Dark speckle scratches are fairly uniform across the dome and do not follow exposure
- [crop:top34_2 vs L1] flange bolts, centre band: Bolt heads are slightly soft and blurred and lack crisp edge highlights
- [crop:top34_2 vs L1] outlet cap face, lower left: Cast lettering on the cap is blurry and low resolution
- [crop:top34_2 vs L1] dome: Uniform speckle scratches
- [crop:top34_2 vs L1] flange bolts: Soft bolt heads
- [crop:top34_2 vs L1] cap lettering: Blurry lettering
- [crop:right_4 vs L5] upper flange, top: Flange edge is a hard, unbevelled box corner
- [crop:right_4 vs L5] body, lower right around the bolts: Pale chip patches look slightly stamped and similar in shape
- [crop:right_4 vs L5] outlet nut, far left: Hex nut faces are flat with razor-sharp edges and little wear
- [crop:right_4 vs L5] top flange: Unbevelled edge
- [crop:right_4 vs L5] chip patches: Somewhat repeated
- [crop:right_4 vs L5] outlet nut: Clean sharp nut
- [crop:right_4 vs L3] top flange edge: Unbevelled box-like edge with a razor-sharp corner
- [crop:right_4 vs L3] lower body bolts: Pale chip patches around the bolts look similar and stamped
- [crop:right_4 vs L3] left outlet nut: Hex nut is sharp-edged and clean, with little wear compared with the body
- [crop:right_4 vs L3] top flange: Unbevelled edge
- [crop:right_4 vs L3] chip patches: Somewhat repeated
- [crop:right_4 vs L3] outlet nut: Clean sharp nut
- [crop:low34_7 vs L1] barrel left edge: Paint-flake ridges are somewhat large and blobby for the scale
- [crop:low34_7 vs L1] small bolt, right edge: Hex bolt is sharp-edged and lacks wear
- [crop:low34_7 vs L1] barrel lower third: Dark speckles are evenly distributed rather than concentrated toward the base
- [crop:low34_7 vs L1] barrel left: Oversized flake ridges
- [crop:low34_7 vs L1] bolt: Clean sharp hex bolt
- [crop:low34_7 vs L1] barrel lower: Even speckles
- [whole vs L3] dome top: Speckle scratches are uniform across the dome
- [whole vs L3] lower barrel: Fairly even red with limited grime build-up near the base
- [whole vs L3] chain, centre: Chain is thin and dark, with little metal response
- [whole vs L3] dome top: Uniform speckle scratches across the dome
- [whole vs L3] lower barrel: Limited grime build-up near the base
- [whole vs L3] chain: Thin dark chain with little metal response
- [crop:back_2 vs L6] flange, centre: Flange edges are sharp boxes with no bevel highlight
- [crop:back_2 vs L6] white chip below the flange: Bright chip patch looks pasted on and overly white
- [crop:back_2 vs L6] dome top: Uniform speckle pattern across the dome
- [crop:back_2 vs L6] flange: Sharp unbevelled box edges
- [crop:back_2 vs L6] chip below the flange: Overly bright pasted-on chip
- [crop:back_2 vs L6] dome: Uniform speckles
- [crop:right_4 vs L0] top flange: Flange edge is unbevelled and razor sharp
- [crop:right_4 vs L0] lower body chips: Pale chip patches look somewhat repeated
- [crop:right_4 vs L0] left outlet nut: Hex nut is clean and sharp, with little wear
- [crop:right_4 vs L0] top flange: Unbevelled edge
- [crop:right_4 vs L0] chip patches: Somewhat stamped
- [crop:right_4 vs L0] outlet nut: Clean sharp nut
- [far vs L1] hydrant, whole: Detail collapses to a dark red blob, and caps are barely distinct
- [far vs L1] hydrant top: Dome has no highlight separation from the body
- [far vs L1] base: Base merges into the shadow
- [far vs L1] hydrant: Detail collapses to a blob
- [far vs L1] dome: No highlight separation
- [far vs L1] base: Merges into the shadow
- [crop:low34_7 vs L5] barrel left edge: Flake ridges are blobby and large for the scale
- [crop:low34_7 vs L5] bolt, right edge: Sharp-edged clean hex bolt
- [crop:low34_7 vs L5] barrel lower third: Dark speckles are evenly distributed
- [crop:low34_7 vs L5] barrel left: Blobby, oversized flake ridges
- [crop:low34_7 vs L5] bolt: Clean sharp hex bolt
- [crop:low34_7 vs L5] barrel lower: Evenly distributed speckles
- [whole vs L0] dome: Uniform speckle scratches
- [whole vs L0] lower barrel: Limited base grime
- [whole vs L0] chain: Thin dark chain with little specular
- [whole vs L0] dome: Uniform speckles
- [whole vs L0] lower barrel: Limited base grime
- [whole vs L0] chain: Thin dark chain

## J4 human calibration

J4: not yet run.
