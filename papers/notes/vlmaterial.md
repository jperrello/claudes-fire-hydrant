---
slug: vlmaterial
title: "VLMaterial: Procedural Material Generation with Large Vision-Language Models"
authors: Beichen Li, Rundi Wu, Armando Solar-Lezama, Changxi Zheng, Liang Shi, Bernd Bickel, Wojciech Matusik (MIT CSAIL, Columbia University, ETH Zürich, Google Research)
venue_year: ICLR 2025 (arXiv:2501.18623v2, cs.CV, 18 Feb 2025)
pages: 21
tags: [procedural-materials, inverse-material-modeling, blender, shader-node-graph, vlm, llava, fine-tuning, data-augmentation, mcmc, style-loss, sliced-wasserstein, clip, user-study, 2afc]
one_line: Fine-tunes LLaVA-NeXT (LLaMA 3 8B) to write Blender Python programs that build a procedural shader node graph matching a single input image, trained on an open 550K-material dataset grown from 1,640 artist materials by LLM "crossover" plus parameter perturbation, with gradient-free MCMC parameter refinement against a VGG Gram style loss.
---

# VLMaterial: Procedural Material Generation with Large Vision-Language Models

> **TL;DR:** Blender procedural materials can be transpiled into ordinary Python (`bpy`) programs, so the authors fine-tune a pre-trained VLM (LLaVA-NeXT: CLIP ViT-L/14 + LLaMA 3 8B) to emit such a program from one image of a material on a flat surface (pp. 1, 3–5). Because only 1,640 usable artist materials exist after curation, they grow the dataset to >550K: GPT-4o-mini performs "genetic crossovers" of program pairs (50.4K new structures), then random node-parameter perturbation adds 10× more (pp. 4–5). The best of up to K=20 valid samples (out of N=50) is picked by style loss, then refined by a 200-iteration MCMC parameter search (pp. 6–7). It beats GPT-4o-mini, Conditional MatFormer, BlenderAlchemy and nearest-neighbour retrieval on most metrics (style loss, SWD, CLIP) on Blender, Substance and real-photo test sets (Table 1, p. 6), and a 2AFC study with 16 experts prefers it over BlenderAlchemy 91% (visual) and 94% (graph) of the time (Table 6, p. 21).

## Key facts
- **Task:** single image of a material on a flat surface → Blender Python function `shader_material(material)` that builds the node tree; rendered "under a point light source" (p. 3). Goal is "a close perceptual match with the input image instead of a pixel-perfect reproduction" (p. 4).
- **Raw data:** 3,663 free Blender materials = 2,411 BlenderKit + 60 Infinigen base materials + 1,192 from published Blender material packs (p. 4).
- **Curation:** DFS from the output node to prune dead nodes; drop graphs with >30 nodes; drop programs >2,048 tokens; drop degenerate renders; drop renders whose compressed JPEG is <12KB → **1,640** materials remain (pp. 4–5).
- **Augmentation:** 870 complex materials form the crossover pool; each pair yields "up to four valid programs out of 20 trials"; **50.4K** structurally distinct programs (>30×); then 10× parameter variations → **>550K** materials, ">330× the initial size" (p. 5).
- **Model:** LLaVA-NeXT, CLIP ViT/L-14 encoder, LLaMA 3 8B decoder, MLP projector (p. 5). LoRA r=8, α=32, dropout 0.05 on all attention linear layers + MLP projector trainable = 40M params; AdamW lr 1e-4, cosine, 3% warmup; BF16, FlashAttention-2, DeepSpeed ZeRO-3, 8× H100 80GB, batch 32, 5 epochs over three days (p. 16).
- **Post-optimization:** MCMC local parameter search, N_iters = 200, p_acc = 0.05; each iteration perturbs 10% of parameters, ±20% ranges, categorical resample prob 0.2 (pp. 6, 16).
- **Metrics:** style loss (L1 of VGG Gram matrices + 0.1 × L1 of 16×16 downsampled images), SWD, CLIP cosine similarity, program correctness k/n (pp. 7–8).
- **Headline (Table 1, before post-opt, p. 6):** Blender style 0.019 / SWD 1.760 / CLIP 0.856 / correctness 0.911; Substance 0.026 / 2.283 / 0.762 / 0.890; Real 0.025 / 2.417 / 0.722 / 0.870.
- **With MCMC post-opt (Table 2, p. 8):** Blender 0.015 / 1.701 / 0.851; Substance 0.020 / 2.184 / 0.748; Real 0.018 / 2.309 / 0.732.
- **User study:** 16 responses (8 professional Blender-material artists, 8 researchers), 12 test images (4 per set); usability 6.8 ± 1.3 vs BlenderAlchemy 4.2 ± 1.7 on a 1–10 scale (p. 21).
- **Release:** dataset and code at https://github.com/mit-gfx/VLMaterial, "the first open-source procedural material dataset in Blender" (p. 2).

## Problem & motivation
- Image-based materials (albedo/normal/roughness maps) "are not easily editable and are limited by the image resolution"; procedural node graphs are "interpretable, controllable, and resolution-independent" (p. 1).
- Complex graphs "can contain dozens of nodes, which requires professional skills and significant effort to create manually", motivating inverse procedural material modeling (p. 1).
- Prior work either optimises parameters of a retrieved artist graph (Hu 2019, MATch, Hu 2022a/b, Li 2023) or trains custom transformers from scratch (MatFormer, Conditional MatFormer) on proprietary Substance data that cannot be released (pp. 1–2, 4).
- Zero-shot commercial VLMs "struggle on this task" because procedural material programs "are domain-specific and underrepresented in the training data" (p. 1); GPT-4o-mini program correctness is only 0.227–0.294 (Table 1, p. 6).
- Blender materials have no differentiable counterpart, and training differentiable proxies "for hundreds of built-in and custom node types" is not feasible, so gradient-based refinement used in Substance work is unavailable (p. 5).

## Core contributions
1. **Programs-as-code formulation:** transpile Blender node graphs to standard Python and fine-tune an off-the-shelf VLM to generate them, instead of a custom graph transformer (pp. 1, 3).
2. **Open dataset:** >550K Blender procedural material image–program pairs from 1,640 curated artist materials (pp. 2, 4–5, 9).
3. **Two-level augmentation:** LLM-driven program "crossover" for graph-structure diversity (FunSearch-inspired) plus type-aware parameter perturbation (pp. 2, 5, 15–16).
4. **Gradient-free MCMC post-optimization** of node parameters against a perceptual loss, usable on non-differentiable Blender graphs (pp. 5–6, 16).
5. **Evaluation** on in-distribution Blender, out-of-distribution Substance and real-photo sets with style loss, SWD, CLIP, correctness, plus an expert 2AFC/usability study (pp. 6–8, 21).

## Method

### Procedural materials as programs (p. 3)
- Material M ≡ DAG G=(V,E); each node is an operator $x^+_{out} = f(x^*_{in}, \phi)$ with heterogeneous parameters $\phi$, continuous (floats, vectors, colors, color ramps) or discrete (ints, categories, Booleans) (p. 3).
- Blender node families: texture nodes (bricks, checker, Voronoi, fractal noise), shader nodes (roughness, normals, metallicity), converter nodes (color mapping, math) (p. 3).
- Node groups (macro-nodes) let sophisticated appearances use compact graphs (p. 3).
- Pipeline (Fig. 2, p. 4): image → VLM → Python code → execute in Blender → shader node graph → render → output image.

### Rendering setup for comparison
- The input is "an input image capturing the material appearance on a flat surface"; the executed graph "is rendered into the output image under a point light source" (p. 3).
- GPT-4o-mini prompt: "match the appearance of the image when rendered on a flat surface" (p. 17).
- Observed in Fig. 3 (p. 7) and Fig. 5 (p. 18): square, head-on views of a flat plane with a centred specular hotspot that falls off toward the corners (flash-style lighting, as in the MATch/PhotoMat real captures they test on).
- **Not stated in the paper:** render resolution, camera FOV/distance, light intensity, render engine (Cycles vs EEVEE), sample count, colour management. Code targets Blender 3.3 (pp. 15, 17).

### Dataset curation (p. 4)
- **Node graph clean-up:** DFS from the material output node; drop materials without a valid output or with >30 nodes; each node group is a custom node type keyed by functional signature; smallest node groups are iteratively expanded inline until the size limit, so the VLM need not memorise too many custom types.
- **Program validation:** transpile and render; drop code >2,048 tokens and degenerate renders ("empty images, uniform colors, or textures lacking meaningful spatial features").
- **JPEG-size complexity heuristic:** "most materials below 12KB exhibit undesirable texture quality", so 12KB compressed JPEG is the discard threshold (p. 4). The same 12KB test defines a "valid" generated program at evaluation (p. 7).

### Graph-structure augmentation (pp. 5, 15)
- Pool of 870 hand-selected "complex materials with rich texture detail".
- Random pairs given to GPT-4o-mini, prompted to write `shader_material` "based on the provided functions" (crossover). Rules: ≤30 nodes; "Only use node types and parameter fields referenced in the provided functions"; executable in Blender 3.3; "complex and semantically meaningful appearances. Avoid generating materials that lack structure or look too similar to the provided examples"; code only (p. 15).
- Valid outputs return to the pool (evolutionary loop); up to 4 valid out of 20 trials per pair; 50.4K programs (p. 5).

### Parameter augmentation (pp. 15–16)
- Sampled: unoccupied input/output sockets with default values (e.g. Principled BSDF colour input) and node attributes (math op type, colour-ramp interpolation) (p. 15).
- **Continuous:** uniform in intersection of feasible range (node definition + dataset statistics) and ±25% of the initial value; minimum absolute interval ±0.05; vector elements independent (p. 16).
- **Colours:** sampled in HSV; hue uniform over the full [0,1]; S and V within ±0.5 (p. 16).
- **Integers:** treated as continuous then rounded. **Categorical/Boolean:** resampled uniformly with probability 0.25 (p. 16).
- Default-valued parameters are perturbed with probability 0.2 only, to keep code short; if >2,048 tokens, random parameters reset to defaults; result must pass validation (p. 16).
- Produces 10× variants (p. 5).

### VLM fine-tuning (pp. 5, 16)
- Prompt: `<image> Write a Python function with Blender API to create a material node graph for this image.` (p. 16).
- Hyper-parameters as in Key facts.

### MCMC post-optimization (Algorithm 1, pp. 5–6, 16)
- Loss $L(I, \tilde I)$ = perceptual loss between input and render $\tilde I = R(\tilde M)$ (p. 6). The text links the classic Gram-of-VGG loss (Gatys 2015) to prior Substance post-opt work (p. 5); the MCMC itself is stated only as "the perceptual loss function".
- Loop: sample M's parameters → render → if l' < l accept; else accept with p_acc; keep best-so-far M*, l* (Alg. 1, p. 5).
- N_iters = 200, p_acc = 0.05 (p. 6). Note: a fixed acceptance probability, not a Metropolis ratio or temperature schedule.
- Proposal (p. 16): same sampler as augmentation but only 10% of parameters per iteration; relative interval ±20% "including colors"; categorical probability 0.2; no program-length limit, so default-valued parameters are not treated differently. "These practices prompt the MCMC algorithm to make smaller steps in each iteration".
- Effect: "refines the overall color and spatial structures" for programs "with sufficient capacity to represent the input image" (p. 9).

## Experiments & results

### Setup (pp. 6–8)
- **Test sets:** 44 held-out Blender materials (pre-augmentation split); 64 Substance materials sampled from Hu et al. 2023's evaluation set; 64 real smartphone photos from Shi et al. 2020 and Zhou et al. 2023 (p. 6). Substance is treated as harder OOD because its graph system "is more expressive than Blender" (p. 6).
- **Baselines:** GPT-4o-mini (prompt p. 17); nearest-neighbour retrieval by style loss over the original training set; Conditional MatFormer (446K Substance programs, run by its authors); BlenderAlchemy initialised from the NN result, using GPT-4o-mini (p. 6). No post-opt for any method in Table 1.
- **Protocol:** sample up to N programs, stop at K valid, choose the lowest style loss; N=50, K=20 (p. 7); tighter budget N=20, K=4 in Table 3 (p. 20).
- **Metrics (p. 7):**
  - Style loss: "the L1 difference of Gram matrices of VGG features (Gatys et al., 2015) plus the L1 difference of 16 × 16 downsampled images (weighted by 0.1)", following Hu et al. 2023. VGG variant, layers and per-layer weights are **not given**.
  - SWD (Bonneel et al. 2015), "demonstrated for neural texture synthesis (Heitz et al., 2021)". Number of projections and feature space are **not given**.
  - CLIP cosine similarity "measures the semantic difference of textures as a complement" (p. 8). CLIP model variant not given.
  - Program correctness = k/n, fraction of valid predictions (p. 8).

### Table 1: main comparison, N=50/K=20, no post-opt (p. 6)

| Dataset | Method | Style ↓ | SWD ↓ | CLIP ↑ | Correct ↑ |
|---|---|---|---|---|---|
| Blender | GPT-4o-mini | 0.041 | 3.478 | 0.728 | 0.294 |
| Blender | Cond. MatFormer | 0.034 | 2.828 | 0.686 | — |
| Blender | BlenderAlchemy | 0.027 | 2.381 | 0.777 | — |
| Blender | Nearest Neighbor | 0.026 | 2.123 | 0.778 | — |
| Blender | **Ours** | **0.019** | **1.760** | **0.856** | **0.911** |
| Substance | GPT-4o-mini | 0.039 | 3.722 | 0.680 | 0.227 |
| Substance | Cond. MatFormer | 0.033 | 2.366 | 0.736 | — |
| Substance | BlenderAlchemy | 0.029 | 2.727 | 0.690 | — |
| Substance | Nearest Neighbor | 0.027 | 2.546 | 0.720 | — |
| Substance | **Ours** | **0.026** | **2.283** | **0.762** | **0.890** |
| Real | GPT-4o-mini | 0.035 | 4.252 | 0.642 | 0.248 |
| Real | Cond. MatFormer | 0.028 | 2.872 | 0.684 | — |
| Real | BlenderAlchemy | 0.025 | 2.682 | 0.700 | — |
| Real | Nearest Neighbor | **0.021** | 2.487 | 0.700 | — |
| Real | **Ours** | 0.025 | **2.417** | **0.722** | **0.870** |

On real images NN retrieval has the lowest style loss (0.021 vs 0.025), so "outperforms the baselines on all three test datasets" (p. 8) holds on SWD/CLIP but not on style loss for that set. The authors note NN "obtains competitive quantitative scores … However, most retrieved materials are visually sub-optimal" (p. 8).

### Table 2: ablation (p. 8)

| Dataset | Variant | Style ↓ | SWD ↓ | CLIP ↑ | Correct ↑ |
|---|---|---|---|---|---|
| Blender | − structure aug. | 0.032 | 2.757 | 0.750 | 0.603 |
| Blender | − parameter aug. | 0.022 | 1.965 | 0.839 | 0.897 |
| Blender | Ours | 0.019 | 1.760 | 0.856 | 0.911 |
| Blender | + post opt. | 0.015 | 1.701 | 0.851 | — |
| Substance | − structure aug. | 0.033 | 3.084 | 0.727 | 0.487 |
| Substance | − parameter aug. | 0.030 | 2.482 | 0.744 | 0.767 |
| Substance | Ours | 0.026 | 2.283 | 0.762 | 0.890 |
| Substance | + post opt. | 0.020 | 2.184 | 0.748 | — |
| Real | − structure aug. | 0.030 | 3.308 | 0.688 | 0.342 |
| Real | − parameter aug. | 0.028 | 2.682 | 0.707 | 0.713 |
| Real | Ours | 0.025 | 2.417 | 0.722 | 0.870 |
| Real | + post opt. | 0.018 | 2.309 | 0.732 | — |

- "− parameter aug." removes parameter augmentation; "− structure aug." "further removes" structure augmentation (p. 8 caption).
- "structure augmentation guides the model to predict more accurate texture patterns, while parameter augmentation enhances the matching of color and other appearance details" (p. 8).
- MCMC post-opt lowers style loss by 21–28% and SWD by 3.5–4.5% on all sets, but CLIP drops slightly on Blender (0.856→0.851) and Substance (0.762→0.748): optimising the style loss does not strictly improve the semantic metric (p. 8).

### Table 3: constrained budget N=20, K=4 (p. 20)

| Dataset | Method | Style ↓ | SWD ↓ | CLIP ↑ | Correct ↑ |
|---|---|---|---|---|---|
| Blender | GPT-4o-mini | 0.044 | 3.618 | 0.716 | 0.343 |
| Blender | Cond. MatFormer | 0.042 | 3.019 | 0.682 | — |
| Blender | BlenderAlchemy | 0.027 | 2.381 | 0.777 | — |
| Blender | Nearest Neighbor | 0.026 | 2.123 | 0.778 | — |
| Blender | Ours | 0.025 | 1.978 | 0.833 | 0.926 |
| Substance | GPT-4o-mini | 0.042 | 3.799 | 0.678 | 0.234 |
| Substance | Cond. MatFormer | 0.040 | 2.281 | 0.742 | — |
| Substance | BlenderAlchemy | 0.029 | 2.727 | 0.690 | — |
| Substance | Nearest Neighbor | 0.027 | 2.546 | 0.720 | — |
| Substance | Ours | 0.031 | 2.431 | 0.750 | 0.926 |
| Real | GPT-4o-mini | 0.040 | 4.369 | 0.636 | 0.241 |
| Real | Cond. MatFormer | 0.037 | 2.869 | 0.690 | — |
| Real | BlenderAlchemy | 0.025 | 2.682 | 0.700 | — |
| Real | Nearest Neighbor | 0.021 | 2.487 | 0.700 | — |
| Real | Ours | 0.030 | 2.566 | 0.716 | 0.880 |

BlenderAlchemy and NN rows copied from Table 1 (caption, p. 20). Under the tight budget the method loses its style-loss lead on Substance and Real; "Our method is affected by the variance in token predictions" (p. 17).

### Table 4: inference time (p. 20)

| Method | Avg. time (s) | #Samples | Per sample (s) |
|---|---|---|---|
| GPT-4o-mini | 7.5 | 20 | 0.38 |
| Cond. MatFormer | 4.1 | 20 | 0.21 |
| BlenderAlchemy | 252.4 | 32 | 7.89 |
| Ours | 47.9 | 20 | 2.40 |

Ours and MatFormer timed on one H100; others on an AMD Ryzen 7 5800X with parallel OpenAI requests (pp. 17, 19). MatFormer "even after selecting the top-5 graphs from 150 random samples" still needs costly post-opt (p. 19).

### Complexity analysis (Fig. 8, p. 20)
- Style loss and correctness are comparable for moderate complexity; both are worse for materials with fewer than 4 nodes ("invalid or suboptimal choices of custom node groups"); correctness declines above 22 nodes or 2,000 tokens.

### User study (Appendix C, Tables 5–6, p. 21)
- Participants: 16 responses, 8 professional artists specialising in Blender material graphs + 8 domain researchers.
- Stimuli: 12 randomly selected test images (4 per test set), VLMaterial vs BlenderAlchemy.
- Three items per comparison:
  1. **Visual quality 2AFC:** "which method ("A" or "B") produces a better visual match with the input image", results randomly shuffled to conceal source.
  2. **Node graph quality 2AFC:** snapshot of each node graph; "which graph requires simpler user post-editing to match the input image".
  3. **Usability rating 1–10** with anchors: 1 "Barely useful. It is better to create the material manually."; 4 "Partially reusable as a template. Many sections need to be reworked."; 7 "A good starting point, requiring careful but not too cumbersome post-editing."; 10 "An ideal solution. Very few edits are necessary." Intermediate ratings sit between adjacent anchors (Table 5).

| | Blender | Substance | Real | Average |
|---|---|---|---|---|
| Visual quality pref. (ours) | 92% | 95% | 86% | 91% |
| Node graph pref. (ours) | 92% | 91% | 98% | 94% |
| Usability, BlenderAlchemy | 4.1 ± 1.7 | 3.9 ± 1.9 | 4.5 ± 1.5 | 4.2 ± 1.7 |
| Usability, ours | 7.9 ± 1.2 | 5.6 ± 1.7 | 6.9 ± 1.0 | 6.8 ± 1.3 |

## Limitations
- Expressiveness ceiling: failure cases where "the intricate texture pattern of the input image exceeds the expressiveness of existing Blender node types … within a reasonable node graph size (e.g., we use a limit of 30 nodes)" (p. 9; Fig. 7, p. 19).
- Sample variance: under N=20/K=4 the method falls behind NN/BlenderAlchemy on style loss for Substance and Real (Table 3, p. 20).
- Correctness drops for >22 nodes / >2,000 tokens, and for <4-node materials (p. 20).
- Only a perceptual (not pixel) match is targeted (p. 4); quantitative metrics can disagree with visual judgement (NN scores well but looks "sub-optimal", p. 8).
- Rendering protocol details (resolution, light, engine) and metric internals (VGG layers, SWD projections, CLIP model) are not specified, which limits reproduction from the paper alone.
- Small user study (16 responses, 12 images) against a single baseline (p. 21).
- **Future work (p. 9):** larger artist node-group libraries; bigger graph/context limits; a compact DSL with an inference-time syntax checker to guarantee validity; RL fine-tuning with an image-space reward (citing Li et al. 2024a); CoT-capable LLMs for augmentation.

## Key terms
| Term | Definition |
|---|---|
| Procedural material | A DAG of parameterised texture-generator / filter nodes producing shading-model inputs (p. 3). |
| Node group | A user-packaged subgraph used as a custom macro-node (p. 3). |
| Inverse procedural material modeling | Finding a procedural material that matches a captured or rendered image (p. 1). |
| Transpile | Convert a Blender node graph into an equivalent standalone `bpy` Python program (pp. 1, 4). |
| Graph-structure augmentation | LLM "genetic crossover" of two programs into a new one, FunSearch-style (p. 5). |
| Parameter augmentation | Type-aware random perturbation of node parameters around their initial values (pp. 15–16). |
| JPEG-size heuristic | Compressed JPEG size of the render as a texture-complexity proxy; <12KB = degenerate (p. 4). |
| Style loss | L1 between VGG-feature Gram matrices + 0.1 × L1 of 16×16 downsampled images (p. 7). |
| SWD | Sliced Wasserstein distance, an optimal-transport distance between image feature distributions (p. 7). |
| Program correctness | k/n, the fraction of sampled programs that execute and pass the 12KB render check (p. 8). |
| MCMC post-optimization | Gradient-free stochastic local parameter search with a fixed worse-acceptance probability (pp. 5–6). |
| 2AFC | Two-alternative forced choice, blind A/B preference (p. 21). |

## Relations to other work
- **Parameter-fitting on fixed graphs:** Hu et al. 2019 (per-graph CNN regression), MATch (Shi et al. 2020, differentiable Substance graphs), Hu et al. 2022a (differentiable proxies), Li et al. 2023 (proxy-free mixed-integer optimisation), Hu et al. 2022b (p. 2). VLMaterial replaces their gradient post-opt with MCMC because Blender graphs are not differentiable (p. 5).
- **Graph generation:** MatFormer (Guerrero et al. 2022), Conditional MatFormer (Hu et al. 2023), RL fine-tuning (Li et al. 2024a) (p. 2). Evaluation protocol and style loss follow Hu et al. 2023 (p. 7).
- **LLM procedural modelling:** 3D-GPT, BlenderAlchemy (zero-shot VLM edit loop), Holodeck, L3GO (p. 3). BlenderAlchemy is the main user-study baseline.
- **Program synthesis:** FunSearch inspires the evolutionary crossover (p. 2); stochastic superoptimisation (Schkufza 2013) inspires MCMC over programs (p. 6).
- **Texture metrics:** Gatys 2015 Gram loss; Heitz et al. 2021 sliced-Wasserstein texture loss; Bonneel et al. 2015 sliced/Radon Wasserstein (p. 7).
- **Image-based SVBRDF capture** (Deschaintre 2018, MaterialGAN, PhotoMat, TileGen, ControlMat, MatFuse…) is the contrasting texture-map line (p. 2); real test photos come from MATch and PhotoMat (p. 6).
- Cited by 3DCodeVerse as a graphics/materials-only code dataset (see `3dcodeverse.md`).

## Practical takeaways for builders
- **Treat a material as a short program** (≤30 nodes, ≤2,048 tokens) so it stays editable and machine-searchable (pp. 4, 15).
- **Compare materials on a fixed flat-plane render** under a single point light, then use a texture statistic, not pixel error, because tiling/phase will never align (pp. 3–4, 7).
- **Use at least two distance metrics plus a semantic one:** style loss and SWD, with CLIP as a check; optimising one (style) can slightly worsen another (CLIP) (Table 2, p. 8).
- **Cheap degeneracy gate:** a render's compressed JPEG size flags flat/featureless materials (12KB in their setup, p. 4). Calibrate the threshold to your own resolution and quality.
- **Gradient-free tuning works:** 200 MCMC iterations, 10% of parameters perturbed per step at ±20%, worse moves accepted at 5%, keep best-so-far. This cut style loss 21–28% (pp. 6, 8, 16).
- **Perturb colours in HSV**, with a minimum absolute step (±0.05) so small values still move (p. 16).
- **Best-of-N with a metric:** sample many candidates and select by style loss; larger N/K matters (Table 1 vs Table 3).
- **Human check:** blind, shuffled 2AFC plus an anchored 1–10 usability scale (pp. 21).
- **Nearest-neighbour retrieval is a strong baseline** on the metric even when it looks wrong; always eyeball metric winners (p. 8).

## Notable quotes
- "we aim to achieve a close perceptual match with the input image instead of a pixel-perfect reproduction." (p. 4)
- "We heuristically measure the complexity of a material using the compressed JPEG file size of its rendered image." (p. 4)
- "we compute the style loss using the L1 difference of Gram matrices of VGG features (Gatys et al., 2015) plus the L1 difference of 16 × 16 downsampled images (weighted by 0.1)." (p. 7)
- "Blender procedural materials currently do not have differentiable counterparts, nor is it feasible to train individual differentiable proxies (Hu et al., 2022a) for hundreds of built-in and custom node types." (p. 5)
- "We run MCMC sampling for each predicted material for Niters = 200 iterations, accepting a worse sample in each iteration at a small probability pacc = 0.05." (p. 6)
- "Nearest neighbor retrieval obtains competitive quantitative scores … However, most retrieved materials are visually sub-optimal against the input." (p. 8)

## Source map
| Section | PDF pages |
|---|---|
| Title, abstract, 1 Introduction | 1–2 |
| Fig. 1 (applied materials, editing) | 2 |
| 2 Related work | 2–3 |
| 3 Background (material graphs) | 3 |
| 4 Method, Fig. 2 workflow | 3–4 |
| 4.1 Data collection and curation | 4 |
| 4.2 Data augmentation, Algorithm 1 | 4–5 |
| 4.3 VLM fine-tuning, 4.4 Post-optimization | 5–6 |
| Table 1 (main results) | 6 |
| 5.1 Evaluation setup, metrics, Fig. 3 | 6–8 |
| Table 2 (ablation), 5.2 Results, 5.3 Ablation | 8 |
| Fig. 4, 6 Discussion and conclusion | 9 |
| References | 10–14 |
| A.1 Augmentation prompt and sampler | 15–16 |
| A.2 Fine-tuning details, A.3 Post-opt sampler | 16 |
| A.4 Evaluation prompt, B Additional results | 17 |
| Fig. 5 (more comparisons) | 18 |
| Fig. 6 (ablation), Fig. 7 (failures), timing notes | 19 |
| Table 3 (budget), Table 4 (time), Fig. 8 (complexity) | 20 |
| C User study, Tables 5–6 | 21 |
