# wear

- 2026-12-17 STARTED: lane wear (C22): mask bake, bevels + weighted normals, masked shader layers (all mappings), Blender preview parity, material lab proof.
- 2026-12-17 VERIFIED (headless, Godot 4.6.3): `instance uniform sampler2D` is rejected ("SCOPE_INSTANCE qualifier is not
  supported for sampler types"), so a per-asset texture needs a per-asset material. Chosen: a masked TWIN per (asset,
  library material) that shares the shader variant and every scan texture (see cost below). Rejected: Texture2DArray of all
  asset masks + instance-uniform layer index (one shared material, but a global array that 3+ builders would rewrite
  concurrently, sticky layer allocation, every mask resident in VRAM).
- 2026-12-17 FIXED (orchestrator round-0 systemic defect 1, "same lumpy stucco bump on every material"): the source was the
  SHARED detail normal (`tex/detail_normal.png`, xy std 0.24 = 5x the paint scan's own normal) whiteout-added at
  detail_strength 0.6 to every surface. Now damped by a new param `detail_normal_k` (default 0.2, per variant via the
  registry) in surface.gdshaderinc and the Blender preview. Affects all library surfaces (finer, quieter grit everywhere).
  Before/after: `godot/labs/material_lab/results/2026-12-17-wear/v0_stucco/close_before.png` vs `.../close_before.png`.
- 2026-12-17 FIXED (defect 3, pillow bevels): bevel width is per edge = min(width, 20 % of the smallest adjacent face
  dimension), profile 0.5, harden normals + Weighted Normal: a 3 cm handle bar gets ~6 mm, not a pipe.
- 2026-12-17 NEW surface `paint_clean` (+ variants `paint_clean`, `paint_clean_gloss`): PaintedMetal012 with EVERY chip,
  rust and dirt spot healed (paint_worn kept the scan's blotches, which every critic saw as the same stamped blotch on every
  asset). Use it on masked assets: the masks put the wear where it belongs. paint_worn / paint_vehicle unchanged.

## LIVE: masks (C22) - 2026-12-17
**Opt in** (builder, Blender): pass `masks=` to `bl.convert`; `bl.export(path)` then also writes `<name>_masks.png` +
`<name>_masks.json` (+ the png's `.import` preset) next to the GLB. Nothing changes for assets that don't pass it.
```python
st = bl.convert(keep=(...), masks="painted_steel")                 # preset
st = bl.convert(keep=(...), masks={"preset": "painted_steel_abandoned", "chip": .6, "mud_height": .15,
                                   "surf_steel_dirty": {"chip": 0.0},  # per library material overrides
                                   "px": 512},                          # bake keys go in the same dict
                bevel={"width": 0.012, "segments": 2, "max_tris": 450}) # bevel defaults ON with masks
bl.export(path)
```
- props/build.py calls `bl.convert(keep=...)` generically: hydrant / crates need it to pass `masks=sp.get("masks"),
  bevel=sp.get("bevel")` from their spec (one-line change in a file outside my lane: REQUESTS orchestrator / props owner).
- Paint: use `bl.surface("paint_clean")` (matte) / `"paint_clean_gloss"` instead of paint_worn on masked assets.
- Presets (`registry.WEAR_PRESETS`): clean, painted_steel, painted_steel_abandoned, military, plastic, concrete.
- **Shader params** (`registry.WEAR_PARAMS`, all default 0 = off; colours sRGB hex): `mask_ao` (baked AO), `chip`
  (+ `chip_color` primer, `chip_metal_color`, `chip_metal` share of bare metal in a chip, `chip_scale` m per breakup
  tile: smaller = finer chips), `grime` (+colour), `dust` (+colour; up faces, follows the instance's rotation), `mud`
  (+ `mud_height` m above the asset's lowest point, `mud_color`), `rust` (+ `rust_color`, `streaks` 0..1).
- **Bake keys**: `px` (auto 128..512 from area, ~6 mm texels), `ao_dist`, `cavity_dist` (0.04), `edge_width` (0.04, auto
  thinner on thin parts), `edge_angle` (30), `streak_len` (auto 0.45 x height), `ground_z`, `samples`.
- **Bevel keys**: `width` (0.015), `segments` (2), `profile` (0.5), `angle` (30), `rel` (0.2), `max_tris` (falls back to
  1 segment, then > 60 deg edges only, then no bevel, and says so in the convert stats / print).
- **Per placement** (Godot): `MatLib.vary(gi, {"chip": 0..2, "grime": .., "dust": .., "rust": .., "mud": .., "seed": f})`
  multipliers of the asset's amounts; `seed` shifts the breakup so two placements don't chip identically.
- **Debug**: masked material param `wear_debug` = 1 AO, 2 edge, 3 cavity, 4 streak, 5 height, 6 breakup (as albedo);
  `godot --path godot --script res://labs/material_lab/wear_lab.gd -- --out <dir> --debug 2,6`.
- **Storage**: RGBA mask texture on UV2 ("UVMasks", smart-project, all parts packed): R AO, G convex edge (distance
  to the un-bevelled hard edges), B cavity (4 cm AO), A rust-streak flow (voxel flow down from edges / crevices);
  height above ground in the vertex-colour alpha (m / 2, exact: height is linear on planar faces). Vertex colours alone
  were rejected: the lab meshes are 96-2200 tris, far too sparse for 1-3 cm edge bands.
- **Godot binding**: import hook -> `MatLib.masked()` saves `godot/assets/gen/matlib/masked/<dir>__<asset>__<mat>.tres`
  (shader `<family>_masked.gdshader`, `#define MASKS`, layers in `core/matlib/wear.gdshaderinc`). Gate 8 passes
  (twins live under matlib/). Glass / fluid materials stay unmasked.
- **Blender preview** (`assetgen/render/render_views.py`): `prepare_materials(meshes, glb)` / `library_material(name,
  base_col, wear=None)` (new optional args, old calls unchanged) mirror wear.gdshaderinc node for node; bench renders
  through `render_asset` get it automatically. Parity: `godot/labs/material_lab/results/2026-12-17-wear/parity_godot_vs_blender.png`.
- **Cost** (lab, 1600x900, 192 objects filling the screen, even light): GPU 0.70-0.79 ms before vs 1.05-1.17 ms after
  (+~0.38 ms, includes the bevel tris: box 96 -> 864, drum 664 -> 2168, crate 156 -> 1404 at 2 segments). Draw calls
  unchanged (same surfaces). Memory per masked asset: one ShaderMaterial per library material it uses (no texture copies)
  + one mask (BC7: 512^2 ~ 350 KB, 256^2 ~ 90 KB with mips). Bake ~1.5 s per asset (Cycles CPU).
- Lab: `godot/labs/material_lab/wear_assets.py` (Blender) + `wear_lab.gd`; results `results/2026-12-17-wear/`.
- 2026-12-17 REQUESTS orchestrator: `assetgen/src/props/build.py` (not my lane) needs `bl.convert(keep=..., masks=sp.get("masks"),
  bevel=sp.get("bevel"))` so hydrant / ammo_crate_stack can opt in from their specs (ugprops/build.py the same for the tank).
- 2026-12-17 OPEN (round-0 defects 4-6, not done yet): atlas panels on masked assets already get grime / dust / mud /
  rust / AO from the masks (kit_masked) but no chips; no atlas px-per-metre / mip-bias change; no saturation guideline
  param yet (lab note: paint takes the face colour at full strength on a ~0.85 white base, so pick dull pigments:
  olive #434A2C read right, #5E6A3A read lime); glass / fluid untouched.

## LIVE: glass + fluid (round-0 defect 6) - 2026-12-17
Library-wide (every `glass_dirty` / `fluid_glow` user; no opt-in), Godot + Blender preview (`render_views.py` glass /
`_fluid` mirror it). Lab: `godot/labs/material_lab/fx_lab.gd` -> `results/2026-12-17-wear/fx_glass_fluid.png`
(left = old look, right = new); preview check `containment_tank` 3/4.
- glass_dirty (`surface_glass.gdshaderinc`): `fresnel_k` (1.0: opacity rises at grazing angles so the specular /
  sky reflection shows on clean glass), `thickness` (0.12: path length through the pane tints clear glass `edge_tint`
  (#9EC7B8-ish, sRGB) at grazing angles = visible rim on cylinders / pane edges). Clean-glass roughness stays 0.04.
- fluid_glow (`surface_fluid.gdshaderinc`): two inner layers sampled `depth_m` (0.3 m) behind the surface along the
  view ray (parallax = volume, not a flat cloud), contrasty cloud, glow from flocs + deep flocs over a low floor (0.08),
  `core_dark` (0.45): looking straight through the thick centre is darker + denser, thin rims lighter.
- Tune per variant in `registry.VARIANTS` (keys now written to the .tres: fresnel_k, thickness, edge_tint, depth_m,
  core_dark) or per tank by duplicating nothing: ask me for a variant. Tank builder: a darker murk = lower `fluid_alpha`
  contrast is in the variant; specimens inside read through the core now.

## LIVE: chip edges smoothed - 2026-12-17
The stair steps were the bilinear 4 mm mask thresholded. Now a fine wear-noise octave (3.7x, dominant-axis) perturbs the
threshold (the contour follows ~0.2 mm noise, not mask texels) + fwidth AA on the threshold (no shimmer); mirrored in the
preview. Hero close-ups may also bake `px=1024` (allowed explicitly only; ~1.4 MB BC7; auto stays <= 512).
Evidence: `results/2026-12-17-wear/close_after.png`.

## LIVE: sun fade + pigment guidance (round-0 defect 5) - 2026-12-17
Wear param `sun_fade` (0..1) + `sun_fade_side` (0.45): desaturates + chalks the pigment by sky exposure (tops full, walls
x side share, occluded spots none), before the dirt layers. Presets now carry it (painted_steel .35, abandoned .6,
military .4, plastic .5). Pigment guidance (sRGB face colour on paint_clean, ~0.85 white base, shows near full strength):
| want | don't (toy) | use |
|---|---|---|
| hydrant / fire red | #D41E1E | **#8C2A22** |
| safety yellow | #F2D000 | **#B98F1E** |
| olive drab | #2E3320 (near-black) | **#4A5132** (crate body #434A2C) |
| (box green / drum blue in the lab) | | #3E5A44 / #2C4C7C |
Evidence: `results/2026-12-17-wear/pigments_before.png` (toy colours, no masks) vs `pigments_after.png`.

## LIVE: lettering / stencils (round-0 defect 4) - 2026-12-17
- Library-wide: every `alpha` atlas region's alpha is now a signed distance field with the SAME 0.5 edge
  (build.py `_sdf_alpha`, 6 px spread): kit_cutout thresholds it with fwidth AA + alpha-to-coverage (MSAA) -> crisp when
  magnified at 0.5 m, no shimmering bands when minified. Shapes unchanged under the 0.5 scissor. (kit's own uniform
  `grime` was renamed `kit_grime`: it collided with the C22 param; nothing set it.)
- Masked assets: stencils wear with the paint: `decal_wear` (presets .3 / .55 / .35) erodes the SDF with the breakup, and
  `chip` cuts lettering near edges like the paint under it. Grime / dust / mud / rust / AO already applied to panels.
- Fixed in the bake: transparent stencil quads no longer occlude the wall behind them (were baked as a dark AO / grime
  rectangle showing through the transparent board); they bake as a separate pass.
- Resolution is the other half: `bl.panel` now prints regions under 1000 px/m. `mil_crate_stencil` is 256 px over the
  0.7 m lab panel = 366 px/m: blurry at 0.5 m whatever the filter. Hero target >= 2000 px/m (strokes >= 4 px): crates /
  hydrant builders add a NEW bigger region in their decals file (regions are sticky: never resize one in place).
Evidence: `results/2026-12-17-wear/even_after.png` (crate), Blender preview of `wear_crate.glb` front.
- Cost re-measured after all of the above (192 objects, 1600x900): 0.85 ms before vs 1.23 ms after (same +0.38 ms).

## LIVE: edge-radius - 2026-12-18
The chip / edge band (mask G) no longer depends on face widths. New: a world-space convexity over a radius: per texel,
how far the surface within `edge_width_m` drops below its (smooth shading normal) tangent plane, same-sheet neighbours
only (thin plates' far side ignored), mapped 0..1 and raised to `edge_falloff`. G = max(that, the old hard-edge
distance band as a crisp core). Works the same on 2-3 cm cylinder segments, export bevels, and modelled 4 mm chamfers.
- Bake keys (in the masks dict): `edge_width_m` (0.025 = band ~2.5 cm each side of the edge line; 0.04 for 4 cm rims),
  `edge_falloff` (1.0; >1 tighter to the edge, <1 broader plateau). Facets of round bodies are not edges (smooth normal).
- Note: thin round parts (pipes / bars with radius < ~edge_width_m) read as edge all over; zero their chips per
  material (`"surf_steel": {"chip": 0}`) or use a smaller edge_width_m.
- Re-export your GLB to get it (masks are baked at export). Bake +~1-3 s.
- Evidence: `godot/labs/material_lab/results/2026-12-17-wear/edge_radius_sheet.png` (top: edge mask, old | new;
  bottom: shaded; left object = hydrant-like 24-seg column with 3 cm flanges, right = box with modelled 4 mm chamfers:
  old band ~0, new ~2.5 cm).

## LIVE: siding_hd + bevel materials filter - 2026-12-18 (crates requests)
- `bl.surface("siding_hd")` (surface `siding_hd`, variant `siding_hd`, same tint / wear as `siding`): WoodSiding009 from
  the 4K set at **2560 px over the same 1.6 m tile = 1600 px/m** (siding: 640). Same layout, board joints identical
  (row-profile correlation 1.0 vs `siding`), so CRT_LINES seams stay valid. 2048 px would only give 1280 px/m at that
  tile, hence 2560. Cost: ~17 MB VRAM for its three maps (BC, mips), loaded only where used: hero assets only.
  `cc0.HIRES` is the table for further hi-res hero sets.
- `bevel={"materials": ["surf_siding_hd"], "width": .006, "segments": 2}`: only edges touching a face on a listed material
  are bevelled + smooth-shaded (weighted normals); everything else keeps hard edges + flat shading. Lab board panel
  (3 boards + 2 straps + 4 rivets): bevel-all 1420 tris vs boards-only 460 (unbevelled 172).
- Confirmed: on bevelled boards the edge-radius band stays broad (`results/2026-12-17-wear/boards_sheet.png`, top edge
  mask, bottom shaded). Straps there are thinner than edge_width_m (0.02) so they read as edge all over: give hardware
  its own `{"chip": ..}` / chip_color via the per-material dict.

## LIVE: chip_exposure + chip_patch + varying band (hydrant a / round-2 a) - 2026-12-18
- `chip_exposure` (0..1): chip amount x exposure, exposure = 0.3 + 0.7 x max(up-facing sky-visible, kick zone
  10-45 cm above the asset's ground): more on tops and the low rims people kick, less on mid walls.
- `chip_patch` (0..1): broad paint-loss PATCHES on exposed faces (low-frequency breakup x exposure x the scan's wear),
  not only an edge ribbon; patches grow from the edges (edge mask feeds them).
- The edge band width now varies along the edge (x 0.55..1.5 by low-frequency noise): no constant ribbon.
- Lab: `godot/labs/material_lab/results/2026-12-17-wear/close_rim_raking.png` (hydrant-like column, chip .6, exposure .8,
  patch .5), preview identical (render_views mirrors it).

## LIVE: dome seams gone (hydrant b) - 2026-12-18
Masked twins of mesh-UV materials (`surface_masked` / `surface_hex_masked`) now sample OBJECT-SPACE TRIPLANAR
(`OBJ_TRIPLANAR`): identical to the box projection on axis-aligned faces, smoothly blended on domes / rounded bodies
(no brightness seam where box UVs switched axis), sticks to the object. Preview uses the triplanar path for masked
assets too. Exception: slope-UV (shingles) / axis-UV (crystal) surfaces lose their special UVs when masked (tell me if
you need one). Cost: up to 3 base samples on curved faces only (projections < 2 % skipped).

## LIVE: streaks from features (round-2 c) - 2026-12-18
Bake: streak sources are crevices / bolts / cap seams (cavity, always) + edges only at sparse drip points (hashed
5 cm cells): streaks start under features instead of a curtain under every edge. Shader: the vertical line noise only
modulates a streak (0.55..1), it no longer carves a uniform grain. Re-export to get it.

## LIVE: atlas relief (round-2 b) - 2026-12-18
Every atlas region can carry a height in `kit_orm` alpha (0.5 + height_px / 16), turned into a tangent normal in
kit_atlas / kit_cutout (4 extra taps; flat at distance by itself, no shimmer) and in the preview.
- Default: alpha regions (stencils, lettering) get `relief` 1.0 px (paint thickness, from the shape's distance field).
- Region spec keys (decals/<lane>.py): `relief` (px, + raised / - engraved, up to +-8), `relief_from` ("alpha" | "lum":
  brightness = height, for cast / embossed lettering, badges, plates). Then `python -m assetgen.matlib.build`.
- Material param `relief_strength` (1.0). Cost: kit_orm is now RGBA BC7 (4096^2: ~21 MB with mips, was ~11 MB BC1).
- Lab: `results/2026-12-17-wear/close_crate_raking.png` (raised stencil paint catching the raking key).

## LIVE: paint_clean_hd + paint_clean_gloss_hd (tank / hydrant) - 2026-12-18
`bl.surface("paint_clean_hd")` / `"paint_clean_gloss_hd"`: PaintedMetal012 from the 4K set, every chip / rust / dirt
spot healed (as paint_clean), **2560 px over a 1.6 m tile = 1600 px/m** (paint_clean: 512 px/m), + procedural sprayed-paint
structure in the normal: orange peel (2-4 mm bumps) and faint horizontal brush grain, kept subtle (normal xy std 0.061 vs
the scan's 0.03; the old stucco was 0.24), roughness follows the peel faintly. Shared grit detail halved on them
(detail_normal_k 0.1). Same tuning as paint_clean / paint_clean_gloss. Cost ~17 MB VRAM, hero assets only.
Evidence: `results/2026-12-17-wear/paint_hd_before.png` (paint_clean) vs `paint_hd_after.png` (0.5 m crop, masked box).

## LIVE: glass + fluid push 2 (tank) - 2026-12-18
- glass_dirty: fresnel exponent 5 -> 3 (broader grazing reflection), alpha + 0.9 x fresnel, new `reflect` (1.0) raises
  clean-glass specular (SPECULAR 0.5 -> up to 0.85) so the studio / sky reads on it. Needs something to reflect: in the
  flat grey lab it shows as brighter rims only.
- fluid_glow: `core_dark` 0.65 (was 0.45). The core is now darker AND clearer (alpha - 0.2 x core): the specimen reads
  through; rims are denser (+0.35 alpha x rim^2) and glow brighter (x 1 + 0.8 rim^2 x core_dark): stronger core-to-rim
  contrast. Preview mirrors it. Evidence: `results/2026-12-17-wear/fx_glass_fluid.png` (left old, right new, specimen).

## LIVE: wear_k per part (crates) - 2026-12-18
Per-part wear multiplier inside one asset: mesh attribute `wear_k` (FLOAT, FACE or POINT domain) or object custom
property `ob["wear_k"]` (0..2; 1 = as the asset's params; 0.25 steps). Multiplies chip, grime, dust, rust (and stencil
wear). Stored as an integer offset of UV2.x (free: UV2 stays 0..1; decoded by `wear_uv2()` / `wear_k()` in
wear.gdshaderinc and in the preview), so no extra texture, material or draw call. Set it BEFORE bl.convert(masks=...).
Evidence: `results/2026-12-17-wear/wear_k.png` (one GLB: 0.25 | 1.0 | 2.0).
- Materials gate: paint_clean_hd / siding_hd textures imported (`godot --headless --path godot --import`); gate 8 PASS.
