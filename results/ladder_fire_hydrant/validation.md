# Ladder validation: fire_hydrant run 0

**VALID**: K = 6 distinguishable levels (need >= 5).

Bench `603724a208f3e440399886ab445e443345dcfb75`, critic prompt `fb53dc84417e`, CI rule `overlap`, 1000 bootstrap resamples. Rule: keep only ladder steps the judge can tell apart (paper_blendergym.md req. 8, paper_textured-mesh-qa.md req. 5).

| reliability | value | bar |
|---|---|---|
| preference fairness | -0.48 | flag above 0.2 |
| repetition stability | 0.94 (n 24) | >= 0.85 |
| error rate | 0.000 (0/290) | <= 0.05 |
| position consistency k/k+1 (info: resolution) | 0.26 | |
| position consistency k/k+2 (info) | 0.63 | |
| tie rate (info) | 0.00 | |

Flags (reported, not voiding): |preference fairness| -0.48 > 0.2 (position bias; both-order rule applied)

Rung strengths (free BT, centred, 95% CI):

| rung | x | CI |
|---|---|---|
| L0 | -9.03 | -10.04 .. -8.27 |
| L1 | -2.62 | -3.78 .. -1.94 |
| L2 | -1.35 | -2.23 .. -0.71 |
| L3 | -0.54 | -1.23 .. -0.01 |
| L4 | +0.34 | -0.23 .. +0.90 |
| L5 | +1.01 | +0.58 .. +1.57 |
| L6 | +1.61 | +1.21 .. +2.19 |
| L7 | +1.99 | +1.57 .. +2.60 |
| L8 | +2.73 | +2.23 .. +3.51 |
| L9 | +2.92 | +2.40 .. +3.66 |
| L10 | +2.94 | +2.41 .. +3.73 |

Valid levels:

| level | rungs | rep | position (0-10) | strength CI |
|---|---|---|---|---|
| V0 | L0 | L0 | 0.00 | -10.04 .. -8.27 |
| V1 | L1 | L1 | 5.40 | -3.78 .. -1.94 |
| V2 | L2+L3 | L3 | 6.81 | -1.65 .. -0.46 |
| V3 | L4+L5 | L5 | 8.18 | +0.28 .. +1.15 |
| V4 | L6+L7 | L6 | 9.12 | +1.44 .. +2.30 |
| V5 | L8+L9+L10 | L9 | 10.00 | +2.36 .. +3.59 |

Merges:

- L9+L10: CI overlap (L9 vs L10)
- L8+L9+L10: CI overlap (L8 vs L9+L10)
- L6+L7: CI overlap (L6 vs L7)
- L4+L5: CI overlap (L4 vs L5)
- L2+L3: CI overlap (L2 vs L3)

Per framing:

| framing | k/k+1 correct | k/k+2 correct | inverted pairs | note |
|---|---|---|---|---|
| crop:back_9 | 0.10 | 0.78 | - | cannot separate levels >= V4 (rungs >= L6): not used for ladder-order controls there |
| crop:front_2 | 0.18 | 0.33 | - | cannot separate levels >= V3 (rungs >= L4): not used for ladder-order controls there |
| crop:left_0 | 0.45 | 0.83 | - | separates every adjacent valid level |
| crop:low34_6 | 0.42 | 0.60 | - | does not separate V3|V4 |
| crop:right_9 | 0.36 | 1.00 | - | separates every adjacent valid level |
| crop:top34_0 | 0.10 | 0.33 | - | cannot separate levels >= V2 (rungs >= L2): not used for ladder-order controls there |
| whole | 0.17 | 0.44 | - | cannot separate levels >= V3 (rungs >= L4): not used for ladder-order controls there |
