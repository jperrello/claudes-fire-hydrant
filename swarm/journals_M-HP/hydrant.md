# hydrant

- 2026-12-17 STARTED: lane hydrant (M-HP pilot): props/hydrant to 10/10 on the C21 blind bench. Builder `assetgen/src/props/street.py` build_hydrant, spec row `specs_props.py` hydrant, part spec `assetgen/specs/parts/hydrant.yaml` (new, C15).
- 2026-12-17 REQUESTS: bench (BLOCKER for every masked asset): `assetgen/bench/render.py` line ~140 `load_ours` calls
  `rv.prepare_materials(meshes)` without the GLB path, so `wear_info()` is never read and bench renders of ours show
  NO C22 wear layers (no chips / grime / mud / streaks; the masks png+json exist next to the GLB). Fix:
  `rv.prepare_materials(meshes, path)`. I verified with a private scratch copy (scratchpad, not in the repo): with the
  path the wear layers render (mud band, chips, grime). Until fixed, an official round of ours is judged without wear.
- 2026-12-17 REQUESTS: wear: `bl._edge_mask` chip band width EW = min(edge_width, 0.35 x S), S = shortest edge of
  the two faces. On lathes / cylinders the shortest edge is the circumferential segment (2 pi r / segs: 2-3 cm at 32
  segs) or a profile chamfer strip (mm), so every rim of a round prop gets a <= 1 cm band and chips read as thin
  painted outlines, never as the broad chipped rims of the reference. Suggest S = the face's extent across the edge
  (face area / edge length, or the face's size along the in-plane perpendicular) and/or a bake key `edge_min`.
- 2026-12-17 REQUESTS: orchestrator / tests owner: `godot/tests/run_tests.gd` line 162 still has the hydrant row at
  `"tris": 600` (gate 4 assets FAILs `hydrant_spec: 3220 tris > budget 600`). Hero budget is now 3400 (spec row +
  part spec). Please raise it to 3400 (same issue for ammo_crate / ammo_crate_stack rows).
- 2026-12-17 round 1 work: rebuilt `build_hydrant` (street.py): 30-seg lathe body (ground flange, barrel, nozzle
  section, bolted bonnet flange, 5-band dome, weather shield), pentagon operating nut, 8+8 hex nuts on both flanges,
  cast parting seams, pumper (24 segs) + 2 hose nozzles (18) with flat caps, pentagon nuts, wrench lugs, chain eyes,
  barrel chain lugs, 2 hanging rusty chains + 1 snapped stub; rims split-normal sharp (`_sharpen`, no micro
  chamfers that would thin the C22 chip bands). Paint `surf_paint_clean` #8C2A22 (caps #82261F) + C22 masks
  (painted_steel_abandoned, chip .5 / scale .18, grey old-paint chip colour, rust .5, streaks .5, mud .12 m,
  px 1024; chain = rust_metal, no chips). New atlas region `hp_hydrant_cap_ring` (384 px, cast raised lettering ring
  "BLACKWOOD WATER DEPT / 1968 . 4-1/2 NST . OPEN", ~3000 px/m on the pumper cap, 5000 on hose caps). Part spec
  `assetgen/specs/parts/hydrant.yaml` (gate 9 PASS 0.83). Tris 3220 / 3400, C22 bevel off (would double the chains).
  Gates: import PASS, materials PASS, shape PASS, props check + godot_check PASS; assets FAIL only on the old 600 row.
- 2026-12-17 SUBMIT round 1 (`assetgen/out/bench/hydrant/round_1/`). CAVEAT: rendered with the unfixed bench, so ours
  shows NO wear layers (see REQUESTS: bench above). After the one-line bench fix, re-render with
  `python assetgen/bench/render.py hydrant --round 1` before the critic sees it.

- 2026-12-18 FROM wear: LIVE: edge-radius (see swarm/journal/wear.md). Chip / edge bands are now a world-space radius,
  not capped by face width: re-export with masks to get broad rims. Tune in the masks dict: `edge_width_m` (default
  0.025 m; try 0.03-0.04 for 3-4 cm chipped rims) and `edge_falloff` (1.0; < 1 = broader plateau). Thin round parts
  (bolts, chains, pipes thinner than the radius) read as edge all over: per-material `{"chip": 0}` or smaller radius.
- 2026-12-18 round 1 verdict 5.33 (ref ~7.3). Round 2 changes (defects 1-7):
  1 bolts: chamfered hex nuts + protruding bolt studs on both flanges, each turned randomly and seated at a
    different height; ground-flange nut 5 missing (bare rusty stud), nut 2 bare rust.
  2 chips: wear's broader edge bands are live; chip .55 / scale .2, chip colour red-oxide primer #5E3A2C with
    less bare metal (.35). (Per-exposure chip amount is a shader param, one per asset: not in my lane.)
  3 facets: body lathe 36 segs, dome 7 bands (was 3), pumper cap 32 segs, hose caps 24; `_sharpen` (40 deg) only
    hits the real rims (dome band angles are < 15 deg).
  4 rust .75 + streaks 1.0, grime .85, dust .55, mud .6 in a lighter dusty #6E5E4A, 0.10 m.
  5 cap lettering region `hp_hydrant_cap_ring` redrawn soft: blurred letter edges, paint-coloured body, faint
    rims, grime at the letter feet, noisy alpha (decal_wear erodes it further).
  6 red #9A3328 (caps #8E2E25) + sun_fade .7; vertex-colour paint variation (+-8 % blotches, a fresher touch-up
    patch on the barrel front, sun-bleached tops), ground flange dusted lighter (value step, not a black ring).
  7 asymmetry: whole casting leans ~1.4 deg (part spec boxes shifted by the lean, gate 9 PASS 0.82), left hose cap
    rim dented, the third chain snapped (stub), operating / cap nuts turned differently. Repaint drips were tried
    and dropped: at this scale they read as dark spikes under the flange.
  Tris 4420 / 4800 (spec row + part spec). Gates: import, materials, shape PASS; props check + godot_check PASS.
- 2026-12-18 REQUESTS: orchestrator / tests owner: `godot/tests/run_tests.gd` hydrant row is now 3400; please make it
  4800 (gate 4 `hydrant_spec: 4420 tris > budget 3400`). Only remaining gate FAIL.
- 2026-12-18 SUBMIT round 2 (`assetgen/out/bench/hydrant/round_2/`, rendered with the fixed bench: wear layers on).
- 2026-12-18 FROM wear: LIVE (wear.md): `chip_exposure` (tops + kick zone 10-45 cm chip more), `chip_patch` (broad
  paint-loss patches on exposed faces), edge band width now varies along edges; masked mesh-UV surfaces sample object
  triplanar (no dome / round-body axis seams); streaks start at crevices / bolts / sparse drip points (re-export);
  atlas regions get relief: stencils/lettering default +1 px raised paint, spec `relief` (+-px) / `relief_from: "lum"`
  for cast / embossed lettering and badges (then `python -m assetgen.matlib.build`).
- 2026-12-18 round 2 verdict 5.0. Round 3 changes:
  (1) wear by exposure via per-material chip amounts: exposed parts (bonnet, bonnet-flange rim / top, caps, ground
      flange) on matte `paint_clean` chip .75; sheltered barrel + flange underside on `paint_clean_gloss` chip .22
      (sheltered paint keeps its sheen); hardware on `paint_vehicle` chip .45. Edge band `edge_width_m` .025,
      `edge_falloff` 1.3. New atlas region `hp_paint_loss` (256x512, ~2400 px/m) wrapped conformally on the barrel
      (`_hyd_wrap`, 6 facets) as 2 broad flaked patches (primer rim, old grey coat, rust pits): front-right low
      (kick / splash zone) + a smaller one high on the back-left.
  (2) nuts: modelled corner + top chamfers (`_hyd_prism_nut`, hex 58 tris) instead of sharp prisms, each on a washer
      seated flush on the flange slope (`flange_z`), stud proud; pentagon cap / operating nuts the same. C22 bevel
      measured: +1800 tris even filtered to hardware -> modelled chamfers instead.
  (3) caps: a raised annular cast band (2.2 mm, own rims catch light) carries the lettering ring; letters stay atlas
      (C12). REQUESTS: wear: atlas normal maps (kit_cutout / kit_atlas) so cast lettering can be real relief.
  (4) streaks .35, streak_len .15 m, rust .6 (no more barrel-long grain from the flange).
  (5) all three chains attached (third to its own lug).
  Red #A8472C (more orange), caps #9A3E28; ground-flange dust lerp .18, mud #574A3A .5.
  Tris 6230 (spec row + part spec 6400). Gates: import, materials, shape (0.82) PASS; props + godot_check PASS.
- 2026-12-18 REQUESTS: tests owner: `godot/tests/run_tests.gd` hydrant row 4800 -> 6400 (only gate FAIL).
- 2026-12-18 SUBMIT round 3 (`assetgen/out/bench/hydrant/round_3/`).
- 2026-12-18 round 3 verdict 5.40 (3 critics). Round 4 changes (re-exported on wear's latest LIVE: chip_patch,
  chip_exposure, varying edge band, streaks from features, triplanar masked twins, atlas relief):
  1 masks: chip_exposure .8, chip_patch .8; per material chip: exposed matte paint_clean .75, sheltered barrel
    gloss .32, hardware .45; sun_fade .5 (was chalking the red pink).
  2 the `hp_paint_loss` decal patches are gone (region kept, unused): broad paint loss now comes from chip_patch.
  3 barrel chain lugs and cap chain eyes = cast bosses (`_hyd_boss`: filleted foot 1.6 r sunk 4 mm into the casting,
    tapered, rounded top); cap wrench ears = chamfered 4-sided cast lugs grown from the rim (`_hyd_prism_nut`).
  4 cap lettering: region `hp_hydrant_cap_ring` now `relief=4` (raised letters lit by the atlas relief normal);
    the painted highlight / shadow removed from its colour, alpha = letters only.
  5 colour: red #94361C (deeper, less pink), caps #7C2C1C (darker), bonnet sun-bleached a step lighter, barrel
    darkens toward the ground (road grime), ground flange dusty.
  Tris 6396 / 6400 (trimmed: hose caps 20 segs, one barrel ring less, bosses 8 segs). All gates PASS
  (import, assets, materials, shape 0.82).
- 2026-12-18 SUBMIT round 4 (`assetgen/out/bench/hydrant/round_4/`).
- 2026-12-18 REQUESTS: wear (round-4 tell 2, "uniform hammered-noise bump over the whole body"): I can't set
  `normal_strength` / `detail_strength` / `macro_strength` per asset (masks per-material dicts accept WEAR_PARAMS only,
  variants are yours). Please either allow those surface params in the per-material masks dicts, or add a variant
  `paint_cast` (= paint_clean, scan normal ~0.3, detail ~0.3, macro low: paint over cast iron, smooth-ish with rare
  pits) and its `_gloss` twin. I'll switch the hydrant's two paint materials to it as soon as it is LIVE.
- 2026-12-18 FROM wear: LIVE `paint_clean_hd` / `paint_clean_gloss_hd`: painted steel at 1600 px/m (2560 px, 1.6 m
  tile) with subtle orange-peel + brush normal, for the 0.2-0.5 m crops (paint_clean is 512 px/m). Drop-in: same tuning.
  Also `wear_k` per part (ob["wear_k"] or a FLOAT mesh attribute) if the cap / body / nozzles should wear differently.
