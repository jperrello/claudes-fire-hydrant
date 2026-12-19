# 3DGen-Bench (arXiv:2503.21745v3): extraction for the M-JUDGE rebuild

Full note: `site/docs/3dgen-bench.md`. 33 pages read completely (text layer; figures captions only).

## What it is
Human-preference benchmark for 3D assets. 47 paid experts, 11,220 assets, 68,400 cleaned pairwise votes and
56,100 absolute scores on 5 criteria. Two learned judges (CLIP reward model, fine-tuned LLaVA), benchmarked against
GPT-4V and generic image metrics by agreement with experts (pp. 7–8, 13–14).

## Protocols worth copying
- **Stimulus:** per asset, three 360° videos: normal map, textureless geometry, full RGB (p. 7). Judges take
  4-view 2×2 grids of normals AND RGB (pp. 9–11).
- **Pairwise vote options per dimension:** A better / B better / Tie / Both bad. Identities hidden until all five
  dimensions are voted (p. 7).
- **Five independent criteria** (p. 6): Geometry Plausibility, Geometry Details, Texture Quality ("realistic
  material representation and appropriate coloring" + "seamlessness across different viewing angles"),
  Geometry-Texture Coherence ("Texture maps should neither make up nor cover up geometric details", p. 25),
  Prompt-Asset Alignment.
- **Absolute scoring needs anchoring even for humans:** "Even with highly detailed instruction documentation, it
  remains challenging to ensure scoring consistency." Fix: show all candidates for a prompt together, rank first,
  then score; ranges [0,9], [0,4], [0,1] (p. 8).
- **Human label QA** (p. 8): gold pairs 287 (2%) labelled by authors; 240 of 456 packs (52.6%) double-annotated;
  "strong conflict" = one says left, other says right; tie/both-bad rate flags lazy raters. Score QA: rank-vs-score
  order consistency, 336 gold models (3%), inter-annotator conflict, tolerance |Δ| ≤ 1.
- **Packs:** 30 pairs per pack, 13,680 pairs total (p. 8). Cost: $6/h, ~$4,700 (p. 7).
- **Agreement metric:** pairwise rating alignment = E[p·q + (1−p)(1−q)], p = predicted P(left wins) via softmax
  over the two scores, q = human vote (p. 13). Ranking: Kendall's τ vs expert Elo (p. 14).
- **Elo:** initial 1,000, K = 32 (p. 14).
- **Pairwise judge prompt (verbatim, Fig. S7, p. 25), per dimension:** "What do you think about the "Texture
  Quality" of these two 3D models, which underscore both aesthetic quality and view-consistency. As the former
  encompasses aspects such as realistic representation of materials and appropriate coloring, the latter
  prioritizes uniformity and seamlessness across various viewing angles. Please compare two models, choosing from
  "Model_0 is better", "Model_1 is better", "Equally good/bad". And try to provide reasoning explanations."
  Preceded by a free description of each model ("The NORMAL rendering… The RGB rendering…"): describe first,
  then compare.
- **GPT-4V was used only to write explanations for labels humans had already decided** (Figs. S4–S5, p. 25),
  never to produce labels.

## Numbers that matter for us (agreement with experts)
| Judge | Pairwise T→3D | Pairwise I→3D | τ T→3D | τ I→3D |
|---|---|---|---|---|
| HPSv2.1 | 0.505 | – | 0.478 | – |
| Aesthetic | 0.535 | 0.560 | 0.422 | 0.513 |
| CLIP | 0.661 | 0.531 | 0.635 | 0.210 |
| MV-LLaVA (trained on GPT-4V pseudo-labels) | 0.501 | **0.457** | −0.056 | **−0.231** |
| GPTEval3D (GPT-4V, pairwise) | 0.677 | 0.670 | 0.622 | 0.600 |
| 3DGen-Eval (LLaVA on human labels) | 0.672 | 0.731 | 0.667 | 0.744 |
| 3DGen-Score (CLIP reward model) | **0.725** | **0.767** | **0.711** | **0.856** |
(Tables 2–5, pp. 13–14.) Texture Quality: GPT-4V 0.699 / 0.714 pairwise; 3DGen-Score 0.760 / 0.778.
Unseen generator (Instant-Mesh, 130 pairs): GPT-4V 0.763, 3DGen-Eval 0.708, 3DGen-Score 0.780 (Table 6, p. 15).

## Failure modes / biases measured
- VLM trained on VLM labels is **below chance and anti-correlated** with humans (above). Our old critic's
  anti-correlation with itself is consistent with this.
- MLLM "irreproducibility, where variations in prompts or even input timing can lead to different outputs" (p. 8).
- Generic image-preference metrics (HPS, PickScore, Aesthetic, OpenShape) are ≈ chance on 3D (p. 13).
- Absolute-score data skews low; authors had to inject 6k OmniObject3D scans as full-score anchors (p. 23).
- Single-dimension rewards leak into other dimensions (p. 17); reward weight λ too high leads to collapse (p. 18).
- Weakest dimension everywhere: Prompt-Asset Alignment (≈0.59–0.71).

## Requirements for game2
1. **Pairwise only, never absolute, for the VLM judge.** Output ∈ {A, B, equal}; three-way choice wording from
   Fig. S7 (p. 25). Absolute scales drift even for trained humans (p. 8).
2. **Render normals + textureless clay + RGB for every pair.** 4 views each as a 2×2 grid, same cameras for both
   sides (pp. 7, 9–11). Add a normal-only pass to the material ladder so normal-strength rungs are judged on normals.
3. **Score Texture Quality, Geometry Details and Geometry-Texture Coherence as separate verdicts.** Use the p. 6
   definitions verbatim in the prompt; one verdict per call or per field (p. 6, Fig. 4 "mutually independent").
4. **Describe-then-compare prompt order:** the judge writes a NORMAL and RGB description of each image set before
   any verdict (Fig. S7, p. 25).
5. **Coherence check for C12:** flag texture detail that has no normal-map support ("make up") or albedo that hides
   bevels ("cover up") (p. 25). Deterministic version: correlation of albedo high-pass vs normal energy per
   frequency band.
6. **Calibration page metric:** report pairwise rating alignment E[pq+(1−p)(1−q)] and plain % agreement on the
   ~50 pairs (p. 13). Target ≥ 0.75 is above what GPT-4V reached here (0.67–0.76), so treat 0.70 as realistic
   pass and 0.75 as stretch.
7. **Seed the calibration set with gold pairs:** ≥ 2–3% of pairs with known answers (ladder rung n vs n+3) to catch
   inattentive clicks; repeat ~half the pairs in swapped order to measure self-consistency (p. 8).
8. **Track tie rate:** if the user or the VLM picks "equal" far above baseline, flag it (p. 8, lazy-annotator check).
9. **Rating model:** Elo init 1000, K=32 (p. 14), or Bradley-Terry fit (equivalent target; BT preferred for a
   fixed batch). Report Kendall τ of the judge's ladder order vs the true rung order; target τ ≥ 0.7 (3DGen-Score
   reached 0.71–0.86, p. 14).
10. **Ladder anchors = professional assets at full quality, as in 3DGen-SP** (6k scans given full score, p. 23):
    the CC0 reference is the top rung, degradations below it.
11. **Never train or tune the judge on VLM-generated labels** (MV-LLaVA result, pp. 13–14). Only human 2AFC or
    ladder-known orderings count as ground truth.
12. **Do not use CLIP/aesthetic/HPS scores as gates** (≈0.50–0.56 agreement, p. 13). A CLIP-style learned scorer only
    becomes useful after fine-tuning on thousands of human pairs, which we will not have.
13. **Show both candidates for the same object** (pairs share prompt, p. 7). Mismatched references, as in the old
    judge, break the comparison.

## Cited papers worth reading
- GPTEval3D: "GPT-4V(ision) is a Human-Aligned Evaluator for Text-to-3D Generation", Wu et al., CVPR 2024
  (no arXiv ID stated; pairwise GPT-4V + Elo protocol).
- T³Bench, He et al., 2023, arXiv:2310.02977.
- DreamReward / 3DRewardDB, Ye et al., 2024 (no ID stated).
- Bootstrap3D / MV-LLaVA, Sun et al., 2024, arXiv:2406.00093.
- Chatbot Arena / MT-Bench: "Judging LLM-as-a-judge…", L. Zheng et al., NeurIPS 2023 (position bias, Elo).
- ImageReward, J. Xu et al., NeurIPS 2023; Pick-a-Pic, Kirstain et al., NeurIPS 2023; HPSv2, arXiv:2306.09341.
- OmniObject3D, T. Wu et al., CVPR 2023 (real scanned assets as anchors).
