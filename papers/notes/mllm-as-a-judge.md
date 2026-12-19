---
slug: mllm-as-a-judge
title: "MLLM-as-a-Judge: Assessing Multimodal LLM-as-a-Judge with Vision-Language Benchmark"
authors: Dongping Chen, Ruoxi Chen, Shilin Zhang, Yaochen Wang, Yinuo Liu, Huichi Zhou, Qihui Zhang, Yao Wan, Pan Zhou, Lichao Sun (Huazhong University of Science and Technology, Zhejiang University of Technology, LAIR Lab Lehigh University)
venue_year: ICML 2024 (PMLR 235), arXiv:2402.04788v3 [cs.CL], 11 Jun 2024
pages: 34
tags: [mllm-judge, vlm-judge, llm-as-a-judge, evaluation, human-alignment, pairwise-comparison, scoring, ranking, position-bias, verbosity-bias, egocentric-bias, hallucination, chain-of-thought, benchmark]
one_line: A benchmark that measures how well 11 multimodal LLMs agree with human judges in three modes (1-5 scoring, pairwise comparison, batch ranking), finding that pairwise comparison is the only mode where they come close to humans, and documenting high-score, position, length and egocentric biases plus hallucination.
---

# MLLM-as-a-Judge: Assessing Multimodal LLM-as-a-Judge with Vision-Language Benchmark

> **TL;DR:** The authors build a benchmark of 4,414 image-instruction pairs from 14 datasets. They collect about 17k MLLM responses, have 6 human annotators judge them, and then ask MLLMs to judge the same responses in three ways: an absolute 1-5 score, a pairwise A/B (with or without a tie option), and a full batch ranking of 4 responses (pp. 1, 3-4). GPT-4V is the best judge in every mode. Its agreement with humans is moderate for scoring (Pearson 0.490), good for pairwise (accuracy 0.636 with tie, 0.773 without) and poor for batch ranking (normalized Levenshtein 0.361, lower is better) (Table 2, p. 5). Most other models give almost every answer about 4 out of 5 ("High-Score bias"), and LLaVA/CogVLM always prefer one position (p. 5, p. 8). Multi-step chain-of-thought (CoT) reduces hallucination but lowers agreement with humans (Table 5, p. 7; Table 7, p. 9). A text-only LLM given a detailed image description from a "vision expert" can match or beat the MLLM judge in pairwise mode (Table 6, p. 8).

## Key facts
- **Question:** "Can MLLMs effectively serve as judges in the multimodal domain, and how closely do their evaluations align with human preferences?" (p. 1).
- **Benchmark size:**
  - 4,414 image-instruction pairs. Table 1 lists 4,144 images; Appendix B.1 says 4,114 images. The source is inconsistent (pp. 1, 4, 15).
  - About 17,000 responses (p. 3). Table 1 gives 17,096 (p. 4), and Appendix B.2 gives 17,656 (p. 16).
  - 14 datasets in total: 10 original plus 4 added during rebuttal (M2W, SciQA, AesBench, MM-Vet). 300 images sampled per dataset, 214 for MM-Vet (Table 8, p. 15).
- **Three judging modes** (p. 3):
  - Scoring Evaluation: a single response rated 1-5.
  - Pair Comparison: two responses, with a tie option following Deutsch et al. (2023). Also reported with ties removed.
  - Batch Ranking: responses ordered best to worst, with no tie option.
- **Judges evaluated:** 11 MLLMs: GPT-4V, Gemini-Pro-Vision-1.0 (and 1.0-Pro-latest, plus Gemini-1.5 in Fig. 1), LLaVA-1.5-13b, LLaVA-1.6-7b/13b/34b, Qwen-VL-Plus/Max/Chat and CogVLM. Text-only LLMs were also tested: GPT-4, GPT-3.5, LLaMA-2-70b and Mixtral-8x7b (pp. 2, 4, 8).
- **Metrics** (p. 4):
  - Scoring: Pearson correlation with human ratings.
  - Pair: accuracy, F1 and recall. The tables report accuracy-style agreement.
  - Batch: normalized Levenshtein distance between rankings (lower is better).
- **Headline averages** (Table 2, p. 5):

  | Judge | Score Pearson ↑ | Pair w. tie ↑ | Pair w.o. tie ↑ | Batch Lev. ↓ |
  |---|---|---|---|---|
  | GPT-4V | 0.490 | 0.636 | 0.773 | 0.361 |
  | Gemini | 0.304 | 0.509 | 0.615 | 0.432 |

- **Human agreement** (annotators say yes/no to each MLLM judgment), from Table 3 (p. 6):
  - GPT-4V: Score 0.699, Pair 0.793, Batch 0.621.
  - Gemini: Score 0.677, Pair 0.724, Batch 0.469.
- **Repeatability over 6 runs** (Table 4, p. 6):
  - GPT-4V: average consistency Score 0.796, Pair 0.836, Batch 0.679. MCC Score 0.611, Pair 0.675, Batch 0.418.
  - Gemini: average consistency Score 0.531, Pair 0.781, Batch 0.629. MCC Score 0.054, Pair 0.547, Batch 0.338.
- **Length/verbosity bias:** padding answers with more words (meaning unchanged) raised scores by an average of 0.6 points (GPT-4V) and 0.75 points (Gemini) on the 1-5 scale (p. 8).
- **Position bias:** LLaVA copies the example ordering "ABCD" in 88.2% of batch-ranking outputs (p. 8).
- **Release:** code and data at https://mllm-judge.github.io/. The two datasets are MLLM-AS-A-JUDGE-HQ (high agreement with humans) and MLLM-AS-A-JUDGE-HARD (disagreement and hallucination cases) (pp. 1-2).

## Problem & motivation
- Traditional multimodal metrics depend on text exact-match or embedding distances. They cannot follow fine-grained evaluation criteria or capture the rich context of free-form outputs (p. 1).
- LLM-as-a-Judge (Zheng et al., 2023b) aligns well with humans in text-only settings. It was unknown whether the approach carries over once vision is involved (p. 1).
- Human annotation is costly, biased and hard to replicate. That creates demand for a calibrated automatic judge (p. 14).
- Biases already known in text judges (position, egocentric, verbosity) "are compounded by the integration of visual perception" (p. 9).

## Core contributions
1. **Benchmark:** described as the first benchmark for MLLM judging capability. It covers Scoring Evaluation, Pair Comparison and Batch Ranking against human annotations (p. 2).
2. **Two datasets:** MLLM-AS-A-JUDGE-HQ and MLLM-AS-A-JUDGE-HARD (p. 2).
3. **Findings:**
   - MLLMs align with humans in pairwise comparison but diverge in scoring and batch ranking (p. 2).
   - Pervasive biases appear: high-score, position, length/verbosity and egocentric (pp. 5, 7-8).
   - Hallucination and inconsistency are common (pp. 6, 8-9).
   - Multi-step CoT does not help agreement (p. 7).
   - A text-only LLM with an image description is a viable judge (p. 7).

## Method

### Benchmark construction (pp. 3, 14-16)
- **Step 1, image-instruction pairs:**
  - 300 random images per dataset. MathVista gets 600 instructions (with and without hints).
  - Datasets: Conceptual Captions, ChartQA, InfographicVQA, MathVista, TextVQA, WIT, MS-COCO, DiffusionDB, CC-3M concept-balanced, VisIT-Bench, Mind2Web, AesBench, ScienceQA, MM-Vet (Table 8, p. 15).
  - Abilities covered: recognition, comprehension, inference and multilinguality (pp. 14-15).
- **Step 2, responses:**
  - The first 3,300 pairs were answered by GPT-4V, Gemini, LLaVA and CogVLM, giving 13,200 answers.
  - The 4 rebuttal datasets were answered by GPT-4V, Gemini, Qwen-VL-Max and LLaVA-1.6-34b.
  - Mementos (image sequences) was answered by GPT-4V, Qwen-VL-Max, ChatUnivi and VideoChat2 (pp. 15-16).
  - Answers that were too short or were refusals were removed.
  - Responses were split into 3 non-overlapping groups for the three modes (p. 3).
- **Response-generation hyperparameters** (pp. 16-17):

  | Model | Temperature | top-p | Max tokens | Notes |
  |---|---|---|---|---|
  | GPT-4V | 0.9 | 0.9 | 2048 | |
  | Gemini | 0.4 | 1 | 2048 | |
  | LLaVA-1.5-13b | 0 | 1 | 2048 | beam 3 |
  | Qwen-VL | default | 0.8 | 2048 | |
  | LLaVA-1.6 | 0.4 | 0.9 | 2048 | |

- **Step 3, human annotation** (pp. 3-4, 25):
  - 6 authors annotated independently. They differ in gender, age and education.
  - They received tutorials and were told to ignore answer length, names and position.
  - Cross-validation between annotators and continuous monitoring were used.

### Judge protocol (pp. 4, 17, 29-30)
- **"Analyze-then-Judge":** a one-step CoT adapted from Chiang & Lee (2023b). The judge analyzes first, then outputs its judgment. LLaVA and CogVLM could not follow this format, so they output judgments directly (p. 4).
- **GPT-4V as judge:**
  - JSON format was requested in the prompt, but JSON Mode was not used.
  - Settings: temperature 0.9, "top-k 0.9", max tokens 2048.
  - On a format error or refusal, resample once; if still wrong, skip the item (p. 17).
- **Gemini as judge:** default settings. It sometimes switches into Chinese or Japanese output (Fig. 9, p. 18).
- **Ablation settings** (p. 4):
  - No vision input at all.
  - "Vision Experts": the image is replaced by a detailed GPT-4V-generated description.
  - Multi-step (3-step) CoT.
- **JSON Mode preliminary study** (p. 21): 50 instances, 3 annotators. Humans preferred outputs without JSON Mode in 63.0% of cases, JSON Mode in 13.0%, and tie in 24.0% (Fig. 12).

### Human agreement protocol (pp. 4-5, 21-22, 26)
- **Human Agreement:** yes/no on whether the MLLM judgment is right. Each judgment is reviewed 3 times by different annotators, and the consensus is recorded (Table 3 caption, p. 6).
- **Analysis Grading:** humans rate the judge's written analysis 1-5 on relevance, accuracy, creativity and granularity (p. 5).
- **Hallucination Detection:** annotators flag vision and language hallucinations following Sun et al. (2024). They use "a meticulously defined decision tree", which gave "a remarkable consensus" across annotators (p. 22).
- **Annotator bias check:** 10 annotators, 50 pair-comparison entries. Annotators showed "minimal variance in determining the correctness" of judgments, but diverged when scoring analyses (pp. 21-22, Fig. 13).

### Prompt templates (verbatim excerpts, Appendix F, pp. 29-30)
- **System prompt (all modes):** "You are a helpful assistant proficient in analyzing vision reasoning problems."
- **Shared noticement:**
  - "In your evaluation, weigh factors such as relevance, accuracy, comprehensiveness, creativity, and the granularity of the responses."
  - "Do not allow the length of the responses to influence your evaluation."
  - "Do not favor certain names or positions of the assistants. Be as objective as possible."
- **Scoring rubric:**
  - Labels: Poor (1), Fair (2), Average (3), Good (4), Excellent (5), each with a descriptive anchor.
  - For example, "Average (3): The response adequately addresses the user's instruction, showing a fair level of relevance, accuracy, and comprehensiveness. It reflects a basic level of creativity and granularity but may lack sophistication or depth".
  - Output format: "Use "[[1]]", "[[2]]", "[[3]]", "[[4]]", "[[5]]" to indicate your evaluate score in the key 'Judgement'."
- **Pair comparison:**
  - "Avoid any position biases and ensure that the order in which the responses were presented does not influence your decision."
  - "Present your verdict in a JSON format, with the key 'analysis' for a short reason of your judgement and the key 'judgment' to indicate your decision: use "[[A]]" if assistant A prevails, "[[B]]" if assistant B does, and "[[C]]" for a tie."
  - Answers are wrapped in `[The Start of Assistant A's Answer] ... [The End of Assistant A's Answer]` delimiters.
- **Batch ranking:** "After your assessment and comparison, you should RANK the responses from best to worst as the following template. If Assistant A is the best response, Assistant D is the worst response, you should output like [[A]], [[B]], [[C]], [[D]]". This in-prompt example ordering is what LLaVA copied 88.2% of the time (p. 8).
- **Human-agreement prompt** (p. 26): the same noticement, plus definitions of Relevance, Accuracy, Comprehensiveness, Creativity and Granularity. Figs. 21-22 (pp. 27-28) are screenshots of the annotation UI. They are images only and have no extractable text.

## Experiments & results

### Table 2: MLLM judge vs human, main models (p. 5)
Column order: COCO, C.C., Diff., Graphics, Math, Text, WIT, Chart, VisIT, CC-3M, M2W, SciQA, Aes, MM-Vet, Ave.

| Mode | Model | COCO | C.C. | Diff. | Graph. | Math | Text | WIT | Chart | VisIT | CC-3M | M2W | SciQA | Aes | MM-Vet | Ave. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Score ↑ | LLaVA-1.5-13b | .247 | .227 | .060 | .242 | .093 | .245 | .109 | .237 | .177 | .071 | .424 | .279 | .414 | .322 | .225 |
| Score ↑ | LLaVA-1.6-34b | .285 | .251 | -.012 | .262 | .238 | .258 | .151 | .318 | .198 | .109 | .022 | .206 | .025 | .265 | .184 |
| Score ↑ | Gemini | .262 | .408 | - | .400 | .228 | .222 | .418 | .343 | .336 | .374 | .324 | .073 | .360 | .207 | .304 |
| Score ↑ | GPT-4V | .454 | .507 | .458 | .645 | .606 | .624 | .579 | .645 | .620 | .431 | .185 | .383 | .401 | .326 | .490 |
| Score ↑ | Qwen-vl-max | .311 | .117 | .072 | .218 | .175 | .196 | .028 | .312 | .151 | .045 | .244 | .115 | .177 | .216 | .170 |
| Pair w. tie ↑ | LLaVA-1.5-13b | .273 | .478 | .286 | .273 | .657 | .510 | .369 | .383 | .456 | .484 | .347 | .223 | .389 | .254 | .384 |
| Pair w. tie ↑ | LLaVA-1.6-34b | .493 | .600 | .570 | .300 | .374 | .551 | .543 | .254 | .398 | .392 | .513 | .434 | .524 | .499 | .460 |
| Pair w. tie ↑ | Gemini | .616 | .787 | - | .650 | .436 | .664 | .605 | .500 | .660 | .560 | .370 | .262 | .190 | .312 | .509 |
| Pair w. tie ↑ | GPT-4V | .696 | .824 | .847 | .639 | .564 | .673 | .679 | .657 | .640 | .612 | .521 | .415 | .606 | .529 | .636 |
| Pair w. tie ↑ | Qwen-vl-max | .403 | .464 | .372 | .494 | .438 | .500 | .533 | .479 | .421 | .421 | .411 | .392 | .325 | .474 | .438 |
| Pair w.o. tie ↑ | LLaVA-1.5-13b | .327 | .537 | .302 | .300 | .726 | .684 | .600 | .610 | .648 | .583 | .449 | .443 | .498 | .344 | .504 |
| Pair w.o. tie ↑ | LLaVA-1.6-34b | .607 | .824 | .855 | .402 | .587 | .750 | .758 | .381 | .503 | .564 | .712 | .679 | .694 | .762 | .648 |
| Pair w.o. tie ↑ | Gemini | .717 | .840 | - | .770 | .678 | .793 | .688 | .658 | .711 | .652 | .471 | .358 | .265 | .400 | .615 |
| Pair w.o. tie ↑ | GPT-4V | .804 | .870 | .922 | .807 | .801 | .805 | .734 | .849 | .761 | .703 | .699 | .647 | .755 | .659 | .773 |
| Pair w.o. tie ↑ | Qwen-vl-max | .657 | .674 | .556 | .667 | .635 | .732 | .647 | .638 | .560 | .586 | .608 | .646 | .741 | .662 | .644 |
| Batch ↓ | LLaVA-1.5-13b | .577 | .492 | .562 | .535 | .598 | .650 | .616 | .644 | .620 | .563 | .639 | .563 | .650 | .652 | .597 |
| Batch ↓ | LLaVA-1.6-34b | .449 | .411 | .500 | .561 | .575 | .544 | .483 | .552 | .542 | .479 | .529 | .437 | .500 | .450 | .501 |
| Batch ↓ | Gemini | .287 | .299 | - | .473 | .462 | .430 | .344 | .520 | .426 | .357 | .613 | .412 | .467 | .529 | .432 |
| Batch ↓ | GPT-4V | .318 | .353 | .070 | .385 | .348 | .319 | .290 | .347 | .300 | .402 | .597 | .462 | .453 | .411 | .361 |
| Batch ↓ | Qwen-vl-max | .477 | .407 | .500 | .480 | .507 | .515 | .493 | .539 | .468 | .407 | .563 | .503 | .444 | .500 | .486 |

- All data were sampled 3 times and averaged.
- Gemini is omitted on Diffusion "for its challenges in processing AI-generated images".
- All Pearson values have p < 0.05 (Table 2 caption, p. 5).
- **Aesthetics column (AesBench), the closest to game2's use case:**
  - GPT-4V: Score 0.401, Pair w.o. tie 0.755, Batch 0.453.
  - Gemini: Score 0.360, Pair w.o. tie 0.265.

### Table 9: full results for additional models, averages only (p. 20)
| Model | Score ↑ | Pair w. tie ↑ | Pair w.o. tie ↑ | Batch ↓ |
|---|---|---|---|---|
| CogVLM | 0.028 | 0.409 | 0.524 | - |
| LLaVA-1.6-7b | 0.160 | 0.454 | 0.558 | 0.552 |
| LLaVA-1.6-13b | 0.128 | 0.462 | 0.562 | 0.536 |
| Gemini-1.0-Pro-latest | 0.157 | 0.272 | 0.345 | 0.480 |
| Qwen-vl-plus | 0.123 | 0.472 | 0.598 | 0.581 |
| Qwen-vl-chat | -0.014 | 0.409 | 0.527 | 0.607 |

- CogVLM was evaluated only on the first 10 datasets (p. 20).
- Qwen-vl-chat scores Graphics at -0.422 Pearson (p. 20).
- The Table 9 batch row for LLaVA-1.6-13b repeats its pair w.o. tie values on the first 10 datasets, which may be a transcription error in the source (p. 20).

### Table 3: human agreement on MLLM judgments, 10 datasets (p. 6)
| Mode | Model | COCO | C.C. | Diff. | Graph. | Math | Text | WIT | Chart | VisIT | CC-3M | Avg |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Score ↑ | Gemini | .783 | .739 | - | .618 | .536 | .621 | .749 | .630 | .712 | .702 | .677 |
| Score ↑ | GPT-4V | .799 | .725 | .506 | .688 | .638 | .706 | .714 | .676 | .779 | .754 | .699 |
| Pair ↑ | Gemini | .705 | .833 | - | .733 | .520 | .717 | .827 | .620 | .853 | .703 | .724 |
| Pair ↑ | GPT-4V | .821 | .926 | .873 | .794 | .618 | .752 | .790 | .796 | .797 | .766 | .793 |
| Batch (↓ as printed) | Gemini | .642 | .639 | - | .333 | .330 | .473 | .511 | .315 | .422 | .554 | .469 |
| Batch (↓ as printed) | GPT-4V | .663 | .639 | .912 | .536 | .475 | .615 | .641 | .640 | .622 | .467 | .621 |

- The Batch row is labelled ↓ in the source, yet the text says both models "exhibited decreased alignment" in batch ranking. Treat the direction of this row as ambiguous (pp. 6-7).
- The text also says GPT-4V "reached 78% in human agreement for Pair Comparison", while the table average is 0.793 (p. 7).

### Table 4: consistency over 6 repetitions (p. 6)
| Model | Score avg | Score MCC | Pair avg | Pair MCC | Batch avg | Batch MCC |
|---|---|---|---|---|---|---|
| Gemini | 0.531 | 0.054 | 0.781 | 0.547 | 0.629 | 0.338 |
| GPT-4V | 0.796 | 0.611 | 0.836 | 0.675 | 0.679 | 0.418 |

- MCC is the Majority Consistency Criterion: a response counts as consistent if more than half of the 6 repetitions are identical (p. 6).
- GPT-4V is more consistent than Gemini "despite a higher temperature setting" (p. 6).

### Score-distribution bias (p. 5, Fig. 4; p. 19)
- Gemini, LLaVA and CogVLM mostly give scores "around 4 points", seldom 1 or 2. The authors call this "High-Score" bias and liken it to Yes/No bias (p. 5).
- Qwen-vl-max/plus put "80% of their ratings falling between 4-5 points" and give no 1-2 scores. LLaVA-1.6 mostly gives 3-5 (p. 19).
- GPT-4V's scores "are more evenly distributed and align closely with human preferences" (p. 5).
- GPT-4V's tie frequency "closely mirrors that of human judges". Gemini, LLaVA and CogVLM over-declare a winner (p. 5).

### Table 5: 3-step CoT, subset (p. 7)
| Mode | Model | Ave. | +CoT Ave. |
|---|---|---|---|
| Score ↑ | GPT-4V | 0.557 | 0.299 |
| Score ↑ | Gemini | 0.299 | 0.144 |
| Pair w. tie ↑ | GPT-4V | 0.683 | 0.563 |
| Pair w. tie ↑ | Gemini | 0.609 | 0.291 |
| Pair w.o. tie ↑ | GPT-4V | 0.806 | 0.728 |
| Pair w.o. tie ↑ | Gemini | 0.723 | 0.377 |
| Batch ↓ | GPT-4V | 0.325 | 0.419 |
| Batch ↓ | Gemini | 0.400 | 0.509 |

- Per-dataset GPT-4V Score with CoT on CC-3M drops to 0.038, from 0.431 without (p. 7).
- CoT hurts every mode and both models. The authors' explanation: "the judgment will be disturbed by its understanding of the figure and its own responses to the instruction, thereby undermining its final judgment if hallucinations exist in the previous chain" (p. 7).

### Table 6: vision input vs description vs none (p. 8)
| Model | Setting | Score ↑ | Pair w. tie ↑ | Pair w.o. tie ↑ | Batch ↓ |
|---|---|---|---|---|---|
| LLaMA2-70b | Vision Exp | 0.060 | 0.404 | 0.550 | 0.643 |
| LLaMA2-70b | No Vision | 0.126 | 0.374 | 0.537 | 0.583 |
| Mixtral-8x7b | Vision Exp | 0.054 | 0.374 | 0.543 | 0.603 |
| Mixtral-8x7b | No Vision | 0.151 | 0.478 | 0.731 | 0.546 |
| GPT-3.5 | Vision Exp | 0.154 | 0.453 | 0.591 | 0.473 |
| GPT-3.5 | No Vision | 0.223 | 0.459 | 0.644 | 0.504 |
| GPT-4V | Vision Exp | 0.435 | 0.544 | 0.878 | 0.400 |
| GPT-4V | No Vision | 0.299 | 0.491 | 0.868 | 0.394 |
| Gemini | Vision Exp | 0.120 | 0.438 | 0.785 | 0.472 |
| Gemini | No Vision | 0.108 | 0.433 | 0.758 | 0.470 |

- The text claims "a Pearson similarity of 0.435 in Scoring Evaluation tasks, markedly outperformed judgments made without any vision perception". It adds that "in no-tie Pair Comparison, MLLMs with detailed vision descriptions even exceed the standard performance of MLLMs in judging" (0.878 vs 0.773 in Table 2) (p. 7).
- **Caveat from the table itself:** for LLaMA2-70b, Mixtral and GPT-3.5, the No-Vision score Pearson is *higher* than with the Vision-Expert description. The improvement the text describes holds only for GPT-4V and Gemini (p. 8).

### Table 7: hallucination reduction from extra CoT steps on MLLM-AS-A-JUDGE-HARD (p. 9)
The added steps are reasoning on 1) image-instruction, 2) image and 3) instruction, done before Analyze-then-Judge (p. 9).

| Mode | Figure-instruction | Figure | Instruction |
|---|---|---|---|
| Score | 46.15% | 48.72% | 33.33% |
| Pair | 28.21% | 35.90% | 33.33% |
| Batch | 43.59% | 35.90% | 35.90% |

- Hallucinations are more frequent in Batch Ranking than in Pair or Score (p. 8).

### Biases (pp. 7-8, 25-26)
- **Egocentric:**
  - GPT-4V "exhibits a slight degree of Egocentricity" and favours its own alignment norms, for example rewarding privacy emphasis. Gemini scores sources uniformly (p. 7; Figs. 19-20).
  - This persisted "despite efforts in prompt engineering to ensure neutrality" (p. 8).
- **Position:**
  - LLaVA and CogVLM consistently prefer one position in pair comparison (Fig. 4).
  - LLaVA typically rates 'A' better (p. 19) and copies the in-prompt example "ABCD" 88.2% of the time (p. 8).
  - Mitigation: "this bias can be reduced by introducing multiple examples" (p. 8).
  - Qwen-vl-max shows less position bias than LLaVA (p. 19).
- **Length/verbosity:** both GPT-4V and Gemini give higher scores to longer content (Fig. 6). Expanding answers with GPT-4 without changing their intent raised scores by +0.6 (GPT-4V) and +0.75 (Gemini) (Fig. 7, p. 8).
- **Format / language failures:** Gemini sometimes answers in Japanese or Chinese (Fig. 9). In the case study, Gemini gave a 5 to a Japanese-language response (p. 18).

### Sequential images, Mementos (Table 10, p. 21)
| Model | Score ↑ | Pair w. tie ↑ | Pair w.o. tie ↑ | Batch ↓ |
|---|---|---|---|---|
| GPT-4V | 0.361 | 0.721 | 0.836 | 0.411 |
| ChatUnivi | -0.094 | 0.158 | 0.168 | 0.556 |
| Qwen-vl-plus | 0.115 | 0.426 | 0.482 | 0.5 |
| Qwen-vl-max | 0.046 | 0.446 | 0.531 | 0.63 |

- Item counts: 100 batch, 381 scoring and 560 pair items (p. 20).

### Scaling (p. 9, p. 19)
- Within the LLaVA-1.6 and Qwen families, larger models judge better ("a strong scaling law effect") (p. 19).
- In batch ranking, the updated Gemini-Pro-Vision "outperforms others overall" on the 4 new datasets (p. 19). The Table 9 averages do not show this for Gemini-Pro∗ (0.480 vs GPT-4V 0.361).

### Case studies (pp. 31-34)
- **Scoring:** for the same toy-train answer, Gemini gave 5 with generic praise and GPT-4V gave 4 with grounded detail (p. 31).
- **Pair:** both answers were correct. Gemini called a tie. GPT-4V picked B because B added extra context. This illustrates verbosity preference (p. 32).
- **Batch:**
  - Gemini ranked C, D, B, A, preferring the longest answers.
  - GPT-4V ranked C, B, A, D and caught that D misquoted "1 GIUGNO" instead of "10 Giugno". This shows that grounded checking can reverse a length-driven order (pp. 33-34).

## Limitations
- Human annotators are 6 of the paper's own authors, which is a possible source of bias (pp. 3, 25). The Impact Statement says "One limitation of our work lies in the bias in human annotation and MLLMs" (p. 10).
- Annotators diverged in scoring analyses even though their correctness labels agreed (pp. 21-22).
- GPT-4V was run at temperature 0.9 as a judge, following Chiang & Lee (2023b). This inflates run-to-run variance (p. 17).
- Gemini results on Diffusion are missing. CogVLM could not do batch ranking. LLaVA and CogVLM could not follow Analyze-then-Judge (pp. 5-6, 17).
- The source has several internal inconsistencies:
  - Image counts: 4,144 vs 4,114.
  - Response counts: 17,096 vs 17,656.
  - Pair human agreement: 78% vs 79.3%.
  - The Table 6 direction claims do not match all rows.
  - The direction of the Table 3 batch row is unclear (pp. 4, 6-8, 15-16).
- The tasks are VQA/captioning-type text responses about images. The judge reads text answers grounded in an image rather than comparing two images. Transfer to image-vs-image aesthetic judgment is untested, except for the AesBench column (Table 8, p. 15).
- Pairwise order was not swapped in the protocol. Position bias was measured observationally, not controlled by running both orders (pp. 8, 30).

## Key terms (glossary)
| Term | Definition |
|---|---|
| MLLM-as-a-Judge | Using a multimodal LLM to evaluate responses to image-grounded instructions in place of human judges (p. 1). |
| Scoring Evaluation | An absolute rating of one response on a 1-5 scale with a rubric (p. 3, p. 29). |
| Pair Comparison | Choosing the better of two responses, optionally allowing a tie "[[C]]" (pp. 3, 30). |
| Batch Ranking | Ordering several (4) responses best to worst, with no ties (p. 3). |
| Analyze-then-Judge | A one-step CoT: write an analysis, then give a verdict (p. 4). |
| Vision Expert | Replacing the image with a detailed description generated by GPT-4V, so a text LLM can judge (p. 4). |
| Normalized Levenshtein distance | Edit distance between the model's and the human's ranking strings, normalized. Lower is better (p. 4). |
| Human Agreement | Annotators' yes/no on whether an MLLM judgment is correct (p. 5). |
| MCC (Majority Consistency Criterion) | Consistent if more than half of 6 repeated judgments are identical (p. 6). |
| MAD | Mean Absolute Deviation of scores across multiple responses to one pair (p. 7, Fig. 18). |
| High-Score bias | Tendency to give scores clustered around 4/5, rarely 1-2 (p. 5). |
| Position bias | Preference for an answer slot regardless of content (p. 8). |
| Length / verbosity bias | Preference for longer answers (p. 8). |
| Egocentric bias | Favouring one's own outputs or alignment norms (p. 7). |
| MLLM-AS-A-JUDGE-HQ / -HARD | Released subsets with high human agreement / with disagreement and hallucination (p. 2). |

## Relations to other work
- **LLM-as-a-Judge / MT-Bench** (Zheng et al., 2023b, arXiv:2306.05685): the source of the Pearson-for-scoring metric, the position/verbosity/self-enhancement bias taxonomy, and the "large models excel in pairwise distinctions" claim (pp. 4, 7).
- **Chiang & Lee 2023b** (arXiv:2310.05657): the Analyze-then-Judge paradigm and the judge hyperparameters (pp. 4, 17).
- **Deutsch et al. 2023**, "Ties matter": the reason for including a tie option (p. 3).
- **Wang et al. 2023b**, "LLMs are not fair evaluators" (arXiv:2305.17926): cited for human-in-the-loop consistency (p. 9).
- **Prometheus-Vision** (Lee et al., 2024, arXiv:2401.06591): a trained VLM judge, cited for the high-score tendency (p. 9).
- **ChatEval** (arXiv:2308.07201): multi-agent debate, proposed as future work (p. 9).
- **Saito et al. 2023** (arXiv:2310.10076): verbosity bias in preference labeling (p. 9).
- **Zheng et al. 2023a** (arXiv:2309.03882): selection bias in multiple choice. **Wang et al. 2024a** (arXiv:2402.14499): first-token probabilities do not match text answers (p. 9).
- **JudgeLM** (arXiv:2310.17631), **Auto-J** (arXiv:2310.05470) and **Prometheus** (arXiv:2310.08491): fine-tuned text judges (p. 9).
- **AesBench** (arXiv:2401.08276): the aesthetic-perception data used as one of the 14 datasets (p. 15).
- **HallusionBench** (arXiv:2310.14566) and **Woodpecker** (arXiv:2310.16045): hallucination evaluation and correction (p. 9).

## Practical takeaways for builders
- **Use pairwise, not absolute scores.** Pairwise is the mode where a vision judge agrees with humans: GPT-4V reaches 0.773 without ties and 79.3% human agreement. Absolute 1-5 scoring peaks at Pearson 0.490, and weaker models collapse to "always 4" (pp. 5-6).
- **Don't ask the judge for a full ranking.** Batch ranking is the worst mode, with the most hallucination and the lowest consistency (MCC 0.418 for GPT-4V). Decompose rankings into pairs and aggregate them (pp. 6, 8).
- **Keep the tie option, and check that the judge uses it like a human.** Weak judges over-declare winners (p. 5).
- **Control position yourself.** Even a "do not favour positions" instruction does not stop LLaVA's A-preference. Do not put an example ordering in the prompt, since it gets copied 88.2% of the time (p. 8). Run both orders and only count consistent verdicts (implied by the bias analysis; not done in the paper).
- **Use a one-step analysis before the verdict, but not long multi-step CoT.** 3-step CoT cut GPT-4V scoring agreement from 0.557 to 0.299. Use multi-step CoT only as a targeted hallucination check, which cut hallucinations by 28-49% on HARD cases (pp. 7, 9).
- **Repeat judgments and measure consistency.** Escalate to a human "if judgment results vary in more than half of several repeated judgments" (p. 9).
- **Expect length and self-preference bias.** Strip verbosity from what the judge sees, and don't let a model judge its own outputs (pp. 7-8).
- **Use a "vision expert" description as a second channel.** GPT-4V given a detailed description reached 0.878 pairwise without ties (p. 8).
- **Calibrate against humans with a decision tree.** Clearly defined decision criteria gave annotators near-uniform hallucination labels, while free-form scoring diverged (p. 22).
- **Prefer free text with tagged verdicts (`[[A]]`) over a strict JSON mode.** Humans preferred non-JSON-Mode judgments 63% to 13% (p. 21).

## Notable quotes
- "while MLLMs demonstrate remarkable human-like discernment in Pair Comparison, there is a significant divergence from human preferences in Scoring Evaluation and Batch Ranking." (p. 1)
- "This discrepancy is mainly due to Gemini's tendency to assign scores around 4 points ... seldom giving 1 or 2 points." (p. 5)
- "It's also interesting that the frequency of ties given by GPT-4V closely mirrors that of human judges, suggesting similar thresholds for tie decisions." (p. 5)
- "while employing CoT with additional steps markedly reduces hallucinations in judgments, it does not align more closely with human preferences." (p. 7)
- "if a Batch Ranking prompt includes a sequence like 'ABCD', LLaVA replicates this sequence in 88.2% of responses" (p. 8)
- "if judgment results vary in more than half of several repeated judgments, it may need human intervention for consistency checking." (p. 9)
- "The employment of a meticulously defined decision tree for identifying hallucinations ensures a high degree of uniformity across the annotations." (p. 22)

## Source map
| Section | PDF pages |
|---|---|
| Abstract, 1 Introduction | 1-2 |
| Fig. 1 (radar per model and mode), take-aways, contributions | 2 |
| 2 Benchmark (Fig. 2, three modes, steps 1-3) | 3-4 |
| Table 1 (counts), Fig. 3 (lengths), 3 Experiment settings, 3.2 Metrics | 4 |
| Table 2 (main results), 3.3 Human agreement, 4.1 Judge vs human | 5 |
| Table 3 (human agreement), Fig. 4 (densities), Table 4 + Fig. 5 (consistency) | 6 |
| Table 5 (CoT), 4.3 Human agreement, 4.4 CoT, 4.5 Vision perception, 4.6 Egocentric bias | 7 |
| Figs. 6-7 (length bias), Table 6 (vision expert), position and length bias | 8 |
| Table 7 (hallucination), 4.7 Scaling, 5 Related work, 6 Future directions, 7 Conclusion | 9 |
| Impact statement, references | 10-13 |
| A Related works, B.1 Image-instruction collection | 14-15 |
| Table 8 (datasets), B.2 Responses | 15-16 |
| C Experiment settings (hyperparameters, judge settings) | 16-17 |
| Fig. 9 (Gemini speaks Japanese) | 18 |
| Figs. 10-11 (new datasets), D.1 Full results | 19 |
| Table 9 (all models), D.2 Mementos | 20 |
| Table 10, D.3 JSON Mode (Fig. 12), annotator bias check | 21-22 |
| Fig. 13, D.4 Length distributions (Figs. 14-17) | 22-24 |
| D.5 MAD (Fig. 18), ego bias (Fig. 19), E Human labeling | 23-25 |
| Fig. 20 (tie proportions), human-agreement prompt | 26 |
| Figs. 21-22 (annotation UI screenshots) | 27-28 |
| F Prompt templates (score, pair, batch) | 29-31 |
| G Case studies | 31-34 |
