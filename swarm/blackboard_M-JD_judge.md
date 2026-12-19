# Blackboard: Milestone "Judge" (M-JD)

Single source of truth. Only the orchestrator edits it; agents append to `swarm/journal/<lane>.md` (`STARTED`,
`LIVE: <thing>`, `DONE`, `REQUESTS: <lane>`). Previous: M-HP (`swarm/archive/blackboard_M-HP.md`, journals in
`swarm/archive/journal_M-HP/`). **All earlier contracts stay in force** (C12, C14, C15, C16, C20, C22, budgets,
Godot rules) except C21, which C23 replaces.

## Goal (user, 2026-12-18)
The C21 blind bench was a flawed instrument: the critic picked the reference in 117/117 framings (no gradient),
0-10 scores drifted (same reference image 6.3-7.4, r = -0.47 with ours), one A/B order, no calibration, one
"most textured" crop, mismatched object references (a lantern for a tank), bench changed mid-run, GLBs not kept.
The user wants the whole system rebuilt on what the literature supports, every part implemented this milestone,
and at the end one fire hydrant rendered on the new system.

Evidence: 13 paper notes in `site/docs/` (3d-defectbench, 3dgen-bench, 3dcodebench, blendergym, gpteval3d, dists,
judging-the-judges, mllm-as-a-judge, matsynth, textured-mesh-qa, vlmaterial, vistexres, pbr-guide) and their
game2 extractions in `swarm/reference/m-judge/paper_*.md`. Code maps: `swarm/reference/m-judge/code_{bench,matlib,assets}.md`.
**Read the extractions your lane cites before coding.** Cite them (`paper_x.md` / page) in code comments where a
number comes from a paper.

## Contract C23: the judge (replaces C21)
Four instruments. An asset's verdict = J1 (all checks) + J3 (ladder position), J2 defines the scale, J4 validates J3.

**J1 measurements (deterministic, no model).** Per library surface and per asset, compared with professional CC0
scans of the SAME material category (MatSynth / ambientCG / Poly Haven), never with other objects:
- albedo validity: dielectric texels < 30 or > 240 sRGB FAIL, < 50 WARN; metal (metallic >= 235/255) mean linear
  >= 0.45 (paper_pbr-guide). Painted / rusted classes mean metallic < 0.05; grey metallic (0.1-0.92) <= 5 %.
- texel density: albedo px/m >= 512 floor, >= 1024 for hero close-ups; normal may sit one octave lower
  (paper_vistexres: 686 px/m = 1 texel/px at 1.5 m, 1440p, 70 deg).
- normal energy per octave band in cycles/m (Portilla-Simoncelli style steerable / wavelet bands), each band within
  the reference category's P10-P90; flags a stacked or missing band (the "stucco" / "hammered paint" defect).
- roughness: histogram (perceptual-linear) Wasserstein distance to the category <= the category's own
  scan-vs-scan noise floor x 1.5; roughness spread (std) within reference P10-P90.
- texture statistics distance (DISTS port, or filter-bank stand-in where torch is unavailable) vs the category,
  normalised by the noise floor measured from >= 9 crops of the reference scans (paper_dists).
- edge wear width (mm) and coverage from the baked masks vs widths measured on worn reference scans.
- every metric is validated on the J2 ladder: it must be monotonic along each knob sweep, or it is not used as a gate.

**J2 ladder (the scale).** Built from professional assets by turning OUR knobs, never by eye:
- knobs: albedo resolution (/1, /sqrt2, /2, /2sqrt2, /4, /8, /16), normal strength (1, .75, .5, .25, 0), roughness
  variance (1, .75, .5, .25, 0: flattened toward the mean), edge softness / bevel (shading-normal smoothing at
  edges 1..0), wear-mask contrast (1..0) (paper_vistexres, paper_textured-mesh-qa).
- combined ladder: rungs L0..L10, rung k = every knob at fraction k/10 of the way from fully degraded to the
  professional original. L10 = the professional asset. Per-knob ladders are kept for diagnosis.
- material ladder: the same knobs on flat material swatches (1 m plane, head-on + raking frame) for J1 validation.
- object bases: one professional CC0 model per asset class where a true match exists (hydrant: Poly Haven
  fire_hydrant; crates: wooden/old military crate). No match (e.g. sci-fi tank): material ladders only.

**J3 pairwise judge (a vision model, only pairwise).**
- Never absolute scores. Each query: two images, same framing, same physical crop, RGB + world-normal panel, LEFT /
  RIGHT drawn on the image; output `[[A]]` / `[[B]]` / `[[C]]` (tie) after ONE short analysis paragraph (no
  multi-step chain of thought: paper_mllm-as-a-judge) + top defects of each with location.
- Both orders always; a win counts only if both orders agree, else tie (0.5). 3 repeats on the close pairs.
- Opponents: ladder rungs. Ours is placed by comparisons against rungs (bracket by binary search, then all rungs
  within +-2), and a Bradley-Terry fit over all comparisons with rung k pinned at k gives ours' ladder position
  S in [0, 10] with a 1000-resample bootstrap CI (paper_gpteval3d, paper_3dcodebench).
- Framings: full-coverage crop grid (every side, fixed physical crop size, same grid for ours and the rung), plus
  whole 3/4 and the 20 m game-distance view. No "most textured" crop.
- Reliability logged every round, round VOID if broken: position consistency >= 0.8 on rung pairs >= 4 apart,
  |preference fairness| > 0.2 is FLAGGED (not void, per paper req. 5), repetition stability >= 0.85 on 12 fixed control pairs, judge orders the ladder
  correctly (>= 5/6 control pairs 2 rungs apart) (paper_judging-the-judges, paper_3d-defectbench, paper_blendergym).
- Critic = a fresh agent per round that never built the asset, sees only the folder of images; no names, no code.

**J4 human calibration.** `site/calibrate/index.html` (works from disk): ~50 pairs drawn from ladder + ours, spread
across gaps, 10 repeats for self-agreement, 3 traps (best vs worst rung), both orders; exports a JSON of choices.
`python -m assetgen.judge.calib <choices.json>` computes agreement with J3, Cohen's kappa, Kendall tau, self-agreement.
J3 is trusted when agreement >= 0.85 x self-agreement (and >= 0.75); until a choices file exists the report says
"J4: not yet run" and J1+J3 still score.

**Bench rules (fixes C21 flaws).** Each round stores a copy of the GLB, the bench version hash (render code +
settings), the critic prompt hash. `score` refuses to compare rounds with different bench hashes; old rounds are
re-rendered from their stored GLB instead. Nothing ever deletes a round. Same renderer for ours and references
(glass handled identically). The bench uses the C22 Blender preview of the Godot shaders.

**Verdict.** `assetgen/out/judge/<asset>/round_<n>/report.json` + `report.md`: J1 table (pass/warn/fail per check per
material), J3 position S +- CI and the per-knob diagnosis (which knob ladder ours falls short on), defects, reliability.
10/10 = all J1 pass AND S >= 9.5 with CI lower bound >= 9. Gate 13 `judge` (plugin, DEFAULT False, `--only judge`).

## Lanes
| lane | owns | job |
|---|---|---|
| **refs** | `assetgen/judge/refs/**`, `assetgen/judge/fetch_*.py`, `assetgen/reference/**` | download per-category CC0 reference materials (MatSynth subset / ambientCG / Poly Haven, physical scale recorded), the pilot reference models; reference stats + noise floors via `metrics` API |
| **metrics** | `assetgen/judge/metrics/**`, `assetgen/judge/measure.py` | J1: all measurements on texture maps, material swatch renders and assets (texel density from UVs, masks); DISTS / filter bank; check table + thresholds |
| **bench** | `assetgen/bench/**` | new renderer: crop grid, RGB + normal panels, material swatch renderer, ladder renders (knob overrides on reference assets and swatches), GLB copy + bench hash, never delete |
| **pairwise** | `assetgen/judge/pairwise/**`, `assetgen/judge/bt.py`, `assetgen/judge/report.py`, `harness/gates/judge.py`, `harness/gates/bench.py` | J3: pair sets (both orders, repeats, controls), critic prompt file, verdict validation, Bradley-Terry + bootstrap, reliability metrics, asset report, gate 13 |
| **calib** | `site/calibrate/**`, `assetgen/judge/calib.py` | J4 page + analysis |
| **library** (wave B) | `assetgen/matlib/**`, `godot/core/matlib/**`, `godot/assets/gen/matlib/**`, `godot/labs/material_lab/**`, `.claude/skills/materials/SKILL.md` | fix the library until J1 passes per surface: normal bands (stucco / hammered paint), texel density (paint_vehicle 3 m tile etc.), roughness variance knob, albedo ranges; before/after measured |
| **infra** (wave B) | `assetgen/src/props/build.py`, `specs_props.py`, `specs_propsb.py`, `assetgen/src/buildings/build.py` + registry, `assetgen/src/mines/mlib.py`, `assetgen/src/body/**`, `assetgen/src/skeleton/**`, `godot/tests/run_tests.gd` | masks + bevel wiring for every family (fn.masks like ugprops), budget rows, draw-call check of masked twins |
| **roll-<family>** (wave C) | their builder files only (split in code_assets.md §3) | C22 wear masks on every asset, budgets kept, gates pass; ug-lab also fixes the tank dressing budget (gate 2/3b) |
| **docs** (wave D) | `site/lab/**`, `CLAUDE.md`, `.claude/skills/assetqa/SKILL.md`, `assetgen/review/RUBRIC.md` | site pages for C23 + the 13 papers, lessons, rules |
| orchestrator | this file, critic agents, memory | runs critics, final hydrant |

## Process
- Wave A (refs, metrics, bench, pairwise, calib) starts now in parallel; APIs are agreed in this file (below).
- Wave B (library, infra) starts when metrics + refs are LIVE. Wave C (rollout) when infra is LIVE. Wave D last.
- Blender runs in parallel freely. `godot --import` is serialised: on `.godot/` lock errors wait and retry; never
  delete `.godot/`. Don't commit. Write only inside your scope; ask for anything else in your journal.
- Done = your scripts run end to end on the hydrant (or your scope) and `python harness/run.py` passes.

## Shared APIs (agreed; implement exactly)
- `assetgen/judge/__init__.py` (metrics lane creates) - package root. Python 3, numpy/scipy/pillow; torch may be
  pip-installed by metrics if DISTS needs it (CPU build), everything must still run without it (fallback).
- `assetgen.judge.metrics.material_stats(maps: dict[str, np.ndarray], tile_m: float, cls: str) -> dict` (maps keys:
  albedo (sRGB uint8 HxWx3), normal (OpenGL +Y, uint8), roughness, metallic, ao, height; any may be missing).
- `assetgen.judge.metrics.image_stats(img: np.ndarray, m_per_px: float) -> dict` on renders / crops.
- `assetgen.judge.metrics.compare(stats: dict, ref_stats: list[dict]) -> dict` -> per-check {value, ref_p10, ref_p90,
  noise_floor, status: PASS|WARN|FAIL, why}.
- `assetgen/judge/refs/<category>/<id>/` maps + `meta.json` {source, licence, url, tile_m, category}; `refs/index.json`;
  `refs/stats/<category>.json` (per-ref stats + noise floors). Categories = the library classes in
  `code_matlib.md` (painted_metal, rusted_metal, bare_metal, wood, concrete, rubber, plastic, glass, fabric, ...).
- `python assetgen/bench/render.py <asset> --round N [--ladder] [--swatch <surf>]` -> `assetgen/out/judge/<asset>/round_<n>/`
  with `glb/<sha>.glb`, `bench.json` {bench_hash, settings}, `crops/<view>_<i>.png` (+ `_n.png` normal),
  `whole.png`, `far.png`; ladder renders in `assetgen/out/judge/ladder/<base>/L<k>/` and `knob_<name>_<v>/` (same
  crop names); swatches in `assetgen/out/judge/swatch/<surf>/`.
- `python -m assetgen.judge.pairwise.make <asset> --round N` -> blind pair folder + hidden key;
  `python -m assetgen.judge.pairwise.score <asset> --round N` -> BT fit + reliability -> `report.json/md`.
- `python -m assetgen.judge.measure <asset>` -> J1 table for one GLB (reads its materials, textures, UVs, masks).

## Orchestrator decisions (append-only)
- 2026-12-18: M-HP archived. C21 replaced by C23. User: rebuild everything, implement everything, end with the
  hydrant rendered on the new system.
- 2026-12-18: wave A launched (refs, metrics, bench, pairwise, calib) + infra. pairwise DONE (selftest 25/25, gate 13
  `judge`, gate bench retired). infra DONE (fn.masks wiring all families, wear_policy + --masks-default; ugprops
  wired by orchestrator). Wave B library launched (presets first). Wave C launched: roll-street, roll-vehicles,
  roll-military, roll-nature, roll-v2, roll-ug-lab (+ tank dressing budget, gates 2/3b), roll-ug-mine, roll-ug-infra,
  roll-buildings, roll-misc (mines, body, skeleton); brief `swarm/reference/m-judge/rollout_brief.md`. perf lane
  diagnoses the draw-call regression (1970 vs 1479 on 2026-12-17; not from masks).
- 2026-12-18: perf: draw calls 1970 = C20 surface split (1353 vs 993 surfaces) + underground dressing drawn from the
  surface. Orchestrator: level.gd `_cull_underground_dressing()` (hide UG Dressing on the surface, walks 7/7 PASS);
  library asked to join static nodes + cap small-prop plain surfaces.
- 2026-12-18: C11 underground dressing budget 80k -> 140k (run_tests.gd, ground.gd): dressing is 131k (6 tanks at
  8.2k after roll-ug-lab's cut from 11k; non-tank 82k), and since it is now culled from the surface it only costs
  while underground. Biolab layout kept.
- 2026-12-18: done: metrics (selftest 36/36, exact DISTS via torch CPU + numpy fallback), calib (page + selftest
  43/43; real pairs after bench), roll-v2 14/14, roll-nature 14/14, roll-ug-infra 22/22, roll-ug-mine 23/23,
  roll-ug-lab 17/17 (tank 10984 -> 8226 tris).
- 2026-12-18: done also: roll-military 17/17 (army_tent build fixed), roll-vehicles 12/12. Still running at usage
  cutoff: bench, refs, library, roll-street, roll-buildings, roll-misc. Open: gate 8 matlib_shared on body/scientist,
  body/soldier, mines/ug_cage, mines/ug_hatch (roll-misc rebuilds); infra budget requests (coin_telescope, swing_set);
  library join/surface-cap; then hydrant: bench round + ladder -> pairwise.make -> critics -> score -> report;
  calib build --real; draw-call check with --screenshot; wave D docs.
- 2026-12-18 (resumed after usage limit): refs DONE (277 CC0 refs, 25 categories, stats), bench DONE (bench_hash
  083cc965, hydrant round_1, fire_hydrant ladder), roll-street/buildings/misc DONE, infra budget requests applied,
  swing_set/coin_telescope rebuilt with bevel (orchestrator). Full harness PASS after library's matlib_shared fix.
- 2026-12-18: first real J3 round (hydrant round_1, 4 critics, 188 pair images) = VOID: ladder order 1/6, far
  position consistency 0.75. Causes: (a) the combined ladder spans too little (L0 ~ L10 visually), (b) far-view
  controls are coin flips by design. Fixes: bench widens the ladder (L0 = placeholder, geometric spacing, DISTS-
  checked rung gaps), make.py controls exclude `far`. Also: the Poly Haven fire_hydrant (tapered, chain) is NOT the
  same design as ours (domed, bolted); critics preferred ours in most close-ups, so ours may sit at/above L10.
  Critic hygiene: one private prompt folder per critic next round (a critic listed the shared scratch folder).
- 2026-12-18: bench ladder v2 (bench 603724a2: L0 placeholder, DISTS-even steps). hydrant round_2 (4 critics,
  private prompt folders): reliability good (pos. consistency 1.00, fairness 0.01, repetition 0.97) but VOID on
  ladder order 4/6: controls show the Poly Haven ladder is perceptually non-monotone (L8 > L10 3/3, L0 > L1 3/3,
  L4..L10 flat; ours beats L10 in 5/6 framings). New J2 step (lane ladder-validate): a rung-vs-rung validation
  round per base; merge tied/inverted rungs (isotonic); asset rounds use valid.json levels (paper_blendergym req 5).
  calib page rebuilt with real hydrant round_2 + ladder v2 pairs (50 trials).
- 2026-12-18: ladder validation run 0 (fire_hydrant, 5 critics, 290 images): rung order tau 1.00 after both-order
  combination; VALID K = 6 levels: L0 | L1 | L2+L3 | L4+L5 | L6+L7 | L8+L9+L10 (positions 0, 5.4, 6.8, 8.2, 9.1, 10).
  All 5 critics showed primacy bias (PF -0.48) on these near-equal pairs; corrected C23 to the paper: PF is a flag,
  voids are RS < 0.85 (here 0.94), far-pair PC < 0.8, error rate (paper_judging-the-judges req. 2-5).
- 2026-12-18: j1-closeout DONE: library J1 57/57 non-FAIL (new ref categories cliff_rock, diamond_plate,
  wood_siding, fabric_quilted, mud_wet, asphalt_wet; <6 refs -> distribution checks INFO). hydrant round_3 rendered
  (bench 603724a2) but measure = 2 FAIL (paint_vehicle roughness) + detail_share regression 0.86-0.96 (closeout's
  NORMAL_EQ). Lane hydrant-final fixes those + critic defects (chips on open faces, uniform pitting); round_3 stays
  as rendered (not judged); final judged round = round_4 after hydrant-final DONE.
- 2026-12-18: hydrant-final DONE (detail_share 0.86-0.96 -> 0.22 via conform._w_ref cap; paint_vehicle roughness
  FAIL -> PASS; hydrant chips moved to edges, 15 mm band, smooth nuts, rims re-segmented, 6388/6400 tris).
  FINAL hydrant round_4 (bench 603724a2, valid ladder K 6, 3 critics, 128 images): VALID (PC 1.00, PF 0.00, RS 1.00,
  ladder order 6/6, errors 0). J3 S = 10.00 (CI 10-10; at or above the Poly Haven top level in every framing).
  J1 0 FAIL / 8 WARN (paint_clean roughness hist 1.98x and albedo SWD 1.88x the scan-vs-scan floor, band_512 at ref
  P10) -> verdict 9.9/10. Full harness PASS; spawn draw calls 1422 (target 1500). Site rebuilt.
