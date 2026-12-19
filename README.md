# How to generate a fire hydrant game asset (with code, and a judge that can't be fooled)

![Final hydrant](results/hydrant_round_4/whole.png)

This repository is a complete record of how one game asset, a worn US dry-barrel fire hydrant, was generated:
- **Code:** the asset was written as Blender Python, textured from a shared physically based material library, and
  given baked wear.
- **Judge:** it was scored by a judge built from the evaluation literature, against a professional CC0 hydrant.
- **Agents:** the work was done by a swarm of AI agents (Claude Code) with one orchestrator. Every conversation
  is included.

It is a snapshot taken from a larger game project (game2, a Godot 4.6 game whose assets are all code). Everything
here is about the hydrant only.

| | |
|---|---|
| Final verdict | **9.9 / 10** on the C23 judge (round 4): pairwise position 10.00 (at or above the professional reference in every framing, both display orders), J1 measurements 0 FAIL / 8 WARN |
| Asset | `asset/hydrant.glb`, 0.78 m tall, 6,388 / 6,400 triangles, 4 library surfaces + a lettering atlas, a 1024 px baked wear-mask texture |
| Reference | Poly Haven [fire_hydrant](https://polyhaven.com/a/fire_hydrant) by Gonçalo Felício, CC0 1.0 (not redistributed here) |
| Engine | Blender 5.1 (build), Godot 4.6.3 (game), Python 3.13 + numpy / scipy / torch-CPU (judge) |

## 1. Build the shape from code, coarse to fine

The builder is `code/hydrant/street.py`, section `# ---- hydrant` (lines 75-363): `build_hydrant()` and its
`_hyd_*` helpers. These helpers are links and chain, nuts, prism nuts, bosses, nozzles, dents and paint. The file
is copied verbatim. The other builders in it are unrelated street props.

1. **Part spec first** (`code/hydrant/hydrant.yaml`). Eight named parts with metric bounding boxes, written from real
   hydrants before any detail:
   - Flange, Barrel, Collar, Bonnet and Nut;
   - a 4.5" pumper nozzle to the front, and two 2.5" hose nozzles to the sides.

   A gate (`shape`) checks the built mesh against these boxes (IoU). This is the "primitives first, then edit"
   order from *Modeling 3D Shapes by Reinforcement Learning* (Lin et al.), and the plan-before-code step of
   3DCodeVerse.
2. **Detail as geometry only where it changes the silhouette:**
   - bolts on the ground and bonnet flanges;
   - pentagon operating nuts;
   - chains from the caps to a barrel lug;
   - a cast parting seam;
   - a 1.4° lean, and dents.
3. **Detail as texture everywhere else.** Lettering, paint and rust are pixels, never modelled. Each part is put on a
   shared library surface (`surf_paint_clean`, `surf_paint_clean_gloss`, `surf_paint_vehicle`, `surf_rust_metal`),
   with the paint colour as a tint.
4. **Spec row** (`code/hydrant/specs_props.py`, key `"hydrant"`): the size, the triangle budget, the allowed surfaces
   and the wear-mask settings.

Build it inside game2 with `bash assetgen/build_props.sh --only hydrant`. The relevant pieces are:
- `code/hydrant/build.py`, the props build entry;
- `code/hydrant/lib.py`, the kit;
- `code/hydrant/wear_policy.py`, which resolves the wear masks.

## 2. Make the surface physically right: the material library

The library code is in `code/matlib/` (`registry.py`, `cc0.py`, `texgen.py`, `build.py`, `conform.py`, `bl.py`).
- **Surfaces:** tiling CC0 scans (ambientCG) plus procedural maps, each with albedo, normal and roughness/AO.
- **Detail layers:** a detail normal and a macro-variation layer.

Every surface is fitted to professional scans of its own material category (`conform.py`):
- **texel density:** 1024 px/m for the hydrant's paints;
- **normal-map energy per frequency band**;
- **roughness distribution**;
- **PBR-valid albedo:** 30–240 sRGB for dielectrics.

`j1.py` checks the whole library: 57 of 57 variants are free of FAILs.

**Wear masks (C22).** `bl.convert(..., masks=...)` bevels hard edges and adds weighted normals. It bakes per-asset
masks: AO, convex edge, cavity, rust-streak flow and height above the ground. The Godot shaders (`code/shaders/`,
`wear.gdshaderinc`) turn these into chips on edges, grime in crevices, dust on top faces, a mud line at the base, and
rust bloom and streaks. The hydrant's final settings put chips on rims, bolts and the kick zone, in a 15 mm band.
That band is measured from the professional hydrant's worn edges (about 15 mm, chips 2–10 mm).

## 3. Judge it honestly: contract C23

The first judge (C21) asked a vision model to pick "the professional asset" from an A/B pair and give 0–10 scores. It
picked the reference **99 times out of 99**, its scores drifted (the same reference image scored 6.3–7.4), and it
showed one order only. The full story is in the transcripts. C23 replaced it with four instruments, each taken from
the papers (see [PAPERS.md](PAPERS.md)).

| | instrument | code | from |
|---|---|---|---|
| J1 | **Measurements, no model.** Each surface's maps against 277 CC0 scans of the same material category (25 categories): texel density, PBR albedo/metal ranges, normal energy per octave in cycles/m, roughness histogram, DISTS / SWD / texture statistics normalised by the scan-vs-scan noise floor, edge-wear width from the baked masks | `code/judge/measure.py`, `code/judge/metrics/` | PBR Guide, VisTexRes, DISTS, VLMaterial, MatSynth |
| J2 | **A ladder (the scale).** The professional hydrant degraded step by step with our own knobs (albedo resolution /64→/1, normal strength, roughness spread, edge smoothing, detail contrast) into rungs L0 (placeholder) to L10 (original), with DISTS-even steps, then **validated by critics**: rungs they cannot tell apart are merged | `code/bench/render.py --ladder`, `code/judge/pairwise/ladder.py` | Textured Mesh QA, VisTexRes, BlenderGym |
| J3 | **Pairwise only, both orders.** A fresh vision critic per set sees composite images (LEFT \| RIGHT, colour over a world-normal pass, the same physical crop). It writes one short analysis, then `[[A]]`/`[[B]]`/`[[C]]`. A win counts only if both display orders agree. A Bradley-Terry fit with a 1000-resample bootstrap places ours on the ladder. Reliability gates void a round | `code/judge/pairwise/` (prompt: `CRITIC.md`), `code/judge/bt.py` | GPTEval3D, MLLM-as-a-Judge, Judging the Judges, 3DCodeBench, 3D-DefectBench |
| J4 | **Human calibration.** A 50-trial 2AFC page (repeats, traps, both orders) to measure agreement between the critics and a person | `code/judge/calib.py` | 3DGen-Bench, Textured Mesh QA, BlenderGym |

**Bench rules:**
- Ours and the reference render through the same Blender scene: a neutral studio and one raking key light.
- The images are a full-coverage grid of 0.25 m crops on six sides, plus the whole object and a 20 m game view.
- Each round stores a copy of the GLB and a bench version hash, and rounds with different hashes are never compared.

**10/10** = every J1 check PASS, and a valid J3 round with S ≥ 9.5 and a CI lower bound ≥ 9.

## 4. What actually happened (rounds)

| step | result | what it taught |
|---|---|---|
| Self-graded six-view review (before) | 74 / 100 | the builder grading its own work on 384 px panels is worthless |
| C21 blind bench, rounds 0-4 | 3.42 → 6.40, reference picked 99/99 | no gradient, drifting scores ([history](results/history/)) |
| C23 round 1 | **VOID**: ladder order 1/6, far-view position consistency 0.75 | the first ladder spanned too little (L0 ≈ L10), and far-view controls are coin flips |
| Ladder v2 | L0 = placeholder, DISTS-even steps, every metric monotone | |
| C23 round 2 | **VOID**: ladder order 4/6 (position consistency 1.00, fairness 0.01, repetition 0.97) | the Poly Haven ladder is perceptually non-monotone: L8 > L10 and L0 > L1, 3/3 times each |
| Ladder validation (5 critics, 290 pairs) | rung order τ = 1.00, **6 valid levels**: L0 \| L1 \| L2+3 \| L4+5 \| L6+7 \| L8–10 | keep only steps a judge can tell apart. Critics show strong LEFT bias on near-equal pairs, so fairness is a flag, not a void (as the paper says) |
| C23 round 3 | J1 **2 FAIL** + a regression (the shared detail normal back to 86–96 % of a band) | measure before showing critics |
| hydrant-final fixes | detail share 0.22, paint roughness fitted, chips moved from open faces to edges, smooth nuts, more rim segments | |
| **C23 round 4 (final)** | **VALID**: position consistency 1.00, fairness 0.00, repetition 1.00, ladder order 6/6, 0 errors. J3 S = 10.00 (CI 10–10). J1 0 FAIL / 8 WARN → **9.9** | ([report](results/hydrant_round_4/report.md), [J1 table](results/hydrant_round_4/measure.md)) |

The remaining J1 warnings are measured gaps against real painted-metal scans:
- the paint's roughness histogram is about 2× the scan-to-scan spread;
- its albedo patch statistics are about 1.9× the scan-to-scan spread;
- one normal band sits a hair under the reference P10.

| our hydrant (final) | professional reference (Poly Haven) | ladder L0 → L10 |
|---|---|---|
| ![](results/hydrant_round_4/whole.png) | ![](results/reference_polyhaven_fire_hydrant/whole.png) | ![](results/ladder_fire_hydrant/rungs/L0_whole.png) ![](results/ladder_fire_hydrant/rungs/L10_whole.png) |

An example of what a critic sees is [results/example_pair_image.png](results/example_pair_image.png).

## 5. The agents (transcripts)

`transcripts/` holds every conversation that went into the hydrant and its judge (see `transcripts/README.md`):

- `00-orchestrator.md`: the main session. It has the user's requests, the critique of the old judge, the swarm plan,
  every decision, and each agent's final report.
- `01-research/`, `02-papers/`: one agent per paper read the full PDF and wrote a note plus game-specific
  requirements.
- `03-code-maps/`: agents that mapped the existing bench, material library and asset pipeline.
- `04-lanes/`: the implementation agents: metrics, references, bench, pairwise judge, calibration, library,
  library close-out, ladder validation and the final hydrant fixes.
- `05-critics/`: the blind critics, one per pair set, for rounds 1, 2 and 4 and the ladder validation.

The orchestrator's plan, contracts and decision log are in `swarm/` (blackboards and lane journals), verbatim.
Model reasoning, embedded images and system blocks are not in the transcripts. Tool output is shortened. Local paths
are rewritten to `game2/` and `~`. `tools/export.py` regenerates all of this from the session logs.

## 6. Repository map

```
asset/          the generated hydrant: hydrant.glb + its baked wear masks (hydrant_masks.png/.json)
code/hydrant/   builder (street.py, hydrant section), spec rows, part spec, props build + kit + wear policy
code/matlib/    material library: registry, CC0 sources, procedural textures, build, fit-to-reference, J1 runner, bl.py
code/shaders/   Godot surface + wear shaders
code/render/    Blender preview of the Godot shaders (used by the bench)
code/bench/     the C23 bench: renders, crop grid, ladders, swatches, version hash
code/judge/     J1 metrics + measure, J3 pairwise (make / score / ladder / CRITIC.md), Bradley-Terry, report, J4 calib
results/        every hydrant round (renders, reports), the ladder and its validation, earlier history
papers/         notes/ = our page-cited notes on each paper; extractions/ = what game2 took from each
swarm/          blackboards (plan, contracts C21-C23, decision log) and lane journals
transcripts/    every agent conversation
tools/export.py rebuilds this repository from the game2 tree and the session logs
```

All code is copied verbatim from game2. It is a snapshot, not a standalone package: it imports game2's props kit,
paths and Godot project. The 4 GB of CC0 reference scans and the Poly Haven model are not included (licences allow
it, but the size doesn't). `code/judge/fetch_refs.py` downloads them again.
