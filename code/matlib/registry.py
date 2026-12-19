"""Material library registry (contract C12). Single source of truth for every shared material.

Material families (exported material names in the GLBs; Godot remaps them to the shared .tres on import):
- `kit_atlas`   opaque. Flat colours live in the vertex colour (sRGB-encoded); UVs point at a white cell of the
                roughness x metallic GRID, or at a pattern / lettering REGION of the atlas.
- `kit_cutout`  same atlas textures, alpha scissor: lettering, badges, diamonds with transparent background.
- `surf_<variant>` tiling metre-scale surfaces (box-projected UVs, 1 UV unit = `tile_m` metres): asphalt,
                dirt, brick, corrugated... A variant = one base surface + parameters (tint, dirt, wet, wear).
Ground decals (`gdecal_<kind>`) are separate RGBA textures for Godot `Decal` nodes (oil, dirt patch, scorch...).

Everything here is append-friendly: atlas regions are allocated sticky (a region keeps its rectangle across
rebuilds), so adding a decal never moves an existing one. Removing or resizing one means rebuilding the GLBs
that use it.
"""
from __future__ import annotations

import importlib
import os
import pkgutil

ATLAS_SIZE = 4096     # grown from 2048 on 2026-12-16 (M-V2: 5 M px of regions requested); UVs = px / size
PAD = 8              # gutter around every region (filled by edge dilation, stops mip bleeding)
ALLOC = 16           # allocation granularity in pixels

# Roughness x metallic grid of white cells (top-left of the atlas). Any flat colour maps to the
# nearest cell; the colour itself goes in the vertex colour.
GRID_CELL = 32
GRID_ROUGH = [round(0.05 * i, 2) for i in range(1, 21)]          # 0.05 .. 1.00 (20 columns)
GRID_METAL = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]  # 11 rows

# Tiling surfaces: name -> (metres per tile, mapping). Scanned CC0 sets come from cc0.SETS; the rest are
# procedural (texgen.SURFACE_GEN). mapping: "hex" = stochastic tiling (feature-less textures), "plain" = regular
# tiling (textures with structure: bricks, planks, ribs), "tri" = triplanar by default (rock).
SURFACES = {
    # M-JD (C23 J1 texel density >= 512 px/m, lane library): rock / rock_strata 2048 px over 4 m (were 1024 over 6 / 8 m
    # = 171 / 128 px/m); asphalt / dirt / concrete / grass_dry 2 m (were 3 m = 341 px/m: ambientCG ground scans are
    # ~2 m captures); paint / paint_clean 1 m (hero paint >= 1024 px/m; hex tiling + macro hide the repeats).
    "rock": (4.0, "tri"), "rock_strata": (4.0, "tri"),
    "asphalt": (2.0, "hex"), "dirt": (2.0, "hex"), "gravel": (2.0, "hex"), "concrete": (2.0, "plain"),
    "brick": (2.0, "plain"), "corrugated": (2.0, "plain"), "painted_metal": (2.0, "plain"),
    "rust_metal": (2.0, "hex"), "metal_plate": (0.5, "plain"), "wood_planks": (2.0, "plain"),  # metal_plate 0.5 m (j1-closeout): lugs ~3 cm like real tread plate (was 1 m: 6-12 cm lugs, band 16 +1.8 dex vs diamond_plate refs)
    "canvas": (1.0, "plain"), "tiles": (1.2, "plain"),
    # M-V2 (C13). Appended; never rename.
    "siding": (1.6, "plain"),          # ~9 boards per tile, boards horizontal (V up)
    "shingles": (2.0, "plain"),        # procedural 3-tab asphalt shingles, 14 courses per tile, courses along U
    "grass_dry": (2.0, "hex"),
    "asphalt_cracked": (4.0, "plain"),  # crack network has big features: no hex (2048 px: 512 px/m)
    "lab_tiles": (2.4, "plain"),        # 8 x 8 tiles of 0.3 m (2048 px: 853 px/m)
    "paint": (1.0, "hex"),              # chips / scuffs have no direction: hex hides repetition on big panels (1024 px/m)
    # M-SE (C20). Appended; never rename.
    "plastic": (1.5, "plain"),          # Plastic004 relit near-white (scuffs run vertically: no hex)
    "rubber": (1.0, "hex"),             # Rubber004
    "steel": (1.5, "plain"),            # Metal055A brushed / scuffed bare steel (vertical brushing)
    "leather": (0.8, "hex"),            # Leather033A relit to a light warm base
    "fabric": (0.9, "plain"),           # Fabric048 quilted nylon (~15 cm quilt squares)
    "crystal": (2.0, "plain"),          # procedural v2: striations along V, sparse big fractures, inclusions
    "bone": (0.6, "plain"),             # procedural porous bone (fibres along V)
    "glass": (2.0, "plain"),            # procedural grime / smudge / rain-run mask (transparent shader)
    "fluid": (1.2, "plain"),            # procedural murk / flocs / bubbles (transparent emissive shader)
    "skin": (0.5, "plain"),             # procedural pores + mottling, near-white
    "hair": (0.4, "plain"),             # procedural strands along V, near-white
    "bark": (1.5, "plain"),             # Bark002, furrows along V
    "bark_bleached": (1.5, "plain"),    # Bark002 relit pale grey
    "charred": (1.2, "plain"),          # procedural alligator-cracked char, grain along U
    "cardboard": (1.0, "plain"),        # Cardboard003 kraft, flutes vertical
    # M-HP (C22). Appended; never rename.
    "paint_clean_hd": (1.6, "hex"),     # paint_clean at 2560 px = 1600 px/m + orange-peel / brush normal: hero close-ups (~17 MB)
    "siding_hd": (1.6, "plain"),        # WoodSiding009 at 2560 px = 1600 px/m (siding: 640): hero close-ups only (~17 MB VRAM)
    "paint_clean": (1.0, "hex"),        # PaintedMetal012 with every chip healed: orange-peel paint, wear from C22 masks (1024 px/m)
}
SURFACE_PX = 1024
# Surfaces whose texture has an up-slope direction: bl.convert gives their sloped faces U along the eave and V up
# the slope (instead of box UVs), so shingle courses run along the eave on every roof orientation.
SLOPE_UV_SURFACES = {"shingles"}
# Surfaces whose texture runs along a body's length (crystal striations): bl.convert gives each face V along its
# longest edge (pointing up), so striations follow every tilted spike instead of the world axes.
AXIS_UV_SURFACES = {"crystal"}

# Variants: exported/loaded material `surf_<variant>` (+ `surf_<variant>_world`, `surf_<variant>_tri`).
# Params (all optional): tint "#hex", dirt 0..1, wet 0..1, wear 0..1, rough_mul, metal_mul, normal_strength, rough_spread (M-JD),
# tile_m (override), macro_strength, detail_strength, albedo_mul (brightness lift, >1 ok).
VARIANTS = {
    "rock": ("rock", {"albedo_mul": 0.9, "tint": "#C8BCD8"}),   # Rock035 is near-black: stored x4 (cc0 POST _lift) + purple cast (M-JD: rendered 2.4 -> 3.6, J1 >= 30 sRGB)
    "rock_strata": ("rock_strata", {"tint": "#9A90A8", "albedo_mul": 1.45}),
    "asphalt": ("asphalt", {"tint": "#A4A4A8"}),
    "asphalt_dirty": ("asphalt", {"tint": "#A4A4A8", "dirt": 0.55, "wear": 0.4}),
    "asphalt_wet": ("asphalt", {"tint": "#A4A4A8", "wet": 0.75, "albedo_mul": 1.4}),  # wet reads from gloss, not black albedo
    "dirt": ("dirt", {}),
    "mud": ("dirt", {"wet": 0.6, "tint": "#A89682", "albedo_mul": 1.15}),
    "gravel": ("gravel", {}),
    "concrete": ("concrete", {"tint": "#B8B4AC"}),
    "concrete_stained": ("concrete", {"tint": "#B8B4AC", "dirt": 0.35, "wear": 0.6}),
    "brick": ("brick", {}),
    "brick_sooty": ("brick", {"tint": "#A49690", "wear": 0.7}),
    "corrugated": ("corrugated", {}),
    "corrugated_rusty": ("corrugated", {"tint": "#B08A70", "wear": 0.6, "metal_mul": 0.0}),  # rust is a dielectric
    "painted_metal": ("painted_metal", {}),
    "rust_metal": ("rust_metal", {}),
    "metal_plate": ("metal_plate", {}),
    "wood_planks": ("wood_planks", {}),
    "wood_weathered": ("wood_planks", {"tint": "#D2CEC6", "wear": 0.4, "fade": 0.6, "albedo_mul": 1.5}),  # sun-greyed silver, lighter than fresh wood
    "canvas_olive": ("canvas", {"tint": "#6A7048"}),
    "canvas_tan": ("canvas", {"tint": "#B09A70"}),
    "tiles": ("tiles", {}),
    "tiles_dirty": ("tiles", {"dirt": 0.4, "wear": 0.6}),
    # M-V2 (C13). Appended; never rename. `dirt_color` (hex) overrides the dirt overlay colour.
    "lawn_dead": ("grass_dry", {"tint": "#B4A890", "macro_strength": 1.0}),
    "siding": ("siding", {"tint": "#D6D2C6", "wear": 0.3}),  # off-white paint: vary(tint) per house
    "roof_shingles": ("shingles", {}),
    "lab_floor": ("lab_tiles", {"tint": "#C2C8CC", "rough_mul": 0.6}),
    "asphalt_cracked": ("asphalt_cracked", {"tint": "#9A9A9C", "albedo_mul": 2.0}),
    "asphalt_ash": ("asphalt_cracked", {"tint": "#9A9896", "albedo_mul": 2.0, "dirt": 0.6, "dirt_color": "#4C4946", "wear": 0.5}),
    # ugprops request (M-V2): lifted so they read under the underground's warm lamps (mean linear albedo in brackets)
    "timber": ("wood_planks", {"tint": "#FFE7C9", "albedo_mul": 1.4}),       # (0.114, 0.054, 0.023) = old flat timber
    "rock_ug": ("rock_strata", {"tint": "#D9D1FF", "albedo_mul": 1.46}),     # (0.08, 0.068, 0.09) purple-grey
    # props / buildings / ugprops request (M-V2): painted steel that stays its colour at night (painted_metal is
    # mostly rust). White base: colour comes from the face's vertex colour (bl.convert keeps it) or vary(tint).
    # metal_mul: the scan's chips are bare steel (metal 1) and go black at night with no reflections: damp them
    # to grey scuffs. Smaller tile = smaller chips (hex hides the repeats).
    "paint_worn": ("paint", {"rough_mul": 1.8, "wear": 0.2}),                # matte, scuffed (M-JD: metal binary in the map)
    # car-body gloss (M-JD: surface tile 1 m = 1024 px/m). hydrant-final: rough_mul 1.25 -> 0.85 conforms the roughness
    # histogram to painted_metal (J1 roughness.hist_w1 0.059 FAIL -> 0.014; median 0.33 -> 0.22, glossier = car paint)
    "paint_vehicle": ("paint", {"rough_mul": 0.85}),
    # body request (M-PL): near-white woven cloth so a garment's vertex colour reads true (canvas_tan muddies it)
    "cloth": ("canvas", {"tint": "#E6E4DE"}),
    # M-SE (C20). Appended; never rename. Light bases: the part colour (vertex colour) / tint gives the hue.
    # New params: fade 0..1 (sun-bleach: desaturate + lighten), emission (strength; colour = vertex colour x tint),
    # emission_mask 0..1 (0 = even glow, 1 = glow follows the texture's luminance: cloud + fractures).
    "plastic": ("plastic", {}),
    "plastic_worn": ("plastic", {"rough_mul": 1.5, "wear": 0.5, "dirt": 0.15, "fade": 0.45}),
    "rubber": ("rubber", {"albedo_mul": 1.25}),
    "steel": ("steel", {"rough_mul": 1.7}),   # M-JD: metal binary (was metal_mul .6 = 100 % grey metal)
    "steel_dirty": ("steel", {"rough_mul": 2.3, "dirt": 0.35, "wear": 0.6}),   # dirt is dielectric (shader drops metal under it)
    "leather": ("leather", {"rough_mul": 0.9}),
    "bone": ("bone", {}),
    "crystal": ("crystal", {}),
    "crystal_glow": ("crystal", {"emission": 2.5, "emission_mask": 0.8}),
    "glass_dirty": ("glass", {"tint": "#DCE4E6", "glass_alpha": 0.22}),
    "fabric": ("fabric", {}),
    # M-SE requests (lab, chars, nature, houses). fluid_glow params: fluid_alpha (clear murk opacity), emission,
    # flow (m/s upward drift of the suspension).
    "fluid_glow": ("fluid", {"emission": 1.6, "fluid_alpha": 0.55, "flow": 0.04, "tint": "#FFFFFF"}),
    "skin": ("skin", {"normal_strength": 0.4, "macro_strength": 0.3, "detail_strength": 0.15}),
    "hair": ("hair", {"normal_strength": 0.6, "macro_strength": 0.2, "detail_strength": 0.0}),
    "bark": ("bark", {"albedo_mul": 1.15}),
    "bark_dead": ("bark_bleached", {"tint": "#B8B0A6", "rough_mul": 1.15, "albedo_mul": 1.2}),
    "charred": ("charred", {}),
    "cardboard": ("cardboard", {"rough_mul": 0.95}),   # M-JD: refs roughness P50 0.45-0.70
    # M-HP (C22, lane wear). Appended; never rename. Painted steel WITHOUT the scan's chips / blotches (every asset
    # showed the same stamped blotch): for assets exported with bl.convert(masks=...), whose chips, rust and grime come
    # from the baked masks. Same tuning as paint_worn / paint_vehicle.
    "paint_clean": ("paint_clean", {"rough_mul": 1.8}),
    # hero painted wood: same look / tile / board joints as `siding`, 2.5x the texels (crates request, M-HP)
    "siding_hd": ("siding_hd", {"tint": "#D6D2C6", "wear": 0.3}),
    # hero painted steel (tank / hydrant request): same tuning as paint_clean / paint_clean_gloss, 1600 px/m
    "paint_clean_hd": ("paint_clean_hd", {"rough_mul": 1.8}),
    "paint_clean_gloss_hd": ("paint_clean_hd", {"rough_mul": 1.25}),
    "paint_clean_gloss": ("paint_clean", {"rough_mul": 1.25}),
}
# Variants rendered by a different shader family than core/matlib/surface*.gdshader: base name of the shader
# (mapping suffix "" -> <base>.gdshader, "_world" / "_tri" -> <base>_tri.gdshader: object-space triplanar).
VARIANT_SHADER = {"glass_dirty": "surface_glass", "fluid_glow": "surface_fluid"}
# Library variants that are FX, not plain surfaces (gate 8 budget): transparent / emissive.
FX_VARIANTS = {"glass_dirty", "crystal_glow", "fluid_glow"}
# Each variant is written in three mappings (shader variants of core/matlib/surface*.gdshader):
#   ""       mesh UV in metres (Blender box UVs)   -> surface[_hex]
#   "_world" world XZ (runtime planes / patches)    -> surface_world[_hex]
#   "_tri"   world triplanar (rock, cliffs)          -> surface_triplanar
MAPPINGS = ("", "_world", "_tri")

# Texturing EXISTING assets without rebuilding them (user decision 2026-12-16: never remake assets to adopt C12).
# Legacy material name (as exported by the asset lanes) -> scanned surface. At import, matlib_import.gd swaps the
# surface for a triplanar library material (no UVs needed) tinted so its average matches that asset's original
# colour; the material keeps the legacy name so gates, FX and dressing lookups still work. One shared .tres per
# (name, colour) in godot/assets/gen/matlib/remap/. Emissive / transparent materials are never remapped.
# Only names that read as a physical surface: paints, plastics, glass, signs and lettering stay flat colour.
REMAP = {
    # rock and ground
    "rock": "rock", "rock_basalt": "rock", "basalt": "rock", "mine_rock": "rock", "chasm_rock": "rock",
    "collar_rock": "rock_strata", "ug_rock": "rock", "ug_rock_ext": "rock",
    "mine_floor": "dirt", "ug_floor": "dirt", "ore": "gravel",
    # paving and masonry
    "asphalt": "asphalt", "concrete": "concrete", "brick": "brick", "brick_red": "brick",
    # wood
    "wood": "wood_planks", "wood_plank": "wood_planks", "pallet_wood": "wood_planks", "spool_wood": "wood_planks",
    "timber": "wood_planks", "timber_dark": "wood_planks", "timber_old": "wood_planks", "sleeper": "wood_planks",
    # worn metal
    "rust": "rust_metal", "rust_dark": "rust_metal", "steel_rust": "rust_metal", "cart_metal": "rust_metal",
    "deck_grate": "metal_plate", "steel_grate": "metal_plate",
    # fabric
    "canvas": "canvas", "tent_canvas": "canvas", "sandbag": "canvas",
    # M-SE (C20): legacy flat names -> the new scans (light bases: the tint matches the original colour)
    "rubber": "rubber", "tyre": "rubber", "tire": "rubber", "hose": "rubber",
    "steel": "steel", "metal": "steel", "chrome": "steel", "iron": "steel", "pipe": "steel", "rail": "steel",
    "plastic": "plastic", "cone": "plastic",
    "leather": "leather", "bone": "bone", "crystal": "crystal",
    "cloth": "fabric", "fabric": "fabric", "sleeping_bag": "fabric", "bedroll": "fabric",
}
# (surface -> the variant whose _tri material is the remap base)
REMAP_BASE = {"rock": "rock", "rock_strata": "rock_strata", "dirt": "dirt", "gravel": "gravel", "asphalt": "asphalt",
              "concrete": "concrete", "brick": "brick", "wood_planks": "wood_planks", "rust_metal": "rust_metal",
              "metal_plate": "metal_plate", "canvas": "canvas_tan",
              "rubber": "rubber", "steel": "steel", "plastic": "plastic", "leather": "leather", "bone": "bone",
              "crystal": "crystal", "fabric": "fabric"}

GROUND_DECALS = ["oil_stain", "dirt_patch", "scorch", "puddle", "cracks", "tire_marks",
                 # M-V2: appended (index = rng seed, never reorder)
                 "leaves", "lane_line_white", "lane_line_yellow", "crosswalk"]
GROUND_DECAL_PX = 512
# Non-square decals (w, h) px: u -> decal X, v -> decal Z. Lane lines are tileable along Z (segments join
# seamlessly); the crosswalk is one zebra block (bars along Z, i.e. along the direction of travel).
GROUND_DECAL_SIZE = {"lane_line_white": (64, 1024), "lane_line_yellow": (64, 1024), "crosswalk": (1024, 512)}

KIT_MATERIALS = ("kit_atlas", "kit_cutout")


def surface_material(variant: str) -> str:
    return "surf_" + variant


def all_material_names() -> list[str]:
    return list(KIT_MATERIALS) + [surface_material(v) + m for v in VARIANTS for m in MAPPINGS]


def load_regions() -> dict:
    """Merge every `decals/<lane>.py` REGIONS dict. Names must be unique across lanes."""
    from . import decals
    out, owner = {}, {}
    for m in sorted(pkgutil.iter_modules(decals.__path__), key=lambda m: m.name):
        mod = importlib.import_module(f"{decals.__name__}.{m.name}")
        for name, spec in getattr(mod, "REGIONS", {}).items():
            if name in out:
                raise ValueError(f"atlas region '{name}' defined by both decals/{owner[name]}.py and decals/{m.name}.py")
            out[name], owner[name] = spec, m.name
    return out


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
GEN_DIR = os.path.join(ROOT, "godot", "assets", "gen", "matlib")
MANIFEST = os.path.join(GEN_DIR, "matlib.json")
RES_GEN = "res://assets/gen/matlib/"
RES_CORE = "res://core/matlib/"

# ----------------------------------------------------------------------------- C22 wear masks (M-HP, lane wear)
# Per-asset baked masks (bl.convert(masks=...)): one RGBA texture on UV2 next to the GLB (`<name>_masks.png`:
# R = ambient occlusion, G = convex edges, B = concave cavity, A = rust-streak flow) + height above the asset's
# ground in the vertex-colour alpha (metres / 2). The import hook gives each library material of that asset a
# masked twin (godot/assets/gen/matlib/masked/<asset>__<material>.tres: same scans, shader `*_masked`), so the
# layers below cost nothing on assets that don't opt in.
# Shader layer params (all default OFF = 0): colours are sRGB hex. Every key can also be set per library material
# of the asset: masks={"preset": "painted_steel", "chip": .6, "surf_steel": {"chip": 0.0}}.
WEAR_PARAMS = {
    "mask_ao": 0.0,                 # 0..1 baked AO: darkens ambient + a little albedo in occluded areas
    "chip": 0.0,                    # 0..1 paint chipped off convex edges (breakup = wear noise x the scan's own wear)
    "chip_color": "#5A3324",        # primer under the paint (dark red oxide)
    "chip_metal_color": "#8E8E90",  # bare metal in the centre of bigger chips
    "chip_metal": 0.5,              # 0..1 share of a chip that goes through to bare metal (0 = primer only)
    "chip_scale": 0.35,             # metres per wear-noise tile (smaller = finer chips)
    "grime": 0.0,                   # 0..1 dark grime in cavities / occluded corners
    "grime_color": "#3A3026",
    "dust": 0.0,                    # 0..1 dust on up-facing, sky-visible faces (follows the instance's rotation)
    "dust_color": "#A49682",
    "mud": 0.0,                     # 0..1 dirt / mud rising from the ground line, ragged + splashes
    "mud_height": 0.25,             # metres: mean height of the mud line above the asset's ground
    "mud_color": "#43372A",
    "rust": 0.0,                    # 0..1 rust bloom on edges / cavities + streaks running down from them
    "rust_color": "#5E2C14",
    "streaks": 0.7,                 # 0..1 strength of the downward streaks relative to the bloom
    "chip_patch": 0.0,              # 0..1 broad paint-loss patches on exposed faces (x exposure x breakup)
    "chip_exposure": 0.0,           # 0..1 chip amount x exposure: tops + kick zone (10-45 cm) more, mid walls less
    "decal_wear": 0.0,              # 0..1 stencils / lettering (kit_cutout panels) worn away; chips cut them too
    "sun_fade": 0.0,                # 0..1 sun-bleached pigment (desaturate + chalk) by sky exposure: tops full
    "sun_fade_side": 0.45,          # share of the fade on vertical faces
}
# Bake settings (bl.bake_masks keywords), same dict: px (mask size, auto 128..512 from surface area), ao_dist (m),
# cavity_dist (m), edge_width (m), edge_angle (deg), streak_len (m), ground_z (Blender z of the ground, default the
# asset's lowest point), samples.
WEAR_BAKE_KEYS = ("px", "ao_dist", "cavity_dist", "edge_width", "edge_angle", "streak_len", "ground_z", "samples",
                  "edge_width_m", "edge_falloff")   # edge_width_m: world radius of the chip band (0.025), edge_falloff: exponent
WEAR_PRESETS = {
    "clean": {"mask_ao": 0.7, "grime": 0.25, "dust": 0.15},
    "painted_steel": {"mask_ao": 0.8, "chip": 0.45, "chip_metal": 0.45, "grime": 0.5, "dust": 0.3, "rust": 0.3,
                      "streaks": 0.6, "mud": 0.25, "mud_height": 0.18, "sun_fade": 0.35, "decal_wear": 0.3},
    "painted_steel_abandoned": {"mask_ao": 0.9, "chip": 0.7, "chip_metal": 0.55, "grime": 0.7, "dust": 0.45,
                                "rust": 0.7, "streaks": 0.9, "mud": 0.5, "mud_height": 0.25, "sun_fade": 0.6, "decal_wear": 0.55},
    "military": {"mask_ao": 0.8, "chip": 0.35, "chip_color": "#4A4636", "chip_metal": 0.6, "grime": 0.55,
                 "dust": 0.5, "rust": 0.15, "streaks": 0.4, "mud": 0.45, "mud_height": 0.2, "sun_fade": 0.4, "decal_wear": 0.35},
    "plastic": {"mask_ao": 0.7, "grime": 0.5, "dust": 0.4, "mud": 0.3, "mud_height": 0.15, "sun_fade": 0.5},
    "concrete": {"mask_ao": 0.8, "grime": 0.6, "dust": 0.3, "mud": 0.4, "mud_height": 0.3, "rust": 0.1,
                 "streaks": 1.0},
    # M-JD (lane library, infra REQUESTS): one preset per material family so wear_policy never falls back.
    # bare_steel: no paint to chip; rust bloom + streaks from edges / crevices, cavity grime.
    "bare_steel": {"mask_ao": 0.8, "chip": 0.0, "chip_metal": 0.0, "grime": 0.5, "dust": 0.3, "rust": 0.35,
                   "streaks": 0.7, "mud": 0.25, "mud_height": 0.18, "rust_color": "#5A2E18"},
    # wood: no chips / metal; sun-weathered grey-silver on exposed faces (sun_fade desaturates + lifts; grime and
    # dust are cool greys so the weathering reads silver, not brown).
    "wood": {"mask_ao": 0.8, "chip": 0.0, "chip_metal": 0.0, "grime": 0.5, "grime_color": "#3B3834", "dust": 0.35,
             "dust_color": "#9C978E", "mud": 0.35, "mud_height": 0.2, "mud_color": "#463A2D", "sun_fade": 0.5,
             "sun_fade_side": 0.6, "streaks": 0.3, "rust": 0.0},
    "rock": {"mask_ao": 0.8, "grime": 0.45, "grime_color": "#35302A", "dust": 0.45, "dust_color": "#A59A88",
             "mud": 0.3, "mud_height": 0.3},
    "cloth": {"mask_ao": 0.75, "grime": 0.55, "dust": 0.45, "mud": 0.3, "mud_height": 0.2, "sun_fade": 0.6,
              "sun_fade_side": 0.5},
    "skin": {"mask_ao": 0.5, "grime": 0.1, "grime_color": "#4A3830", "dust": 0.0},
    "bone": {"mask_ao": 0.8, "grime": 0.5, "grime_color": "#4A3F30", "dust": 0.1, "dust_color": "#A89C86"},
}
# Library shader -> its masked twin (godot/core/matlib/<name>_masked.gdshader). Glass / fluid have none.
MASKED_SHADERS = ("surface", "surface_hex", "surface_world", "surface_world_hex", "surface_triplanar", "kit",
                  "kit_cutout")
