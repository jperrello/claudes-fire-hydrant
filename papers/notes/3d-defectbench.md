---
slug: 3d-defectbench
title: "3D-DefectBench: A Controlled Factorial Study of Vision-Language Model Evaluation Pipelines for Fine-Grained 3D Generation Defects"
authors: Zhenyu Zhao, Nanshan Jia, Jihyeon Je, Yifu Tang, Alvin Chan, Michael Spedden, Michael V. Palleschi, Sui Huang, Jingshen Wang, Zeyu Zheng (Roblox Corporation; UC Berkeley BAIR & IEOR; Stanford CS; UC Berkeley Biostatistics)
venue_year: arXiv preprint (arXiv:2607.10826v2, cs.CV), 6 Oct 2026
pages: 47
tags: [vlm-judge, llm-as-judge, 3d-evaluation, defect-taxonomy, factorial-design, human-calibration, inter-annotator-agreement, mcc, multi-view-rendering, prompt-schema, benchmark, roblox-cube, trellis]
one_line: Treats a VLM judge of text-to-3D assets as a full measurement pipeline (model × camera protocol × visual channel × prompt schema, 84 designs, 8-12 VLMs, ~5.4M scored defect cells) scored on a 9-way binary defect vector against silver (5-vote crowd) and expert (2 artists) labels. Finds that model choice dominates, a cheap 6-view RGB grid with a rubric checklist prompt is near-optimal, and the best VLM still trails a held-out human, especially on texture.
---

# 3D-DefectBench: A Controlled Factorial Study of VLM Evaluation Pipelines for Fine-Grained 3D Generation Defects

> **TL;DR:** Roblox and Berkeley build a benchmark of 1,006 text-to-3D assets (Roblox Cube, two generator arms). Each asset is labelled with a nine-way binary defect vector: five geometry defects and four texture defects, plus an optional "Major" severity flag. The labels come from five trained vendor annotators per asset (silver) and, for 129 assets, two expert 3D artists (pp. 2, 5–7). The VLM judge is studied as a pipeline. A full factorial of 3 camera protocols × 7 visual inputs × 4 prompt schemas gives 84 designs, screened with 8 VLMs and fitted with a per-defect logistic factor model (pp. 7, 10). Findings:
> - Model choice dominates (best-vs-worst geometry gap ≈0.17 macro MCC, vs ≈0.02 for camera and visual input and ≈0.01 for prompt) (p. 10, Table 18 p. 40).
> - Factors interact with the model (p. 14).
> - The cheapest design, six oblique RGB views in one grid image with a rubric-guided checklist prompt (c004), is near-optimal (p. 14, Table 5 p. 16).
> - Under c004, the best of 12 VLMs still trails a held-out human labeler: expert-reference geometry 0.403 vs 0.519, texture 0.206 vs 0.312 (Table 14, p. 25).
> - Texture is the weak spot for both judges and humans: expert texture κ is 0.28–0.36 (Table 2, p. 7), and best texture MCC falls from 0.406 on expert labels to 0.168 on silver (p. 18).

## Key facts
- **Benchmark size:** 1,006 silver assets with complete five-vote relabelling, kept from 1,049 collected. 129 expert assets carry two expert labels each (p. 2, p. 6).
- **Generators:** two variants of Roblox Cube ("models A and B"). The set was resampled, so its defect distribution "should not be interpreted as representative of the generators' production performance" (p. 6). Replication: 358 TRELLIS assets (p. 16). p. 28 says "489-asset TRELLIS replication", which is inconsistent.
- **Prompts:** short object descriptions, median 24 characters (silver) and 14 (expert). Mostly 2–5 words and single-concept. Land vehicles is the largest category (p. 6, Fig. 2).
- **Taxonomy (9 binary defects, p. 5):**
  - Geometry: form/surface quality, fused or incomplete parts, pose/placement, missing parts, extra geometry.
  - Texture: noise/blur/grain, misplaced or overlapping texture, baked lighting/shadow, visual-textual mismatch.
  - Prompt-conditioned: missing parts, pose/placement, visual-textual mismatch.
- **Design grid:** 3 camera protocols × 7 visual inputs × 4 prompt schemas = 84 designs (p. 7, App. B). Texture is scored only on the 48 RGB-bearing designs (Table 1, p. 5).
- **Scale (Table 1, p. 5):**
  - Screening: 1,170,984 calls, 5,359,982 scored cells.
  - Silver holdout: 12,144 calls (506 assets × 12 models × 2 aspects).
  - Expert eval: 3,096 calls.
  - p. 31 gives 2,838 expert and 12,078 silver calls instead, which is inconsistent with Table 1.
- **Primary metric:** macro Matthews correlation coefficient (MCC) over the 5 geometry or 4 texture defects, plus macro F1. Bootstrap CIs are clustered by asset (p. 10).
- **Chosen design c004:** 6 oblique RGB views packed into one 1536×1024 grid, Rubric-Guided Checklist prompt with JSON per-defect label + evidence (pp. 7, 9, 37–39).
- **Release:** labels, prompts, predictions, Croissant metadata and analysis code at https://huggingface.co/datasets/zzhao0500/3D-DefectBench (p. 32).
- Screening and model-comparison runs took place 2026-05-21 to 2026-06-30 (p. 46).

## Problem & motivation
- Exhaustive human review of generated 3D assets "is costly and slow", which motivates VLMs as automated judges of multi-view renders plus prompt (p. 1).
- "evaluating VLM judges is fundamentally a measurement problem, not simply a model benchmarking problem" (p. 1).
- Humans inspect a mesh interactively with rotation and zoom. A VLM receives a *constructed representation*, so its agreement depends on rendering, channels, task spec and reference labels as well as on the model (p. 2).
- A single human label is not a reliable target. Agreement varies with annotator expertise, rubric interpretation and example difficulty. Low VLM–human agreement "may reflect limitations in the reference labels as well as in the judge" (p. 2).
- Holistic ratings and pairwise preferences rank generators but "provide limited insight into why a generation succeeds or fails". A system can raise its preference score "while producing more fused parts, misplaced textures, or missing prompt-specified components" (p. 2).
- Pipeline factors may interact ("a rendering or prompting choice that helps one model may hurt another"), so they must be varied jointly (p. 2).

## Core contributions
1. **Fine-grained defect benchmark:** a 9-category binary taxonomy with silver and expert reference labels and per-defect severity (Major) annotation (p. 4).
2. **Factorial framework:** the judge model, camera protocol, visual input and prompt schema are crossed over 84 designs. A defect-level logistic factor model estimates main effects and two-way interactions (p. 4, Eq. 1 p. 10).
3. **Cost-aware staged methodology** (p. 4):
   - Screen all designs with cheaper VLMs.
   - Validate on a broader frontier set.
   - Compare models comprehensively under one fixed pipeline.
4. **Calibration against human variability:**
   - 12 VLMs scored against expert and silver regimes.
   - Matched-protocol comparison against held-out human labelers.
   - Over- and under-calling analysis.
   - Downstream generator-comparison stability (p. 4).

## Method

### Labeling (pp. 6–8)
- **Two labeler populations:**
  - **Expert:** two 3D artists embedded with the generation-modeling team. They authored the rubric and trained the vendors.
  - **Silver:** vendor annotators "trained and calibrated on the same expert-authored rubric".
  - Both populations had completed earlier pilots, calibration rounds and a formal checkpoint-selection evaluation ("not a cold-start crowd") (p. 6).
- **Silver labelling passes:**
  - First, a pooled pass with ≥3 labels per asset (mean 3.91, max 13).
  - Second, a five-vote relabelling, which proved higher quality: it raised inter-labeler agreement and alignment with the expert golden labels, "most clearly on texture".
  - Ground truth is the per-defect majority vote (pp. 6–7).
  - All design conclusions were verified as unchanged between the two label sets (p. 7).
- **UI (Fig. 3, p. 8):** an orbit/zoom GLB viewer. The labeler picks a top-level verdict: Pass (Perfect), Technical Defect, Critical Fail, Not Sure or Cannot Review.
  - Technical Defect expands geometry and texture checklists. Each flagged defect gets a "Mark as Major (Severe)" toggle.
  - Noise/blur/grain has no severity toggle and is treated as "inherently minor".
  - Non-granular verdicts are dropped per submission. An asset is dropped only if fewer than 3 (silver) or 2 (expert) granular submissions remain (p. 7).
- **Expert targets (p. 10, App. H p. 43):**
  - Agreement-only: 877 cells where both experts agree (539 geometry, 338 texture).
  - Either-expert union: 1,161 cells (645 geometry, 516 texture).
  - There are 284 disagreement cells.

### Factorial design (pp. 7–10)
- **Camera-view protocol:**
  - (i) 6-view oblique: 4 views at azimuths 45/135/225/315° and 0° elevation, plus top (+90°) and bottom (−90°) (p. 46).
  - (ii) 14-view equatorial: 12 equatorial views plus top and bottom.
  - (iii) 14-view multi-ring: oblique views across elevation rings plus top and bottom.
  - All views are packed into one grid image (p. 7).
- **Visual input (7 levels):** RGB; RGB+geometry-only; RGB+depth; RGB+normals; depth-only; geometry-only; normals-only (p. 7).
  - Depth is per-frame min–max normalised and inverted (white = near): grey = 255(1 − (d − d_near)/span).
  - Normals are view-space and flat-shaded, colour = (n·0.5+0.5)·255 (p. 46).
- **Prompt schemas (Table 3, p. 9):**

| Schema | Design intent | Output | Chars (geometry prompt) |
|---|---|---|---|
| Compact Binary | One-sentence definition per defect category | Single-line rating string | 3,324 |
| Definition-Guided Binary | Adds "examples of what to count" bullets | Single-line rating string | 5,221 |
| Rubric-Guided Binary | Full inclusion criteria + named failure examples | Single-line rating string | 7,551 |
| Rubric-Guided Checklist | Same rubric, per-defect checklist | Per-defect checklist | 8,176 |

- **Single-image delivery:** packing all views into one grid makes each judgment a single-image call "with a fixed token cost and consistent cross-view alignment" (p. 9).
- **Rendering (Table 24, p. 46):**
  - pyrender + trimesh, offscreen, 512×512 per view. The six-view grid is 3×2 at 1536×1024.
  - Perspective camera, yfov 30°, aspect 1.0. The mesh is centred and normalised to a unit sphere at radius 2.0 with a 1.10 fit margin, capped to the maximum fit distance across the protocol's views "so all panels share one scale".
  - Flat ambient light [1,1,1] with no directional light or HDRI, on a black background. Output is 8-bit sRGB PNG with no tonemap.
  - Lighting and background were never varied (p. 9).
- **Models (p. 10):**
  - Screening (8): Gemini 3.1 Flash-Lite, GPT-5 Mini, Qwen 3.5 397B-A17B, Mistral Small 3.1 24B, GPT-5.4, Gemini 3.1 Pro, Claude Sonnet 4.6, Claude Haiku 4.5.
  - Comparison (12): the 8 above plus Gemini 2.5 Pro, Claude Opus 4.7, GPT-4o and Qwen2.5-VL-7B. Repeat seeds were also probed.
  - Later spot-check: GPT-6 Astra (p. 18).

### Factor model (Eq. 1, p. 10; App. E p. 40)
- For each defect d, fit $\mathrm{logit}\Pr(y_{di}=1) = \beta_0 + \beta_m^\top m_i + \beta_c^\top c_i + \beta_v^\top v_i + \beta_p^\top p_i + \sum_{(f,g)\in P}\beta_{fg}^\top (f_i\otimes g_i)$, where $y_{di}=1$ when the prediction matches the silver majority label. P is the set of 6 two-way pairs.
- The fit is effectively unregularised: scikit-learn, C=10⁶, lbfgs, tol 10⁻⁷.
- Factor importance is the McFadden partial pseudo-R², $\Delta R^2_f = R^2_{full} - R^2_{-f}$, with an omnibus LR test $LR_f = 2(\ell_{full}-\ell_{-f})$ against χ².
- p-values are corrected with Benjamini–Hochberg FDR over 45 tests.
- LR p-values are anti-conservative because rows are correlated within an asset. They are used only for ranking. All CIs use an asset-cluster bootstrap that resamples whole assets (p. 40).

## Experiments & results

### Label reliability (Table 2, p. 7; App. J p. 46)

| Aspect | Defect | Prevalence | Mean agr. | κ_silver (Fleiss) | κ_exp (Cohen) |
|---|---|---|---|---|---|
| Geometry | Missing parts | 0.060 | 0.904 | 0.198 | 0.380 |
| Geometry | Pose or placement mismatch | 0.015 | 0.954 | 0.132 | 0.485 |
| Geometry | Fused or incomplete parts | 0.271 | 0.814 | 0.281 | 0.424 |
| Geometry | Extra geometry | 0.097 | 0.929 | 0.441 | 0.566 |
| Geometry | Form or surface quality | 0.239 | 0.775 | 0.145 | 0.380 |
| Texture | Noise, blur, or grain | 0.819 | 0.755 | 0.054 | 0.359 |
| Texture | Misplaced or overlapping texture | 0.552 | 0.748 | 0.168 | 0.284 |
| Texture | Baked lighting or shadow | 0.731 | 0.772 | 0.155 | 0.277 |
| Texture | Visual-textual mismatch | 0.220 | 0.820 | 0.256 | 0.316 |

- **Randolph free-marginal κ** (prevalence-robust): geometry macro 0.52 vs texture macro 0.18. Pose/placement goes from Fleiss 0.09 to free-marginal 0.88 at 1.2% prevalence (p. 46). The Fleiss figure differs from the 0.132 in Table 2, and the prevalence from 0.015; the source does not explain why.
- **Silver vs expert majority, same 129 assets (Table 13, p. 25):**
  - Geometry: 78.6% agreement, κ 0.44.
  - Texture: 57.6% agreement, κ 0.16.
  - Experts flag texture defects more often than the crowd (p. 24–25).

### Screening: factor importance (pp. 10–16)
- **Factor ranking:** by mean partial pseudo-R², VLM model (3.0×10⁻³) > visual input > prompt schema > camera protocol.
- **Defects where each factor is significant:** model 9/9, visual 7/9, prompt 8/9, camera 6/9. The counts are identical after BH FDR (p. 10).
- **Interaction block:** the six interaction families together carry mean 1.0×10⁻² and are significant on 9/9 defects. Model×visual-input is the strongest pair, followed by visual×prompt and model×prompt (p. 14, Fig. 9).
- **Per-model marginal macro MCC, silver, pooled over designs (Table 4, p. 12):**

| Model | Geometry | Texture |
|---|---|---|
| Gemini 3.1 Pro | 0.207 | 0.075 |
| Gemini 3.1 Flash-Lite | 0.189 | 0.099 |
| GPT-5.4 | 0.174 | 0.059 |
| Qwen 3.5 397B-A17B | 0.143 | 0.061 |
| GPT-5 Mini | 0.119 | 0.025 |
| Claude Sonnet 4.6 | 0.089 | 0.026 |
| Claude Haiku 4.5 | 0.042 | 0.019 |
| Mistral Small 3.1 24B | 0.038 | 0.026 |

- **Best-vs-worst level gaps (Table 18, p. 40):**

| Aspect | Factor | Best MCC | Worst level | ΔMCC |
|---|---|---|---|---|
| Geometry | VLM model | 0.207 | Mistral Small 3.1 24B | 0.169 |
| Geometry | Visual input | 0.132 | depth | 0.022 |
| Geometry | Camera protocol | 0.132 | 14 equatorial | 0.019 |
| Geometry | Prompt schema | 0.126 | Definition-Guided Binary | 0.009 |
| Texture | VLM model | 0.121 | Claude Haiku 4.5 | 0.117 |
| Texture | Prompt schema | 0.065 | Compact Binary | 0.023 |
| Texture | Visual input | 0.060 | RGB+normals | 0.018 |
| Texture | Camera protocol | 0.060 | 14 multi-ring | 0.014 |

- **Coefficients (p. 12, Fig. 8):**
  - Colour-free inputs (depth-only, normals-only, geometry-only) carry strongly negative coefficients on geometry. RGB plus a geometry or normals cue is roughly neutral.
  - The authors caution that this may be "input-condition alignment" with RGB-viewing humans rather than perception (p. 12).
  - Rubric-guided prompts add small, consistently positive coefficients on fused/incomplete, extra geometry and form/surface.
- **Top designs (Table 5, p. 16):**

| ID | Views | Visual input | Prompt schema | Geo MCC | Tex MCC |
|---|---|---|---|---|---|
| A (c004) | 6 oblique | RGB | Rubric checklist | 0.150 | 0.082 |
| B (c001) | 6 oblique | RGB | Compact binary | 0.147 | 0.051 |
| C (c020) | 6 oblique | RGB + geometry cue | Rubric checklist | 0.144 | 0.070 |
| D (c010) | 6 oblique | Normals | Definition-guided binary | 0.142 | 0.012 |
| E (c023) | 6 oblique | RGB + normals | Rubric-guided binary | 0.140 | 0.055 |

- **Stability of c004** (p. 14; App. F pp. 40–42):
  - Asset-cluster bootstrap: c004 ranks first for geometry in 45% and texture in 82% of draws, and top-three in 82% and 99% (p. 14).
  - On the 500-asset selection split with 2,000 resamples (Table 19): geometry rank-1 0.37 / top-3 0.76; texture rank-1 0.74 / top-3 0.96.
  - On that split c004 scores 0.156 geometry, vs c006 0.152, c008 0.151 and c020 0.150 (p. 40).
- **Paired bootstrap, c004 minus rival (Table 20, p. 42):**

| Aspect | Comparison | ΔMCC | 95% CI | Separable |
|---|---|---|---|---|
| Geometry | vs c032 | 0.024 | [0.005, 0.041] | ✓ |
| Geometry | vs c003 | 0.012 | [-0.002, 0.027] | ✗ |
| Geometry | vs c001 | 0.007 | [-0.012, 0.025] | ✗ |
| Geometry | vs c020 | 0.006 | [-0.013, 0.024] | ✗ |
| Texture | vs c001 | 0.032 | [0.015, 0.048] | ✓ |
| Texture | vs c020 | 0.020 | [0.003, 0.035] | ✓ |
| Texture | vs c003 | 0.017 | [0.002, 0.031] | ✓ |
| Texture | vs c032 | 0.006 | [-0.009, 0.021] | ✗ |

### Cross-generator transfer (TRELLIS, Table 6, p. 16; p. 16 text)

| Aspect | ρ (config rank) | Top (paper) | Top (TRELLIS) | Top-5 overlap | c004 rank on TRELLIS |
|---|---|---|---|---|---|
| Geometry | 0.432 | c004 | c004 | 2/5 | 1 |
| Texture | 0.274 | c004 | c030 | 2/5 | 20 |

- **Geometry transfers:** ρ = 0.43 (p < 0.001). The model still dominates (partial pseudo-R² 1.1×10⁻³, ≈2.7× the next factor) and the camera protocol is still least influential.
- **Texture does not transfer** (ρ = 0.27, p = 0.06). On texture, visual input overtakes the model (4.4×10⁻³ vs 3.2×10⁻³), driven by the visual-textual mismatch defect (p. 16).
- The text cites a "1,100-asset Roblox sweep" here, which differs from 1,006.

### Fixed-pipeline comparison, c004 (Table 7, p. 19)

| Model | Expert Geo MCC | Expert Geo F1 | Expert Tex MCC | Expert Tex F1 | Silver Geo MCC | Silver Geo F1 | Silver Tex MCC | Silver Tex F1 |
|---|---|---|---|---|---|---|---|---|
| Gemini 3.1 Pro | 0.298 | 0.402 | 0.386 | 0.711 | 0.206 | 0.311 | 0.168 | 0.674 |
| Gemini 2.5 Pro | 0.282 | 0.415 | 0.280 | 0.614 | 0.185 | 0.307 | 0.108 | 0.603 |
| Gemini 3.1 Flash-Lite | 0.253 | 0.370 | 0.406 | 0.647 | 0.204 | 0.294 | 0.092 | 0.514 |
| GPT-5.4 | 0.217 | 0.356 | 0.218 | 0.494 | 0.226 | 0.302 | 0.127 | 0.430 |
| Claude Opus 4.7 | 0.180 | 0.341 | 0.301 | 0.552 | 0.193 | 0.314 | 0.138 | 0.484 |
| GPT-4o | 0.163 | 0.221 | 0.255 | 0.467 | 0.117 | 0.148 | 0.100 | 0.399 |
| Qwen 3.5 397B-A17B | 0.162 | 0.324 | 0.140 | 0.457 | 0.125 | 0.249 | 0.091 | 0.435 |
| Claude Sonnet 4.6 | 0.145 | 0.296 | 0.226 | 0.454 | 0.125 | 0.236 | 0.007 | 0.429 |
| GPT-5 Mini | 0.142 | 0.237 | 0.122 | 0.358 | 0.170 | 0.231 | 0.021 | 0.315 |
| Mistral Small 3.1 24B | 0.051 | 0.237 | 0.066 | 0.237 | 0.074 | 0.195 | 0.087 | 0.259 |
| Qwen2.5-VL-7B | 0.017 | 0.015 | 0.078 | 0.102 | 0.027 | 0.019 | 0.010 | 0.040 |
| Claude Haiku 4.5 | 0.014 | 0.079 | 0.029 | 0.157 | 0.082 | 0.124 | 0.016 | 0.225 |

- Gemini 3.1 Pro expert geometry is 0.298 ± 0.047 SE (p. 18).
- **Expert → silver drop:** texture best falls 0.406 → 0.168, while geometry stays in a similar range (0.298 → 0.226) (p. 18).
- **Label-mode check (Table 21, p. 44):**
  - Agreement-only: Gemini 3.1 Pro leads geometry (0.298) and Gemini 3.1 Flash-Lite leads texture (0.406).
  - Union: Gemini 3.1 Pro leads geometry (0.273) and Gemini 3.1 Flash-Lite leads texture (0.281).
  - The rank-2 model shifts between modes.
  - Table 23 (p. 45) gives *different* agreement-only numbers (Gemini 2.5 Pro 0.247 geometry first, Flash-Lite 0.297 texture). This is a source inconsistency, possibly a different seed or run.
- **GPT-6 Astra spot-check at c004, 1,006 silver (Table 8, p. 19):**

| Judge | Geometry MCC | Texture MCC | Avg MCC |
|---|---|---|---|
| GPT-6 Astra | 0.301 [0.253, 0.347] | 0.169 [0.136, 0.202] | 0.235 [0.205, 0.265] |
| Gemini 3.1 Pro | 0.215 [0.185, 0.244] | 0.168 [0.138, 0.201] | 0.192 [0.170, 0.214] |
| Gemini 3.1 Flash-Lite | 0.217 [0.175, 0.256] | 0.117 [0.084, 0.149] | 0.167 [0.139, 0.193] |
| GPT-5.4 | 0.220 [0.181, 0.256] | 0.113 [0.081, 0.144] | 0.167 [0.142, 0.192] |
| Qwen 3.5 397B-A17B | 0.144 [0.108, 0.182] | 0.100 [0.070, 0.134] | 0.122 [0.097, 0.148] |
| GPT-5 Mini | 0.179 [0.138, 0.219] | 0.045 [0.013, 0.075] | 0.112 [0.087, 0.138] |
| Claude Sonnet 4.6 | 0.144 [0.091, 0.196] | 0.047 [0.019, 0.075] | 0.096 [0.067, 0.123] |
| Mistral Small 3.1 24B | 0.065 [0.029, 0.101] | 0.068 [0.038, 0.099] | 0.066 [0.043, 0.088] |
| Claude Haiku 4.5 | 0.067 [0.022, 0.114] | 0.001 [-0.032, 0.036] | 0.034 [0.004, 0.064] |

- GPT-6 Astra separably leads on geometry and is tied with Gemini 3.1 Pro on texture and on the average (p. 19).

### Over- and under-calling (Table 9, p. 22)

| Aspect | Defect | Split | Prec | Rec | Rec−Prec | FP share |
|---|---|---|---|---|---|---|
| Geo | Extra geometry | expert | 0.29 | 0.42 | +0.14 | 0.65 |
| | | silver | 0.35 | 0.26 | -0.09 | 0.42 |
| Geo | Form or surface quality | expert | 0.67 | 0.53 | -0.14 | 0.45 |
| | | silver | 0.31 | 0.50 | +0.19 | 0.74 |
| Geo | Fused or incomplete parts | expert | 0.27 | 0.39 | +0.11 | 0.54 |
| | | silver | 0.39 | 0.27 | -0.12 | 0.33 |
| Geo | Missing parts | expert | 0.32 | 0.42 | +0.10 | 0.60 |
| | | silver | 0.14 | 0.35 | +0.21 | 0.78 |
| Geo | Pose or placement mismatch | expert | 0.00 | 0.05 | +0.05 | 0.74 |
| | | silver | 0.10 | 0.24 | +0.14 | 0.77 |
| Tex | Baked lighting or shadow | expert | 0.47 | 0.66 | +0.19 | 0.69 |
| | | silver | 0.69 | 0.60 | -0.09 | 0.34 |
| Tex | Visual-textual mismatch | expert | 0.61 | 0.43 | -0.18 | 0.34 |
| | | silver | 0.29 | 0.43 | +0.15 | 0.64 |
| Tex | Misplaced or overlapping texture | expert | 0.86 | 0.25 | -0.61 | 0.08 |
| | | silver | 0.56 | 0.19 | -0.37 | 0.13 |
| Tex | Noise, blur, or grain | expert | 0.71 | 0.56 | -0.15 | 0.41 |
| | | silver | 0.89 | 0.31 | -0.58 | 0.08 |

- Judges overcall missing parts on both references, and baked lighting on expert cells.
- Misplaced or overlapping texture is "strongly undercalled" (p. 20).
- Predictions are binary, so the paper reports no probability calibration or Brier score (p. 20).

### Severity (Table 10, p. 22; §6.3 p. 20)
A defect is severe when at least 3 of 5 labelers marked it Major. Results are averaged over 12 judges and 8 severity-eligible defects on the 506 silver holdout.

| Aspect | Target | MCC | F1 | Precision | Recall |
|---|---|---|---|---|---|
| Geometry | Binary | 0.144 | 0.228 | 0.258 | 0.324 |
| Geometry | Severe | 0.137 | 0.145 | 0.114 | 0.420 |
| Texture | Binary | 0.081 | 0.401 | 0.513 | 0.408 |
| Texture | Severe | 0.044 | 0.122 | 0.081 | 0.441 |
| Overall | Binary | 0.121 | 0.293 | 0.354 | 0.355 |
| Overall | Severe | 0.102 | 0.136 | 0.102 | 0.428 |

- The text says a binary flag "fires on roughly nine-tenths of the blatant, human-flagged Major defects" (p. 20). The table's mean severe recall is 0.428, and the footnote says strong judges exceed the mean. The source does not reconcile the two figures.

### Baselines and modality ablation (Tables 11–12, pp. 22–23)

| Baseline | Expert Geo | Expert Tex | Silver Geo | Silver Tex |
|---|---|---|---|---|
| Full pipeline (Gemini 3.1 Pro, c004) | 0.298 [0.203, 0.391] | 0.386 [0.299, 0.477] | 0.206 [0.162, 0.246] | 0.168 [0.128, 0.210] |
| Image-only | 0.248 [0.139, 0.360] | 0.364 [0.265, 0.458] | 0.197 [0.156, 0.240] | 0.202 [0.163, 0.247] |
| Prompt-only | 0.096 [−0.010, 0.213] | 0.034 [−0.031, 0.100] | 0.054 [−0.012, 0.129] | 0.021 [−0.030, 0.065] |
| CLIP zero-shot (ViT-B-32) | 0.029 [−0.050, 0.108] | 0.047 [−0.074, 0.133] | -0.011 [−0.054, 0.033] | 0.011 [−0.023, 0.047] |
| Prevalence-matched random | 0.000 | -0.000 | 0.000 | 0.000 |
| Always-negative / Majority-class | 0.000 | 0.000 | 0.000 | 0.000 |

- "Prompt-only" means the text rubric with no image. "Image-only" means the images without the prompt line.
- The CLIP baseline uses per-defect contrastive templates with thresholds calibrated on the silver screening split (p. 21).

### Generator comparison (pp. 22–24, Fig. 19)
- **Design:** 462 paired common prompts. For each prompt, δ = rate_A − rate_B, tested with a paired t-test.
- **Humans:** the generators differ significantly on 6 of 9 defects.
- **Direction agreement with those 6 human gaps:**
  - 5/6 for GPT-5.4, GPT-5 Mini, GPT-4o, Gemini 2.5 Pro and Gemini 3.1 Flash-Lite.
  - 4/6 for Gemini 3.1 Pro.
  - 0/6 for Mistral Small, 1/6 for Claude Sonnet 4.6 and 2/6 for Qwen2.5-VL-7B.
- **Requiring significant (p < 0.05) and same direction:** GPT-5.4 4/6, Gemini 2.5 Pro 3/6, Flash-Lite and GPT-4o 2/6.
- **Spurious gaps:** Qwen2.5-VL-7B flags 3 of 9 defects as significant where humans find none (p. 23).

### Judge vs human (Table 14, p. 25; Fig. 25 p. 31)

| Evaluator | Geometry | Texture |
|---|---|---|
| Human expert (held-out expert vs other expert) | 0.519 | 0.312 |
| Best VLM, same target | 0.403 (Gemini 2.5 Pro) | 0.206 (Gemini 3.1 Flash-Lite) |
| Human silver LOO (1 vs majority of other 4, n=506) | 0.316 | 0.289 |
| Best VLM, same target | 0.259 (Gemini 3.1 Flash-Lite) | 0.219 (Gemini 3.1 Pro) |

- **Five-vote relabelling** lifted the human texture LOO from 0.215 to 0.289 (p. 25).
- **Percentile placement among individual silver labelers** (42 labelers, 32 anchors with ≥10 expert assets each):
  - The best VLMs sit near the 70th percentile on geometry and the 74th–77th on texture.
  - "no VLM reaches the top of the labeler distribution" (p. 28, Fig. 25).

## Limitations
- **Texture label-noise ceiling:** mean crowd agreement is 0.75–0.79 for texture vs 0.79–0.97 for geometry. VLM texture scores may be capped by label noise (p. 28).
- **Untested designs** (p. 28):
  - Separate per-view images, turntable video, multi-turn inspection.
  - CoT or rationale prompting.
  - Per-defect targeted prompts.
  - Lighting and background, which were never varied (pp. 9, 46).
- **Error attribution is unresolved:** the paper cannot tell whether an error comes from the render, perception, the prompt or label ambiguity (p. 28).
- **RGB confound:** humans labelled from textured views, so RGB's advantage may be alignment with the reference rather than necessity (pp. 12, 28–31).
- **Expert reference is small:** 129 assets with 2 experts each (p. 31).
- **Coverage:** a fixed generator pool and 12 VLM families. Transfer to new generators or future models is not guaranteed (p. 28).
- **Statistics and versions:** LR p-values are anti-conservative and are used only for ranking (p. 40). Hosted model snapshots drift (p. 46).
- **Output format:** judge outputs are binary only, with no probabilities, so the paper has no calibration curves (p. 20).

## Key terms
| Term | Definition |
|---|---|
| Silver labels | Per-defect majority of 5 trained vendor annotators (p. 6) |
| Expert labels | Two 3D artists who authored the rubric; agreement-only or union targets (p. 10, App. H) |
| c004 | 6 oblique RGB views in a 3×2 grid + Rubric-Guided Checklist prompt (p. 7, Table 16) |
| Macro MCC | Matthews correlation averaged over defects in an aspect; robust to imbalance (p. 10) |
| Partial pseudo-R² | McFadden R² drop when a factor family is removed (App. E) |
| Asset-cluster bootstrap | Resample whole assets so correlated cells move together (p. 40) |
| Major (Severe) | Optional per-defect human severity flag; severe = ≥3/5 marked (p. 20) |
| Leave-one-labeler-out (LOO) | Hold out one human, score them and VLMs vs the remaining majority (p. 25) |
| Over/undercall | Recall − precision > 0 / < 0 per defect (p. 20) |
| Randolph free-marginal κ | Prevalence-robust chance-corrected agreement (p. 46) |

## Relations to other work
- **GPTEval3D** (Wu et al. 2024b, "GPT-4V(ision) is a human-aligned evaluator for text-to-3D"): ablated a few judge inputs (views, RGB vs normals) to justify one setup. This paper makes the pipeline the object of a full factorial study (p. 5).
- **Eval3D** (Duggal et al., CVPR 2025, arXiv:2504.18509): interpretable inconsistency types.
- **Hi3DEval** (arXiv:2508.05609): part-level geometry and texture scoring.
- **T23D-CompBench** (Cui et al., arXiv:2509.23841): 12 sub-components.
- **DB-3DME** (Jia et al., CVPR 2026): 1–3 ordinal mesh ratings.
- **3DGen-Bench** (arXiv:2503.21745): crowd + expert votes, learned preference reward model.
- **GT23D-Bench** (arXiv:2412.09997): non-VLM metrics, motivated by GPT-scoring bias (pp. 4–5).
- **Judge reliability literature:** MT-Bench / Chatbot Arena (Zheng et al. 2023) and VQAScore (Lin et al. 2024) on position and verbosity bias and calibration; G-Eval (Liu et al. 2023).
- **Low-level visual perception:** Q-Bench (Wu et al. 2024a). **Binary step critique:** VISCO (Wu et al. 2025) (p. 4).
- **CLIP / LPIPS / FID** "are not designed for localized geometry/texture defects" (p. 4).
- **CoT for judgments** (Wei et al. 2022; Sprague et al. ICLR 2025, "To CoT or not to CoT") is listed as untested (p. 28).

## Practical takeaways for builders
- **Treat the judge as a measurement system.** Before trusting its numbers, measure it against human labels and against a held-out human. Report the human ceiling next to the judge (pp. 25, 31–32).
- **Spend effort on the model first.** The model gap (≈0.17 MCC) is about 10× the prompt gap (≈0.01). Re-validate the pipeline whenever you swap models, because factors interact with the model (Table 18, p. 14).
- **Cheap default render:** 6 oblique views (azimuths 45/135/225/315, plus top and bottom), RGB, in one grid image. Denser views and extra depth or normal channels did not help (pp. 14, 46).
- **Prompt for checklists, not scores:**
  - Use a rubric-guided per-defect checklist with named failure examples, emitted as JSON `{label: 0/1, evidence: "..."}` per defect.
  - Include explicit "do not mark" exclusions (pp. 37–39).
- **Texture is where judges and humans are least reliable.** Do not rely on a VLM alone for texture quality. Judges strongly undercall misplaced texture and noise/blur on silver (recall 0.19 and 0.31) (Table 9). Deterministic texture measurements fill exactly this gap.
- **Measure the image's contribution.** Image-only retains most signal, and prompt-only is near zero for texture. CLIP zero-shot is worthless for defects (Tables 11–12).
- **Binary flags catch severe defects but cannot grade them.** Add an explicit severity field if you need grading (p. 20).
- **Use the right statistics:** MCC for imbalanced binary labels, bootstrap CIs over assets (not cells), and paired bootstrap tests before declaring one configuration better (App. E–F).
- **Weak judges invent gaps.** A judge that cannot reproduce known human-significant differences should not rank variants (p. 23).

## Notable quotes
- "evaluating VLM judges is fundamentally a measurement problem, not simply a model benchmarking problem." (p. 1)
- "a low VLM–human agreement score may reflect limitations in the reference labels as well as in the judge." (p. 2)
- "There is no universally best pipeline setting: the same visual or prompt change can help one model and hurt another." (p. 14)
- "use the cheapest member of the near-optimal cluster: a compact six-view RGB turntable with a rubric-guided prompt—rather than as a globally optimal design." (pp. 14–16)
- "VLM judges reliably surface the defects humans consider serious, but a binary present/absent protocol cannot by itself grade severity" (p. 20)
- "judge rankings can inherit the biases of the reference labeling system." (p. 25)
- "VLM judges are therefore competitive with, but do not surpass, individual trained labelers" (p. 28)

## Source map
Note: the text was extracted with PyMuPDF because page rendering was unavailable. Figure *images* (Figs. 1, 5–30) were not viewed. Only their captions and the tabulated values were read.

| Section | PDF pages |
|---|---|
| Abstract, 1 Introduction | 1–2, 4 |
| Fig. 1 overview | 3 |
| 2 Related work | 4–5 |
| Table 1 accounting | 5 |
| 3 Task, taxonomy, labelers, splits (Fig. 2, Table 2) | 5–7 |
| Labeling UI (Fig. 3) | 7–8 |
| 4 Factorial framework, rendering, prompt schemas (Fig. 4, Table 3) | 7–9 |
| Model factor, metrics | 10 |
| 5 Screening, Eq. 1, factor importance (Figs. 5–10, Tables 4–5) | 10–16 |
| 5.5 TRELLIS transfer (Table 6, Figs. 11–13) | 16–18 |
| 6.1 Leaderboard (Table 7, Fig. 14), GPT-6 Astra (Table 8) | 18–19 |
| 6.2 Over/undercall (Fig. 15–16, Table 9) | 20–22 |
| 6.3 Severity (Table 10) | 20, 22 |
| 6.4 Baselines (Tables 11–12, Figs. 17–18) | 21–23 |
| 6.5 Generator comparison (Fig. 19) | 22–24 |
| 6.6 Reference transfer (Table 13, Figs. 20–22) | 24–28 |
| 7 Judge vs human (Table 14, Figs. 23–25) | 25–31 |
| 8 Limitations, 9 Conclusion | 28–32 |
| References | 32–34 |
| App. A–B taxonomy and 84-design grid (Tables 15–17) | 34–37 |
| App. C full geometry prompt | 37–39 |
| App. D effect sizes (Table 18, Fig. 26), E statistics | 40–41 |
| App. F config stability (Tables 19–20, Figs. 27–28) | 40–44 |
| App. G–H per-defect, label modes (Tables 21–23, Figs. 29–30) | 43–45 |
| App. I cost, J reproducibility (Table 24), model list (Table 25) | 45–47 |
