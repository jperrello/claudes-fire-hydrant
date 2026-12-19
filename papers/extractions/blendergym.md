# paper_blendergym: extraction for the M-JUDGE rebuild

Source: Gu et al., "BlenderGym", arXiv:2504.01786 (2025), 24 pp. Full note: `site/docs/blendergym.md`.

## What it is
- 245 Blender start→goal edit tasks: geometry 50, lighting 40, material 40, blend shape 75, placement 40 (p. 3).
- Final scoring is deterministic against a known goal: photometric loss, N-CLIP (1 − CLIP) and Chamfer distance. There is no human or AI judge (p. 2).
- Inside the generation loop, a **pairwise VLM verifier** picks the candidate render "visually more similar to the goal" (p. 22).
- The paper measures that verifier against humans.

## Protocols
- **Verifier** (pp. 5, 20, 22):
  - Candidates are paired "in sequential order", giving a single-elimination bracket.
  - Both renders are concatenated horizontally beside the goal image, and the answer is "left" or "right".
  - Each pair is shown in **one order only**.
  - The same model generates and verifies.
- **ScaledSelect** (Alg. 1, p. 7): run the bracket k times over a **shuffled** candidate list, then run a bracket among the k winners. k ∈ {1, 2, 4, 8, 16, 32, 64}.
- **Views** (pp. 4, 10):
  - At least 3 fixed, hand-picked views per scene, including one elevated "comprehensive view". Every object appears in at least one view.
  - 2 views go to the model, and the rest are evaluation-only.
- **Human alignment** (p. 6):
  - 1 instance per task. Every pairwise decision the verifier made was re-asked of humans: 7,950 judgments from 50 participants.
  - Alignment = matching picks / all pairs.
- **Verifier prompt, verbatim** (p. 22): "Here is the goal model rendering (the image is concatenated by camera renders from different angles): [goal] Below, I show two different models (...). Which one is visually more similar to the goal model rendering? [Candidate 1 left | Candidate 2 right] Return ... a single word ... either "right" or "left"." The worked example in the prompt reasons before giving the verdict.

## Numbers
- **Alignment with humans** (Fig. 4, p. 6):
  - Random 0.5. GPT-4o ≈0.55, Gemini 1.5 Flash ≈0.60, GPT-4 Turbo ≈0.63 (read from plot). Claude 3.5 Sonnet **0.66**.
  - **Inter-human 0.79.** Humans disagree on 21% of "closer to goal" pairs.
- **Scaling** (Fig. 5, p. 7), InternVL2-8B choosing from fixed 32-candidate trees:
  - N-CLIP (×10⁻²) falls from ≈3.5 at 33 queries to ≈2.3 at 2112 queries, while the best candidate in the pool is ≈1.3.
  - Scaled 8B beats GPT-4o and Claude at 33–132 queries.
- **Allocation** (Table 2, p. 8): the best verification share of queries is 0.33 below 30 total queries, 0.62 at 30–100, and 0.73 above 100. 100 queries cost about 0.45 USD.
- **Task difficulty** (p. 9): verification is hardest for subtle, continuous changes (blend shapes) and easiest for prominent ones (light colour or intensity).

## Failure modes / biases measured
1. **Position bias:** Qwen "consistently favor[s] the second edit candidate in the pair, regardless of how we permute them" (p. 6).
2. **Bracket loses good candidates:** a more human-aligned candidate in iteration 2 was not selected (Fig. 12, p. 14).
3. **No reasoning:** only Claude "consistently produces a complete reasoning process", and it is the most human-aligned (p. 10). Verifiers split on identical pairs (Figs. 13–14).
4. **Hallucinated differences:** generators "hallucinate non-existent visual differences" (p. 10). Prompting them to analyse the images before the code helps only partly.
5. **Metric blind spots:** pixel and CLIP metrics miss physical plausibility. Their scale depends on how much of the frame changes, so they are comparable within a task only (p. 10).
6. **Small deltas, big change:** "small metric differences can correspond to significant visual changes" (p. 10). Metrics need anchoring examples (Fig. 15, p. 17).

## What agreed with humans
- Pairwise "closer to target" verdicts beat chance for every model tested, but reached only 0.66 against a 0.79 human ceiling, about 84% of the human level (p. 6).
- Absolute scores were never used.
- The deterministic metrics are called "human-aligned" (p. 3), but the only support is examples (Fig. 15, p. 17); no correlation is reported.

## CONCRETE requirements for game2
1. **Measure the human ceiling before setting the bar.**
   - On the calibration page, repeat about 10 of the 50 pairs, swapped and spaced apart, to get the user's self-agreement.
   - Inter-human agreement was 0.79 (p. 6), so ≥75% is near the ceiling. Set the target as VLM-human agreement ≥ 0.85 × self-agreement.
2. **Ask a relative question against an anchor, never an absolute one.** Present "which of A/B is closer to reference R", with R shown separately (p. 22 prompt structure). Ladder rungs and the pro asset serve as R or as A/B.
3. **Run both orders on every pair, and count a win only when both orders agree.** BlenderGym shows one order per pair, and one model always chose slot 2 (p. 6).
   - Log P(pick left) per model on rung pairs whose answer is known. If |P − 0.5| > 0.1, reject that model as a judge.
4. **Require reasoning before the verdict.** Ask for observed differences first, then the final token A or B (pp. 10, 22). Discard responses without the reasoning.
5. **Replace the bracket with full pairing.** Run each pair in both orders, with k ≥ 3 shuffled repeats (every k from 1 to 64 helped, p. 7), and fit Bradley-Terry over all pairs. Single elimination drops good candidates (p. 14).
6. **Spend the budget on judging once candidates exist.** Above about 100 queries per asset, give roughly 70% of queries to judging (0.73 was best, p. 8). Below 30 queries, generate more variants instead.
7. **Fix the camera rig.** Use at least 3 fixed views per asset, including an elevated comprehensive view, with every part visible in some view.
   - Show 2 views to the judge and keep the rest for deterministic metrics (pp. 4, 10).
   - Replace the single "most textured" detail crop with fixed, spec-defined crops.
8. **Space ladder rungs so each step is perceptible.** Verification is weakest on subtle, continuous changes (p. 9).
   - Keep only rung steps that the user distinguishes at ≥0.79 agreement on the calibration page. Merge the rest.
9. **Give every measurement anchors and compare within class.** Show the per-material measurements next to renders at known values, as Fig. 15 does (p. 17). Compare only within a material class, because metric scale is task-dependent (p. 10).
10. **Never let the generating model or session judge its own output** (p. 2).
11. **Do not use CLIP or pixel loss as the final score.** They miss plausibility (p. 10). Use them only as cheap secondary signals.
12. **Expose named numeric knobs in builders.** VLM edits succeed on named-parameter tuning (blend-shape keys) and fail on node-graph scripts over 80 lines (pp. 6, 21). These are the planned ladder knobs.

## Cited papers worth reading
- BlenderAlchemy (Huang, Yang, Guibas, ECCV 2024): the source of the verifier loop.
- Large Language Monkeys (Brown et al., 2024): repeated sampling vs practical verifiers.
- Scaling LLM Test-Time Compute Optimally (Snell et al., ICLR 2025).
- MLLM-as-a-Judge (Chen et al., ICML 2024) and MJ-Bench (Chen et al., 2024): VLM judge biases.
- Meta-Rewarding Language Models (Wu et al., arXiv:2407.19594).
