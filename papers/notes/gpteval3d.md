---
slug: gpteval3d
title: "GPT-4V(ision) is a Human-Aligned Evaluator for Text-to-3D Generation"
authors: Tong Wu*, Guandao Yang*, Zhibing Li*, Kai Zhang, Ziwei Liu, Leonidas Guibas, Dahua Lin, Gordon Wetzstein (CUHK, Stanford, Adobe Research, S-Lab NTU, Shanghai AI Lab; * equal contribution)
venue_year: arXiv preprint (arXiv:2401.04092v2, cs.CV), 9 Jan 2024
pages: 23
tags: [3d-evaluation, vlm-judge, gpt-4v, pairwise-comparison, elo, bradley-terry, human-alignment, ensembling, prompt-generation, text-to-3d, normal-maps, position-bias]
one_line: Uses GPT-4V as a pairwise judge of two 3D assets (multi-view RGB + normal renders side by side), ensembles answers over perturbed inputs, and fits Elo ratings by maximum likelihood; the resulting rankings agree with 20 expert annotators better than CLIP, Aesthetic score or PickScore on average.
---

# GPT-4V(ision) is a Human-Aligned Evaluator for Text-to-3D Generation

> **TL;DR:** The paper builds an "exam" for text-to-3D models in two parts. (1) A GPT-4V "meta-prompt" prompt generator produces evaluation prompts with controllable complexity and creativity (pp. 3-4, 13-14, 22-23). (2) GPT-4V compares two assets generated from the same prompt. It sees multi-view RGB and world-space surface-normal renders, left vs right, writes a per-criterion analysis and then answers left / right / cannot decide (pp. 4-5, 15). Answers are ensembled over perturbed inputs (views, layout, modality, criteria split, flips, watermark) (pp. 5, 14-18). Wins are turned into Elo scores by MLE with Adam (p. 6, p. 16). On 13 text-to-3D models, the method has the best average Kendall's tau against expert Elo rankings (0.710) and the best average pairwise agreement (0.789) (Tables 1-2, p. 6).

## Key facts
- **Task:** rank a set of generative models $M$ on user-defined criteria using pairwise comparisons of assets made from the same text prompt (p. 3, p. 4).
- **Judge:** GPT-4V. The input is one concatenated image (object 1 left, object 2 right) of multi-view renders, 1, 4 (2×2) or 9 (3×3) views, with RGB and/or surface-normal maps, plus a text instruction (p. 5, p. 13, p. 16).
- **Criteria (5 + overall):** Text-asset alignment, 3D plausibility, texture-geometry coherency, low-level texture details, low-level geometry details, and an "overall" question in the prompt (p. 6, p. 15).
- **Output:** a short analysis for each criterion, then a final line of options. 1 = Left better, 2 = Right better, 3 = Cannot decide, with "IMPORTANT: PLEASE USE THE THIRD OPTION SPARSELY." (p. 15).
- **Rating:** Elo, following Nichol et al. (GLIDE). $\Pr(i \text{ beats } j) = 1/(1+10^{(\sigma_j-\sigma_i)/400})$, fit by MLE. Initial value $\sigma_i=1000$, Adam, 10,000 iterations, lr 0.1. Anchored by setting DreamFusion = 1000. Ties add a win to both sides (p. 5, p. 6, p. 16).
- **Human reference:**
  - 20 expert annotators, all graphics or vision grad students (p. 7, p. 17).
  - 13 methods give 78 method pairs. With 3 prompts per pair that is 234 comparisons, each with 3 experts per criterion (p. 17).
  - Experts watched 360° RGB and normal videos at 1024×2048 that they could scrub (p. 17).
  - Inter-expert Cohen's kappa > 0.53. About 53 general users reached only about 0.3, even after a training session, so their labels were discarded (p. 17).
- **Headline numbers:**
  - Kendall's tau, average: Ours 0.710 vs best baseline Aesthetic-S 0.671 (Table 1, p. 6).
  - Pairwise agreement, average: Ours 0.789 vs Aesthetic 0.769 (Table 2, p. 6).
- **Key ablation findings** (Table R1, p. 18). Metric: L1 distance to the human choice probability, lower is better.
  - Pure RGB is best for texture (0.354).
  - Asking one criterion at a time ("Separate") beats joint criteria on 4 of 5 criteria.
  - A single view is best for the low-level criteria.
  - Swapping left/right ("Horizontal Flip") makes every criterion worse. This shows the judge is sensitive to position.
  - Ensembling 4-5 strategies lowers the distance and its variance (Fig. S4, p. 19).
- **Code:** https://github.com/3DTopia/GPTEval3D (p. 1).

## Problem & motivation
- Existing text-to-3D metrics each target a single criterion. For example, CLIP similarity measures text alignment and "may not be able to adequately assess geometric and texture detail". They therefore misalign with humans on criteria they were not designed for (p. 2).
- User studies are the gold standard, but they are "costly, difficult to scale, and time-consuming". Most are run on very few prompts (p. 2, p. 3).
- Distribution metrics (FID-like, against reference shape sets) do not suit text-conditioned generation, because no comprehensive reference set exists for all of natural language (p. 2).
- The authors' hypothesis is that an LMM can do 3D evaluation from 2D views under language guidance, as humans do (p. 2). GPT-4V "cannot directly consume 3D information" (p. 3).

## Core contributions
1. **Controllable prompt generator.** A GPT-4V conversation ("meta-prompt") that composes subjects × properties into evaluation prompts at chosen levels of complexity and creativity (Sec. 4, pp. 3-4; B.1, pp. 13-14; Figs. S1, S2, S7, S8).
2. **Customizable 3D-aware pairwise comparator.** An instruction template with criteria definitions, the features to look at for each criterion, a required analysis before the answer, and a fixed output format. It takes RGB plus world-space normal multi-view images (Sec. 5.1, p. 5; Fig. 3, p. 4; Fig. S3, p. 15).
3. **Robust ensemble.** The comparator is treated as a categorical distribution, and its choice probability is estimated by ensembling over perturbed inputs (Sec. 5.2, p. 5; App. D, pp. 17-19).
4. **Elo quantification.** MLE fit of Elo ratings from the win-count matrix (Sec. 5.3, pp. 5-6; B.3, p. 16).
5. **Empirical alignment study.** 13 models, 5 criteria, expert annotations. The paper also shows holistic radar charts and a qualitative extension to diversity (Sec. 6, pp. 6-8).

## Method

### Prompt generation (Sec. 4, B.1; pp. 3-4, 13-14, 22-23)
- **Prompt components:** subjects (nouns), properties (adjectives and states), and composition (how they are joined into a sentence) (p. 3).
- **Subject categories:** the meta-prompt gives GPT-4V a fixed list of categories to reduce category bias. The text says "ten main categories", but Fig. S1 and Fig. S7 list eleven (p. 13, p. 14, p. 22):
  - Living Beings, Plants, Buildings and Structures, Vehicles, Furniture, Electronics, Household Items.
  - Clothing and Accessories, Abstract Objects, Natural Elements, Food and Beverages.
- **Property groups** (Fig. S1, p. 14; Fig. S7, p. 22):
  - Geometry: volume, symmetry, contours, internal structures, shape.
  - Appearance: colors, materials, textures, finish, size, state ("New, old, worn, pristine").
  - Status/Motion.
  - Styles.
  - Scene and Surroundings.
- **Difficulty axes** (Fig. S7, p. 22):
  - Complexity: structure complexity, number of elements, relationships, environmental complexity, detail level.
  - Creativity: novelty, conceptual innovation, emotional impact, storytelling.
- **Few-shot examples:** the DreamFusion prompt list (p. 13; Fig. S8, p. 23).
- **Example requests** (Fig. S8, p. 23):
  - "Please create 50 common prompts, each within 10 words, with a diversity of complexity."
  - "Please create 50 prompts about living creatures, with a diversity of creativity."
- **Effect of difficulty:** higher complexity adds objects and multifaceted descriptions, and "occasionally, a completely broken scene". Models struggle more with creative prompts (p. 4).

### Pairwise comparator (Sec. 5.1, B.2; pp. 5, 13-16)
- **Visual input:**
  - Each asset is rendered from 1, 4 or 9 viewpoints "with camera evenly distributed surroundingly" (p. 13).
  - A world-space surface-normal render is made for each view and arranged in the same layout as the RGB (p. 5).
  - The two assets' images are concatenated left/right (p. 5).
  - The authors say world-space normals "lead to better results because they provide geometric information about the surface and allow reasoning for correspondence between views" (p. 5).
- **Text instruction design findings** (p. 5):
  - Emphasize that the images are renders of one 3D object from different viewpoints.
  - Say which image features to use for each criterion.
  - Ask for the reasoning, not only the answer (chain-of-thought).
- Coordinate-system and preferred-view adjustments are left to the evaluator (p. 14).
- No in-context examples were used, "due to limited API access" (p. 13).
- **Verbatim instruction** (Fig. S3, p. 15):

```
Our task here is the compare two 3D objects, both generated from the same text description. We want to decide which one is better according to the provided criteria.
# Instruction
1. Text prompt and Asset Alignment. Focus on how well they correspond to the given text description. An ideal model should accurately reflect all objects and surroundings mentioned in the text prompt, capturing the corresponding attributes as described. Please first describe each of the two models, and then evaluate how well it covers all the attributes in the original text prompt.
2. 3D Plausibility. Look at both the RGB and normal images and imagine a 3D model from the multi-view images. Determine which model appears more natural, solid, and plausible. Pay attention to any irregularities, such as abnormal body proportions, duplicated parts, or the presence of noisy or meaningless 3D structures. An ideal model should possess accurate proportions, shapes, and structures that closely resemble the real-world object or scene.
3. Geometry-Texture Alignment. This examines how well the texture adheres to the geometry. The texture and shape should align with each other locally. For instance, a flower should resemble a flower in both the RGB and normal map, rather than solely in the RGB. The RGB image and its corresponding normal image should exhibit matching structures.
4. Low-Level Texture Details. Focus on local parts of the RGB images. Assess which model effectively captures fine details without appearing blurry and which one aligns with the desired aesthetic of the 3D model. Note that overly abstract and stylized textures are not desired unless specifically mentioned in the text prompt.
5. Low-Level Geometry Details. Focus on the local parts of the normal maps. The geometry should accurately represent the intended shape. Note that meaningless noise is not considered as high-frequency details. Determine which one has a more well-organized and efficient structure, which one exhibits intricate details, and which one is more visually pleasing and smooth.
6. Considering all the degrees above, which one is better overall?
Take a really close look at each of the multi-view images for these two 3D objects before providing your answer.
When evaluating these aspects, focus on one of them at a time.
Try to make independent decisions between these criteria.
# Output format
To provide an answer, please provide a short analysis for each of the abovementioned evaluation criteria. The analysis should be very concise and accurate.
For each of the criteria, you need to make a decision using these three options:
1. Left (object 1) is better;
2. Right (object 2) is better;
3. Cannot decide.
IMPORTANT: PLEASE USE THE THIRD OPTION SPARSELY.
Then, in the last row, summarize your final decision by "<option for criterion 1> <option for criterion 2> <option for criterion 3> <option for criterion 4> <option for criterion 5> <option for criterion 6>".
# Example
"
Analysis:
1. Text prompt and Asset Alignment: The left one ...; The right one ...; The left/right one is better or cannot decide.
2. 3D Plausibility. The left one ...; The right one ...; The left/right one is better or cannot decide.
3. Geometry-Texture Alignment. The left one ...; The right one ...; The left/right one is better or cannot decide.
4. Low-Level Texture Details. The left one ...; The right one ...; The left/right one is better or cannot decide.
5. Low-Level Geometry Details. The left one ...; The right one ...; The left/right one is better or cannot decide.
6. Overall, ... The left/right one is better or cannot decide.
Final answer:
x x x x x x (e.g., 1 2 2 3 2 1 / 3 3 3 2 1 3 / 3 2 2 1 1 1)
"
```

- **Fig. 3 template variant** (p. 4):
  - "Our task here is the compare two 3D objects, both generated from the same text prompt {Data Prompt}."
  - "I will provide you with some multi-view {normal / RGB / RGB & normal renderings} from the two objects, where the left part is 3D object 1, and the right part is 3D object 2."
  - Note: the figure says "You have four options:" but lists only three.

### Robust ensemble (Sec. 5.2, B.2, D; pp. 5, 14-18)
- **Rationale:** responses vary between runs, so the comparator's output is treated as a categorical distribution. "Estimating with what probability GPT-4V will choose this answer is more useful" than a single sample. This matters most when both choices are equally likely (p. 5).
- **Perturbations** keep the task and criteria unchanged (p. 5, p. 16):
  - **Visual information:** pure RGB, pure normal, or RGB + normal.
  - **Text instruction:** (1) all six criteria jointly, (2) only the criterion of interest ("Separate"), (3) geometry first ("Geo-first": the normals and geometry questions come before the RGB).
  - **View number:** 1 view, 2×2, or 3×3.
  - **Augmentation:**
    - Horizontal flip swaps which object is on the left.
    - Vertical flip swaps the up/down order of the RGB and normal rows.
    - Watermark adds "left"/"right" labels to the image.
  - **Random seed** (p. 5).
- **Final recipe:** "a combination of various view numbers, augmentations, visual information, and individual queries for specific criteria, selecting 4-5 strategies overall for the final combination" (p. 18).

### Elo fitting (Sec. 5.3, B.3; pp. 5-6, 16)
- **Win model** (Eq. 1/3): $\Pr(i \text{ beats } j) = \dfrac{1}{1+10^{(\sigma_j-\sigma_i)/c}}$ with $c=400$. "if the difference is c then the probability of winning will be 1/11" (p. 16). With equal ratings the probability is exactly 1/2, and $\Pr(i\,\text{beats}\,j)+\Pr(j\,\text{beats}\,i)=1$ (Eqs. 4-5).
- **Data:** $A_{ij}$ is the number of times model $i$ beats model $j$, counted over all prompts (p. 5, p. 16).
- **MLE for one pair** (p. 16):
  - $\max \log[\Pr(i\,\text{beats}\,j)^{A_{ij}}\Pr(j\,\text{beats}\,i)^{A_{ji}}]$
  - $= \min A_{ij}\log(1+10^{(\sigma_j-\sigma_i)/c}) + A_{ji}\log(1+10^{(\sigma_i-\sigma_j)/c})$.
- **Objective** (Eq. 2, p. 6): summed over all ordered pairs, $\sigma = \arg\min_\sigma \sum_{i\neq j} A_{ij}\log(1+10^{(\sigma_j-\sigma_i)/400})$.
- **Optimizer:** initialize all $\sigma_i=1000$, then Adam for 10,000 iterations at learning rate 0.1 (p. 6, p. 16).
- **Gauge:** Elo is invariant to adding a constant, so DreamFusion is pinned to 1000 for every criterion (p. 16).
- **Ties:** "we follow Nichol et al. [43] to add a win to both methods" (p. 16).
- **Prompt marginalization:** $\Pr(i \text{ beats } j)=\int \Pr(i \text{ beats } j\mid t)P(t)\,dt$ (p. 16).
- This is the Bradley-Terry model in base-10 Elo units. The paper itself calls it Elo, after Elo 1967 and Nichol et al.

### Human-alignment metrics (pp. 7-8, 17)
- **Method level:** Kendall's tau between a metric's per-model scores and the reference Elo computed from all expert annotations (p. 7).
- **Comparison level:** each question is treated as Bernoulli. $p_i$ is the metric's probability of choosing the first shape and $q_i$ the human probability. Agreement $=\frac{1}{N}\sum_i p_iq_i+(1-p_i)(1-q_i)$, the chance that a random metric sample matches a random human sample (p. 8).
- **Ablation metric** (Eq. 6, p. 17): $\text{L1-dist}(p,q)=\frac{2}{N}\sum_{i=1}^N|p_i-q_i|$ over 78 randomly sampled comparisons. Lower is better. It was used because API limits prevented recomputing Tables 1-2 for each variant.

## Experiments & results

### Setup (pp. 6, 16-17)
- **Models:** 13 text-to-3D models (p. 16).
  - Optimization-based (10): DreamFusion, SJC, Latent-NeRF, Magic3D, Fantasia3D, ProlificDreamer, DreamGaussian, MVDream, SyncDreamer, Wonder3D.
  - Feed-forward (3): Point-E, Shap-E, Instant3D.
  - Official code was used where available, otherwise threestudio. Image-to-3D methods got SDXL images, and all runs used default hyperparameters.
- **Baselines** (p. 6), each computed on 30 uniformly sampled RGB renders per asset:
  - CLIP similarity.
  - Aesthetic score (LAION linear head on CLIP).
  - PickScore, computed on 30 paired renders.
  - "-S" and "-E" variants appear in Table 1. The paper does not define them.

### Table 1: Kendall's tau vs expert Elo ranking (higher is better) (p. 6)

| Method | Alignment | Plausibility | T-G Coherency | Tex Details | Geo Details | Average |
|---|---|---|---|---|---|---|
| PickScore | 0.667 | 0.484 | 0.458 | 0.510 | 0.588 | 0.562 |
| CLIP-S | 0.718 | 0.282 | 0.487 | 0.641 | 0.667 | 0.568 |
| CLIP-E | 0.813 | 0.426 | **0.581** | 0.529 | 0.658 | 0.628 |
| Aesthetic-S | 0.795 | 0.410 | 0.564 | 0.769 | 0.744 | 0.671 |
| Aesthetic-E | 0.684 | 0.297 | 0.555 | 0.813 | 0.684 | 0.611 |
| **Ours** | **0.821** | **0.641** | 0.564 | **0.821** | **0.795** | **0.710** |

The method is best on 4 of 5 criteria and on the average. On T-G coherency CLIP-E is best (0.581), and Ours ties Aesthetic-S at 0.564 (p. 6, p. 7). The biggest margin is plausibility: 0.641 vs a next best of 0.484.

### Table 2: pairwise rating agreement (higher is better) (p. 6)

| Metric | Align. | Plaus. | T-G | Text. | Geo. | Avg. |
|---|---|---|---|---|---|---|
| PickS. | 0.735 | 0.721 | 0.713 | 0.690 | 0.740 | 0.720 |
| CLIP | 0.726 | 0.644 | 0.678 | 0.703 | 0.715 | 0.693 |
| Aest. | 0.798 | 0.698 | 0.753 | 0.817 | 0.780 | 0.769 |
| **Ours** | **0.810** | **0.826** | 0.729 | **0.843** | 0.735 | **0.789** |

The paper says "top-two agreement across all but one criteria" (p. 8). By the table, Ours is second on T-G (0.729 vs 0.753) and third on Geo (0.735, behind Aesthetic 0.780 and PickScore 0.740).

### Table R1: input-perturbation ablation, L1-dist to human (lower is better) (p. 18)
The baseline is RGB + Normal, 2×2, Joint.

| Variant | Alignment | Plausibility | Color-Geo | Texture | Geometry |
|---|---|---|---|---|---|
| Pure RGB | 0.523 | 0.564 | - | **0.354** | - |
| Pure Normal | 0.674 | 0.654 | - | - | 0.579 |
| RGB + Normal (baseline) | 0.518 | 0.672 | 0.628 | 0.444 | 0.510 |
| Text: Joint (baseline) | 0.518 | 0.672 | 0.628 | 0.444 | 0.510 |
| Text: Separate | **0.451** | 0.597 | 0.610 | 0.433 | 0.528 |
| Text: Geo-first | 0.682 | 0.646 | 0.662 | 0.487 | 0.505 |
| Views: 1 | 0.592 | 0.644 | 0.603 | 0.423 | **0.438** |
| Views: 2×2 (baseline) | 0.518 | 0.672 | 0.628 | 0.444 | 0.510 |
| Views: 3×3 | 0.546 | 0.582 | 0.654 | 0.503 | 0.559 |
| Aug: Horizontal Flip | 0.615 | 0.702 | 0.676 | 0.522 | 0.651 |
| Aug: Vertical Flip | 0.764 | 0.695 | 0.754 | 0.738 | 0.708 |
| Aug: Watermark | 0.605 | **0.559** | **0.597** | 0.577 | 0.492 |

Readings from the text (pp. 17-18):
- **RGB renders matter most.** Pure RGB helps texture, "probably because GPT-4V can spend more computational power on the presentation of the textures". Normals are still needed for the geometry criteria.
- **Emphasizing normals hurts.** Results "get worse when the normal maps are emphasized" (Pure Normal, Geo-first).
- **Separate criteria improve most scores**, "especially for 'Text-Asset Alignment'". This is a compute vs accuracy trade-off.
- **Views trade global against local.** One view "can largely improve" the low-level criteria but hurts the global ones. 4 or 9 views fix the global criteria.
- **Watermarks help slightly** by reducing ambiguity when the text refers to image positions. The paper reports watermark as "slightly improves", but in the table it is worse than baseline on alignment (0.605 vs 0.518) and texture (0.577 vs 0.444).
- **Order matters.** Horizontal flip (the same pair, sides swapped) scores worse than baseline on every criterion, so position affects the verdict. The limitations section also names "bias toward certain image positions" (p. 9).

### Fig. S4: ensemble size (p. 19)
- **(a)** As the number of ensembles grows from 1 to 11, the L1-distance falls and so does the spread between ensemble strategies. "the alignment performance is not sensitive to particular choice of input perturbations when the number of ensembles is large enough" (p. 18).
  - Values read from the plot, so approximate: median about 0.58 at 1, about 0.49 at 2, about 0.46 at 3, about 0.43 at 4, about 0.41 at 5, flattening to about 0.37-0.38 by 9-11.
- **(b)** Radar of 1 − distance. GPT-ensemble beats CLIP, PickScore, Aesthetic and GPT-single on all five criteria (p. 19).

### Holistic results (Fig. 5, p. 8; Table R2, p. 20)
- **Average Elo across criteria:** MVDream 1362, Latent-NeRF* 1238, ProlificDreamer* 1236, Instant3D 1208. The next tier is about 1100 (p. 8). * means the threestudio implementation.
- MVDream is first on all criteria, about 100 Elo above the runners-up. Places 2-4 are within 30 Elo of each other (p. 8).
- ProlificDreamer is strong on alignment, geometry and texture but weak on plausibility (p. 8).

**Table R2: top-4 per criterion (p. 20)**

| Rank | Alignment | Plausibility | Color-Geo | Texture | Geometry |
|---|---|---|---|---|---|
| 1st | MVDream | MVDream | MVDream | MVDream | MVDream |
| 2nd | ProlificDreamer | Latent-NeRF | Latent-NeRF | ProlificDreamer | ProlificDreamer |
| 3rd | Latent-NeRF | Instant3D | ProlificDreamer | Latent-NeRF | Latent-NeRF |
| 4th | Instant3D | Dreamfusion | Instant3D | Instant3D | Instant3D |

DreamFusion's good plausibility is attributed to "its geometry regularization" (p. 19).

### Extension: diversity (Sec. 6.3, p. 8)
- Each method produces 9 assets from different seeds, each rendered from one fixed camera and tiled in a 3×3 grid per side. GPT-4V is then asked which side is more diverse.
- Qualitative only, because generation is compute-heavy.

### Qualitative examples and failures (Fig. 4 p. 7; Fig. S5 p. 20; Fig. S6 p. 21)
- **Fig. 4:** the judge cites concrete visual evidence, for example "The texture on the left has more blur and less sharpness" and "When observing the local geometry of the normal maps, the right object exhibits sharper details".
- **Failure 1, counting** (p. 19): GPT-4V "fails to detect the mismatch in the number of balloons".
- **Failure 2, low-level noise** (p. 19): on a teddy bear pair the left object had multiple faces and a leg, a severe plausibility failure. GPT-4V "demonstrates sensitivity to low-level noise, consequently overlooking the overarching issue". The authors suggest that more views could fix this.
- **Fig. S5, partly wrong answers:** in the teddy example the judge preferred the right object on texture and geometry because it showed "more intricate texture". The figure marks some of these per-criterion answers as wrong.

## Limitations
The authors list these themselves (p. 9):
- **Small scale.** Experiments and user studies are small (234 comparisons) and need scaling up.
- **Hallucinations, and "bias toward certain image positions".** Ensembling only mitigates them.
- **Gamable.** "a good metric should be 'un-gamable'". Adversarial patterns could earn high scores without high-quality 3D.
- **Cost.** API limits apply, and the number of comparisons grows quadratically with the number of models. Smart prompt selection is suggested as future work.

These follow from the setup:
- **Unequal information.** Experts saw scrubbable 360° videos, while GPT-4V saw a static grid (p. 17).
- **No in-context examples** were used, because of API limits (p. 13).
- **Ablations use a proxy metric.** They measure L1 on 78 comparisons, not Tables 1-2 (p. 17).
- **General users are too noisy.** Kappa was about 0.3, so the calibration labels depend on experts (p. 17).
- **Inconsistencies in the text:**
  - "ten main categories" vs 11 listed.
  - "four options" vs 3 listed.
  - "Sec R1" should read Table R1.
  - Section C.1 is titled "Text-to-image Models" but lists text-to-3D models.

## Key terms (glossary)

| Term | Definition |
|---|---|
| Meta-prompt | The GPT-4V conversation that generates evaluation prompts from subject and property lists at a chosen complexity and creativity (p. 4, p. 22). |
| 3D-aware prompt | Instruction template plus multi-view RGB/normal image pair given to GPT-4V for one comparison (p. 9). |
| Robust ensemble | Several judge calls on perturbed but equivalent inputs, aggregated into a choice probability (p. 5). |
| Elo rating | $\sigma_i$ such that $\Pr(i\succ j)=1/(1+10^{(\sigma_j-\sigma_i)/400})$, fit by MLE (pp. 5-6, 16). |
| Pairwise rating agreement | $\frac1N\sum p_iq_i+(1-p_i)(1-q_i)$, the chance that a metric sample matches a human sample (p. 8). |
| L1-dist | $\frac2N\sum|p_i-q_i|$, the ablation proxy for misalignment (p. 17). |
| Texture-geometry coherency | Whether texture and geometry agree locally. For example, a flower should look like a flower in both the RGB and the normal map (p. 6, p. 15). |
| Kendall's tau | Rank correlation between a metric's per-model ranking and the expert Elo ranking (p. 7). |
| Cohen's kappa | Inter-annotator agreement corrected for chance. Experts > 0.53, general users about 0.3 (p. 17). |

## Relations to other work
- **Elo for generative models:** Nichol et al., GLIDE (arXiv:2112.10741), which also uses the tie rule (p. 5, p. 16); and Shi et al. 2020 [61] (p. 5).
- **LMM-as-judge and its biases:**
  - Zhang et al., "GPT-4V(ision) as a generalist evaluator for vision-language tasks" (arXiv:2311.01361) [74].
  - Zheng et al., "Judging LLM-as-a-judge with MT-Bench and Chatbot Arena" (arXiv:2306.05685) [75]. Both are cited for position bias (p. 9).
  - Yang et al., "The Dawn of LMMs" (arXiv:2309.17421) [71], the source of the ensembling and visual-watermark ideas (p. 5, p. 14, p. 16).
- **Baseline metrics:**
  - CLIPScore (Hessel et al., arXiv:2104.08718).
  - LAION Aesthetic predictor (Schuhmann et al., LAION-5B, arXiv:2210.08402).
  - PickScore / Pick-a-Pic (Kirstain et al., arXiv:2305.01569).
  - Dream Fields CLIP R-precision (Jain et al. 2022).
- **Prompt benchmarks:** T3Bench (arXiv:2310.02977) and HRS-Bench. Both use curated prompt sets, which this paper complements with a generator (p. 2).
- **Reasoning prompts:** chain-of-thought (arXiv:2201.11903) and graph-of-thoughts (arXiv:2308.09687) are cited for asking the judge to explain before answering (p. 5).
- **Distribution metrics for unconditional 3D** (Achlioptas 2017; PointFlow; Lopez-Paz C2ST, a classifier two-sample test) are described as not applicable to text-conditioned tasks (p. 2).

## Practical takeaways for builders
- **Judge pairwise, never absolute.** Ask "which of these two is better on criterion X", turn many such answers into ratings with a Bradley-Terry/Elo MLE, and pin one anchor model to a fixed value (p. 5, p. 16).
- **Show both RGB and world-space normals in the same layout.** RGB carries most of the signal. Normals are needed for geometry judgments, but foregrounding them hurts (pp. 5, 17-18).
- **Pick the view count per criterion.** Use a single view or close-up for low-level texture and geometry detail, and 2×2 or 3×3 for global plausibility and alignment (p. 18).
- **Ask one criterion per call** when accuracy matters more than cost (p. 18).
- **Require analysis before the verdict.** Give a fixed final-answer line that can be parsed, and discourage "cannot decide" (p. 15).
- **Run every pair in both left/right orders and ensemble.** A side swap changes agreement, which is position bias (Table R1, p. 18). Use 4-5 perturbation strategies (p. 18), and treat the output as a probability, not a single vote (p. 5).
- **Label the panels inside the image** ("left"/"right" watermark) to reduce ambiguity about which panel the text means (p. 18).
- **Count ties as a half-win for each side** (a win added to both) (p. 16).
- **Calibrate against experts, not crowds.** Lay users reached kappa about 0.3 even after training. Experts reached > 0.53 (p. 17).
- **Watch for known failure modes:** counting errors, and over-weighting low-level noise or "intricate texture" while missing global structural defects (p. 19-20).

## Notable quotes
- "we posit that GPT-4V is capable of conducting similar 3D model evaluation tasks." (p. 2)
- "Using world-space surface normal renders leads to better results because they provide geometric information about the surface and allow reasoning for correspondence between views." (p. 5)
- "we are not interested in sampling one instance of how GPT-4V would make a decision. Instead, estimating with what probability GPT-4V will choose this answer is more useful." (p. 5)
- "IMPORTANT: PLEASE USE THE THIRD OPTION SPARSELY." (p. 15)
- "Note that meaningless noise is not considered as high-frequency details." (p. 15)
- "GPT-4V can also process some systematic errors, such as bias toward certain image positions" (p. 9)
- "a good metric should be 'un-gamable'." (p. 9)
- "GPT-4V demonstrates sensitivity to low-level noise, consequently overlooking the overarching issue with the object on the left." (p. 19)
- "The average user agreement (measured by Cohen's kappa) among these users can barely reach 0.3." (p. 17)

## Source map

| Section | PDF pages |
|---|---|
| Title, abstract, Fig. 1, 1 Introduction | 1-2 |
| 2 Related Work | 2-3 |
| 3 Method overview | 3 |
| 4 Prompt generation (Fig. 2) | 3-4 |
| Fig. 3 comparator / ensemble illustration | 4 |
| 5.1 Pairwise comparison, 5.2 Robust ensemble, 5.3 Elo (Eq. 1) | 5 |
| Tables 1-2, Eq. 2, 6 Results setup and criteria | 6 |
| Fig. 4 examples, expert annotation, 6.1 alignment | 7 |
| Fig. 5 radar, Fig. 6 diversity, 6.2-6.3 | 8 |
| 7 Discussion and limitations; references begin | 9 |
| References | 9-12 |
| A Overview, B.1 Prompt generator, B.2 Evaluator | 13-14 |
| Fig. S1 subjects and properties, Fig. S2 generated prompts | 14 |
| Fig. S3 verbatim evaluator prompt | 15 |
| B.2 perturbations, B.3 Elo derivation (Eqs. 3-5), C.1 models | 16 |
| C.2 user study details, D ablation metric (Eq. 6), D.1 | 17 |
| Table R1, D.1 discussion, D.2 output ensemble | 18 |
| Fig. S4 ensemble ablation, E.1 ranking, E.2, F failure cases | 19 |
| Table R2, Fig. S5 failure cases | 20 |
| Fig. S6 more examples | 21 |
| Figs. S7-S8 meta-prompt conversation | 22-23 |
