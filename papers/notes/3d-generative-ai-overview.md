---
slug: 3d-generative-ai-overview
title: "Progress and Prospects in 3D Generative AI: A Technical Overview including 3D Human"
authors: Song Bai (University of California, Riverside; corresponding), Jie Li (Qiniu)
venue_year: arXiv preprint (arXiv:2401.02620v1, cs.AI), 5 Jan 2024
pages: 13
tags: [survey, 3d-generation, text-to-3d, image-to-3d, multi-view-diffusion, score-distillation, nerf, 3d-gaussian-splatting, 3d-humans, smpl, smpl-x, avatars, scene-generation, motion-synthesis, evaluation-metrics]
one_line: An informal two-author survey of 3D generative AI papers from mostly the second half of 2023, covering single objects (iterative SDS methods vs fast single-step multi-view methods), 3D humans built on SMPL/SMPL-X priors, scene generation and text-to-motion, and concluding that multi-view consistency is the main open problem and that the field lacks trusted metrics and relies on blind user tests.
---

# Progress and Prospects in 3D Generative AI: A Technical Overview including 3D Human

> **TL;DR:** A short, descriptive survey (10 pages of text, 80 references) of 3D generation work from 2023. Objects: most methods generate multi-view images with 2D diffusion and lift them to 3D with NeRF or 3DGS, either by slow iterative score distillation (SDS, "over an hour per model") or by fast single-step multi-view networks ("within a minute", but coarse, ~128³–256³). Humans: methods start from the SMPL / SMPL-X parametric body rather than from noise, which makes shape control and animation easier; HumanNorm's low-to-high-frequency progressive geometry is singled out as the best quality. Scenes (PERF, ZeroNVS, LucidDreamer, SceneDreamer, EXIM) lag behind objects for lack of data. Motion: LLM / Transformer + VQ-VAE and diffusion methods, with foot sliding and penetration as open problems. The discussion says "maintaining sufficient consistency across multiple images remains the biggest challenge" and that the field "still lack[s] a precise metrics", relying on blind user tests (pp. 1–10). **Quality caveat:** this is an informal overview with first-person asides, no taxonomy table or quantitative comparison, several factual slips and no conclusion section; use it as a reading list, not as evidence.

## Key facts
- **Scope:** "relevant papers published mostly during the latter half year of 2023", ordered objects → humans → (scenes) → motion (p. 1). 80 references (pp. 11–13).
- **Two families of multi-view → 3D object methods** (p. 2):
  - *Iterative refinement*, usually with Score Distillation Sampling (SDS), "usually requiring over an hour per model": MVDream, SweetDreamer, GaussianDreamer.
  - *Single-step multi-view generation then fitting*, "typically complete each model within a minute" but "lower-quality models, with resolutions around 128 to 256 cubed": One-2-3-45++, Instant3D, Wonder3D, Consistent-1-to-3, ZeroNVS. Often via tri-planes (EG3D, HexPlane, K-Planes).
- **Speed and cost anchors** (pp. 3–5):
  - Direct2.5: ~10 s on an A100, in four steps (multi-view normal diffusion ~2.5 s; space carving + marching cubes, ~200 optimisation steps, ~3.3 s; 4× super-resolution of 4 views ~2.5 s; texturing).
  - Wonder3D: 2–3 min per inference; trained on Objaverse's LVIS subset, tested on Google Scanned Objects; Chamfer distance and volume IoU plus PSNR/SSIM/LPIPS.
  - RichDreamer: highest quality and best CLIP/user-study scores, at 12,654 A100-80G GPU hours of training.
  - DreamWaltz: ~1 h per avatar on an RTX 3090, then 3 s per animation frame. HumanNorm: 2 h on an RTX 3090, 1024×1024 output. Chupa: 3 min on an RTX 3090 vs 3 h for AvatarCLIP.
- **Data gap** (p. 2): Objaverse-XL "over 10.2 million objects" vs text-image data in the billions; a previous-year text-3D pair dataset of 818k entries (uncited).
- **Human prior** (p. 5): SMPL / SMPL-X = mesh + movable skeleton rig + blended shapes and poses; a neutral body that removes many training steps "that would otherwise start from gaussian noise"; exports NPZ / PKL, works with Unity and Blender.
- **Coarse to fine** (p. 5): HumanNorm's "Progressive Geometry Generation, initially focusing on low-frequency components and gradually lifting the mask onto high-frequency components", plus coarse-to-fine texture generation.
- **Open problems** (pp. 9–10): multi-view consistency ("the biggest challenge"); scarce 3D and especially scene datasets; motion foot sliding and penetration; no precise metric, so "many papers relying on blind user tests".
- **Proposed user-perspective criteria** (p. 10): generalisation, 3D model precision, 3D texture detail, "the proportion of factual errors noticeable to the human eye", and understanding of the input text or images.

## Problem & motivation
- 3D generation grew quickly in 2023 after the earlier survey "Generative AI meets 3D" [3]: high-precision tools (MVDream, RichDreamer) and very fast ones (Direct2.5) appeared (p. 1).
- Drivers named in the abstract (p. 1): better Stable Diffusion fidelity, control methods for multi-view consistency, realistic body models (SMPL-X), neural scene representations (NeRF, 3DGS), and LLMs that map text to motion.
- NeRF / 3DGS are framed as better suited to AI training than meshes and point clouds because they need only images and camera parameters (p. 1).

## Core contributions
1. A narrative overview of 2023 3D object generation methods with per-paper descriptions, timings and metrics (Sec. 2.1, pp. 2–5).
2. A section on 3D human generation, split into iterative and non-iterative (avatar) methods, built around SMPL / SMPL-X priors (Sec. 2.2, pp. 5–6).
3. Short sections on scene generation and human motion synthesis (Secs. 2.3–2.4, pp. 6–9).
4. A discussion of rendering advances, fidelity problems, metrics and applications (Sec. 3, pp. 9–10).
- There is no new method, dataset, benchmark or experiment. The promised "conclusive summary and a vision for the future" (abstract, p. 1) is only the discussion; the paper has no conclusion section.

## Method
This is a survey; the "method" content is what it reports about other work.

### 2.1 Single 3D object generation (pp. 2–5)
- **Direct 3D generators:** Point-E (point-cloud diffusion); EXIM (diffusion in the wavelet domain with biorthogonal wavelet filters) (p. 2).
- **Multi-view → 3D** is the dominant approach: generate views with 2D diffusion, then fit NeRF or 3DGS (p. 2).
- **Backgrounds are a weakness:** most methods need the object segmented first to avoid wrong depth; ZeroNVS uses DDIM to make the surrounding scene more consistent (pp. 2–3).
- **One-2-3-45 / One-2-3-45++:** multiple views of one object on a single image via reference attention (as in ControlNet) and a CLIP image embedding as global condition; Stable Diffusion 2 fine-tuned on Objaverse; a 3D diffusion step produces a voxel grid. Reported better F-score, CLIP similarity, user preference and time (p. 3). (The survey calls them text-to-3D; the cited titles are single-image-to-3D.)
- **Direct2.5:** four timed steps totalling ~10 s (above); multi-view diffusion with self-attention and DDIM; texturing via [32] (p. 3).
- **Wonder3D:** multi-view and cross-domain attention in diffusion, an updated loss for detail (p. 3).
- **MVDream:** multi-view diffusion with attention in the UNet; camera parameters encoded by an MLP and embedded into the time dimension ("more robust" than the text dimension); first trained on 3D data to produce four views, then used for SDS; DreamBooth for extra views (pp. 3–4).
- **RichDreamer:** LAION data; an albedo diffusion model and a normal-depth diffusion model; normals "more precise in 3D than the depth map"; differentiable rasterisation + SDS (p. 4).
- **DN2N:** text-driven editing of 3D scenes with a generalisable NeRF and cross-view regularisation, no per-scene retraining (p. 4).
- **Texture remark** (p. 4): "in traditional 3D game and animation production, texture mapping was a critical consideration. However, with 2D Diffusion technology used into 3D objects generation, this issue has been largely mitigated", though "finetuned texture modification remains essential for detailed application control".
- **Consistency toolbox** (p. 4): DreamBooth, LoRA, self-attention, CLIP embedding, Zero123, ControlNet; Stable Video Diffusion (multi-angle video from one image); Zero123 / Stable Zero123 add a two-degree-of-freedom rotation to the CLIP embedding (pp. 4–5).

### 2.2 3D human model generation (pp. 5–6)
- Humans are harder: faces, clothing, and they must be animatable. SMPL / SMPL-X are the standard prior (p. 5).
- The authors write that they "haven't encountered any research papers in 3D human generation that excellently handle both human models and motions simultaneously" (p. 5).
- **Iterative:** DreamWaltz (SMPL skeleton + multi-view images into ControlNet, SDS; no comparative metrics but best user study among avatar methods); HumanNorm (separate depth-adapted and normal-adapted diffusion, DMTet mesh, low → high-frequency progressive geometry, SDS on normal and depth, coarse-to-fine texture against oversaturation); also TADA, TeCH, DreamAvatar (p. 5).
- **Non-iterative:** GTA (single image → 3D human via tri-planes and a learnable query embedding with cross-attention; Chamfer, P2S, normal and PSNR metrics); Chupa (SMPL-X + Stable Diffusion: front image from text or noise, front/back normal maps by latent diffusion, Neural Deferred Shading reconstruction, SDEdit fixes over 36 views; "classified as a non-iterative method due to its relatively few modifications"); AvatarCraft; DreamHuman (NeRF, imGHUM body base, "semantic zooming" on face and hands, many losses); one-shot implicit animatable avatars (pp. 5–6).

### 2.3 3D scene generation (pp. 6–7)
- Less progress than objects (p. 6).
- **PERF:** 3D scene from one panorama; collaborative RGBD inpainting + progressive inpainting-and-erasing. The survey adds, without evidence, "Maybe due to the lack of training data, its text to 3D scene will result in jagged edge in many places" (pp. 6–7). (See the `perf` note in this knowledge base.)
- **ZeroNVS:** 360° view synthesis of objects and scenes from one image; trained on CO3D, RealEstate10K and ACID; "SDS anchoring" with DDIM-sampled anchor views against SDS's monotonous backgrounds (p. 7).
- **EXIM:** explicit (wavelet) + implicit stages, ShapeNet furniture for living rooms / kitchens; high-fidelity shapes, limited generalisation (pp. 6–7).
- **LucidDreamer:** 2D diffusion outpainting; "only 2.5D" but works well with 3DGS (p. 6).
- **SceneDreamer:** unbounded 3D landscapes from 2D image collections without 3D annotations; bird's-eye-view representation (elevation + semantics), semantic-aware neural hash grid, style-based volumetric renderer (pp. 6–7).

### 2.4 Human motion synthesis (pp. 7–9)
- **DIMOS:** motion to marked points and sitting / lying / standing, with object interaction via COINS; 0.99 foot-ground contact vs GAMMA; needs a pre-built scene; minor object penetration (p. 7).
- **Story2Motion:** an LLM scheduler turns a story into (text, position, duration) items; motions are retrieved from a database and blended, walking fills gaps; scene semantics must be supplied (pp. 7–8).
- **HumanTOMATO, T2M-GPT:** Transformer + VQ-VAE; EMA and code reset against codebook collapse; sequence corruption against train / inference mismatch (p. 8).
- **Plan, Posture and Go; InsActor:** diffusion-based; GPT-3.5 expands the prompt into poses, diffusion proposes postures, "go-diffuser" fills transitions (p. 8).
- **Human-object interaction:** IMoS (contact points imperfect), InterDiff (fewer clipping cases), CHORE (per-frame, loses temporal consistency) (pp. 8–9).

## Experiments & results
- None of its own. All numbers are quoted from the surveyed papers (timings and GPU hours above, DIMOS 0.99 contact, rendering speeds below).
- **Rendering speeds quoted** (p. 9): SMERF (Google, NeRF-based, streaming) "about 144+ FPS"; 4K4D 4K rendering at "80+ FPS"; FSGS real-time 3DGS; SpacetimeGaussians and 4DGS for dynamic scenes; Deblurring 3DGS.
- **Metric practice reported** (pp. 3, 10): user preference is widely used "as the newly generated content lacks direct comparisons to datasets"; One-2-3-45++ and Wonder3D borrow 2D image metrics.

## Limitations & future work
**Of the field, as stated by the survey:**
- Multi-view consistency is the main challenge (p. 9).
- Implicit representations are hard to edit: NeRF needed retraining to change a scene; 3DGS points have uncertain extents, which complicates modification (p. 9).
- "without human involvement, it is still not possible to achieve sufficient clarity and precision of expression" (p. 9).
- Diffusion handles low frequencies well, GANs (GigaGAN) high frequencies and speed; a combination is suggested (p. 9).
- Scene datasets are scarce, which causes "lower precision and factual errors in environment details" (p. 9).
- Motion: foot sliding and penetration; neural nets approximate contact boundaries through losses, so exact contact is hard; Learned Motion Matching (neural + traditional) is cited as handling this (p. 10).
- No precise metric (p. 10).

**Of the survey itself (our assessment):**
- **Informal and thin.** First-person asides ("I haven't encountered", "I think"), mostly paraphrases of abstracts, no comparison table, no taxonomy figure of its own (figures are copied from the surveyed papers).
- **Factual slips:**
  - DiffusionDB is said to contain "5.85 billion text-image pairs" (p. 2); 5.85 B is the size of LAION-5B, and DiffusionDB is far smaller.
  - "up to 8K resolution" in the text (p. 1) vs "4K details" in the Fig. 4 caption (p. 3).
  - One-2-3-45 / ++ described as text-to-3D (p. 3); their titles (refs [17], [25]) are single-image-to-3D.
  - HumanNorm's examples are referred to as Figure 10 (p. 5), but they are Figure 9; Figure 10 is its structure (p. 6).
  - Uncited claims: the 818k text-3D dataset (p. 2), Stable Video Diffusion's multi-view ability (p. 4), EG3D's tri-planes (p. 2).
- **Typos:** "Disscussion" (p. 9), "LicidDreamer" (Fig. 12, p. 8), "Consitent-1-to-3" (p. 2).
- **Dated quickly:** written at the turn of 2024; no 2024+ large reconstruction models or native 3D diffusion.
- **Structure:** scene generation (2.3) is not mentioned in the abstract's outline; there is no conclusion section.

## Key terms (glossary)
| Term | Definition |
|---|---|
| NeRF | Neural Radiance Field: one network maps 3D position + view direction to density and colour; images are rendered by volume rendering (p. 1). |
| 3DGS | 3D Gaussian Splatting: the scene as trainable 3D Gaussians with colour and opacity, rendered by projection; points can be added, split, deleted (pp. 1, 9). |
| SDS | Score Distillation Sampling: optimise a 3D representation so its renders score well under a 2D diffusion model; slow, iterative (p. 2). |
| Multi-view diffusion | A diffusion model fine-tuned to output several consistent views of one object at once (MVDream, Wonder3D, One-2-3-45++) (pp. 2–4). |
| Tri-plane | Three orthogonal feature planes decoded by a small network into a 3D field (EG3D, HexPlane, K-Planes) (p. 2). |
| SMPL / SMPL-X | Skinned Multi-Person Linear model and its expressive successor (hands, face): a parametric body mesh with a skeleton, shape and pose blend shapes (pp. 2, 5). |
| Iterative vs non-iterative | Per-asset optimisation for an hour or more vs a feed-forward pass plus few refinements (pp. 2, 5). |
| Progressive geometry generation | HumanNorm's schedule: low-frequency geometry first, then progressively unmask high frequencies (p. 5). |
| VQ-VAE | Vector-quantised autoencoder used to tokenise motion so a Transformer can generate it (p. 8). |
| Foot sliding / penetration | Motion artefacts: feet move while planted; body passes through objects (p. 10). |
| Blind user test | Pairwise or multiple-choice human preference without labels, the field's de facto metric (p. 10). |

## Relations to other work
- **Predecessor survey:** Li et al., "Generative AI meets 3D: A survey on text-to-3D in AIGC era" [3] (p. 1).
- **Foundations cited:** NeRF [1], 3DGS [2], Stable Diffusion [28], ControlNet [26], CLIP [27], DreamBooth [34], LoRA [38], SMPL [9], SMPL-X [10], Objaverse / Objaverse-XL [7, 29].
- **In this knowledge base:** `perf` (summarised in Sec. 2.3), `3d-gaussian-splatting` (the 3DGS paper, ref [2]), `3dcodeverse` (code-based 3D generation, the alternative the survey does not cover: it omits procedural / program-based 3D entirely).

## Practical takeaways for builders
- **Treat this as a 2023 reading list.** Its value is the grouping (iterative vs single-step; object / human / scene / motion) and the timing and cost figures, not analysis.
- **Consistency across views is the thing to check.** Whatever generates an asset, look at it from all sides: generated content most often fails as inconsistency between views (missing backs, mismatched sides).
- **Expect to evaluate with people or a judge, not a single number.** The field has no trusted automatic metric; plan for blind A/B preferences or a fixed rubric. The survey's criteria (generalisation, precision, texture detail, noticeable errors, faithfulness to the input) are a reasonable rubric skeleton.
- **Build humans on a template.** Starting from a parametric body (shape parameters + a fixed skeleton) gives proportions, rigging and animation compatibility for free; detail (clothes, hair, face) is layered on top.
- **Coarse first, then fine.** Low-frequency shape before high-frequency detail (HumanNorm) is both a quality and a stability strategy.
- **Iterative per-asset optimisation is slow** (hours per asset, thousands of GPU hours to train the best models); fast feed-forward methods are coarse. Neither gives editable, game-ready assets out of the box.

## Relevance to game2
The M-PL blackboard takes three ideas from this survey and explicitly rejects its core technology (NeRF, 3DGS, diffusion models are not added to the pipeline; assets stay Blender Python → GLB with C12 texture detail).
- **Lane `views` (contract C16, gate 10): multi-view consistency and rubric judging.** The survey's "biggest challenge" is consistency across views and its evaluation practice is blind human preference. game2 answers both with a 6-view contact sheet per GLB (front, back, left, right, three-quarter, top, 1.8 m scale figure) and a fixed rubric judged by an agent (`assetgen/review/RUBRIC.md`), with code-computed caps, as 3DCodeVerse did. The survey's user-perspective criteria line up with C16's: "3D model precision" ↔ proportions vs the real object; "3D texture detail" ↔ texture use per C12 (no flat plastic); "factual errors noticeable to the human eye" ↔ missing backs, floating parts; plus silhouette at 20 m and scale.
- **Lane `body` (contract C19, gate 12): the SMPL idea as code.** The survey's human section rests on parametric templates. C19 builds one Blender builder for a rigged humanoid driven by shape parameters (height, build, shoulder width, limb ratios, head size) with presets and one shared armature with stable bone names, ≤ 6k tris, C12 materials, clothing as material + simple shells. This is SMPL's "neutral body + shape parameters + fixed skeleton", without learned blend shapes. The survey's note that a skeleton "makes animating the figure relatively simpler" is why bone names must be stable across presets (future animation lanes).
- **Lane `shapeqa` (contracts C14/C15, gate 9): coarse to fine.** HumanNorm's low-frequency-first schedule supports C15's two-stage build: a blockout of primitives reviewed (and IoU-checked) before any detail. The RL modeling paper (`modeling-3d-shapes-rl`) supplies the mechanics.
- **C12 (textures, not geometry).** The survey's remark that diffusion "largely mitigated" texture mapping does not apply: game2's textures come from the shared material library, and texture fit is checked by gate 8 `materials` and the views rubric.
- **Motion is out of scope this milestone** (C19: no animation). For a future animation lane, the survey points at motion matching (Learned Motion Matching) and names foot sliding and penetration as the artefacts to gate on.
- **Swarm practice.** The survey's own weaknesses (uncited numbers, figure mix-ups) are a reminder for the notes lane: check every number against the PDF page before it enters `site/docs/`.

## Notable quotes
- "The enhanced fidelity in stable diffusion, coupled with control methods that ensure multi-view consistency, and realistic human models like SMPL-X, contribute synergistically to the production of 3D models with remarkable consistency and near-realistic appearances." (p. 1)
- "User preference is extensively utilized in this area, as the newly generated content lacks direct comparisons to datasets" (p. 3)
- "It introduces Progressive Geometry Generation, initially focusing on low-frequency components and gradually lifting the mask onto high-frequency components for improved results." (p. 5)
- "However, maintaining sufficient consistency across multiple images remains the biggest challenge in 3D generation." (p. 9)
- "In the evolving field of AI generated 3D content, there still lack a precise metrics. Currently, many studies relying on blind user tests for comparison." (p. 10)

## Source map
| Section | PDF pages |
|---|---|
| Title, authors, arXiv id, abstract, keywords, 1 Introduction (start) | 1 |
| 1 Introduction (cont.); Figs. 1–3 (NeRF, 3DGS); 2.1 Single 3D object generation (start) | 2 |
| Fig. 4 RichDreamer, Fig. 5 Direct2.5; 2.1: One-2-3-45++, Direct2.5, Wonder3D, MVDream | 3 |
| Figs. 6–7; 2.1: MVDream (cont.), RichDreamer, DN2N, texture remark, consistency techniques, Zero123 | 4 |
| Fig. 8 ControlNet; 2.2 3D human model generation: SMPL, DreamWaltz, HumanNorm, GTA, Chupa | 5 |
| Figs. 9–10 HumanNorm; 2.2 DreamHuman; 2.3 3D scene generation (start): PERF, ZeroNVS, EXIM, LucidDreamer, SceneDreamer | 6 |
| Fig. 11 Chupa; 2.3 (cont.): SceneDreamer, PERF, ZeroNVS, EXIM; 2.4 Human motion synthesis: DIMOS, Story2Motion | 7 |
| Figs. 12–13; 2.4: HumanTOMATO, T2M-GPT, Plan Posture and Go, InsActor, IMoS, InterDiff | 8 |
| 2.4 (cont.): CHORE; 3 Discussion: 3.1 Advancement of 3D rendering; 3.2 Solving the fidelity and accuracy | 9 |
| Fig. 14 Story2Motion; 3.2 (cont.): motion, metrics; 3.3 Potential applications | 10 |
| References [1]–[26] | 11 |
| References [26]–[51] | 12 |
| References [52]–[80] | 13 |
