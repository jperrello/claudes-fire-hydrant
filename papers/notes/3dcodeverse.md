---
slug: 3dcodeverse
title: "3DCodeVerse: Exploring 3D Worlds as Code"
authors: Yipeng Gao, Ziyao Zeng, Jinfa Huang, Yijiang Li, Haolin Xiong, Wang Qin, Xinlei Yu, Youheng Yao, Jie Zhang, Kun-Yu Lin, Rong Liu, Yinyuan Zhao, Yajie Zhao, Meiqi Guo, Jiebo Luo, Lei Shu, Yunhao Ge, Xinyu Hu, Laurent Itti (USC, Yale, U. Rochester, UCSD, Columbia, NTU, UCSC, Google DeepMind, Philo Labs)
venue_year: arXiv preprint (arXiv:2610.22341v1, cs.CV), 15 Oct 2026
pages: 34
tags: [3d-generation, code-generation, coding-agents, procedural-modeling, blender, threejs, cadquery, urdf, glsl, articulated-objects, vlm-judge, dataset, fine-tuning, dpo, harness-engineering]
one_line: An open ecosystem for generating 3D content as executable code, made of a 2M-row multi-language 3D code dataset (3DCodeVerse-2M), a multi-agent DAG harness that verifies and repairs programs using execution checks, spatial measurements and a VLM judge, and fine-tuned open models.
---

# 3DCodeVerse: Exploring 3D Worlds as Code

> **TL;DR:** 3DCodeVerse treats 3D content (static objects, articulated objects, scenes, shader graphics) as standalone executable programs in seven runtimes (Blender Python, CadQuery, Three.js, URDF+Blender, GLSL, moderngl/OpenGL). It provides (1) 3DCodeVerse-2M: 269,597 unique curated programs expanded into 2,028,286 training rows, (2) the 3DCodeVerse Harness: a planner → DAG of coding sub-agents → build/measure/render/VLM-judge → targeted-fix loop that needs no human feedback during a run, and (3) LoRA/DPO fine-tuned Qwen baselines. Same-backbone wrapping in the harness wins 69–89% of human pairwise comparisons on 3D objects. Opus 5.5 inside the harness is preferred 90% of the time over Claude Design (Judge Score 87.7 vs 37.4) (pp. 1, 6, 31).

## Key facts
- **Problem:** 3D coding resources (datasets, benchmarks, agent harnesses) are fragmented by task type (static/articulated/scene/graphics) and runtime. Most do not combine visual feedback with geometric checks (Table 1, p. 2).
- **Task definition:** write a program $f$ that, when executed in environment $e$, yields an artifact $a$ satisfying condition $c$ (text + optional images). Success needs executability *and* 3D quality (p. 3).
- **Dataset 3DCodeVerse-2M** (Appendix B, pp. 22–23):
  - Catalogue: **269,597** unique executable programs in 9 collections, 800.6 MB of code.
  - Benchmark training pairs: **768,596** pairs (891M tokens).
  - Unified text export: **2,028,286** rows in 342 shards. This is the source of the "2M" in the name.
  - Six languages/dialects. Table 1 reports "2.03 M pairs".
  - License: CC-BY-NC-SA-4.0 at the dataset level.
- **Largest sources:** DeepCAD→CadQuery 128,201 (47.55%) and Shadertoy GLSL 119,961 (44.50%) (p. 23).
- **Harness:** an LLM planner, a multi-agent DAG with file-ownership scopes, 16 spatial tools per track exposed over MCP, deterministic gates, a 14-view renderer and a rubric VLM judge with code-computed caps. Up to T=4 refinement rounds within a 60-minute ceiling (pp. 5–6, 15–19).
- **Headline harness results:**
  - **3D objects:** Human Preference 69–89% for the harness over native harnesses. Judge Score improves by +11 to +25 points (p. 6; Table 14, p. 31).
  - **vs Claude Design:** Gemini 3.8 Flash + harness scores 86.6 vs Claude Design 37.4 (+49.2, 59/1/0 W/L/T). It also beats single-pass Opus 5.5 (77.2). Average cost is $3.31 per object, with 93.9% of input tokens served from prompt cache (pp. 27–28).
  - **Other tracks:** Human Preference is 78–88% on articulated objects, scenes and graphics (p. 6).
- **Fine-tuning results** (Table 2, p. 7):
  - Qwen3.5-9B: 3DCodeBench execution rate rises from 0.0% to 84.9%.
  - Qwen3.8-27B: rises from 51.9% to 92.9% after SFT+DPO.
- **Harness vs one-shot:** gains of +15.5 to +52.3 points across 5 backbone configs. Execution reaches 100% under the harness vs 38–92% one-shot (p. 30).
- **Robotics check:** a code-generated articulated asset simulated in MuJoCo keeps door/handle geometry in 12/12 cases, vs 7/36 (19.4%) for UWM video world-model rollouts (pp. 9, 32).
- **Release:** project page https://3dcodeverse.com, GitHub gaoypeng/3dcodeverse, HF dataset ilabai/3dcodeverse. Datasets, harness, models and recipes are promised (pp. 1, 9).

## Problem & motivation
- Code-based 3D generation produces structured, executable content that is editable, reusable, composable and inspectable, unlike typical 2D/pixel generation (p. 2).
- Existing resources cover complementary parts but stay fragmented (p. 2):
  - DeepCAD and BlenderLLM supervise CAD construction and Blender scripting.
  - SceneCraft and VIGA refine outputs using visual feedback.
  - Articraft pairs a specialized SDK with a harness for articulated assets.
- Datasets focus mainly on static or articulated objects. Harnesses differ in whether they support visual assessment, geometry checks and automated corpus construction (Table 1).
- Iterative refinement usually depends on human feedback, which does not scale. The authors want automated feedback that can drive both inference and data curation (p. 5).
- Visual-only judging can reward outputs that look plausible but are geometrically invalid. Spatial checks are needed to block this (p. 2).

## Core contributions
1. **3DCodeVerse-2M**: a large unified corpus of standalone executable 3D programs covering static objects, articulated assets, scenes and graphics in six code types (pp. 2–5, 22–23).
   - Built by collecting open-source data, converting specialized representations into self-contained code, and generating new programs with coding agents.
   - Examples of conversion: DeepCAD sequences become CadQuery programs. Articraft helpers are inlined while its URDF is kept.
   - Each program is packaged with its assets, three caption types, provenance, license and verification records.
2. **3DCodeVerse Harness**: a multi-agent DAG framework for generating and refining 3D programs from text, images or video (pp. 5–6, 15–22).
   - It combines execution feedback, measured spatial feedback and rubric-guided VLM judgment to make localized repair tasks.
   - The judge and the harness are tuned with an alternating "adversarial loop engineering" procedure.
   - It doubles as a data engine: it records successful programs, failures, repairs and preferences for SFT and DPO.
3. **Empirical study and baselines**:
   - Fine-tuned Qwen3.5-9B and Qwen3.8-27B (LoRA SFT plus execution/geometry/termination DPO).
   - Mixture-design findings.
   - Component-level harness ablations with event-level telemetry (pp. 7–8, 23–32).
4. **Applications**: code-defined articulated assets for robotics simulation (MuJoCo), and code renders used as spatial/temporal conditioning for video generation (p. 9, App. D).

## Method

### Formal task (pp. 3–4)
- Execution:
  - $(a, \ell) = E_e(f)$ and $x = \mathbb{I}[a \neq \bot]$ (Eq. 1).
  - $a$ is the artifact (mesh, articulated asset, scene or animation), $\ell$ is the execution feedback, $\bot$ is failure and $x$ marks executability.
- Quality:
  - Measured by $D(a, a^\star)$ when a reference exists.
  - Otherwise measured against $c$ using programmatic measurements and renders $o = R(a)$.
- Agent policy (Eq. 2): $f^{(t)} = \pi\big(c, \{f^{(k)}, \ell^{(k)}, o^{(k)}\}_{k<t}; e\big)$.
  - Single-shot generation is the case $T=0$.
  - The harness implements $E_e$ and $R$. Agents call them as tools, and every final program is evaluated with the same tools.

### Dataset construction (pp. 4–5, 22–23)
- **Sources:**
  - Bioinspired3D (Blender), 3DCodeBench factories (Blender) and Thingiverse (OpenSCAD).
  - Shadertoy (GLSL), CodePen animations (Animation2Code) and multi-file Three.js/React Three Fiber repos.
  - DeepCAD (→ CadQuery), Articraft (→ CadQuery + URDF) and ProcTHOR (scene specs → Blender/Three.js reconstructions).
  - Coding-agent subsets, plus harness-generated programs.
- **Normalization:**
  - A coding agent with skills turns a raw program into a standalone program, $f = N_e(f_{raw})$. It translates specialized APIs, inlines routines and bundles assets.
  - DeepCAD is converted by a deterministic compiler instead.
- **Inspection tools $M_e(a)$:**
  - Part inventories and bounding boxes.
  - Contact and collision checks, including across sampled joint poses.
  - Placement and frame probes for support, invalid renders and temporal defects.
  - Failures return the program to the agent for targeted repair.
- **Captioning:**
  - A VLM captions each program from its code and renders with three conditions: $C=\{c_{inst}, c_{det}, c_{proc}\}$ (instruction, visual description, construction procedure).
  - Record format: $s=(f, e, C, o, m)$, where $m$ stores provenance, license and verification results. Execution, geometric and visual checks are kept separate.
- **DeepCAD → CadQuery** (p. 22):
  - 178,238 raw sequences. 174,981 compile (98.2%) and 174,177 produce watertight solids (97.7%).
  - Dedup removes 25.8% → **128,201** unique programs.
  - Mean voxel IoU vs the originals is 0.985, with 96.9% above 0.90. The resolution is printed as "483" in the extracted text, likely $48^3$.
  - Text2CAD captions are attached to 125,162 programs.
  - Removing 3,230 duplicate geometry groups that straddle DeepCAD's train/test split eliminates cross-split leakage.
- **Shadertoy** (p. 22):
  - 119,961 shaders (98,164 single-pass, 21,585 multi-pass).
  - Multi-pass shaders are flattened into 287,679 pass-level rows.
  - Syntax/uniform repair on 588 shaders raises the headless compile rate from 84.6% to 99.0% (92,534/93,434).
- **Articraft** (p. 23):
  - 9,996 records = 6,882 mesh-based CAD assemblies + 3,114 primitive-based mechanisms.
  - A clean-room reimplementation of the helpers plus a tree-shaking AST inliner produces standalone CadQuery programs (median ≈900 lines).
  - 6,878/6,882 (99.9%) pass verification (Chamfer < 0.02, bbox aspect ratio in [0.9, 1.1]).
  - 6,146 URDF records, 3,032 of them textured.
- **Other collections** (p. 23):
  - Bioinspired3D: 6,343 programs.
  - Thingiverse: 1,193 projects curated from 7,378.
  - 3DCodeBench: 486 generators, held out from training.
  - Agent-written: 949 Blender programs and 1,134 Three.js scenes.
  - Web animations: 1,051 across 21 categories.
  - **Harness bootstrap programs:** 15,704 execution-verified programs carrying quality tiers.

**Table 5 (catalogue, p. 23)**

| Subset | Dialect | Samples | Share | License |
|---|---|---|---|---|
| DeepCAD | CadQuery | 128,201 | 47.55% | MIT |
| Shadertoy | GLSL | 119,961 | 44.50% | per shader (mostly CC BY-NC-SA) |
| Articraft (CadQuery) | CadQuery | 6,882 | 2.55% | CC BY 4.0 |
| Bioinspired3D | Blender Python | 6,343 | 2.35% | MIT |
| Articraft (URDF) | URDF | 6,146 | 2.28% | CC BY 4.0 |
| Thingiverse-OpenSCAD | OpenSCAD | 1,193 | 0.44% | per item |
| 3DCodeBench factories | Blender Python | 486 | 0.18% | BSD-3-Clause |
| Three.js, agent-written | Three.js | 280 | 0.10% | CC BY 4.0 |
| Blender, agent-written | Blender Python | 80 | 0.03% | CC BY 4.0 |
| Three.js repositories | Three.js / R3F | 25 | 0.01% | as detected |
| **Total** | | **269,597** | 100% | dataset: CC-BY-NC-SA-4.0 |

### Harness architecture (pp. 5–6, 15)
- **Tracks and runtimes:** 4 tracks backed by 7 isolated runtimes.
  - Static objects: Blender Python, CadQuery, Three.js.
  - Articulated objects: URDF with Blender-authored links.
  - Scenes: Three.js.
  - Graphics: GLSL, moderngl.
  - Each runtime has a strict file layout, lint rules, a sandboxed build wrapper, canonical exports (GLB/STEP/URDF/frames) and a deterministic render driver.
- **Roles:** three pluggable roles, chosen per run.
  - Planner (chat model).
  - Coding agent: a vendor CLI such as Claude Code, Codex or Gemini CLI, working in an isolated workspace with the MCP tools, or a single-shot API mode.
  - VLM judge.
  - The harness owns boilerplate (cameras, coordinate conversion, URDF composition, shader headers). Every round commits raw source, and meshes/renders are regenerated from it deterministically.
- **Planning** (p. 15):
  - $P = A_{plan}(c; e)$ is a schema-validated plan containing:
    - Static objects: named parts with metric bounding boxes, materials, symmetry and attachment topology.
    - Articulated objects: a kinematic tree with typed joints, axes, limits and mimic couplings $q_j = m_j q_i + b_j$.
    - Scenes: zones, assets and cameras.
    - Graphics: render passes, uniforms and temporal dynamics.
  - An acceptance checklist ties each item to an evidence modality (measure, visual, probe, joint sweep) and a priority (must/should).
  - Requested dimensions are enforced within ±5%.
- **DAG and file ownership** (p. 16):
  - The plan becomes a DAG $G=(V,E)$ of coding and assembly tasks.
  - Each target maps to the files it owns: a part maps to its part file, and the overall assembly maps to the entry file. CadQuery, URDF and graphics programs are owned as a whole.
  - Writes outside a session's scope are reverted between Git commits.
  - Objects with ≥8 top-level parts are built as scoped sessions over attachment subtrees of ≤3 parts each, followed by an assembly session.
  - In refinement, tasks that share files are grouped into file-disjoint sessions.
- **Feedback per round $t$** (pp. 5–6), in priority order:
  1. Execution logs $\ell^{(t)}$.
  2. Measured violations from $M_e$ with numerical fix hints.
  3. VLM judgment $j^{(t)} = A_{judge}(c, P, o^{(t)})$, where $o^{(t)} = (\ell^{(t)}, M_e(a^{(t)}), R_e(a^{(t)}))$.
  - All feedback becomes revision tasks $\Delta^{(t)}$. A fix agent then applies them: $f^{(t+1)} = A_{code}(c, P, f^{(t)}, \Delta^{(t)}; e)$.

### Spatial tools and deterministic gates (pp. 16–17)
- **Verdict vs error:** a tool returns its semantic verdict (PASS/FAIL) separately from its execution status. A detected collision is a valid FAIL observation, not an MCP error. Only tool crashes set the protocol error flag, which prevents agent retry loops.
- **Payload bounds:** text ≤6,000 chars, images ≤1024 px and ≤400 kB, tool timeout 600 s.
- **One check, three uses:** the same check works as an agent tool, an end-of-round gate (its errors cap the score) and a source of revision tasks.
- **Thresholds:**
  - Contact ≤2 mm.
  - Penetration: warning above 2 mm, error above 10 mm with ≥2% of samples inside.
  - Bbox tolerance: max(1 cm, 10% of the planned extent), error beyond 3×.
  - Ground gap: 1 cm.
- **Gate score caps:** floating part 0.60, penetration 0.70, contract violation 0.75.
- **Authoring-frame hints:**
  - Blender, CadQuery and URDF are Z-up with −Y front. Three.js and GL are Y-up with +Z front.
  - Meshes are measured in the Y-up GLB frame, and hints are mapped back via $(x,y,z)\to(x,z,-y)$.
  - Example: a seat floating 12 mm gets $(0,0,-0.012)$ m in Blender and $(0,-0.012,0)$ m in Three.js.

### Automated judgment and scoring (pp. 17–18)
- **What the judge receives:**
  - The request, a plan digest, the checklist, measurements, gate findings and the previous verdict.
  - Up to five labelled 2×2 montages (512 px tiles), up to 2 detail crops, and up to 2 cross-section slices when there is a connectivity error.
  - Tile and montage order is shuffled.
  - It **never sees the code or the generator's reasoning**.
- **Output format:** strict JSON at temperature 0.2, in this order: summary, strengths, issues, defect checklist, acceptance checks, criterion scores (0–1), ≤6 improvement instructions. Observations come before scores.
- **Rubric weights (objects):** intent fidelity 0.22, structural plausibility 0.18, geometry detail 0.16, proportions/scale 0.12, assembly fit 0.12, materials 0.10, craftsmanship 0.10.
- **Score (Eq. 5):** $s^{(t)} = \min\big(u^{(t)}, \max(0, \sum_k w_k \bar{s}_k^{(t)} - \sum_d \lambda_d \hat{d}_d^{(t)})\big)$.
  - $u^{(t)}$ is the tightest cap from defects, gates and unverified must-items. For objects, the checklist cap is $0.6 + 0.4\,v/m$.
  - Example defect penalties: floating −0.10, interpenetration −0.08.
  - Defects are decided by majority vote, and a tied defect counts as absent.
- **Veto:** a VLM-claimed structural defect is dropped when the matching gate ran, passed and recorded no penetration warning ≥8 mm.
- **Pass condition:** score ≥ track threshold (0.72 for objects), every criterion above its floor, and all must-items verified.
- **Pairwise mode:** a winner is declared only if both display orders agree.
- **Judge repeatability:** Gemini 3.1 Pro score SD is 0.030 with shuffled order (0.035 fixed), vs 0.083 for Gemini 3.8 Flash (p. 18).

### Refinement, termination, selection (pp. 18–19)
- **Fixed chain per round:** synthesize → build (≤3 repair sessions on failure) → measure → gates → render → judge → Git commit + journal.
- **Task priority:** gate errors, then unverified must-items, then judge suggestions. At most 6 tasks per round. Only perceptual suggestions are ever truncated.
- **Silhouette task:** added in reference-conditioned runs when outline IoU < 0.60.
- **Stopping rules:** standard profile T=4 rounds and a 60-min ceiling. Early stop when all tasks are resolved, a round makes no code change, or the budget runs out.
- **Best-of-N:** optional. Candidates are ranked lexicographically by build success, quick score and gate errors.
- **Output selection:**
  - Highest composite score wins. Ties go to fewer gate errors, then the earlier round.
  - If the top two are within 0.03, an optional pairwise VLM tie-break promotes the runner-up only when it wins both orders with confidence ≥0.60.
- **Recorded run, "a three-legged wooden stool"** (Three.js, economy profile, p. 19):
  - 7 parts and 11 checklist items.
  - Score 0.41 → 0.844 → 0.933 over three rounds.
  - Round 0 gates found wedge–seat penetrations (≈22 mm), floating legs and a 1,572-triangle mesh below the 2,450 floor.
  - The final mesh has 11,052 triangles.
  - Totals: 21 model calls, 4.0 min, $0.74.
  - The figure says legs floated up to 179 mm, while the text says six disconnected parts floated up to 212 mm. The source is inconsistent.

### Track-specific details (pp. 20–21)
- **Articulated objects:**
  - Built from two sources: Blender meshes per link in world coordinates, and a URDF with link frames at the pivots.
  - Consistency condition: $T_l(0)\,T_{v,l}\,x_{world} = x_{world}$, $T_{v,l} = T_l(0)^{-1}$ (Eq. 6).
  - The build fails if a forward-kinematics bbox at $q=0$ deviates >1 mm or rest-pose penetration exceeds 5 mm.
  - Joint sweep: rest pose, lower/mid/upper limit of each joint, plus 8 seeded multi-joint configurations.
  - Errors: overlap >2 mm in a moved pose. The motion direction is also checked.
  - Score caps: 0.60 for dynamic collision or unattached link, 0.30 for URDF schema error, 0.50 for a missing pose sheet.
  - Example: a laptop hinge collision of 2.5 mm at 1.57 rad capped a visual score of 0.907 to 0.60.
- **Scenes:**
  - Pipeline: assets (≤8) are drafted single-shot and escalated to a full agent session only if repair fails. Then terrain/zones, cross-zone composition, and deterministic assembly.
  - Pre-round staging is limited to 55% of the wall-clock budget.
  - Gates check grounding/collision, console cleanliness, camera exposure/coverage, and motion. Budget: 15,000 draw calls and ≤10 cameras.
- **Graphics:**
  - GLSL (Shadertoy-style) or moderngl programs.
  - Frames rendered at t∈{0, 1, 2.5, 4, 6} s at 1280×720.
  - Frame gate measures luminance, colourfulness, edge density, motion and NaNs.
  - Caps: NaN 0.0, black/blown 0.5, static 0.5, flicker 0.7.
- **Skills (A.9, Table 4):**
  - 17 bundles in the open agent-skill format. Each is ≤350 lines and ≈2,500 tokens.
  - Examples: part-contact, bbox-contract, repeats-and-mirrors, blender-forms, cadquery-forms, threejs-forms, urdf-joints, scene-composition/lighting/motion/atmosphere/water/night/materials, threejs-shader-traps, glsl-craft, opengl-pipeline.
  - A 28-rule routing table picks ≤5 bundles per session. Standing routes match track/language/role. Diagnostic routes fire on gate findings.

### Adversarial loop engineering (development-time, p. 6)
The judge and the harness are refined in alternation.
- **Judge config $\theta_J$:**
  - Re-score a fixed bank $B$ of stored artifacts so that generation variance is excluded.
  - Minimize $L_J(\theta_J) = \mathbb{E}_{(a,o)\sim B}[\mathrm{Var}_r\, s^{(r)}(o;\theta_J) + \lambda\,\rho(j(o;\theta_J), M_e(a))]$ (Eq. 3).
  - $\rho$ counts judge claims contradicted by measurements. The judge must also stay sensitive to quality differences.
- **Harness config $\theta_H$** (prompts, contracts, skills, tools, policy):
  - Maximize $U_H(\theta_H;\theta_J) = \mathbb{E}_c[s(\hat{f}(c;\theta_H);\theta_J)] - \mu L_{fail}(\theta_H)$ (Eq. 4).
  - $L_{fail}$ counts invalid plans, retried tool calls and failed builds.

## Experiments & results

### Harness evaluation setup (pp. 6, 25–26)
- **Benchmarks:** 100 text-to-3D object prompts (Three.js; 21 simple, 17 medium, 62 detailed), plus articulated-object prompts, 50 scene prompts and 50 graphics prompts.
- **Prompt subsets in the appendix:**
  - Gemini 3.8 Flash and Opus 5.5 are run on a "primary 60-prompt benchmark" (52 detailed, 4 medium, 4 simple).
  - Sonnet 5, GPT-6 Luna and GPT-6 Astra are run on a 30-prompt subset.
  - The main text and the appendix differ slightly in which prompt counts underlie Fig. 4.
- **Metrics:**
  - Human Preference (pairwise, ties split).
  - VLM Preference (Gemini 3.1 Pro, both orders must agree).
  - Judge Score (0–100, Gemini 3.1 Pro, 3 samples, failed builds = 0).
  - SigLIP-2 text–image cosine similarity averaged over 4 views (Eq. 8).
- **Evaluator independence:**
  - Clean-room rebuild.
  - Blind prompting with harness plans and checklists stripped.
  - Deterministic caps.
  - Corroboration by humans and SigLIP-2.
- **Rounds:** the primary object benchmark uses single-round harness execution (T=0), which still includes planning, tool use, build repair and verification. Multi-round studies use T=4 (p. 26).
- **Native baselines:**
  - Single-pass runs in each backbone's standard coding-agent backend: Claude Code, Codex, or Gemini CLI/API.
  - Claude Design outputs are scored from its released reference programs.

### Main harness results (Table 14, p. 31; Fig. 4, p. 7)

| Backbone | Harness | Human Pref. | VLM Pref. | SigLIP-2 | Judge Score |
|---|---|---|---|---|---|
| Gemini 3.8 Flash | Gemini CLI | 13% | 15% | 0.1356 | 61.3 |
| Gemini 3.8 Flash | 3DCodeVerse | 87% | 85% | 0.1468 | 86.6 |
| Claude Opus 5.5 | Claude Code | 21% | 19% | 0.1437 | 77.2 |
| Claude Opus 5.5 | 3DCodeVerse | 79% | 81% | 0.1490 | 88.5 |
| GPT-6 Astra | Codex | 31% | 28% | 0.1456 | 76.4 |
| GPT-6 Astra | 3DCodeVerse | 69% | 72% | 0.1488 | 87.7 |
| GPT-6 Luna | Codex | 11% | 16% | 0.1293 | 64.4 |
| GPT-6 Luna | 3DCodeVerse | 89% | 84% | 0.1341 | 85.9 |
| Claude Opus 5.5 | Claude Design | 10% | 14% | 0.1438 | 37.4 |
| Claude Opus 5.5 | 3DCodeVerse | 90% | 86% | 0.1493 | 87.7 |

Gemini 3.8 Flash + 3DCodeVerse vs Claude Design: Human Pref. 91% vs 9% (p. 31).

**Other tracks, Fig. 4 (native → harness Judge Score; harness human preference) (p. 7):**

| Track | Gemini 3.8 Flash | Claude Opus 5.5 | GPT-6 Astra | GPT-6 Luna |
|---|---|---|---|---|
| Articulated | 52→78; 86% | 68→84; 81% | 64→82; 78% | 50→75; 88% |
| Scenes | 22→41; 88% | 42→58; 83% | 55→60; 80% | 25→40; 87% |
| Graphics | 42→70; 85% | 60→72; 82% | 43→73; 86% | 44→51; 83% |

**Paired object comparisons, 60 prompts (Table 7, p. 27):**
- Flash+harness vs Flash baseline: +25.3 [19.0, 31.6], 56/4/0.
- Flash+harness vs Claude Design: +49.2, 59/1/0.
- Opus baseline vs Claude Design: +39.9.
- Uncapped, scale-free visual score $S_{vis}$ (Eq. 7): Flash+harness 88.1 vs Claude Design 62.4 (+25.6, 58/2/0). This shows the gap is not an artifact of the score caps.

**Cross-track paired gains, $\Delta S_{all}$ (Table 9, p. 27):**

| Track | Backbone | ΔS_all | W/L/T |
|---|---|---|---|
| Graphics | Gemini 3.8 Flash | +27.2 | 10/1/0 |
| Graphics | GPT-6 Astra | +30.4 | 10/1/0 |
| Graphics | GPT-6 Luna | +6.8 | 8/3/0 |
| Graphics | Claude Sonnet 5 | −5.4 | 6/5/0 |
| Scenes | Gemini 3.8 Flash | +19.4 | 9/1/0 |
| Scenes | GPT-6 Luna | +14.6 | 7/0/0 |
| Scenes | Claude Sonnet 5 | +0.1 | 3/6/1 |

Sonnet 5 at T=0 is the one case where the harness does not help. The authors attribute this to strict gate caps on outlier frames.

**Cost and reliability (Table 8, p. 27):**

| System | Exec % | Input (k tok) | Cached (k) | Output (k) | Est. USD |
|---|---|---|---|---|---|
| Flash baseline | 93.3 | 0.3 | 0.0 | 9.4 | 0.035 |
| Opus baseline | 100.0 | 3.0 | 0.5 | 28.5 | 0.353 |
| Flash + 3DCodeVerse | 100.0 | 20,816.0 | 19,551.8 | 234.9 | 3.312 |

**Harness vs one-shot on hard prompts (Tables 15–16, p. 31):**
- Paired deltas: GPT-6 Luna +29.1 (10/0/0), GPT-6 Terra +19.1, GPT-6 Sol +15.5, Gemini 3.8 Flash +40.1 (hard) and +52.3 (mixed).
- Mean score (harness vs 1-shot):
  - Sol: 0.758 vs 0.603 ($6.72 vs $0.29 per run).
  - Terra: 0.646 vs 0.441.
  - Luna: 0.601 vs 0.289.
  - Flash: 0.625 vs 0.146, with 1-shot execution only 38–57%.
- Tier bridging: Flash+harness matches GPT-6 Sol one-shot (−0.2 pts, 5/3/0).
- Multi-round gains:
  - Articulated: Round 0 0.605 → final 0.789. On the hardest mechanisms the gain is +0.284, and 58% reach a full pass.
  - GLSL: 0.712 → 0.748 (p. 30).
- **Run-to-run variance** (p. 28):
  - Paired A/A runs (n=6): σΔ = 0.202.
  - The same prompt can produce a 1-part mesh (4,796 triangles, $0.33, score 0.906) or a 10-part assembly (61,340 triangles, $1.61, score 0.700). This variance motivates best-of-N and multi-round refinement.

**Component ablations (Table 17, p. 32):**

| Mechanism | Metric | Without → With |
|---|---|---|
| Context-reset plan resampling | Invalid plans (560 calls) | 4.7% → 0.7% (p=0.0067) |
| Dangling-link reset trigger | Dangling refs (416 calls) | 2.1% → 0.0% (p=0.038) |
| Explicit coupling field in schema | Valid URDF mimic (10 tasks) | 3/10 → 10/10 |
| Verdict/transport split | Redundant retries (3,677 calls) | 26.6% → 1.3% |
| + bounded payloads | Uncached tokens/request | 38,521 → 13,480 (−65%) |
| + bounded payloads | Median cost/round | $1.572 → $0.950 (−40%) |
| Scoped session horizon | Session tokens/cost | −68% / −55% |

Per-turn input grows linearly with session depth, input(t) ≈ 12,364 + 1,822·t, so cumulative session tokens scale as ~n^1.60. This is why the harness keeps sessions short and file-scoped (p. 32).

### Fine-tuning open models (pp. 7–8, 23–30)
- **Setup:**
  - LoRA in LLaMA-Factory on 4×H100. SFT LoRA rank 64, α=128, lr 1e-4.
  - DPO from the merged SFT checkpoint: rank 16, β=0.1, lr 5e-6, 2 epochs.
  - Context length: 8,192 (9B) and 4,096 (27B).
- **Evaluation:**
  - 805 tasks across six suites. Decoding at T=0.7 with one seed. Each output runs in a pinned runtime with a 300 s timeout.
  - Fidelity metrics: F@0.05 over 10k surface points (best of 4 yaw rotations), and DINOv2-L similarity of 4-view clay renders.
- **Contamination control:** 3DCodeBench factories and their 3,904 seeded instances are held out from training.

**Table 2: execution rate (%) (p. 7):**

| Model | 3DCodeBench (212) | Blender (103) | CadQuery (200) | OpenSCAD (50) | GLSL (200) | Three.js (40) |
|---|---|---|---|---|---|---|
| Qwen3.5-9B | 0.0 | 1.9 | 10.5 | 50.0 | 33.0 | 72.5 |
| + SFT (270K) | 84.9 | 90.3 | 98.5 | 86.0 | 56.0 | 74.5 |
| Qwen3.8-27B | 51.9 | 74.8 | 65.5 | 80.0 | 57.0 | 72.5 |
| + SFT + DPO (104K) | 92.9 | 93.2 | 98.5 | 90.0 | 71.5 | 92.5 |

**Table 3: fidelity (p. 8):**

| Model | 3DCodeBench F@0.05 | 3DCodeBench DINO | Blender F@0.05 | CadQuery F@0.05 | OpenSCAD F@0.05 |
|---|---|---|---|---|---|
| Qwen3.5-9B | .000 | .000 | .008 | .030 | .261 |
| + SFT | .317 | .266 | .693 | .308 | .329 |
| Qwen3.8-27B | .214 | .211 | .439 | .159 | .415 |
| + SFT + DPO | .374 | .298 | .798 | .234 | .416 |

- **Why zero-shot 9B fails:** 165/212 scripts fail on scene-clearing operators that were deprecated in Blender 5. Patching that one call only raises execution to 4/212 because of wider Blender 5.0 API drift (p. 28).
- **DPO variants (Tables 12–13, pp. 29–30):**
  - *Execution DPO* (2 rounds, 9B 5.2K checkpoint): greedy 3DCodeBench execution 75.0 → 96.2%; pass@4 91.0 → 99.1%.
  - *Geometry DPO* (pairs with ΔF ≥ 0.15): conditional F@0.05 0.387 → 0.403.
  - *Termination DPO:* pairs non-terminating outputs with the shortest valid completion.
    - Mean OpenSCAD output length drops 30,163 → 2,884 tokens.
    - Greedy execution: OpenSCAD 8.0 → 86.0%, GLSL 59.0 → 89.5%.
- **Mixture findings** (p. 30):
  - Joint multi-dialect training lifts CadQuery execution to 98.0%, vs 73.0% for single-dialect training.
  - Raising the Blender share from 15% to 34% lifts Blender F@0.05 from 0.705 to 0.816.
  - Training 9B alone on 280 long Three.js programs causes non-termination. The 27B with a balanced mix reaches 92.5% execution.
  - Harness bootstrap programs measurably improve target-dialect executability.
- **27B data-scale runs** (p. 24): terminal training losses are 0.274 (all 1.99M rows), 0.314 (1.16M) and 0.292 (0.29M, one caption per program).

### Applications (p. 9; App. D, pp. 32–34)
- **Robotics:**
  - An articulated microwave asset (generated by GPT-6 Astra, verified by harness gates) was simulated in MuJoCo.
  - Design: 12 cases = 2 assets × 2 contact states × 3 control sequences (push/hold/retreat). Each case used 16 commands at 20 Hz.
  - Code renders kept door/handle geometry in 12/12 cases, both directly and after passing through UWM's frozen VAE.
  - UWM rollouts kept it in 7/36 (3 seeds per case). The authors attribute UWM's failures to its latent dynamics, not its VAE.
- **Video generation:** scenes rendered from code serve as reference videos for Gemini Omni Flash 1.1 and Seedance 2.5. They control layout, object motion and camera trajectories, while the video model adds visual appearance. This part is qualitative only.

## Limitations & future work
- The paper has no dedicated limitations section. The points below are inferred or stated in passing.
- **Run-to-run variance is high:** A/A σΔ = 0.202. Small infrastructure gains therefore cannot be resolved on 30–60 prompts and are evaluated through telemetry instead (p. 28).
- **The harness does not help every backbone:** Claude Sonnet 5 at T=0 lost on graphics (−5.4) and was flat on scenes (+0.1) (p. 27).
- **Large inference cost:**
  - Flash+harness uses ~20.8M input tokens and $3.31 per object, vs $0.035 one-shot. Caching mitigates this.
  - GPT-6 Sol with the harness costs $6.72 per run.
- **Articulation checks are limited:** the rest-pose consistency check "does not establish that the mechanism is right" (p. 20). Correct mechanism semantics still depend on the judge and the plan.
- **Fine-tuned open models lag far behind the harness:** fidelity stays modest (27B F@0.05 = 0.374 on 3DCodeBench). GLSL execution is only 71.5% for 27B.
- **Dataset skew and licensing:** nearly 92% of the catalogue is CadQuery-from-DeepCAD or Shadertoy GLSL. Scenes and articulated content are small. The license is non-commercial (CC-BY-NC-SA-4.0), and per-item origin terms may be stricter.
- **Evaluation relies on VLMs:** Gemini 3.1 Pro is the evaluator, and it is the same model family as the in-loop judge for the Flash runs. Human preference is used to corroborate it.
- **Applications are preliminary:** the robotics evaluation covers 12 cases, and the video study is qualitative.
- **Future work:** release of the datasets, harness, models and training recipes (p. 9).

## Key terms (glossary)
| Term | Definition |
|---|---|
| 3D coding | Writing a standalone program $f$ that, when executed in runtime $e$, constructs 3D content satisfying condition $c$ (p. 3). |
| 3DCodeVerse-2M | The dataset. 269,597 curated programs expanded into 2,028,286 export rows across caption views and shader passes. |
| 3DCodeVerse Harness | Multi-agent DAG system: plan → code → build → measure → render → judge → fix, with no human feedback during a run. |
| Track | One of four content types: static objects, articulated objects, scenes, graphics. |
| Runtime / dialect | One of the 7 execution environments: Blender Python, CadQuery, Three.js (×2), URDF+Blender, GLSL, moderngl. |
| Planner | LLM that emits a schema-validated structural plan $P$ with metric bounding boxes and an acceptance checklist. |
| Acceptance checklist | Plan items with an evidence modality (measure/visual/probe/sweep) and priority (must/should). Unverified must-items cap the score. |
| File ownership / file-disjoint sessions | Each plan target maps to the source files it owns. Tasks that share files are grouped so parallel sessions never edit the same file. |
| Deterministic gate | Programmatic check run after the build (connectivity, contract, joint sweep, frame stats). Errors cap the score and become top-priority fix tasks. |
| Veto | A VLM defect claim is discarded when the corresponding gate ran and passed. |
| Score cap $u^{(t)}$ | The tightest upper bound from gate errors, defects or unverified must-items (Eq. 5). |
| Authoring frame | The native coordinate convention of a runtime (Z-up vs Y-up). Fix hints are translated into it. |
| Joint sweep | Posing an articulated asset at its limits and at random joint combinations to detect collisions and detachment. |
| Mimic coupling | URDF constraint $q_j = m_j q_i + b_j$ linking dependent joints. |
| Adversarial loop engineering | Alternately tuning the judge (on a fixed artifact bank, Eq. 3) and the generation workflow (Eq. 4) during development. |
| $S_{all}$ / $S_{vis}$ | Composite Judge Score with penalties and caps / uncapped visual score that excludes the scale criterion (Eq. 7). |
| Skills | 17 instruction + code-reference bundles routed into agent sessions by a 28-rule table. |
| Bootstrap programs | 15,704 execution-verified programs generated by the harness and reused as training data. |
| Execution / geometry / termination DPO | Preference pairs built from running vs failing code, high vs low F@0.05, and non-terminating vs shortest valid output. |
| UWM | Unified World Models, a video world-action model used as the baseline in the robotics test. |

## Relations to other work
- **CAD-sequence datasets** (DeepCAD, Fusion 360 Gallery, Text2CAD): these supply construction sequences. 3DCodeVerse compiles DeepCAD into executable CadQuery and reuses Text2CAD captions.
- **Code datasets:**
  - BlendNet, CAD-Recode, CAD-Coder and MeshCoder each cover one language and static objects only.
  - Shaders21k and VLMaterial cover graphics/materials only.
  - 3DCodeVerse spans static, articulated, scene and graphics content in 6 code types (Table 1).
- **Procedural generators** (Infinigen and extensions): the source of the 3DCodeBench Blender factories, which are held out for evaluation.
- **Benchmarks:**
  - BlenderGym, 3DCodeBench (same first author; the main benchmark here), WorldCoder-Bench, SceneActBench, 3DHarnessBench, 4DCodeBench.
  - 3DCodeVerse is mainly a training and harness resource, not a benchmark.
- **Agentic 3D systems:**
  - 3D-GPT, SceneCraft and LL3M: language-driven planning and code generation.
  - BlenderAlchemy, CADCodeVerify and VIGA: visual refinement loops.
  - Articraft: a specialized SDK with structured validation for articulated assets.
  - Bioinspired123D: a graph-based workflow.
  - LAM: articulated modeling, also by the same authors.
  - 3DCodeVerse differs in four ways:
    - It is runtime-agnostic across 7 runtimes.
    - It combines visual feedback with geometry checks, where most prior systems lack one of the two (Table 1).
    - It uses DAG multi-agent decomposition with file ownership.
    - It doubles as a data engine for SFT/DPO.
- **Commercial baseline:** Claude Design (3D Object mode). The harness beats it by a wide margin on rubric and human preference with the same backbone (Opus 5.5) or a cheaper one (Gemini 3.8 Flash).

## Practical takeaways for builders
- **Represent assets as code, not meshes.** Code in Blender Python, Three.js or CadQuery is parametric, diffable, version-controlled and re-renderable. That makes LLM edits ("make the legs splay more") local and safe.
- **Plan before coding, in metric units.** Have the LLM write a structured plan before any code:
  - Named parts, bounding boxes in meters, attachment topology, materials.
  - An acceptance checklist tagged must/should and measure/visual.
  - This plan drives both code generation and verification.
- **Split work by file ownership.**
  - Give each part its own module and keep an entry file for assembly.
  - Run parallel agents only on file-disjoint task groups, and revert out-of-scope writes.
  - Keep sessions short. Per-turn tokens grow linearly with depth, so halving session depth cut cost by about 55%.
- **Build cheap deterministic gates before VLM judging:**
  - Connectivity/floating parts (contact ≤2 mm) and interpenetration (>10 mm with ≥2% of samples inside = error).
  - Bbox contract against the plan (tolerance max(1 cm, 10%)) and ground gap.
  - Triangle budget. For shaders: NaN, black or blown-out frames, static output, flicker.
  - Return numeric fix hints in the agent's own coordinate frame (e.g. "translate LegRearLeft by (+0.1788, 0, 0) m").
- **Let measurements overrule the VLM.**
  - Cap the score when a gate fails, and veto VLM defect claims that a passing gate contradicts.
  - Make the judge state observations before scores, in JSON at low temperature.
  - Don't show the judge the code or the generator's reasoning.
  - Shuffle the order of views.
- **Return tool failures as data, not errors.** A FAIL verdict must not be reported as a tool/transport error. Doing so cut redundant agent retries by ~20× and per-round cost by 40%.
- **Prioritize repair tasks:** gate errors first, then unmet must-items, then aesthetic suggestions, with at most 6 per round. Keep every round in Git and ship the best-scoring round, not the last one.
- **Use a cheap model with a strong harness.** Gemini 3.8 Flash in the loop (~$3.31 per object, mostly cached tokens) beat single-pass Opus 5.5 and Claude Design. Keep tool schemas and workspace prefixes stable so prompt caching works.
- **Articulated props** (doors, chests, levers):
  - Author meshes per link at rest pose, and generate the URDF or joint data separately.
  - Check forward-kinematics alignment at q=0.
  - Sweep joint limits plus random combinations to catch collisions that are invisible at rest.
  - Add an explicit "coupling" field to the planner schema for linked joints (3/10 → 10/10 valid mimic joints).
- **Scenes:** draft each asset single-shot and escalate to a full agent only when automated checks fail. Then compose zones and let the harness, not the LLM, assemble the scene graph and cameras. Enforce draw-call and triangle budgets as gates (15,000 draw calls).
- **Data flywheel:** log every passing program, failed attempt and repair from the harness. These become SFT data and DPO pairs:
  - Executes vs fails.
  - High vs low geometric fidelity.
  - Terminates vs loops.
  - Small open models fine-tuned this way go from 0% to ~85–93% executable code.
- **Pin the runtime version.** Blender API drift (deprecated scene-clearing operators in Blender 5) broke 165/212 zero-shot scripts.
- **Video and cinematics:** render a code-built blockout scene with scripted camera and motion, then use it as a reference video for a video model. You keep layout and camera control while the model supplies the look.

## Notable quotes
- "Unlike conventional code generation, success requires not only executability (x = 1) but also high-quality 3D content." (p. 3)
- "Complementary spatial checks detect structural inconsistencies and prevent visually plausible but geometrically invalid solutions from receiving high scores." (p. 2)
- "The judge is required to report observations before scores and does not receive the generator's reasoning." (p. 6)
- "the check establishes that geometry and kinematics agree; it does not establish that the mechanism is right" (p. 20)
- "closed-loop spatial verification both elevates lightweight models to frontier one-shot quality and unlocks substantially higher ceilings on flagship models." (p. 30)

## Source map
| Section | PDF pages |
|---|---|
| Title, abstract, Fig. 1 | 1 |
| Table 1 (comparison), 1 Introduction | 2–3 |
| 2 Related Work | 3 |
| 3 3DCodeVerse-2M (task definition, sources, curation, captions) | 3–5 |
| 4 3DCodeVerse Harness (DAG, feedback, adversarial loop, Eqs. 3–4) | 5–6 |
| 5.1 Harness results (Fig. 4) | 6–7 |
| 5.2 Fine-tuning (Tables 2–3) | 7–8 |
| 5.3 Qualitative analysis (Fig. 5) | 8 |
| 6 Applications (robotics, video) | 9 |
| 7 Conclusion | 9 |
| References | 10–13 |
| Appendix TOC | 14 |
| A.1–A.2 Components, planning, job graph | 15–16 |
| A.3 Spatial tools and gates | 16–17 |
| A.4 Automated judgment (Eq. 5) | 17–18 |
| A.5–A.6 Refinement, selection, recorded stool run | 18–19 |
| A.7 Articulated objects (Eq. 6) | 20 |
| A.8 Scenes and graphics | 20–21 |
| A.9 Skills (Table 4) | 21–22 |
| B Dataset details (Table 5) | 22–23 |
| C.1 Training details (Table 6) | 23–24 |
| C.2 27B training curves | 24–25 |
| C.3 Evaluation protocol (Eqs. 7–8) | 25–26 |
| Tables 7–10 (paired scores, cost, cross-track, variance) | 27–28 |
| C.4 Additional open-model results (Tables 11–13) | 28–30 |
| C.5 Additional harness results (Tables 14–17) | 30–32 |
| D Articulation vs UWM (Table 18, Figs. 15–16) | 32–34 |
