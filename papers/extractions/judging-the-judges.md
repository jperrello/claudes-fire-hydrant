# Judging the Judges (Shi et al., arXiv:2406.07791v9): extraction for the M-JUDGE rebuild

Full note: `site/docs/judging-the-judges.md`.

## Metric definitions
- **Repetition Stability (RS)** (Eq. 1, p. 3; the paper writes it as "RC"):
  - Formula: `RS = mean_j( max_k count_jk / n_j )`, the share of the modal answer over identical re-queries.
  - Range: chance level is about 1/|options|; 1.0 means fully stable.
- **Position Consistency (PC)** (Eq. 2, p. 3): the share of order-permuted series that pick the same winner.
  - Pairs are (original, swapped). Consistent pairs are (A,B), (B,A) and (C,C).
  - Primacy pairs are (A,A), (A,C) and (C,A). Recency pairs are (B,B), (B,C) and (C,B) (Fig. 1b, p. 2).
- **Preference Fairness (PF)** (Eq. 3, p. 4):
  - Raw score: `PF_raw = rcn*irr − pcn*ipr`.
    - pcn and rcn are the primacy and recency pair counts, divided by all pairs.
    - ipr and irr are the primacy and recency shares among inconsistent pairs, with ipr + irr = 1.
  - Scaled score: `PF = (PF_raw − S_min)/(S_max − S_min)·2 − 1`.
    - S_min and S_max are the extreme PF_raw values achievable for that judge and task.
  - Reading it: 0 is fair, + means recency bias, − means primacy bias. ±1 means PC = 0 with every inconsistent pair on one side. PC = 1 gives PF = 0.
- **Overall win rate (owr) and quality gap** (p. 5):
  - `owr = (C_w + (C_t + C_I)/p)/n`, where an order flip counts as a tie.
  - `δq = |owr − 1/p|`, where p is the number of candidates.

## Quality gap vs position bias
- PC is V-shaped, roughly a parabola, as a function of owr (Fig. 2e/f, pp. 7–8; every judge, Fig. 5a, p. 17).
  - Near owr ≈ 0.5, meaning equal quality, PC drops as low as 0.
  - Near owr → 0 or 1, PC is close to 1.
- The quality gap and judge identity are the dominant regression predictors of PC.
  - Removing the gap raises AIC from −18370 to −17703 (Table 4, p. 18).
  - On MTBench it is the single largest predictor (Table 6, p. 18).
- PF also improves as the gap grows, but the effect is weaker and depends on the judge. GPT judges stay near PF ≈ 0 at any gap (pp. 7, 16).
- **For game2:** "the reference wins 100%" sits on the flat arm of the V, where the judge is consistent but gives no information. The useful signal lies in small-gap pairs, and that is exactly where position bias peaks. Finely spaced ladder rungs therefore need both-order judging most.

## What reduces bias
- **Helps:**
  - A stronger judge. The best pairwise PC is 0.82–0.89 (Table 2).
  - A larger quality gap between the two candidates.
  - Pairwise comparison instead of list-wise. List-wise PC drops by 0.07–0.36 (Table 2).
  - A cross-family majority vote, which is reliable on more than 95% of instances (p. 15).

## Per-judge numbers (pairwise, MTBench / DevBench)
Source: Table 2, p. 7 and Table 3, p. 17.

| Judge | RS | PC | PF |
|---|---|---|---|
| Claude-3.5-Sonnet | .96/.95 | .82/.76 | .01/.22 |
| GPT-4 | .97/.97 | .82/.83 | .02/−.13 |
| GPT-4o | 1.00/.98 | .76/.80 | −.12/−.12 |
| Llama-3.3-70B | .96/.99 | .80/.89 | −.05/−.03 |
| Llama-4-Scout | .95/.98 | .79/.12 | .05/.88 |

- **Invalid:** Gemini-1.5-flash on DevBench (RS 0.04, error rate 0.96) and Llama-3.1-8B (RS 0.75, error rate 0.25).
- **Llama-4-Scout shows that stability is not fairness:** it is highly stable on DevBench (RS 0.98) but extremely biased there (PC 0.12, PF 0.88).

## Concrete requirements for game2
1. **Judge every pair in both orders.**
   - Log the raw (original, swapped) choice pair, not just the winner.
   - If the two orders disagree, record a tie (0.5) for the Bradley-Terry/Elo fit. Never drop the pair and never keep only one order (pp. 3, 5, 13).
2. **Probe RS every round.**
   - Use a fixed set of at least 12 pairs, each judged 3 times with identical images and prompt, at the production temperature (p. 5).
   - Log RS overall and per material.
   - **RS < 0.85 means the judge is unusable** and the round's PC, PF and BT results are void. Capable judges reach ≥ 0.85, and the best ≥ 0.95 (p. 6).
3. **Log the error rate** (unparseable answers, refusals, format violations).
   - The paper only marks high error rates as invalidating, without a threshold (Table 2 caption, p. 7).
   - Our choice: **an error rate above 0.05 voids the round**.
4. **Log PC by quality gap and by material.**
   - On far-apart rungs, where the gap is known to be large, **PC < 0.8 means the judge is unusable**. Capable judges reach 0.76–0.89 (Table 2), and large-gap PC should be about 1 (Fig. 2e).
   - On adjacent rungs, low PC is expected. Use it as a measure of the judge's resolution, not as a failure.
5. **Log PF (Eq. 3) per round and per material.**
   - **Flag |PF| > 0.2.** Clearly biased cells in the paper show 0.22–0.88 (Tables 2–3).
   - Track the sign over time. The same judge can flip from primacy to recency between tasks (p. 6).
   - Always report PF alongside PC, because high PC does not guarantee fairness (p. 6).
6. **Run a far-pair sanity test per material.**
   - Compare rung 0 against the worst rung, in both orders.
   - Expect PC ≈ 1 and a win for the professional rung. Otherwise the judge cannot see that knob, so drop it for that material (p. 7).
7. **Map the judge's resolution.**
   - Log owr for each adjacent-rung pair.
   - Mark owr between 0.4 and 0.6 as judge-indistinguishable (Fig. 2e, p. 8), then re-space or merge those rungs.
8. **Report each asset as a BT position between ladder rungs**, not as a raw win rate against the reference. A 100% loss carries no gradient (p. 7).
9. **Validate per material class.** Task category is a significant predictor of bias (Tables 4–9, pp. 18–19). Key the RS/PC/PF tables by material.
10. **Bring in a second, different-family judge on disputed pairs.**
    - Take the majority vote (p. 15).
    - Send high-disagreement pairs to the human calibration page first.
11. **Use the ~50-pair human 2AFC calibration where it matters most.**
    - Weight it toward small-gap pairs, where bias peaks (p. 7).
    - Log human–judge agreement alongside RS, PC and PF.
12. **Pin and log the judge setup with every round:** model and version, temperature and template. Change one thing at a time.
13. **Do not count "be impartial" prompt text as a mitigation** (pp. 21–23).

## Cited papers worth reading
- Zheng et al., *Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena*, 2023, arXiv:2306.05685.
- Wang et al., *Large Language Models are not Fair Evaluators*, 2023, arXiv:2305.17926 (conflict rate vs score gap, balanced position calibration).
- Chen et al., *MLLM-as-a-Judge*, 2024, arXiv:2402.04788 (vision judges, pairwise vs scoring).
- Ye et al., *Justice or Prejudice? Quantifying Biases in LLM-as-a-Judge*, 2024, arXiv:2410.02736.
- Ma et al., *Judging with Many Minds*, 2025, arXiv:2505.19477.
