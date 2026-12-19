# library lane journal (M-JD)

- STARTED 2026-12-18: step 1 WEAR_PRESETS (infra REQUESTS), step 2 J1 fixes per surface (normal bands, texel
  density, roughness spread knob, albedo validity, Blender preview parity).
- LIVE: presets. `registry.WEAR_PRESETS` now has bare_steel, wood (grey-silver: sun_fade .5 / side .6, cool grey
  grime + dust), rock, cloth, skin, bone (values per infra REQUESTS, tuned). wear_policy picks them by name; matlib rebuilt.
- LIVE: join (perf REQUESTS: library, coordinator). `assetgen/matlib/bl.py`:
  1. `bl.export()` joins the static visual mesh nodes of a GLB per (parent, UV layer set) on COPIES (originals are
     unlinked for the export and restored: callers' object references stay valid, nothing for builders to change).
     Never joined: `export(path, keep_nodes=(...))` names, custom prop `keep_node`, names with '-' (Godot import
     suffixes, colliders), animated / constrained / bone-parented / instanced (shared mesh) / shape-keyed /
     modifier-carrying / parent-of-children nodes, names with a moving token (`bl.MOVING_TOKENS`: wheel, door, rotor,
     turret, hatch, lid, gate, cage, cable, lift, searchlight, beacon, light, lamp, pivot, socket...), any scene with
     an armature. Joined node name = `<largest part>_static`. `bl.JOIN = False` turns it off.
  2. `plan_auto`: auto-mapped flat colours fold to <= `AUTO_MAX_PLAIN_SMALL` = 3 plain surfaces when the asset's
     largest extent < 2 m (explicit `bl.surface` parts are never folded).
  Tested on scratch builds (sedan, hydrant, trash_bin, cone, oil_drum, gas_station, watchtower, research_trailer):
  builds pass, GLBs identical in node / surface count. **Finding: (1) saves ~0.** Counting VISUAL nodes only
  (`*-colonly` / `*-convcolonly` collider nodes are glTF mesh nodes but become CollisionShapes in Godot, no draws),
  only 5 GLBs in gen/ have >1 visual node (skeleton 16, ug_cage, ug_hatch: moving; soldier / scientist: skinned):
  potential 19 surfaces, all protected. perf's 1353 "surfaces" include colliders (885 visual today). (2) touches 5
  GLBs (-6 surfaces). The draws come from materials per visual node (C20), i.e. lever (3).
  (3) texture-array refactor NOT done: one Texture2DArray needs one map size: at 2048 (density targets) 40 sets x
  ~11 MB = ~450 MB VRAM; at 1024 the C23 density floor fails again for rock / hero paint; plus per-layer params
  table, masked twins, glass/fluid/cutout split and a full GLB rebuild: not safe inside this milestone with gates.
  Cheaper levers for orchestrator / perf: Moon shadow casting off for small dressing (shadow pass 498 draws), or
  GeometryInstance3D visibility ranges on dressing.
- materials gate fix (coordinator / roll-misc REQUESTS: library): `godot/core/matlib/matlib.gd` remap_scene reuses one
  masked twin per (GLB, material) per call (`twins` dict). import_hook --reimport + godot --import: gate 8 PASS
  (matlib_shared fixed on body/scientist, body/soldier, mines/ug_cage, mines/ug_hatch).
- REQUESTS: metrics
  1. `measure.effective_maps` should apply the new roughness knob like the shader: r = (rough_mid + (orm.g - rough_mid)
     x rough_spread) x rough_mul (both in matlib.json variants, derived by the build). Until then asset-level J1
     roughness std / p50 is measured without it.
  2. octave band checks: count only bands with >= 4 cycles per tile (2-6 FFT bins measure tile / capture size; the
     refs' noise floor there is 0 dex) and <= max(map Nyquist, 427 c/m detail Nyquist) (resolution is the density
     check's job; 1024 / 2048 c/m bands need 2-4k px/m). `assetgen/matlib/j1.py` reports those as INFO.
- REQUESTS: refs - rock category: canyon walls vs riverbed / flat rock scans (rock* still FAIL every band at 0.5 normal
  strength); bone (2 refs), charred (1) ranges are degenerate; fabric refs are flat weaves (our fabric is quilted).
- DONE 2026-12-18. J1 per library variant (`python -m assetgen.matlib.j1`, refs for 25 categories): 6/57 variants
  without a FAIL before -> 36/57 after; remaining 21 justified in
  `godot/labs/material_lab/results/2026-12-18-judge/README.md` (+ table.md, j1_before_refs / j1_after json+md, Godot
  swatch sheets se_after/ v2_after/, lab_gpu/). Library VRAM 176 -> 208 MB (rock, rock_strata, asphalt_cracked,
  lab_tiles at 2048). GPU: production lab step 8 1.51/1.56 -> 1.49/1.53 ms (no cost). Code: `assetgen/matlib/
  conform.py` (new: binary metal, albedo knee, contrast / roughness / normal-strength / detail fits from refs),
  cc0.py (2K sets, peel rework, rock stored x4, ORM 4:4:4), build.py (new detail normal, derived constants), texgen.py
  (canvas, shingles), registry.py (tiles, variants), surface.gdshaderinc (rough_spread / rough_mid, metal under dirt),
  render_views.py preview parity (per-variant detail_normal_k, roughness spread, metal under dirt), SKILL.md.
  Gates: `--only import,materials` PASS; full run PASS (0 failing, 3 / 6 WARN pre-existing). GLBs not rebuilt.
  Visual notes for rollout: bare steel is now metal 1 (dark under a dark sky, correct PBR); white paint caps at sRGB
  ~217 (was 234); rock renders ~1.5x brighter, contrast fitted to refs.
