---
slug: 3dcodebench
title: "3DCodeBench: Benchmarking Agentic Procedural 3D Modeling Via Code"
authors: Yipeng Gao, Lei Shu, Genzhi Ye, Xi Xiong, Ameesh Makadia, Meiqi Guo, Laurent Itti, Jindong Chen (Google DeepMind, Google Research, University of Southern California)
venue_year: arXiv preprint (arXiv:2606.01057v1, cs.CV), 31 May 2026 (header dated 2026-06-02)
pages: 41
tags: [3d-generation, code-generation, blender, benchmark, vlm-judge, human-preference, elo, bradley-terry, llm-as-judge, siglip, dinov3, uni3d, chamfer, infinigen, coding-agents, self-critique]
one_line: A Blender 5.0 procedural-modeling benchmark (212 Infinigen categories, ~26K code samples) that scores 12 VLMs with executability, view-paired SigLIP-2/DINOv3, Chamfer and Uni3D, validates those metrics against a blind pairwise human arena (3DCodeArena, Bradley-Terry Elo), and measures how well VLM judges recover human pairwise verdicts (best 77.1% A/B accuracy, kappa 0.54).
---

# 3DCodeBench: Benchmarking Agentic Procedural 3D Modeling Via Code

> **TL;DR:** 3DCodeBench turns 212 Infinigen procedural factories into standalone Blender 5.0 Python scripts with prompts, renders and GLB ground truth. It evaluates 12 frontier VLMs as procedural modelers on text-to-3D and image-to-3D (pp. 1–6).
> - **Metrics:** executability, view-paired SigLIP-2 and DINOv3 cosine over 4 fixed views, Chamfer distance, and Uni3D 3D–3D and cross-modal cosine (pp. 6, 24–25).
> - **Human ground truth:** the metrics are checked against 3DCodeArena, a blind, gray-shaded pairwise human vote arena with Bradley–Terry Elo (~2,500–3,100 votes) (pp. 6, 34–35).
> - **Metric agreement:** SigLIP-2 view similarity tracks per-model human Elo with Pearson r=0.964. DINOv3 has the best rank correlation, ρ=0.972. Executability alone barely tracks it (r=0.459) (pp. 7, 18).
> - **VLM judges vs. humans:** given the same pairwise comparison as the human voters, render-based VLM judges agree with humans 74–77% on doubly-decisive A/B rows (Cohen's κ 0.48–0.54). Code-only judges reach 63–68% (pp. 39–40).
> - **Error-feedback retries:** stateless retries lift executability from 0.692 to 0.972 (p. 9).
> - **Coding-agent harnesses:** native harnesses lift executability but do not improve conditional shape fidelity (p. 10).
> - **Visual self-critique:** mildly helps text-to-3D and slightly hurts image-to-3D under SigLIP-2 (p. 33).

## Key facts
- **Task:** a policy π maps a condition c (text, optional images) to a script $f_\pi$. Blender 5.0 executes it into a mesh $M_\pi$. Each task is a triplet $(c, f^\star, M^\star)$, scored by an executability indicator and a similarity $D(M_\pi, M^\star)$. Refinement runs for T≥1 steps (p. 4).
- **Benchmark:** 212 object categories from Infinigen (organic, manufactured, architectural) (p. 5).
  - Script length: median 387 lines, mean 531.
  - File size: mean 20.5 KB, median 14.9 KB.
  - Some scripts exceed 1,000 lines (pp. 5–6).
- **Training corpus:** 12,963 instances, each with 4 canonical views (45°/135°/225°/315°), two scripts (textured and geometry-only, ≈26K code samples), a baked GLB and 3 caption styles (pp. 5–6).
- **Models:** 12 VLMs, from Claude Haiku 4.5 up to GPT-5.5. Gemini 2.5 Pro and GPT-5.4 Nano were excluded for single-shot executability below 10% (pp. 7, 20).
- **Arena:**
  - Bradley–Terry MLE, LMArena convention: ties and "both bad" count 0.5/0.5.
  - Recentered to mean 1000 at 400/ln 10 Elo points per logit, with 1000-resample bootstrap 95% CIs (p. 6).
  - Vote counts: ~3,100 (p. 6), 3,098 (Fig. A.1, p. 16), "roughly 2,500" (p. 34), and 2,560 in the judge-study snapshot (p. 35).
- **Top Elo:** GPT-5.5 1,163, Gemini 3.1 Pro 1,147, Gemini 3.5 Flash 1,119. The lowest is Claude Haiku 4.5 at 799 (p. 17).
- **Human ↔ metric correlation** (per model, n=12, best-level, Fig. A.2 p. 18):

  | Metric | Pearson r | Spearman ρ |
  |---|---|---|
  | SigLIP-2 view-paired (cond.) | 0.964 | 0.956 |
  | Uni3D 3D↔3D (cond.) | 0.923 | 0.923 |
  | DINOv3 (cond.) | 0.925 | 0.972 |
  | Uni3D Text↔3D (cond.) | 0.861 | 0.821 |
  | Chamfer (cond.) | 0.848 | 0.815 |
  | Executability | 0.459 | 0.287 |

- **Best VLM judge vs. humans:** Gemini 3.1 Pro on renders reaches 77.1% A/B accuracy with κ=+0.542 and covers 94.2% of human-decisive rows (p. 40).

## Problem & motivation
The authors name four gaps in existing evaluation (p. 2):
1. There is no aligned procedural data. ShapeNet and Objaverse have meshes but no code.
2. Environments lack real geometric complexity. BlenderGym is about editing, and VoxelCodeBench uses voxel grids.
3. Single-shot evaluation ignores the iterative agentic loop.
4. There are no standardized metrics, no shared reference set and no human-preference arena.

The paper also states that "automated metrics may not fully capture the perceptual quality of 3D shapes". This is why the human arena exists (p. 1).

## Core contributions
1. **3DCodeBench:** 212 classes and 26K object–code pairs, curated by an agentic pipeline with human verification (pp. 3–6).
   - The pipeline includes a Skills Library (Code Simplifier, Simulator, Visual Critic, Mesh Analyzer) and an Experience Library (Class Deduplication, Parts Assembly, Blender 5.0 API, Code Organization) (pp. 4–5).
2. **3DCodeArena:** a public blind pairwise human-vote platform that produces Bradley–Terry Elo (pp. 6, 34–38).
3. **Analysis of 12 VLMs:**
   - Correlation of metrics with human Elo.
   - Ablations on thinking budget, number of views and temperature.
   - Error-feedback retry, native coding-agent harnesses, visual self-critique and a text→image→3D pipeline (pp. 7–11, 20–41).
4. **LLM/VLM-as-judge study:** 4 Google judges × {image, code} modes against 2,508 human votes (pp. 35–40).

## Method

### Curation pipeline (pp. 4–5)
- Infinigen factories are converted into standalone Blender 5.0 scripts through API migration, geometric validation and code simplification.
- **Visual Critic:** a VLM "compares multi-view renders of the generated object against the original reference" (p. 5).
- **Mesh Analyzer:** checks for invalid geometry, non-manifold artifacts and abnormally high vertex counts (p. 5).
- **Human-in-the-loop:** annotators verify that each sample executes, that its caption is semantically accurate (captions from Gemini 3.1 Pro) and that it aligns visually with the reference.
  - If agents keep failing, an expert gives targeted textual or visual-annotation feedback.
  - Only triplets that pass the audit are kept (p. 5).

### Evaluation metrics (pp. 6, 24–25)
- **Render rig:**
  - Each script runs in a fresh Blender 5.0 subprocess with a 240 s budget.
  - 4 views at 45°/135°/225°/315° (turntable frames 5/15/25/35) under a standardized Cycles rig (pp. 6, 24).
- **Executability (Eq. 1):** at least one mesh object, with no timeout.
  - Failures fall into exactly one bucket: ERR_EXEC, ERR_NO_MESH, ERR_RENDER or ERR_TIMEOUT.
  - Recurring exception fingerprints (a hash of the error type plus a truncated traceback) diagnose API drift (p. 24).
- **View-paired image similarity (Eq. 2):** cosine $\psi(r_v(M_\pi)),\psi(g_v)$ at the same camera, averaged over the 4 views.
  - Encoders: SigLIP-2 `google/siglip2-so400m-patch16-naflex` (semantic) and DINOv3 `facebook/dinov3-vitl16-pretrain-lvd1689m` ViT-L/16 (shape/structure).
  - DINOv3 is "less sensitive to surface appearance, which is desirable here because generated meshes are rendered untextured … while the reference renders are full-color" (p. 24).
  - **The max over views is deliberately omitted.** It "reduces to 'the easiest viewpoint to match', which a model can satisfy without recovering the overall geometry" (p. 24).
- **Text–render similarity (Eq. 3):** SigLIP-2 image↔text cosine, reported as mean and max over views.
  - A GT baseline (the same metric applied to reference renders) acts as a soft ceiling (pp. 24–25).
- **Chamfer (Eq. 4):** K=8192 area-uniform surface points, each set centered and scaled to the unit bounding sphere.
  - Symmetric squared Chamfer, minimised over 4 yaw rotations (0/90/180/270° about z), using cKDTree (p. 25).
- **Uni3D (Eq. 5):** Uni3D-Giant point encoder on (xyz, rgb), 8192 points, 1024-dim CLIP-aligned latent (EVA02-E-14-plus, laion2b_s9b_b144k).
  - Reports 3D–3D cosine and cross-modal cosine (vs. the prompt text, or vs. the 45° reference image) (p. 25).
- **Conditional vs. penalized aggregation (Eq. 6):**
  - *Conditional* averages over executed instances only.
  - *Penalized* assigns 0 to failures. For Chamfer it assigns 1.5×max of the run's executed instances.
  - With the penalized form, "a model is never rewarded for suppressing weak outputs". Headline Table A.1 uses penalized values (p. 25).
  - The Table A.1 caption itself says "conditional mean" (p. 17), so the source is inconsistent.

### 3DCodeArena protocol (pp. 6, 34–35)
- **Pairing:** the server samples a prompt from the 212-instance set and picks two distinct models that both produced an executable mesh. Every arena pair contains only executed scripts (p. 7).
- **Presentation:**
  - GLBs are shown side by side as Model A / Model B, and identities are hidden until after the vote.
  - **Every mesh is re-skinned with one shared neutral-gray MeshStandardMaterial** (color 0xb8b8bc, roughness 0.7, metalness 0, double-sided) "to judge geometry alone" (p. 34).
  - Cameras auto-fit the bounding box. OrbitControls let voters rotate and zoom each side independently (p. 35).
  - **Presentation order is randomized per vote with a deterministic swap bit** so positional bias averages out (p. 35).
- **Vote options:** four buttons: A better / B better / Tie / Both bad (p. 35).
- **Bookkeeping:**
  - Each vote is keyed by a stable browser fingerprint to suppress duplicates (p. 34).
  - Text→3D and Image→3D keep separate Elo scales (pp. 6, 35).
- **Voter tip box:** three rules "we found materially affect vote quality in pilot runs" (p. 35):
  1. Judge shape only.
  2. Wait until both viewers finish loading.
  3. Rotate and zoom from multiple angles.
- **Leaderboard:**
  - Bradley–Terry Elo recomputed every 30 min (nightly per p. 34) with bootstrap CIs. K=4 and K=8 online variants.
  - A per-pair win-rate matrix shows n per cell, so readers can check "whether a given Elo gap is supported by enough head-to-head votes" (p. 35).

### Inference setup (pp. 20–21, 25–30)
- **Decoding:** temperature 0.7, a 65,536-token output cap and a Markdown-fence stripper (p. 20).
- **Thinking-budget mapping:**
  - Claude: budget_tokens ∈ {0, 4K, 16K, 32K}, plus 64K at xhigh.
  - GPT: reasoning.effort passed through.
  - Gemini: thinking_level enum.
  - Gemma: high only (p. 20).
- **Verbatim system prompts** for text-to-3D (C.1) and image-to-3D (C.2) (pp. 26–28):
  - Pure Python output with no fences.
  - Blender 5.0 with an allow-list (bpy, bmesh, mathutils, stdlib subset, numpy, scipy).
  - One object at the origin with no ground plane.
  - "model them as real geometry rather than as flat surfaces with a label".
  - Untextured, no render call, no sys.exit.
- **Multi-turn error template (C.3):** a stateless retry that pastes the previous code plus stderr, truncated as head 70% + tail 30% within a 3K-character cap.
  - It lists status, meshes produced, views rendered and attempt k of N.
  - It ends "Do not just retry the same approach" (pp. 28–29).
- **Visual self-critique prompts (C.4):**
  - Reply format: NEEDS_FIX:NO plus a one-sentence assessment, or NEEDS_FIX:YES plus a ≤100-word assessment and a full script.
  - Text-to-3D priority order: missing parts, floating pieces, wrong proportions, misalignment, missing detail, wrong overall shape.
  - Image-to-3D compares view by view at the same angle. Its "Conservatism bias" is: "When in doubt, prefer NEEDS_FIX:NO" (pp. 29–30).
- **Text-to-image meta-prompt (C.5):** single object filling 70–80% of the frame, neutral background, soft even lighting, three-quarter view at 30–45° and about 15° above eye level (p. 30).
- **Coding-agent harness (C.6):**
  - Claude Code, Codex CLI or gemini-cli with default prompts.
  - The scratch directory holds an empty `out.py` and `run_blender.sh`. Budget is 600–900 s wall-clock (pp. 30–31).

### VLM-as-judge study (App. F, pp. 35–40)
- **Data:**
  - 2,560 arena votes snapshotted. 52 (2%) were dropped for missing artifacts, leaving n=2,508.
  - Verdict split: 1,012 a / 1,105 b / 192 tie / 199 both_bad.
  - Track split: 1,455 image-track and 1,053 text-track (p. 35).
- **Judges:** Gemini 3 Flash, Gemini 3.1 Flash Lite, Gemini 3.1 Pro and Gemma 4 31B.
- **Modes:**
  - *Image mode:* 4 renders per side (frames 5/15/25/35) plus 1–4 reference images on image-track prompts.
  - *Code mode:* the full .py source per side, capped at 60K characters (fewer than 1% of pairs hit the cap) (pp. 35–36).
- **Decoding and output:** greedy decoding (T=0) at thinking=low. Systems are anonymized as System A / System B. Output is single-line JSON `{winner ∈ {a,b,tie,both_bad}, reasoning (1–3 sentences)}` (p. 36).
- **Position bias:** a deterministic per-vote swap bit `Random(vote_id).random() < 0.5` swaps the sides, and the verdict is un-swapped afterwards (p. 36). This is **one order per pair, randomized**, not both orders.
- **Cost:** 4×2×2,508 ≈ 20K API calls in ~4 h. 13 pairs failed JSON parsing (p. 39).
- **Image-mode judge prompt** (abridged in the paper, p. 39), verbatim:
  > You are an impartial judge in a 3D-modeling arena. Two anonymous AI systems were each given the SAME prompt and asked to produce a 3D object in Blender using Python. We rendered the resulting 3D object from four canonical viewpoints. Your job is to decide which side better matches the prompt, judging only from the renders.... # Verdict options a / b / tie / both_bad. # Criteria (weighted in order) 1. Object identity. 2. Structural correctness. 3. Geometric detail. 4. For image-to-3D: faithfulness to the reference images. Color/material is NOT a criterion. # Output format Output STRICTLY a single JSON object {"winner": ..., "reasoning": ...}.
- **Code-mode prompt:** "structurally parallel". It judges the likelihood of producing the correct object without running the code, covering object intent, structural decomposition, geometric detail and executability (p. 39).

## Experiments & results

### Table A.1: main results (best thinking level, both tracks) (p. 17)
| Model | Exec | SigLIP-2 | DINOv3 | Chamfer↓ | Uni3D | Uni3D t/i–3D | Elo | Tok | Time s | Tok/s | Cost $ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Gemini 3 Flash | 0.481 | 0.810 | 0.528 | 0.067 | 0.543 | 0.277 | 1,039 | 2,647 | 34.0 | 78 | 0.02 |
| Gemini 3.1 Flash Lite | 0.575 | 0.778 | 0.496 | 0.077 | 0.445 | 0.246 | 877 | 875 | 36.7 | 24 | 0.01 |
| Gemini 3.1 Pro | 0.725 | 0.824 | 0.569 | 0.069 | 0.567 | 0.284 | 1,147 | 2,030 | 162.9 | 12 | 0.19 |
| Gemini 3.5 Flash | 0.464 | 0.824 | 0.563 | 0.068 | 0.519 | 0.266 | 1,119 | 3,590 | 93.3 | 38 | 0.04 |
| Gemma 4 26B | 0.517 | 0.786 | 0.483 | 0.077 | 0.435 | 0.248 | 859 | 2,678 | 113.7 | 24 | free |
| Gemma 4 31B | 0.582 | 0.801 | 0.518 | 0.076 | 0.494 | 0.261 | 952 | 1,732 | 119.1 | 15 | free |
| Claude Haiku 4.5 | 0.502 | 0.761 | 0.413 | 0.095 | 0.363 | 0.219 | 799 | 3,770 | 23.3 | 162 | 0.02 |
| Claude Sonnet 4.6 | 0.804 | 0.813 | 0.551 | 0.068 | 0.525 | 0.277 | 1,015 | 16,508 | 200.3 | 82 | 0.26 |
| Claude Opus 4.7 | 0.910 | 0.814 | 0.545 | 0.067 | 0.490 | 0.268 | 1,006 | 2,363 | 30.0 | 79 | 0.08 |
| GPT-5.4 mini | 0.731 | 0.803 | 0.526 | 0.070 | 0.506 | 0.275 | 951 | 2,402 | 155.8 | 15 | 0.10 |
| GPT-5.4 | 0.866 | 0.817 | 0.560 | 0.064 | 0.552 | 0.285 | 1,074 | 2,725 | 168.0 | 16 | 0.18 |
| GPT-5.5 | 0.906 | 0.834 | 0.576 | 0.059 | 0.562 | 0.284 | 1,163 | 3,748 | 160.1 | 23 | 0.28 |

Fig. A.1 (p. 16) gives per-query costs that differ from Table A.1 for some models: Gemini 3.1 Pro $0.12, Sonnet $0.29, Opus $0.14, GPT-5.4 mini $0.11, GPT-5.4 $0.20, GPT-5.5 $0.32, Haiku $0.03. The Pareto frontier runs Flash Lite → 3 Flash → 3.5 Flash → 3.1 Pro → GPT-5.5. Claude Opus and Sonnet sit "about 130 to 160 Elo lower than Gemini models at similar or lower cost" (p. 16).

Tables A.2 (single-shot) and A.3 (thinking-level average) give near-identical rankings (p. 19). Differences:
- **Single-shot run (A.2):** Gemini 3 Flash Exec 0.547 and Uni3D 0.531. Gemini 3.5 Flash Exec 0.479 and Uni3D 0.599.
- **Thinking-level average (A.3):** Gemini 3.1 Flash Lite Exec 0.430. Gemini 3.5 Flash Uni3D 0.470.

### Single-shot robustness (Fig. A.3, p. 18)
| Metric | r | ρ |
|---|---|---|
| SigLIP-2 | 0.956 | 0.974 |
| Uni3D 3D↔3D | 0.939 | 0.951 |
| DINOv3 | 0.927 | 0.965 |
| Uni3D Text↔3D | 0.875 | 0.783 |
| Executability | 0.481 | 0.378 |
| Chamfer | 0.770 | 0.690 |

"Executability is the weakest correlate, consistent with our finding that physical plausibility, not mere code execution, drives human preference." (p. 17)

### Ablations
- **Thinking budget** (pp. 8–9, 21):
  - Flash Lite gains ≈19 executability points from minimal to high. Pro-class models change by fewer than 5 points. Opus 4.7 plateaus at minimal.
  - Matching the thinking level to model capability gives a "3–5× cost reduction at comparable quality".
- **Number of input views, N=1–4** (pp. 9, 21–24, Table A.4):
  - Conditional SigLIP-2 varies by ≤0.012 within each backbone. Uni3D ranges stay within 0.02–0.06.
  - Gemini 3.1 Pro peaks at N=4 (Exec 0.758±0.031).
  - Smaller models peak earlier: Gemini 3 Flash at N=3, Gemma 31B at N=2, Gemma 26B at N=1.
- **Temperature** (pp. 40–41):
  - T=2.0 is worst in every cell, and {0, 0.7, 1.0} are indistinguishable on strong models.
  - At T=0, Flash Lite uses ~63K thinking tokens per instance ($20.34 per pass) vs. ~4K ($2.47) at T=0.7.
  - Recommendation: T=0.7. Avoid T≥1.5.

### Table 1 / D.1: multi-turn error-feedback (≤2 stateless retries) (pp. 9, 32)
| Model | Exec ST | Exec MT | ΔSigLIP-2 | ΔCD | ΔUni3D |
|---|---|---|---|---|---|
| Gemini 3 Flash | 0.547 | 0.936 | +0.208 | −0.009 | +0.006 |
| Gemini 3.1 Flash Lite | 0.580 | 0.929 | +0.164 | +0.000 | +0.000 |
| Gemini 3.1 Pro | 0.698 | 0.993 | +0.145 | −0.193 | +0.130 |
| Gemini 3.5 Flash | 0.479 | 0.946 | +0.201 | +0.036 | +0.212 |
| Gemma 4 26B | 0.535 | 0.927 | +0.171 | −0.002 | +0.001 |
| Gemma 4 31B | 0.554 | 0.976 | +0.204 | +0.001 | −0.001 |
| Claude Sonnet 4.6 | 0.804 | 0.993 | +0.068 | −0.130 | +0.058 |
| Claude Opus 4.7 | 0.910 | 1.000 | +0.033 | −0.084 | +0.056 |
| GPT-5.4 mini | 0.731 | 0.995 | +0.110 | −0.237 | +0.124 |
| GPT-5.4 | 0.866 | 1.000 | +0.066 | −0.117 | +0.084 |
| GPT-5.5 | 0.906 | 1.000 | +0.040 | −0.129 | +0.086 |
| Aggregate | 0.692 | 0.972 | +0.128 | −0.079 | +0.069 |

- The text gives the aggregate over 22 cells as 0.702 → 0.974 (+27.2 pp). Table 1 says 0.692 → 0.972 (p. 10).
- About 90% of baseline failures are Blender 5.0 API mismatches (p. 32).
- Table D.1 splits recoveries into "a0 lucky" (resample without feedback) and "mt fixed". For example, Gemini 3 Flash text: 34 lucky, 33 fixed, 16 failed. Opus text: 11 / 5 / 0. Total cost on failed instances is $55.54 (p. 32).

### Table 2: native coding-agent harness, text-to-3D (p. 10)
| Backbone | Harness | Exec ST→Agent | SigLIP-2 cond | Uni3D | CD cond |
|---|---|---|---|---|---|
| Gemini 3 Flash | Gemini CLI | 0.608→0.995 | 0.175→0.170 | 0.495→0.517 | 0.071→0.072 |
| Gemini 3.1 Flash Lite | Gemini CLI | 0.608→1.000 | 0.155→0.121 | 0.412→0.366 | 0.078→0.087 |
| Gemini 3.1 Pro | Gemini CLI | 0.703→0.991 | 0.175→0.173 | 0.514→0.515 | 0.073→0.078 |
| Gemini 3.5 Flash | Antigravity CLI | 0.448→0.986 | 0.183→0.162 | 0.574→0.543 | 0.072→0.074 |
| Claude Sonnet 4.6 | Claude Code | 0.778→0.986 | 0.178→0.166 | 0.507→0.508 | 0.074→0.062 |
| Claude Opus 4.7 | Claude Code | 0.887→1.000 | 0.179→0.175 | 0.465→0.533 | 0.068→0.071 |
| GPT-5.4 mini | Codex CLI | 0.670→1.000 | 0.171→0.154 | 0.492→0.450 | 0.071→0.072 |
| GPT-5.4 | Codex CLI | 0.863→1.000 | 0.175→0.168 | 0.520→0.493 | 0.068→0.068 |
| GPT-5.5 | Codex CLI | 0.877→0.995 | 0.186→0.186 | 0.526→0.522 | 0.066→0.065 |
| Average | — | 0.716→0.995 | 0.173→0.163 | 0.506→0.494 | 0.071→0.071 |

- On the ST∩Agent intersection: SigLIP-2 −0.010, Chamfer +0.001, Uni3D −0.003.
- The authors conclude the harness "does not yield semantically richer or more shape-accurate geometry once a script compiles" (p. 10). The text cites 8 backbones (0.747→0.973), while the table lists 9 rows.

### Table D.2: visual self-critique (≤2 iterations, revert-on-break) (pp. 32–33)
| Model | Task | n | DONE@1 | FIX/FIX | ΔSigLIP | win/lose |
|---|---|---|---|---|---|---|
| Gemini 3 Flash | text | 129 | 0 | 86 | +0.0030 | 46/31 |
| Gemini 3.1 Flash Lite | text | 129 | 2 | 85 | +0.0057 | 36/29 |
| Gemini 3.5 Flash | text | 75 | 8 | 39 | +0.0062 | 36/18 |
| Gemma 4 26B | text | 99 | 2 | 72 | +0.0085 | 50/19 |
| Gemma 4 31B | text | 116 | 15 | 71 | +0.0055 | 47/34 |
| Gemini 3 Flash | image | 103 | 3 | 86 | −0.0062 | 36/46 |
| Gemini 3.1 Flash Lite | image | 117 | 15 | 78 | −0.0081 | 32/39 |
| Gemini 3.5 Flash | image | 101 | 14 | 67 | +0.0126 | 40/20 |
| Gemma 4 26B | image | 128 | 6 | 93 | −0.0063 | 34/48 |
| Gemma 4 31B | image | 119 | 49 | 39 | −0.0088 | 21/36 |

- The text states that image-to-3D flips "uniformly negative" (−0.006 to −0.009). The table's Gemini 3.5 Flash image row is +0.0126, so the source is inconsistent.
- Authors' explanation: SigLIP-2 "weights global appearance over fine geometric correctness". Inspecting a sample of "losses" turned up "several visually better fixes scoring lower" (p. 33).
- The strongest critic is the most conservative. Gemma 31B accepts 41% at DONE@1, vs. 3–13% for the smaller models (p. 33).

### Table D.3: text → Nano Banana Pro image → 3D (pp. 33–34)
| Model | A.exec | B.exec | C.exec | A.SigLIP | B | C | ΔB−A | ΔC−A |
|---|---|---|---|---|---|---|---|---|
| Gemini 3 Flash | 0.81 | 0.54 | 0.56 | 0.142 | 0.083 | 0.085 | −0.059 | −0.053 |
| Gemini 3.1 Flash Lite | 0.84 | 0.48 | 0.49 | 0.130 | 0.063 | 0.065 | −0.067 | −0.059 |
| Gemini 3.1 Pro | 0.79 | 0.75 | 0.85 | 0.140 | 0.122 | 0.144 | −0.018 | +0.011 |
| Gemini 3.5 Flash | 0.41 | 0.52 | 0.54 | 0.082 | 0.055 | 0.094 | −0.027 | +0.012 |
| Gemma 4 26B | 0.61 | 0.72 | 0.78 | 0.097 | 0.102 | 0.113 | +0.006 | +0.014 |
| Gemma 4 31B | 0.69 | 0.75 | 0.81 | 0.120 | 0.119 | 0.123 | −0.001 | +0.005 |

Each generated photo costs $0.134 ($28.27 for all 212) (p. 33).

### Table F.1: judge vs. human, four-verdict view (p. 39)
| Judge | Mode | n | Agree | Decisive | img-acc | txt-acc | a | b | tie | b-bad |
|---|---|---|---|---|---|---|---|---|---|---|
| Gemini 3.1 Pro | image | 2508 | 64.7% | 72.6% | 65.4% | 63.7% | 1129 | 1162 | 64 | 153 |
| Gemini 3 Flash | image | 2508 | 64.2% | 74.4% | 64.3% | 64.1% | 1183 | 1248 | 34 | 43 |
| Gemini 3.1 Flash Lite | image | 2508 | 63.0% | 73.4% | 62.9% | 63.1% | 1173 | 1268 | 44 | 23 |
| Gemma 4 31B | image | 2508 | 62.5% | 72.6% | 63.0% | 61.9% | 1137 | 1293 | 34 | 44 |
| Gemini 3 Flash | code | 2506 | 56.9% | 67.4% | 56.2% | 57.9% | 1111 | 1395 | 0 | 0 |
| Gemma 4 31B | code | 2505 | 55.4% | 65.6% | 55.1% | 55.8% | 1078 | 1425 | 0 | 2 |
| Gemini 3.1 Flash Lite | code | 2502 | 52.6% | 62.3% | 52.9% | 52.3% | 1101 | 1387 | 6 | 8 |
| Gemini 3.1 Pro | code | 2506 | 51.7% | 59.6% | 50.1% | 53.9% | 955 | 1234 | 317 | 0 |

- **Chance lines:** four-class chance is 25%, and the majority baseline is 44.1% (pp. 39–40).
- **Abstentions:**
  - Flash, Flash Lite and Gemma "collapse to a binary a/b vote": 0–3.1% non-decisive, vs. the human rate of 15.6%.
  - Pro abstains on 8.7% of image calls and 12.6% of code calls (p. 40).
- **Side split in the counts:** every judge calls "b" slightly more often than "a" (b/a ≈ 1.03–1.32), much like humans (1,012 a / 1,105 b). The randomized swap means this reflects content, not position. This is an observation from the table and is not analysed in the text.

### Table F.2: judge vs. human, doubly-decisive A/B rows (p. 40)
| Judge | Mode | n_ab | Acc | κ | φ | Cov | img-acc | txt-acc | aa | ab | ba | bb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Gemini 3.1 Pro | image | 1994 | 77.1% | +0.542 | +0.543 | 94.2% | 78.0% | 76.0% | 741 | 212 | 244 | 797 |
| Gemini 3 Flash | image | 2082 | 75.6% | +0.513 | +0.513 | 98.3% | 76.7% | 74.3% | 754 | 239 | 268 | 821 |
| Gemini 3.1 Flash Lite | image | 2079 | 74.7% | +0.494 | +0.494 | 98.2% | 75.5% | 73.8% | 739 | 253 | 272 | 815 |
| Gemma 4 31B | image | 2075 | 74.0% | +0.479 | +0.479 | 98.0% | 75.3% | 72.3% | 718 | 272 | 267 | 818 |
| Gemini 3.1 Pro | code | 1864 | 67.7% | +0.348 | +0.349 | 88.1% | 68.8% | 66.2% | 543 | 330 | 273 | 718 |
| Gemini 3 Flash | code | 2116 | 67.4% | +0.345 | +0.345 | 100.0% | 67.0% | 67.9% | 629 | 383 | 307 | 797 |
| Gemma 4 31B | code | 2113 | 65.6% | +0.307 | +0.309 | 100.0% | 65.7% | 65.5% | 593 | 417 | 310 | 793 |
| Gemini 3.1 Flash Lite | code | 2102 | 62.6% | +0.249 | +0.249 | 99.5% | 63.6% | 61.3% | 579 | 426 | 360 | 737 |

- κ=+0.542 is "substantial on Landis–Koch". Pro trades ~4 pp of coverage for a ~1.5 pp accuracy gain (p. 40).
- **Reference anchor:** image-track prompts, where 4 reference views anchor the judge, are 2–3 pp easier than text-track for every image judge. The gap vanishes in code mode, "consistent with the gain arising from the visual anchor" (p. 40).
- **Flash Lite in code mode:** its reasoning "weight[s] surface-code style over geometric intent" (p. 40).

## Limitations
- **The arena judges geometry only.** Meshes are gray re-skinned and the prompts say "Leave geometry untextured". Nothing here measures texture or material quality (pp. 26, 34).
- **The judge study controls position by one randomized order per pair, not both orders.** Positional preference "registers only as residual symmetric noise" (p. 36).
- **The human–metric correlation is per model (n=12 points), not per pair.** Per-pair metric agreement with humans is not reported (pp. 7, 18).
- **SigLIP-2 can mis-score geometric improvements.** It "weights global appearance over fine geometric correctness" (p. 33).
- **No inter-annotator agreement or human test–retest reliability is reported.**
  - The vote count differs across sections (~2,500 / 3,098 / ~3,100 / 2,560).
  - Duplicates are suppressed only by browser fingerprint (pp. 6, 16, 34–35).
- **The study's own numbers disagree in places:**
  - Aggregate executability 0.692 vs. 0.702.
  - 8 vs. 9 harness backbones.
  - The "uniformly negative" image self-critique claim vs. a +0.0126 row.
  - "Penalized" vs. "conditional" for the Table A.1 headline.
- **Limited scope:** a single platform (Blender 5.0) and a single source (Infinigen). Future work: scenes, and Houdini/Unreal "to disentangle API memorization" (p. 11).
- **Judges are Google models only.** Claude and GPT were not tested as judges (p. 35).

## Key terms
| Term | Definition |
|---|---|
| Executability | 1 if the script runs in Blender 5.0 within 240 s and leaves ≥1 mesh object (p. 24). |
| View-paired similarity | Cosine of image embeddings of the generated and reference render at the same camera, averaged over 4 views (p. 24). |
| Conditional / penalized | Average over successful runs only, or over all runs with failures scored 0 (Chamfer: 1.5×max) (p. 25). |
| 3DCodeArena | Public blind pairwise human vote site with gray-shaded orbitable GLBs and 4 verdicts (pp. 34–35). |
| Bradley–Terry Elo | MLE log-strengths, ties = 0.5/0.5, mean 1000, 400/ln10 per logit, bootstrap CIs (p. 6). |
| Swap bit | Deterministic per-vote coin `Random(vote_id).random()<0.5` that randomizes side order (p. 36). |
| Decisive row | A vote where the human picked a or b (not tie / both bad) (p. 39). |
| Doubly-decisive | Both human and judge picked a or b (p. 40). |
| Coverage | Fraction of human-decisive rows the judge also called decisively (p. 40). |
| a0 lucky / mt fixed | Recovery from a fresh resample vs. from consuming the traceback (p. 32). |
| Revert-on-break | Self-critique guard that restores the last good script if a fix fails to render (p. 33). |
| DONE@1 | Critic accepts the baseline at the first iteration (p. 33). |

## Relations to other work
- **Builds on:** Infinigen (Raistrick et al. 2023, 2024), the source of the factories.
- **Encoders and metrics:** SigLIP 2 (arXiv:2502.14786), DINOv3 (arXiv:2508.10104), Uni3D (ICLR 2024) and Chamfer (Fan et al. 2017).
- **Arena convention:** LMArena/LMSYS (pp. 6, 34).
- **Contrasted with:**
  - BlenderGym (CVPR 2025): editing, not generation.
  - VoxelCodeBench (arXiv:2604.02580): voxels, single-shot.
  - SceneScript: layout.
  - 3DGen-Bench (arXiv:2503.21745): human preferences, but for neural text-to-3D with no code.
  - CADBench / BlenderLLM (arXiv:2412.14203): low-complexity objects (pp. 2, 4).
- **Agentic loops:** 3D-GPT (arXiv:2310.12945), SceneCraft (ICML 2024), LL3M (arXiv:2508.08228), CADCodeVerify (arXiv:2410.05340), 3D-Generalist (arXiv:2507.06484), VIGA (arXiv:2601.11109), Proc3D (arXiv:2601.12234), Articraft (arXiv:2605.15187), Infinigen-Sim (arXiv:2505.10755) (p. 3).
- **Sibling paper:** 3DCodeVerse (same first author) uses 3DCodeBench factories as its held-out benchmark (see `3dcodeverse.md`).

## Practical takeaways for builders
- **Validate every automatic metric against blind human pairwise votes before trusting it.** Here executability correlates with humans at only r=0.46, while view-paired SigLIP-2 reaches 0.96 (p. 18).
- **Average over fixed views, never take the max over views.** The max rewards "the easiest viewpoint to match" (p. 24).
- **Use DINOv3 when references and candidates differ in shading or texturing.** It is less sensitive to surface appearance (p. 24).
- **For pairwise judging, a VLM on renders reaches ~75–77% agreement with humans on decisive rows** (κ≈0.5). Code-only judging is ~10 pp worse (p. 40).
- **Expect VLM judges to almost never say "tie" or "both bad"** (0–3% vs. 15.6% for humans). Calibrate or score A/B only (p. 40).
- **Give judges a visual reference.** It adds 2–3 pp of judge accuracy (p. 40).
- **Randomize side order with a deterministic seed per pair, and log un-swapped identities** (pp. 35–36).
- **Show voters the rules:** judge only the target property, wait for both sides to load, and inspect from multiple angles (p. 35).
- **For self-critique loops, add revert-on-break and a "when in doubt, accept" bias.** Small critics over-fix (p. 33).
- **Retry API errors statelessly** with code plus a head-70%/tail-30% truncated traceback in 3K characters. This lifts executability to ~0.97 for little cost (pp. 28, 32).

## Notable quotes
- "Recognizing that automated metrics may not fully capture the perceptual quality of 3D shapes, we build 3DCodeArena, a ranking platform based on pairwise human preferences over generated 3D outputs." (p. 1)
- "SigLIP-2 view similarity is the strongest linear predictor of human preference (Pearson r = 0.964), while DINOv3 achieves the highest rank correlation (Spearman ρ = 0.972)." (pp. 7–8)
- "We omit the max_v aggregation: under view-paired comparison, it reduces to 'the easiest viewpoint to match', which a model can satisfy without recovering the overall geometry." (p. 24)
- "the metric weights global appearance over fine geometric correctness, so a geometrically improved fix that changes a leg's silhouette can score as a loss." (p. 33)
- "Image judging is usable; code judging is borderline." (p. 39)
- "Pro alone uses tie and both_bad. Flash, Flash Lite, and Gemma collapse to a binary a/b vote" (p. 40)
- "The harness addresses simple API usage errors. However, it does not yield semantically richer or more shape-accurate geometry once a script compiles." (p. 10)

## Source map
Text was extracted with PyMuPDF. Page images could not be rendered (poppler missing), so figure-only content is limited to axis labels and the r/ρ annotations embedded as text.

| Section | PDF pages |
|---|---|
| Abstract, Intro, Fig. 1 | 1–3 |
| Related work | 3–4 |
| 3.1 Task, 3.2 Curation (Fig. 2) | 4–5 |
| 3.3 Statistics (Fig. 3) | 5–6 |
| 3.4 Metrics + 3DCodeArena | 6 |
| 4.1 Human vs metric (Fig. 4) | 7–8 |
| 4.2 Thinking / views (Fig. 5) | 8–9 |
| 4.3 Agents (Tables 1–2) | 9–10 |
| 4.4 Qualitative (Fig. 6), 5 Conclusion | 11 |
| References | 12–15 |
| A.1 Cost–Elo Pareto (Fig. A.1) | 16 |
| A.2–A.4 Tables A.1–A.3, Figs. A.2–A.3 | 17–19 |
| A.5 Models / decoding / exclusions | 20–21 |
| A.6–A.7 Thinking & view ablations (Fig. A.4, Table A.4) | 21–24 |
| B Metric implementation (Eqs. 1–6) | 24–25 |
| C.1–C.6 Verbatim prompts, harness setup | 25–31 |
| D.1–D.3 Retry, self-critique, text→image→3D | 31–34 |
| E Arena interface (Figs. E.1–E.3) | 34–38 |
| F Judge vs human (Tables F.1–F.2, judge prompt) | 35–40 |
| G Temperature ablation (Fig. G.1) | 40–41 |
