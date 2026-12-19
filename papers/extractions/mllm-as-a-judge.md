# MLLM-as-a-Judge (Chen et al., ICML 2024, arXiv:2402.04788): extraction for the game2 judge

Full note: `site/docs/mllm-as-a-judge.md`. Page numbers refer to the PDF.

## 1. How well each judging mode agrees with humans
Score = Pearson vs human 1-5 ratings; pair = accuracy vs human picks; batch = normalized Levenshtein (lower is better). Averages over 14 datasets (Table 2, p. 5; Table 9, p. 20).

| Judge | Score r | Pair w/ tie | Pair no tie | Batch ↓ |
|---|---|---|---|---|
| GPT-4V | 0.490 | 0.636 | 0.773 | 0.361 |
| Gemini-Pro-V | 0.304 | 0.509 | 0.615 | 0.432 |
| Qwen-VL-Max | 0.170 | 0.438 | 0.644 | 0.486 |
| LLaVA-1.6-34b | 0.184 | 0.460 | 0.648 | 0.501 |
| LLaVA-1.5-13b | 0.225 | 0.384 | 0.504 | 0.597 |
| CogVLM | 0.028 | 0.409 | 0.524 | cannot rank |

- **AesBench (closest to game2):** GPT-4V score 0.401, pair no-tie 0.755; Gemini pair no-tie 0.265.
- **Human agreement with verdicts** (Table 3, p. 6): GPT-4V pair 79.3%, score 69.9%; Gemini 72.4%, 67.7%.
- **Majority-consistency over 6 runs** (Table 4, p. 6): GPT-4V score 0.611, pair 0.675, batch 0.418; Gemini score 0.054, pair 0.547.
- **Conclusion:** only pairwise comes close to humans; absolute scores drift and cluster, rankings hallucinate most (pp. 5, 8). This matches game2's 6.3-7.4 drift.

## 2. Biases found
- **High-score bias.** Gemini, LLaVA and CogVLM give "around 4 points, seldom giving 1 or 2" (p. 5). Qwen puts 80% of its ratings at 4-5 (p. 19).
- **Position bias.**
  - LLaVA and CogVLM consistently prefer one slot, usually 'A' (Fig. 4; p. 19).
  - LLaVA copies the example ordering "ABCD" written in the prompt 88.2% of the time (p. 8).
  - "Avoid any position biases" in the prompt did not fix it (p. 30); multiple examples reduced it (p. 8).
- **Verbosity/length bias.** Padding answers raised scores by +0.6 for GPT-4V and +0.75 for Gemini on the 1-5 scale (p. 8).
- **Egocentric bias.** GPT-4V slightly favours its own outputs and norms, and this survived "prompt engineering to ensure neutrality" (pp. 7-8).
- **Tie behaviour.** Weak judges over-declare winners. GPT-4V's tie rate matches the human rate (p. 5).
- **Hallucination.** It is highest in batch ranking (p. 8).

## 3. Prompt designs and what they did
- **Analyze-then-Judge (helped; the baseline).** The judge writes a short analysis, then gives its verdict (p. 4, after Chiang & Lee 2023b).
  - Verbatim pair prompt (p. 30): "Present your verdict in a JSON format, with the key 'analysis' for a short reason of your judgement and the key 'judgment' to indicate your decision: use "[[A]]" if assistant A prevails, "[[B]]" if assistant B does, and "[[C]]" for a tie."
- **Multi-step CoT (hurt agreement, reduced hallucination).** A 3-step CoT cut GPT-4V's score agreement from 0.557 to 0.299 and its no-tie pair accuracy from 0.806 to 0.728 (Table 5, p. 7).
  - Hallucination steps (image-instruction → image → instruction) reduced hallucinations by 28-49% on hard cases (Table 7, p. 9).
- **Vision expert (helped for strong models).** A detailed image description given to GPT-4V raised score r from 0.299 (no vision) to 0.435, and no-tie pair accuracy to 0.878, above its own vision-input result of 0.773 (Table 6, p. 8; p. 7).
  - For LLaMA2, Mixtral and GPT-3.5 the description *lowered* score r (Table 6).
- **Shared instructions** (p. 29): "Do not allow the length of the responses to influence your evaluation." These did not remove the biases.
- **JSON Mode.** Humans preferred non-JSON-Mode judgments 63% to 13%, with 24% ties (p. 21).

## 4. Concrete requirements for game2

1. **The vision judge must emit pairwise verdicts only, never 0-10 scores.** The output is `[[A]]`, `[[B]]` or `[[C]]` (tie). Delete the absolute-score path. Pairwise is the only mode near human agreement: 0.773 vs Pearson 0.490 for scores, and 79.3% human agreement (pp. 5-6).
2. **Keep a tie option**, using the verbatim `[[C]]` scheme from p. 30. Log the tie rate per judge model, and flag the judge if the tie rate falls below the human calibration tie rate. Weak judges "show a marked preference for declaring a clear winner" (p. 5). In Bradley-Terry, count a tie as half a win for each side.
3. **Show every pair in both orders, and accept only verdicts that agree.** Make two calls per pair with A and B swapped. If the two verdicts disagree, record a tie and log it as `position_flip`. Position bias survives explicit prompt instructions (pp. 8, 19, 30).
4. **Never put a sample ordering or answer in the prompt.** In-prompt orderings were copied 88.2% of the time (p. 8). If you need examples, use several with balanced orders (p. 8).
5. **Don't use batch ranking.** Rank by fitting Bradley-Terry/Elo over pairwise results instead. Batch ranking had the worst agreement (0.361 Lev.), the most hallucination and MCC 0.418 (pp. 5-6, 8).
6. **Use one analysis step, then the verdict. No multi-step CoT in scoring calls.** The output is JSON `{analysis: <=3 sentences, judgment: [[A]]|[[B]]|[[C]]}`. 3-step CoT halved agreement (0.557 to 0.299, p. 7). Run a separate multi-step "describe each image, then compare" call only as a hallucination audit on flagged pairs (Table 7, p. 9).
7. **Repeat each pair at least 3 times.** If the verdicts disagree on more than half the repetitions, send the pair to the human queue. (rule from p. 9; MCC, p. 6). Use temperature at or below 0.3. The paper used 0.9 (p. 17); the low value is untested inference.
8. **Add a vision-expert channel.** Pass deterministic measurements (per-material statistics vs the CC0 scan) as text alongside the images. Detailed descriptions raised GPT-4V's pairwise agreement to 0.878 (Table 6, p. 8). Text descriptions only helped strong judges, so check the effect per model.
9. **Fight verbosity and self-preference bias.** The judge sees only the images and the fixed task text, never builder notes or generator reasoning. Never let the model that wrote an asset's code judge that asset (pp. 7-8).
10. **Human calibration page.** Use about 50 pairs, as in the paper's 50-instance human studies (pp. 21-22). Use 2AFC with a tie button and randomized left/right order. Write criteria as a decision tree, which gave near-uniform labels where free scoring diverged (p. 22). Report judge-human pair agreement, which should be at least GPT-4V's 0.77 without ties, and the tie rate.
11. **Validate the judge per domain.** Agreement swings widely across datasets: GPT-4V's no-tie pair accuracy ranges from 0.647 on SciQA to 0.922 on Diffusion (Table 2). Compute agreement per material class; fall back to deterministic measurement below the bar.
12. **Pick the judge model by measured agreement, not reputation.** Some models have negative Pearson on whole domains (Qwen-vl-chat Graphics -0.422, p. 20).

## 5. Cited papers worth reading
- Zheng et al., "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena", 2023, arXiv:2306.05685. Position-swap protocol, Elo.
- Wang et al., "Large Language Models are not Fair Evaluators", 2023, arXiv:2305.17926. Position bias and balanced calibration.
- Chiang & Lee, "A Closer Look into Automatic Evaluation Using LLMs", 2023, arXiv:2310.05657. Analyze-then-judge.
- Lee et al., "Prometheus-Vision: VLM as a Judge for Fine-Grained Evaluation", 2024, arXiv:2401.06591.
- Saito et al., "Verbosity Bias in Preference Labeling by LLMs", 2023, arXiv:2310.10076.
- Huang et al., "AesBench: expert benchmark for MLLM aesthetics perception", 2024, arXiv:2401.08276.
- Deutsch, Foster & Freitag, "Ties Matter: Meta-Evaluating Modern Metrics with Pairwise Accuracy and Tie Calibration", EMNLP 2023 (no arXiv ID given in the paper).
