---
slug: 3dgen-bench
title: "3DGen-Bench: Comprehensive Benchmark Suite for 3D Generative Models"
authors: Yuhan Zhang*, Mengchen Zhang*, Tong Wu†, Tengfei Wang, Gordon Wetzstein, Dahua Lin, Ziwei Liu† (Fudan University, Zhejiang University, Shanghai AI Laboratory, Stanford University, CUHK, S-Lab NTU). *equal contribution, †corresponding
venue_year: arXiv preprint (arXiv:2503.21745v3, cs.CV), 27 Jul 2025
pages: 33
tags: [3d-evaluation, human-preference, arena, elo, pairwise-comparison, reward-model, clip, mllm-judge, llava, benchmark, text-to-3d, image-to-3d, normal-maps, annotation-protocol]
one_line: A large human-preference dataset for 3D generation (68k expert pairwise votes and 56k absolute scores over 11,220 assets on five criteria), collected through an anonymous arena, used to rank 19 generators by Elo and to train a CLIP-based pairwise scorer (3DGen-Score) and a LLaVA-based explaining judge (3DGen-Eval) that agree with humans better than CLIP, aesthetic, HPS, PickScore and GPT-4V baselines.
---

# 3DGen-Bench: Comprehensive Benchmark Suite for 3D Generative Models

> **TL;DR:** The authors build 3DGen-Arena, an anonymous pairwise "battle" platform for 3D assets, and use it with 47 paid expert annotators to collect 3DGen-Bench: 1,020 prompts (510 text, 510 image), 11,220 generated assets from 19 open-source generators, 68,400 cleaned pairwise votes and 56,100 absolute scores over five criteria (Geometry Plausibility, Geometry Details, Texture Quality, Geometry-Texture Coherence, Prompt-Asset Alignment) (pp. 1–8). Assets are shown as three 360° videos: normals, textureless geometry and full RGB (p. 7). Generators are ranked by Elo (K=32, start 1000) (p. 14). They train 3DGen-Score (CLIP ViT-H/14 with separate normal and RGB encoders, trained on pairwise votes) and 3DGen-Eval (MV-LLaVA fine-tuned on human labels plus GPT-4V explanations). 3DGen-Score reaches 0.725 (text-to-3D) and 0.767 (image-to-3D) pairwise agreement with experts. GPT-4V-based GPTEval3D reaches 0.677/0.670, and generic CLIP/aesthetic/HPS/PickScore metrics sit near 0.50–0.66. An MLLM trained on GPT-4V pseudo-labels (MV-LLaVA) is at or below chance (0.501/0.457) and anti-correlated in ranking (Kendall τ −0.056/−0.231) (pp. 13–14).

## Key facts
- **Problem:** 3D evaluation lags behind 3D generation. CLIP similarity lacks 3D priors, user studies lack standard prompt sets, and GPT-4V judges are black boxes with "uninterpretable biases" (pp. 2, 4).
- **Dataset scale** (Table 1, p. 4; pp. 6–8):
  - 1,020 prompts: 510 text + 510 image, more than 270 categories from 6 subjects (Vehicle, Animal, Plant, Food, Indoor objects, Outdoor objects).
  - 22 generator entries (9 text-to-3D + 13 image-to-3D; 19 unique models because GRM, Shap-E and Point-E appear in both tracks) (pp. 3, 5, 20).
  - 11,220 assets, 13.8k annotated pairs, 11.2k score-annotated assets (Table 1, p. 4).
  - 68,400 unique cleaned pairwise votes and 56,100 absolute score entries (p. 8).
  - 8,045 anonymous public arena votes (6,351 text-to-3D, 1,694 image-to-3D) (pp. 7, 22).
- **Annotators:** 47 professional annotators at $6/hour, about $4,700 total (pp. 7, 20).
- **Presentation:** three 360° panoramic videos per asset: normal maps, textureless geometry, fully textured (p. 7).
- **Vote options:** "Model A is better", "Model B is better", "Tie", "Both bad", for each of 5 dimensions (p. 7).
- **Ranking:** Elo with initial score 1,000 and K factor 32 (p. 14).
- **Best automatic evaluator:** 3DGen-Score, average pairwise agreement 0.725 (text-to-3D, Table 2) and 0.767 (image-to-3D, Table 3); Kendall τ 0.711 and 0.856 (Tables 4–5) (pp. 13–14).
- **Release:** https://huggingface.co/datasets/3DGen/3DGen-Bench (prompts and annotations MIT; assets keep source licenses); arena at https://huggingface.co/spaces/ZhangYuhan/3DGen-Arena (pp. 19–20).

## Problem & motivation
- CLIP similarity is widely used for text-image alignment but "its application in 3D often proves inadequate and inaccurate", mainly because it lacks 3D prior knowledge (p. 2).
- User studies are more reliable, but without a standard prompt set cross-paper comparison is unfair (p. 2).
- T³Bench curates a prompt set but still scores quality with the original CLIP, and its BLIP captioning adds errors to alignment (p. 2). Its metrics also rely on "a hand-designed regional convolution mechanism" (p. 4).
- GPTEval3D (GPT-4V as judge) "demonstrated notable robustness", but its closed, black-box nature "raises concerns about potential biases" (p. 2).
- 2D image generation has human-preference-grounded metrics (Pick-a-Pic, HPS, ImageReward). 3D has no comparable large preference dataset (p. 2).

## Core contributions
1. **Model zoo and prompt set:** over 1,000 text and image prompts (~10× previous suites) covering single objects, multi-object and micro-scenes; 19 open-source generators; over 10,000 assets and 58,000 battle pairs (p. 3).
2. **3DGen-Arena and expert annotation:** first arena-style 3D platform with anonymous pairwise battles over five dimensions, plus expert pairwise votes and absolute scores (pp. 3, 6–8).
3. **Human-aligned automatic evaluators:** 3DGen-Score (CLIP-based reward model, pairwise, five-dimension win-rate tuple) and 3DGen-Eval (LLaVA-based Q&A judge with explanations) (pp. 3, 8–11).
4. **Reward application:** 3DGen-Score used as a reward model to improve MVDream outputs (pp. 16–19).
5. **Absolute scorer 3DGen-SP** (Appendix E): CLIP encoders with five regression heads for ranking without pairwise comparisons (pp. 22–23).

## Method

### Prompt construction (pp. 6, 20)
- **Text prompts (510):** GPT-4 generates prompts from four components: count, category, attribution, spatial relation (p. 6).
  - Category step: ChatGPT is asked verbatim: "We want to generate a prompt suite for text-to-3D generation evaluation. We hope the suite is comprehensive and challenging. The first step is to define category domain. We totally spit into 6 prime domain: vehicle, animal, plant, food, indoor, outdoor. Now we need you to list specific categories for each domain as many as possible" (p. 20).
  - Templates, used in turn (p. 20):
    - Noun phrase: `{a/an}{attribution}{category}{with ...}`
    - Simple sentence: `{count}{attribution}{category}{adv./verb-phrase /with ...}`
    - Composite sentence: `{count}{attribution}{category}{verb-phrase}{count}{attribution}{category}`
    - Other: ChatGPT generates freely.
  - Explicit `{count}` must be smaller than six. Prompts should describe geometric or appearance features concretely (p. 20).
  - 600 raw prompts are manually screened and regenerated for balance, giving 510 (p. 20).
  - Final mix: 43 explicit counts, 104 implicit counts (e.g. "a pile of"), 73 spatial relations, 290 individual objects (p. 6).
- **Image prompts (510):** manually collected, background removed with rembg (p. 6). Mix: 47 compositions with more than six objects, 49 with 2–6 objects, 61 spatial-relation compositions, 40 complex scenes, 313 individual objects (p. 6). Appendix B.1 says image prompts came from Stable Diffusion (p. 20).
- **Split:** stratified sampling into train/val/test at 9:1:2 (p. 6).

### Generation and rendering (pp. 5–6)
- Official code where available, otherwise threestudio; OpenLRM for LRM. Default hyperparameters. Four weeks on 8× A100-80GB (p. 5).
- Every asset is rendered to surrounding videos in three formats: RGB, normal, and geometry (texture-free). Assets in PLY/OBJ/GLB that cannot render RGB/normal natively are converted to meshes first (pp. 5–6).

### Five evaluation criteria (p. 6)
Adapted from GPTEval3D:
1. **Geometry Plausibility:** whether the shape resembles the real object logically and physically; penalizes Janus faces, floating fragments, noisy geometry.
2. **Geometry Details:** fineness and intricacy; "well-defined and intentional surface features, carefully distinguishing them from noise".
3. **Texture Quality:** aesthetics ("realistic material representation and appropriate coloring") and consistency ("uniformity and seamlessness across different viewing angles").
4. **Geometry-Texture Coherence:** textures "conform naturally to the model's contours without distortion and maintain a consistent appearance without compensating for or obscuring geometric details".
5. **Prompt-Asset Alignment:** category, quantity, attributes, spatial relations; for image-to-3D, identity consistency.
- The five dimensions are described as "mutually independent, each with its own emphasis" (Fig. 4 caption, p. 7).

### 3DGen-Arena (pp. 6–7, 21)
- Anonymous pairwise battles; model identities hidden until all five dimension votes are cast (p. 7).
- Modes: "Anonymous battle models", "Named battle models", "Single model chat" (p. 21).
- Per dimension, voters choose: Model A better / Model B better / Tie / Both bad (p. 7).

### Expert pairwise votes (pp. 7–8, 21)
- Same rules as the arena, but on fixed, balanced battle pairs sampled by the authors. Annotators vote under their real names for accountability (p. 21).
- 13,680 battle pairs in 456 packs of 30 pairs; 114,576 raw votes summed over 5 dimensions (p. 8).
- **Three cleaning checks, run together** (p. 8):
  1. Strong-conflict ratio ("left vote" meets "right vote") against 287 gold pairs (2%) labelled by the authors.
  2. 240 cross-annotation packs (52.6%) labelled by two isolated annotators; strong-conflict ratio between them.
  3. Ratio of "tie/both bad" votes, to catch lazy annotators.
- Result after revision: 68,400 unique votes (p. 8).

### Expert absolute scores (pp. 8, 21–22)
- To keep absolute scoring consistent, all assets from the same prompt (9 for text, 13 for image) are shown together. Annotators **rank them first, then score** (p. 8).
- Score ranges depend on dimension complexity: [0, 9], [0, 4], [0, 1] (p. 8). (The GPT-4V prompt on p. 25 uses 1–10 for plausibility, 1–5 for details/texture/alignment, 1–2 for coherence.)
- Two independent annotators per asset; 124,695 raw scores (p. 8).
- **Three cleaning checks** (p. 8):
  1. Consistency between the labelled ranking and the score order.
  2. Error rate against 336 gold models (3%) labelled by the authors.
  3. Conflict ratio between the two annotators.
  - Absolute deviation threshold for "error"/"conflict": 1.
- Final per-dimension score weighted from two records: 56,100 entries (p. 8).
- Score distribution is imbalanced: few high-quality assets (Fig. S2, p. 22; figure only, no numbers in text).

### 3DGen-Score: CLIP-based pairwise scorer (pp. 8–10)
- Three encoders: prompt encoder $E_p$ (text and image branches, frozen), normal visual encoder $E_n$, RGB visual encoder $E_r$; input is four-view normal and RGB renders (pp. 3, 8).
- Five dimension scores (Eqs. 1–5, p. 9):
  - $S_{geo}(p, I_n) = \sigma_{geo} \cdot E_p(p) \cdot E_n(I_n)$ (plausibility = prompt vs normals)
  - $S_{align}(p, I_r) = \sigma_{align} \cdot E_p(p) \cdot E_r(I_r)$ (alignment = prompt vs RGB)
  - $S_{coher}(I_n, I_r) = \sigma_{coher} \cdot E_n(I_n) \cdot E_r(I_r)$ (coherence = normals vs RGB)
  - $S_{geo\,detail}(I_n) = W_g \cdot E_n(I_n) + bias_g$ (linear head on normals)
  - $S_{texture}(I_r) = W_t \cdot E_r(I_r) + bias_t$ (linear head on RGB, after the LAION aesthetic predictor)
- **Training** (p. 10):
  - Init CLIP-ViT-H/14; prompt encoders frozen; only the last 4 layers of the vision encoders unfrozen.
  - Stage 1: contrastive loss aligning concatenated normal+RGB embeddings with prompt embeddings. Adds OmniObject3D and Cap3D assets (high quality, well captioned): caption as text prompt, front-view render as image prompt.
  - Stage 2: fit scoring functions to human pairwise labels by minimizing KL between softmax-normalized scores and labels (Eqs. 6–7): $\hat p_i = \exp(s_i)/(\exp(s_0)+\exp(s_1))$, ground truth $p_i \in \{0, 0.5, 1\}^5$ for win/tie/fail. (Eq. 6 is printed as $\sum p_i \log(p_i - \hat p_i)$, which looks like a typo for a log ratio.)
  - Two A100s, 4,000 steps, 5 hours per stage, batch 32, learning rate warmed up to 3e-6 over the first 500 steps.

### 3DGen-Eval: MLLM-based judge (pp. 10–11, 24–25)
- Same architecture as MV-LLaVA (CLIP visual embedding + LLaVA Q&A), initialized from MV-LLaVA (pp. 10–11).
- Input: four views concatenated as a 2×2 grid, plus a normal-map 2×2 grid (pp. 10–11).
- Stage 1: fine-tune the visual encoder with LLaVA frozen, as a multi-view captioner supervised by GPT-4V captions (Fig. 6, p. 10).
- Stage 2 "Instruct Tuning" (Fig. 7, p. 11):
  - 2a: absolute score per dimension, scores supervised by humans, explanations by GPT-4V.
  - 2b: pairwise comparison per dimension, answers "Model_0 is better" / "Model_1 is better" / "Equally good/bad" plus explanation.
- **GPT-4V pseudo-label prompt, pairwise (Fig. S5, p. 25), verbatim core:** "There are two sets of quad images rendered from two 3D models generated from the SAME prompt. For each image set, there are two images respectively in the NORMAL and RGB format rendered from a SINGLE 3D model FROM FOUR DIFFERENT views, where the NORMAL rendering displays geometry structure and details clearly, and the RGB rendering shows color, material, overall style and other texture details." It then lists the five dimension definitions and states that results "are selected from[0, 1, 0.5]" and asks GPT-4V to "genetate some reasoning explanations for each dimension" given the known human result. GPT-4V writes explanations for human labels; it does not decide them.
- **Absolute pseudo-label prompt (Fig. S4, p. 25):** tells GPT-4V the human score ("Known that the current model is scored as {int(avg_score)}") and asks for a description and per-dimension reasoning, with ranges Plausibility 1–10, Details 1–5, Texture 1–5, Coherency 1–2, Alignment 1–5.
- **Instruct-tuning dimension questions (Figs. S6–S7, p. 25),** e.g. Texture Quality: "What do you think about the "Texture Quality" of these two 3D models, which underscore both aesthetic quality and view-consistency. As the former encompasses aspects such as realistic representation of materials and appropriate coloring, the latter prioritizes uniformity and seamlessness across various viewing angles. Please compare two models, choosing from "Model_0 is better", "Model_1 is better", "Equally good/bad". And try to provide reasoning explanations." The model first generates a description of each model (normals then RGB), then answers per dimension.
- The authors note MLLM judges "often suffer from inherent irreproducibility, where variations in prompts or even input timing can lead to different outputs" (p. 8).

### Evaluation protocol for metrics (pp. 12–14)
- Baselines: CLIP Score (ViT-H/14; also normal-caption pairs for plausibility), CLIP Similarity (image prompt), Aesthetic Score, HPSv2.1, PickScore, OpenShape, GPTEval3D (BLIP captions for image-to-3D), MV-LLaVA (p. 12).
- Four-view scores averaged; GPTEval3D limited by API to 40 uniformly sampled objects (p. 12).
- Win probability: softmax over a metric's two scores (p. 13).
- **Pairwise rating alignment:** $E_i[p_i q_i + (1-p_i)(1-q_i)]$, where $p_i$ = predicted win rating of the left model, $q_i$ = human judgment (p. 13).
- **Ranking alignment:** Kendall's τ between metric rankings and expert Elo rankings; GPTEval3D and the authors' models rank with Elo (init 1,000, K=32), others by average score over test prompts (p. 14).

### 3DGen-SP absolute predictor (pp. 22–23)
- Five regression heads on the vision encoders (after LAION Aesthetic Predictor V1).
- Data rebalancing: 6k OmniObject3D scans assigned **full scores**, plus 3.4k Cap3D models rated "good" or higher by GPT-4; about 19k high-quality + 11.2k human-annotated assets (p. 23).
- Stage 1 contrastive on the 19k high-quality samples; stage 2 MSE on 30k samples. CLIP-ViT-H/14 init, Xavier-uniform heads, last 4 layers unfrozen, batch 32, lr 3e-6, Adam (p. 23).
- Evaluated by ranking consistency, not per-model score accuracy: "we prioritize consistency across distributions rather than precise score values of individual models" (p. 23).

## Experiments & results

### Human leaderboards (Elo from expert pairwise votes; Tables R1–R2, p. 21)

**Table R1: Text-to-3D**

| Method | Plausibility | Geo. Details | Tex. Quality | Geo-Tex. | Alignment | Average |
|---|---|---|---|---|---|---|
| MvDream | 1107.90 | 1182.60 | 1229.61 | 1270.78 | 1095.39 | 1177.66 |
| LucidDreamer | 1105.05 | 1133.85 | 1158.18 | 1163.19 | 1000.79 | 1122.21 |
| Magic3D | 1143.94 | 1100.30 | 1046.93 | 1042.77 | 1106.71 | 1088.93 |
| GRM | 1032.35 | 1026.28 | 1100.23 | 1111.33 | 1058.49 | 1065.74 |
| Dreamfusion | 1084.69 | 1029.05 | 1030.02 | 1009.73 | 1066.99 | 1044.10 |
| Latent-NeRF | 986.09 | 938.78 | 1046.76 | 1130.76 | 983.47 | 1017.97 |
| Shap-E | 889.87 | 890.49 | 849.57 | 764.86 | 981.75 | 875.71 |
| SJC | 837.64 | 821.15 | 906.59 | 852.02 | 777.70 | 839.71 |
| Point-E | 812.47 | 877.50 | 632.11 | 654.56 | 928.72 | 781.71 |

The main text gives LucidDreamer's average as 1112.21 (p. 12); Table R1 says 1122.21.

**Table R2: Image-to-3D**

| Method | Plausibility | Geo. Details | Tex. Quality | Geo-Tex. | Alignment | Average |
|---|---|---|---|---|---|---|
| Wonder3D | 1333.95 | 1308.03 | 1347.60 | 1321.71 | 1210.94 | 1304.05 |
| OpenLRM | 1294.69 | 1330.10 | 1270.31 | 1260.36 | 1244.88 | 1279.67 |
| Stable Zero123 | 1222.58 | 1157.20 | 1243.73 | 1225.31 | 1154.64 | 1200.69 |
| Zero123-XL | 1092.45 | 1142.73 | 1140.74 | 1213.14 | 1055.74 | 1128.96 |
| Magic123 | 1076.61 | 1038.36 | 1166.43 | 1194.64 | 1082.10 | 1111.23 |
| LGM | 1058.78 | 1060.23 | 1066.24 | 1068.82 | 1049.68 | 1060.35 |
| GRM | 1038.48 | 1067.10 | 1062.29 | 1025.53 | 1059.53 | 1042.99 |
| SyncDreamer | 1079.61 | 1081.16 | 997.50 | 971.29 | 905.29 | 1006.97 |
| Shap-E | 965.11 | 993.74 | 905.02 | 906.95 | 996.59 | 953.48 |
| TriplaneGaussian | 840.28 | 819.21 | 880.53 | 893.25 | 836.79 | 854.01 |
| Point-E | 740.57 | 769.02 | 707.68 | 704.43 | 916.69 | 767.68 |
| EscherNet | 721.99 | 690.57 | 689.32 | 728.21 | 843.21 | 734.66 |
| Free3D | 534.90 | 542.55 | 522.61 | 486.36 | 643.91 | 546.47 |

- Magic3D has the best text-to-3D plausibility but weaker texture "due to the inherent limitations of SDS loss" (p. 13).
- Public anonymous-vote Elo is shown as radar charts only (Fig. S1, p. 22).

### Pairwise rating alignment with experts (Tables 2–3, p. 13)

**Table 2: Text-to-3D**

| Method | Plaus. | Geo. Det. | Tex. Q. | Geo-Tex. | Align. | Avg |
|---|---|---|---|---|---|---|
| CLIP | 0.666 | 0.640 | 0.684 | 0.702 | 0.612 | 0.661 |
| Aesthetic score | 0.524 | 0.536 | 0.557 | 0.549 | 0.508 | 0.535 |
| HPSv2.1 | 0.505 | 0.505 | 0.507 | 0.507 | 0.503 | 0.505 |
| PickScore | 0.625 | 0.646 | 0.684 | 0.705 | 0.567 | 0.645 |
| OpenShape | 0.502 | 0.501 | 0.500 | 0.500 | 0.502 | 0.501 |
| MV-LLaVa | 0.493 | 0.514 | 0.495 | 0.490 | 0.511 | 0.501 |
| GPTEval3D | 0.660 | 0.667 | 0.699 | 0.767 | 0.592 | 0.677 |
| 3DGen-Eval | 0.687 | 0.665 | 0.689 | 0.696 | 0.625 | 0.672 |
| 3DGen-Score | 0.729 | 0.707 | 0.760 | 0.764 | 0.667 | 0.725 |

**Table 3: Image-to-3D**

| Method | Plaus. | Geo. Det. | Tex. Q. | Geo-Tex. | Align. | Avg |
|---|---|---|---|---|---|---|
| CLIP similarity | 0.529 | 0.523 | 0.542 | 0.538 | 0.524 | 0.531 |
| Aesthetic score | 0.560 | 0.560 | 0.567 | 0.566 | 0.545 | 0.560 |
| OpenShape | 0.500 | 0.501 | 0.499 | 0.499 | 0.500 | 0.500 |
| MV-LLaVa | 0.463 | 0.447 | 0.441 | 0.45 | 0.485 | 0.457 |
| GPTEval3D | 0.703 | 0.676 | 0.714 | 0.701 | 0.654 | 0.670 |
| 3DGen-Eval | 0.744 | 0.750 | 0.754 | 0.755 | 0.651 | 0.731 |
| 3DGen-Score | 0.777 | 0.768 | 0.778 | 0.798 | 0.712 | 0.767 |

(GPTEval3D's printed image-to-3D average, 0.670, is lower than the mean of its five printed values, ≈0.690.)

### Ranking alignment, Kendall's τ vs expert Elo (Tables 4–5, p. 14)

**Table 4: Text-to-3D**

| Method | Plaus. | Geo. Det. | Tex. Q. | Geo-Tex. | Align. | Avg |
|---|---|---|---|---|---|---|
| CLIP-Score | 0.667 | 0.611 | 0.722 | 0.833 | 0.333 | 0.635 |
| Aesthetic score | 0.333 | 0.389 | 0.556 | 0.667 | 0.167 | 0.422 |
| HPSv2.1 | 0.389 | 0.444 | 0.611 | 0.722 | 0.222 | 0.478 |
| PickScore | 0.333 | 0.389 | 0.556 | 0.667 | 0.167 | 0.422 |
| OpenShape | 0.071 | 0.071 | 0.000 | −0.143 | 0.143 | 0.029 |
| MV-LLaVa | −0.278 | 0.056 | −0.056 | −0.111 | 0.111 | −0.056 |
| GPTEval3D | 0.500 | 0.500 | 0.889 | 0.833 | 0.389 | 0.622 |
| 3DGen-Eval | 0.722 | 0.722 | 0.722 | 0.833 | 0.333 | 0.667 |
| 3DGen-Score | 0.667 | 0.556 | 0.889 | 0.944 | 0.500 | 0.711 |

**Table 5: Image-to-3D**

| Method | Plaus. | Geo. Det. | Tex. Q. | Geo-Tex. | Align. | Avg |
|---|---|---|---|---|---|---|
| CLIP similarity | 0.256 | 0.154 | 0.256 | 0.256 | 0.128 | 0.210 |
| Aesthetic score | 0.487 | 0.436 | 0.590 | 0.538 | 0.513 | 0.513 |
| OpenShape | 0.600 | 0.527 | 0.636 | 0.636 | 0.636 | 0.607 |
| MV-LLaVa | −0.179 | −0.231 | −0.308 | −0.282 | −0.154 | −0.231 |
| GPTEval3D | 0.564 | 0.590 | 0.667 | 0.667 | 0.513 | 0.600 |
| 3DGen-Eval | 0.744 | 0.744 | 0.744 | 0.795 | 0.692 | 0.744 |
| 3DGen-Score | 0.897 | 0.872 | 0.821 | 0.923 | 0.769 | 0.856 |

- The CLIP-based scorer beats the MLLM judge; the authors attribute this to CLIP's simpler architecture and fewer parameters (p. 14).
- Performance is better on image-to-3D (more training data; text-image alignment inside encoders "may introduce biases") (p. 14).

### Generalization (Tables 6–7, p. 15)
- **Unseen generator:** 510 Instant-Mesh assets paired with the 13 other image-to-3D models, 130 expert-labelled pairs (p. 15).

| Method | Plaus. | Geo. Det. | Tex. Q. | Geo-Tex. | Align. | Avg |
|---|---|---|---|---|---|---|
| CLIP similarity | 0.667 | 0.654 | 0.703 | 0.714 | 0.751 | 0.698 |
| Aesthetic score | 0.529 | 0.544 | 0.558 | 0.547 | 0.559 | 0.547 |
| OpenShape | 0.544 | 0.580 | 0.603 | 0.587 | 0.553 | 0.573 |
| MV-LLaVa | 0.553 | 0.550 | 0.558 | 0.565 | 0.535 | 0.552 |
| GPTEval3D | 0.711 | 0.782 | 0.789 | 0.776 | 0.757 | 0.763 |
| 3DGen-Eval | 0.700 | 0.712 | 0.727 | 0.708 | 0.692 | 0.708 |
| 3DGen-Score | 0.754 | 0.741 | 0.826 | 0.765 | 0.815 | 0.780 |

  On this new-model set GPT-4V-based GPTEval3D (0.763) beats the fine-tuned 3DGen-Eval (0.708) and nearly matches 3DGen-Score (0.780).
- **External dataset 3DRewardDB:** 120 pairs; normals estimated by Metric3D; only plausibility, texture and alignment dimensions aggregated (p. 15). Table 7: 3DGen-Score 0.716, 3DGen-Eval 0.576, GPTEval3D 0.676, PickScore 0.505, HPSv2.1 0.675, CLIP 0.671.

### Ablations on 3DGen-Score training (Tables 8–9, p. 16)

| C loss (stage 1) | V enc. (stage 2) | Test avg (Table 8) | Instant-Mesh avg (Table 9) |
|---|---|---|---|
| ✓ | | 0.730 | 0.700 |
| | ✓ | 0.744 | 0.758 |
| ✓ | ✓ | 0.750 | 0.780 |

- Stage 2 improves human alignment; adding stage 1 improves robustness to new models (p. 16).
- Per-dimension Table 8 rows: 0.759/0.714/0.735/0.759/0.684; 0.746/0.742/0.771/0.776/0.686; 0.757/0.747/0.771/0.784/0.694. Table 9 rows: 0.715/0.599/0.781/0.665/0.738; 0.677/0.757/0.774/0.781/0.800; 0.754/0.741/0.826/0.765/0.815.
- The Table 8 "Average" is "weighted by the count of involved models" (p. 16).

### Absolute predictor 3DGen-SP (Tables R3–R4, p. 23)

| Task | Method | Plaus. | Geo. Det. | Tex. Q. | Geo-Tex. | Align. | Avg |
|---|---|---|---|---|---|---|---|
| Text-to-3D | CLIP | 0.833 | 0.722 | 0.833 | 0.2778 | 0.889 | 0.711 |
| Text-to-3D | 3DGen-SP | 0.833 | 0.833 | 0.889 | 0.389 | 0.889 | 0.767 |
| Image-to-3D | CLIP | 0.154 | 0.00 | 0.256 | 0.462 | 0.180 | 0.210 |
| Image-to-3D | 3DGen-SP | 0.897 | 0.821 | 0.821 | 0.692 | 0.780 | 0.802 |
| Instant-Mesh | CLIP | 0.209 | 0.077 | 0.297 | 0.473 | 0231 (sic) | 0.257 |
| Instant-Mesh | 3DGen-SP | 0.802 | 0.736 | 0.846 | 0.692 | 0.780 | 0.771 |

### Other appendix results (p. 24)
- **Point-cloud MLLMs:** colored point cloud (N, 6) → GPT4Point / PointLLM asked "What is the object?" → ChatGPT scores the caption vs prompt (example 85/100). 100 battle pairs. Fig. S3 bars read MVDream 89%/87%, Magic123 83%/89%, Latent-NeRF 70%/69% (figure only; mapping of bars to models partly unclear from the text extraction).
- **vs T³Bench** (5 supported models, Table R5): T³Bench 0.686/0.675/0.693/0.665/0.608, avg 0.665; 3DGen-Score 0.789/0.714/0.742/0.716/0.747, avg 0.742.

### Reward-model application (pp. 16–19)
- $L_{Reward}(\theta) \approx L_{SDS} - \lambda_r\, r(p, I_{normal}, I_{rgb})$ (Eq. 8), following DreamReward, on MVDream; reward = mean of five dimension scores (pp. 16–17).
- Qualitative gains: less noise, better 3D priors and textures (Fig. 9, p. 17).
- Single-dimension rewards also affect other dimensions: "the effect of the reward score is not entirely isolated to each dimension" (p. 17).
- $\lambda_r$ ∈ {0, 10, 100, 1000}: benefits only in an optimal range; too large causes collapse (Figs. 11, pp. 18–19). No numbers given.

## Limitations & future work
- Only 19 open-source generators; many state-of-the-art models are closed (p. 19).
- 2D CLIP embeddings of multi-view renders stand in for a robust 3D embedding (p. 19).
- Annotations are instance-level; region-level labels are future work (p. 19).
- MLLM judges are irreproducible across prompt variations and timing (p. 8).
- Absolute scores are imbalanced toward low quality; the fix (assigning full scores to scans) is an assumption, not a measurement (pp. 22–23).
- GPTEval3D was tested on only 40 sampled objects because of API limits (p. 12).
- External test relies on Metric3D-estimated normals, which may bias geometry dimensions (p. 15).
- Inconsistencies in the text: 19 vs 22 models, LucidDreamer Elo 1112.21 vs 1122.21, Eq. 6 typo, GPTEval3D image-to-3D average (pp. 3–4, 10, 12–13, 21). Annotation score ranges [0,9]/[0,4]/[0,1] (p. 8) differ from the 1–10/1–5/1–2 used in the GPT-4V prompts (p. 25).
- Figures (radar charts, Fig. S2 distribution, UI screenshots Figs. S8–S12) carry no numbers in the text layer; read here from captions only.

## Key terms (glossary)
| Term | Definition |
|---|---|
| 3DGen-Arena | Anonymous pairwise "battle" web platform for 3D assets with five-dimension voting (pp. 6–7). |
| 3DGen-Bench | The released dataset: prompts, 11,220 assets with renders, 68,400 pairwise votes, 56,100 absolute scores (pp. 7–8, 19). |
| Battle / pack | One A-vs-B pair from the same prompt; packs of 30 pairs are the annotation unit (p. 8). |
| Strong conflict | One vote says left, the other says right for the same pair and dimension; used for annotator QA (p. 8). |
| Gold pairs / gold models | 287 pairs (2%) and 336 models (3%) labelled by the authors to measure annotator error (p. 8). |
| Cross-annotation pack | A pack labelled independently by two annotators (240 packs, 52.6%) (p. 8). |
| Rank-then-score | Show all candidates for a prompt at once, rank them, then assign absolute scores (p. 8). |
| Pairwise rating alignment | $E_i[p_i q_i + (1-p_i)(1-q_i)]$, expected agreement between predicted win probability and human vote (p. 13). |
| Elo | Rating from pairwise outcomes, initial 1,000, K=32 (p. 14). |
| 3DGen-Score | CLIP ViT-H/14 reward model with prompt, normal and RGB encoders, outputs five-dimension win rates (pp. 8–10). |
| 3DGen-Eval | MV-LLaVA fine-tuned on human scores/votes with GPT-4V-written explanations (pp. 10–11). |
| 3DGen-SP | Absolute five-head score predictor (Appendix E). |
| Geometry-Texture Coherence | Whether texture follows geometry: "Texture maps should neither make up nor cover up geometric details" (p. 25). |
| GPTEval3D | GPT-4V pairwise 3D evaluator (Wu et al., CVPR 2024), the main VLM-judge baseline (p. 12). |

## Relations to other work
- **GPTEval3D** (T. Wu et al., CVPR 2024): source of the five criteria and the GPT-4V judge baseline; shares an author (Tong Wu, Gordon Wetzstein) (pp. 2, 6, 12).
- **T³Bench** (He et al., arXiv:2310.02977): earlier text-to-3D benchmark; beaten 0.742 vs 0.665 on five models (p. 24).
- **3DRewardDB / DreamReward** (Ye et al., 2024): coarse text-to-3D preference data and reward-guided SDS; used for external testing and the reward formula (pp. 4, 15–16).
- **MV-LLaVA / Bootstrap3D** (Z. Sun et al., arXiv:2406.00093): base of 3DGen-Eval; trained on GPT-4V pseudo-labels, shown to be at chance vs humans (pp. 10, 13–14).
- **Image preference models:** Pick-a-Pic/PickScore, HPSv2, ImageReward, LAION aesthetic predictor: inspire the reward-model design; near chance on 3D (pp. 2, 12–13).
- **Arenas:** Chatbot Arena / MT-Bench (L. Zheng et al., 2023), WildVision Arena, TTS Arena, ImagenHub: model for anonymous battles and Elo (pp. 5–6).
- **OmniObject3D, Cap3D:** high-quality asset sources used as positive anchors (pp. 9, 23).

## Practical takeaways for builders
- **Judge pairwise, not absolutely.** All the strong evaluators here are trained and tested on A-vs-B votes; absolute scoring needed a rank-first protocol even for trained humans (p. 8).
- **Show the judge normals and textureless geometry, not only RGB.** Humans see three 360° videos (normals, geometry, RGB) (p. 7); both evaluators take normal + RGB 2×2 grids (pp. 9–11).
- **Separate the criteria.** Score texture quality, geometric detail and geometry-texture coherence independently; aggregate scores hide which one is failing (pp. 6–7).
- **Generic image-quality metrics are near useless for 3D.** HPSv2.1 0.505, OpenShape 0.501, Aesthetic 0.535 pairwise agreement on text-to-3D (p. 13). Don't build a gate on them.
- **An untuned or pseudo-label-trained VLM judge can be worse than chance.** MV-LLaVA: 0.457 pairwise, τ −0.231 on image-to-3D (pp. 13–14). Calibrate any VLM judge against humans before trusting it.
- **Off-the-shelf frontier VLMs used pairwise get about 0.67–0.76 agreement** (GPTEval3D, pp. 13, 15). That is the realistic ceiling to expect from a prompted judge without fine-tuning.
- **QA the human labels too:** gold items (~2–3%), double annotation on half the packs, and a tie-rate monitor for lazy raters (p. 8).
- **Use Elo (K=32, start 1000) or a similar model to turn pairwise votes into a ranking,** and measure ranking agreement with Kendall's τ (p. 14).
- **Coherence warning for texture-heavy pipelines:** humans penalize textures that "make up" geometry. Baked or painted detail must still agree with the normal map (p. 25).

## Notable quotes
- "How to keep automatic evaluation equitably aligned with human perception has become a well-recognized challenge." (p. 1)
- "Even with highly detailed instruction documentation, it remains challenging to ensure scoring consistency." (p. 8)
- "MLLM-based models often suffer from inherent irreproducibility, where variations in prompts or even input timing can lead to different outputs." (p. 8)
- "Textures should conform naturally to the model's contours without distortion and maintain a consistent appearance without compensating for or obscuring geometric details." (p. 6)
- "Texture maps should neither make up nor cover up geometric details." (p. 25)
- "As an evaluation task, we prioritize consistency across distributions rather than precise score values of individual models." (p. 23)
- "while MV-LLaVA relies solely on RGB renderings as input and is supervised by GPT-4V, it tends to provide only a coarse evaluation of 3D models and frequently deviates from humans." (p. 10)

## Source map
| Section | PDF pages |
|---|---|
| Title, abstract, 1 Introduction | 1–3 |
| Fig. 1 overview | 2 |
| 2 Related work, Table 1 | 3–5 |
| 3.1 Model zoo, rendering, prompts | 5–6 |
| 3.2 Criteria, 3DGen-Arena, Fig. 4 | 6–7 |
| 3.3 Expert annotation (votes, scores, QA) | 7–8 |
| 4.1 3DGen-Score (Eqs. 1–7, Fig. 5) | 8–10 |
| 4.2 3DGen-Eval (Figs. 6–7) | 10–11 |
| 5.1–5.3 Baselines, human Elo, alignment (Tables 2–5, Fig. 8) | 11–14 |
| 5.4 Generalization (Tables 6–7) | 15 |
| 5.5 Ablations (Tables 8–9), 5.6 Discussion | 15–16 |
| 6 Reward application (Eq. 8, Figs. 9–11) | 16–19 |
| 7 Conclusions, limitations, data availability | 19 |
| A Dataset info and license | 19–20 |
| B Prompt generation, model list, cost | 20 |
| C Annotation platform, Tables R1–R2 | 21–22 |
| D Human leaderboard, Figs. S1–S2 | 22 |
| E 3DGen-SP (Tables R3–R4) | 22–23 |
| F.1 Point-cloud MLLMs (Fig. S3), F.2 T³Bench (Table R5) | 23–24 |
| F.3 Prompts (Figs. S4–S7) | 24–25 |
| UI screenshots (Figs. S8–S12) | 26–27 |
| References | 28–33 |
