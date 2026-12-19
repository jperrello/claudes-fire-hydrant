---
slug: textured-mesh-qa
title: "Textured Mesh Quality Assessment: Large-Scale Dataset and Deep Learning-based Quality Metric"
authors: Yana Nehmé, Johanna Delanoy, Florent Dupont, Jean-Philippe Farrugia, Patrick Le Callet, Guillaume Lavoué (Univ Lyon / LIRIS, Nantes Université / LS2N)
venue_year: arXiv preprint (arXiv:2202.02397v3, cs.GR), 8 May 2023 (ACM-style "0:N" page headers; final venue not printed in the PDF)
pages: 20
tags: [quality-assessment, perceptual-metric, textured-mesh, compression, crowdsourcing, dsis, mos, lpips, dataset, subjective-study, degradation-ladder]
one_line: A 343,750-stimulus dataset of textured meshes degraded by 5 combined compression distortions (LoD simplification, position and UV quantization, texture downsampling, JPEG), 3,000 of them rated by 4,513 crowdworkers in a DSIS study, plus Graphics-LPIPS, a patch-based LPIPS retrained on MOS that beats classical image metrics by a wide margin.
---

# Textured Mesh Quality Assessment: Large-Scale Dataset and Deep Learning-based Quality Metric

> **TL;DR:** The authors take 55 CC-licensed Sketchfab textured meshes and degrade each with every combination of 5 compression distortions (10 LoD levels × 5 position-quantization × 5 UV-quantization × 5 texture sizes × 5 JPEG qualities = 6,250 versions per model, 343,750 total) (pp. 6–7). They pick a "challenging" subset of 3,000 stimuli by sampling the plane of two disagreeing pseudo-MOS predictors (HDR-VDP2 and LPIPS) (pp. 7–8), and collect 148,929 DSIS ratings from 4,513 Prolific participants (45 per playlist), screened with ITU-R BT.500 plus golden units (pp. 9–10). Graphics-LPIPS (AlexNet features + two learned 1×1 conv layers, 64×64 patches, mean-pooled, MSE to MOS) reaches PLCC 0.85 / SROCC 0.84 vs ≤0.59 for LPIPS, SSIM, HDR-VDP2 and iCID (p. 12, Fig. 10). JPEG at quality ≥50 and textures above 712² barely changed perceived quality under their viewing conditions; geometry quantization is masked by coarse meshes and by rich geometry/texture (pp. 15–17).

## Key facts
- **Dataset:** 55 source models × 6,250 HRCs = 343,750 distorted stimuli (pp. 6–7).
- **Sources:** 55 textured meshes from Sketchfab, Creative Commons licences, cleaned, converted to OBJ with one baked 2048×2048 JPEG diffuse texture; normals, roughness and AO maps ignored (p. 4). Vertex counts range from 4,999 (#46, Food) to 669,346 (#16, Animal) (Table 2, p. 5).
- **Rated subset:** 3,000 stimuli (~0.9% of the dataset) (p. 7).
- **Ratings:** 148,929 quality judgments from 4,513 participants (2,501 male, 2,012 female, 67 countries, aged 18–80), collected in about 5 days on Prolific (p. 9).
- **Protocol:** DSIS, reference and distorted 8 s 360° turntable videos side by side, 5-level impairment scale (pp. 8–10).
- **Design:** 100 playlists × 30 stimuli + 3 golden units; each playlist rated by 45 participants (p. 9).
- **Screening:** 255/4,513 participants rejected (5.6%): 159 by ITU-R BT.500-13, 110 by golden units, 14 overlap (p. 10).
- **Confidence intervals:** "most confidence intervals are below 0.3" (p. 10, Fig. 8).
- **Metric:** Graphics-LPIPS, PLCC 0.85, SROCC 0.84, AUC_DS 0.75, AUC_BW 0.96 averaged over 5 source-disjoint folds (p. 12, Fig. 10).
- **Cross-dataset:** on the vertex-colour mesh dataset of Nehmé et al. 2021b, PLCC 0.89 / SROCC 0.88, tied with CMDM, which was trained on that dataset (Table 3, p. 13).
- **Release:** dataset (individual scores, MOS, pseudo-MOS) and code at https://github.com/MEPP-team/Graphics-LPIPS (pp. 2, 18).

## Problem & motivation
- 3D scenes for XR are huge; HMDs (e.g. Quest 2) and streaming force simplification and compression, which are lossy and hurt Quality of Experience. Measures are needed to "find the right compromise between visual quality and data size/LoD" (p. 1).
- "Public quality assessment metrics and datasets for 3D graphics are lacking, especially for meshes with color and/or texture attributes" (p. 1). Existing datasets have a few hundred stimuli (Table 1, p. 3), too few to train deep metrics (p. 3).
- Geometric measures (Hausdorff, RMS, PSNR) "are only weakly correlated with the human vision" (p. 3).
- Prior work found the double-stimulus method most suitable for 3D graphics (Alexiou & Ebrahimi 2017; Nehmé et al. 2020) (p. 3), and a controlled crowdsourcing DSIS test can match lab accuracy (Nehmé et al. 2021a) (p. 3).

## Core contributions
1. Largest textured-mesh QA dataset: 343,750 stimuli from 55 models characterized for geometric, colour and semantic complexity (p. 2).
2. A stimulus-selection method that yields a challenging, quality-balanced 3,000-stimulus subset, rated in a crowdsourced DSIS study with 4,500+ participants (pp. 2, 7–10).
3. Graphics-LPIPS, an image-based CNN metric for rendered 3D graphics with state-of-the-art results on two datasets (pp. 2, 10–14).
4. A full-dataset analysis (pseudo-MOS) of each distortion, distortion interactions and content masking (pp. 14–17).

## Method

### Content characterization (pp. 4–6)
- Measures are computed on renders from a manually chosen "main viewpoint" per model. Supplemental experiments show this gives "very similar results to max-pooling measures taken from 4 viewpoints around the objects" (p. 5).
- **Spatial Information (Eq. 1):** SI = std_space[Sobel(I)] on the grey-scale image (p. 5).
- **SI_Geo:** SI of a shading-only render, no texture (p. 5).
- **SI_Col:** SI of an unshaded texture-only render, with the silhouette edges removed (p. 5).
- **VAC_score:** Visual Attention Complexity (Abid et al. 2020). Render with shading + texture, compute a Salicon saliency map, then its conditional entropy. Low VAC = focused saliency (e.g. a face or lettering); high VAC = diffuse (p. 6).
- All measures normalized to [0,1]; the 55 models spread over the SI_Geo/SI_Col plane (Fig. 3, p. 7). "These measures are extremely fast to compute" (p. 6).

### Distortions and levels (pp. 6–7)
All levels were applied identically to every model; "the degradation levels were selected to cover a range of high, medium and low quality distorted meshes" (p. 6).

| Distortion | Tool | Levels | Values |
|---|---|---|---|
| LoD simplification (LoD_simpL) | Quadric edge collapse, geometry + texture aware (Garland & Heckbert 1998, MeshLab) | 10 | L1…L10, uniform face removal: Δ = (NbFaces0 − 2000)/10 per level, L10 ≈ 2,000 faces regardless of source |
| Position quantization (qp) | Draco | 5 | 7, 8, 9, 10, 11 bits |
| UV quantization (qt) | Draco | 5 | 6, 7, 8, 9, 10 bits |
| Texture sub-sampling (TS) | Lanczos resample | 5 | 2048², 1440², 1024², 712², 512² |
| Texture compression (TQ) | JPEG | 5 | quality 90, 75, 50, 25, 10 |

- Full factorial: 10 × 5 × 5 × 5 × 5 = 6,250 HRCs ("Hypothetical Reference Circuits", VQEG 2010) per model (pp. 6–7).
- Each HRC has a byte size: JPEG texture + Draco-encoded connectivity/geometry/UV (p. 7).
- Fig. 4 examples (p. 8), format LoD | qp | qt | TS | TQ (size):
  - "Distortion 1" (barely visible): #18 L3|11|8|2048|90 (1.56 MB); #35 L8|11|9|2048|90 (801.3 KB); #47 L7|10|7|512|90 (188.8 KB).
  - "Distortion 2": #18 L6|7|9|512|10 (65.2 KB); #35 L1|9|7|1440|10 (257.1 KB); #47 L10|8|8|712|75 (113.9 KB).
  - "Distortion 3" (very annoying): #18 L10|11|8|512|90 (150.6 KB); #35 L4|10|6|512|25 (183.4 KB); #47 L2|7|8|1440|75 (517 KB).

### Test stimulus selection (pp. 7–8)
- Goals: all source models, equal distribution of HRCs, equal coverage of the whole quality range "from imperceptible to very annoying", and stimuli that are hard for objective metrics (p. 7).
- Step 1: predict a pseudo-MOS for all 343,750 stimuli with two metrics, HDR-VDP2 and LPIPS, each mapped to MOS by a logistic fit on the vertex-colour dataset of Nehmé et al. 2021b, computed on main-viewpoint snapshots (p. 7).
- Step 2: regularly sample the pseudo-MOS_HDRVDP × pseudo-MOS_LPIPS plane, with HDR-VDP2 as pivot: "we uniformly sampled the area of each quality range". For each sampled point, among the closest stimuli pick the one that balances source models and distortion levels (p. 8; Fig. 5 shows quality-range bins split at pseudo-MOS 2, 3, 4).
- Two metrics were used "to be able to sample stimuli for which the metrics do not agree on their quality ... resulting in a more challenging subset" (p. 8).

### Rendering and viewing (pp. 8–9)
- 360° rotation about the vertical axis, 8 s per turn, so the whole object is seen without manual viewpoint choice (pp. 8–9).
- Neutral room with light grey walls, no shadows, one directional light from the top right; all models about the same size; Lambertian material; mipmapping on (p. 8).
- Videos 650×550, 30 fps, H.264 mp4 at 5 Mbps "to ensure imperceptibility of compression artifacts"; sized so two fit on a 1920×1080 screen (p. 8).

### Crowdsourcing protocol (pp. 9–10)
- Own web platform; Prolific only for recruiting. Checks: minimum 1920×1080, page zoom, full screen held throughout. All videos preloaded behind a progress bar so pairs play in sync (p. 9).
- Pairs in random order per participant. No replay; scoring only after the videos finish; no time limit for voting; videos hidden while voting (p. 9).
- **Playlists:** 3,000 stimuli split into 100 playlists of 30. A source model appears at most twice per playlist; each playlist spans the full range of distortions; all playlists have nearly the same pseudo-MOS distribution (p. 9).
- **Golden units:** 3 per playlist, following Ghadiyaram & Bovik 2016: GU_poor (very poor), GU_high (very high), and one stimulus shown twice (GU_rep1, GU_rep2) (p. 9).
- **Training:** 5 stimuli outside the test set, all from one source model, one per scale level. Each pair plays 8 s, then the rating screen shows for 5 s with the intended score highlighted (p. 9).
- **Duration:** 33 pairs (30 + 3 GU), about 10–12 minutes in total (p. 9).
- **Ratings per stimulus:** 45 participants per playlist. The number came from the CS study of Nehmé et al. 2021a and a pilot of 30 stimuli rated by 60 people, tracking how CIs shrink with participant count (supplemental) (p. 9).
- **Scale (ITU-R BT.500-13):** Imperceptible 5, Perceptible but not annoying 4, Slightly annoying 3, Annoying 2, Very annoying 1 (p. 10).
- **Screening (p. 10):**
  - ITU-R BT.500-13: reject observers with more than 5% of trials outside ±2 SD, when those trials are evenly split (|upper − lower| count difference ≤30%). 159 outliers.
  - Golden units: 110 outliers. 24 rated GU_poor ≥4; 39 rated GU_high ≤2; 32 had |GU_rep1 − GU_rep2| ≥3; 7 rated GU_poor = 3 and GU_high = 3; 8 rated (GU_high = 3 or GU_poor = 3) and |rep1 − rep2| = 2.
  - 14 overlap → 255 rejected (5.6%).
- **MOS:** plain average of the remaining participants' scores per stimulus (p. 10). Raw scores and MOS span the whole range (Fig. 7, p. 10).

### Graphics-LPIPS (pp. 10–11)
- Siamese pre-trained **AlexNet with frozen weights** F. Per layer, channel-normalized features, squared difference (F(x) − F(x0))², then a learned 1×1 conv ω (as in LPIPS) plus an **added** 1×1 conv ω0 "to further calibrate the model to our perceptual data"; spatial average; sum across layers → d(x, x0) (p. 10, Fig. 9).
- Image score (Eq. 2): Q̂_I = (1/N_p) Σ d(x_i^r, x_i), mean over patches. Mean pooling beat L2, L3 and max pooling (supplemental) because distortions on renders are spread fairly evenly (p. 11).
- Loss (Eq. 3): E_I = (Q̂_I − MOS_I)², computed per image, not per patch (p. 11).
- **Training data:** one main-viewpoint snapshot per stimulus at 650×550; 64×64 patches with stride 32; drop patches with >35% background; about 60 patches per stimulus on average, at most 149 (p. 11).
- **Split:** 80/20 by source model (44 train / 11 test models), 5 folds; a representative average fold is used for later tests (p. 11).
- **Training:** 10 epochs (5 at lr 1e-4, then 5 with linear decay). Batch = N_I = 4 images × N_p = 150 patches; patches are repeated up to 150; patches resampled each epoch; all patches used at inference (p. 11).

### Evaluation measures (p. 12)
- PLCC after logistic mapping; SROCC.
- Krasula et al. 2016 classification AUCs, which account for subjective uncertainty: AUC_DS (tell significantly different from similar pairs) and AUC_BW (tell which of a pair is better) (p. 12).

## Experiments & results

### Main comparison, textured-mesh test folds (Fig. 10, p. 12; mean over 5 folds, ~600 stimuli / 11 models per fold)

| Metric | PLCC | SROCC | AUC_DS | AUC_BW |
|---|---|---|---|---|
| **Graphics-LPIPS** | **0.85** | **0.84** | **0.75** | **0.96** |
| LPIPS | 0.58 | 0.58 | 0.61 | 0.82 |
| SSIM | 0.48 | 0.47 | 0.58 | 0.77 |
| HDR-VDP2 | 0.59 | 0.59 | 0.63 | 0.83 |
| iCID | 0.49 | 0.49 | 0.58 | 0.77 |

- Residual tests give p << 0.0001. Graphics-LPIPS also has a smaller SD across folds (p. 12).
- The authors attribute the IQMs' poor scores to the disagreement-based selection and to the mixed distortions and varied models (p. 12).
- Fig. 11 scatter plots show strong per-model clustering for LPIPS, SSIM, HDR-VDP2 and iCID, i.e. those metrics do not rank across source models (p. 12).

### Vertex-colour mesh dataset (Table 3, p. 13)
- 240 stimuli (480 animated stimuli from 5 models, MOS averaged over 2 animations); 4 distortion types × 4 strengths "adjusted manually in order to cover the whole range of visual quality from imperceptible to high levels of impairment"; rated in VR with DSIS (p. 12).

| | Graphics-LPIPS | CMDM_vis* | SSIM* | HDR-VDP2* | iCID* |
|---|---|---|---|---|---|
| PLCC | 0.89 | 0.89 | 0.79 | 0.81 | 0.86 |
| SROCC | 0.88 | 0.87 | 0.8 | 0.83 | 0.87 |

\* reprinted from Nehmé et al. 2021b supplemental (p. 13).

### Lighting and material robustness (pp. 12–13, Figs. 12–13), no retraining
- Moving the light horizontally (−30° to 80°): almost unchanged, slightly better at grazing angles. Vertically toward front light: about 0.01 PLCC drop (p. 13). Fig. 12 axes span roughly 0.835–0.865.
- Dimmed light from the left: PLCC 0.87, SROCC 0.87. Spotlight from the front: PLCC 0.81, SROCC 0.80 (p. 13).
- Glossy (Unity PBR glossiness 0.8, metallic 0): PLCC 0.72, SROCC 0.72. Metallic (glossiness 0.6, metallic 0.8): PLCC 0.74, SROCC 0.73. Expected, since "more specular material can lead to amplifying the visual effects of geometric deformation while minoring the texture ones" (p. 13).

### View-independent version (Table 4, p. 14)
- 4 snapshots from cameras regularly sampled on the bounding box; N_p = 300 patches sampled across all views; IQMs averaged over the 4 views.

| | Graphics-LPIPS | SSIM | HDR-VDP2 | iCID |
|---|---|---|---|---|
| PLCC | 0.84 | 0.69 | 0.68 | 0.68 |
| SROCC | 0.83 | 0.67 | 0.69 | 0.67 |
| AUC_DS | 0.74 | 0.64 | 0.64 | 0.63 |
| AUC_BW | 0.96 | 0.9 | 0.88 | 0.88 |

- Graphics-LPIPS drops slightly vs the main view, implying "perceptual pooling is not uniform: some parts or viewpoints of the objects have a stronger influence" (p. 14). SSIM and iCID improve with multiple views; HDR-VDP stays stable (p. 14).

### Full-dataset analysis with pseudo-MOS (pp. 14–17)
- 5-way ANOVA (LoD × qp × qt × TQ × TS): all five distortions significant, p << 0.0001 (p. 14).
- **qp, qt:** too few bits "can seriously degrade model quality" (p. 14, Fig. 14).
- **LoD:** pooled over everything, L7–L9 score slightly better than L1–L3, which is counter-intuitive. With qp = 11 and qt = 10 fixed, MOS falls monotonically with simplification (p. 14, Fig. 15). L10 (~2,000 faces) is "very degrading (regardless of the qp and qt values), especially for dense models" (p. 14).
- **TQ:** "for TQ ≥ 50, the increase of the texture quality does not seem to affect the overall perceived quality" (p. 15, Fig. 16a).
- **TS:** above 712×712 there is no overall influence (the videos were about 650 px), but non-uniform UV mapping can still expose it (p. 15, Fig. 16b).
- **LoD × qp interaction:** at qp ∈ {7, 8, 9}, MOS rises with simplification because quantization noise is higher-frequency and more visible on dense meshes. Example: model #3 at L1|7|10|2048|90 pseudo-MOS 1, vs L9|7|10|2048|90 pseudo-MOS 2.4 (pp. 15–16, Figs. 17–18).
- **TQ × TS interaction:** at TQ = 10, MOS rises with texture size, because JPEG blocks are larger on screen for small textures. For TQ ≥ 50, MOS is nearly flat across sizes. JPEG artifacts are "significantly less visible than for a natural 2D image" because of masking by mapping, shading and rasterization (p. 16, Fig. 19).
- **Content masking of qp** (subset qp ∈ {7, 8, 9}, other distortions at their best levels): complex geometry (SI_Geo4–5) and rich texture (SI_Col4–5) both score higher than simple ones. "both geometry and color mask the geometric degradations" (p. 16, Fig. 20).
- **Content and qt:** near-uniform textures (SI_Col1–2) are less sensitive to UV quantization than detail-rich ones; the effect also depends on the number of texture seams (fragmented or poorly packed atlases show more artifacts) (p. 17, Fig. 21).

## Limitations
- One diffuse texture on a Lambertian material. No metalness, roughness, normal or bump maps (p. 17).
- Mean pooling over patches is assumed; "Complex attention mechanisms must be at work" (p. 17). The view-independent version uses 4 fixed views, not learned view selection (p. 17).
- Not compared with mesh/point-cloud-specific or no-reference metrics (p. 17).
- Only 55 source models. Suggested extension: about 300 sources with fewer distortions each (p. 17).
- Conclusions about texture compression are tied to their viewing conditions (~650 px video) (pp. 15–16).
- Material change drops PLCC to 0.72–0.74. The metric is not meant to be material-invariant (p. 13).

## Key terms
| Term | Definition |
|---|---|
| DSIS | Double Stimulus Impairment Scale: reference and impaired shown together, impairment rated on 5 levels (p. 8). |
| MOS | Mean Opinion Score, the plain mean of screened ratings (p. 10). |
| Pseudo-MOS | MOS predicted by a metric mapped onto a subjective scale (p. 8). |
| HRC | Hypothetical Reference Circuit, one combination of distortion parameters (pp. 6–7). |
| Golden unit (GU) | Trap stimulus with a known answer or a repeat, used to reject unreliable raters (p. 9). |
| SI | Spatial Information, the std of a Sobel-filtered image (p. 5). |
| SI_Geo / SI_Col | SI of a shading-only / texture-only render (p. 5). |
| VAC | Visual Attention Complexity, the conditional entropy of a saliency map (p. 6). |
| AUC_DS / AUC_BW | Krasula classification AUCs: different-vs-similar / better-vs-worse (p. 12). |
| 2AFC | Two-alternative forced choice; the original LPIPS training task (p. 11). |
| Main viewpoint | The manually picked most informative view per model (p. 5). |

## Relations to other work
- **LPIPS (Zhang et al. 2018):** Graphics-LPIPS keeps its frozen backbone and learned linear layers but replaces 2AFC training with patch-pooled MOS regression and adds a second 1×1 layer (pp. 10–11).
- **Nehmé et al. 2020:** found DSIS the most accurate and stable method for 3D graphics in VR, which motivated the protocol here (pp. 3, 8).
- **Nehmé et al. 2021a:** crowdsourced DSIS matches lab accuracy with screening; it supplied the platform and the participant count (pp. 3, 9).
- **Nehmé et al. 2021b:** vertex-colour mesh dataset and CMDM metric, used for calibration in selection and for cross-dataset validation (pp. 7, 12–13).
- **Ghadiyaram & Bovik 2016:** golden-unit trapping (p. 9). **Hoßfeld et al. 2014:** combined screening strategies (p. 10).
- **Krasula et al. 2016:** classification-based performance evaluation (p. 12).
- **Maggiordomo et al. 2020:** UV Occupancy and Atlas Crumbliness/Solidity measures, proposed for studying seam effects (p. 17).
- **Secord et al. 2011:** data-driven viewpoint preference, suggested for view selection (p. 17).

## Practical takeaways for builders
- **Build a degradation grid per knob with a small number of levels (5, or 10 for LoD) chosen to cover high, medium and low quality.** Combine knobs factorially only if you need to study interactions (p. 6).
- **Space LoD by equal face-count steps down to a fixed floor** (≈2,000 faces), not by ratios (p. 6).
- **Expect saturation at the top of texture ladders.** JPEG quality ≥50 and texture size above the on-screen pixel footprint (712² for ~650 px renders) were perceptually flat (p. 15). Put more rungs in the low-quality end.
- **Expect interactions.** Coarse meshes hide geometry noise; big textures hide JPEG blocks; rich texture and geometry mask geometric error; near-uniform textures hide UV error (pp. 15–17). Single-knob ladders need a fixed "best" setting for all other knobs (p. 16 uses that design).
- **Pick test stimuli where two metrics disagree** to get a challenging, quality-balanced set (pp. 7–8).
- **Rating protocol:** DSIS with the reference visible, 5-level scale, about 30 stimuli + 3 golden units per session (10–12 min), 45 raters per stimulus, ITU BT.500 + golden-unit screening, MOS = mean (pp. 9–10).
- **Render conditions:** turntable 360° in 8 s, neutral grey room, single top-right directional light, no shadows, uniform object size, mipmaps on (p. 8).
- **Classic IQMs do not rank across different source models** (PLCC ≤0.59; Fig. 11 per-model clusters). Use a learned perceptual metric, or compare only within one asset (p. 12).
- **Material changes the metric**: glossy or metallic rendering drops PLCC to 0.72–0.74 (p. 13). Calibrate any judge under the material and lighting you ship.

## Notable quotes
- "the degradation levels were selected to cover a range of high, medium and low quality distorted meshes." (p. 6)
- "We used two metrics (instead of one) to be able to sample stimuli for which the metrics do not agree on their quality ... resulting in a more challenging subset of stimuli." (p. 8)
- "This method has proven to be the most accurate and stable for evaluating the quality of 3D graphics" (on DSIS, p. 8)
- "Participants who fail to answer correctly the golden units are considered outliers and their scores are discarded." (p. 9)
- "for TQ ≥ 50, the increase of the texture quality does not seem to affect the overall perceived quality." (p. 15)
- "the frequency of artifacts created by geometry quantization is higher on a dense mesh than on a simplified mesh; this is what makes the artifacts more visible." (p. 15)
- "both geometry and color mask the geometric degradations of a quantized 3D model." (p. 16)
- "more specular material can lead to amplifying the visual effects of geometric deformation while minoring the texture ones." (p. 13)

## Source map
| Section | PDF pages |
|---|---|
| Title, abstract, 1 Introduction | 1–2 |
| 2 Related work, Table 1 (datasets) | 2–4 |
| 3.1 Source models, Table 2, Fig. 1 | 4–5 |
| 3.2 Content characterization (SI, VAC), Figs. 2–3 | 4–7 |
| 3.3 Distortions | 6–7 |
| 4.1 Stimulus selection, Figs. 4–5 | 7–8 |
| 4.2 Rendering | 8–9 |
| 4.3 Platform, Fig. 6 | 9 |
| 4.4 Sessions, golden units, training, participants, screening, Figs. 7–8 | 9–10 |
| 5.1 Graphics-LPIPS, Fig. 9, Eqs. 2–3 | 10–11 |
| 5.2 Results, Figs. 10–11 | 11–12 |
| 5.3 Vertex-colour dataset, Table 3 | 12–13 |
| 5.4 Lighting/material, Figs. 12–13 | 13 |
| 5.5 View-independent, Table 4 | 13–14 |
| 6 Application: distortion effects, interactions, content, Figs. 14–21 | 14–17 |
| 7 Limitations | 17 |
| 8 Conclusion and future work | 17–18 |
| References | 18–20 |
