# M-judge reference: asset pipeline + gates (code lane, 2026-12-18)

Tools: Blender `"/c/Program Files/Blender Foundation/Blender 5.1/blender.exe"`, Godot
`/c/Users/jperr/Downloads/Godot_v4.6.3-stable_win64.exe/Godot_v4.6.3-stable_win64_console.exe`. Every script is
`-b --factory-startup --python <script> -- <args>`.

## 1. GLB families
| family | GLBs | script | Blender entry | notes |
|---|---|---|---|---|
| props | 86 | `bash assetgen/build_props.sh [--only a,b] [--no-render] [--no-godot] [--no-matlib]` | `assetgen/src/props/build.py -- [--only] [--out DIR]` | matlib build -> build -> `specs.py` -> `check_props.py` (Blender gate) -> `render_props.py --eevee` -> import (5 retries) -> hook if `--check` fails -> import -> `godot_check.gd` |
| buildings | 32 | `bash assetgen/build_buildings.sh [--module buildings_q \| name...] [--no-render]` | `assetgen/src/buildings/build.py` + `gate.py` | then import/hook/import, `godot_check.gd`, `walk_check.gd`, Godot render to `_shots/v2` |
| ugprops | 62 | `bash assetgen/build_ugprops.sh [--only] [--no-godot] [--render]` | `assetgen/src/ugprops/build.py` | hook is `assetgen/src/ugprops/hook.py` (lane files only), `godot_check.gd` |
| mines | 8 | `bash assetgen/build_mines.sh [--skip-field] [--no-godot]` | `ugfield.py` (python, ~15 s) -> `ugbuild.py` (~20 s) | then import, hook, regenerate `underground.tscn` via `gen_underground_scene.gd` |
| skeleton | 1 | `bash assetgen/build_skeleton.sh` | `src/skeleton/build.py`, `gates/check_skeleton.py`, `render/render_views.py` | no Godot step |
| body | 5 | `bash assetgen/build_body.sh [preset,...]` | `src/body/spec.py` -> `src/body/build.py --spec` (~2 s/preset) | import/hook/import, then `harness/run.py --only body` |

Total: 194 GLBs (193 counted by gate 8). Outputs go to `godot/assets/gen/<family>/<name>.glb`. Masked assets also get
`<name>_masks.png` (+ `.json`) next to the GLB. Timings: there are no full-family timings in the archives. Measured
2026-12-18: the hydrant alone takes **39 s in Blender, 33.6 s of it the mask bake** (1024 px). An unmasked prop is a
few seconds. Godot `--import` of the whole project runs 1-several min (scripts cap it at 600-900 s and retry because
of `.godot` locks).

## 2. Hydrant
- Builder: `assetgen/src/props/street.py` `build_hydrant()` (line ~210) plus `_hyd_*` helpers (link, chain, nut,
  prism_nut, boss, nozzle, dent, paint), registered in that module's `BUILDERS`.
- Spec row: `assetgen/src/props/specs_props.py` `"hydrant"`: size z 0.778, `tris=6400`, mats `surf_paint_clean`,
  `surf_paint_clean_gloss`, `surf_paint_vehicle`, `surf_rust_metal`, `region:hp_hydrant_cap_ring`, `bevel=False`.
  Masks: preset `painted_steel_abandoned`, chip .5, chip_scale .2, chip_exposure .8, chip_patch .8, chip_color
  #5E3A2C, chip_metal .3, rust .6, streaks .6, grime .6, dust .5, mud .5 (#574A3A, height .10), sun_fade .5,
  px 1024, streak_len .15, edge_width_m .025, edge_falloff 1.3. Per-material overrides: gloss chip .32, clean .75,
  vehicle chip .25 / patch 0, rust_metal chip 0 / rust 0 / dust .2.
  The journal mentions the `paint_clean_hd` swap, but the spec does not use it yet.
- Part spec: `assetgen/specs/parts/hydrant.yaml`, 8 parts, size [0.35, 0.36, 0.78], tri_budget 6400, front -Y,
  1.4 deg lean baked into the boxes. Gate 9 IoU 0.82 (worst part Collar 0.29).
- Budget: `godot/tests/run_tests.gd:162` `"tris": 6400`. The current build is 6392 tris. In the level the hydrant
  falls back to `cone` if its GLB is missing (`asset_lib.gd` ALIASES).
- Rebuild and re-import only the hydrant:
  ```
  bash assetgen/build_props.sh --only hydrant --no-render      # does all of the below
  # or by hand:
  python -m assetgen.matlib.build                               # only if atlas regions changed
  "$B" -b --factory-startup --python assetgen/src/props/build.py -- --only hydrant
  "$G" --headless --path godot --import
  python -m assetgen.matlib.import_hook       # only for a NEW GLB (--check exits 1 if a hook is missing)
  "$G" --headless --path godot --import
  python harness/run.py --only import,scenes,assets,materials,shape
  ```

## 3. Counts and wear-mask rollout
Builders: props 86 (cars2 5, civil 7, military 9, nature 8, pb_v2 14, roadside 10, rocks 6, sitegear 8,
street 12, vehicles 4, vehicles2 3). ugprops: infra 13, lab 21, mine 23 in `BUILDERS`; the other 5 of the 62 GLBs
are variants. Buildings: buildings_q 14 specs, buildings_cr 8, bb_houses (bldgb, 10 GLBs from a loop). Mines:
`ugbuild.py`.

Assets that currently pass masks: **4 of 194**. These are `hydrant` (specs_props.py), `ammo_crate` and
`ammo_crate_stack` (specs_propsb.py, `CRATE_MASKS`/`CRATE_BEVEL`), and `containment_tank` (`ugprops/lab.py:731`
`containment_tank.masks = {...}`).

How masks reach `bl.convert(objects, keep, masks, bevel)` (`assetgen/matlib/bl.py:478`):
- props: `props/build.py:70` reads `sp.get("masks")` / `sp.get("bevel")` from the **spec row**. The masks therefore
  live in the two shared spec files, `specs_props.py` (41 rows) and `specs_propsb.py` (45 rows).
- ugprops: `ugprops/build.py:216` reads the **function attribute** `fn.masks` / `fn.bevel`. That is per builder
  file, so lanes do not collide.
- buildings: `buildings/build.py:59` calls `bl.convert([ob], keep=...)` with no masks. This needs an infra change,
  for example a `masks=` key in the registry SPECS.
- mines: `mines/mlib.py:341` `export()` passes no masks. Needs an infra change. Mines are rock shells; skip or use
  a rock preset.
- skeleton / body: `bl.convert()` without masks.

Runtime: `godot/core/matlib/matlib.gd:227`. When `<glb>_masks.png` exists, each library material on that asset
becomes a **masked twin**: a per-asset material instead of the shared .tres. Rolling masks out to every asset
therefore multiplies materials and can raise draw calls (gate 5 target 1500). Measure on a pilot batch first. The
bevel (on by default with masks) adds tris: about +1800 on the hydrant. Every gate 4 budget row in `run_tests.gd`
and every spec `tris` value needs headroom, or set `bevel=False`. Bake cost is about 30 s per asset at 1024 px,
roughly 1.5 h serial for all assets. Use a smaller `px` for small props.

Proposed lane split (no file shared between lanes):
0. **infra (first, alone)**: make `props/build.py` also read `fn.masks`/`fn.bevel`, the same way ugprops does, so
   prop lanes never touch the spec files. Add `masks` / `bevel` to the buildings registry and `build.py:59`. Own
   `run_tests.gd` budget rows: one lane collects every lane's tris requests.
1. props-street: `street.py`, `civil.py`, `roadside.py` (29)
2. props-vehicles: `cars2.py`, `vehicles.py`, `vehicles2.py` (12)
3. props-military: `military.py`, `sitegear.py` (17)
4. props-nature: `nature.py`, `rocks.py` (14, mostly rock or organic presets)
5. props-v2: `pb_v2.py` (14)
6. ug-lab: `ugprops/lab.py` (21)
7. ug-mine: `ugprops/mine.py` (23)
8. ug-infra: `ugprops/infra.py` (13)
9. buildings: `buildings_q.py` / `buildings_cr.py` / `bb_houses.py` (32; can be split into q and cr+bb)

Shared files that only infra or the orchestrator touch: `specs_props.py`, `specs_propsb.py`, `run_tests.gd`,
`matlib/**` (lane wear). Lanes must also not run `godot --import` at the same time. Serialise it, or retry on lock.

## 4. harness/run.py gates
Default run: 1, 2, 3, 3b, 4, 6, 7, 8, 9, 12. Plugins live in `harness/gates/` (C14).
| # | gate | checks | asset-related |
|---|---|---|---|
| 1 | import | project imports, scripts compile, main.tscn boots 120 frames | GLB import errors |
| 2 | scenes | scene checks incl. ug_c10 (shell / dressing tris, lights, cams, lift) | ug dressing tris |
| 3 | ground | spawn / floor heights / rock walls / props + scatter grounded | placement |
| 3b | budget | lights (40), shadow lights (2), particles, terrain tris (300k), ug shell (80k), **ug dressing tris (80k)**, total tris | yes (placed tris) |
| 4 | assets | `godot/tests/run_tests.gd` per-asset rows: tris budget, size, collision (375 checks, 115 C6/C7) | yes (tris budgets) |
| 5 | screenshot | only with `--screenshot`; **draw calls** via `draw_call_check` (baseline 5221, target 1500, WARN on +10 %; history `harness/out/drawcalls.json`) | draw calls |
| 6 | carve | walk graph vs blueprint | no |
| 7 | walks | scripted walks | no |
| 8 | materials | matlib built and textures compressed, per-family 0 legacy, c20_flat, glb_load, shared .tres, import_hook | yes (C12) |
| 9 | shape | part-spec IoU (7 specs) | yes (C15) |
| 10 | views | `--only views`: fresh six-view sheet and score per GLB (`python assetgen/render/views.py --all`) | yes, slow |
| 11 | coverage | `--only coverage`: panorama audit for sky leaks and unseen geometry (~50 s full) | level |
| 12 | body | body presets (~4 s) | body |
| 13 | bench | `--only bench`: C21 blind-bench score per pilot | pilots |

**Current state (2026-12-18 run, 81 s wall): RESULT FAIL (2 gates)**
- 1 import PASS (119 scripts, 13 warnings) · 2 scenes **FAIL** · 3 ground WARN · 3b budget **FAIL** ·
  4 assets PASS 375/375 · 5 SKIP · 6 carve WARN · 7 walks PASS · 8 materials PASS (193/193 on library) ·
  9 shape PASS 7/7 · 12 body PASS
- Both FAILs have one cause: `ug_c10` / `ugdress_tris`: **underground dressing 147,850 tris > 80,000 (C11)**. The
  biolab places a row of containment tanks (`ug_dressing.gd:_biolab`, ~11k tris each, from M-HP) and the rest of
  the dressing adds the remainder.
- WARNs: road_spawn 7.6 m from a road, floor_heights (L_suburb_north +11.9 m), rock_walls low, one prop floats
  0.30 m, MultiMesh scatter unchecked, carve 1 m² outside U_secret.

## 5. Placement in the level
Assets are placed by GLB basename through `godot/world/level/dressing/asset_lib.gd`. It searches
buildings/props/ugprops/mines and falls back to ALIASES or a placeholder box. Placement scripts:
`dressing/loc_{crater,east,north,town,west}.gd` (overground) and
`underground/dressing/ug_dressing.gd`. Mines GLBs are referenced by the generated `underground/underground.tscn`.

Name mentions in level scripts (a proxy for frequency; loops multiply them): props 467, ugprops 161, buildings 98.
Most used: oil_drum 45, cone 19, debris 18, sedan 18, utility_pole 16, ammo_crate 15, sign_warning 15,
hazard_barrier 13, suitcase 13, pallet_stack 11, barricade_road_closed / cable_spool / jersey_barrier /
street_lamp / trash_bin / crystal_mass(_b) 10, ammo_crate_stack 9. Hydrant: 2 call sites (loc_north, loc_town).
Never referenced by name: 6 props and 1 ugprop. Draw calls are read only by gate 5 (`--screenshot`, spawn view).
