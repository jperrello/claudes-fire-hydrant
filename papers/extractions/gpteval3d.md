# GPTEval3D: implementation extraction for the game2 judge (M-JUDGE)

Paper: Wu, Yang, Li et al., "GPT-4V(ision) is a Human-Aligned Evaluator for Text-to-3D Generation", arXiv:2401.04092v2 (2024). Full note: `site/docs/gpteval3d.md`.

## What it does
A vision LLM judges two assets side by side as multi-view RGB and world-space normal renders, one asset left and one right. For each criterion it writes an analysis, then answers Left, Right or Cannot decide (pp. 5, 15). Answers to perturbed but equivalent inputs are ensembled into a choice probability (p. 5). Elo ratings are then fit to the win counts by maximum likelihood (pp. 6, 16).

## Protocol
- **Renders.** Each asset gets 1, 4 (2×2) or 9 (3×3) renders from evenly spaced cameras. Each view also gets a normal map in the same layout. The two assets are concatenated into one image (p. 5, p. 13).
- **Prompt.** Verbatim in Fig. S3 (p. 15) and in the full note. Key lines:
  - "Low-Level Texture Details. Focus on local parts of the RGB images. Assess which model effectively captures fine details without appearing blurry … Note that overly abstract and stylized textures are not desired"
  - "Low-Level Geometry Details. Focus on the local parts of the normal maps … Note that meaningless noise is not considered as high-frequency details."
  - "focus on one of them at a time. Try to make independent decisions between these criteria."
  - "IMPORTANT: PLEASE USE THE THIRD OPTION SPARSELY."
- **Instruction tips** (p. 5): say the images are views of one 3D object, name the image features to use for each criterion, and ask for reasoning before the answer.
- **Perturbations** (p. 16):
  - Modality: RGB, normal, or both.
  - Criteria: all jointly, one per call, or geometry first.
  - Views: 1, 2×2 or 3×3.
  - Swap left/right, or swap the RGB and normal rows.
  - "left"/"right" watermark.
  - Random seed.
- **Final recipe.** "4-5 strategies overall" (p. 18).
- **Ensemble size** (Fig. S4a, p. 19, values read from the plot). L1 distance to humans is about 0.58 with 1 sample, about 0.43 with 4, and about 0.37 with 11. Past about 8 samples the choice of strategy hardly matters.

## Fitting math (pp. 5-6, 16)
- **Win model.** $P(i\succ j)=1/(1+10^{(\sigma_j-\sigma_i)/400})$. A 400-point gap gives a 10/11 win probability.
- **Data.** $A_{ij}$ = wins of $i$ over $j$, pooled over prompts.
- **Loss.** $\min_\sigma\sum_{i\ne j}A_{ij}\log(1+10^{(\sigma_j-\sigma_i)/400})$.
- **Optimizer.** Initialize every $\sigma_i=1000$. Adam, learning rate 0.1, 10,000 iterations.
- **Anchor.** One model is pinned at 1000.
- **Ties.** A tie adds one win to both sides (the GLIDE rule).

## Human alignment
- **Annotators.** 20 graphics grad students, 234 comparisons, 3 experts per criterion, using scrubbable 360° videos. Experts reached κ > 0.53, while about 53 trained lay users reached about 0.3 (p. 17).
- **Kendall τ vs expert Elo ranking** (Table 1, p. 6): alignment 0.821, plausibility 0.641 (next best 0.484), T-G coherency 0.564 (CLIP-E better at 0.581), texture 0.821, geometry 0.795, **average 0.710** (Aesthetic 0.671).
- **Per-comparison agreement** $rac1N\sum p_iq_i+(1-p_i)(1-q_i)$ (Table 2, p. 8): 0.810 / 0.826 / 0.729 / 0.843 / 0.735 in the same order, **average 0.789**. The Aesthetic predictor averages 0.769 and does better on T-G (0.753) and geometry (0.780).

## Ablation (Table R1, p. 18; L1 = (2/N)Σ|p−q|, lower is better)
- **Texture:** pure RGB 0.354, 1 view 0.423, one criterion per call 0.433, baseline (RGB + normal, 2×2, joint) 0.444, 3×3 0.503.
- **Geometry:** 1 view 0.438, watermark 0.492, baseline 0.510, pure normal 0.579.
- **Alignment:** one criterion per call is best at 0.451.
- **Left/right swap:** worse than baseline on every criterion, e.g. texture 0.522 vs 0.444 and geometry 0.651 vs 0.510. The paper names "bias toward certain image positions" (p. 9).
- **Normals:** emphasizing normal maps is slightly worse.

## Failure modes
Position bias, hallucination, gameability, quadratic cost (p. 9); miscounting; over-rewarding low-level noise and "intricate texture" while missing global defects (p. 19, Fig. S5).

## CONCRETE requirements for game2
1. **Pairwise only.** Remove all 0-10 scores. For each criterion the judge writes an analysis, then answers Left, Right or Cannot decide. Discourage ties with the verbatim "USE THE THIRD OPTION SPARSELY" (p. 15).
2. **Both orders, every pair.** Run A|B and B|A, then combine them into $p$(ours wins). Log the order-disagreement rate as a judge-health metric (Table R1, p. 18; p. 9).
3. **Ensemble of 4-5 or more perturbations per pair:** both orders × {close-up, 2×2 turntable} × {RGB, RGB + normal}, with "LEFT"/"RIGHT" burned into each panel. About 8 samples, where Fig. S4a flattens (pp. 16, 18-19).
4. **Match the crop to the criterion,** replacing our single "most textured" crop with fixed camera presets: texture = one-view RGB close-up (pure RGB scored best, 0.354); bevel/wear/geometry = add same-layout world-space normals, never normals alone; plausibility = 2×2 or 3×3 turntable (Table R1, p. 18).
5. **One criterion per call** for texture detail, texture-geometry coherency (where the wear sits), and geometry detail (p. 18).
6. **Port the Fig. S3 wording for criteria 3-5.** Keep "meaningless noise is not considered as high-frequency details" and "overly abstract and stylized textures are not desired". Add game2 rules such as tiling repetition and texel density (p. 15).
7. **Fit Bradley-Terry/Elo** with c = 400. Initialize at 1000. Use Adam with learning rate 0.1 for 10,000 iterations, or IRLS, which fits the same model. Count a tie as a win for both sides.
   Pin the **untouched CC0 asset (ladder rung 0) at 1000**; ours lands between rungs, giving a gradient even when it loses to rung 0 (pp. 6, 16).
8. **Same-object pairs only.** The paper only compares outputs from the same prompt (p. 4). For us, ladder rungs and references must be the same object class as our asset. This fixes our mismatched references.
9. **Human calibration page.**
   - About 50 pairs (rungs vs rungs and ours vs rungs), with the same renders the judge sees. The user picks a side or marks "can't tell".
   - Compute $\frac1N\sum p_iq_i+(1-p_i)(1-q_i)$ and Kendall τ on the rung order.
   - Pass: agreement ≥ 0.75 (the paper reaches 0.789 on average and 0.843 on texture) and τ ≥ 0.7 (the paper reaches 0.710).
   - Repeat 10 pairs to measure the user's own consistency. The paper's analogue is expert κ > 0.53 (pp. 6, 8, 17).
10. **Tuning metric.** When judge prompts or crops change, score them with $\frac2N\sum|p_i-q_i|$ against the stored human labels (Eq. 6, p. 17).
11. **Guards.**
    - The deterministic measurements in (a) veto the judge on counts and structure, since the judge misses both (p. 19).
    - Include a ladder rung with *added* noisy normal energy, to catch the judge rewarding noise read as "intricate" detail (p. 19, Fig. S5).
12. **Cost.** Pair counts grow quadratically (p. 9). Compare our asset only against the 2-3 adjacent rungs. Run the rung-vs-rung round robin once, then cache it.

## Cited papers worth reading
- Zheng et al., "Judging LLM-as-a-judge with MT-Bench and Chatbot Arena", 2023, arXiv:2306.05685 (position bias, Arena BT).
- Zhang et al., "GPT-4V(ision) as a Generalist Evaluator for Vision-Language Tasks", 2023, arXiv:2311.01361.
- Yang et al., "The Dawn of LMMs", 2023, arXiv:2309.17421 (ensembling, visual markers).
- Nichol et al., "GLIDE", 2021, arXiv:2112.10741 (Elo and tie rule).
- "Pick-a-Pic" 2023 arXiv:2305.01569; "T3Bench" 2023 arXiv:2310.02977.
