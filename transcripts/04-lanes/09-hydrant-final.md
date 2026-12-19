# Lane hydrant-final (hydrant fixes)

## User / orchestrator

You are lane **hydrant-final** in the game2 swarm (repo game2, Windows, Git Bash; Blender "C:\Program Files\Blender Foundation\Blender 5.1\blender.exe"; Godot ~\Downloads\Godot_v4.6.3-stable_win64.exe\Godot_v4.6.3-stable_win64_console.exe). Read CLAUDE.md, swarm/blackboard.md (C23), swarm/journal/j1-closeout.md, library.md, metrics.md, assetgen/out/judge/hydrant/measure.md (just measured), assetgen/out/judge/hydrant/round_2/report.md (critic defects on ours). Load the `materials` and `assetqa` skills. All other lanes are finished; you own: assetgen/matlib/**, godot/core/matlib/**, godot/assets/gen/matlib/**, assetgen/src/props/specs_props.py (hydrant row only), assetgen/src/props/street.py (hydrant builder only), swarm/journal/hydrant-final.md.

Fix, in this order, measuring after each with `python -m assetgen.judge.measure hydrant`:
1. Regression: `normal.detail_share` on paint_clean / paint_clean_gloss / paint_vehicle / rust_metal is now 0.86-0.96 (it was 0.20 after the library lane; the j1-closeout per-octave NORMAL_EQ lowered the scans' own energy in the 128 c/m band so the shared 0.6 m 'stucco' detail normal dominates again). Make the shared detail layer's weight relative to each surface's equalised scan energy (or exclude that band from the equaliser) so detail_share <= ~0.25 on every surface again, without breaking J1 for other surfaces: rerun the library J1 runner (`python -m assetgen.matlib.j1`, see j1-closeout journal) and keep 57/57 non-FAIL.
2. FAIL: surf_paint_vehicle roughness.hist_w1 0.0588 (and swd.roughness WARN): conform its roughness distribution to its reference category like conform.py does for others.
3. Critic defects on ours (round 2): "uniform pitting strength over every surface" (= the paint normal / detail layer: should be solved by 1, verify on a swatch: python assetgen/bench/render.py --swatch paint_clean) and "chips on open faces instead of edges": the hydrant's spec masks (specs_props.py "hydrant": chip_exposure .8, chip_patch .8) put broad loss patches on exposed faces; move wear to edges/rims/bolts and the kick zone (lower chip_patch/exposure, keep edge_width_m ~0.015 per the refs' measured ~15 mm band, chips 2-10 mm), grime in crevices and at the base. Also any faceting visible on the nozzle caps / bonnet rims (smooth shading/weighted normals; segment counts within the 6400 tris budget).
4. Rebuild: `bash assetgen/build_props.sh --only hydrant --no-render`, matlib build, godot --import (on .godot lock wait/retry; never delete .godot/), then `python harness/run.py` full must PASS.
Done = `measure hydrant` has 0 FAIL, library J1 57/57 non-FAIL, harness PASS. Do NOT render bench rounds or run critics (the orchestrator does). Journal DONE with the before/after measure numbers. Reply ≤120 words.

**tool call:** Skill

```
{
 "skill": "materials"
}
```

<details><summary>result: Skill</summary>

```
Launching skill: materials
```

</details>

## User / orchestrator

Base directory for this skill: game2\.claude\skills\materials

# game2 materials (contracts C12 + C20)

**C20 (M-SE): surface everywhere.** Every visible opaque face of every asset is on a `surf_*` library material: a
scanned / procedural surface with its own normal + roughness, the part's colour as a tint over a light base. Flat
colour (a `kit_atlas` grid cell) is no longer a shippable state for any face of any size: gate 8 `c20_flat` FAILs it.
Allowed exceptions: atlas regions (`bl.panel` lettering, stripes, signs, badges on `kit_atlas` / `kit_cutout`),
emissive FX parts (named materials) and true transparents (prefer `glass_dirty`).

**Rule: detail is pixels, not triangles.** Never model stripes, lettering, stencils, panel lines, grime or
signs out of geometry, and never give each colour its own material. Every material comes from one shared
library, so a prop costs 1-3 draw calls and every texture exists once in memory.

Evidence for every rule here: `godot/labs/material_lab/README.md` (measured screenshots + GPU times). Re-run the
lab before changing a shader or adding a layer.

## Pieces
| what | where |
|---|---|
| registry (surfaces, variants, atlas grid) | `assetgen/matlib/registry.py` |
| atlas regions (lettering, stripes, signs) | `assetgen/matlib/decals/<lane>.py`, one file per lane, append-only |
| scanned CC0 sets (ambientCG ids) | `assetgen/matlib/cc0.py` |
| procedural generators | `assetgen/matlib/texgen.py` |
| build (textures, atlas, .tres, manifest) | `python -m assetgen.matlib.build` (repo root; idempotent, locked) |
| Blender helpers | `assetgen/matlib/bl.py` (`panel`, `surface`, `convert`, `export`) |
| shaders | `godot/core/matlib/surface*.gdshader` (+ `surface.gdshaderinc`), `kit*.gdshader` |
| runtime API | `godot/core/matlib/matlib.gd` (`const MatLib := preload("res://core/matlib/matlib.gd")`) |
| import hook | `godot/core/matlib/matlib_import.gd`; `python -m assetgen.matlib.import_hook` |
| outputs | `godot/assets/gen/matlib/` (never hand-edit) |
| gate | `python harness/run.py --only materials` (gate 8) |

## Which tool for which job
| you want | use |
|---|---|
| a big painted panel (bus / car body, tanker, army olive, roof sheet) | `bl.surface("paint_vehicle")` / `"paint_worn"` + the paint colour in the face colour attribute (white base; `painted_metal` is mostly rust) |
| any part (paint, plastic, rubber, steel, cloth, wood, bone, crystal...) | give it the physically right surface: `bl.surface("plastic")` etc., colour in the face colour (= tint over the light base). Painted steel -> `paint_worn` / `paint_vehicle`; bare steel -> `steel` / `steel_dirty`; tyres, hoses, seals -> `rubber`; housings, cones, bins -> `plastic` / `plastic_worn`; sleeping bags, bedrolls, padding -> `fabric`; clothing, tents -> `cloth` / `canvas_*`; wood -> `timber` / `wood_*`; crystals -> `crystal` / `crystal_glow`; bones -> `bone`; seats, straps -> `leather` |
| a part you forgot | `bl.convert()` auto-maps every remaining flat-colour material to a surface (`bl.AUTO_KEYWORDS` on the material name's words, then metal / darkness / saturation; colour kept as a tint matched to the scan's mean) and prints `C20 auto-mapped N faces: name->variant`. That is a floor, not the goal: map them explicitly |
| glass (windows, tank glass, screens) | `bl.surface("glass_dirty")`: transparent with grime / smudges / rain runs; glass colour = face colour |
| stripes, lettering, a sign face, a badge, stencil | an atlas region + `bl.panel(kit, "<region>", center, (w, h), xf=..., repeat=n)`; transparent regions (`alpha=True`) automatically use `kit_cutout` |
| a big surface (wall, floor, roof, deck, tarp > ~4 m2) | a tiling surface: material `bl.surface("brick")` etc.; `convert()` gives it metre box-UVs |
| rock / cliffs / terrain | triplanar: `surf_rock_tri`, `surf_rock_strata_tri` (no UVs needed); in a custom shader, sample the same CC0 maps triplanar |
| "this road / floor area is dirt, mud, wet, dirtier" | runtime: `MatLib.apply(mesh, "surf_mud_world")`, `MatLib.patch(parent, "mud", xf, size)` (ragged edges), `MatLib.vary(gi, {"dirt": .6, "wet": .7, "tint": Color})` |
| oil, scorch, cracks, tire marks, puddles, leaves on any surface | `MatLib.decal(parent, "oil_stain", xf, Vector3(w, depth, l))` (Godot Decal, no geometry); `{"fade": 60}` adds distance fade |
| lane lines / crosswalks on a road | `MatLib.road_paint(parent, Terrain.road_curve(id), "lane_line_yellow", {"offset": 0.12, "dash": Vector2(3, 9)})`, `MatLib.crosswalk(parent, curve, at_m, road_w)`: decal segments, 0 draw calls, follow the relief (measured: no GPU cost within noise for 165 decals) |
| per-placement colour / wear | `MatLib.vary(gi, {"tint": Color, "wear": 0.5})` (instance uniforms; never duplicate materials per instance) |
| a glowing / animated part (lightbar, neon, window_lit, lamp_glow) | keep it a named emissive material: FX scripts find it by name; `convert()` keeps emissive + transparent materials automatically, `keep=(...)` keeps others |
| a glowing crystal | `bl.surface("crystal_glow")`: emission = face colour x tint, follows the inner cloud / fractures (`emission_mask`); pulse / dim per placement with `MatLib.vary(gi, {"glow": x})` |

## C22 wear masks (M-HP, opt-in per asset): where the wear goes
Tiling scans don't know edges, crevices or tops. `bl.convert(..., masks="painted_steel")` (preset, True or a dict)
bevels hard edges (1.5 cm, 2 segments, profile .5, never more than 20 % of a part's smallest face: no pillows) +
weighted normals, bakes per-asset masks (RGBA on UV2 `UVMasks`: AO, convex edge, cavity, rust-streak flow; height
above ground in the vertex alpha) and `bl.export` writes `<glb>_masks.png/.json`. The import hook gives each library
material of that asset a masked twin (`matlib/masked/*.tres`, `core/matlib/*_masked.gdshader`, layers in
`wear.gdshaderinc`): chips (primer + bare metal, breakup from `tex/wear_noise.png` x the scan), cavity grime, dust on
up faces, mud from the ground line, rust bloom + streaks, baked AO. Params / presets: `registry.WEAR_PARAMS`,
`WEAR_PRESETS`; bake keys `WEAR_BAKE_KEYS`; per placement `MatLib.vary(gi, {"chip", "grime", "dust", "rust", "mud",
"seed"})`; debug `wear_debug` 1..6. Paint on masked assets: `paint_clean` / `paint_clean_gloss` (no baked-in blotches).
`chip_exposure` (tops + kick zone), `chip_patch` (broad loss patches). Masked mesh-UV twins sample object triplanar
(no dome seams). Atlas regions: `relief` px (+/-) / `relief_from` ("alpha" | "lum") -> normal in kit shaders.
Chip band width = world radius `edge_width_m` (0.025; bake key, any face size / bevel / chamfer) + `edge_falloff`.
Tris: bevels cost 3-9x on boxy parts: pass `bevel={"max_tris": N}`. Also `sun_fade` (bleached pigment by sky exposure),
`decal_wear` (stencils erode with the paint). Pigments: dull, not toy (red #8C2A22, yellow #B98F1E, olive #4A5132).
Lettering: cutout alpha is an SDF (crisp + antialiased); resolution still matters: >= 2000 px/m for hero close-ups
(`bl.panel` warns under 1000). Glass: `fresnel_k`, `thickness`, `edge_tint`; fluid_glow: `depth_m`, `core_dark`. Cost + API: `swarm/journal/wear.md` "LIVE: masks";
evidence `godot/labs/material_lab/results/2026-12-17-wear/`. The review renderer previews the same layers.

## Workflow for an asset lane
1. Needs a new region? Add it to `assetgen/matlib/decals/<your lane>.py` (append; kinds: text, plate, stripes,
   diamond, badge, fn), then `python -m assetgen.matlib.build`. Need a new surface variant? Request it from the
   materials owner (lane core) in your journal (`REQUESTS: core`), or use an existing variant + `vary()`.
2. In the builder: `bl.surface(...)` for EVERY part (C20), `bl.panel(...)` for detail; delete the old geometry detail.
3. Export through `bl.convert(keep=...)` + `bl.export(path)` (props: spec `matlib=True`, `keep=(...)`).
4. New GLB file? After its first `godot --import`, run `python -m assetgen.matlib.import_hook`, import again.
5. Gates: identify parts with `"region:<name>"` markers (faces whose UVs show that region), not old material names
   (`bl.face_regions(me)` in Blender, see `assetgen/src/props/godot_check.gd` `_region_centroids` in Godot).
6. `python harness/run.py --only materials,assets` (0 `c20_flat` for your GLBs) and look at the six-view sheet
   (`python assetgen/render/views.py <glb>`): nothing may read as flat plastic from any side.

## Library contents (names are a contract: append, never rename)
Surfaces (`registry.SURFACES`, tile metres, mapping) and their scans (`cc0.SETS`, ambientCG CC0):
| surface | source | tile | mapping |
|---|---|---|---|
| rock / rock_strata | Rock035 / Rock030, 2048 px (M-JD) | 4 / 4 | tri |
| asphalt / dirt / gravel | Asphalt031 / Ground110 / Gravel043 | 2 / 2 / 2 | hex |
| concrete / brick | Concrete034 / Bricks097 | 2 / 2 | plain |
| corrugated / painted_metal / metal_plate | CorrugatedSteel005 / Metal064 / DiamondPlate008C | 2 / 2 / 0.5 (real ~3 cm lugs) | plain |
| rust_metal / wood_planks | Rust009 / Planks037A | 2 / 2 | hex / plain |
| canvas / tiles | procedural | 1 / 1.2 | plain |
| siding | WoodSiding009 (painted lap boards, light: recolour with tint) | 1.6 | plain |
| shingles | procedural 3-tab asphalt (no scan fits) | 2 | plain, slope UVs |
| plastic | Plastic004 relit near-white (fine vertical scuffs; colour = tint) | 1.5 | plain |
| rubber | Rubber004 (near-black, fine grain) | 1 | hex |
| steel | Metal055A (light brushed / scuffed bare steel) | 1.5 | plain |
| leather | Leather033A relit to a light warm base (colour = tint) | 0.8 | hex |
| fabric | Fabric048 (white quilted nylon, ~15 cm quilts) | 0.9 | plain |
| crystal / bone / glass | procedural: `texgen.surf_crystal` (tilted facets, fractures, cloud), `surf_bone` (porous), `surf_glass` (grime mask) | 1.2 / 0.6 / 2 | plain |
| grass_dry | Ground013 | 2 | hex |
| asphalt_cracked | Asphalt026A, 2048 px | 4 | plain |
| lab_tiles | Tiles040 (0.3 m vinyl), 2048 px | 2.4 | plain |
| paint / paint_clean | PaintedMetal012 (white paint, chips healed to light wear; colour = tint / face colour) | 1 (1024 px/m) | hex |

Variants (`surf_<variant>`, `_world`, `_tri`): rock, rock_strata, asphalt, asphalt_dirty, asphalt_wet, dirt, mud,
gravel, concrete, concrete_stained, brick, brick_sooty, corrugated, corrugated_rusty, painted_metal, rust_metal,
metal_plate, wood_planks, wood_weathered, canvas_olive, canvas_tan, tiles, tiles_dirty, **lawn_dead, siding,
roof_shingles, lab_floor, asphalt_cracked, asphalt_ash, timber, rock_ug, paint_worn, paint_vehicle** (M-V2; paint_* = painted steel in any colour, `painted_metal` = rusty; timber = lifted warm wood_planks, rock_ug = lifted purple-grey rock_strata for the underground),
cloth (M-PL, near-white woven), **plastic, plastic_worn, rubber, steel, steel_dirty, leather, bone, crystal,
crystal_glow, glass_dirty, fabric, fluid_glow, skin, hair, bark, bark_dead, charred, cardboard** (M-SE, C20; intended use per variant: `swarm/journal/core.md` "LIVE: variants").
Variant params: tint, dirt, dirt_color, wet, wear, albedo_mul, rough_mul, metal_mul, normal_strength, macro_strength,
detail_strength, tile_m, **rough_spread** (M-JD: roughness variance around `rough_mid` = the map's mean; 1 = scan), **fade** (sun-bleach), **emission** + **emission_mask** (glow; colour = vertex colour x tint),
**glass_alpha** (glass_dirty only). FX variants (`registry.FX_VARIANTS`: glass_dirty, crystal_glow, fluid_glow) are transparent /
emissive and don't count in the surface budget. Preview of the M-SE variants under even light:
`godot/labs/material_lab/results/2026-12-17-se/se_variants.png`.

Ground decals (`MatLib.decal` kinds): oil_stain, dirt_patch, scorch, puddle, cracks, tire_marks, leaves,
lane_line_white, lane_line_yellow (64 x 1024, tileable along Z), crosswalk (bars along Z = direction of travel).

## C23 J1: every surface is measured against CC0 scans (M-JD, lane library)
`python -m assetgen.matlib.j1` measures every variant (maps x shader multipliers, + detail normal, + pigment paths)
against `assetgen/judge/refs/stats/<category>.json`; results + justified remaining FAILs:
`godot/labs/material_lab/results/2026-12-18-judge/`. The build enforces it (`assetgen/matlib/conform.py`):
- metallic is binary in every map (painted / rusted classes 0, chips only < 3 %); metal texels >= 0.52 linear.
  `metal_mul` between 0 and 1 makes grey metal (FAIL): use 0 (rust is dielectric) or 1. Bare steel is metal 1 and
  reflects its surroundings (dark under a dark sky): that is correct, don't damp it. Dirt (`dirt`) drops metal.
- dielectric albedo 30-240 sRGB for every variant of a surface (a soft knee on the stored map: the darkest
  tint x albedo_mul x wet sets the floor). Paint-colour bases (paint*, plastic) hold the floor for the skill's darkest
  pigments; a near-black face colour (#202020) on them still FAILs at asset level: use a darker surface instead.
  A new dark variant tint lifts the shared map for every variant: prefer albedo_mul / a lighter tint.
- albedo contrast, roughness median / spread and normal octave bands are fitted to the category P10-P90 at build:
  `rough_mid`, `rough_spread`, `rough_mul` (only where the registry sets none), `normal_strength` (0.5-2.0, only where
  the registry sets none), `detail_normal_k` are DERIVED (matlib.json variants); an explicit registry value wins.
- the shared detail normal is red noise above 128 c/m (no mm bump): its weight fills bands up to the refs' median,
  never above (the "stucco" / "hammered paint" defect). Texel density >= 512 px/m on every surface, 1024 on paints.
- after changing a scan, generator or variant: `python -m assetgen.matlib.build --force`, then `python -m
  assetgen.matlib.j1 --tag <t>` (refs categories with stats change the derived constants: rebuild when refs change).
- j1-closeout (57/57 variants without a FAIL): reference categories match what the surface IS (cliff_rock, diamond_plate,
  wood_siding, fabric_quilted, mud_wet / asphalt_wet for the wet variants: `fetch_refs.py` SEL / SURFACE_CAT /
  VARIANT_CAT). A new surface gets a category whose scans are the same physical thing, never the nearest flat one.
- metrics rules: bands < 4 cycles per tile or above the resolvable limit are INFO (refs vote only on bands they resolve);
  `normal.total` is band-limited to what our map measures; < 6 refs in a category -> distribution checks INFO,
  absolute checks decide; `proxy` categories (glass) cap distribution FAILs at WARN.
- stored-normal fixes in the build (`conform.shape_normal`): `NORMAL_SLOPE_KNEE` (rock: near-vertical texel spikes),
  `NORMAL_EQ` (per-octave equaliser toward the refs when one normal_strength cannot fit low and high bands at once).
  Prefer these over widening the 0.5-2.0 strength clamp. Evidence: `results/2026-12-18-judge/closeout_swatches.png`.

## Budgets (gate 8)
- Draw calls = surfaces per mesh NODE (perf, M-JD). `bl.export` joins static visual nodes per parent on copies (keep
  movers apart: `export(path, keep_nodes=(...))`, custom prop `keep_node`, or a moving word in the name, see
  `bl.MOVING_TOKENS`); auto-mapped colours fold to <= 3 plain surfaces on assets < 2 m. Fewer materials per part is the
  only real lever: map parts that read the same onto one surface.
- Converted GLB: <= 6 plain (non-FX) surfaces (C20.5, was 3). Merge parts that read the same onto one surface;
  every library material stays one shared resource. Over: FAIL. `convert()` merges auto-mapped leftovers to fit.
- `c20_flat`: a GLB whose flat kit_atlas grid faces exceed 0.5 % of its visible area (downward faces ignored): FAIL.
  Supersedes the old c12_flat 4 m2 / `MAX_KIT_FACE_M2` rule.
- Legacy GLB (not built on the library): WARN. Gate 8 lists legacy GLBs per dir and per owning lane
  (`surfaces_<dir>`, `legacy_total`); M-V2 target is 0.
- All library textures VRAM-compressed + mipmapped; library materials shared (one resource), never copied.

## Traps (each one cost us a bug)
- Data textures (detail, ORM, masks, grime) are NOT `source_color`: a 0.5-centred map gets sRGB-decoded to 0.21.
- Stochastic hex tiling scrambles textures with big features or a direction (rock cracks, concrete forms):
  use it only for asphalt, dirt, gravel, rust (registry mapping "hex").
- Very dark scans vanish at night: lift with `albedo_mul` in the variant, not by editing the texture.
- Bare-metal parts of a scan (metal ~1) go black at night (nothing to reflect): damp them with `metal_mul`.
- Coloured materials need a light base: tint and vertex colour only multiply (yellow on rust = brown). Dark scans
  (rubber, rust, rock, wood) take only a tint: leave their face colour white-ish (the auto map clamps it for you).
- Library vertex colour is sRGB-encoded; legacy (kept) materials still use linear vertex colour. `convert()`
  handles both; don't hand-write vertex colours on library faces except white.
- Python `hash()` is salted per process: seed generators with `zlib.crc32`.
- A shader that fails to compile makes Godot drop every param of materials saved meanwhile (masked twins written by
  the import hook lose their textures): fix the shader, then reimport the GLBs. Never name a float like a sampler
  (`detail_normal` is the texture; the weight is `detail_normal_k`).
- Shared layers multiply on every material: the shared detail normal at full strength read as one stucco bump on
  paint, wood and metal alike (M-HP critics). Since M-JD its per-variant weight is derived by the build from the refs;
  don't hand-set `detail_normal_k` unless J1 says so; character comes from each scan.
- JPEG chroma subsampling bleeds the ORM metal channel (diamond plate came out 20 % grey metal): ORM maps are saved
  4:4:4 (`subsampling=0`).
- Atlas regions are sticky: never rename / resize a region in place (it moves); add a new one.
- Blender 5 bmesh UVs: `loop[uv_layer].uv = (u, v)`.
- Crystal faces get V along their longest edge (`registry.AXIS_UV_SURFACES`) so striations follow tilted spikes;
  colour zoning (dark root, clear tip) goes in the vertex colour, not the tiling texture.
- Directional surfaces on sloped faces: box UVs follow world axes, so shingle courses would run up a roof whose
  eave is along Y. Surfaces in `registry.SLOPE_UV_SURFACES` (shingles) get slope UVs in `bl.convert` instead.
- Godot front faces are clockwise: a SurfaceTool quad wound CCW renders its dark back face (looks like "the
  texture is black at night"). Check winding before blaming the material.
- Decals count against Godot's 512 clustered elements per view (with lights and probes): give long runs of decals
  a distance fade (`road_paint` does, 60 m).
- The atlas is 4096 (M-V2); UVs are px / size, read it from `matlib.json`, never hard-code it.

**tool call:** Skill

```
{
 "skill": "assetqa"
}
```

<details><summary>result: Skill</summary>

```
Launching skill: assetqa
```

</details>

## User / orchestrator

Base directory for this skill: game2\.claude\skills\assetqa

# game2 asset shape QA (contract C15, gate 9)

**Rule: blockout first, detail second, and the detail must stay inside the blockout.** Every asset gets a part spec:
a handful of named primitives (boxes, cylinders, cones, ellipsoids, wedges) that give its proportions. You review
the blockout before you model anything; the shape gate then scores every rebuilt GLB against it (voxel IoU) and
names the part that drifted and which way. This is the coarse-to-fine workflow of Lin et al. 2020
("Modeling 3D Shapes by Reinforcement Learning", `papers/3D models ml.pdf`): fit primitives, then refine, scored
by global IoU + per-part IoU.

Load the `materials` skill too: shape QA says nothing about textures, and C12 still rules (detail is texture).

**Shape is not quality.** Gate 9 and the six-view rubric (`assetgen/review/RUBRIC.md`, gate 10) check shape and
compliance only. Whether an asset *looks* good is judged by contract C23 and nothing else: J1 measurements
(`python -m assetgen.judge.measure <asset>`), a bench round (`python assetgen/bench/render.py <asset> --round N`), J3
blind pairwise against a professional ladder (`python -m assetgen.judge.pairwise.make` / `score <asset> --round N`,
protocol `assetgen/judge/pairwise/CRITIC.md`, critics are fresh agents that never built the asset), J4 human
calibration (`site/calibrate/index.html`), gate 13 `--only judge`. Never self-grade quality. 10/10 = all J1 PASS and
ladder position S >= 9.5 with CI low >= 9. A geometry change for quality is still a shape change: spec first, then C23.

## Pieces
| what | where |
|---|---|
| part specs (one per asset) | `assetgen/specs/parts/<asset>.yaml` |
| spec loader / validator | `assetgen/qa/spec.py` (format in its docstring) |
| scorer (numpy only; system Python or Blender) | `assetgen/qa/shape.py` |
| GLB reader / writer | `assetgen/qa/glb.py` |
| two-stage build | `assetgen/qa/stage.py --stage blockout` / `--stage detail` |
| greedy tuner (virtual expert) | `assetgen/qa/tune.py` (+ `_tune_worker.py`, runs in Blender) |
| builder knob hook | `assetgen/qa/params.py` (`tuned()`, `TUNE` tables in builder modules) |
| gate 9 | `harness/gates/shape.py` (`python harness/run.py --only shape`) |
| outputs (scratch, never shipped) | `assetgen/qa/out/{blockout,detail,shape,tune}/` |

## 1. Write the part spec (C15)
`assetgen/specs/parts/<asset>.yaml`. Blender axes, metres, +Z up, **front = -Y**, origin at the ground contact.
```yaml
asset: gas_pump
family: civil                 # vehicle | civil | military | nature | character | ... (picks thresholds)
glb: godot/assets/gen/props/gas_pump.glb      # (`output:` also accepted: skeleton.yaml's key)
builder: assetgen/src/props/civil.py          # module with BUILDERS[asset] (+ TUNE[asset] for the tuner)
size: [0.62, 0.50, 1.81]      # overall extent x y z (blockout warns if the parts disagree by > 8 %)
tri_budget: 800
front: -Y
parts:
  Base:   {parent: null, bbox: {x: [-0.31, 0.31], y: [-0.25, 0.25], z: [0.00, 0.12]}}
  Body:   {parent: Base, bbox: {x: [-0.24, 0.24], y: [-0.18, 0.18], z: [0.12, 1.26]}}
  Head:   {parent: Body, bbox: {x: [-0.25, 0.25], y: [-0.17, 0.17], z: [1.15, 1.65]}, prim: cyl, axis: y}
  Globe:  {parent: Head, bbox: {x: [-0.13, 0.13], y: [-0.075, 0.075], z: [1.56, 1.81]}, prim: ellipsoid}
  Wheel_L: {bbox: ..., prim: cyl, axis: x}
  Wheel_R: {mirror_of: Wheel_L}            # x-mirrored copy (bbox, pivot, prim)
```
Per part: `bbox` as `{x: [min, max], y: ..., z: ...}` (skeleton.yaml style; min < max or the spec FAILs) or
`[[x0, y0, z0], [x1, y1, z1]]` or `center:` + `size:`. `prim` is inscribed in the bbox: `box` (default), `cyl`
(`axis` = its length axis), `cone` (tip toward +`axis`; `-z` = tip down), `ellipsoid`, `wedge` (triangular prism,
ridge along `axis` x or y, apex up; roofs, tents). Optional: `parent`, `pivot` (kept, not scored), `weight` (0 =
listed, not scored), `gate: false` (scored and shown, but never the worst-part verdict: thin silhouette members
such as a lamp arm), `node` (GLB node name, if the GLB has one node per part). A part with no box bbox (e.g.
skeleton.yaml's root `"whole body ..."` string) is a group node: kept for the hierarchy, not scored.
Top-level options: `res` (voxels on the longest side, default 96; auto-refined so the thinnest part spans 4 voxels,
capped at 700k cells), `ground: bottom | none` (bottom: the lowest point closes open-bottomed meshes; `none` for
hanging assets), `shape: {global_fail, global_warn, part_fail, part_warn}` threshold override,
`extends: <path>` (merge a base spec; this file's keys and per-part keys win).

**skeleton.yaml compatibility (C1):** `assetgen/specs/skeleton.yaml` loads as-is (same keys). The C15 file
`assetgen/specs/parts/skeleton.yaml` is just `extends: assetgen/specs/skeleton.yaml` + `family: character` +
primitive hints per part. No converter needed.

**How to choose parts.** 2 to ~15 parts that carry the silhouette (body, cab, wheels, roof, crown, trunk, limbs),
not details (handles, bolts, decals: those are texture or stray detail). Follow curves with 2-3 boxes (a lamp
arm) rather than one big diagonal box. Thin members (hoses, wires, ropes) don't get a part: they cost IoU and add
nothing to proportions. Write the numbers from real-world references / the asset brief, not from the mesh you
already have: the spec is the target.

## 2. Blockout stage (proportion review, before any detail)
```
python assetgen/qa/stage.py --stage blockout --only gas_pump      # or no --only: every spec
```
Pure Python, < 1 s per asset, no Blender. Writes `assetgen/qa/out/blockout/<asset>.glb` (one named node per
part; open it in Blender / Godot) and `<asset>.png` (front | side from +X | top, one colour per part), prints the
overall extent vs spec `size` and each part's dimensions. Check against references and the 1.8 m player. Also
prints a **self-check IoU** (the blockout scored against its own spec, 0.90-0.98): that is the scorer's own
discretisation bias, the ceiling a perfect build reaches.

Then write / change the builder (detail stage):
```
python assetgen/qa/stage.py --stage detail --only gas_pump    # props builders: builds into assetgen/qa/out/detail/
```
It runs the real builder into a scratch dir (never the shipped GLB), scores it and writes the overlay
`assetgen/qa/out/detail/<asset>.png`: **grey** = built and spec agree, **blue** = spec volume the build misses,
**red** = built volume outside the spec, coloured outlines = part boxes. Ship with the normal build script
(`bash assetgen/build_props.sh --only <asset>` etc.).

## 3. Scorer
```
python assetgen/qa/shape.py <asset> [<asset> ...] | --all  [--png] [--json] [--glb other.glb] [--res N]
```
Per asset: `PASS|WARN|FAIL <asset>: global IoU, mean part IoU, worst part + direction`, then every part sorted
worst first, e.g. `Fender_L IoU 0.32 fill 0.66  z+ 0.37 m over` (built geometry attributed to that part sticks out
0.37 m above the part's top) / `Sign IoU 0.01  z+ 0.69 m short` (it stops 0.69 m below the top) /
`hollow / thin: built fills 23% of the part` (faces fit, but the volume is mostly empty: a tube in a box) /
`missing: no geometry near this part`.

How it works: the GLB (colliders `-convcolonly` skipped) is voxelised at 2x resolution: triangles are point-sampled
into surface voxels, then solid = a 3-axis span carve (a voxel is inside if the X, Y and Z lines through it hit
surface on both sides; the ground closes Z lines), boundary voxels weigh 0.5, averaged down to fractional
occupancy. Spec primitives are supersampled the same way. Global IoU = built vs the union of parts.
Per part, every sample point is attributed: by GLB node if the GLB has a mesh node per part (skeleton), else by
**mesh island** (each builder primitive call, `k.box` / `k.lathe` / ..., is one connected island): a point belongs
to its island's part (the part containing most of the island) while within 3 voxels of that part's box, else to the
smallest part containing it, else to its island's part (stray geometry counts against that part). A part's solid is
filled from its own points (enclosed on 3 axes by its own surfaces; or on 2 axes when a neighbour closes it, e.g.
tent walls under the roof, unless another part owns that volume outright). So a wheel that grows into the fender
box stays wheel: the tuner can't win by making one part fill its neighbour's box.
In Python / Blender: `from qa import spec, shape; s = spec.load("gas_pump"); r = shape.score_glb(s)` or
`shape.score_tris(s, {node: (N,3,3) triangles})`; `shape.verdict(s, r)` -> (status, line). Cost: 0.1-3 s per
asset (cell budget 700k; the tuner uses 250k).

## 4. Greedy tuner ("virtual expert")
Expose the builder's key dimensions as data (the GLB must not change at the defaults: verify by building to a
scratch `--out` and diffing triangles):
```python
from qa.params import tuned   # after `from lib import ...` (lib puts assetgen/ on sys.path)
TUNE = {"army_tent": {"X": (2.5, 1.5, 3.5, 0.1), "HR": (3.0, 2.0, 4.0, 0.1)}}  # (default, min, max, step)

def build_army_tent():
    tp = tuned("army_tent", TUNE["army_tent"])
    X, HR = tp["X"], tp["HR"]
```
```
python assetgen/qa/tune.py army_tent [--perturb HR=2.5,X=2.2] [--rounds 25] [--res 64]
```
One Blender process: build, score the live meshes, try +-1 step on every knob, keep the single best move, repeat;
when stuck, once more at half steps. Objective = global IoU + mean part IoU + 0.5 x worst part IoU. Prints
before / after scores, every move, the diff vs start and vs the builder defaults, and a JSON patch
(`assetgen/qa/out/tune/<asset>.json`). **It never edits the builder**: the owner decides. A suggestion that only
gains < 0.01 is the metric's noise or a spec simplification (a tapered body vs a box), not a defect: fix the spec
or ignore it. `--perturb` is the regression test: start from wrong values, it must walk back to the defaults.

## 5. Gate 9 `shape`
`python harness/run.py --only shape` (DEFAULT True: also in a plain run). Every spec in `assetgen/specs/parts/`;
results cached by GLB + spec (+ extends) + scorer mtimes in `assetgen/qa/out/shape_cache.json` (cold ~3 s for 6
assets, warm ~0.1 s). A spec without its GLB yet = WARN (blockout stage only); a spec that doesn't load = FAIL.
Selftest: `python harness/gates/shape.py --selftest` (fixtures generated into `assetgen/qa/out/selftest/`: good
PASS, shrunk / missing part / broken spec FAIL, displaced part / no GLB WARN, cache hit + invalidation).

### Thresholds (calibrated on the M-PL pilots)
| family | global FAIL < | global WARN < | worst part FAIL < | worst part WARN < |
|---|---|---|---|---|
| default (vehicle, civil, military, ...) | 0.45 | 0.55 | 0.12 | 0.18 |
| nature (foliage cards, branchy trees) | 0.38 | 0.45 | 0.12 | 0.18 |
| character (skeleton, bodies) | 0.15 | 0.19 | 0.035 | 0.05 |

Pilot scores (global / worst gated part): gas_pump 0.93 / Nozzle 0.25, military_truck 0.87 / Fender_L 0.28,
army_tent 0.75 / Walls 0.65, street_lamp 0.60 / Pole 0.62 (arm segments 0.20-0.38, `gate: false`), pine_a 0.63 /
Trunk 0.35, skeleton 0.23 / Ribcage 0.07. Blockout self-check 0.91-0.98. Reference points: a 0.8 m sign built
exactly scores 0.91 / 0.87; shifted 0.6 m down -> global 0.53, part 0.13 (WARN); the sign missing -> part 0.01
(FAIL); the asset at half scale -> global 0.07 (FAIL). The gate catches gross drift
(missing / misplaced parts, wrong scale, a builder change that moved a whole part); fine proportions are the
blockout review's and the tuner's job. Override per asset with `shape:` in the spec only with a reason in a comment.

## Traps
- Thin members inside a box score low by nature (tube fill ~25 %): split curves into 2-3 boxes, drop wires / hoses
  from the spec, or accept it. Don't loosen the family thresholds for one asset.
- Open-bottomed meshes are fine (ground closes them); open SIDES are not: a tent's open door is filled only if the
  X / Y lines still hit surface on both sides.
- Foliage (cutout cards, needle skirts) fills ~55 % of a cone: use family `nature`, start the crown cone where the
  lowest skirt is, not at its drooping tips.
- Collider nodes are skipped by name (`-convcolonly`, `-colonly`, `-col`): keep Godot's suffixes.
- The grid origin is offset by a non-round fraction on purpose (faces on round numbers would bias the shell).
- Blender's Python has no PyYAML: anything that runs inside Blender gets the resolved spec as JSON
  (`spec.to_json`), like the tuner worker.

**tool call:** Bash

```
cd game2; cat assetgen/out/judge/hydrant/measure.md; echo ----; cat assetgen/out/judge/hydrant/round_2/report.md | head -80; echo ----; tail -80 swarm/journal/j1-closeout.md
```

<details><summary>result: Bash</summary>

```
<persisted-output>
Output too large (50.3KB). Full output saved to: ~\.claude\projects\<project>\973f622f-d712-401c-8841-0f64e7abd347\tool-results\bywdvbgn4.txt

Preview (first 2KB):
# J1 measure: props/hydrant

GLB `godot/assets/gen/props/hydrant.glb` sha256 `4127c23b27067c27`, metrics j1-1, DISTS backend vgg16, masked: True.
Overall: **FAIL** {'PASS': 200, 'WARN': 26, 'INFO': 28, 'FAIL': 2} (42.1 s)

## Materials

| material | surface (category) | tile m | tris | area m2 | px/m checked | UV P10 / P50 |
|---|---|---|---|---|---|---|
| surf_paint_clean | paint_clean (painted_metal) | 1.0 | 2400 | 0.2778 | 1024 | 869 / 990 |
| surf_paint_clean_gloss | paint_clean (painted_metal) | 1.0 | 1020 | 0.5013 | 1024 | 870 / 1006 |
| surf_paint_vehicle | paint (painted_metal) | 1.0 | 1568 | 0.0453 | 1024 | 882 / 1000 |
| surf_rust_metal | rust_metal (rusted_metal) | 2.0 | 1398 | 0.0095 | 512 | 418 / 443 |
| kit_cutout | - (-) | - | 6 | 0.0268 | 3048 | 3048 / 3048 |

## surf_paint_clean tint #9D4835 (84% of its area): **WARN**

refs: `assetgen/judge/refs/stats/painted_metal.json`; params {'tint': '#FFFFFF', 'albedo_mul': 1.0, 'rough_mul': 1.8, 'metal_mul': 1.0, 'normal_strength': 1.0, 'rough_mid': 0.2601, 'rough_spread': 1.0, 'detail_strength': 0.6, 'detail_normal_k': 0.6072, 'wet': 0.0, 'dirt': 0.0, 'wear': 0.0, 'fade': 0.0}

normal slope variance per octave band (cycles/m): 1: 5.41e-07, 2: 4.84e-06, 4: 2.48e-05, 8: 8.58e-05, 16: 2.11
... [537 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; f="~\.claude\projects\<project>\973f622f-d712-401c-8841-0f64e7abd347\tool-results\bywdvbgn4.txt"; grep -nE "FAIL|WARN|detail_share|^## |weight" "$f" | head -100
```

<details><summary>result: Bash</summary>

```
4:Overall: **FAIL** {'PASS': 200, 'WARN': 26, 'INFO': 28, 'FAIL': 2} (42.1 s)
6:## Materials
16:## surf_paint_clean tint #9D4835 (84% of its area): **WARN**
21:(of which shared detail normal, weight 0.364: 2: 3.14e-11, 4: 2.50e-10, 8: 9.58e-10, 16: 5.68e-09, 32: 5.85e-08, 64: 7.34e-07, 128: 8.02e-03, 256: 8.94e-03, 512: 1.07e-03)
27:| normal.band_shape_128 | 4.38 | - | - | - | **WARN** | band 128 c/m is 4.4x the log-linear fit of its neighbours (> 4.0): stacked layer (OURS) |
28:| normal.detail_share | 0.96 | - | - | - | **WARN** | shared detail normal (0.6 m 'stucco', weight 0.364) is 96% of the slope variance in band 128 c/m (inside the scan's own resolution): a generic layer should not dominate the scan's relief (code_matlib.md section 3; OURS) |
29:| roughness.hist_w1 | 0.03599 | 0.000964 | 0.1077 | 0.01813 | **WARN** | 1.98x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref green_metal_rust |
30:| swd.albedo | 0.1571 | 0.006008 | 0.1399 | 0.08338 | **WARN** | 1.88x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref PaintedMetal016 |
37:| albedo.dielectric_range | 0 | - | - | - | **PASS** | dielectric texels out of 30-240 sRGB: 0.00% < 30, 0.00% > 240; FAIL above 1% (pbr-guide A1/A3) |
39:| albedo.ref_p50 | 0.07862 | 0.05094 | 0.3568 | - | **PASS** | nearest ref p50 differs by 0.013 linear (<= 0.1, pbr-guide req. 5; tint-dependent: WARN only) |
42:| dists.albedo | 0.3556 | 0.1285 | 0.2496 | 0.2424 | **PASS** | 1.47x the scan-vs-scan floor 
... [14395 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; tail -120 swarm/journal/j1-closeout.md; ls assetgen/matlib/; wc -l assetgen/matlib/conform.py; grep -n "detail_normal_k\|NORMAL_EQ\|def " assetgen/matlib/conform.py | head -80
```

<details><summary>result: Bash</summary>

```
# j1-closeout lane journal (M-JD close-out)

- STARTED 2026-12-18: every library variant passes J1 (36/57 at library DONE).
- LIVE: metrics (`assetgen/judge/metrics/thresholds.py`, `checks.py`): (1) octave bands < 4 cycles per tile or above
  the resolvable limit (map Nyquist, or detail Nyquist when j1 adds the detail) -> INFO; refs vote only on bands they
  resolve themselves; (2) `normal.total` compared over the bands our map measures (refs summed over the same bands);
  (3) < 6 refs in a category (MIN_REFS_DIST) -> every distribution check INFO "too few refs (n)", absolute checks
  decide; (4) `refs/stats/<cat>.json["proxy"]` (glass = grime overlays) caps distribution FAILs at WARN.
  selftest 39/39. j1.py's own band rule removed (now in compare).
- LIVE: new reference categories (fetch_refs.py SEL / SURFACE_CAT / VARIANT_CAT, ref_stats METRICS_CLS): cliff_rock
  (rock, rock_strata, rock_ug), diamond_plate (metal_plate), wood_siding (siding, siding_hd), fabric_quilted (fabric,
  MatSynth explicit rows), mud_wet (mud), asphalt_wet (asphalt_wet: only 2 CC0 wet-asphalt families exist -> INFO).
- conform.py: ref ranges use the same band filter + MIN 6 refs; wet-aware roughness fit for wet categories; NORMAL_EQ
  (per-octave equaliser of the stored normal toward the refs' P10-P90, cc0.process / build_surfaces via shape_normal).
- metal_plate tile 1 -> 0.5 m (registry; real lug pitch, diamond_plate refs). rock / rock_strata slope knee (s0 1):
  fitted normal_strength 0.5 -> 1.0.
... [3140 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; sed -n 1,40p assetgen/matlib/conform.py; sed -n 195,604p assetgen/matlib/conform.py
```

<details><summary>result: Bash</summary>

```
"""C23 J1 conformance of every library surface's maps (lane library, M-JD). Applied once when a surface's maps are
made (cc0.process after its POST, build.build_surfaces for procedural sets), and at build time for the per-variant
shader constants (`variant_constants`). Numbers: swarm/reference/m-judge/paper_pbr-guide.md (A1-A3, M1-M4),
paper_vistexres.md (density), C23 (normal bands, roughness spread).

1. metallic is binary (pbr-guide M2): metal classes threshold at 0.5; painted / rusted classes keep bare-metal
   texels only while they stay < 3 % of the map (M4: mean < 0.05), else none; dielectric classes 0.
2. metal texels: mean linear albedo >= 0.52 (M1 >= 0.45 + margin), scaled in linear RGB.
3. dielectric albedo inside 30-240 sRGB for EVERY variant of the surface (A1/A3): a soft knee in log luminance
   lifts the dark tail / compresses the bright tail of the stored map just enough that the variant with the darkest
   multiplier (tint x albedo_mul x wet x detail albedo) stays >= LO and the brightest (incl. fade) <= HI. Hue kept.
4. `variant_constants`: rough_mid (the map's mean roughness, pivot of the roughness-spread knob) and the shared
   detail normal's weight detail_normal_k, derived so the detail continues the scan's own slope spectrum above its
   resolution and never stacks a band inside it (C23 "stucco" defect, code_matlib.md section 3).
"""
from __future__ import annotations

import os

import numpy as np

LO_SRGB, HI_SRGB = 33.0, 236.0          # targets insid
... [20631 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; f="~\.claude\projects\<project>\973f622f-d712-401c-8841-0f64e7abd347\tool-results\bywdvbgn4.txt"; sed -n 16,64p "$f" | grep -n "normal\.\|rough"; grep -rn "detail_share" assetgen/judge/metrics/*.py | head
```

<details><summary>result: Bash</summary>

```
3:refs: `assetgen/judge/refs/stats/painted_metal.json`; params {'tint': '#FFFFFF', 'albedo_mul': 1.0, 'rough_mul': 1.8, 'metal_mul': 1.0, 'normal_strength': 1.0, 'rough_mid': 0.2601, 'rough_spread': 1.0, 'detail_strength': 0.6, 'detail_normal_k': 0.6072, 'wet': 0.0, 'dirt': 0.0, 'wear': 0.0, 'fade': 0.0}
12:| normal.band_shape_128 | 4.38 | - | - | - | **WARN** | band 128 c/m is 4.4x the log-linear fit of its neighbours (> 4.0): stacked layer (OURS) |
13:| normal.detail_share | 0.96 | - | - | - | **WARN** | shared detail normal (0.6 m 'stucco', weight 0.364) is 96% of the slope variance in band 128 c/m (inside the scan's own resolution): a generic layer should not dominate the scan's relief (code_matlib.md section 3; OURS) |
14:| roughness.hist_w1 | 0.03599 | 0.000964 | 0.1077 | 0.01813 | **WARN** | 1.98x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref green_metal_rust |
16:| normal.band_1 | 5.41e-07 | - | - | - | **INFO** | no reference resolves band 1 c/m (>= 4 cycles per ref tile, <= ref Nyquist) |
17:| normal.band_1024 | 4.19e-06 | - | - | - | **INFO** | too few refs (1 < 6): distribution check not counted |
18:| normal.band_2 | 4.84e-06 | - | - | - | **INFO** | too few refs (2 < 6): distribution check not counted |
19:| normal.band_2048 | 0 | - | - | - | **INFO** | no reference resolves band 2048 c/m (>= 4 cycles per ref tile, <= ref Nyquist) |
31:| normal.band_128 | 0.008354 | 8.2e-05 | 0.03356 | 0.1744 | **PASS** | inside ref P10-P90 |
32:| normal.ban
... [1492 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; grep -rn "detail_share\|DETAIL_SHARE" assetgen/ --include=*.py | grep -v "^assetgen/matlib/conform.py:4[0-9]:" | head -20
```

<details><summary>result: Bash</summary>

```
assetgen/judge/measure.py:467:                    checks["normal.detail_share"] = _chk(
assetgen/matlib/conform.py:196:DETAIL_SHARE_IN = 0.25     # inside the scan's resolution the detail adds at most 25 % of a band's slope variance
assetgen/matlib/conform.py:197:DETAIL_SHARE_EDGE = 0.75  # in the band straddling the scan's Nyquist: detail <= 0.75 x scan (share < 43 %)
assetgen/matlib/conform.py:236:    Inside the scan's resolved bands (support fully under its Nyquist) the detail may add DETAIL_SHARE_IN of the
assetgen/matlib/conform.py:254:            allow = DETAIL_SHARE_IN * s
assetgen/matlib/conform.py:257:            allow = max(0.0, ext - s) + DETAIL_SHARE_IN * s
assetgen/matlib/conform.py:259:                allow = min(allow, DETAIL_SHARE_EDGE * s)
assetgen/matlib/j1.py:106:                ch["normal.detail_share"] = {"value": round(share[k], 3), "status": "WARN" if share[k] > 0.5 else "PASS",
```

</details>

**tool call:** Bash

```
cd game2; sed -n 440,480p assetgen/judge/measure.py; sed -n 85,115p assetgen/matlib/j1.py
```

<details><summary>result: Bash</summary>

```
st["density"]["albedo_px_per_m"] = dens["value"]
            st["density"]["normal_px_per_m"] = dens["value"]
            # + shared detail normal (independent layer: band variances add)
            db, w = detail_bands(p)
            if db and st.get("normal"):
                base = dict(st["normal"]["bands"])
                comb = {k: (base.get(k) or 0.0) + (db.get(k) or 0.0) if (base.get(k) is not None or db.get(k))
                        else None for k in base}
                st["normal"]["bands_base"] = base
                st["normal"]["bands_detail"] = db
                st["normal"]["detail_weight"] = w
                st["normal"]["bands"] = comb
                st["normal"]["total"] = float(sum(v for v in comb.values() if v))
                st["normal"]["nyquist"] = max(st["normal"]["nyquist"], 512 / p["detail_tile_m"] / 2)
                st["normal"]["shape"] = band_shape(comb, nyquist=st["normal"]["nyquist"])
                for k, v in comb.items():
                    if v is not None:
                        st["scalars"][f"normal.band_{k}"] = v
                st["scalars"]["normal.total"] = st["normal"]["total"]
            checks = compare(st, refs)
            if db and st.get("normal"):
                nyq_b = st["normal"]["bands_base"] and (px / p["tile_m"]) / 2
                share = {k: db[k] / st["normal"]["bands"][k] for k in db
                         if db.get(k) and st["normal"]["bands"].get(k) and float(k) <= nyq_b}
                if sha
... [3161 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; grep -n "_w_ref\|detail_weight_ref\|fit_normal_strength" -r assetgen/ --include=*.py | grep -v "def "
```

<details><summary>result: Bash</summary>

```
assetgen/matlib/conform.py:339:    return _w_ref(S1, D1, ns, rr, fallback)
assetgen/matlib/conform.py:356:        w = min(_w_ref(S1, D1, ns, rr, w_fallback), DETAIL_K_MAX_REF * ds)
assetgen/matlib/conform.py:448:                fit_ns, w = fit_normal_strength(nrm, nrm.shape[1] / tile, det, det.shape[1] / 0.6, rr, w, ds_,
assetgen/matlib/conform.py:452:                w = detail_weight_ref(nrm, nrm.shape[1] / tile, det, det.shape[1] / 0.6, ns, rr, w, key=key)
assetgen/matlib/conform.py:602:            ns, _ = fit_normal_strength(nrm_u8, nrm_u8.shape[1] / tile_m, det, det.shape[1] / 0.6, rr, 0.0, ds,
```

</details>

**tool call:** Bash

```
cd game2; python - <<'EOF'
import re
p='assetgen/matlib/conform.py'
s=open(p,encoding='utf-8').read()
old='''def _w_ref(S1, D1, ns, rr, fallback):
    """largest w with ns^2 (scan + w^2 detail) <= the reference P50 in every band the detail reaches (fill up to the
    median scan, never toward P90: a generic layer must not dominate, the M-HP "stucco" lesson)"""
    dmax = max((d or 0.0) for d in D1.values())
    w2 = np.inf
    for c, d in D1.items():
        r = rr.get(f"normal.band_{c:g}")
        if not d or d < 0.01 * dmax or r is None:
            continue
        w2 = min(w2, max(0.0, r[1] / (ns * ns) - (S1.get(c) or 0.0)) / d)
    return float(np.sqrt(w2)) if np.isfinite(w2) else fallback'''
new='''DETAIL_SHARE_REF = 0.22   # hydrant-final: inside the scan's resolution the detail is at most 22 % of a band (J1 <= 0.25)


def _w_ref(S1, D1, ns, rr, fallback, nyq=None):
    """largest w with ns^2 (scan + w^2 detail) <= the reference P50 in every band the detail reaches (fill up to the
    median scan, never toward P90: a generic layer must not dominate, the M-HP "stucco" lesson), and, in every band
    the scan itself resolves (c <= its Nyquist), w^2 det
... [1452 more characters cut]
```

<details><summary>result: Bash</summary>

```
309:    return not ((t and c < BAND_MIN_CYCLES / float(t)) or (nyq and c > float(nyq)))
350:    return _w_ref(S1, D1, ns, rr, fallback, nyq)
367:        w = min(_w_ref(S1, D1, ns, rr, w_fallback, nyq), DETAIL_K_MAX_REF * ds)
```

</details>

**tool call:** Bash

```
cd game2; grep -n "paint_vehicle\|\"paint_clean\|\"paint_worn\|paint_clean_gloss" assetgen/matlib/registry.py | head; grep -n "variant_constants\|force" assetgen/matlib/build.py | head -20
```

<details><summary>result: Bash</summary>

```
67:    "paint_clean_hd": (1.6, "hex"),     # paint_clean at 2560 px = 1600 px/m + orange-peel / brush normal: hero close-ups (~17 MB)
69:    "paint_clean": (1.0, "hex"),        # PaintedMetal012 with every chip healed: orange-peel paint, wear from C22 masks (1024 px/m)
120:    "paint_worn": ("paint", {"rough_mul": 1.8, "wear": 0.2}),                # matte, scuffed (M-JD: metal binary in the map)
121:    "paint_vehicle": ("paint", {"rough_mul": 1.25}),          # car-body gloss (M-JD: surface tile 1 m = 1024 px/m)
149:    # from the baked masks. Same tuning as paint_worn / paint_vehicle.
150:    "paint_clean": ("paint_clean", {"rough_mul": 1.8}),
153:    # hero painted steel (tank / hydrant request): same tuning as paint_clean / paint_clean_gloss, 1600 px/m
154:    "paint_clean_hd": ("paint_clean_hd", {"rough_mul": 1.8}),
155:    "paint_clean_gloss_hd": ("paint_clean_hd", {"rough_mul": 1.25}),
156:    "paint_clean_gloss": ("paint_clean", {"rough_mul": 1.25}),
3:Usage (repo root):  python -m assetgen.matlib.build [--force]
30:def build_shared(force):
32:    if os.path.exists(p) and not force:
51:def build_detail_normal(force):
58:    if os.path.exists(p) and not force and os.path.exists(stamp) and open(stamp).read().strip() == DETAIL_VER:
72:def build_wear(force):
75:    if os.path.exists(p) and not force:
81:def build_surfaces(force):
82:    cc0.main(["--force"] if force else [])
87:        if os.path.exists(p) and not force:
100:def build_ground_decals(force):
103:        if
... [326 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; python -m assetgen.matlib.build 2>&1 | grep -E "conform\]|rror" | head -80
```

<details><summary>result: Bash</summary>

```
[conform] rock                 detail_normal_k 0.000 (refs), rough_spread 0.58, normal_strength 1.00
[conform] rock_strata          detail_normal_k 0.000 (refs), rough_spread 0.58, normal_strength 1.00
[conform] asphalt              detail_normal_k 0.217 (refs), rough_spread 0.48, normal_strength 1.00
[conform] asphalt_dirty        detail_normal_k 0.217 (refs), rough_spread 0.48, normal_strength 1.00
[conform] asphalt_wet          detail_normal_k 0.322 (continuation), rough_spread 1.00, normal_strength 1.00
[conform] dirt                 detail_normal_k 0.375 (refs), rough_spread 0.55, normal_strength 1.35
[conform] mud                  detail_normal_k 0.375 (refs), rough_spread 1.00, normal_strength 1.15
[conform] gravel               detail_normal_k 0.357 (refs), rough_spread 1.00, normal_strength 1.85
[conform] concrete             detail_normal_k 0.145 (refs), rough_spread 1.34, normal_strength 0.70
[conform] concrete_stained     detail_normal_k 0.145 (refs), rough_spread 1.34, normal_strength 0.70
[conform] brick                detail_normal_k 0.106 (refs), rough_spread 1.00, normal_strength 2.00
[conform] brick_sooty          detail_normal_k 0.106 (refs), rough_spread 1.00, normal_strength 2.00
[conform] corrugated           detail_normal_k 0.063 (refs), rough_spread 0.51, normal_strength 1.00
[conform] corrugated_rusty     detail_normal_k 0.063 (refs), rough_spread 0.51, normal_strength 1.00
[conform] painted_metal        detail_normal_k 0.018 (refs), rough_spread 1.00
... [4304 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; f="~\.claude\projects\<project>\973f622f-d712-401c-8841-0f64e7abd347\tool-results\bywdvbgn4.txt"; sed -n 163,210p "$f" | grep -i "rough\|params"
```

<details><summary>result: Bash</summary>

```
refs: `assetgen/judge/refs/stats/painted_metal.json`; params {'tint': '#FFFFFF', 'albedo_mul': 1.0, 'rough_mul': 1.25, 'metal_mul': 1.0, 'normal_strength': 1.0, 'rough_mid': 0.2749, 'rough_spread': 1.0, 'detail_strength': 0.6, 'detail_normal_k': 0.5745, 'wet': 0.0, 'dirt': 0.0, 'wear': 0.0, 'fade': 0.0}
| roughness.hist_w1 | 0.0588 | 0.000964 | 0.1077 | 0.01813 | **FAIL** | 3.24x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref blue_metal_plate |
| swd.roughness | 0.07722 | 0.001622 | 0.1911 | 0.03726 | **WARN** | 2.07x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref blue_metal_plate |
| roughness.not_flat | 0.0822 | - | - | - | **PASS** | std 0.082 >= 0.25 x ref median std = 0.012 (pbr-guide R2) |
| roughness.p50 | 0.3284 | 0.2094 | 0.6231 | 0.00608 | **PASS** | inside ref P10-P90 |
| roughness.std | 0.0822 | 0.01487 | 0.2359 | 0.00856 | **PASS** | inside ref P10-P90 |
| texstats.roughness | 1.11 | 0.5409 | 1.528 | 1.057 | **PASS** | 1.05x the scan-vs-scan floor D90 (PASS <= 1.5, WARN <= 3.0); nearest ref green_metal_rust |
```

</details>

**tool call:** Bash

```
cd game2; grep -rn "hist_w1" assetgen/judge/metrics/*.py | head; grep -n "rough_spread\|rough_mid\|rough_mul" godot/core/matlib/surface.gdshaderinc | head; grep -n "rough_spread\|rough_mid" assetgen/judge/measure.py assetgen/judge/metrics/*.py | head
```

<details><summary>result: Bash</summary>

```
assetgen/judge/metrics/__init__.py:10:(= swd_patch: summary, distance, swd), `metrics.bands`, `metrics.stats` (hist_w1), `metrics.checks` (compare).
assetgen/judge/metrics/__init__.py:19:from .stats import VERSION, hist_w1, image_stats, material_stats  # noqa: F401
assetgen/judge/metrics/checks.py:24:from .stats import hist_w1
assetgen/judge/metrics/checks.py:235:        return lambda a, b: hist_w1(a["rough_hist"], b["rough_hist"]) \
assetgen/judge/metrics/checks.py:321:        out["roughness.hist_w1"] = distance_check("rough_w1", "roughness", stats, refs, T.ROUGH_W_FLOOR_K) \
assetgen/judge/metrics/selftest.py:191:            "roughness.std": "rough", "roughness.hist_w1": "rough", "swd.normal": "normal"}
assetgen/judge/metrics/stats.py:32:def hist_w1(a: list, b: list) -> float:
assetgen/judge/metrics/validate.py:32:from .stats import hist_w1, image_stats, material_stats
assetgen/judge/metrics/validate.py:153:    v = [hist_w1(a["rough_hist"], b["rough_hist"]) for a, b in pairs if a.get("rough_hist")]
assetgen/judge/metrics/validate.py:155:        out["roughness.hist_w1"] = float(np.median(v))
26:uniform float rough_mul = 1.0;
27:uniform float rough_mid = 0.5;             // M-JD: the base map's mean roughness (written by the build)
28:uniform float rough_spread = 1.0;          // M-JD: roughness variance around rough_mid (1 = scan, 0 = flat, >1 = more)
210:	float rough = mix(rough_mid, ormv.g, rough_spread) * rough_mul * mix(1.0, mix(0.8, 1.08, m), macro_strength);
assetgen/j
... [516 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; sed -n 20,60p assetgen/judge/metrics/stats.py; grep -n "rough_hist" assetgen/judge/metrics/stats.py; sed -n 225,240p assetgen/judge/metrics/checks.py; sed -n 200,225p assetgen/judge/measure.py
```

<details><summary>result: Bash</summary>

```
VERSION = "j1-1"


def _match(a: np.ndarray, shape) -> np.ndarray:
    return a if a.shape[:2] == tuple(shape[:2]) else resize(a, shape[0], shape[1])


def rough_hist(r: np.ndarray) -> list:
    h, _ = np.histogram(np.clip(r, 0, 1), bins=T.ROUGH_BINS, range=(0, 1))
    return [float(x) for x in h / max(1, h.sum())]


def hist_w1(a: list, b: list) -> float:
    """Wasserstein-1 between two histograms on [0, 1] (bin width 1 / bins)."""
    return float(np.sum(np.abs(np.cumsum(a) - np.cumsum(b))) / len(a))


def _albedo(alb, met, cls):
    lin = srgb_to_lin(rgb(alb))
    Y = lin @ LUM_W
    Ys = lin_to_srgb(Y) * 255.0
    if met is None:
        m = np.full(Y.shape, 1.0 if cls == "bare_metal" else 0.0, np.float32)
    else:
        m = _match(gray(met), Y.shape)
    metal = m >= T.METAL_MIN
    diel = m <= T.DIELECTRIC_MAX
    out = {"lum_lin": pct(Y), "lum_srgb": pct(Ys), "mean_linear": [float(v) for v in lin.reshape(-1, 3).mean(0)],
           "m3_mean": float(lin.mean()), "frac_metal_texels": float(metal.mean())}
    yd = Ys[diel]
    out["dielectric"] = {
        "frac": float(diel.mean()),
        "lt30": float(np.mean(yd < T.ALBEDO_FAIL_LO)) if yd.size else None,
        "lt50": float(np.mean(yd < T.ALBEDO_WARN_LO)) if yd.size else None,
        "gt240": float(np.mean(yd > T.ALBEDO_FAIL_HI)) if yd.size else None,
        "lum_lin": pct(Y[diel]) if yd.size else None,
    }
    fl = T.CLASS_FLOOR_LIN.get(cls)
    if fl is not None and yd.size:
        out["dielectric"]["lt_c
... [2413 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; grep -n "def distance_check" -A40 assetgen/judge/metrics/checks.py | head -60
```

<details><summary>result: Bash</summary>

```
244:def distance_check(kind, mp, st, refs, pass_k=T.DIST_PASS_K):
245-    ours = st.get("crops") or []
246-    scale = _texstat_scale(refs, mp) if kind == "texstats" else None
247-    fn = _dist_fn(kind, mp, scale)
248-    d90s, within_all, best, best_i = [], [], None, None
249-    for i, r in enumerate(refs):
250-        rc = r.get("crops") or []
251-        within = _clean([fn(a, b) for a, b in itertools.combinations(rc, 2)])
252-        if within:
253-            d90s.append(float(np.percentile(within, 90)))
254-            within_all += within
255-        cross = _clean([fn(a, b) for a in ours for b in rc])
256-        if cross:
257-            v = float(np.median(cross))
258-            if best is None or v < best:
259-                best, best_i = v, i
260-    if best is None or not d90s:
261-        return _chk(None, "NO_REF", "no comparable reference crops")
262-    floor = float(np.median(d90s))
263-    k = best / floor if floor > 0 else float("inf")
264-    status = "PASS" if k <= pass_k else ("WARN" if k <= T.DIST_WARN_K else "FAIL")
265-    p10, p90 = np.percentile(within_all, [10, 90])
266-    ref_id = refs[best_i].get("id") or refs[best_i].get("meta", {}).get("id") or best_i
267-    return _chk(round(best, 6), status, f"{k:.2f}x the scan-vs-scan floor D90 (PASS <= {pass_k}, WARN <= "
268-                f"{T.DIST_WARN_K}); nearest ref {ref_id}", round(float(p10), 6), round(float(p90), 6),
269-                round(floor, 6), ratio=round(k, 3), nearest_ref=ref_i
... [692 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; ls godot/assets/gen/matlib/tex | grep -i "^paint"; cat > "~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/rfit.py" <<'EOF'
import json, numpy as np, sys
from PIL import Image
sys.path.insert(0, "assetgen")
from judge.metrics.stats import rough_hist, hist_w1
surf = sys.argv[1]
g = np.asarray(Image.open(f"godot/assets/gen/matlib/tex/{surf}_orm.jpg").convert("RGB"))[..., 1] / 255.0
refs = json.load(open("assetgen/judge/refs/stats/painted_metal.json"))["refs"]
mid = g.mean()
def score(rm, sp):
    r = np.clip((mid + (g - mid) * sp) * rm, 0.04, 1)
    h, w = r.shape
    crops = [rough_hist(r[i*h//3:(i+1)*h//3, j*w//3:(j+1)*w//3]) for i in range(3) for j in range(3)]
    best = None
    for ref in refs:
        rc = [c["rough_hist"] for c in ref.get("crops", []) if c.get("rough_hist")]
        if not rc: continue
        v = float(np.median([hist_w1(a, b) for a in crops for b in rc]))
        if best is None or v < best[0]: best = (v, ref.get("id"))
    return best, float(np.median(r))
for rm in [float(a) for a in sys.argv[2].split(",")]:
    for sp in [float(a) for a in sys.argv[3]
... [311 more characters cut]
```

<details><summary>result: Bash</summary>

```
paint_albedo.jpg
paint_albedo.jpg.import
paint_clean_albedo.jpg
paint_clean_albedo.jpg.import
paint_clean_hd_albedo.jpg
paint_clean_hd_albedo.jpg.import
paint_clean_hd_normal.jpg
paint_clean_hd_normal.jpg.import
paint_clean_hd_orm.jpg
paint_clean_hd_orm.jpg.import
paint_clean_normal.jpg
paint_clean_normal.jpg.import
paint_clean_orm.jpg
paint_clean_orm.jpg.import
paint_normal.jpg
paint_normal.jpg.import
paint_orm.jpg
paint_orm.jpg.import
painted_metal_albedo.jpg
painted_metal_albedo.jpg.import
painted_metal_normal.jpg
painted_metal_normal.jpg.import
painted_metal_orm.jpg
painted_metal_orm.jpg.import
rm 1.00 sp 0.50  w1 0.0290 (blue_metal_plate)  median 0.269
rm 1.00 sp 1.00  w1 0.0341 (blue_metal_plate)  median 0.263
rm 1.00 sp 1.50  w1 0.0450 (blue_metal_plate)  median 0.257
rm 1.00 sp 2.00  w1 0.0494 (PaintedMetal001)  median 0.251
rm 1.25 sp 0.50  w1 0.0610 (blue_metal_plate)  median 0.336
rm 1.25 sp 1.00  w1 0.0588 (blue_metal_plate)  median 0.328
rm 1.25 sp 1.50  w1 0.0573 (PaintedMetal013)  median 0.321
rm 1.25 sp 2.00  w1 0.0479 (PaintedMetal013)  median 0.313
rm 1.50 sp 0.50  w1 0.0966 (green_metal_rust)  median 0.403
rm 1.50 sp 1.00  w1 0.0988 (PaintedMetal013)  median 0.394
rm 1.50 sp 1.50  w1 0.0832 (PaintedMetal013)  median 0.385
rm 1.50 sp 2.00  w1 0.0700 (PaintedMetal013)  median 0.376
rm 1.80 sp 0.50  w1 0.0229 (green_metal_rust)  median 0.484
rm 1.80 sp 1.00  w1 0.0447 (green_metal_rust)  median 0.473
rm 1.80 sp 1.50  w1 0.0689 (green_metal_rust) 
... [74 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; python "~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/rfit.py" paint 0.85,0.95,1.05,1.15 0.3,0.5,0.7 | sort -t' ' -k6 -n | head -20
```

<details><summary>result: Bash</summary>

```
rm 0.85 sp 0.30  w1 0.0222 (PaintedMetal001)  median 0.231
rm 0.85 sp 0.50  w1 0.0166 (PaintedMetal001)  median 0.229
rm 0.85 sp 0.70  w1 0.0146 (PaintedMetal001)  median 0.226
rm 0.95 sp 0.30  w1 0.0350 (blue_metal_plate)  median 0.258
rm 0.95 sp 0.50  w1 0.0342 (blue_metal_plate)  median 0.255
rm 0.95 sp 0.70  w1 0.0350 (blue_metal_plate)  median 0.253
rm 1.05 sp 0.30  w1 0.0259 (blue_metal_plate)  median 0.285
rm 1.05 sp 0.50  w1 0.0249 (blue_metal_plate)  median 0.282
rm 1.05 sp 0.70  w1 0.0257 (blue_metal_plate)  median 0.280
rm 1.15 sp 0.30  w1 0.0369 (blue_metal_plate)  median 0.312
rm 1.15 sp 0.50  w1 0.0358 (blue_metal_plate)  median 0.309
rm 1.15 sp 0.70  w1 0.0343 (blue_metal_plate)  median 0.306
```

</details>

**tool call:** Bash

```
cd game2; python "~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/rfit.py" paint 0.8,0.85,0.88,0.9 0.6,0.7,0.8,1.0
```

<details><summary>result: Bash</summary>

```
rm 0.80 sp 0.60  w1 0.0170 (PaintedMetal002)  median 0.214
rm 0.80 sp 0.70  w1 0.0158 (PaintedMetal002)  median 0.213
rm 0.80 sp 0.80  w1 0.0149 (PaintedMetal002)  median 0.212
rm 0.80 sp 1.00  w1 0.0140 (PaintedMetal002)  median 0.210
rm 0.85 sp 0.60  w1 0.0148 (PaintedMetal001)  median 0.227
rm 0.85 sp 0.70  w1 0.0146 (PaintedMetal001)  median 0.226
rm 0.85 sp 0.80  w1 0.0142 (PaintedMetal001)  median 0.225
rm 0.85 sp 1.00  w1 0.0139 (PaintedMetal001)  median 0.223
rm 0.88 sp 0.60  w1 0.0190 (PaintedMetal001)  median 0.235
rm 0.88 sp 0.70  w1 0.0175 (PaintedMetal001)  median 0.234
rm 0.88 sp 0.80  w1 0.0169 (PaintedMetal001)  median 0.233
rm 0.88 sp 1.00  w1 0.0161 (PaintedMetal001)  median 0.231
rm 0.90 sp 0.60  w1 0.0228 (PaintedMetal001)  median 0.241
rm 0.90 sp 0.70  w1 0.0219 (PaintedMetal001)  median 0.240
rm 0.90 sp 0.80  w1 0.0215 (PaintedMetal001)  median 0.239
rm 0.90 sp 1.00  w1 0.0222 (PaintedMetal001)  median 0.236
```

</details>

**tool call:** Bash

```
cd game2; python - <<'EOF'
p='assetgen/matlib/registry.py'
s=open(p,encoding='utf-8').read()
old='''    "paint_vehicle": ("paint", {"rough_mul": 1.25}),          # car-body gloss (M-JD: surface tile 1 m = 1024 px/m)'''
new='''    # car-body gloss (M-JD: surface tile 1 m = 1024 px/m). hydrant-final: rough_mul 1.25 -> 0.85 conforms the roughness
    # histogram to painted_metal (J1 roughness.hist_w1 0.059 FAIL -> 0.014; median 0.33 -> 0.22, glossier = car paint)
    "paint_vehicle": ("paint", {"rough_mul": 0.85}),'''
assert old in s; open(p,'w',encoding='utf-8').write(s.replace(old,new))
EOF
python -m assetgen.matlib.build 2>&1 | grep -E "paint_vehicle|rror|Trace"; python -m assetgen.judge.measure hydrant 2>&1 | tail -5
```

<details><summary>result: Bash</summary>

```
[conform] paint_vehicle        detail_normal_k 0.123 (refs), rough_spread 1.00, normal_strength 1.00
  surf_paint_vehicle #AC5745: WARN {'swd.albedo': (0.172596, 'WARN')}
  surf_rust_metal #C3BBB7: WARN {'albedo.dielectric_dark': (0.0187, 'WARN'), 'density.albedo': (512.0, 'WARN')}
  surf_rust_metal #FFFFFF: WARN {'density.albedo': (512.0, 'WARN')}
  kit_cutout: density.atlas 3047.6 PASS
  masks: edge core 11.727498176513494 mm (9.021152443471918 texels), coverage {'edge_core': 0.1612104938765858, 'edge_any': 0.31050746969017035, 'cavity': 0.29070808901435097, 'occluded_ao_lt_0.5': 0.23271580915281442, 'streak': 0.4182784426398926}
```

</details>

**tool call:** Bash

```
cd game2; python -m assetgen.judge.measure hydrant 2>&1 | grep -v "^\s*$" | tail -20; grep -n "detail_share" assetgen/out/judge/hydrant/measure.md | cut -c1-120
```

<details><summary>result: Bash</summary>

```
measure props/hydrant: WARN {'PASS': 208, 'INFO': 28, 'WARN': 17} -> game2\assetgen\out\judge\hydrant
  surf_paint_clean #9D4835: WARN {'normal.band_512': (0.0007153993892026792, 'WARN'), 'swd.albedo': (0.157081, 'WARN'), 'roughness.hist_w1': (0.03599, 'WARN')}
  surf_paint_clean #AD5D4C: WARN {'normal.band_512': (0.0007153993892026792, 'WARN'), 'swd.albedo': (0.156556, 'WARN'), 'roughness.hist_w1': (0.03599, 'WARN')}
  surf_paint_clean_gloss #A23F26: WARN {'normal.band_512': (0.0007153993892026792, 'WARN'), 'dists.albedo': (0.369844, 'WARN'), 'swd.albedo': (0.156764, 'WARN'), 'swd.roughness': (0.058363, 'WARN'), 'roughness.hist_w1': (0.041329, 'WARN')}
  surf_paint_vehicle #934230: WARN {'albedo.dielectric_dark': (0.0386, 'WARN'), 'swd.albedo': (0.154081, 'WARN')}
  surf_paint_vehicle #AC5745: WARN {'swd.albedo': (0.172596, 'WARN')}
  surf_rust_metal #C3BBB7: WARN {'albedo.dielectric_dark': (0.0187, 'WARN'), 'density.albedo': (512.0, 'WARN')}
  surf_rust_metal #FFFFFF: WARN {'density.albedo': (512.0, 'WARN')}
  kit_cutout: density.atlas 3047.6 PASS
  masks: edge core 11.727498176513494 mm (9.021152443471918 texels), coverage {'edge_core': 0.1612104938765858, 'edge_any': 0.31050746969017035, 'cavity': 0.29070808901435097, 'occluded_ao_lt_0.5': 0.23271580915281442, 'streak': 0.4182784426398926}
52:| normal.detail_share | 0.221 | - | - | - | **PASS** | shared detail normal (0.6 m 'stucco', weight 0.061) is 22% of 
100:| normal.detail_share | 0.221 | - |
... [686 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; sed -i 's/^DETAIL_SHARE_REF = 0.22 .*/DETAIL_SHARE_REF = 0.24   # hydrant-final: inside the scan'"'"'s resolution the detail is at most 24 % of a band (J1 share <= 0.25)/' assetgen/matlib/conform.py; grep -n "^DETAIL_SHARE_REF" assetgen/matlib/conform.py; python -m assetgen.matlib.build 2>&1 | grep -E "paint|rust_metal|rror"; python -m assetgen.judge.measure hydrant 2>&1 | grep -E "measure props|surf_"; grep -n "detail_share" assetgen/out/judge/hydrant/measure.md | cut -c1-60
```

<details><summary>result: Bash</summary>

```
321:DETAIL_SHARE_REF = 0.24   # hydrant-final: inside the scan's resolution the detail is at most 24 % of a band (J1 share <= 0.25)
[conform] painted_metal        detail_normal_k 0.020 (refs), rough_spread 1.00, normal_strength 1.75
[conform] rust_metal           detail_normal_k 0.066 (refs), rough_spread 1.00, normal_strength 1.00
[conform] paint_worn           detail_normal_k 0.131 (refs), rough_spread 1.00, normal_strength 1.00
[conform] paint_vehicle        detail_normal_k 0.131 (refs), rough_spread 1.00, normal_strength 1.00
[conform] paint_clean          detail_normal_k 0.070 (refs), rough_spread 1.00, normal_strength 1.55
[conform] paint_clean_hd       detail_normal_k 0.079 (refs), rough_spread 1.00, normal_strength 1.05
[conform] paint_clean_gloss_hd detail_normal_k 0.079 (refs), rough_spread 1.00, normal_strength 1.05
[conform] paint_clean_gloss    detail_normal_k 0.070 (refs), rough_spread 1.00, normal_strength 1.55
measure props/hydrant: WARN {'PASS': 208, 'INFO': 28, 'WARN': 17} -> game2\assetgen\out\judge\hydrant
  surf_paint_clean #9D4835: WARN {'normal.band_512': (0.0007190820295548323, 'WARN'), 'swd.albedo': (0.157081, 'WARN'), 'roughness.hist_w1': (0.03599, 'WARN')}
  surf_paint_clean #AD5D4C: WARN {'normal.band_512': (0.0007190820295548323, 'WARN'), 'swd.albedo': (0.156556, 'WARN'), 'roughness.hist_w1': (0.03599, 'WARN')}
  surf_paint_clean_gloss #A23F26: WARN {'normal.band_512': (0.0007190820295548323, 'WARN'), 'dists.albedo': (0.36
... [917 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; sed -i 's/^DETAIL_SHARE_REF = 0.24 .*/DETAIL_SHARE_REF = 0.22   # hydrant-final: inside the scan'"'"'s resolution the detail is at most 22 % of a band (J1 share <= 0.25)/' assetgen/matlib/conform.py; python -m assetgen.matlib.build 2>&1 | grep -E "rror"; python -m assetgen.matlib.j1 --help 2>&1 | head -20
```

<details><summary>result: Bash</summary>

```
usage: j1.py [-h] [--only ONLY] [--crops] [--tag TAG] [--out OUT]

options:
  -h, --help   show this help message and exit
  --only ONLY
  --crops
  --tag TAG
  --out OUT
```

</details>

**tool call:** Bash

```
cd game2; grep -n "tag\|crops" swarm/journal/j1-closeout.md | head; ls godot/labs/material_lab/results/2026-12-18-judge/ | head -30
```

<details><summary>result: Bash</summary>

```
README.md
closeout_swatches.png
j1_after.json
j1_after.md
j1_after1.json
j1_after1.md
j1_after2.json
j1_after2.md
j1_after3.json
j1_after3.md
j1_after4.json
j1_after4.md
j1_after5.json
j1_after5.md
j1_after6.json
j1_after6.md
j1_before.json
j1_before.md
j1_before_refs.json
j1_before_refs.md
j1_closeout.json
j1_closeout.md
j1_test.json
j1_test.md
lab_gpu
se_after
table.md
v2_after
```

</details>

**tool call:** Bash

```
cd game2; head -20 godot/labs/material_lab/results/2026-12-18-judge/j1_closeout.md; python -m assetgen.matlib.j1 --crops --tag hydrant_final 2>&1 | tail -15
```

<details><summary>result: Bash</summary>

```
# J1 per library variant (closeout, 2026-12-18 19:06)

| variant | surface | category | refs | px/m | status | PASS/WARN/FAIL/NO_REF | FAIL / WARN checks |
|---|---|---|---|---|---|---|---|
| rock | rock | cliff_rock | y | 512 | WARN | 17/2/0/0 | WARN albedo.dielectric_dark; WARN density.albedo |
| rock_strata | rock_strata | cliff_rock | y | 512 | WARN | 17/2/0/0 | WARN albedo.dielectric_dark; WARN density.albedo |
| asphalt | asphalt | asphalt | y | 512 | WARN | 20/2/0/0 | WARN density.albedo; WARN normal.detail_share |
| asphalt_dirty | asphalt | asphalt | y | 512 | WARN | 20/2/0/0 | WARN density.albedo; WARN normal.detail_share |
| asphalt_wet | asphalt | asphalt_wet | y | 512 | WARN | 7/1/0/0 | WARN density.albedo |
| dirt | dirt | ground | y | 512 | WARN | 18/2/0/0 | WARN density.albedo; WARN normal.detail_share |
| mud | dirt | mud_wet | y | 512 | WARN | 18/3/0/0 | WARN albedo.dielectric_dark; WARN density.albedo; WARN normal.detail_share |
| gravel | gravel | gravel | y | 512 | WARN | 19/2/0/0 | WARN density.albedo; WARN normal.detail_share |
| concrete | concrete | concrete | y | 512 | WARN | 20/2/0/0 | WARN density.albedo; WARN normal.detail_share |
| concrete_stained | concrete | concrete | y | 512 | WARN | 20/2/0/0 | WARN density.albedo; WARN normal.detail_share |
| brick | brick | brick | y | 512 | WARN | 18/2/0/0 | WARN density.albedo; WARN normal.detail_share |
| brick_sooty | brick | brick | y | 512 | WARN | 17/3/0/0 | WARN albedo.dielectric_dar
... [1974 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; grep -n "crops" swarm/journal/library.md godot/labs/material_lab/results/2026-12-18-judge/README.md | head -5; python -m assetgen.matlib.j1 --tag hydrant_final 2>&1 | grep -c "^\[j1\]"; python -m assetgen.matlib.j1 --tag hydrant_final 2>&1 | grep -E "^\[j1\]" | awk '{print $3}' | sort | uniq -c
```

<details><summary>result: Bash</summary>

```
57
      5 FAIL
      3 INFO
      1 NO_REF
     48 WARN
```

</details>

**tool call:** Bash

```
cd game2; ls -t godot/labs/material_lab/results/2026-12-18-judge/ | head -3; grep "| FAIL |" godot/labs/material_lab/results/2026-12-18-judge/j1_hydrant_final.md
```

<details><summary>result: Bash</summary>

```
j1_hydrant_final.json
j1_hydrant_final.md
README.md
| brick | brick | brick | y | 512 | FAIL | 16/3/1/0 | FAIL normal.band_256; WARN density.albedo; WARN normal.band_4; WARN normal.band_8 |
| brick_sooty | brick | brick | y | 512 | FAIL | 15/4/1/0 | FAIL normal.band_256; WARN albedo.dielectric_dark; WARN density.albedo; WARN normal.band_4; WARN normal.band_8 |
| tiles | tiles | tiles | y | 853 | FAIL | 17/2/1/0 | FAIL normal.band_256; WARN density.albedo; WARN normal.band_32 |
| tiles_dirty | tiles | tiles | y | 853 | FAIL | 17/2/1/0 | FAIL normal.band_256; WARN density.albedo; WARN normal.band_32 |
| siding | siding | wood_siding | y | 640 | FAIL | 17/4/1/0 | FAIL normal.band_256; WARN albedo.ref_p50; WARN density.albedo; WARN normal.band_4; WARN normal.band_shape_4 |
```

</details>

**tool call:** Bash

```
cd game2; python - <<'EOF'
p='assetgen/matlib/conform.py'
s=open(p,encoding='utf-8').read()
old='''        s = S1.get(c) or 0.0
        if nyq and c <= nyq and d >= 1e-3 * dmax:
            w2 = min(w2, DETAIL_SHARE_REF / (1 - DETAIL_SHARE_REF) * s / d)
        r = rr.get(f"normal.band_{c:g}")'''
new='''        s = S1.get(c) or 0.0
        r = rr.get(f"normal.band_{c:g}")
        if nyq and c <= nyq and d >= 1e-3 * dmax:
            cap = DETAIL_SHARE_REF / (1 - DETAIL_SHARE_REF) * s
            if 2 * c > nyq and r is not None:   # band straddling the Nyquist: the scan only half resolves it, the
                cap = max(cap, r[0] * DETAIL_EDGE_P10_MARGIN / (ns * ns) - s)   # detail may lift it to the refs' P10
            w2 = min(w2, max(0.0, cap) / d)'''
assert old in s; s=s.replace(old,new)
s=s.replace("DETAIL_SHARE_REF = 0.22 ","DETAIL_EDGE_P10_MARGIN = 1.4\nDETAIL_SHARE_REF = 0.22 ")
open(p,'w',encoding='utf-8').write(s)
EOF
python -m assetgen.matlib.build 2>&1 | grep -E "rror|brick |tiles |siding |rust_metal|paint_clean |paint_vehicle"; python -m assetgen.matlib.j1 --tag hydrant_final 2>&1 | grep -E "^\[j1\]" | awk '{print $3}' | sort | uniq -c; gre
... [81 more characters cut]
```

<details><summary>result: Bash</summary>

```
[conform] brick                detail_normal_k 0.294 (refs), rough_spread 1.00, normal_strength 1.85
[conform] rust_metal           detail_normal_k 0.063 (refs), rough_spread 1.00, normal_strength 1.00
[conform] tiles                detail_normal_k 0.055 (refs), rough_spread 0.52, normal_strength 2.00
[conform] siding               detail_normal_k 0.535 (refs), rough_spread 1.82, normal_strength 1.45
[conform] paint_vehicle        detail_normal_k 0.123 (refs), rough_spread 1.00, normal_strength 1.00
[conform] paint_clean          detail_normal_k 0.066 (refs), rough_spread 1.00, normal_strength 1.55
      2 FAIL
      3 INFO
      1 NO_REF
     51 WARN
| tiles | tiles | tiles | y | 853 | FAIL | 16/3/1/0 | FAIL normal.band_256; WARN density.albedo; WARN normal.band_32; WARN normal.detail_share |
| tiles_dirty | tiles | tiles | y | 853 | FAIL | 16/3/1/0 | FAIL normal.band_256; WARN density.albedo; WARN normal.band_32; WARN normal.detail_share |
```

</details>

**tool call:** Bash

```
cd game2; python - <<'EOF'
import json
d=json.load(open('godot/labs/material_lab/results/2026-12-18-judge/j1_hydrant_final.json'))
rows = d if isinstance(d,list) else d.get('variants', d)
e = rows['tiles'] if isinstance(rows,dict) else [r for r in rows if r.get('variant')=='tiles'][0]
print(e.keys() if isinstance(e,dict) else e)
ch=e.get('checks',{})
for k,v in sorted(ch.items()):
    if k.startswith('normal'): print(k, v)
EOF
```

<details><summary>result: Bash</summary>

```
dict_keys(['variant', 'surface', 'category', 'metrics_category', 'tile_m', 'px', 'px_per_m', 'refs', 'tints', 'status'])
```

</details>

**tool call:** Bash

```
cd game2; python - <<'EOF'
import json
d=json.load(open('godot/labs/material_lab/results/2026-12-18-judge/j1_hydrant_final.json'))
rows = d if isinstance(d,list) else d.get('variants', d)
e = rows['tiles'] if isinstance(rows,dict) else [r for r in rows if r.get('variant')=='tiles'][0]
t=e['tints'][0] if isinstance(e['tints'],list) else list(e['tints'].values())[0]
print(t.keys())
ch=t.get('checks',{})
for k,v in sorted(ch.items()):
    if k.startswith('normal'): print(k, {a:v.get(a) for a in ('value','ref_p10','ref_p90','status','why')})
EOF
```

<details><summary>result: Bash</summary>

```
dict_keys(['status', 'counts', 'bad', 'key'])
```

</details>

**tool call:** Bash

```
cd game2; python - <<'EOF'
import numpy as np
from PIL import Image
from assetgen.matlib import conform as C, registry as R
import os
T=os.path.join(R.GEN_DIR,'tex')
det=np.asarray(Image.open(os.path.join(T,'detail_normal.png')).convert('RGB'))
for v in ['tiles','rust_metal','paint_clean']:
    s,p=R.VARIANTS[v]; tile=p.get('tile_m',R.SURFACES[s][0])
    n=np.asarray(Image.open(os.path.join(T,f'{s}_normal.jpg')).convert('RGB'))
    S,nyq=C.band_energy(*C._slopes(n), n.shape[1]/tile); D,_=C.band_energy(*C._slopes(det), det.shape[1]/0.6)
    rr=C.ref_ranges(v,s)
    print(v,'nyq',nyq)
    for c in C.BAND_CENTRES:
        r=rr.get(f'normal.band_{c:g}')
        print(f'  {c:5g} S {S.get(c) or 0:.2e} D {D.get(c) or 0:.2e} ref', None if r is None else tuple(f'{x:.1e}' for x in r))
EOF
```

<details><summary>result: Bash</summary>

```
tiles nyq 426.6666666666667
      1 S 4.07e-10 D 0.00e+00 ref None
      2 S 2.40e-06 D 2.36e-10 ref None
      4 S 2.09e-05 D 1.88e-09 ref ('1.8e-05', '5.1e-05', '8.2e-04')
      8 S 1.55e-04 D 7.22e-09 ref ('5.4e-05', '1.3e-04', '1.7e-03')
     16 S 9.19e-04 D 4.28e-08 ref ('1.6e-04', '7.3e-04', '5.4e-03')
     32 S 2.59e-03 D 4.41e-07 ref ('1.0e-03', '3.0e-03', '8.1e-03')
     64 S 9.24e-04 D 5.53e-06 ref ('1.2e-03', '7.3e-03', '4.3e-02')
    128 S 2.33e-04 D 6.04e-02 ref ('9.4e-04', '9.2e-03', '4.1e-02')
    256 S 7.30e-05 D 6.74e-02 ref ('1.0e-03', '8.6e-03', '6.8e-02')
    512 S 9.85e-06 D 8.05e-03 ref ('8.4e-04', '5.0e-03', '3.8e-02')
   1024 S 0.00e+00 D 0.00e+00 ref None
   2048 S 0.00e+00 D 0.00e+00 ref None
rust_metal nyq 256.0
      1 S 5.72e-07 D 0.00e+00 ref None
      2 S 2.34e-06 D 2.36e-10 ref ('4.6e-07', '1.9e-05', '2.9e-05')
      4 S 1.19e-05 D 1.88e-09 ref ('1.4e-06', '5.9e-05', '1.2e-04')
      8 S 6.22e-05 D 7.22e-09 ref ('2.2e-06', '1.7e-04', '5.5e-04')
     16 S 1.97e-04 D 4.28e-08 ref ('6.6e-06', '4.6e-04', '1.1e-03')
     32 S 3.53e-04 D 4.41e-07 ref ('7.9e-06', '1.0e-03', '2.3e-03')
     64 S 5.20e-04 D 5.53e-06 ref ('2.6e-05', '2.1e-03', '5.5e-03')
    128 S 6.64e-04 D 6.04e-02 ref ('1.3e-04', '4.6e-03', '1.3e-02')
    256 S 3.39e-04 D 6.74e-02 ref ('3.1e-04', '5.2e-03', '3.3e-02')
    512 S 2.55e-06 D 8.05e-03 ref ('1.9e-04', '2.1e-03', '1.5e-02')
   1024 S 0.00e+00 D 0.00e+00 ref None
   2048 S 0.00e+00 D 0.00e+00 ref No
... [737 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; python - <<'EOF'
p='assetgen/matlib/conform.py'
s=open(p,encoding='utf-8').read()
old='''            if 2 * c > nyq and r is not None:   # band straddling the Nyquist: the scan only half resolves it, the
                cap = max(cap, r[0] * DETAIL_EDGE_P10_MARGIN / (ns * ns) - s)   # detail may lift it to the refs' P10'''
new='''            if r is not None:   # a band the scan lacks (under the refs' P10, e.g. Nyquist edge bands of 512 px/m
                cap = max(cap, r[0] * DETAIL_EDGE_P10_MARGIN / (ns * ns) - s)   # maps) may be lifted to the P10'''
assert old in s; s=s.replace(old,new)
open(p,'w',encoding='utf-8').write(s)
EOF
python -m assetgen.matlib.build 2>&1 | grep -E "rror|brick |tiles |siding |rust_metal|paint_clean |paint_vehicle"; python -m assetgen.matlib.j1 --tag hydrant_final 2>&1 | grep -E "^\[j1\]" | awk '{print $3}' | sort | uniq -c; grep "| FAIL |" godot/labs/material_lab/results/2026-12-18-judge/j1_hydrant_final.md
```

<details><summary>result: Bash</summary>

```
[conform] brick                detail_normal_k 0.745 (refs), rough_spread 1.00, normal_strength 1.00
[conform] rust_metal           detail_normal_k 0.063 (refs), rough_spread 1.00, normal_strength 1.00
[conform] tiles                detail_normal_k 0.187 (refs), rough_spread 0.52, normal_strength 1.15
[conform] siding               detail_normal_k 0.985 (refs), rough_spread 1.82, normal_strength 1.05
[conform] paint_vehicle        detail_normal_k 0.123 (refs), rough_spread 1.00, normal_strength 1.00
[conform] paint_clean          detail_normal_k 0.066 (refs), rough_spread 1.00, normal_strength 1.55
      3 INFO
      1 NO_REF
     53 WARN
```

</details>

**tool call:** Bash

```
cd game2; grep -n "hydrant" assetgen/src/props/specs_props.py | head; grep -n "hydrant" assetgen/src/props/street.py | head; sed -n 1,200p assetgen/out/judge/hydrant/round_2/report.md | grep -i -B2 -A5 "pitting\|chips on\|facet" | head -60
```

<details><summary>result: Bash</summary>

```
83:    "hydrant":               dict(size=(None, None, 0.778), tris=6400, collide=True, **C12,  # M-HP hero prop (C21/C22)
85:                                        "region:hp_hydrant_cap_ring"],
1:"""v2 street furniture (C12-native): mailbox, picket_fence, hydrant, traffic_light, bus_stop, road_sign_post
75:# ----------------------------------------------------------------------------- hydrant
76:# M-HP hero prop (C21 blind bench, C22 wear masks). US dry-barrel hydrant: ground flange with a bolt ring, barrel
81:HYD_RED = "#A63E22"       # fire-hydrant red (wear lane pigment guidance; sun_fade in the masks chalks it)
196:    k.panel("hp_hydrant_cap_ring", (0, 0, 0), (2 * rf, 2 * rf), xf=T(*(p0 + d * (tf + hb + 0.0004))) @ rot(z=yaw + 90))
210:def build_hydrant():
211:    """US dry-barrel fire hydrant, 0.78 m to the operating nut, pumper nozzle faces -Y, hose nozzles +-X. Not a toy:
587:    "hydrant": build_hydrant,
601:# min(gate 4 row, spec tris) because check_props.py holds the spec value. hydrant: masks live in its spec row (infra).
- [crop:front_7 vs L10] right vertical rib: hard unbevelled edge
- [crop:left_6 vs L1] body surface: dark scratch flecks are evenly distributed everywhere with similar shape, a repetitive overlay
- [crop:left_6 vs L1] right side bolt head: small bolt has a hard faceted hex silhouette and blobby rust cap
- [crop:left_6 vs L1] left silhouette step: step in the casting is a hard angular kink with no bevel highlight
- [crop:left_6 vs L1] body: dar
... [364 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; sed -n 80,92p assetgen/src/props/specs_props.py; grep -n "chip_\|edge_width\|grime\|WEAR_PRESETS\|painted_steel\|cast_iron" assetgen/matlib/registry.py | head -60; grep -c . assetgen/out/judge/hydrant/round_2/report.md; grep -i "pitting\|open face\|chips" assetgen/out/judge/hydrant/round_2/report.md | head -20
```

<details><summary>result: Bash</summary>

```
mats=["surf_paint_worn", "surf_wood_weathered"] + _r("mail_us", "se_mail_number"), front=()),
    "picket_fence":          dict(size=(3.0, None, 1.1), tris=600, collide=True, **C12, mats=["surf_paint_worn"],
                                  exact_x=(-1.5, 1.5), front=()),
    "hydrant":               dict(size=(None, None, 0.778), tris=6400, collide=True, **C12,  # M-HP hero prop (C21/C22)
                                  mats=["surf_paint_clean", "surf_paint_clean_gloss", "surf_paint_vehicle", "surf_rust_metal",
                                        "region:hp_hydrant_cap_ring"],
                                  # wear by exposure: clean (matte) = exposed parts (heavy chips), gloss = sheltered barrel (light)
                                  masks={"preset": "painted_steel_abandoned", "chip": 0.5, "chip_scale": 0.2, "chip_exposure": 0.8,
                                         "chip_patch": 0.8,
                                         "chip_color": "#5E3A2C", "chip_metal": 0.3, "rust": 0.6, "streaks": 0.6,
                                         "grime": 0.6, "dust": 0.5, "mud": 0.5, "mud_color": "#574A3A",
                                         "mud_height": 0.10, "sun_fade": 0.5, "px": 1024, "streak_len": 0.15,
                                         "edge_width_m": 0.025, "edge_falloff": 1.3,
58:    "glass": (2.0, "plain"),            # procedural grime / smudge / rain-run mask (transparent shader)
150:    # showed the same stamped blotch): for assets exported 
... [3114 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; sed -n 92,100p assetgen/src/props/specs_props.py; grep -n "defect\|^##\|^- " assetgen/out/judge/hydrant/round_2/report.md | head -70
```

<details><summary>result: Bash</summary>

```
"edge_width_m": 0.025, "edge_falloff": 1.3,
                                         "surf_paint_clean_gloss": {"chip": 0.32},  # sheltered barrel
                                         "surf_paint_clean": {"chip": 0.75},  # exposed
                                         "surf_paint_vehicle": {"chip": 0.25, "chip_patch": 0.0},  # hardware: edges / corners only
                                         "surf_rust_metal": {"chip": 0.0, "rust": 0.0, "dust": 0.2}},
                                  bevel=False),  # chamfers modelled (nuts); C22 bevel would add ~1800 tris
    "traffic_light":         dict(size=(None, None, 6.45), tris=1200, collide=True, **C12, offcentre=True,
                                  mats=["surf_paint_worn", "region:traffic_lenses"], front=("region:traffic_lenses", "")),
    "bus_stop":              dict(size=(3.8, None, 2.58), tris=1500, collide=True, **C12,
8:## J1 measurements
67:## J3 pairwise ladder position
114:- [crop:front_7 vs L10] lower body: dark scratch specks are scattered evenly with similar size and orientation, reading as an overlaid stamp rather than wear driven by shape
115:- [crop:front_7 vs L10] right edge vertical rib: rib has a razor-hard silhouette edge with no bevel highlight
116:- [crop:front_7 vs L10] upper left cap nut: rust chipping on the pentagon nut is so heavy and uniform it looks like a noise mask rather than edge wear
117:- [crop:front_7 vs L10] lower body: uniform dark flecks
118:- [crop:front_7 vs L10] upper right n
... [4941 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; sed -n 75,330p assetgen/src/props/street.py
```

<details><summary>result: Bash</summary>

```
# ----------------------------------------------------------------------------- hydrant
# M-HP hero prop (C21 blind bench, C22 wear masks). US dry-barrel hydrant: ground flange with a bolt ring, barrel
# with a cast parting seam, nozzle section, bolted bonnet flange, domed bonnet, weather shield + pentagon operating
# nut; 4.5" pumper nozzle to -Y and two 2.5" hose nozzles to +-X, each capped (pentagon nut, wrench lugs, chain eye)
# and chained to a lug on the barrel. Everything painted on surf_paint_clean (wear = C22 masks: chips on rims and
# bolts, grime in crevices, rust streaks, mud from the ground); chains bare rusty steel.
HYD_RED = "#A63E22"       # fire-hydrant red (wear lane pigment guidance; sun_fade in the masks chalks it)
HYD_CAP = "#8A321E"       # caps / nut repainted a touch darker
HYD_FADE = "#C9A496"      # sun-bleached chalky red on top faces


def _hyd_link(k, c, d, up, mat, L=0.021, W=0.012, r=0.0015, sides=4, ring=8):
    """One oval chain link centred at c, long axis d, plane spanned by d and `up`."""
    import bmesh
    d = d.normalized()
    s = up.cross(d).normalized()   # link plane normal
    u = d.cross(s).normalized()    # in-plane side axis
    b = bmesh.new()
    rings = []
    for i in range(ring):
        a = 2 * math.pi * i / ring
        p = c + d * (L / 2 - r) * math.cos(a) + u * (W / 2 - r) * math.sin(a)
        t = (-d * (L / 2 - r) * math.sin(a) + u * (W / 2 - r) * math.cos(a)).normalized()
        n1 = t.cross(s).normalized()
        
... [12742 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; grep -n "def lathe" -A30 assetgen/src/props/lib.py | head -45; grep -n "def to_object" -A25 assetgen/src/props/lib.py | grep -n "smooth\|normal\|auto"
```

<details><summary>result: Bash</summary>

```
386:    def lathe(self, profile, segs, mat, xf=None, color=(1, 1, 1), smooth=True, cap_lo=False, cap_hi=False,
387-              phase=0.0, face_mats=None, jitter=None, wrap_repeat=1):
388-        """Revolve profile [(r, z), ...] around local Z. face_mats: per-profile-segment material names; an entry
389-        "region:<name>" wraps that atlas region around the band (wrap_repeat times round; v = up the band)."""
390-        b = bmesh.new()
391-        rings = []
392-        for k, (r, z) in enumerate(profile):
393-            if r < 1e-6:
394-                rings.append([b.verts.new((0, 0, z))] * segs)
395-                continue
396-            ring = []
397-            for s in range(segs):
398-                a = 2 * math.pi * s / segs + phase
399-                rr = r * (jitter(k, s) if jitter else 1.0)
400-                ring.append(b.verts.new((rr * math.cos(a), rr * math.sin(a), z)))
401-            rings.append(ring)
402-        fm = []
403-        wrap = any(m and m.startswith("region:") for m in (face_mats or []))
404-        uvl = b.loops.layers.uv.new("UVMap") if wrap else None
405-        for k in range(len(rings) - 1):
406-            for s in range(segs):
407-                q = [rings[k][s], rings[k][(s + 1) % segs], rings[k + 1][(s + 1) % segs], rings[k + 1][s]]
408-                f = b.faces.new(_dedupe(q))
409-                f.smooth = smooth
410-                fm.append(face_mats[k] if face_mats else None)
411-                if wrap and fm[-1] and
... [418 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; grep -n "WEIGHTED_NORMAL\|weighted" assetgen/matlib/bl.py | head; grep -n "hydrant" assetgen/src/props/build.py | head
```

<details><summary>result: Bash</summary>

```
863:            w = ob.modifiers.new("c22_wnormal", "WEIGHTED_NORMAL")
1090:    how far the surface within `radius` drops below its tangent plane (weighted 1 - (d / r)^2, only points on the same
```

</details>

**tool call:** Bash

```
cd game2; sed -n 800,900p assetgen/matlib/bl.py
```

<details><summary>result: Bash</summary>

```
return f(A, 3), f(B, 3), np.array(W, np.float64), f(N1, 3), f(N2, 3), np.array(S, np.float64)


def _bevel_weights(ob, angle, width, rel, materials=None):
    """Edge bevel weights: 0 below `angle`, else min(1, rel x smallest adjacent face dimension / width), so a 3 cm
    bar gets a ~6 mm bevel instead of turning into a pipe (no pillowing), big panels get the full width."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    lay = bm.edges.layers.float.get("bevel_weight_edge") or bm.edges.layers.float.new("bevel_weight_edge")
    lo = math.radians(angle)
    sc = max(abs(v) for v in ob.matrix_world.to_scale())
    names = [m.name if m else "" for m in ob.data.materials]
    ok = None if materials is None else {i for i, n in enumerate(names) if n in set(materials)}
    for e in bm.edges:
        w = 0.0
        if ok is not None and not any(f.material_index in ok for f in e.link_faces):
            pass   # materials filter: only edges touching a listed material get a bevel
        elif len(e.link_faces) == 2 and e.calc_face_angle(0.0) > lo:
            w = min(1.0, rel * sc * min(_face_size(e.link_faces[0]), _face_size(e.link_faces[1])) / width)
        e[lay] = w
    bm.to_mesh(ob.data)
    bm.free()


def bevel(objects=None, width=0.015, segments=2, angle=30.0, max_tris=None, rel=0.2, profile=0.5,
          materials=None) -> dict:
    """C22: Bevel + Weighted Normal on hard edges (> `angle` deg), applied to the mesh data. Welds coincident
    vertices first (bevels need co
... [3666 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; python - <<'EOF'
p='assetgen/src/props/specs_props.py'
s=open(p,encoding='utf-8').read()
old='''                                  # wear by exposure: clean (matte) = exposed parts (heavy chips), gloss = sheltered barrel (light)
                                  masks={"preset": "painted_steel_abandoned", "chip": 0.5, "chip_scale": 0.2, "chip_exposure": 0.8,
                                         "chip_patch": 0.8,
                                         "chip_color": "#5E3A2C", "chip_metal": 0.3, "rust": 0.6, "streaks": 0.6,
                                         "grime": 0.6, "dust": 0.5, "mud": 0.5, "mud_color": "#574A3A",
                                         "mud_height": 0.10, "sun_fade": 0.5, "px": 1024, "streak_len": 0.15,
                                         "edge_width_m": 0.025, "edge_falloff": 1.3,
                                         "surf_paint_clean_gloss": {"chip": 0.32},  # sheltered barrel
                                         "surf_paint_clean": {"chip": 0.75},  # exposed
                                         "surf_paint_vehicle": {"chip": 0.25, "chip_patch": 0.0},  # hardware: edges / corners only'''
new=''
... [1758 more characters cut]
```

<details><summary>result: Bash</summary>

```
188:    "rust": "rust_metal", "rust_dark": "rust_metal", "steel_rust": "rust_metal", "cart_metal": "rust_metal",
267:    "rust": 0.0,                    # 0..1 rust bloom on edges / cavities + streaks running down from them
271:    "chip_exposure": 0.0,           # 0..1 chip amount x exposure: tops + kick zone (10-45 cm) more, mid walls less
283:    "painted_steel": {"mask_ao": 0.8, "chip": 0.45, "chip_metal": 0.45, "grime": 0.5, "dust": 0.3, "rust": 0.3,
286:                                "rust": 0.7, "streaks": 0.9, "mud": 0.5, "mud_height": 0.25, "sun_fade": 0.6, "decal_wear": 0.55},
288:                 "dust": 0.5, "rust": 0.15, "streaks": 0.4, "mud": 0.45, "mud_height": 0.2, "sun_fade": 0.4, "decal_wear": 0.35},
290:    "concrete": {"mask_ao": 0.8, "grime": 0.6, "dust": 0.3, "mud": 0.4, "mud_height": 0.3, "rust": 0.1,
294:    "bare_steel": {"mask_ao": 0.8, "chip": 0.0, "chip_metal": 0.0, "grime": 0.5, "dust": 0.3, "rust": 0.35,
300:             "sun_fade_side": 0.6, "streaks": 0.3, "rust": 0.0},
```

</details>

## Agent

Now the builder geometry: smooth nuts with weighted normals, lighter chain links, more cap segments.

**tool call:** Bash

```
cd game2; python - <<'EOF'
p='assetgen/src/props/street.py'
s=open(p,encoding='utf-8').read()
reps=[
('''def _hyd_link(k, c, d, up, mat, L=0.021, W=0.012, r=0.0015, sides=4, ring=8):''',
 '''def _hyd_link(k, c, d, up, mat, L=0.021, W=0.012, r=0.0015, sides=4, ring=6):'''),
('''    b.faces.new(top)
    k.add(b, mat, xf, smooth=False)''',
 '''    b.faces.new(top)
    # smooth + face-area weighted normals (build_hydrant): flat faces stay flat, the chamfers carry the turn and catch
    # the light like a cast / forged bevel (critics round 2: "hard faceted hex silhouette, no bevel")
    k.add(b, mat, xf, smooth=True)'''),
('''    SEG = 36''','''    SEG = 40   # hydrant-final: 36 -> 40 (bonnet / flange rims read round), + weighted normals'''),
('''        eyes.append(_hyd_nozzle(k, Vector((sx, 0, 0)), 0.462, (0.036, 0.042), (0.048, 0.032), (0.017, 0.017), paint,
                                gloss, 20, rng.uniform(0, 1.2), hw))''',
 '''        eyes.append(_hyd_nozzle(k, Vector((sx, 0, 0)), 0.462, (0.036, 0.042), (0.048, 0.032), (0.017, 0.017), paint,
                                gloss, 24, rng.uniform(0, 1.2), hw))'''),
('''    ob = k.to_object()
    _sharpe
... [1121 more characters cut]
```

<details><summary>result: Bash</summary>

```
#!/usr/bin/env bash
# Rebuild the C6 prop GLBs (C12 material library), run Blender gates, render review views, then Godot import
# (+ C12 import hook for new GLBs) + headless check.
# Usage: bash assetgen/build_props.sh [--only a,b] [--no-render] [--no-godot] [--no-matlib]
set -u
cd "$(dirname "$0")/.."
B="/c/Program Files/Blender Foundation/Blender 5.1/blender.exe"
G="~/Downloads/Godot_v4.6.3-stable_win64.exe/Godot_v4.6.3-stable_win64_console.exe"
ONLY=()
RENDER=1
GODOT=1
MATLIB=1
while [ $# -gt 0 ]; do
  case "$1" in
    --only) ONLY=(--only "$2"); shift ;;
    --no-render) RENDER=0 ;;
    --no-godot) GODOT=0 ;;
    --no-matlib) MATLIB=0 ;;
  esac
  shift
done
if [ "$MATLIB" = 1 ]; then  # atlas regions (decals/props.py) + library materials; locked, idempotent
  python -m assetgen.matlib.build 2>&1 | tail -3
  [ "${PIPESTATUS[0]}" = 0 ] || { echo "[build] matlib build FAILED"; exit 1; }
fi
"$B" -b --factory-startup --python assetgen/src/props/build.py -- "${ONLY[@]}" 2>&1 | grep "\[build\]\|Error\|Traceback"
python assetgen/src/props/specs.py >/dev/null  # props_specs.json for godot_check
"$B" -b --factory-startup --python assetgen/src/props/check_props.py -- "${ONLY[@]}" 2>&1 | grep "^PASS\|^FAIL\|^    -\|^GATES\|Traceback"
gate_rc=${PIPESTATUS[0]}
if [ "$RENDER" = 1 ]; then
```

</details>

**tool call:** Bash

```
cd game2; bash assetgen/build_props.sh --only hydrant --no-render 2>&1 | tail -30
```

<details><summary>result: Bash</summary>

```
[conform] paint_clean_gloss_hd detail_normal_k 0.074 (refs), rough_spread 1.00, normal_strength 1.05
[conform] paint_clean_gloss    detail_normal_k 0.066 (refs), rough_spread 1.00, normal_strength 1.55
[matlib] 173 materials, manifest -> game2\godot\assets\gen\matlib\matlib.json
[build] hydrant                  tris= 6388/6400 objs=['Hydrant', 'Hydrant-convcolonly'] masks=painted_steel_abandoned c12={'kit': 0, 'kept': 0, 'surf': 3415, 'panel': 3, 'auto': 0, 'masks': {'px': 1024, 'texel_mm': 1.3, 'coverage': 0.499, 'ao_dist': 0.273, 'streak_len': 0.15, 'edge_width': 0.04, 'edge_width_m': 0.015, 'edge_falloff': 1.3, 'wear_k_parts': 0, 'hard_edges': 2848, 'ground_z': 0.0, 'seconds': 12.3}} mats=['kit_cutout', 'surf_paint_clean', 'surf_paint_clean_gloss', 'surf_paint_vehicle', 'surf_rust_metal']
[build] done, failed=[]
PASS hydrant: tris=6388/6400 size=(0.35, 0.36, 0.78) min_z=0.000 hulls=1 mats=['kit_cutout', 'region:hp_hydrant_cap_ring', 'surf_paint_clean', 'surf_paint_clean_gloss', 'surf_paint_vehicle', 'surf_rust_metal']
GATES: 1/1 PASS
PASS hydrant: tris=6388 aabb_pos=(-0.18, 0.00, -0.15) size=(0.35, 0.78, 0.36) bodies=1 convex_shapes=1 mats=surf_paint_clean,surf_paint_clean_gloss,surf_paint_vehicle,surf_rust_metal,kit_cutout
GODOT_CHECK: 1/1 PASS
```

</details>

**tool call:** Bash

```
cd game2; python -m assetgen.judge.measure hydrant 2>&1 | grep -E "measure props|surf_|masks"
```

<details><summary>result: Bash</summary>

```
measure props/hydrant: WARN {'PASS': 208, 'INFO': 28, 'WARN': 17} -> game2\assetgen\out\judge\hydrant
  surf_paint_clean #9C4834: WARN {'normal.band_512': (0.0007153993892026792, 'WARN'), 'swd.albedo': (0.156564, 'WARN'), 'roughness.hist_w1': (0.03599, 'WARN')}
  surf_paint_clean #AD5D4B: WARN {'normal.band_512': (0.0007153993892026792, 'WARN'), 'swd.albedo': (0.157652, 'WARN'), 'roughness.hist_w1': (0.03599, 'WARN')}
  surf_paint_clean_gloss #A13F26: WARN {'normal.band_512': (0.0007153993892026792, 'WARN'), 'dists.albedo': (0.369853, 'WARN'), 'swd.albedo': (0.156729, 'WARN'), 'swd.roughness': (0.058363, 'WARN'), 'roughness.hist_w1': (0.041329, 'WARN')}
  surf_paint_vehicle #934230: WARN {'albedo.dielectric_dark': (0.0386, 'WARN'), 'swd.albedo': (0.154081, 'WARN')}
  surf_paint_vehicle #AC5745: WARN {'swd.albedo': (0.172596, 'WARN')}
  surf_rust_metal #C3BBB7: WARN {'albedo.dielectric_dark': (0.0187, 'WARN'), 'density.albedo': (512.0, 'WARN')}
  surf_rust_metal #FFFFFF: WARN {'density.albedo': (512.0, 'WARN')}
  masks: edge core 8.361576403275132 mm (6.4319818486731775 texels), coverage {'edge_core': 0.12441751741246064, 'edge_any': 0.24368094647457303, 'cavity': 0.28874725694113157, 'occluded_ao_lt_0.5': 0.22715389752886175, 'streak': 0.41207518366568074}
```

</details>

**tool call:** Bash

```
cd game2; python assetgen/bench/render.py --swatch paint_clean 2>&1 | tail -3; python assetgen/render/views.py godot/assets/gen/props/hydrant.glb 2>&1 | tail -3
```

<details><summary>result: Bash</summary>

```
[bench] game2\assetgen\out\judge\swatch\paint_clean was rendered with another bench / inputs (bench 603724a2): pass --force-new to move it aside (never deleted)
[views] 1 GLB(s) to render
[views] 1/1 sheets in 6 s (1 Blender processes) -> game2\assetgen\out\views
```

</details>

**tool call:** Bash

```
cd game2; python assetgen/bench/render.py --swatch paint_clean --force-new 2>&1 | tail -3; ls -t assetgen/out/judge/swatch/paint_clean/ | head; ls -t assetgen/out/views | head -3
```

<details><summary>result: Bash</summary>

```
[bench] moved old paint_clean -> paint_clean@603724a2_20261218193437
[bench] swatch paint_clean: 33 configs in 21 s -> assetgen/out/judge/swatch/paint_clean
ladder.json
knob_rough_0
knob_rough_0.25
knob_rough_0.5
knob_rough_0.75
knob_normal_0
knob_normal_0.25
knob_normal_0.5
knob_normal_0.75
knob_detail_0
index.json
body
ugprops
```

</details>

**tool call:** Bash

```
cd game2; ls assetgen/out/judge/swatch/paint_clean/ | head -40; ls assetgen/out/judge/swatch/paint_clean/knob_detail_0; find assetgen/out/views -name "hydrant*" -newer assetgen/src/props/street.py
```

<details><summary>result: Bash</summary>

```
L0
L1
L10
L2
L3
L4
L5
L6
L7
L8
L9
head.png
head_mask.png
head_n.png
knob_albedo_1
knob_albedo_1.189
knob_albedo_1.414
knob_albedo_16
knob_albedo_2
knob_albedo_2.828
knob_albedo_32
knob_albedo_4
knob_albedo_5.657
knob_albedo_64
knob_albedo_8
knob_detail_0
knob_detail_0.25
knob_detail_0.5
knob_detail_0.75
knob_detail_1
knob_normal_0
knob_normal_0.25
knob_normal_0.5
knob_normal_0.75
knob_normal_1
knob_rough_0
knob_rough_0.25
knob_rough_0.5
knob_rough_0.75
knob_rough_1
crops
done.json
head.png
head_mask.png
head_n.png
rake.png
assetgen/out/views/props/hydrant.json
assetgen/out/views/props/hydrant.png
```

</details>

**tool call:** Read `game2\assetgen\out\judge\swatch\paint_clean\head.png`

```
{
 "file_path": "game2\\assetgen\\out\\judge\\swatch\\paint_clean\\head.png"
}
```

<details><summary>result: Read `game2\assetgen\out\judge\swatch\paint_clean\head.png`</summary>

```
[image viewed by the agent; not embedded]
```

</details>

**tool call:** Read `game2\assetgen\out\views\props\hydrant.png`

```
{
 "file_path": "game2\\assetgen\\out\\views\\props\\hydrant.png"
}
```

<details><summary>result: Read `game2\assetgen\out\views\props\hydrant.png`</summary>

```
[image viewed by the agent; not embedded]
```

</details>

**tool call:** Bash

```
cd game2/godot; G="~/Downloads/Godot_v4.6.3-stable_win64.exe/Godot_v4.6.3-stable_win64_console.exe"; timeout 900 "$G" --headless --path . --import 2>&1 | grep -iE "error|lock" | head; echo rc=$?
```

<details><summary>result: Bash</summary>

```
rc=0
```

</details>

**tool call:** Bash

```
cd game2; python harness/run.py 2>&1 | tail -25
```

<details><summary>result: Bash</summary>

```
[12] body
    PASS present: 5/5 preset GLBs in body/
    PASS fresh: every GLB newer than the spec
    PASS bones: one Skeleton3D with the shared 23-bone set (Godot humanoid names) in each
    PASS skinned: every mesh skinned
    PASS height: Body heights within 2%: civilian_m 1.78, civilian_f 1.66, soldier 1.82, scientist 1.74, infected_thin 1.76
    PASS tris: <= 6000: civilian_m 3638, civilian_f 3778, soldier 4462, scientist 5465, infected_thin 3788
    PASS surfaces: <= 6 library surfaces: civilian_m 3, civilian_f 3, soldier 6, scientist 4, infected_thin 3

#   gate        status detail
--- ----------  ------ ------------------------------------------------------------
1   import      PASS   import ok, 119 scripts compile, main.tscn boots 120 frames headless (5.5 s); 0 errors, 9 warning(s)
2   scenes      PASS   51 pass, 0 warn, 0 fail, 0 skip
3   ground      WARN   24 pass, 5 warn, 0 fail, 0 skip; first: road_spawn: PlayerSpawn is 7.6 m from a road centreline (info: the spawn clearing is mud, the road climbs NE) [level load 59 ms, instantiate 0 ms, _ready 4426 ms]
3b  budget      PASS   11 pass, 0 warn, 0 fail, 0 skip [37 lights (0 shadowed), 4186 particles, terrain 192k tris, underground 66k + dressing 131k tris]
4   assets      PASS   381 pass, 0 warn, 0 fail, 0 skip (118/118 C6/C7 assets built)
5   screenshot  SKIP   pass --screenshot (and --overview / --minimap / --locations) to render main.tscn
6   carve       WARN   6 pass, 1 warn, 0 fail, 0 skip; 
... [547 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; grep -n "surf_paint_vehicle" -A12 assetgen/out/judge/hydrant/measure.md | grep -E "hist_w1|swd.roughness|detail_share" | cut -c1-90; grep -n "edge_width_mm" assetgen/out/judge/hydrant/measure.md | cut -c1-120; ls swarm/journal/hydrant-final.md 2>/dev/null
```

<details><summary>result: Bash</summary>

```
Exit code 2
371:| wear.edge_width_mm | 8.36 | 1.847 | 10.53 | - | **PASS** | mask convex-edge core band 8.4 mm vs worn-patch widths
```

</details>

**tool call:** Bash

```
cd game2; awk '/^## surf_paint_vehicle/{f=1} f&&/hist_w1|swd.roughness|detail_share/{print substr($0,1,90)} /^## surf_rust/{f=0}' assetgen/out/judge/hydrant/measure.md
```

<details><summary>result: Bash</summary>

```
| normal.detail_share | 0.221 | - | - | - | **PASS** | shared detail normal (0.6 m 'stucco
| roughness.hist_w1 | 0.01391 | 0.000964 | 0.1077 | 0.01813 | **PASS** | 0.77x the scan-vs
| swd.roughness | 0.0199 | 0.001622 | 0.1911 | 0.03726 | **PASS** | 0.53x the scan-vs-scan
| normal.detail_share | 0.221 | - | - | - | **PASS** | shared detail normal (0.6 m 'stucco
| roughness.hist_w1 | 0.01391 | 0.000964 | 0.1077 | 0.01813 | **PASS** | 0.77x the scan-vs
| swd.roughness | 0.0199 | 0.001622 | 0.1911 | 0.03726 | **PASS** | 0.53x the scan-vs-scan
```

</details>

**tool call:** Write `game2\swarm\journal\hydrant-final.md`

```
{
 "file_path": "game2\\swarm\\journal\\hydrant-final.md",
 "content": "# hydrant-final lane journal\n\n- STARTED 2026-12-18: J1 regression (detail_share), paint_vehicle roughness FAIL, critic round-2 defects on ours.\n- LIVE: `conform._w_ref` (refs path of the shared detail-normal weight) now caps the detail relative to the scan's own\n  (equalised) band energy: in every band c <= the scan's Nyquist, w^2 detail <= DETAIL_SHARE_REF (0.22) of the band,\n  except that a band the scan lacks (under the refs' P10) may be lifted to P10 x DETAIL_EDGE_P10_MARGIN (1.4) (needed by\n  brick / tiles / siding, whose 512-853 px/m maps don't resolve band 256). NORMAL_EQ can no longer hand a lowered band\n  to the 0.6 m layer. Paint detail_normal_k 0.61 -> 0.066 (paint_clean, ns refit 1.0 -> 1.55), paint 0.57 -> 0.12,\n  rust_metal -> 0.063.\n- registry `paint_vehicle` rough_mul 1.25 -> 0.85 (histogram fit vs painted_metal refs; median 0.33 -> 0.22, car gloss).\n- specs_props hydrant masks: chip_exposure .8 -> .3, chip_patch .8 -> .1, edge_width_m .025 -> .015, grime .6 -> .75,\n  mud .55, rust .45; hardware (paint_vehicle) chip .2, exposure 0, rust .2 (no whole-nut ru
... [1269 more characters cut]
```

<details><summary>result: Write `game2\swarm\journal\hydrant-final.md`</summary>

```
File created successfully at: game2\swarm\journal\hydrant-final.md (file state is current in your context — no need to Read it back)
```

</details>

## Agent

All four steps are done and every done condition is met: `measure hydrant` has 0 FAIL (was 2), library J1 is 57/57 non-FAIL, and the full harness passes.

1. **detail_share:** in `conform._w_ref`, the shared detail layer may now add at most 22% of the scan's own energy in each band. A band the scan barely has may still be filled up to the references' low end; brick, tiles and siding need that. Share went from 0.86–0.96 to 0.22 on all four surfaces.
2. **paint_vehicle:** `rough_mul` 1.25 → 0.85, so it is glossier than before. hist_w1 went from 0.0588 FAIL to 0.0139 PASS.
3. **Hydrant:** chip patches and exposure cut and the chip band narrowed to 15 mm. Nuts are smooth-shaded with area-weighted normals, cap and bonnet rims have more segments, and it uses 6388 of 6400 tris.

One new borderline WARN: paint_clean band 512 sits just under the reference minimum (7.15e-4 vs 7.25e-4). Journal: `swarm/journal/hydrant-final.md`.
