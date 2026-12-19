# VLMaterial (Li et al., ICLR 2025, arXiv:2501.18623): extraction for the m-judge rebuild

Full note: `site/docs/vlmaterial.md`. Page numbers are PDF pages. "PAPER" = stated in the paper; "OURS" = a game2 choice the paper does not specify.

## What the paper actually measures
- **Style loss (PAPER, p. 7):** "L1 difference of Gram matrices of VGG features (Gatys et al., 2015) plus the L1 difference of 16 × 16 downsampled images (weighted by 0.1)", following Hu et al. 2023.
  - Unspecified: VGG variant/layers/weights. OURS: Gatys VGG-19 relu1_1…relu5_1, equal weights, Gram/(C·H·W), mean L1.
  - The 0.1 × thumbnail term is a cheap colour/layout term (numpy only).
- **SWD (PAPER, p. 7):** sliced Wasserstein distance (Bonneel 2015), "demonstrated for neural texture synthesis (Heitz et al., 2021)". The number of projections and the feature space are **not given**.
  - OURS: Heitz-style per VGG layer: random unit projections (count = channels, fixed seed), sort both sets, mean squared difference.
  - Pixel-space fallback with no torch: SWD on RGB plus 5×5-patch vectors at 3 scales, with 64 projections.
- **CLIP cosine similarity (PAPER, p. 8):** a "complement" for semantic difference; model not stated (the VLM uses CLIP ViT-L/14, p. 5).
  - MCMC that lowered style loss 21–28% *lowered* CLIP on 2 of 3 sets (Table 2, p. 8). Never optimise one metric alone; gate on all.
- **Validity gate (PAPER, pp. 4, 7):** a render is degenerate if empty, uniform or featureless; operationally, compressed JPEG < 12KB (resolution unstated). The paper uses a fixed threshold. OURS: calibrate on our CC0 references as a percentile.
- **Selection (PAPER, p. 7):** best-of-N by style loss (N=50 samples, stop at K=20 valid). The gain from the larger budget is real (Table 3 vs Table 1).
- **Warning (PAPER, p. 8):** nearest-neighbour retrieval scores well yet looks "visually sub-optimal": metrics are necessary, not sufficient.

## How they render for comparison
- PAPER: the material is "on a flat surface", "rendered … under a point light source" (p. 3). Figs 3 and 5 (pp. 7, 18) show square, head-on frames with a centred specular hotspot (flash-style, matching the MATch/PhotoMat real captures they test on).
- OURS: a fixed bench, identical for our material and the CC0 reference:
  - 1 m plane, orthographic or narrow-FOV head-on camera.
  - Co-located point light (flash) **and** a second raking-light frame at 60°, so normal maps and roughness register.
  - 512² render, crop the central 384² for metrics to avoid the vignette.
  - Same texels per metre for both; standard view transform.

## Parameter refinement loop (directly reusable)
Algorithm 1 (p. 5), with N_iters=200 and p_acc=0.05 (p. 6) and the proposal from App. A.3 (p. 16):
1. Start from the current params M with loss l = L(ref, R(M)); best M* = M.
2. Each iteration, perturb a random **10%** of the parameters:
   - Continuous: uniform within ±20% of the current value, clipped to the feasible range, minimum absolute step ±0.05 (from A.1).
   - Colours: in HSV, ±20%.
   - Integers: continuous, then rounded.
   - Categoricals/booleans: resampled with probability 0.2.
3. Accept if better. Otherwise accept anyway with fixed probability 0.05. Track the best-so-far.

Result: style −21–28%, SWD −3.5–4.5% (Table 2). Maps directly onto `texgen.py` `surf_*(size, rng, **params)` (numpy is fast enough for 200 evals); shader wear params need Godot renders, same algorithm, slower.

## 2AFC user study protocol (p. 21, Tables 5–6)
- 12 images (4 per test set), 16 raters (8 Blender-material artists, 8 researchers), two methods with A/B order randomly shuffled to hide the source.
- Q1: "which method … produces a better visual match with the input image".
- Q2: which node graph "requires simpler user post-editing".
- Q3: usability 1–10 with anchors 1/4/7/10:
  - 1: "Barely useful…"
  - 4: "Partially reusable as a template…"
  - 7: "A good starting point…"
  - 10: "An ideal solution. Very few edits are necessary."
- Report the preference % and mean ± SD.

## CONCRETE requirements for game2
1. **Material bench renderer**: `assetgen/render/matbench.py` (Blender, deterministic).
   - Renders any matlib material *and* any CC0 reference set on a 1 m plane: head-on, co-located point light, plus a raking frame at 60°.
   - 512², fixed seed, same texel density. Output PNG pairs. (pp. 3, 7; framing from Figs 3 and 5)
2. **Numpy-only distance v0**: `harness/judge/matdist.py`.
   - (a) 0.1 × L1 of 16×16 box-downsampled sRGB images (PAPER p. 7, exact).
   - (b) Pixel-patch SWD: 5×5 RGB patches at scales 1, 1/2, 1/4, 64 random projections (seed 0), sorted-quantile L2.
   - (c) Gram-matrix L1 on a fixed numpy filter bank (Gabor/steerable, 4 orientations × 3 scales) as the stand-in for VGG.
   - Report each term separately plus a composite. No torch needed. (OURS, motivated by p. 7)
3. **Torch tier v1** (install CPU torch + torchvision VGG-19): exact Gatys style loss (relu1_1…relu5_1, equal weights) plus the 0.1 thumbnail term, and VGG-feature SWD (Heitz 2021).
   - Calibrate v0 against v1 by rank correlation on ≥30 materials before retiring either. (PAPER p. 7 for the definition; layers OURS)
4. **Multi-metric gate, never single**: pass/fail on style AND SWD AND a semantic check (CLIP, or the VLM judge).
   - Because post-opt improved style but lowered CLIP on 2 of 3 sets (Table 2, p. 8).
5. **Degeneracy gate**: flag renders whose compressed JPEG size (quality 90) falls below the 5th percentile of the CC0 reference renders at the same resolution. PAPER uses absolute 12KB (p. 4).
6. **Reference ladder per surface**: for each texgen `surf_*`, pick ≥1 CC0 scan as the target and store the baseline distances in `matlib/registry.py` metadata. The "distance to reference" becomes the tracked number per material.
7. **MCMC tuner**: `assetgen/matlib/tune_tex.py`, implementing Algorithm 1 over the `surf_*` kwargs.
   - 200 iterations, 10% of params per step, ±20%, min step ±0.05, HSV colour steps, categorical p=0.2, p_acc=0.05, keep best-so-far.
   - Write the tuned params and a before/after sheet to `site/lab/img/`. (pp. 5–6, 16)
8. **Best-of-N seeds**: render N=20 rng seeds per material and keep the lowest-distance seed (selection protocol, p. 7).
9. **Expressiveness check**: if the tuner plateaus above the threshold, the texgen *structure* is wrong, not its params. Raise a "structure" fix task rather than looping. Structure aug. mattered more than parameter aug. (Table 2: Blender style 0.032 → 0.022 → 0.019, p. 8; failures p. 9)
10. **Human 2AFC calibration set**:
    - 12 surfaces, ours vs CC0, shuffled A/B, plus the 1–10 anchored usability scale verbatim from Table 5.
    - Record metric–human agreement (pp. 8, 21).

## Cited papers worth reading
- Gatys, Ecker, Bethge, "Texture Synthesis Using Convolutional Neural Networks", 2015, arXiv:1505.07376 (Gram style loss source).
- Heitz, Vanhoey, Chambon, Belcour, "A Sliced Wasserstein Loss for Neural Texture Synthesis", CVPR 2021, arXiv:2006.07229 (SWD definition and layers).
- Hu, Guerrero, Hašan, Rushmeier, Deschaintre, "Generating Procedural Materials from Text or Image Prompts", SIGGRAPH 2023 (style-loss protocol origin; arXiv ID not given in paper, verify).
- Shi et al., "MATch", TOG 2020 (Gram-loss post-opt; ID not given).
- Li, Shi, Matusik, "End-to-end procedural material capture with proxy-free mixed-integer optimization", TOG 2023 (gradient-free parameter fitting; ID not given).
- Li et al., "Procedural Material Generation with Reinforcement Learning", TOG 2024 (image-space reward; ID not given).
- Code/data: https://github.com/mit-gfx/VLMaterial (check for exact metric code).
