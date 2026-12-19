# M-JUDGE code map: material library (C12/C20/C22), for the C23 judge

2026-12-18. `R` = `assetgen/matlib/registry.py`, `SI` = `godot/core/matlib/surface.gdshaderinc`, `WI` = `wear.gdshaderinc`.

## 1. Surfaces and variants
`cc0.process` (cc0.py:85): ambientCG `1K-JPG` → `SIZE=1024` (cc0.py:58) or `HIRES` 4K → 2560 (cc0.py:61), ORM =
(AO, Roughness, Metal), then `POST` (cc0.py:204). Procedural sets:
`texgen.SURFACE_GEN` (texgen.py:301, 381, 446) at `R.SURFACE_PX=1024` (R:68). Every map is JPEG (q 90/92/95).
Tile metres + mapping: `R.SURFACES` (R:34-67). 1 UV unit = `tile_m` metres: `bl._box_uv` (bl.py:219) writes
**world-metre box UVs** at convert (bl.py:437-443), shader samples `uv / tile_m` (SI:135). Triplanar (`_tri`) uses
world pos / tile_m (SI:150-185); masked twins use **object-space** triplanar (`OBJ_TRIPLANAR`, SI:151) → px/m changes
if an instance is scaled. Per-variant `tile_m` override is written to the .tres (build.py:236).

px/m in texture = px / tile_m. Variant params (all others default: normal_strength 1, detail_strength .6, macro 1):

| surface | source | px | tile m | px/m | map | variants (non-default params) |
|---|---|---|---|---|---|---|
| rock | Rock035 | 1024 | 6 | 171 | tri | rock (albedo_mul 2.4) |
| rock_strata | Rock030 | 1024 | 8 | 128 | tri | rock_strata (am 1.2), rock_ug (am 1.46) |
| asphalt | Asphalt031 | 1024 | 3 | 341 | hex | asphalt, _dirty (dirt .55 wear .4), _wet (wet .75) |
| dirt | Ground110 | 1024 | 3 | 341 | hex | dirt, mud (wet .8) |
| gravel | Gravel043 | 1024 | 2 | 512 | hex | gravel |
| concrete | Concrete034 | 1024 | 3 | 341 | plain | concrete, _stained (dirt .35 wear .6) |
| brick | Bricks097 | 1024 | 2 | 512 | plain | brick, brick_sooty (wear .7) |
| corrugated | CorrugatedSteel005 | 1024 | 2 | 512 | plain | corrugated, _rusty (wear .6) |
| painted_metal | Metal064 | 1024 | 2 | 512 | plain | painted_metal |
| rust_metal | Rust009 | 1024 | 2 | 512 | hex | rust_metal |
| metal_plate | DiamondPlate008C | 1024 | 1 | 1024 | plain | metal_plate |
| wood_planks | Planks037A | 1024 | 2 | 512 | plain | wood_planks, wood_weathered (wear .4), timber (am 1.4) |
| canvas | procedural | 1024 | 1 | 1024 | plain | canvas_olive, canvas_tan, cloth |
| tiles | procedural | 1024 | 1.2 | 853 | plain | tiles, tiles_dirty |
| siding / siding_hd | WoodSiding009 | 1024 / 2560 | 1.6 | 640 / 1600 | plain | siding, siding_hd (wear .3) |
| shingles | procedural | 1024 | 2 | 512 | plain (slope UV) | roof_shingles |
| grass_dry | Ground013 | 1024 | 3 | 341 | hex | lawn_dead |
| asphalt_cracked | Asphalt026A | 1024 | 4 | 256 | plain | asphalt_cracked, asphalt_ash |
| lab_tiles | Tiles040 | 1024 | 2.4 | 427 | plain | lab_floor (rough_mul .6) |
| paint | PaintedMetal012 (`_heal_chips`) | 1024 | 2 | 512 | hex | paint_worn (rm 1.8 metal .3 wear .2), paint_vehicle (rm 1.25, **tile 3 → 341**) |
| paint_clean | PaintedMetal012 (`_clean_paint`) | 1024 | 2 | 512 | hex | paint_clean (rm 1.8), paint_clean_gloss (rm 1.25, **tile 3 → 341 px/m**) |
| paint_clean_hd | PaintedMetal012 4K (`_clean_paint_hd`) | 2560 | 1.6 | 1600 | hex | paint_clean_hd, _gloss_hd (detail_normal_k .1) |
| plastic | Plastic004 (`_relight`) | 1024 | 1.5 | 683 | plain | plastic, plastic_worn (rm 1.5 fade .45) |
| rubber | Rubber004 | 1024 | 1 | 1024 | hex | rubber (am 1.25) |
| steel | Metal055A | 1024 | 1.5 | 683 | plain | steel (metal .6 rm 1.7), steel_dirty (metal .45 rm 2.3) |
| leather | Leather033A (`_relight`) | 1024 | .8 | 1280 | hex | leather |
| fabric | Fabric048 | 1024 | .9 | 1138 | plain | fabric |
| bark / bark_bleached | Bark002 | 1024 | 1.5 | 683 | plain | bark, bark_dead |
| cardboard | Cardboard003 | 1024 | 1 | 1024 | plain | cardboard |
| crystal, bone, glass, fluid, skin, hair, charred | procedural | 1024 | 2 / .6 / 2 / 1.2 / .5 / .4 / 1.2 | 512-2560 | plain | skin (normal .4 macro .3 detail .15), hair (normal .6 detail 0) |

Layers (SI:134-215): **detail** `detail_albedo/detail_normal.png` 512 px over `detail_tile_m` 0.6 m (853 px/m,
SI:31), weight `detail_strength` .6 x distance fade 6→18 m (SI:34, 147); normal add damped by `detail_normal_k` .2
(SI:33, 140). **Macro** `macro.png` 512 px over 40 m (SI:35), albedo x 0.72..1.18, rough x 0.8..1.08 (SI:203, 208);
mesh-UV macro coord = UV/40 + wpos.xz/160 (SI:200). Roughness = orm.g x `rough_mul` x macro, then dirt → .95, wet → .08,
clamp .04..1 (SI:208-222). Metal = orm.b x `metal_mul`. `detail_tile_m`, `detail_fade`, `macro_tile_m` are NOT in the
build.py param list (build.py:237): shader defaults only.

Stored-map stats (before shader multipliers):
detail_normal **0.243**; steel 0.006, painted_metal 0.006, rust_metal 0.028, paint_clean 0.030, paint_clean_hd 0.061,
bark 0.39, rock 0.30. Albedo out of the 30-240 dielectric band before multipliers: rock mean 23 (lifted x2.4 in shader),
fabric p99 255, lab_tiles 254, leather 252, plastic 219 mean (base for tint). Roughness std nearly zero on canvas
(.007), concrete/cardboard (.022), paint_clean (.023): little roughness variance anywhere.

## 2. Knobs and how to override for a ladder
| knob | lives | ladder override |
|---|---|---|
| normal strength | `normal_strength` uniform SI:25, applied SI:142 (scales scan + detail); per variant R.VARIANTS → .tres (build.py:237) | Godot: `MatLib.material(n).duplicate()` + `set_shader_parameter("normal_strength", k)` on the bench mesh (no rebuild). Blender preview reads `MAN["variants"][v]` (render_views.py:326): patch the dict in-process. Not settable via the masks dict (bl.wear_params rejects unknown keys, bl.py:641) |
| texture resolution | `cc0.SIZE`, `cc0.HIRES`, `R.SURFACE_PX` | rebuild needs `--force` (cc0.process skips existing albedo, cc0.py:87). Cheaper: Godot `.import` `process/size_limit` (build.py:275, currently 0) per texture, or a lab script that resizes the Image and binds an ImageTexture to a duplicated material. JPEG sources: degrade-then-upsample, never re-JPEG |
| roughness variance | no dedicated param: only `rough_mul` (scales mean and spread together) and `macro_strength` | needs a new uniform (e.g. `rough_contrast`: g' = mean + (g-mean)k) in SI:208 + preview mirror; or pre-baked ORM variants |
| shared detail normal | `detail_normal_k` SI:33/140, per variant (R:151) | set_shader_parameter; preview IGNORES per-variant k (render_views.py:172 default 0.2, callers :221/:369/:378 never pass it) |
| bevel width | `bl.bevel(width=.015, segments=2, angle=30, rel=.2, profile=.5, max_tris, materials)` bl.py:721; per-edge width = min(width, rel x smallest face dim) bl.py:700 | spec `bevel={...}` (props specs / ugprops attr) → re-export GLB (Blender) |
| edge-wear width | bake: `edge_width_m` .025 (convexity radius) + `edge_falloff` + `edge_width` .04 hard-edge core (bl.py:1050, R:274); shader: band x 0.55..1.5 noise WI:105, threshold `th = 1 - chip*0.95` WI:108, primer/bare offsets WI:111-113 | rendered chip width depends on `chip`, exposure, breakup, not only edge_width_m: measure on renders. Mask texel size is in `<glb>_masks.json` `texel_mm` |

## 3. The "stucco" detail normal and the "hammered paint"
- Stucco: `build_shared` (build.py:30-45): value noise freq 128 + 256 on 512 px (periods 4.7 / 2.3 mm at 0.6 m) minus
  pits (freq 96, ~6 mm), `normal_from_height(stretch(h), 3.0)` (build.py:40) → xy std 0.243. Damped in the shader only
  (SI:140: 0.243 x .6 x .2 ≈ 0.029 effective, equal to the paint scan's own 0.030). Only regenerated with `--force` or
  when `detail_albedo.png` is missing (build.py:32).
- Hammered paint: on paint_clean_hd (tank), `_clean_paint_hd` (cc0.py:155-176) adds orange peel `spectral_noise(beta
  2.2, lo s/6, hi s/3.2)` (≈ 267-500 cycles/m, 2-4 mm) + brush, `normal_from_height(h, 0.6)` → total 0.061, 2x the scan.
  On hydrant (paint_clean 1024 px, 512 px/m or 341 on gloss) the mm-scale dimples come from the scan's peel upsampled +
  the stucco in the SAME 2-6 mm band. Fix points: amplitude + band at cc0.py:163-169 (peel real-world: low amplitude,
  longer wavelength), detail generator build.py:36-40 and/or `detail_normal_k` per paint variant (R:147-153), then
  `--force` build + Godot reimport + mirror in render_views.py.

## 4. C22 masks opt-in and rollout
`bl.convert(objects, keep, masks, bevel)` (bl.py:478): masks → `hard_edges` on the unbevelled mesh, `bevel()` (on by
default with masks), C20 conversion, `bake_masks` (bl.py:1050: UV2 smart-project, Cycles CPU AO/cavity/position/normals,
numpy convexity + streaks; px auto 128..512 at ~6 mm, 1024 only explicit). `bl.export` writes `<glb>_masks.png/.json`
(bl.py:515, 1226). Godot import hook → `MatLib.masked()` (matlib.gd:307) saves `matlib/masked/<dir>__<asset>__<mat>.tres`
(55 files now) with `*_masked.gdshader`.

Users now (4 GLBs): `props/hydrant` (specs_props.py:87), `props/ammo_crate` + `ammo_crate_stack` (specs_propsb.py:52, 56),
`ugprops/containment_tank` (lab.py:731, bevel False). Plumbing exists only in `props/build.py:70` and
`ugprops/build.py:216`; **buildings/build.py:59, mines/mlib.py:341, body/build.py:743, skeleton/build.py:101 call
`bl.convert` without masks/bevel**: need the same one-line pass-through.

Measured bake (`bake.seconds` in mask json): hydrant 33 s (1024 px, 2776 edges), stack 6 s, tank 10 s, ammo_crate
25175 s (anomaly: wall clock across a stall/sleep? re-time before planning). Texel: hydrant 1.3 mm, stack 9.1 mm, **tank
14.9 mm at 1024 px** (band 20 mm ≈ 1.3 texels: under-resolved; mask size caps at 1024).

Tris headroom (GLB tris vs run_tests.gd / ugprops SPECS budgets): bevel costs 3-9x on boxy parts (journal). props: 86
GLBs, median 48 % of budget, 44 above 40 % (no room for a full 2-segment bevel); ugprops: 62, median 35 %, 22 above 40 %;
buildings: 32, median 21 %. Already at/over budget: rock_arch 3194/3000, hydrant 6404/6400, rock_b/c, oil_drum,
crystal_c, ammo_crate_stack 5300/5400. Budgets live twice (assetgen specs `tris=` and `godot/tests/run_tests.gd:150+`)
plus gate 3b scene total. Use `bevel={"max_tris": N}` (degrades 1 seg → 60° → none, bl.py:752-784). Rollout: 194 GLBs (body 5, buildings 32, mines 8, props 86, skeleton 1, ugprops 62) x (Blender start + 5-35 s
bake) ≈ 1-2 h serial; per asset +1 ShaderMaterial per library material + a mask (BC7 512² ≈ 350 KB, 1024² ≈ 1.4 MB).

## 5. Running the build
`python -m assetgen.matlib.build` (repo root; lock `.build.lock`, waits up to 120 s). Timed in a scratch copy today:
**incremental 16 s** (atlas 4096² PNG + .tres + manifest), **`--force` 35 s** with the `_cache/` downloads present (542
MB; else curl from ambientCG). Output is byte-deterministic (forced rebuild identical to the tree). Then
`godot --headless --path godot --import`. Masks refresh only on Blender re-export.

## 6. Risks for the judge
- Preview ≠ Godot: preview ignores per-variant `detail_normal_k`, uses fixed `DETAIL_K` .6 instead of the distance fade
  (render_views.py:236), plain tiling instead of hex, macro tile 12 vs 40 on glass. Measure in the renderer the bench uses.
- Hex tiling blends 3 rotated samples (SI:82-121): rendered normal energy / contrast < the map's.
- JPEG 8x8 blocks (and BC compression) add normal energy at the 8-px period (4-16 mm here).
- tile_m was chosen by eye, not from the scan's real size: "cycles per metre" comparisons with pro scans inherit
  that error. Object-space triplanar on masked twins scales with instance scale.
- Albedo validity must include shader multipliers (tint, vertex colour, albedo_mul, macro, detail, fade).
- Shared maps / scans change every asset at once; remap/*.tres are wiped if texture means change (build.py:326-340).
- The 4 masked GLBs are mid-edit, uncommitted (blackboard STOPPED).
