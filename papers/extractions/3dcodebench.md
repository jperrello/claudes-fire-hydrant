# 3DCodeBench (arXiv:2606.01057, 2026): extraction for the M-JUDGE rebuild

Full note: `site/docs/3dcodebench.md`. Pages are PDF pages.

## Why it matters to us
It **measures a VLM pairwise judge against 2,508 human pairwise votes** on Blender-generated assets (App. F). It also validates automatic metrics against human Bradley–Terry Elo.

Caveat: this is **geometry only**. Meshes are re-skinned gray (p. 34), so texture quality is never judged. Use it as a protocol template and an agreement ceiling.

## Protocols worth copying
- **Human arena** (pp. 34–35):
  - Blind side by side, with identities hidden until after the vote.
  - Each side is orbitable and zoomable, and the camera auto-fits the bounding box.
  - Four verdicts: A better / B better / Tie / Both bad.
  - Side order is set by a deterministic per-vote swap bit. Un-swapped identities, prompt and voter fingerprint are logged.
  - A persistent tip box lists 3 rules that "materially affect vote quality in pilot runs": (i) judge only the target property, (ii) wait for both to load, (iii) rotate and zoom from several angles.
- **Bradley–Terry fit** (p. 6):
  - MLE in log-strength space, with ties and both-bad scored 0.5/0.5 (LMArena convention).
  - Recentered to mean 1000, at 400/ln 10 Elo per logit, with 1000-resample bootstrap 95% CIs.
  - A win-rate matrix with n per cell checks whether an Elo gap is backed by enough head-to-head votes (p. 35).
- **VLM judge** (pp. 35–36, 39):
  - Greedy decoding (T=0) at thinking=low.
  - Sides anonymized as "System A / System B".
  - 4 canonical renders per side (45/135/225/315°), plus the reference views when available.
  - Strict single-line JSON `{"winner": a|b|tie|both_bad, "reasoning": 1–3 sentences}`.
  - Position control uses **one** random order per pair: `Random(vote_id).random() < 0.5`. They do **not** run both orders.
- **Judge prompt** (verbatim, abridged by the authors, p. 39): "You are an impartial judge in a 3D-modeling arena. Two anonymous AI systems were each given the SAME prompt … We rendered the resulting 3D object from four canonical viewpoints. Your job is to decide which side better matches the prompt, judging only from the renders.... # Verdict options a / b / tie / both_bad. # Criteria (weighted in order) 1. Object identity. 2. Structural correctness. 3. Geometric detail. 4. For image-to-3D: faithfulness to the reference images. Color/material is NOT a criterion. # Output format Output STRICTLY a single JSON object {"winner": ..., "reasoning": ...}."
- **Metrics** (pp. 24–25):
  - View-paired cosine at the same camera, **averaged** over 4 views. The max over views is rejected as "the easiest viewpoint to match".

## Numbers: how well the judge agreed with humans
- **Image judges on doubly-decisive A/B rows** (Table F.2, p. 40):

  | Judge | Accuracy | κ | Coverage |
  |---|---|---|---|
  | Gemini 3.1 Pro | **77.1%** | +0.542 ("substantial") | 94.2% |
  | Gemini 3 Flash | 75.6% | +0.513 | 98.3% |
  | Gemini 3.1 Flash Lite | 74.7% | +0.494 | 98.2% |
  | Gemma 4 31B | 74.0% | +0.479 | 98.0% |

- **Four-verdict exact match** is only 62.5–64.7%. Chance is 25% and the majority baseline is 44.1% (p. 39).
- **Code-only judges** reach 62.6–67.7% A/B accuracy, κ 0.25–0.35 (pp. 39–40).
- **A visual reference anchor adds 2–3 pp** for every image judge. Pro scores 78.0% on prompts with reference images vs. 76.0% with text only. The gap vanishes in code mode (p. 40).
- **Metric vs. human Elo, per model (n=12)** (p. 18):
  - SigLIP-2 view-paired r=0.964.
  - DINOv3 ρ=0.972.
  - Uni3D 3D–3D r=0.923.
  - Chamfer r=0.848.
  - Executability r=0.459, ρ=0.287. Passing the gate does not equal quality.

## Failure modes and biases measured
1. **Abstention collapse:** Flash, Flash Lite and Gemma give tie/both_bad 0–3.1% of the time, vs. **15.6% for humans**. Only Pro abstains (8.7% image, 12.6% code). Abstaining costs Pro ~4 pp of coverage for +1.5 pp accuracy (p. 40).
2. **The embedding metric penalizes better geometry.** SigLIP-2 "weights global appearance over fine geometric correctness". Hand inspection found "several visually better fixes scoring lower" (p. 33). This mirrors our old judge's lack of gradient.
3. **Self-critique by small models over-fixes.** The strongest model accepts 41% of baselines at the first iteration, vs. 3–13% for smaller ones. Revert rates run 11% vs. 26–28%. Use a revert-on-break guard and a "When in doubt, prefer NEEDS_FIX:NO" bias (pp. 30, 33).
4. **No human test–retest or inter-annotator agreement is reported.** The vote counts are inconsistent across sections (2,500 / 2,560 / 3,098 / 3,100). Our calibration page must measure its own noise ceiling.

## Concrete requirements for game2
1. **Score pairwise A/B only.** Our judge returns a winner, never an absolute 0–10. Report accuracy on decisive rows plus Cohen's κ. Target ≥ 0.74 accuracy and κ ≥ 0.48, the weakest image judge here (p. 40). This replaces drifting absolute scores.
2. **Run both orders and treat disagreement as a tie.** The paper used a single random order (p. 36), which is weaker than our plan (c). Log un-swapped identities and keep a deterministic seed per pair (`hash(pair_id)`) for reproducibility (pp. 35–36).
3. **Fit Bradley–Terry with ties = 0.5/0.5.** Elo = 1000 + (400/ln 10)·logit, with 1000-resample bootstrap 95% CIs. Show a win-rate matrix with n per cell and refuse to rank rungs whose CI overlaps (pp. 6, 35).
4. **Judge input:** the same 4 cameras for both sides, rendered at identical camera, light and scale, for example 45/135/225/315° (pp. 24, 36). Average any embedding metric across views and never take the max (p. 24).
5. **Judge prompt:** copy the p. 39 contract but invert criterion 4. Name the single property being judged (e.g. "surface/material realism at game-camera distance"), forbid other criteria explicitly (as they forbid colour), and require JSON output.
6. **Keep tie/both_bad as options and track the abstention rate.** If it falls below ~5% while humans are at ~15%, the judge is over-committing (p. 40).
7. **Always include a visual anchor.** Show the ladder rung or CC0 reference image in the prompt. It is worth +2–3 pp (p. 40).
8. **Never judge from code.** It costs ~10 pp of accuracy, and Flash Lite in code mode weights "surface-code style over geometric intent" (pp. 39–40).
9. **Human calibration page (plan d):** blind, randomized and logged order, four buttons, the 3-rule tip box, and orbit or 4 views plus a crop. ~50 pairs is far below their 2,508, so report agreement with a binomial CI. Add 5–10 repeated pairs to measure the user's own test–retest ceiling, which the paper lacks (p. 35).
10. **Validate every deterministic metric (plan a) against human or ladder order before gating on it.** Here executability correlated at only r=0.46 (p. 18). Report Pearson and Spearman per metric vs. ladder rung index.
11. **DINOv3 ViT-L/16 view-paired cosine** (`facebook/dinov3-vitl16-pretrain-lvd1689m`) is a cheap shape check. It is deliberately appearance-insensitive, so it is not a texture metric (p. 24). SigLIP-2 misses fine detail (p. 33).
12. **Failed builds or renders score worst, never "missing"** (p. 25).
13. **Any automatic fix loop driven by the judge needs revert-on-break and a "prefer accept when in doubt" bias** (pp. 30, 33).

## Cited papers worth reading
- 3DGen-Bench (2025, arXiv:2503.21745): human preference for 3D generators.
- DINOv3 (2025, arXiv:2508.10104) and SigLIP 2 (2025, arXiv:2502.14786).
- CADCodeVerify (2024, arXiv:2410.05340): VLM visual self-verification.
- VIGA (2026, arXiv:2601.11109): write-run-render loop.
