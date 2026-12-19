# Paper extraction: Textured Mesh QA (Nehmé et al., arXiv:2202.02397v3, 2023)
Full note: `site/docs/textured-mesh-qa.md`. Page numbers are PDF pages.

## Distortions and level spacing (pp. 6–7)
Levels were picked "to cover a range of high, medium and low quality" (p. 6) and are the same for all 55 models. The full factorial gives 6,250 combinations per model.
- **LoD** (quadric collapse): 10 levels in equal face-count steps, Δ=(F0−2000)/10, with a floor of about 2,000 faces.
- **Position quantization** (Draco): 7–11 bits. **UV quantization:** 6–10 bits. 5 levels each.
- **Texture size** (Lanczos): 2048/1440/1024/712/512. Each step is about ×0.7 in side, about half the texels.
- **JPEG quality:** 90/75/50/25/10.

**Where it saturated** (pseudo-MOS over all 343,750 stimuli, p. 15): JPEG quality ≥50 and texture size >712² (with renders about 650 px wide) made no perceptible difference. The top half of both texture ladders was wasted.

**Interactions** (pp. 15–17):
- Coarse meshes mask position noise: at 7 bits, L1 scored 1.0 and L9 scored 2.4.
- Small textures expose JPEG blocks.
- Rich content masks geometric error.
- Fragmented atlases expose UV error.

**Choosing what to rate** (pp. 7–8): HDR-VDP2 and LPIPS each give a pseudo-MOS. The plane of the two scores was sampled uniformly within quality bins split at 2, 3 and 4, keeping models and levels balanced. Because the samples include points where the two metrics disagree, the rated set is hard to score.

## Rating protocol (pp. 8–10)
- **Method:** DSIS, not pairwise. The reference and the distorted version play side by side. Raters score impairment on a 5-level scale: Imperceptible 5, Perceptible but not annoying 4, Slightly annoying 3, Annoying 2, Very annoying 1.
- **Session:**
  - 30 stimuli + 3 golden units (very poor, very high, one repeated stimulus), about 10–12 min.
  - It opens with 5 training pairs, one per scale level, with the intended score highlighted.
  - Order is random. There is no replay, and voting unlocks only after playback ends.
  - A playlist shows any one model at most twice, and all playlists have matched quality distributions.
- **Raters:** 45 per stimulus, a number chosen from a pilot (60 raters × 30 stimuli) that tracked how fast CIs shrink. In total 148,929 ratings from 4,513 Prolific workers.
- **Screening:** 255 raters rejected (5.6%).
  - The ITU-R BT.500-13 rule (>5% of trials outside ±2 SD, balanced within 30%) flagged 159.
  - Golden units flagged 110: rating the poor stimulus ≥4, rating the high stimulus ≤2, or a repeat differing by ≥3.
- **MOS:** plain mean. Most CIs fall below 0.3. There is no BT or JND scaling.

## Rendering and viewing (pp. 8–9)
- 360° turntable over 8 s in a grey room, lit by one directional light from the top right, with no shadows.
- Equal object sizes, Lambertian shading, mipmaps on.
- Video: 650×550, 30 fps, H.264 at 5 Mbps.
- Viewers: screen ≥1920×1080, full screen enforced.

## Graphics-LPIPS (pp. 10–14)
- **Network:** frozen siamese AlexNet. Squared differences of normalized features pass through a learned 1×1 conv (ω) and a second added one (ω0), then a spatial mean, summed over layers.
- **Patches:** 64×64 at stride 32 on 650×550 main-view snapshots. Patches with >35% background are dropped, leaving about 60 per image.
- **Pooling and loss:** mean pooling, which beat L2, L3 and max pooling. The loss is (Q̂−MOS)² per image.
- **Training:** batches of 4 images × 150 patches; 10 epochs at lr 1e-4 (5 flat, then 5 with linear decay); 5 folds split by source model.
- **Scores:**
  - PLCC 0.85 and AUC_BW 0.96.
  - 0.84 with 4 views.
  - 0.89 on the vertex-colour dataset.
  - About 0.01 lost when the light moves, 0.81 under a spotlight.
  - 0.72 on glossy and 0.74 on metallic materials (p. 13).

## Classical metrics failed (Fig. 10, p. 12)
PLCC / SROCC / AUC_DS / AUC_BW:
- LPIPS 0.58/0.58/0.61/0.82
- SSIM 0.48/0.47/0.58/0.77
- HDR-VDP2 0.59/0.59/0.63/0.83
- iCID 0.49/0.49/0.58/0.77
- Graphics-LPIPS, for comparison, 0.85/0.84/0.75/0.96

Fig. 11 shows why: classical scores cluster by source model, so they cannot rank different assets against each other. On the easier vertex-colour set they reach PLCC 0.79–0.86 (Table 3). Part of their failure here therefore comes from how the stimuli were selected.

## CONCRETE requirements for game2
1. **Rung count.** Use 5 rungs per knob (10 for geometry density), running from imperceptible to very annoying. Use identical rung values on every asset (pp. 6–7).
2. **Texture-resolution knob.** Use 2048/1440/1024/712/512 (about ×0.7 per step) and extend down to 362 and 256. Rungs above the on-screen texel footprint saturate (p. 15).
3. **Compression knob.** Use quality-style levels 90/75/50/25/10. Expect the rungs at ≥50 to be indistinguishable (p. 15), so spend extra rungs at the low end.
4. **Bevel and geometry-density knob.** Use 10 equal steps down to a fixed floor (p. 6). Hold all other knobs at their best levels on single-knob ladders (p. 16).
5. **Normal strength and roughness variance.** These were not tested in the paper. Use 5 levels, then pilot-check that adjacent rungs are distinguishable. Equal parameter steps were not equal perceptual steps (pp. 15–16).
6. **Calibration pairs.** Choose pairs where two automatic scorers disagree (e.g. VLM judge vs LPIPS), sampled uniformly across score bins and balanced over assets and knobs (pp. 7–8).
7. **Human 2AFC page.**
   - Keep the reference visible (DSIS was best for 3D, p. 8).
   - About 30 trials + 3 traps per session (top rung, bottom rung, one repeat).
   - 5 training trials that show the anchors.
   - Vote locked until playback ends (p. 9).
8. **Rater rejection.** Reject any rater who fails a trap, and also apply the BT.500 2-SD/5% rule. Expect about 6% rejected (p. 10).
9. **Rater count.** Plan about 45 judgments per stimulus to reach CI <0.3 on a 5-point scale. For BT, size per-pair counts from a pilot CI curve (p. 9).
10. **Render rig** (shared by the judge and humans).
    - 360° turntable or 4–8 even views, neutral grey, one top-right key light, no shadows, normalized size, mipmaps, frames ≥650 px (p. 8).
    - Freeze the rig, because scores shift with material and lighting (p. 13).
11. **Optional cheap full-reference check.** Graphics-LPIPS (github MEPP-team/Graphics-LPIPS) with 64/32 patches, background >35% dropped, mean pool. It was trained on Lambertian diffuse only, so refit ω/ω0 on our data before using it for PBR (pp. 11, 13, 17).
12. **No raw cross-asset comparison.** Never compare raw SSIM/PSNR/LPIPS across different assets (cross-model PLCC ≤0.59, p. 12). Use them only to order rungs within one asset.
13. **Reporting.** Report PLCC after a logistic fit, SROCC, and Krasula AUC_BW/AUC_DS (p. 12). AUC_BW maps directly to pairwise-judge accuracy.
14. **Asset complexity logging.** Log SI_Geo and SI_Col (std of Sobel on shading-only and texture-only renders). Busy content masks error, so ladder sensitivity varies by asset (pp. 5, 16).

## Cited papers worth reading
- LPIPS (Zhang et al. 2018), arXiv:1801.03924. The ID is not printed in the paper.
- Nehmé et al.:
  - Subjective methods for 3D in VR, TAP 2020. This is why they used DSIS.
  - Crowdsourcing 3D QA, MMSP 2021.
  - CMDM, TVCG 2021.
- Mantiuk et al. 2012, four subjective methods compared, including pairwise vs rating. CGF.
- Krasula et al. 2016, the AUC evaluation method. QoMEX.
- Vanhoey et al. 2017, light-material interaction in 3D quality. TAP.
- Maggiordomo et al. 2020, Real-World Textured Things, arXiv:2004.14753.
- Liu et al. 2021, LS-PCQA, arXiv:2012.11895.
- Ghadiyaram & Bovik 2016, golden units. TIP.

