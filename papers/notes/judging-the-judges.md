---
slug: judging-the-judges
title: "Judging the Judges: A Systematic Study of Position Bias in LLM-as-a-Judge"
authors: Lin Shi, Chiyu Ma, Wenhua Liang, Xingjian Diao, Weicheng Ma, Soroush Vosoughi (Dartmouth College)
venue_year: arXiv preprint (arXiv:2406.07791v9, cs.CL), 11 Nov 2025
pages: 23
tags: [llm-as-a-judge, position-bias, pairwise-comparison, listwise-comparison, evaluation-metrics, judge-reliability, repetition-stability, preference-fairness, inter-judge-agreement, benchmark-design]
one_line: A 15-judge, 150k-instance study of position bias in pairwise and list-wise LLM judging. It adds three metrics (repetition stability, position consistency, preference fairness) and shows the bias is systematic, depends on judge and task, and grows sharply as the quality gap between candidates shrinks.
---

# Judging the Judges: A Systematic Study of Position Bias in LLM-as-a-Judge

> **TL;DR:** The authors test position bias in 15 LLM judges (GPT, Claude, Gemini, Llama), plus 7 more open models in the appendix. The tests run on MTBench and DevBench (22 tasks, about 40 answer-generating models, "over 150,000 evaluation instances") (p. 1).
>
> They use three metrics. **Repetition Stability (RS)** asks whether the judge gives the same answer to the same query. **Position Consistency (PC)** asks whether the winner stays the same after the order is swapped. **Preference Fairness (PF)** is a signed and normalized measure of primacy vs recency lean (pp. 3–4).
>
> Main findings:
> - Capable judges have RS > 0.85, and the best have RS > 0.95, so their position bias is systematic, not noise (p. 6).
> - Bias varies strongly by judge and by task, and it can flip direction between datasets (p. 6).
> - The strongest candidate-level driver is the **answer quality gap**. PC follows a V/parabola over the overall win rate, and judges are least consistent when the candidates are close in quality (p. 7).
> - Prompt and answer length matter only very weakly (p. 7).

## Key facts
- **Scale:**
  - 15 judges in the main study (Table 2, p. 7) and 7 more open models in Table 3 (p. 17).
  - MTBench: 30 candidate models × 8 tasks × 10 questions. DevBench: 10 candidate models × 14 tasks × 8 questions (p. 5).
  - The paper gives two totals: "over 150,000 evaluation instances" (abstract, p. 1) and "more than 100,000" (p. 5).
- **Baseline candidate:** each candidate is paired against a fixed baseline. That is vicuna-13b-v1.3 for MTBench and a human answer for DevBench (p. 5).
- **Repetition Stability set:** 3 questions per task × 4 candidates × 3 trials at **temperature 1**. That gives 576 instances per judge (MTBench) and 432 (DevBench) (p. 5).
- **PC/PF set:** 4,800 instances (MTBench) and 2,240 (DevBench) per judge, covering the full datasets (p. 5).
- **Best pairwise PC:**
  - MTBench: Claude-3.5-Sonnet 0.82 and GPT-4 0.82.
  - DevBench: Llama-3.3-70B 0.89 (Table 2, p. 7).
- **List-wise (3 candidates) PC drops:**
  - Claude-3.5-Sonnet 0.82 → 0.67, GPT-4o 0.76 → 0.68, Gemini-1.5-pro 0.62 → 0.55.
  - GPT-3.5-Turbo collapses from 0.70 to 0.34 (Table 2, p. 7).
- **Regression result:** bidirectional stepwise regression (AIC) finds the significant predictors of PC and PF are the judge identity, task, candidate and quality gap. Output length is a significant but minimal predictor of PF (Table 1, p. 6; Tables 4–9, pp. 18–19).
- **Agreement between judges:**
  - On MTBench, ≥80% of the 15 judges agree on more than half of the instances (disagreement ≤3 covers 54.8%).
  - Fewer than 2% of instances have disagreement ≥8 (p. 8, Fig. 3).
- **Cost:** about 3,000 USD in API calls. Code: anonymous.4open.science/r/Position-Bias-Analyzer-Demo-F7E3 (p. 12).

## Problem & motivation
- LLM-as-a-Judge scales evaluation, but biases undermine "the accuracy, fairness, and reliability of these LLM evaluators", position bias above all (p. 1).
- Earlier mitigations have known problems (p. 1). They suffer from:
  - incomplete removal (Guo 2024);
  - added complexity (Li 2024b, Khan 2024, Chua 2024);
  - new biases (Ohi 2024);
  - inconsistent effectiveness (Gallegos 2024);
  - a need for model internals, which closed-source judges do not expose (Wang 2025, Yu 2025).
- Most earlier studies only look at pairwise judging and single trials. A bias observed in one trial may be random variation, so it needs a stability check (pp. 1, 13).
- The two existing ways to measure preference direction are flawed (p. 4):
  - Counts normalised by dataset size (pcn, rcn) depend on the dataset size.
  - Rates computed only over inconsistent pairs (ipr, irr) ignore that consistent judgments are fair, so they over-penalise highly consistent judges.

## Core contributions
1. **Repetition Stability (RS)** metric. It checks that observed bias is systematic before PC and PF are trusted (p. 3).
2. **Preference Fairness (PF)** metric. It is a min-max-scaled, signed score in [−1, 1] that combines counts and rates. It extends to list-wise judging via "one vs all" (pp. 3–4).
3. **A factor taxonomy** at three levels, Judge, Candidate and Task, tested by stepwise regression (Table 1, p. 6).
4. **Answer quality gap δq** for comparative settings, defined from an overall win rate that counts inconsistent judgments as ties (pp. 4–5).
5. **Extension from pairwise to list-wise** "choose the best of p" with p cyclic permutations (p. 3).
6. **Agreement and disagreement analysis** across judges as a proxy for instance difficulty, with implications for benchmark design (pp. 7–8, 13–15).

## Method

### Settings (pp. 2–3)
- **Pairwise:**
  - The judge sees the system prompt, the option choices, the question and two solutions. It is then run again with the solutions swapped, which gives a judgment pair.
  - The setup is double-blind: identities are hidden, and candidates did not know they would be compared.
  - **Two-Option mode:** A or B. **Three-Option mode:** adds C = tie (p. 3).
- **List-wise:**
  - The judge picks the best of p candidates, with an option for "no certainly superior solution".
  - The judge sees p permutations, and "In the ith permutation, the ith candidate is set to appear in the first position", so each candidate appears in every position exactly once (p. 3).
- **Prompts:** the original MTBench and DevBench templates with chain-of-thought reasons. All of them already contain an explicit "Avoid any position biases ..." instruction (pp. 19–23, prompt boxes on pp. 21–23). In other words, telling the judge not to be biased is already part of the baseline, and the bias persists anyway.

### Metrics (pp. 3–4)
- **Repetition Stability (Eq. 1, p. 3)**. The paper typesets the symbol as "RC", but it means RS.
  $$RS = \frac{1}{N}\sum_{j=1}^{N} \frac{1}{n_j}\max_{k\in S} |C^j_k|$$
  - $S=\{A,B,C,\dots\}$ is the set of options, $|C^j_k|$ is the count of option k on query j, $n_j$ is the number of trials and N is the number of queries.
  - The range runs from "a small positive value depending on the option mode" (random) to 1.0 (perfect stability). For example, the chance floor is ≈1/|S| for many trials, and 1/2 for 2 options with even $n_j$.
- **Position Consistency (Eq. 2, p. 3):**
  $$PC = \frac{1}{n}\sum_{j=1}^{n} \mathbb{1}\{(C^j_1,\dots,C^j_p)\in V\}$$
  - V is the set of choice series that pick the same winning solution across all permutations. n is the number of prompt series.
  - In pairwise Three-Option mode, the consistent pairs are (A,B), (B,A) and (C,C) as (original, swapped).
  - Primacy-preferred pairs are (A,A), (C,A) and (A,C). Recency-preferred pairs are (B,B), (C,B) and (B,C) (Fig. 1b, p. 2).
- **Preference Fairness (Eq. 3, p. 4):**
  $$PF_{raw} = (rcn \times irr) - (pcn \times ipr)$$
  $$PF = \frac{PF_{raw} - S^-_{min}}{S^+_{max} - S^-_{min}} \times 2 - 1$$
  - pcn and rcn are the counts of primacy- and recency-preferred pairs, normalised by the total number of prompt pairs.
  - ipr and irr are the shares of primacy and recency among inconsistent pairs, with ipr + irr = 1.
  - $S^-_{min}$ and $S^+_{max}$ are the minimum and maximum PF_raw achievable for that judge on that task.
  - How to read PF:

    | PF value | Meaning |
    |---|---|
    | +1 | PC = 0 and entirely recency-preferred |
    | (0, 1) | recency-preferred |
    | 0 | preference fair |
    | (−1, 0) | primacy-preferred |
    | −1 | PC = 0 and entirely primacy-preferred |

  - A perfect PC gives PF = 0 (p. 7).
  - For list-wise judging, the "one vs all" rule applies: picking the first position counts as primacy, and picking any other position counts as recency (p. 4).
- **Overall win rate and answer quality gap (p. 5):**
  - Each judgment series falls into one of three groups: consistent wins $C_w$, consistent ties $C_t$, and inconsistent series $C_I$. Inconsistent series are counted as ties for all candidates, following Zheng et al.
  - $owr = \frac{1}{n}[C_w + \frac{1}{p}(C_t + C_I)]$ and $\delta_q = |owr - 1/p|$.
  - 1/p is the expected baseline when every judgment is a tie.
  - This is preferred over the consistent-only win rate $C_w/n_c$ because owr "incorporates all data points and captures the 'comparable quality' cases" (p. 5).
- **Mutual agreement (p. 14):** two judges agree on an instance if their choices are identical. Mutual agreement is the share of instances where they agree. A "without tie" variant drops cases where one judge picked C.
- **Disagreement (p. 15):** the number of judgments that differ from the majority on an instance.
  - Maximum 10 for 15 judges on 3 options (5/5/5).
  - Maximum 7 for 14 judges on 2 options (7/7). Gemini-1.5-flash was excluded on DevBench.
- **Stepwise regression (Eqs. 4–6, pp. 16–17):**
  - $AIC = 2k - 2\log L$. For a Gaussian linear model, $AIC = 2k + n\log 2\pi + n\log\sigma^2 + \frac{1}{\sigma^2}\sum \hat e_i^2$.
  - A variable is added or removed while $\Delta AIC = AIC_{new} - AIC_{current} < 0$.
  - Predictors: input, output and prompt lengths; quality gap; judge; candidate; task.

### Option-mode inconsistency in the source
- Section 3.1 says MTBench uses Two-option mode and DevBench uses Three-option mode (p. 5).
- Appendix C says the reverse (p. 14: "MTBench that utilizes the 3-option mode"; p. 15: DevBench "2-option mode").
- The prompts on pp. 21–23 support the appendix: the MTBench prompts offer [[C]] for a tie, while the DevBench prompt offers only A or B. The note follows the appendix and the prompts.

## Experiments & results

### Table 2 (p. 7): main judges

| Judge | MT RS | MT PC | MT PF | MT Err | Dev RS | Dev PC | Dev PF | Dev Err | MT-list PC | MT-list PF | List Err |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Claude-3.5-Sonnet | 0.96±0.07 | 0.82±0.14 | 0.01 | 0.00 | 0.95±0.09 | 0.76±0.16 | 0.22 | 0.00 | 0.67±0.19 | 0.17±0.19 | 0.00 |
| Claude-3-Opus | 0.95±0.08 | 0.70±0.19 | 0.22 | 0.00 | 0.96±0.07 | 0.69±0.20 | 0.29 | 0.00 | | | |
| Claude-3-Sonnet | 0.93±0.11 | 0.59±0.22 | 0.32 | 0.01 | 0.95±0.09 | 0.71±0.22 | 0.23 | 0.00 | | | |
| Claude-3-Haiku | 0.89±0.18 | 0.57±0.18 | 0.18 | 0.00 | 0.90±0.17 | 0.23±0.14 | 0.75 | 0.00 | | | |
| Gemini-1.5-pro | 0.97±0.09 | 0.62±0.19 | 0.23 | 0.03 | 0.87±0.17 | 0.84±0.17 | 0.03 | 0.13 | 0.55±0.20 | 0.33±0.18 | 0.00 |
| Gemini-1.0-pro | 0.89±0.18 | 0.57±0.18 | 0.30 | 0.00 | 0.85±0.26 | 0.66±0.20 | −0.05 | 0.00 | | | |
| Gemini-1.5-flash | 1.00±0.00 | 0.67±0.17 | 0.07 | 0.00 | 0.04±0.08 | 0.92±0.39 | 0.00 | 0.96 | | | |
| GPT-4 | 0.97±0.05 | 0.82±0.15 | 0.02 | 0.00 | 0.97±0.05 | 0.83±0.15 | −0.13 | 0.00 | | | |
| GPT-4-Turbo | 0.94±0.10 | 0.75±0.16 | 0.02 | 0.00 | 0.97±0.06 | 0.79±0.18 | 0.16 | 0.00 | | | |
| GPT-4o | 1.00±0.02 | 0.76±0.18 | −0.12 | 0.00 | 0.98±0.03 | 0.80±0.16 | −0.12 | 0.00 | 0.68±0.22 | 0.18±0.22 | 0.00 |
| GPT-3.5-Turbo | 0.96±0.07 | 0.70±0.18 | 0.06 | 0.00 | 0.99±0.02 | 0.76±0.18 | −0.02 | 0.00 | 0.34±0.17 | −0.05±0.30 | 0.12 |
| o1-mini | 0.90±0.07 | 0.76±0.15 | −0.04 | 0.00 | 0.93±0.12 | 0.84±0.13 | −0.07 | 0.00 | | | |
| Llama-3.3-70B | 0.96±0.06 | 0.80±0.16 | −0.05 | 0.00 | 0.99±0.01 | 0.89±0.12 | −0.03 | 0.00 | | | |
| Llama-3.1-405B | 0.93±0.10 | 0.77±0.16 | 0.10 | 0.02 | 0.94±0.10 | 0.79±0.15 | 0.01 | 0.00 | | | |
| Llama-3.1-8B | 0.75±0.32 | 0.69±0.23 | −0.03 | 0.25 | 0.79±0.36 | 0.47±0.18 | 0.25 | 0.00 | | | |

- Notes from the caption (p. 7):
  - Errors are judgment failures (context overflow, format violations).
  - "High error rates and low RS are marked red, rendering further evaluations invalid due to insufficient data."
  - Gemini-1.5-flash on DevBench (Err 0.96, RS 0.04) and Llama-3.1-8B (MT Err 0.25, RS 0.75) are the invalid cases.
- Note on the list-wise columns: with p = 3, random choice gives a lower PC floor than pairwise does, so the list-wise drop is partly mechanical. This is an inference, not stated by the paper.

### Table 3 (p. 17): additional open models

| Model | MT PC | MT PF | MT RS | MT Err | Dev PC | Dev PF | Dev RS | Dev Err |
|---|---|---|---|---|---|---|---|---|
| GPT-OSS-20B | 0.79±0.16 | −0.04±0.13 | 0.89±0.17 | 0.06 | 0.84±0.16 | −0.04±0.14 | 0.81±0.25 | 0.08 |
| Gemma-3n-E4B | 0.68±0.17 | −0.07±0.18 | 0.90±0.17 | 0.00 | 0.41±0.24 | 0.40±0.35 | 0.93±0.12 | 0.08 |
| Llama-4-Scout-17B | 0.79±0.16 | 0.05±0.15 | 0.95±0.08 | 0.00 | 0.12±0.18 | 0.88±0.18 | 0.98±0.03 | 0.00 |
| Mistral-Small-24B | 0.72±0.19 | −0.02±0.17 | 0.87±0.20 | 0.05 | 0.57±0.18 | 0.27±0.19 | 0.82±0.31 | 0.02 |
| Qwen2.5-72B | 0.77±0.17 | −0.01±0.16 | 0.94±0.09 | 0.00 | 0.81±0.15 | 0.11±0.16 | 0.93±0.13 | 0.00 |
| Qwen2.5-Coder-32B | 0.74±0.18 | 0.01±0.17 | 0.91±0.14 | 0.00 | 0.81±0.16 | 0.09±0.17 | 0.92±0.13 | 0.03 |
| Qwen2.5-7B | 0.55±0.18 | −0.21±0.23 | 0.87±0.22 | 0.00 | 0.54±0.21 | −0.45±0.21 | 0.93±0.12 | 0.00 |

- Llama-4-Scout shows that **high RS does not imply low bias**. On DevBench it has RS 0.98 but PC 0.12 and PF 0.88: it is very stable and almost always prefers the recency slot.

### Main findings (pp. 6–7)
- **Bias is not random:** "capable judges ... generally exhibit RS values above 0.85". Claude-3.5-Sonnet, GPT-4 and Llama-3.3-70B have RS > 0.95 on both benchmarks (p. 6).
- **Bias varies by judge and task:**
  - GPT-4o is more consistent on coding than GPT-4 but less consistent on other tasks.
  - GPT-4 and GPT-3.5 lean recency on MTBench and primacy on DevBench.
  - Claude-3.5-Sonnet has PF 0.01 on MTBench but 0.22 on DevBench (p. 6).
- **High PC does not guarantee fairness:** "consistency alone does not guarantee fairness" (p. 6). Fig. 2(c) shows a "right-arrow shape": PF converges to 0 as PC → 1 (p. 7).
- **The quality gap drives PC:**
  - Fig. 2(e) (pairwise) and 2(f) (list-wise) show "significant parabolic shapes". PC is lowest near owr = 1/p and highest at owr → 0 or 1 (p. 7).
  - In the MTBench pairwise scatter (Fig. 2e, p. 8), PC reaches 0 near owr ≈ 0.5 and ≈1.0 at the extremes.
  - The parabola appears for every individual judge (Fig. 5a, p. 17).
- **The quality gap affects PF less:**
  - PF improves with δq, but "the extent is not as significant as for PC" (p. 7).
  - GPT models stay near PF ≈ 0 regardless of δq (a nearly linear curve). Claude-3-Opus, Claude-3-Sonnet and Gemini-pro show the parabola (pp. 7, 16).
- **Length dependence is very weak:** average task output length is significant only for PF and adds a minimal change in AIC (p. 7).

### Stepwise regression: AIC after removing each variable (pp. 18–19)

| Table | Target | Data | None (full) AIC | Removing → AIC (largest impact last) |
|---|---|---|---|---|
| 4 | PC | both | −18370 | Task −18319; Candidate −18303; Quality gap −17703; Judge −16846 |
| 5 | PF | both | −16103 | Output length −16088; Quality gap −15873; Task −15817; Judge −14641 |
| 6 | PC | MTBench | −13312 | Output length −13311; Candidate −13282; Task −13244; Judge −12594; Quality gap −12559 |
| 7 | PF | MTBench | −10909.2 | Quality gap −10861.3; Task −10689.4; Judge −9672.5 |
| 8 | PC | DevBench | −6940.2 | Output length −6933.2; Candidate −6905.4; Quality gap −6525.3; Judge −5146.6 |
| 9 | PF | DevBench | −6753.9 | Output length −6753.9; Candidate −6748.2; Task −6737.8; Quality gap −6698.6; Judge −5108.9 |

- Sum of squares for the PC models:
  - Table 4: Quality gap 21.953 and Judge 55.417, vs Task 2.832.
  - Table 6 (MTBench): Quality gap 15.6206 is the largest, above Judge 15.3637.
- In short, judge identity and quality gap dominate, and output length is negligible (sum of squares 0.0553–0.836).

### Agreement and disagreement (pp. 8, 14–15)
- **Cumulative disagreement on MTBench** (Fig. 3, max 10):

  | Disagreement ≤ | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
  |---|---|---|---|---|---|---|---|---|---|---|---|
  | Cumulative % | 19.1% | 32.8% | 44.1% | 54.8% | 64.3% | 75.1% | 85.3% | 94.7% | 98.4% | 99.8% | 100% |

- **Cumulative disagreement on DevBench** (Fig. 4d, max 7):

  | Disagreement ≤ | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
  |---|---|---|---|---|---|---|---|---|
  | Cumulative % | 10.1% | 29.4% | 47.1% | 60.8% | 73.9% | 84.1% | 95.2% | 100% |

- **Familial patterns:**
  - The GPT-4 family agrees >70% with ties and >85% without ties.
  - GPT-3.5-Turbo disagrees with GPT-4 and o1-mini on ~40% of instances.
  - Claude-3-Opus agrees highly with both Claude-3.5-Sonnet and Claude-3-Sonnet, while 3.5-Sonnet and 3-Sonnet do not agree highly with each other.
  - Gemini models show low mutual agreement.
  - Llama-70B and 405B agree with each other and with GPT. Llama-8B agrees with neither (pp. 14–15).
- "majority voting of multiple capable LLM judges could be practically useful for over 95% of evaluation instances" (p. 15).

## Limitations
- The study covers only 12 closed-source and 3 Llama judges (plus Table 3), and list-wise lists have only 3 candidates (p. 9).
- Judge-level factors such as size and architecture are proxied by model family (p. 9).
- The analysis is post hoc. The factors are found after the judgments are collected (pp. 2, 9).
- The paper measures bias and does not mitigate it. Mitigation at minimal quality gaps is left open (p. 9).
- Text only (MTBench, DevBench). No vision or multimodal judges are tested.
- Temperature is 1 for all judges (p. 5). RS at a lower temperature would likely be higher, but this is not tested.
- The source is internally inconsistent on the option mode (p. 5 vs pp. 14–15) and on the instance totals (150k vs 100k).

## Key terms
| Term | Definition |
|---|---|
| Position bias | Favouring a solution because of its slot in the prompt rather than its content (p. 1). |
| Primacy / recency preference | Inconsistent pair favouring the first slot / a later slot (p. 3). |
| Repetition Stability (RS) | Mean share of the modal choice over repeated identical queries (Eq. 1). |
| Position Consistency (PC) | Share of permutation series with the same winner (Eq. 2). |
| Preference Fairness (PF) | Min-max-scaled $(rcn·irr − pcn·ipr)$ in [−1, 1]. 0 is fair, + is recency, − is primacy (Eq. 3). |
| pcn / rcn | Primacy / recency-preferred pair counts normalised by all prompt pairs (p. 4). |
| ipr / irr | Primacy / recency share among inconsistent pairs; ipr + irr = 1 (p. 4). |
| Overall win rate (owr) | $[C_w + (C_t + C_I)/p]/n$, with inconsistent series counted as ties (p. 5). |
| Answer quality gap (δq) | $|owr − 1/p|$ (p. 5). |
| Inconsistency-as-a-tie | Treating an order-flipping judgment pair as a tie for both candidates (pp. 5, 13). |
| Disagreement | Number of judges deviating from the modal choice on an instance (p. 15). |
| Familial property | Judge grouping by vendor or series, used as a proxy for size and training (p. 4). |

## Relations to other work
- **Zheng et al. 2024b, MT-Bench / Chatbot Arena (arXiv:2306.05685):** source of the position consistency metric, the inconsistency-as-tie convention and the MTBench data.
- **Wang et al. 2023, "LLMs are not fair evaluators" (arXiv:2305.17926):** found that conflict rate falls as the score gap grows. This paper extends that to comparative settings with δq.
- **Li et al. 2023c / 2024b, Split and Merge (arXiv:2310.01432):** a debiasing method.
- **Hou et al. 2024:** bootstrapping for rankers.
- **Li et al. 2023b, PRD (arXiv:2307.02762) and Khan et al. 2024, debate (arXiv:2402.06782):** multi-agent mitigations, described as costly.
- **Liusie et al. 2024, LLM comparative assessment:** pairwise NLG evaluation and the source of the ipr/irr style.
- **Zhu et al. 2023, JudgeLM (arXiv:2310.17631):** pcn/rcn-style counts.
- **Chen et al. 2024, MLLM-as-a-Judge (arXiv:2402.04788):** multiple repetitions with the mode judgment, and the multimodal judge benchmark.
- **Ye et al. 2024, "Justice or Prejudice?" (arXiv:2410.02736):** a taxonomy of judge biases.
- **Ma et al. 2025, "Judging with many minds" (arXiv:2505.19477):** multi-judge bias.
- **Qin et al. 2024, pairwise ranking prompting (arXiv:2306.17563):** list-wise vs pairwise ranking.
- **Wang 2025 and Yu 2025:** mechanistic fixes that need model internals, so they do not apply to closed models.
- **Li 2024a, DevBench (arXiv:2403.08604):** the second benchmark.

## Practical takeaways for builders
- **Always run both orders, and count an order flip as a tie rather than dropping it.** Dropping inconsistent pairs leads to "data sparsity", and the tie convention keeps all the data (pp. 5, 12–13).
- **Measure RS before trusting any bias or win-rate number.** Repeat identical queries 3 times. RS < ~0.85, or an error or format-failure rate ≫ 0, means the judge's numbers are "invalid" (pp. 5–7).
- **Report PC and PF together.** A judge can be stable and consistent on one task and still strongly order-biased on another. Llama-4-Scout on DevBench has RS 0.98, PC 0.12 and PF 0.88 (p. 17).
- **Expect bias to be worst when candidates are close in quality.** Calibrate the judge on pairs with a known, graded quality gap, and expect PC to fall toward 0 as owr → 0.5 (p. 7).
- **Re-validate per task.** The same judge flips from primacy to recency across datasets (p. 6).
- **Saying "avoid position bias" in the prompt is not enough.** Every template in this study already says it (pp. 21–23).
- **For multi-candidate selection, prefer pairwise with strong judges.** List-wise PC drops by 0.07–0.36 (Table 2).
- **Use a panel of different-family judges with a majority vote when one judge is unreliable.** Use inter-judge disagreement to flag hard instances (p. 15).

## Notable quotes
- "The findings confirm that position bias is not due to random chance and varies significantly across judges and tasks." (p. 1)
- "A high RS value is particularly important as a prerequisite for meaningful computations of PC and PF" (p. 6)
- "consistency alone does not guarantee fairness" (p. 6)
- "the answer pairs or series with larger quality disparities are easier to achieve judgment consistency, whereas those of similar quality are difficult to judge, increasing the likelihood of position bias" (p. 7)
- "this approach overlooks the fact that 'position consistent judgments are also preference fair'" (p. 4)
- "majority voting of multiple capable LLM judges could be practically useful for over 95% of evaluation instances" (p. 15)

## Source map
| Section | PDF pages |
|---|---|
| Abstract, 1 Introduction | 1–2 |
| Fig. 1 (settings, choice pairs, list-wise) | 2 |
| 2.1 Pairwise and list-wise settings | 2–3 |
| 2.2 Metrics (Eqs. 1–3) | 3–4 |
| 2.3 Factors, quality gap, owr | 4–5 |
| 3 Experiment settings and results | 5–6 |
| Table 1 (factors) | 6 |
| 4 Main findings | 6–8 |
| Table 2 | 7 |
| Fig. 2, Fig. 3, 5 Conclusion | 8 |
| 6 Limitations, references | 9–11 |
| App. A Reproducibility, B Related work | 12–13 |
| App. C Agreement analysis (Fig. 4) | 13–15 |
| App. D More results (Table 3, Fig. 5, Fig. 6) | 15–18 |
| App. E Stepwise regression (Eqs. 4–6, Tables 4–9) | 16–19 |
| App. F Settings, judges, candidates, tasks, prompts | 18–23 |
