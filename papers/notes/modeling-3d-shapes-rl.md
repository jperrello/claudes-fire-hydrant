---
slug: modeling-3d-shapes-rl
title: "Modeling 3D Shapes by Reinforcement Learning"
authors: Cheng Lin (The University of Hong Kong; Technical University of Munich), Tingxiang Fan (HKU), Wenping Wang (HKU), Matthias Nießner (TUM)
venue_year: arXiv preprint (arXiv:2003.12397v3, cs.CV), 17 Sep 2020; Springer LNCS layout (published at ECCV 2020, which this PDF does not state)
pages: 20
tags: [3d-modeling, reinforcement-learning, imitation-learning, dagger, double-dqn, primitives, cuboid-abstraction, edge-loops, mesh-editing, iou-reward, parsimony, heuristic-expert, shapenet]
one_line: Two RL agents model a 3D shape the way an artist does in Maya, first by dragging corners of and deleting 27 box primitives to fit a depth-map reference (reward = gain in global IoU + per-primitive IoU + a parsimony bonus), then by dragging whole edge loops of the boxes to add detail, trained by imitating a greedy "virtual expert" with DAgger and double replay buffers and then by self-exploration with Double DQN.
---

# Modeling 3D Shapes by Reinforcement Learning

> **TL;DR:** Artists model coarse → fine: block out a shape with primitives, then edit the mesh using edge loops. The paper turns both steps into RL environments. **Prim-Agent** starts from a 3×3×3 grid of 27 cuboids and, step by step, drags a corner of one cuboid or deletes it (756 actions, 300 steps); its reward is the increase in global IoU of all boxes vs the target, plus α₁ = 0.1 × the increase in mean per-box IoU, plus α₂ = 0.01 × the increase in deleted boxes. **Mesh-Agent** puts n = 10 edge loops on the surviving boxes (more loops on bigger boxes) and drags loop corners (360 actions, 100 steps), rewarded by IoU gain. Off-the-shelf RL fails on this action space, so a greedy **virtual expert** (visit each box / loop in turn, try every action, keep the best; deletions only allowed in the second half) generates demonstrations; agents learn them by DAgger with a short-term and a long-term replay buffer, then improve by self-exploration while still sampling expert memory. On ShapeNet airplanes, guitars and cars (depth-map references) this beats DDQN, DAgger and DQfD, and beats the virtual expert itself (Tables 1–2, pp. 5–13).

## Key facts
- **Two-step pipeline** (Fig. 2, p. 4): Prim-Agent (primitive abstraction) → edge-loop assignment → Mesh-Agent (edge-loop editing). Both condition on a 128×128 depth map (RGB also tested) (pp. 4, 10, 14).
- **Prim-Agent state** (p. 5): reference, the $m^3$ cuboids ($m = 3$, so 27) as six-tuples of two diagonal corners $V = (x, y, z)$, $V' = (x', y', z')$, and a one-hot step counter.
- **Prim-Agent actions** (p. 5): drag $V$, drag $V'$, or delete; 3 axes; range parameters −2, −1, 1, 2. 27 × (2 × 3 + 1) × 4 = **756** actions (supp. Fig. 1, p. 17).
- **Reward (Eqs. 1–2, pp. 5–6):** $I_1 = \mathrm{IoU}(\cup_i P_i, O)$, $I_2 = \frac{1}{K}\sum_{P_i\in\mathcal{P}} \mathrm{IoU}(P_i, O)$, and $R_k = (I_1^k - I_1^{k-1}) + \alpha_1(I_2^k - I_2^{k-1}) + \alpha_2(N^k - N^{k-1})$, with $K$ live primitives and $N$ the number deleted. $R_k = -1$ if every primitive is deleted. $\alpha_1 = 0.1$, $\alpha_2 = 0.01$ (p. 10).
- **Mesh-Agent** (pp. 6–7): $n = 10$ edge loops, each a rectangle with two diagonal corners; actions drag either corner along 3 axes by −3…3 (no 0): 10 × 2 × 3 × 6 = **360** actions; reward = IoU increment.
- **Virtual expert** (p. 7; Algorithm 2, p. 20): greedy coordinate search. Visit each primitive (or loop), test all its actions, execute the best; for primitives, no deletions in the first half of the steps, deletions allowed in the second half.
- **Training** (pp. 8–10): Double DQN; IL phase = DAgger relabelled by the virtual expert, double replay buffers (short-term = current iteration, long-term = everything), loss TD + λ·margin loss (λ = 1, margin 0.8); RL phase = TD loss only, sampling equally from self-exploration and long-term expert buffers.
- **Ablation of reward terms** (Fig. 8b, p. 12): full reward gives IoU 0.333 with **2.06** primitives; without local IoU 0.351 / 5.85 primitives; without parsimony 0.373 / 6.62; without the global IoU term 0.014 / 1.21.
- **Main results** (Table 2, p. 13): IoU after Mesh-Agent with the full method 0.313 (airplane), 0.512 (guitar), 0.614 (car), vs 0.069 / 0.069 / 0.384 for plain DDQN.
- **Limitation** (p. 14): thin structures and fine details are dropped (chair and table failure cases) because "the reward is too small when exploring the thin parts" and parsimony wins.

## Problem & motivation
- Teaching machines to *model* like artists (not to regress points) is under-explored; the goal is understanding artist behaviour and building modeling assistants (p. 1).
- Artists work in two steps: perceive part structure and approximate it with primitives; then edit the primitives' meshes for detail. This keeps "high-level regularity" (p. 1).
- Two difficulties (p. 2):
  - *Environment design:* predicting primitives directly gives sparse rewards; editing single vertices destroys mesh regularity.
  - *Learning:* the action space is huge and sequences long; off-the-shelf RL does not learn good policies, and human demonstrations are expensive and do not cover enough situations.

## Core contributions
1. The first attempt to teach agents to model real 3D shapes like humans with deep RL (p. 3).
2. A two-step RL formulation: step-wise primitive tweaking (Prim-Agent) and edge-loop editing (Mesh-Agent), producing "regular and structure-aware mesh models" (pp. 2–3).
3. A training algorithm that combines a heuristic policy (virtual expert), interactive imitation learning (DAgger with double replay buffers) and RL, beating related algorithms on this task (p. 3).

## Method

### Prim-Agent: primitive-based shape abstraction (Sec. 3.1, pp. 5–6)
- **Decompose the task into small steps:** rather than predicting primitives, the agent "constantly tweaks" a fixed starting set based on feedback (p. 5).
- **Initial state:** 27 cubes uniformly distributed in the canonical frame (3 per axis) (p. 5).
- **Reward rationale:** $I_1$ (global IoU) pushes coverage; $I_2$ (local, per-primitive IoU) makes each primitive "cover more valid parts of the target shape"; the parsimony term rewards deletions. Together they favour "higher volume coverage using larger and fewer primitives" (p. 6).
- **Why local IoU is needed** (supp. 2.2, p. 19): it makes primitives overlap first, so deleting an overlapped primitive later earns the parsimony reward without losing much accuracy. Without it, simplicity and accuracy conflict and the agent can't balance them.
- **Primitive merging** (p. 10; supp. 4, p. 20): small or redundant primitives remaining after the agent are merged. Build a graph whose nodes are primitives; connect $P_i$, $P_j$ if $\mathrm{IoU}(P_i \cup P_j, P_{ij}) \ge \tau$, where $P_{ij}$ is their joint bounding box ($\min$ of the min-corners, $\max$ of the max-corners); merge each connected component into one box. Two passes, $\tau = 0.85$ then $0.90$.

### Mesh-Agent: editing by edge loops (Sec. 3.2, pp. 6–7)
- **Edge loop:** "a series of connected edges on the surface of an object that runs completely around the object and ends up at the starting point"; editing loops moves groups of vertices as one unit, which "preserves the mesh regularity and improves the efficiency" (p. 6).
- **Loop assignment** (p. 6; supp. Eq. 1, p. 20): loops go on each cuboid's longest axis, planes perpendicular to it, uniformly spaced. Count per cuboid $E(P_k) = \max\{\lceil N \cdot V(P_k)/\sum_i V(P_i) + 0.5\rceil, 2\}$ (printed with a ceiling *and* +0.5; proportional to volume, at least the two boundary loops); the last primitive takes all remaining loops. Example: n = 10 loops over 3 primitives (Fig. 4a).
- **State:** reference, the loops' corner coordinates (plus the axis index, 4 values per loop point: supp. Fig. 2, p. 18), step one-hot. Loops are sorted into a canonical order so action indices map consistently (p. 10).

### Virtual expert (Sec. 3.3, p. 7; Algorithm 2, p. 20)
- Not meant to be optimal: it gives agents a better start, and RL then surpasses it (p. 7).
- Primitives: repeat until $N_{max}$ steps: for each primitive in turn, if step ≤ 0.5·$N_{max}$ choose the corner-drag with the highest reward, else the best corner-drag *or* delete; execute it, update the state.
- Edge loops: one stage only; for each loop in turn, execute its best action.

### Training algorithm (Sec. 3.4, pp. 7–9; Fig. 5)
- **Why off-the-shelf fails:** robotics tasks have action spaces "usually less than 20"; here "over 1000 actions in a long sequence", and the demonstrations are "imperfect and monotonous", so training must use the expert fully yet escape its local optima (p. 7).
- **Basic network:** Double DQN; TD loss (Eq. 3) $L_{TD}(\theta) = (R + \gamma Q(s_{k+1}, a^{max}_{k+1}; \theta') - Q(s_k, a_k; \theta))^2$ with $a^{max}_{k+1} = \arg\max_a Q(s_{k+1}, a; \theta)$ (p. 8).
- **Phase 1, imitation by DAgger with the virtual expert** (pp. 8–9, Algorithm 1): the expert is always available at no cost, which removes DAgger's usual drawback. Buffers: $D^{demo}_{short}$ (current iteration only, emptied after each iteration) and $D^{demo}_{long}$ (all). At iteration $k$: train $\pi_k$ sampling equally from both; roll out $\pi_k$ to collect states; relabel them with the expert's actions; aggregate. Loss (Eq. 5) $L = L_{TD} + \lambda L_S$ with the large-margin loss (Eq. 4) $L_S = \max_{a\in A}[Q(s,a) + l(s, a_E, a)] - Q(s, a_E)$, which forces the expert's action to score at least a margin above others.
- **Why two buffers** (supp. 2.3, p. 19): with one buffer, new demonstrations are diluted by old, already-learned ones.
- **Phase 2, RL by self-exploration** (p. 9): a separate buffer $D_{self}$ holds only self-generated data; each mini-batch samples equally from $D_{self}$ and $D^{demo}_{long}$; update with TD loss only, so agents "retain a part of the memory from the 'expert' but also gain new experiences".

### Search-space reduction (supp. 2.1, pp. 18–19)
- 1,116 actions (756 + 360) unrolled 400 steps = $1116^{400}$ solutions. Splitting into two agents gives $756^{300}$ and $360^{100}$.
- Agents sometimes got stuck repeating actions, so at step $k$ only actions on primitive (or loop) $i = k \bmod m$ are allowed (round-robin), which narrows each step's choices and prevents loops (pp. 10, 19).

### Implementation (pp. 9–10; supp. pp. 17–18)
- Encoder: three streams (3 conv layers on the depth map → 256; 2 FC layers on primitive parameters 162 = 27×6 → 256; 1 FC on the step one-hot → 256), concatenated (768) → FC 768 → FC 1024 → Q-values (756 or 360). Mesh-Agent input: 80 = 10 loops × 2 corners × 4 values; step one-hot of 100.
- Prim-Agent unrolled 300 steps, Mesh-Agent 100; "more steps do not result in further improvement".
- Buffers: $D^{demo}_{long}$ 200,000, $D_{self}$ 100,000 (overwrite when full). Batch 64, learning rate 8e-5. DAgger: 4 iterations per shape, 4,000 mini-batches per iteration. RL: ε = 0.02 (ε-greedy), target update τ = 4,000, γ = 0.9.

## Experiments & results

### Setup (p. 10)
- ShapeNet airplane, guitar and car, 600 shapes each, trained per category. 128×128 depth map per shape as reference.
- Demonstrations generated for 10% of shapes per category. Test: 100 shapes per category, 50 without demonstrations and 50 unseen.
- Qualitative results in Figs. 6–7 (p. 11): Fig. 7 shows Prim-Agent at steps 5…300 and Mesh-Agent at steps 10…100.

### Reward ablation (Fig. 8b, p. 12)

| Config | IoU | Primitives |
|---|---|---|
| w/o (global) IoU | 0.014 | 1.21 |
| w/o local IoU | 0.351 | 5.85 |
| w/o parsimony | 0.373 | 6.62 |
| full terms | 0.333 | 2.06 |

The full reward trades a little IoU for about a third of the primitives: "accurate but structurally simple representations that are more in line with human intuition" (p. 11).

### Environment ablations (Fig. 9, p. 12)
- **Step-wise tweaking vs direct prediction:** the agent "is unable to learn reasonable policies by directly predicting the primitives" because effective attempts are too sparse; small steps give gradual feedback (p. 12).
- **Edge loops vs per-vertex editing:** per-vertex editing doubles the action space and makes operations uncorrelated; edge loops give lower modelling error and better mesh quality (p. 12). Curves only, no table.

### Table 1: average accumulated reward (p. 13)

| Algorithm | Prim Airplane | Prim Guitar | Prim Car | Mesh Airplane | Mesh Guitar | Mesh Car |
|---|---|---|---|---|---|---|
| DDQN (only RL) | 0.377 | 0.214 | 0.703 | −0.013 | −0.025 | 0.002 |
| DAgger (only interactive IL) | 0.574 | 0.802 | 0.755 | 0.046 | 0.089 | 0.059 |
| DQfD (non-interactive IL + RL) | 0.685 | 0.723 | 0.789 | 0.019 | 0.042 | 0.055 |
| DAgger* (double replay buffers) | 0.725 | 0.954 | 0.897 | 0.048 | 0.105 | 0.065 |
| **Ours (interactive IL + RL)** | **0.764** | **0.987** | **0.956** | **0.134** | **0.204** | **0.134** |

### Table 2: reconstruction quality, IoU ↑ / Chamfer distance ↓ (p. 13)

| Algorithm | Prim Airplane | Prim Guitar | Prim Car | Mesh Airplane | Mesh Guitar | Mesh Car |
|---|---|---|---|---|---|---|
| DDQN | 0.082 / 0.1165 | 0.094 / 0.1010 | 0.382 / 0.0812 | 0.069 / 0.1177 | 0.069 / 0.1092 | 0.384 / 0.0864 |
| DAgger | 0.133 / 0.1068 | 0.202 / 0.0890 | 0.406 / 0.0761 | 0.179 / 0.0926 | 0.291 / 0.0804 | 0.466 / 0.0763 |
| DQfD | 0.132 / 0.1112 | 0.196 / 0.0937 | 0.415 / 0.0749 | 0.151 / 0.1047 | 0.238 / 0.0796 | 0.471 / 0.0729 |
| DAgger* | 0.131 / 0.1104 | 0.275 / 0.0808 | 0.449 / 0.0778 | 0.179 / 0.0986 | 0.381 / 0.0598 | 0.514 / 0.0670 |
| **Ours** | **0.179 / 0.0966** | **0.308 / 0.0595** | **0.481 / 0.0669** | **0.313 / 0.0917** | **0.512 / 0.0476** | **0.614 / 0.0532** |

- Conclusions drawn (p. 13): heuristics via IL are essential (RL alone is "unacceptable"); the final policy beats the expert it imitated (higher reward than pure DAgger, which imitates the expert); the combined algorithm beats the others.
- **RGB references** (p. 14): trained without modification; rewards 0.721 / 0.877 / 0.991 (Prim) and 0.120 / 0.197 / 0.135 (Mesh), similar to depth.

## Limitations & future work
- **Stated (p. 14):** fails on very detailed parts and thin structures (chairs, tables) because their reward is too small next to parsimony; suggested fix: reward shaping that boosts thin parts.
- **Absolute accuracy is low:** final IoUs 0.31–0.61 per category; the outputs are blockouts with some shaping, not finished models.
- **Per-category training** on three categories with simple part structure; no cross-category policy.
- **Cuboids and axis-aligned loops only:** no rotation, no other primitives or operations (extrude, bevel, boolean).
- **No comparison to non-RL shape abstraction** (e.g. supervised cuboid fitting); evaluation is against RL / IL algorithms only.
- **Heuristic hacks needed:** round-robin action restriction and post-hoc primitive merging to clean outputs.
- **Future work** (p. 14): conditional and purely generative agents covering more modelling operations, integrated in modelling software as an assistant (step-wise suggestions, cooperative editing) for games, film and AR/VR.

## Key terms (glossary)
| Term | Definition |
|---|---|
| Prim-Agent | Agent that edits 27 cuboids (drag a corner, delete) to approximate the target (Sec. 3.1). |
| Mesh-Agent | Agent that drags edge-loop corners on the Prim-Agent's boxes to add detail (Sec. 3.2). |
| Global IoU ($I_1$) | IoU between the union of all primitives and the target shape. |
| Local IoU ($I_2$) | Mean IoU of each live primitive with the target: rewards each primitive for covering real shape. |
| Parsimony reward | Reward for each deleted primitive ($\alpha_2 = 0.01$ per deletion). |
| Edge loop | A ring of connected edges running around the object; moving it moves a whole cross-section. |
| Virtual expert | Greedy heuristic: per primitive / loop, try all actions and keep the best; deletions only in the second half. |
| DAgger | Dataset Aggregation: roll out the learner, have the expert relabel the visited states, train on the union. |
| Double replay buffers | Short-term (current DAgger iteration) + long-term (all) demonstration buffers, sampled equally. |
| DQfD | Deep Q-learning from Demonstrations: pre-train on fixed demonstrations, then RL (the non-interactive baseline). |
| Large-margin loss | $L_S$: pushes the expert action's Q-value at least a margin (0.8) above every other action. |
| Primitive merging | Graph-based post-process merging boxes whose union fills their joint bounding box (IoU ≥ 0.85, then 0.90). |

## Relations to other work
- **IL and RL:** behaviour cloning and inverse RL; DAgger and AggreVaTe (interactive IL); DQN, Dueling DQN, Double DQN, prioritised replay; DQfD as IL-then-RL (p. 3).
- **Shape generation by RL:** RL painting and sketching (reinforced adversarial program synthesis, Learning to Paint, Artist Agent ink painting, sketch abstraction, deep-Q sketching with demonstrated strokes), shape-grammar parsing of façades by RL (Teboul et al.), shape grammars + RL (Ruiz-Montiel et al.), all 2D; CSG-Net (synthetic CSG shapes only) (pp. 3–4).
- **Shape abstraction and structure:** volumetric primitive assembly (Tulsiani et al.), superquadrics (Paschalidou et al.), 3D-PRNN (Zou et al., supervised RNN predicting primitives), hierarchical cuboids (Sun et al.), GRASS, symmetry hierarchies, 3D shape programs (Tian et al.). These minimise reconstruction loss end to end; this paper learns modelling *actions* (p. 4).
- **In this knowledge base:** `3dcodeverse` (code-based 3D with planner-declared part boxes and IoU / bbox gates, a related "parts first" contract) and `3d-generative-ai-overview` (coarse-to-fine in HumanNorm). Wenping Wang (HKU here, Texas A&M on PERF) also co-authors `perf`.

## Practical takeaways for builders
- **Block out first, detail second.** Make the coarse primitive layout its own checked stage before any detail; most proportion errors are visible and cheap to fix there.
- **Score a blockout with three terms:** global IoU (coverage of the target), per-part IoU (no part wasted on empty space), and a small parsimony term (fewer parts). Each term matters: drop global IoU and nothing gets built (0.014); drop per-part IoU or parsimony and you get ~6 overlapping parts instead of ~2.
- **Edit cross-sections, not vertices.** Moving whole edge loops keeps meshes regular and halves the action space versus per-vertex edits; a procedural builder should expose loop- or section-level parameters (radius at station k, width of segment k) rather than raw vertices.
- **A greedy "try every nudge, keep the best" loop is a strong baseline.** The virtual expert alone (via DAgger) gets most of the way; learning only adds a margin by escaping its local optima. Two details matter: visit parts round-robin (prevents getting stuck), and allow deletions only after everything has had a chance to fit.
- **Clean up after the optimiser.** Merge boxes that fill their joint bounding box (IoU ≥ 0.85–0.9) to remove redundant parts.
- **Thin parts are invisible to volume IoU.** Antennas, rails, poles and legs contribute almost nothing to volumetric IoU, so an IoU-driven optimiser deletes them. Weight thin parts, score them per part, or check them separately.
- **IoU from a single depth map is noisy;** absolute IoUs of 0.3–0.6 here are for unfinished blockouts against real shapes, so thresholds from this paper do not transfer.

## Relevance to game2
This is the paper behind most of M-PL lane `shapeqa` (contracts C14/C15, gate 9). game2 already builds every asset as Blender Python → GLB with detail in C12 textures; the paper supplies the *measure* and the *search*, not a learned agent (no RL is added).
- **Shape check (gate 9 `shape`).** C15's part spec (named parts with boxes, parent, `mirror_of`, size, tri budget, front) is the Prim-Agent's primitive set written down by the designer. Gate 9 voxelises each GLB's per-part geometry and reports **global IoU** vs the union of spec boxes ($I_1$) and **per-part IoU** vs each part's box ($I_2$), naming the worst part and which way it is off. Paper → gate mapping:
  - $I_1$ catches missing mass or a wrong overall silhouette.
  - $I_2$ catches a part built in the wrong place or at the wrong size even when the total looks right.
  - Parsimony becomes the tri budget and "no undeclared parts" rather than a reward.
  - The thin-part limitation applies: poles, antennas, railings and ladders on props need per-part scoring (or a lower threshold per thin part) so the gate does not pass a prop with them missing. Thresholds should come from the pilots, as C15 says; the paper's absolute IoUs do not transfer.
- **Two-stage builds (`--stage blockout`).** The paper's two agents are the two stages: a builder declares its blockout (the parts as primitives) as data, the library builds it alone for a cheap proportion review, then the detail stage runs. Pilot on ≤ 6 props across families plus `assetgen/specs/skeleton.yaml` (C1).
- **Greedy tuner (`assetgen/qa/tune.py`) = the virtual expert.** Given a builder's exposed numeric parameters with ranges and the shape score, try ± steps per parameter, keep the best, repeat until no gain, then print a patch / JSON (the tuner never writes the builder). Carry over the paper's details:
  - Round-robin over parameters ($i = k \bmod m$) so no single parameter dominates.
  - Fit-before-prune: let size / position parameters settle before toggling optional parts.
  - Step sizes like the paper's {−2, −1, 1, 2} / {−3…3} grid units: a couple of magnitudes per direction, not a continuous optimiser.
  - Report before / after score and the parameter diff.
- **Edge loops → builder parameters.** For C12 assets "detail is textures, not geometry", so the geometry stage is mostly silhouette. The edge-loop lesson says what to expose for tuning: cross-section parameters (station widths and heights along a vehicle or a pole) move groups of vertices coherently, like loops; per-vertex offsets would not.
- **Lane `body` (C19).** The body blockout (head, torso, limbs as boxes) is a C15 part spec; gate 12 can reuse the shape check, and preset proportions (height within 2 %) are a per-part IoU question.
- **Lane `views` (C16).** IoU checks proportions, not looks; the paper's thin-part blind spot and its qualitative figures argue for keeping the rubric review over contact sheets as the second line of review, with "shape gate FAIL caps the total" as the code-computed cap.
- **The swarm itself.** The paper's training recipe mirrors how the swarm works: a cheap deterministic checker (gates ↔ virtual expert / reward) gives dense step-wise feedback, and agents improve beyond what the checker alone would produce. Its finding that step-wise tweaking learns where direct prediction fails supports small, gated edits over one-shot rewrites of builders.

## Notable quotes
- "In 3D modeling software like Maya, a modeler usually creates a mesh model in two steps: (1) approximating the shape using a set of primitives; (2) editing the meshes of the primitives to create detailed geometry." (p. 1)
- "Instead of editing single vertices, we propose to operate the mesh based on edge loops" (p. 2)
- "The designed reward function motivates the agent to achieve higher volume coverage using larger and fewer primitives." (p. 6)
- "Note that the proposed algorithm is not for producing perfect actions used as ground-truth, but it can help the agents start the exploration with relatively better performance." (p. 7)
- "Since the reward is too small when exploring the thin parts, the agent tends to neglect these parts to favor parsimony." (p. 14)

## Source map
| Section | PDF pages |
|---|---|
| Title, authors, arXiv id, abstract, 1 Introduction | 1–2 |
| Fig. 1; challenges (environment design, learning) | 2 |
| Contributions; 2 Related Work (IL and RL, shape generation by RL) | 3 |
| Fig. 2 pipeline; Related Work (CSG-Net, shape understanding); 3 Method (start) | 4 |
| 3.1 Prim-Agent: state, actions (Fig. 3), reward Eq. 1 | 5 |
| Reward Eq. 2; 3.2 Mesh editing by edge loops: assignment (Fig. 4), state, actions | 6 |
| Mesh-Agent actions and reward; 3.3 Virtual expert; 3.4 Training algorithm (challenges) | 7 |
| Fig. 5 data flow; DDQN TD loss Eq. 3; DAgger with double replay buffers | 8 |
| Algorithm 1; margin loss Eqs. 4–5; RL by self-exploration; 4 Experiments, 4.1 Implementation (start) | 9 |
| 4.1 network, hyperparameters, round-robin rule, merging; 4.2 results setup | 10 |
| Figs. 6–7 qualitative results and step-by-step procedure; 4.3 Discussions: reward function | 11 |
| Fig. 8 reward ablation, Fig. 9 environment ablations; edge loops; learning-algorithm comparison | 12 |
| Fig. 10; Table 1 accumulated rewards; Table 2 IoU / CD; conclusions | 13 |
| Fig. 11 RGB references and failure cases; limitations; 5 Conclusion; acknowledgements | 14 |
| References [1]–[18] | 15 |
| References [19]–[35] | 16 |
| Supplementary: 1 Network architecture (Prim-Agent, supp. Fig. 1) | 17 |
| Supp. Fig. 2 Mesh-Agent; 2.1 Solution space reduction | 18 |
| 2.1 (cont.) action restriction; 2.2 Local IoU reward; 2.3 Double replay buffers; 3 Virtual expert | 19 |
| Algorithm 2 virtual expert; 4 Primitive merging; 5 Edge loop assignment (supp. Eq. 1) | 20 |
