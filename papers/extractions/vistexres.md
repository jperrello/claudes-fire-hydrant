# paper_vistexres: Wolski et al., "Selecting texture resolution using a task-specific visibility metric" (PG 2019)

Full note: `site/docs/vistexres.md`. Page numbers refer to the 12-page PDF.

## What the paper measured
- **Stimuli:** 33 UE4 assets, 127 scenes; albedo and normal maps reduced from 1024² to 24² in 20 px steps (51 levels, Lanczos). Five ladders: albedo-only, normal-only, both equally, normal 2× albedo, albedo 2× normal. 6,477 images (p. 4).
- **Reference condition:** maximum resolution chosen so that **mip 0 is used for most rendered pixels**, i.e. about ≥1 texel per screen pixel. Mipmapping off, uncompressed RGB (p. 4).
- **Protocol:** method of adjustment to seed, then a **4AFC odd-one-out modified QUEST staircase**. Scenes are interleaved, with 25–30 trials per observer per scene, a 10 s limit per trial and a 0.5 s blank between swaps (pp. 4–5).
- **Threshold:** each observer's 75%-correct point. Outliers beyond 2 SD are dropped. The **10 observers per scene** are combined into a normal CDF, P_det(r) = 1 − Φ((r−µ)/σ) (Eq. 1, p. 5).
- **Criterion:** pick the resolution where **P_det = 0.2**, meaning ≤20% of players notice. The paper uses no "JND" term; its unit is this 20%-population point (p. 6). At asset level, **≤10% of sampled views may exceed P_det 0.2** (p. 9).
- **Viewing:** 60 rendered px/deg (4K at 120 ppd, images upscaled 2×), comparable to a desktop at 45–60 ppd (p. 5). Thresholds are in **rendered-pixel units** and transfer to 1080p/1440p desktops.

## Albedo vs normal: the numbers
- **Table 2 (p. 10)**, albedo/normal after (from 1024/1024): TreasureBox 512/512, Plant 512/128, DemonDoor 256/128, AngelStatue 512/512, King 1024/1024 (irreducible). Memory 8 MB → 2 / 1.1 / 0.3 / 2 / 8 MB.

- **Fig. 13 (p. 12), P_det with the normal map at full resolution.** Albedo ÷2 gives 0.01–0.11 (invisible) on TreasureBox and Plant. Albedo ÷4 gives 0.08–0.78 (mostly visible). Albedo ÷8 gives 0.41–0.99.
- **Normal map reduced, albedo kept full:**
  - Plant: ÷16 still gives ≤0.07.
  - TreasureBox: ÷4 gives 0.04–0.19, and ÷8 gives **0.44–0.91**. Normal maps that carry relief can't be cut freely.
- **King** was already at low texel density because of its large surface. Even albedo ÷2 gives 0.82–0.96 in lit views (p. 10, Fig. 13). **The threshold is a texel-per-pixel ratio, not a map size.**
- **Lighting masks texture loss.** King's dark view tolerates albedo ÷2 at 0.13 (Fig. 13).
- **Transition width:** P_det goes from about 0.05 to about 0.5 within **one octave** (e.g. Plant 512→256: 0.03→0.39). Octave rungs are coarse right at threshold.
- **Pooling:** **93rd percentile**, not max. CNN-GP MAE 1188 (max) vs 184 (P93) (Fig. 9, p. 7); retuned 115 (p. 8).

## Requirements for game2

1. **R1. Gate texel density (px/m) against screen px/m at the design distance**, never map size (King, p. 10).

2. **R2. Screen px/m formula.** Use `s(d) = H_px / (2·d·tan(vfov/2))`. Godot's Camera3D `fov` is vertical with the default keep-height setting. Values are for surfaces facing the camera:

   | Setup | 1.5 m | 3 m | 5 m | 10 m | 20 m |
   |---|---|---|---|---|---|
   | 1080p, vfov 70° | 514 | 257 | 154 | 77 | 39 |
   | 1440p, vfov 70° | 686 | 343 | 206 | 103 | 51 |
   | 1080p, hfov 75° (vfov 46.7°) | 834 | 417 | 250 | 125 | 63 |
   | 1440p, hfov 75° | 1112 | 556 | 334 | 167 | 83 |

   This table is game2's own derivation, not the paper's.

3. **R3. Albedo minimum (inference from pp. 4, 12).** The paper's invisible reference is about 1 texel per pixel, and ÷2 was invisible on most assets.
   - **Ideal:** albedo px/m ≥ s(d_min).
   - **Hard floor:** 0.5·s(d_min). Below the floor, ÷4 equivalent, expect P_det of 0.3–0.8.
   - Example: 1.5 m close-up, 1440p, vfov 70°: ideal ≈686, floor ≈343 → author **1024 px/m** for close-up surfaces, **512 px/m** floor. At 20 m, >50–80 px/m is over-resolved (mips decide).

4. **R4. Normal-map minimum.** Normal maps may sit **one octave below albedo**, so normal px/m ≥ 0.5·albedo px/m (TreasureBox and AngelStatue kept 512/512; Plant and DemonDoor went to 128) (Table 2, p. 10).
   - Two octaves below only for fine micro-relief; TreasureBox normal ÷8 was clearly visible (p. 12). Gate with per-band normal energy: if much energy sits in the octave to be removed, keep it.

5. **R5. Use the population criterion.** The judge's "visible" verdict should mean that a P93-pooled difference map exceeds the level calibrated to P_det 0.2 (pp. 6, 9). An asset passes when ≤10% of its review views (game2 renders six) fail. With six views that means 0 failures, since 1 failure is 17%.

6. **R6. Pool per-pixel difference maps at the 93rd percentile, never the max** (p. 6). Max pooling makes any deterministic diff-based judge far too conservative (Fig. 9).

7. **R7. Score lit renders, not raw textures**; maps, geometry and light mask each other (pp. 1, 3). Use a fixed light set incl. one grazing and one dim light.

8. **R8. Ladder design for resolution.** Use the paper's five scenarios as five axes: albedo-only, normal-only, both, normal 2× albedo, albedo 2× normal (p. 4).
   - **Rungs:** ÷1, ÷2, ÷4, ÷8, ÷16 (the paper's 1024→64 grid, p. 9), plus **half-octave rungs ÷√2, ÷2√2** because the transition fits in one octave: 7 rungs per axis.
   - Lanczos downsampling; render where mip 0 dominates so mips don't hide the cut (p. 4).

9. **R9. Normal-strength ladder: not covered by the paper.** game2 assumption: strength ×1, ×0.71, ×0.5, ×0.35, ×0.25, ×0; locate the P_det 0.2 point with the P93 diff and R10. Unvalidated until measured.

10. **R10. Human calibration protocol, when game2 validates its judge.**
4AFC odd-one-out QUEST seeded by MoA; interleaved assets; 25–30 trials, 10 s limit, 0.5 s blank; per-observer 75% threshold, drop >2 SD, fit Eq. 1, read P = 0.2; 10 observers (pp. 4–6).

11. **R11. Calibrate the deterministic metric by a bias, not a retrain.** Fit one linear offset per metric to the contrast/diff map so that the pooled P93 prediction hits the measured thresholds (p. 7). The paper drops calibration samples that disagree by >0.05 (p. 8).

12. **R12. Blind spots:** only albedo and normal tested (no roughness/AO), no compression, no motion, no distance term in the learned metric (pp. 4, 10). R2–R4 supply the distance term.

## Cited work worth reading
- Lavoué et al., *A psychophysical evaluation of texture compression masking effects*, TVCG 2018.
- Griffin & Olano, *Evaluating texture compression masking effects using objective IQA metrics*, TVCG 2015.
- Wolski et al., *Dataset and metrics for predicting local visible differences*, TOG 2018.
- Mantiuk et al., *HDR-VDP-2*, TOG 2011.
- Alakuijala et al., *Guetzli (Butteraugli)*, arXiv 2017.
- Guo et al., *Subjective and objective visual quality assessment of textured 3D meshes*, TAP 2016.
- Larkin & O'Sullivan, *Perception of simplification artifacts for animated characters*, APGV 2011.
- Watson & Pelli, *QUEST*, 1983; Vancleef et al., *Two choices good, four choices better*, PLoS ONE 2018.
- Zhang et al., *LPIPS*, CVPR 2018; Čadík et al., *Weaknesses of IQMs for graphics artifacts*, SIGGRAPH Asia 2012.
