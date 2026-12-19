---
slug: blendergym
title: "BlenderGym: Benchmarking Foundational Model Systems for Graphics Editing"
authors: Yunqi Gu, Ian Huang, Jihyeon Je, Guandao Yang, Leonidas Guibas (Stanford University)
venue_year: arXiv preprint (arXiv:2504.01786v1, cs.GR), 2 Apr 2025
pages: 24
tags: [benchmark, blender, vlm, code-editing, procedural-materials, procedural-geometry, lighting, blend-shapes, object-placement, vlm-judge, pairwise-verifier, position-bias, human-alignment, inference-scaling, test-time-compute]
one_line: A 245-instance benchmark where a VLM system must edit a Blender Python script so its render matches a goal render, scored with fixed image/3D metrics (photometric loss, negative CLIP, Chamfer distance) instead of human or AI judges; it also measures how well pairwise VLM verifiers agree with humans (best 0.66 vs 0.79 inter-human) and shows that scaling the verifier, and shifting compute toward verification, improves results.
---

# BlenderGym: Benchmarking Foundational Model Systems for Graphics Editing

> **TL;DR:** BlenderGym gives a VLM system a start Blender scene (Python script + renders) and a goal render, and asks it to edit the script to reproduce the goal. 245 hand-crafted start-goal pairs cover five tasks: procedural geometry (50), lighting (40), procedural material (40), blend shapes (75), object placement (40) (p. 3). Results are scored against the known goal with photometric loss (PL), negative CLIP (N-CLIP = 1 − CLIP) and Chamfer distance (CD), "removing human or AI involvement in evaluation" (p. 2). 13 VLMs trail 10 human Blender users by a wide margin on every task (Table 1, p. 5). The pipeline is a BlenderAlchemy-style generator-verifier tree (depth d=3, breadth b=4), where the verifier is a pairwise VLM that picks which of two candidate renders is closer to the goal (pp. 4–6). Against 7,950 human pairwise judgments from 50 people, the best VLM verifier (Claude 3.5 Sonnet) agrees with humans 0.66 of the time vs 0.79 inter-human, and all are above the 0.5 random baseline (Fig. 4, p. 6). Qwen picks the second candidate "regardless of how we permute them" (p. 6). Re-running the pairwise selection k times over shuffled candidate orders ("ScaledSelect") improves picks, and a scaled 8B open model beats lightly scaled GPT-4o and Claude 3.5 Sonnet (p. 7). With more total compute, a larger share should go to verification (Table 2, p. 8).

## Key facts
- **Task:** reconstruct a goal Blender scene from a start scene by editing the start scene's Python script (p. 2).
- **Dataset:** 245 hand-crafted Blender scenes: procedural geometry 50, lighting 40, procedural material 40, blend shape 75, object placement 40 (p. 3).
  - Each instance holds a base .blend file, a start and a goal Python script, renders of both, and a language description of the difference (p. 3).
  - Sources: BlenderAlchemy prototypes, Infinigen and BlenderKit (p. 3).
- **Metrics** (pp. 3–4), lower is better for all:
  - Material: PL, N-CLIP. Lighting: PL, N-CLIP.
  - Geometry, placement, blend shape: CD, PL, N-CLIP.
  - N-CLIP = 1 − CLIP score (p. 4).
- **Views:** at least three fixed, hand-picked render views per pair. At least one is a "comprehensive view", and every object is seen by at least one view. Two views go to the VLM, and all views are used for evaluation (p. 4).
- **Human baseline:** 10 "average Blender users" did about 20% of instances, with at most 8 minutes each, which matches the average VLM time (p. 4).
- **VLM system:** BlenderAlchemy generator-verifier, depth d=3, breadth b=4 (pp. 4–6).
  - Generator = brainstormer + code editor.
  - Verifier = pairwise "which of these two is closer to the goal" with a knockout bracket.
  - The same VLM is used for generator and verifier (p. 5).
- **Models benchmarked:** 13 VLMs (closed and open) (p. 6).
- **Human alignment of verifiers** (Fig. 4, p. 6):
  - 7,950 pairwise judgments from 50 participants, over one instance per task.
  - Claude 3.5 Sonnet 0.66 is best. Inter-human alignment is 0.79. Random is 0.5.
- **Position bias:** Qwen "consistently favor[s] the second edit candidate in the pair, regardless of how we permute them" (p. 6).
- **Verifier scaling** (p. 7):
  - Reselection k ∈ {1, 2, 4, 8, 16, 32, 64}, each run over a shuffled candidate list, then a final pick among the k winners.
  - Selected-edit metrics fall monotonically as k grows.
- **Compute allocation** (p. 8): VeriRatio 0.33 is best below 30 total queries, and 0.73 is best above 100. 100 queries cost about 0.45 USD.

## Problem & motivation
- 3D graphics editing for games and films is slow and needs specialized expertise in many separate workflows (animation, material design, geometry modeling) (p. 2).
- VLMs and LLMs are increasingly used to automate it, but their evaluation "remains underexplored" (p. 2).
- Prior evaluations have two weaknesses:
  - They are narrow: limited sample sets inside each method's own task setting, which "do not allow cross-comparison" (p. 2).
  - They lack "reliable, cost-effective, and quantitative metrics" (p. 2).
- Graphics editing lacks standardized answers, so evaluation usually falls back to human studies, which are slow and expensive (p. 2).
- The AI-as-judge alternative "raises concerns about reliability due to models' lack of reasoning capabilities and, more critically, the bias when the same AI judge model is also involved in the pipeline being judged" (p. 2).
- BlenderGym's answer is fixed start-goal pairs, where a known ground-truth goal makes evaluation quantitative and free of judges (p. 2).

## Core contributions
1. **BlenderGym benchmark:** code-based 3D scene reconstruction across lighting, material, blend shape, geometry and placement. It uses quantitative metrics and supports plug-and-play VLM systems (p. 2).
2. **Evaluation of 13 VLM systems** against a human baseline (Table 1, p. 5).
3. **Study of inference-time scaling for the verifier** (p. 2, Sec. 4.3–4.4):
   - (1) VLM verifiers benefit from inference scaling.
   - (2) Compute should be allocated strategically between generation and verification. "When more compute is available, a higher share of verification yields greater benefits" (p. 2).

## Method

### Pipeline (p. 3)
1. Run and render the start and goal scripts on the base .blend file.
2. The VLM system compares the start and goal renders, analyzes their differences, and edits the start script.
3. Distances between the goal scene and the output are computed with "human-aligned distance metrics" (p. 3).

### Task settings (pp. 3–4)
- **Procedural Material:** perceive and modify a procedural surface material, which requires an understanding of colour and texture. Edits are made via bpy and the Infinigen package. Scored with PL and CLIP (p. 3).
- **Procedural Geometry:** spatial and geometric reasoning about shape, scale and spatial distribution. Scored with CD, PL and CLIP (p. 3).
- **Lighting:** edit colour, intensity, location, orientation and light type, both continuous parameters (RGB) and discrete ones (point vs area light). Some lights are not visible to the camera and must be inferred from shadows. Scored with PL and CLIP (p. 3).
- **Object Placement:** reposition objects. Helper functions set coordinates directly, offset by a vector, or place relative to another object. Scene distances keep real-world scale with x/y/z boundaries. Scored with CD, PL and CLIP (pp. 3–4).
- **Blend Shapes:** adjust semantically named continuous shape keys (facial expression, shape, scale). Scored with CD, PL and CLIP (p. 4).
- Users may swap in other scene representations; the Infinigen wrappers are not required (p. 4).

### Camera views (p. 4; App. S5, p. 10)
- At least three fixed, hand-selected views per pair.
- At least one "comprehensive view", defined as "a camera angle that provides a high-level perspective, typically from an elevated angle, encompassing most objects in the scene. It must clearly convey spatial relationships and object locations" (p. 10).
- Views are split into two sets:
  - **VLM-input:** the comprehensive view plus one detail view.
  - **Evaluation-only:** the remaining views.
- Both sets count toward the metrics. Every object of interest appears in at least one VLM-input view (p. 10). Examples are in Figs. 16–17 (pp. 18–19).

### Generator-verifier system (pp. 4–6; Fig. 2)
- **Basis:** BlenderAlchemy [20], the SOTA multi-agent pipeline for graphics editing (p. 4).
- **Brainstormer** (p. 5):
  - Identifies the most significant visual difference between the start and goal renders.
  - Locates the relevant lines in the start script.
  - Proposes edit instructions in natural language or code.
  - Alternates between a **tune** mode (adjust parameter values) and a **leap** mode (structural changes such as new nodes). It returns at most five instruction pieces (p. 20).
- **Code editor:** turns each instruction into a "CodeBefore"/"CodeAfter" diff, which a helper function substitutes into the script (p. 20).
- **Breadth b:** the brainstormer-plus-editor step is repeated independently b times to get b proposals (p. 5).
- **Verifier** (p. 5; S6.3, p. 20):
  - Splits the b proposals "into b/2 pairs in sequential order".
  - For each pair, it "compares the render images of the candidates with the goal render and selects the one closest to the goal".
  - Winners are paired again iteratively until one remains. This is a single-elimination bracket.
  - The two candidate renders are concatenated horizontally, and the verifier answers "left" or "right" (p. 20).
- **Depth d:** the winner seeds the next iteration, repeated d times, giving a d × b tree. The benchmark uses **d = 3, b = 4** (p. 6).
- The same VLM serves as generator and verifier "for the sake of consistency" (p. 5).
- VLMs that cannot take text-only input receive a random noise image (p. 6).
- Llama3.1-8B can replace the code editor in "-Llama" variants (p. 6).

### Scaled verification, Algorithm 1 (p. 7)
```
ScaledSelect({S1..Sn}, V, k):
  winner_list = []
  for i = 1..k:
     S' = shuffle(S1..Sn)
     winner_list.append(SingleSelect(S', V))
  return SingleSelect(winner_list, V)
```
- SingleSelect is the pairwise knockout described above.
- Shuffling changes both the bracket pairings and the left/right positions (p. 7).

### Compute allocation (p. 8)
- VeriRatio = verification queries / total queries.
- Reselection k = 1, 3, 5 corresponds to VeriRatio = 0.33, 0.62, 0.73.
- Total queries run from 12 to 245, using InternLlama.
- Reselection is integrated into the live pipeline (not a fixed pool) on 16 blend shape and 15 lighting tasks (p. 8; S1, p. 9).
- Generation and verification queries cost about the same, so they are summed as total queries (p. 9).

## Experiments & results

### Table 1: VLM system edits (p. 5)
Scaling: PL and N-CLIP are ×10⁻³ for blend shape and placement and ×10⁻² for the other tasks. CD is unscaled. "–" means the system produced no executable script in more than 75% of instances (p. 5). Lower is better.

| Model | BS PL | BS N-CLIP | BS CD | Pl PL | Pl N-CLIP | Pl CD | Geo PL | Geo N-CLIP | Geo CD | Light PL | Light N-CLIP | Mat PL | Mat N-CLIP |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| GPT-4o | 9.140 | 20.47 | 0.904 | 11.89 | 30.38 | 11.22 | 6.747 | 8.561 | 1.192 | 2.410 | 2.398 | 3.653 | 8.942 |
| Claude-3.5-Sonnet | 12.79 | 27.96 | 1.962 | 13.19 | 51.76 | 11.29 | 10.81 | 13.04 | 1.452 | 2.897 | 4.049 | 5.769 | 11.44 |
| GPT-4-Turbo | 15.21 | 26.15 | 1.927 | 12.21 | 37.57 | 12.80 | 8.160 | 10.92 | 1.120 | 2.723 | 3.912 | 5.424 | 8.812 |
| Claude-3-Haiku | 13.62 | 29.72 | 2.563 | 14.78 | 44.10 | 12.13 | 10.15 | 12.51 | 1.362 | 3.712 | 4.824 | 5.960 | 11.61 |
| Gemini-1.5-flash | 23.18 | 30.47 | 2.412 | 10.94 | 45.34 | 8.324 | 9.443 | 10.49 | 1.323 | 3.514 | 5.688 | 6.364 | 10.42 |
| Qwen2-vl-7b | 16.78 | 29.22 | 2.123 | 15.31 | 41.12 | 14.21 | – | – | – | 2.985 | 2.225 | – | – |
| Qwen-Llama | 14.32 | 28.23 | 2.012 | 14.65 | 34.93 | 12.41 | 13.97 | 14.13 | 1.673 | 3.173 | 3.998 | – | – |
| Phi-3.5-vision | 12.51 | 24.14 | 2.012 | – | – | – | – | – | – | 3.127 | 6.012 | – | – |
| Phi-Llama | 12.13 | 24.77 | 1.826 | 14.61 | 35.61 | 12.61 | 9.818 | 11.92 | 1.471 | 3.621 | 6.895 | – | – |
| MiniCPM-V-2.6 | 13.86 | 29.92 | 1.997 | 11.99 | 31.69 | 12.62 | 7.127 | 8.542 | 1.229 | 3.829 | 6.124 | – | – |
| MiniCPM-Llama | 13.76 | 27.21 | 1.882 | 12.74 | 31.72 | 15.81 | 9.561 | 11.47 | 1.569 | 3.725 | 6.090 | 7.152 | 12.14 |
| InternVL2-8b | 12.69 | 29.09 | 1.920 | 14.71 | 35.92 | 17.22 | – | – | – | 3.920 | 6.825 | – | – |
| Intern-Llama | 11.80 | 23.83 | 1.861 | 16.15 | 37.23 | 18.22 | 13.70 | 14.44 | 1.578 | 3.825 | 6.152 | – | – |
| **Human** | **0.934** | **9.12** | **0.399** | **0.423** | **13.34** | **1.532** | **1.269** | **2.434** | **0.334** | **1.239** | **1.632** | **0.629** | **3.043** |

- There is "a substantial performance gap between human Blender users and VLM systems" (p. 6).
- Performance "varies significantly between different VLM systems", which suggests different systems suit different tasks (p. 6).
- GPT-4o is best or near-best on most columns. Only GPT-4o, Claude, GPT-4-Turbo, Haiku, Gemini and MiniCPM-Llama produce material-task results (Table 1).

### Fig. 3: N-CLIP calibration examples (p. 5)
Values are N-CLIP (10⁻³).
- **Blend shape, police car:**
  - Human 0.392, GPT-4o 1.297, Gemini 1.5 Flash 1.432, Claude 3.5 Sonnet 2.564, MiniCPM-V2.6 4.127, InternVL2-8B 4.434.
  - Only Claude captures the overall appearance, but it misses the front light (caption).
  - The order of values in the extracted text may not map one-to-one onto the image panels.
- **Lighting, "Change top light to pink":**
  - Human 0.48, then 1.53, 4.891, 5.472, 9.178, 4.591 for GPT-4o, Gemini 1.5 Flash, Claude 3.5 Sonnet, MiniCPM-V2.6 and InternVL2-8B (panel order).
  - "Even powerful closed-source VLMs fail to generate lighting settings with accurate colors" (p. 5).

### Generator failure modes (p. 6; App. S2, pp. 10–13)
1. **Fails to capture subtle visual differences.** The VLM "often hallucinates non-existent visual differences between images rather than identifying actual discrepancies" (p. 10).
   - Chain-of-thought prompting, which first analyses visual differences and ignores the code, mitigates this only partly. The generator "occasionally disregards the CoT prompt" (p. 10).
2. **Fails to produce executable Blender Python.**
   - Worst on procedural material and geometry, which need node wiring through the API.
   - All open-source systems except MiniCPM produce no executable script in more than 75% of geometry instances (p. 6).
   - Causes: syntax errors, bpy incompatibility, missing alpha channel in RGBA, literal "\n" in code, hallucinated "before" code (pp. 10, 13).
3. **Produces irrelevant code changes.** Executable edits that do not reflect the stated difference, common in scripts over 80 lines (p. 6).
   - Examples (Fig. 10, p. 12): changing energy instead of colour, editing the side light instead of the top light, changing unrelated emission strength.
   - Example (Fig. 9, p. 11): setting blend-shape values outside the [0, 1] range the prompt requires.

### Verifier analysis and human alignment (p. 6; App. S3, pp. 10, 14–16)
- **Position bias:** "Certain VLMs, such as Qwen [4], consistently favor the second edit candidate in the pair, regardless of how we permute them" (p. 6).
- **Alignment protocol** (p. 6):
  - For each of the five tasks, take one instance and collect every pairwise selection the VLM verifier made during inference.
  - Humans and VLMs each choose "the edit render closest to the goal render".
  - 7,950 pairwise judgments from 50 participants.
  - Alignment rate = aligned pairwise selections / total pairs.
  - Compared for GPT-4o, GPT-4 Turbo, Claude 3.5 Sonnet and Gemini 1.5 Flash, plus inter-human.
- **Fig. 4 results** (p. 6):

| Verifier | Alignment |
|---|---|
| Random baseline | 0.5 |
| GPT-4o | ≈0.55 (bar, read from plot) |
| Gemini 1.5 Flash | ≈0.60 (bar, read from plot) |
| GPT-4 Turbo | ≈0.63 (bar, read from plot) |
| Claude 3.5 Sonnet | **0.66** (stated) |
| Inter-human | **0.79** (stated; the bar appears at about 0.76) |

  - "All models perform above the random baseline (0.5) yet differ notably" (Fig. 4 caption, p. 6).
  - The y-axis is labelled "Alignment Score (%)" but plotted as a fraction.
- **Reasoning and alignment:** "only Claude 3.5 Sonnet consistently produces a complete reasoning process for its decisions, potentially enhancing its verification capability and contributing to its status as the most human-aligned VLM verifier" (p. 10).
  - In Figs. 13–14 (pp. 15–16), InternVL2-8B and Qwen2-VL-7B give "N/A" reasoning, and the verifiers split their choices on the same pair.
- **Fig. 12** (p. 14): a full 3×4 GPT-4o tree in which "a more human-aligned candidate is generated in edit iteration 2 but is not selected by the verifier".

### Verifier scaling (Sec. 4.3, p. 7; Fig. 5)
- **Setup:**
  - 16 blend shape instances, with Claude 3.5 Sonnet generating 32 candidate edits (a 4×8 tree) per instance.
  - The trees are fixed, and ScaledSelect with InternVL2-8B picks the best edit, with k ∈ {1, 2, 4, 8, 16, 32, 64} (p. 7).
- **Fig. 5** (N-CLIP ×10⁻², read from plot):
  - InternVL2-8B falls from ≈3.5 at 33 queries to ≈2.3 at 2112 queries. The query points are 33, 132, 528, 1056 and 2112.
  - Reference lines: GPT-4o at 33 queries ≈3.0, Claude at 33 ≈3.3, GPT-4o at 132 and Claude at 132 ≈2.8. The "Best" candidate in the pool is ≈1.3.
- **Findings** (p. 7):
  1. All three metrics decrease as verification compute increases.
  2. Scaled InternVL2-8B "outperform[s] unscaled or slightly scaled GPT-4o and Claude 3.5 Sonnet in all three metrics".
  3. Closed-source VLMs also benefit from scaling.
- Even at 2112 queries, the selected edit stays far from the best candidate in the pool (Fig. 5). The verifier, not the generator, is the bottleneck here.

### Compute allocation (Sec. 4.4, p. 8; Table 2; Figs. 6–8)
**Table 2: performance rank of InternLlama (1 = best) (p. 8)**

| | <30 | 30–60 | 60–100 | >100 |
|---|---|---|---|---|
| VeriRatio=0.33 | **1** | 2 | 3 | 3 |
| VeriRatio=0.62 | 2 | **1** | **1** | 2 |
| VeriRatio=0.73 | 3 | 3 | 2 | **1** |

- **Fig. 6, blend shape PL ×10⁻³, read from plot** (p. 8):
  - VeriRatio 0.33 plateaus near ≈5.0–5.1 beyond about 100 queries.
  - VeriRatio 0.62 reaches ≈3.8.
  - VeriRatio 0.73 reaches ≈3.3 at about 240 queries.
- "When total inference compute is limited, generating a variety of candidates benefits more than stronger verification. However, when the inference budget is sufficiently high, refining a relatively smaller batch of candidate edits is more helpful" (p. 8).
- "every 100 generation/verification queries incur a similar cost of 0.45 USD" (Fig. 6 caption, p. 8).
- **App. S1** (p. 9, Figs. 7–8): the same ordering holds for blend shape N-CLIP and CD, and for lighting PL and N-CLIP.
  - The gap is smaller for lighting. The authors' reading is that the gap "is positively related to the difficulty of verification for the task": lighting changes are prominent, while blend shape changes are "subtle and continuous" (p. 9).

### Metric calibration (App. S4, p. 10; Fig. 15, p. 17)
- "small metric differences can correspond to significant visual changes in the scene" (p. 10).
- **Fig. 15 examples** (human vs VLMs):
  - **Placement**, "Move the ball to the center of basket": Human PL 1.35 / CD 1.243; Claude 3.5 Sonnet 2.55 / 2.987; GPT-4o 6.14 / 4.435; MiniCPM-V2.6 10.97 / 7.432; Qwen2VL-7B 8.37 / 6.123.
  - **Lighting**, "soft pink": Human PL 2.543 / N-CLIP 1.722; Claude 3 Haiku 4.864 / 2.897; GPT-4-Turbo 5.721 / 2.145; InternVL2-8B 8.486 / 3.157; Qwen2VL-7B 10.3 / 4.078.
  - **Material**, "black stone to white snow": Human PL 1.763 / N-CLIP 2.874; Claude 3.5 Sonnet 2.878 / 3.243; GPT-4o 3.883 / 4.878; Gemini 1.5 Flash 4.876 / 6.192; MiniCPM-Llama 5.978 / 9.876.
  - **Geometry**, "Increase subdivision": Human PL 1.483 / CD 0.397; Claude 3 Haiku 1.897 / 0.674; Gemini 1.5 Flash 2.875 / 0.976; MiniCPM-Llama 2.763 / 0.927; InternVL-Llama 3.874 / 1.276.
- **Metric limitations** (p. 10):
  1. **No physical plausibility.** Qwen leaves a soccer ball stuck on a basket while MiniCPM places it outside, physically valid but suboptimal. The metrics rank Qwen's result incorrectly.
  2. **Task-dependent scale.** Colour-wide tasks (lighting, material) and geometry where the object dominates the frame give larger values. Placement and blend shapes leave most of the scene unchanged. Scores are comparable across models within a task, not across tasks.

### Prompts (App. S6, pp. 20–22)
- **Brainstormer, leap mode** (Fig. 18): shows the START script and a concatenated START|GOAL multi-view image. It asks for a bullet list of "the biggest visual difference, which lines you would change ... Make AT MOST 5 such changes" (p. 20).
- **Brainstormer, tune mode** (Fig. 19): "1) What is the SINGLE most visually obvious difference ... 2) ... Which fields/variables which are set to numerical values are most likely responsible ... 3) Replace the assignments" (p. 21).
- **Code editor** (Fig. 20): "Convert this into a concrete code difference indicated by "Before:" and "After:" labels ... Do not copy-paste the whole original code." (p. 22)
- **Verifier** (Fig. 21), verbatim (p. 22):
  > Here is the goal model rendering (the image is concatenated by camera renders from different angles):
  > [goal model image]
  > Below, I show two different models (the images are concatenated by camera renders from different angles). Which one is visually more similar to the goal model rendering?
  > [A concatenated image of Candidate 1 (on the left) and Candidate 2 (on the right)]
  > Return your answer in the following format:
  > raw: A block of text that contains a single word in a text block, indicated by ‘‘‘ . The word should be either "right" or "left". Example:
  > You've asks me to choose the image (left or right) that best aligns with the goal render.
  > Though the sample on the left is more realistic, the sample on the right is better aligned with the goal render.
  > ‘‘‘
  > right
  > ‘‘‘

## Limitations
- **Stated** (p. 8):
  1. Coverage and scale are limited. Sculpting, camera adjustment and animation are not covered.
  2. Human studies are small: VLM-human verifier alignment and the human generator baseline need more annotators.
  3. Verifiers "sometimes still fail to select the best edit despite being scaled".
- **Metric limits** (p. 10): no check of physical plausibility, and metric scales differ by task.
- **Observed** (not stated as limitations):
  - Alignment uses only one instance per task (5 instances), although it covers 7,950 judgments (p. 6).
  - Each verifier query presents a pair in only one order. Order is randomized only across reselection rounds (Algorithm 1), not by checking both orders on each pair (pp. 5, 7).
  - The same model generates and verifies, which is the self-judging bias the authors flag on p. 2.
  - The human baseline covers about 20% of instances (p. 4).
  - Scaling and allocation results come from 16 blend shape and 15 lighting instances only (pp. 7–9).

## Key terms
| Term | Definition |
|---|---|
| Start/goal pair | Two scripts on one base .blend file. The system edits the start script so its render matches the goal (p. 3). |
| PL | Photometric loss between output and goal renders over all views (p. 3). |
| N-CLIP | 1 − CLIP score, so lower means closer to the goal (p. 4). |
| CD | Chamfer distance on 3D geometry (p. 3). |
| Comprehensive view | An elevated camera showing most objects and their spatial relations (p. 10). |
| VLM-input vs evaluation-only views | Views shown to the system vs views kept back for scoring only (p. 10). |
| Brainstormer (tune/leap) | Proposes at most 5 edits: tune changes numeric values, leap makes structural node changes (p. 20). |
| Verifier | Pairwise VLM that answers left or right: which candidate is more similar to the goal (p. 22). |
| d × b tree | Depth d iterations of b parallel proposals, knocked out pairwise (pp. 5–6). |
| ScaledSelect / reselection k | k shuffled knockout runs, then a final knockout among the k winners (p. 7). |
| VeriRatio | Verification queries / total queries (p. 7). |
| Alignment rate | Fraction of pairwise picks on which two verifiers agree (p. 6). |

## Relations to other work
- **BlenderAlchemy** [20] (Huang, Yang, Guibas, ECCV 2024): the base generator-verifier system and the source of the tune/leap modes and some scenes (pp. 3–4, 20).
- **Infinigen** [32] (CVPR 2023): procedural material and geometry wrappers and scene sources (p. 3).
- **BlenderKit** [5]: scene source (p. 3).
- **Large Language Monkeys** [6] (Brown et al. 2024): generation scales with repeated sampling given an oracle verifier, but plateaus with practical verifiers such as majority vote or reward models (p. 7).
- **Snell et al.** [34] (ICLR 2025) and **Let's Verify Step by Step** [26] (ICLR 2024): process reward models need task-specific training data. BlenderGym proposes scaling a general VLM verifier instead (p. 7).
- **AI-as-judge work:** MLLM-as-a-Judge [7], MJ-Bench [9], Prometheus-Vision [23], Meta-rewarding [38]. These are cited for reliability and self-judging bias concerns (p. 2).
- **Other 3D/LLM systems:** SceneCraft [18], 3D-GPT [35], LLPlace [41], Holodeck [42], L3GO [39].
- **Narrow benchmarks:** aesthetics (AesBench [21], ArtBench [25]) and symbolic graphics programs (SGP [30], CADTalk [43]) (p. 3).

## Practical takeaways for builders
- **Use a known target and fixed metrics where you can.** Fixed start-goal pairs make evaluation free of judges. Use a VLM only where no target exists (pp. 2–3).
- **Use multiple fixed views.** Include one elevated "comprehensive" view, make sure every object is seen at least once, and keep evaluation-only views the generator never sees (p. 10).
- **Ask for pairwise relative judgments ("which is closer to X") rather than absolute scores.** All VLMs tested beat chance on this form (Fig. 4, p. 6).
- **Expect strong position bias.** Some models always pick the second slot (p. 6). Randomize or swap order, and test for slot bias before trusting a model.
- **Scale the verifier with repeated shuffled tournaments.** This helps even weak models (p. 7). Put more of the budget into verification as total budget grows (p. 8).
- **Prefer models that write out reasoning before the verdict.** The only consistent reasoner was also the most human-aligned (p. 10).
- **Measure inter-human agreement as the ceiling.** It was 0.79 for "closer to goal" judgments (p. 6).
- **Pixel and CLIP metrics miss physical plausibility, and their scale varies by task.** Compare scores only within a task (p. 10).
- **Generators fail mostly on long node-graph scripts (>80 lines).** Expose named numeric parameters, as with blend shapes, so tune-mode edits work (pp. 6, 21).

## Notable quotes
- "the bias when the same AI judge model is also involved in the pipeline being judged" (p. 2)
- "Certain VLMs, such as Qwen [4], consistently favor the second edit candidate in the pair, regardless of how we permute them." (p. 6)
- "even the highest-aligned model, Claude-3.5-Sonnet (0.66), falling short of inter-human alignment (0.79)." (p. 6)
- "When more compute is available, a higher share of verification yields greater benefits." (p. 2)
- "we observe that a more human-aligned candidate is generated in edit iteration 2 but is not selected by the verifier." (p. 14)
- "small metric differences can correspond to significant visual changes in the scene." (p. 10)

## Source map
| Section | PDF pages |
|---|---|
| Title, Fig. 1, abstract | 1 |
| 1 Introduction, 2 Related Works | 2–3 |
| 3 Methods, 3.1 Data, 3.1.1 Tasks and metrics | 3–4 |
| Fig. 2 pipeline, 3.1.2 Views, 3.2 Human baseline, 4.1 Setup | 4–5 |
| Fig. 3, Table 1 | 5 |
| 4.2 Results, 4.2.1 Generation, 4.2.2 Verification, Fig. 4 | 6 |
| Algorithm 1, 4.3 Verifier scaling, Fig. 5, 4.4 | 7 |
| Fig. 6, 4.4.1, Table 2, 5 Conclusion and limitations | 8 |
| S1 Verifier scaling (Figs. 7–8) | 9 |
| S2–S5 Failures, metric calibration, views | 10 |
| Figs. 9–11 Generator failures | 11–13 |
| Fig. 12 Full verification tree | 14 |
| Figs. 13–14 Cross-model verifier decisions | 15–16 |
| Fig. 15 Metric calibration | 17 |
| Figs. 16–17 Views | 18–19 |
| S6 Prompts (Figs. 18–21) | 20–22 |
| References | 23–24 |

Note: plot values marked "read from plot" (Figs. 4–6) are estimated from rendered figures. Only 0.5, 0.66 and 0.79 are stated in the text.
