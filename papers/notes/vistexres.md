---
slug: vistexres
title: "Selecting texture resolution using a task-specific visibility metric"
authors: K. Wolski, D. Giunchi, S. Kinuwaki, P. Didyk, K. Myszkowski, A. Steed, R. K. Mantiuk (MPI Informatik, University College London, Università della Svizzera italiana, University of Cambridge)
venue_year: Pacific Graphics 2019 / Computer Graphics Forum Vol. 38 (2019), No. 7 (PDF footer reads "submitted to Pacific Graphics (2019)")
pages: 12
tags: [perception, psychophysics, visibility-metric, texture-resolution, albedo, normal-map, 4afc, quest, method-of-adjustment, cnn-metric, pooling, game-engine, unreal-engine, memory-budget]
one_line: Measures, with a MoA + 4AFC/QUEST experiment, the lowest albedo/normal-map resolution at which degradation stays invisible in rendered UE4 scenes, then uses those sparse thresholds to retune a CNN visibility metric (CNN-GP) that picks per-asset texture resolutions with a "<20% of observers notice" criterion.
---

# Selecting texture resolution using a task-specific visibility metric

> **TL;DR:** Wolski et al. render 33 Unreal Marketplace models with albedo and normal maps reduced from 1024² down to 24² (20 px steps, 5 reduction scenarios, 6,477 images) and measure per-scene detection thresholds with 10 observers per scene using method-of-adjustment followed by a 4AFC QUEST staircase (pp. 3–5). Thresholds are modelled as a cross-population normal CDF (Eq. 1) and the target is the resolution at which only 20% of observers notice an artifact (p. 6). Off-the-shelf visibility metrics pooled with the max value are far too conservative; pooling the per-pixel map at the 93rd percentile (CNN-GP, Butteraugli) or 94th (HDR-VDP-2) fits much better (p. 6). Metric maps are then bias-adjusted to the measured thresholds to synthesise ~3,000 per-pixel-labelled training pairs, and CNN-GP retuned on them cuts the threshold error from MAE 184 to 115 px (pp. 7–8). Applied to new assets, normal maps can generally drop further than albedo maps (e.g. Plant albedo 512 / normal 128), but an asset with low texel density (King) cannot be reduced at all (pp. 9–10).

## Key facts
- **Task:** predict the minimum albedo and normal-map resolution that introduces no visible artifact in a rendered game scene (p. 2).
- **Stimuli:** 33 complex 3D models from Unreal Marketplace in stock UE4 environments, 1–2 camera positions each, 5 light types (directional, point, spot, skylight, precomputed light probe) (pp. 3–4).
- **Degradation ladder:** 1024×1024 down to 24×24 in 20-pixel steps, Lanczos downscaling; 5 scenarios; 127 scenes × 51 resolution combinations = 6,477 images (p. 4).
- **Rendering conditions:** uncompressed RGB textures; maximum resolution chosen "so that mipmap level 0 is used for the most of the rendered pixels"; mipmapping then disabled (p. 4).
- **Psychophysics:** MoA phase (initial estimate) + 4AFC modified QUEST (refinement), 25–30 4AFC trials per observer per scene, 10 s presentation limit, 0.5 s blank between switches in MoA (pp. 4–5).
- **Observers:** threshold for each scene measured by 10 participants aged 21–27, naive, normal/corrected vision; 9 sessions of < 1 hour (p. 5).
- **Display:** 24″ Eizo CH246-4K, 3840×2160, at 96 cm = 120 px/deg; images enlarged 2× with nearest neighbour (so ≈60 rendered px/deg); 120 cd/m² peak, 0.17 cd/m² black, sRGB calibrated, darkened room (p. 5).
- **Threshold definition:** per-observer 75% point of a psychometric fit to QUEST trials; outliers > 2 SD from the mean removed; population modelled as normal with µ, σ = mean and SD of per-observer thresholds (Eq. 1, p. 5).
- **Application criterion:** "the texture resolution for which less than 20% of observers are going to notice any artifacts" (p. 6); asset-level criterion example: at most 10% of sampled views with P_det > 0.2 (p. 9).
- **Best pooling:** 93rd percentile (CNN-GP, Butteraugli), 94th percentile (HDR-VDP-2); a trained NN pooling did not beat these (p. 6).
- **Retuning result:** CNN-GP threshold prediction MAE 184 → 115 (p. 8); visibility-map Pearson r 0.706 → 0.792 vs manual marking maps (Table 1, p. 9).
- **Memory outcome (Table 2, p. 10):** e.g. DemonDoor 8 MB → 0.3 MB (albedo 256, normal 128); King stays at 8 MB.
- **Data:** Experiment 1 dataset DOI 10.17863/CAM.43380 (p. 3); LocVis dataset DOI 10.17863/CAM.21484 (p. 2).

## Problem & motivation
- Texture quality and resolution dominate the appearance of real-time scenes while texture size drives memory, load time and bandwidth; games such as Final Fantasy XV (170 GB) and Gears of War 4 (250 GB) are cited as examples (p. 1).
- Choosing a resolution is hard because "the visibility of artifacts in one texture (e.g., albedo texture) is affected by the information in other textures (e.g., normal texture), mesh geometry, illumination, and viewing direction" (p. 1), and target platforms differ in display size, resolution, brightness and budgets (pp. 1–2).
- Existing general-purpose visibility metrics (VMs) assume the observer has unlimited time to inspect every region, which is "too conservative for our target application of a video game" (p. 3).
- Retraining a VM from scratch requires per-pixel marking experiments, which are impractical at the scale of many objects, textures and views, and it is unclear how to design a marking experiment for limited viewing time (p. 3).
- Image quality metrics (PSNR, CIELAB, SSIM, MS-SSIM) give a single supra-threshold magnitude score trained on MOS; visibility metrics predict per-pixel detection probability and are "precise for near-threshold distortions", so VMs are the better choice here (p. 2).

## Core contributions
1. A threshold dataset (Experiment 1) of the smallest invisible albedo/normal texture resolution for 127 rendered scenes, collected with an efficient MoA + 4AFC QUEST protocol (pp. 3–5).
2. A pooling analysis showing that percentile pooling (P93/P94) of per-pixel visibility maps relates far better to limited-time detection than max pooling (p. 6).
3. A retuning procedure: adjust existing metrics' perceptual contrast maps C by a per-series linear transform (bias search) so pooled predictions match measured thresholds, generating ~3,000 dense labelled pairs, then fine-tune CNN-GP on them (pp. 7–8, Fig. 1).
4. A demonstration of per-asset texture-size optimisation from albedo×normal probability matrices, with memory savings (pp. 9–10).

## Method

### Experiment 1: detection thresholds (pp. 3–5)
- **Models:** 33 Unreal Marketplace assets: characters, creatures, buildings, objects with detailed geometry, high-res textures, complex materials (p. 3).
- **Target outline:** objects outlined with a red stroke "to prevent them from blending with the background" (p. 4).
- **Five downscaling scenarios** (p. 4):
  1. albedo only;
  2. normal only;
  3. both by the same amount;
  4. normal twice as much as albedo;
  5. albedo twice as much as normal.
- **Steps:** start 1024×1024, decrease in 20-pixel steps to 24×24, Lanczos filter (p. 4). (1024 − 24)/20 + 1 = 51 levels, matching the "51 combinations" stated.
- **Mipmaps:** the authors note that mip level alone could decide resolution ("if the rendered image refers at most to the mipmap level 1 ... the resolution could be reduced by half"), so they chose maximum resolution such that mip 0 is used for most rendered pixels, then disabled mipmapping because UE4 does not mipmap non-power-of-two textures (p. 4).
- **Procedure** (pp. 4–5):
  - *MoA phase:* reference left, distorted right (Fig. 3); observer adjusts resolution with up/down keys until the difference is "barely visible"; a 0.5 s background-coloured blank between resolution switches prevents using temporal change to locate artifacts.
  - *4AFC phase:* modified QUEST [WP83], initialised with the MoA estimate; four images, one distorted, position randomised; task "choose the image that was different from the others" (Fig. 4).
  - 4AFC chosen because "it needs fewer trials to converge than 2AFC because of the lower guess rate, while it gives similar results" [VRH*18] (p. 4).
  - QUEST trials for different scenes interleaved so the observer cannot learn artifact locations (p. 4).
  - 25–30 4AFC trials per observer per scene; each trial limited to 10 s "to ensure that the data reflects a more realistic scenario of viewing rendered models in a game environment" (p. 5).

### Cross-population psychometric function (p. 5)
- Fit a psychometric function per observer to QUEST responses; take the 75%-probability threshold.
- Remove per-observer thresholds more than 2 SD from the mean.
- Model detection probability across the population at resolution r (Eq. 1):
  $P_{det}(r) = 1 - \Theta(r;\mu,\sigma) = 1 - \tfrac{1}{2}\left[1 + \mathrm{erf}\left(\tfrac{r-\mu}{\sigma\sqrt{2}}\right)\right]$
  with µ, σ the mean and SD of per-observer thresholds (Fig. 5).

### Experiment 2: local visibility maps (pp. 5–6)
- Validation only. Same protocol as [WGY*18]: distorted and reference side by side, observers paint all visible artifacts with an adjustable brush; maps averaged across observers.
- 32 of the 6,477 images; 10 participants from the same demographic, mostly different people from Experiment 1; identical display conditions.

### Pooling for a task-specific threshold (p. 6)
- Goal: P_det < 0.2. Max pooling assumes every observer finds the most visible distortion, which holds for scrutinising marking but not for limited-time detection; max is also highly sensitive to prediction error (p. 6).
- Fig. 6: Experiment-1 thresholds vs Experiment-2 map pooling: max value R = 0.64805; 95th percentile R = 0.6997.
- Tested on CNN-GP, HDR-VDP-2, Butteraugli: ten percentiles (90th–99th) and a trainable pooling CNN (4 conv layers 16@5×5, 64@3×3, 128@3×3, 256@3×3 with max-pooling, then FC 128, 32, 1; Fig. 7), 5-fold CV with 80:20 split.
- Evaluation: run the metric at every resolution, pool, fit Eq. 1, read the resolution at P = 0.2, compute MAE vs the Experiment-1 threshold.
- Best: 93rd percentile for CNN-GP and Butteraugli, 94th for HDR-VDP-2; NN pooling could not beat them (p. 6).

### Metric retuning (pp. 6–8)
- Metrics output a perceptually normalised contrast difference C, mapped to probability by ψ (Eq. 2: $\tilde P_{det}(x,y) = \psi(C(x,y))$).
  - CNN-GP: $\psi_{CNN}(c) = 1/(1+e^{-c})$ (Eq. 3).
  - HDR-VDP-2, Butteraugli: $\psi(c) = 1 - e^{\ln(0.5)c^\beta}$, β typically 3.5 (Eq. 4).
- Because ψ saturates, they adjust C rather than probabilities: for each scene's resolution series, a linear transform of C (exhaustive search over bias values) such that ψ + P93 pooling gives the threshold closest (MSE) to Experiment 1 (p. 7, Fig. 10).
- Three retuning datasets (from CNN-GP, HDR-VDP-2, Butteraugli maps); images whose adjusted pooled value differs from experiment by > 0.05 are dropped, leaving "approximately 3,000 image pairs and per-pixel visibility maps" (p. 8).
- **Loss** (Eqs. 5–6, p. 8): $L = \sum_{(x,y)\in\Theta} (g(p_{label}) - g(p_{pred}))^2$, $g(v) = \ln\frac{v+\varepsilon}{1-v+\varepsilon}$ (penalises differences near 0/1). KL-divergence "resulted in poor predictions"; the original probabilistic marking loss of [WGY*18] was unsuitable.
- **Training** (p. 8): 5-fold CV, each object/texture in one fold; initialised from CNN-GP weights; 50,000 iterations; whole network retrained (final-layers-only gave similar results); 48×48 non-overlapping patches, batch 128, Adam lr 0.00001, dropout 0.5; TensorFlow 1.7.0, Python 3.6.
- **Cost:** offline; ~3.5 s per 800×600 image on GTX 1070 + Xeon E5-1650 (p. 8).

## Experiments & results

### Threshold prediction error (Figs. 9 and 11, pp. 7–9)
Error = signed texture-resolution difference in pixels at P = 0.2 vs the observer data.

**Fig. 9 pooling comparison (legend values, p. 7):**

| Metric + pooling | MAE |
|---|---|
| CNN-GP-NN (trained pooling) | 266.3707 |
| CNN-GP-P93 | 184.4173 |
| CNN-GP-Max | 1188.4121 |
| Butteraugli-P93 | 178.6836 |
| Butteraugli-Max | 677.9927 |
| HDR-VDP-P94 | 168.4362 |
| HDR-VDP-Max | 444.1881 |

**Fig. 11 (p. 9):**

| Panel | Metric | MAE |
|---|---|---|
| Top (retuned) | CNN-T-Butteraugli-P93 | 166.1 |
| Top | CNN-T-CNN-GP-P93 | 115.2 |
| Top | CNN-T-HDR-VDP-P94 | 153.0 |
| Middle (pooling only) | Butteraugli-P93 | 178.7 |
| Middle | CNN-GP-P93 | 184.4 |
| Middle | VDP-P94 | 170.0 |
| Bottom (general purpose) | CNN-GP | 1188.4 |
| Bottom | SSIM-T-CNN-GP-P93 (retuned SSIM) | 465.1 |
| Bottom | T-SSIM | 2875.7 |

- Retuned Butteraugli/HDR-VDP datasets are "skewed towards predicting lower resolution" (p. 8).
- Existing CNN-GP and T-SSIM "predict the threshold for higher than required texture resolution" (Fig. 11 caption, p. 9).
- Results for other thresholds than 0.2 are said to be in the supplementary material (p. 8), which is not part of this PDF.

**Table 1: visibility maps vs 32 manually marked maps (p. 9)**

| Image Metric | r | ρ | RMSE | Loss |
|---|---|---|---|---|
| CNN-GP | 0.706 | 0.789 | 0.214 | 0.311 |
| CNN-T-CNN-GP-P93 | 0.792 | 0.832 | 0.179 | 0.272 |
| CNN-T-Butteraugli-P93 | 0.663 | 0.769 | 0.2 | 0.285 |
| CNN-T-HDR-VDP-P94 | 0.715 | 0.791 | 0.167 | 0.248 |

### Texture size optimisation (pp. 9–10)
- New models (TreasureBox, Plant, DemonDoor, AngelStatue, plus King), original albedo and normal 1024×1024; 8 sampled view/illumination directions each (5 shown); every power-of-two albedo×normal combination rendered and scored by CNN-T-CNN-GP-P93 (p. 9).
- Example criterion: at most 10% of sampled views with P_det > 0.2 (p. 9).

**Table 2 (p. 10)**

| Scene | Albedo before | Albedo after | Normal before | Normal after | Memory before [MB] | Memory after [MB] |
|---|---|---|---|---|---|---|
| TreasureBox | 1024 | 512 | 1024 | 512 | 8 | 2 |
| Plant | 1024 | 512 | 1024 | 128 | 8 | 1.1 |
| DeamonDoor | 1024 | 256 | 1024 | 128 | 8 | 0.3 |
| AngelStatue | 1024 | 512 | 1024 | 512 | 8 | 2 |
| King | 1024 | 1024 | 1024 | 1024 | 8 | 8 |

(The memory column is consistent with 4 bytes per texel, uncompressed: 2 × 1024² × 4 B = 8 MB.)

**Fig. 13 (p. 12): P_det for albedo (columns) × normal (rows) resolution, 5 views per model.** The 1024/1024 cell is the reference (blank).

*Plant*

| View | N\A | 1024 | 512 | 256 | 128 | 64 |
|---|---|---|---|---|---|---|
| 1 | 1024 | – | 0.03 | 0.39 | 0.94 | 1 |
| | 512 | 0 | 0.04 | 0.44 | 0.95 | 1 |
| | 256 | 0 | 0.06 | 0.49 | 0.96 | 1 |
| | 128 | 0.02 | 0.13 | 0.58 | 0.96 | 1 |
| | 64 | 0.06 | 0.25 | 0.69 | 0.97 | 1 |
| 2 | 1024 | – | 0.04 | 0.4 | 0.93 | 0.99 |
| | 512 | 0 | 0.04 | 0.44 | 0.94 | 0.99 |
| | 256 | 0 | 0.06 | 0.51 | 0.95 | 1 |
| | 128 | 0.02 | 0.12 | 0.62 | 0.96 | 1 |
| | 64 | 0.05 | 0.2 | 0.71 | 0.97 | 1 |
| 3 | 1024 | – | 0.01 | 0.08 | 0.41 | 0.8 |
| | 512 | 0 | 0.02 | 0.09 | 0.43 | 0.81 |
| | 256 | 0 | 0.02 | 0.1 | 0.44 | 0.82 |
| | 128 | 0.01 | 0.04 | 0.14 | 0.49 | 0.83 |
| | 64 | 0.04 | 0.09 | 0.24 | 0.58 | 0.86 |
| 4 | 1024 | – | 0.05 | 0.68 | 0.99 | 1 |
| | 512 | 0 | 0.06 | 0.71 | 1 | 1 |
| | 256 | 0.01 | 0.08 | 0.75 | 1 | 1 |
| | 128 | 0.03 | 0.16 | 0.82 | 1 | 1 |
| | 64 | 0.07 | 0.29 | 0.89 | 1 | 1 |
| 5 | 1024 | – | 0.02 | 0.34 | 0.87 | 0.98 |
| | 512 | 0 | 0.03 | 0.36 | 0.87 | 0.98 |
| | 256 | 0 | 0.03 | 0.38 | 0.88 | 0.99 |
| | 128 | 0 | 0.03 | 0.4 | 0.89 | 0.99 |
| | 64 | 0 | 0.03 | 0.41 | 0.89 | 0.99 |

*TreasureBox*

| View | N\A | 1024 | 512 | 256 | 128 | 64 |
|---|---|---|---|---|---|---|
| 1 | 1024 | – | 0.08 | 0.64 | 0.98 | 1 |
| | 512 | 0.01 | 0.11 | 0.69 | 0.98 | 1 |
| | 256 | 0.04 | 0.21 | 0.78 | 0.99 | 1 |
| | 128 | 0.44 | 0.64 | 0.92 | 1 | 1 |
| | 64 | 0.92 | 0.96 | 0.99 | 1 | 1 |
| 2 | 1024 | – | 0.05 | 0.76 | 0.99 | 1 |
| | 512 | 0.01 | 0.07 | 0.8 | 0.99 | 1 |
| | 256 | 0.09 | 0.28 | 0.87 | 0.99 | 1 |
| | 128 | 0.72 | 0.83 | 0.97 | 1 | 1 |
| | 64 | 0.95 | 0.97 | 1 | 1 | 1 |
| 3 | 1024 | – | 0.04 | 0.39 | 0.88 | 0.96 |
| | 512 | 0 | 0.07 | 0.45 | 0.89 | 0.96 |
| | 256 | 0.04 | 0.18 | 0.62 | 0.92 | 0.97 |
| | 128 | 0.49 | 0.59 | 0.81 | 0.96 | 0.98 |
| | 64 | 0.83 | 0.86 | 0.92 | 0.98 | 0.99 |
| 4 | 1024 | – | 0.1 | 0.7 | 0.99 | 1 |
| | 512 | 0.02 | 0.15 | 0.75 | 0.99 | 1 |
| | 256 | 0.19 | 0.42 | 0.85 | 0.99 | 1 |
| | 128 | 0.91 | 0.95 | 0.99 | 1 | 1 |
| | 64 | 0.99 | 1 | 1 | 1 | 1 |
| 5 | 1024 | – | 0.11 | 0.78 | 0.99 | 1 |
| | 512 | 0.01 | 0.15 | 0.8 | 0.99 | 1 |
| | 256 | 0.15 | 0.41 | 0.89 | 0.99 | 1 |
| | 128 | 0.81 | 0.9 | 0.98 | 1 | 1 |
| | 64 | 0.98 | 0.99 | 1 | 1 | 1 |

*King*

| View | N\A | 1024 | 512 | 256 | 128 | 64 |
|---|---|---|---|---|---|---|
| 1 | 1024 | – | 0.84 | 1 | 1 | 1 |
| | 512 | 0.07 | 0.87 | 1 | 1 | 1 |
| | 256 | 0.58 | 0.95 | 1 | 1 | 1 |
| | 128 | 0.91 | 0.99 | 1 | 1 | 1 |
| | 64 | 0.98 | 1 | 1 | 1 | 1 |
| 2 | 1024 | – | 0.82 | 1 | 1 | 1 |
| | 512 | 0.17 | 0.88 | 1 | 1 | 1 |
| | 256 | 0.83 | 0.97 | 1 | 1 | 1 |
| | 128 | 0.96 | 0.99 | 1 | 1 | 1 |
| | 64 | 0.99 | 1 | 1 | 1 | 1 |
| 3 | 1024 | – | 0.96 | 1 | 1 | 1 |
| | 512 | 0.18 | 0.98 | 1 | 1 | 1 |
| | 256 | 0.8 | 1 | 1 | 1 | 1 |
| | 128 | 0.95 | 1 | 1 | 1 | 1 |
| | 64 | 0.99 | 1 | 1 | 1 | 1 |
| 4 | 1024 | – | 0.96 | 1 | 1 | 1 |
| | 512 | 0.18 | 0.98 | 1 | 1 | 1 |
| | 256 | 0.8 | 1 | 1 | 1 | 1 |
| | 128 | 0.95 | 1 | 1 | 1 | 1 |
| | 64 | 0.99 | 1 | 1 | 1 | 1 |
| 5 (dark) | 1024 | – | 0.13 | 0.66 | 0.95 | 1 |
| | 512 | 0.01 | 0.15 | 0.67 | 0.96 | 1 |
| | 256 | 0.02 | 0.2 | 0.69 | 0.96 | 1 |
| | 128 | 0.07 | 0.33 | 0.75 | 0.96 | 1 |
| | 64 | 0.18 | 0.47 | 0.79 | 0.96 | 1 |

(Values from the PDF text layer; columns in Fig. 13 are TreasureBox, Plant, King left to right.)

- **Observations stated by the authors** (p. 10):
  - "a general trend where normal maps can be reduced to lower resolutions than albedo maps."
  - Interaction: for Plant, lower albedo gives strong visibility "with a relatively weak impact of the normal texture resolution"; for TreasureBox both matter and only moderate reduction is possible.
  - King: spikes and horns enlarge the surface, so "the texel density is lower and texture resolution can not be reduced without introducing visible artifacts."
- **Qualitative failure modes at sub-optimal resolution** (pp. 9–10, Fig. 12): Plant leaf veins blur; TreasureBox lid emblem darkens (albedo downsampling); AngelStatue high-frequency stone pattern lost; DemonDoor cracks and scratches on horns disappear.
- Fig. 12 viewing note: at 60 cm, images should span 9 cm and insets 3 cm (p. 11).

## Limitations
- Learning-based, restricted to examples close to the training data; only albedo and normal maps, not specular, transparency, anisotropy or other maps (p. 10).
- Unlike white-box metrics such as HDR-VDP, the metric "does not account for the display parameters (peak brightness, contrast) and viewing distance" (p. 10).
- No texture compression (uncompressed RGB) and mipmapping disabled during the experiment (p. 4), so block-compression and mip-filtering artifacts are not measured.
- Observers are 21–27-year-old CS students/researchers, 10 per scene (p. 5).
- Static images with a 10 s limit approximate, but are not, in-game viewing; no motion (p. 5).
- Source inconsistencies: MAE is called "maximum-absolute-error" (p. 8; Fig. 9 caption "maximum absolute error") but "mean-absolute-error" in the Fig. 11 caption (p. 9); VDP-P94 MAE is 168.4362 in Fig. 9 and 170.0 in Fig. 11; several MAEs exceed the 1000 px resolution range (CNN-GP-Max 1188.4, T-SSIM 2875.7), unexplained beyond "both horizontal and vertical"; Table 2 says it reports "the scenes shown in Figure 13" but Fig. 13 shows only TreasureBox, Plant and King; "DemonDoor" vs "DeamonDoor"; the reference "[?]" for Adam (p. 8); supplementary material (8 views, other thresholds, mip discussion) is not in the PDF.

## Key terms
| Term | Definition |
|---|---|
| Visibility metric (VM) | Predicts per-pixel probability that a distortion is perceptible (VDP, HDR-VDP-2, Butteraugli, CNN-GP) (p. 2). |
| Image quality metric (IQM) | Single score of distortion magnitude, trained on MOS (PSNR, SSIM, MS-SSIM) (p. 2). |
| CNN-GP | CNN visibility metric of [WGY*18] trained on the LocVis dataset (p. 2). |
| CNN-T-X-Pnn | CNN-GP retuned on a dataset generated from metric X with nn-th percentile pooling (p. 8). |
| MoA | Method of adjustment: observer moves resolution until the difference is barely visible (p. 4). |
| 4AFC / QUEST | Four-alternative forced choice, odd-one-out; QUEST is a Bayesian adaptive staircase [WP83] (p. 4). |
| 75% threshold | Per-observer resolution at which the 4AFC psychometric fit reaches 75% correct (p. 5). |
| Cross-population psychometric function | Negated normal CDF of per-observer thresholds: fraction of the population detecting at resolution r (Eq. 1). |
| P_det = 0.2 criterion | Target resolution where ≤ 20% of observers notice an artifact (p. 6). |
| Percentile pooling | Collapse a per-pixel map to one probability by its 93rd/94th percentile instead of its max (p. 6). |
| Metric retuning | Bias-adjust a metric's contrast map to measured thresholds, then fine-tune CNN-GP on the adjusted maps (pp. 7–8). |
| LocVis | Dataset of locally marked distortion maps from [WGY*18] (p. 2). |

## Relations to other work
- **[WGY*18] Wolski et al. 2018, local visible differences:** source of CNN-GP and LocVis; its marking protocol is Experiment 2 and its T-SSIM baseline (pp. 2, 6, 8).
- **[LLPP18] Lavoué et al. 2018:** 2AFC thresholds for compressed diffuse/normal textures on 128×128 planar patches with 5 compression levels; existing metrics weak, especially for normal maps; SSIM correlation 0.59 on lit geometry vs 0.47 on 2D textures (p. 3). This paper adopts a similar rigorous threshold procedure (4AFC) on full renders.
- **[GO15] Griffin & Olano 2015:** evaluate compression in-scene from stochastic viewpoints; ΔE94/SSIM vary with viewpoint and content; GPU compression "too conservative" (p. 3). This paper follows their use of rendered images.
- **[GVC*16] Guo et al. 2016:** 2AFC with slow animation; metric combining curvature and MS-SSIM (p. 2).
- **[LO11] Larkin & O'Sullivan 2011:** silhouette simplification dominates mesh-LOD artifacts (p. 3).
- **Masking literature:** [FSPG97] Ferwerda et al., [WPG02] Walter et al. (JPEG quantisation-based texture masking), [MG10], [WLC*03] CSF-guided simplification, [PCB05] MOS model (p. 2).
- **[VRH*18]:** justifies 4AFC over 2AFC (p. 4). **[ČHM*12]:** general VMs unreliable for rendering artifacts unless retrained (p. 2).

## Practical takeaways for builders
- **Measure in rendered images, not texture space.** Visibility depends on lighting, view, geometry and the other maps; evaluate the lit render against a full-resolution reference (pp. 1, 3).
- **Albedo is the binding constraint; normal maps tolerate more reduction** (p. 10; Table 2: normal after ≤ albedo after in every row).
  - In Fig. 13, halving albedo from a mip-0-dominated 1024 keeps P_det ≤ 0.11 in TreasureBox and Plant views, while quartering it gives 0.08–0.78 (p. 12).
  - Exceptions: TreasureBox normal at 128 gives P_det 0.44–0.91 even with full albedo, so normal detail that carries surface structure cannot be dropped blindly (p. 12).
- **Texel density is the real variable.** The same 1024 map is irreducible on King because its surface area is larger (p. 10). Budget by texels per screen pixel, not by map size.
- **Lighting masks texture loss:** King's dark view 5 tolerates far more reduction than its lit views (Fig. 13).
- **Pool difference maps at a high percentile (~P93), not max,** when the question is "will a player notice", and fit a psychometric curve across the ladder before reading off a threshold (p. 6).
- **Use a population criterion:** choose the cheapest configuration where ≤ 20% of observers detect, and require it across most sampled views (≤ 10% of views above 0.2) (pp. 6, 9).
- **Efficient threshold protocol:** MoA to seed, then 4AFC QUEST with interleaved scenes, 25–30 trials, 10 s limit, blank between swaps (pp. 4–5).
- **Cheap calibration of an off-the-shelf metric:** a per-scene bias on the metric's contrast map, fitted to a handful of measured thresholds, already fixes much of its over-conservatism (pp. 7–8).

## Notable quotes
- "the visibility of artifacts in one texture (e.g., albedo texture) is affected by the information in other textures (e.g., normal texture), mesh geometry, illumination, and viewing direction." (p. 1)
- "this assumption is too conservative for our target application of a video game, in which a player immersed in a virtual environment is less likely to spot every small difference." (p. 3)
- "We used 4AFC as it needs fewer trials to converge than 2AFC because of the lower guess rate, while it gives similar results" (p. 4)
- "Our goal is to determine the texture resolution for which less than 20% of observers are going to notice any artifacts." (p. 6)
- "The results in Figure 13 demonstrate a general trend where normal maps can be reduced to lower resolutions than albedo maps." (p. 10)
- "the texel density is lower and texture resolution can not be reduced without introducing visible artifacts." (p. 10)

## Source map
| Section | PDF pages |
|---|---|
| Abstract, 1 Introduction | 1–2 |
| 2 Related work (VMs vs IQMs, LoD, compression masking) | 2–3 |
| 3 Proposed approach | 3 |
| 4 Experiment 1 (stimuli, procedure, viewing, observers) | 3–5 |
| 4.1 Cross-population psychometric function (Eq. 1, Fig. 5) | 5 |
| 5 Experiment 2 (marking) | 5–6 |
| 6 Pooling (Figs. 6–9) | 6–7 |
| 7 Metric retuning (Eqs. 2–6, Fig. 10) | 6–8 |
| 8 Results (Fig. 11, Table 1) | 8–9 |
| 9 Texture size optimisation (Table 2, Figs. 12–13) | 9–12 |
| 10 Limitations, 11 Conclusions | 10 |
| References | 10–12 |
