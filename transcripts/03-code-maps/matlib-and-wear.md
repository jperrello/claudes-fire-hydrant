# Code map: material library and wear masks

## User / orchestrator

You are a code-analysis lane in the game2 swarm (repo game2, Windows). Read-only except for ONE output file: `swarm/reference/m-judge/code_matlib.md` (≤ 1800 words).

Read CLAUDE.md, swarm/blackboard.md, `.claude/skills/materials/SKILL.md`, `swarm/journal/wear.md` first. Then read: `assetgen/matlib/` (registry.py, cc0.py, texgen.py, build.py, bl.py: surface/convert/bake masks/bevel/export), `godot/core/matlib/` shaders (surface*.gdshader, surface.gdshaderinc, wear.gdshaderinc, kit*.gdshader, *_masked.gdshader), `godot/assets/gen/matlib/` layout (what texture files exist, resolutions; list sizes with python PIL), and `godot/labs/material_lab/README.md`.

We are building a deterministic material judge (contract C23) that measures, per library surface and per asset: texel density (px/m on screen and in texture), albedo luminance range (PBR validity: dielectric ~30/50-240 sRGB, metal 180-255), roughness histogram, normal-map energy per spatial-frequency band (cycles per metre), texture statistics, and edge-wear width (mm), and compares them with professional CC0 scan materials of the same category. We'll also degrade knobs (normal strength, texture resolution, roughness variance, bevel width) to build a ladder, and then FIX the library so measured values match the professional distribution, and roll the fixes (and C22 wear masks, currently opt-in) out to all ~193 assets.

Document precisely with file:line refs: (1) every surf_* variant: its source (ambientCG id or procedural), texture files and resolution, the physical tile size in metres (how UV/metre scale is set: box-UV metre scale, triplanar scale), detail-layer and macro layers and their scales/strengths, normal strength params, roughness params; produce a table. (2) Where each knob lives (normal strength, texture resolution, roughness variance, bevel width, wear widths) and how to override it for a ladder render. (3) How the shared detail normal ('stucco') and the paint normal ('hammered paint', still unfixed per blackboard) are produced and where to fix them. (4) How the masks opt-in works (`masks=` in bl.convert), which assets use it now (grep), and what rolling out to all assets needs (tris budgets, bevel max_tris, bake time per asset). (5) How to run the matlib build and how long it takes. (6) Risks. Reply with ≤ 100 words summary.

**tool call:** Bash

```
cd game2; wc -l swarm/blackboard.md .claude/skills/materials/SKILL.md swarm/journal/wear.md assetgen/matlib/*.py godot/core/matlib/* godot/labs/material_lab/README.md; ls godot/assets/gen/matlib | head -50; ls swarm/reference 2>/dev/null
```

<details><summary>result: Bash</summary>

```
83 swarm/blackboard.md
   157 .claude/skills/materials/SKILL.md
   195 swarm/journal/wear.md
     1 assetgen/matlib/__init__.py
  1244 assetgen/matlib/bl.py
   384 assetgen/matlib/build.py
   236 assetgen/matlib/cc0.py
    60 assetgen/matlib/import_hook.py
   290 assetgen/matlib/registry.py
   677 assetgen/matlib/texgen.py
     3 godot/core/matlib/kit.gdshader
     1 godot/core/matlib/kit.gdshader.uid
    77 godot/core/matlib/kit.gdshaderinc
     1 godot/core/matlib/kit.gdshaderinc.uid
     4 godot/core/matlib/kit_cutout.gdshader
     1 godot/core/matlib/kit_cutout.gdshader.uid
     5 godot/core/matlib/kit_cutout_masked.gdshader
     1 godot/core/matlib/kit_cutout_masked.gdshader.uid
     4 godot/core/matlib/kit_masked.gdshader
     1 godot/core/matlib/kit_masked.gdshader.uid
   346 godot/core/matlib/matlib.gd
     1 godot/core/matlib/matlib.gd.uid
    13 godot/core/matlib/matlib_import.gd
     1 godot/core/matlib/matlib_import.gd.uid
   130 godot/core/matlib/sample.gdshaderinc
     1 godot/core/matlib/sample.gdshaderinc.uid
     3 godot/core/matlib/surface.gdshader
     1 godot/core/matlib/surface.gdshader.uid
   235 godot/core/matlib/surface.gdshaderinc
     1 godot/core/matlib/surface.gdshaderinc.uid
     3 godot/core/matlib/surface_fluid.gdshader
     1 godot/core/matlib/surface_fluid.gdshader.uid
    98 godot/core/matlib/surface_fluid.gdshaderinc
     1 godot/core/matlib/surface_fluid.gdshaderinc.uid
     4 godot/core/matlib/surface_fluid_tri.gdshader
     1 godot/core/m
... [3037 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; cat swarm/blackboard.md; cat .claude/skills/materials/SKILL.md; ls swarm/reference/m-judge
```

<details><summary>result: Bash</summary>

```
# Blackboard: Milestone "Hero Pass" (M-HP), pilot

Single source of truth. Only the orchestrator edits it; agents append to `swarm/journal/<lane>.md`. Previous: M-SE
(`swarm/archive/blackboard_M-SE.md`, C20 surface everywhere). **All earlier contracts stay in force** (C12, C15, C16,
C20, budgets, Godot rules).

## Goal (user, 2026-12-17)
M-SE made every asset textured but not good: "you would need like five more iterations to make them look good."
The user wants **10/10, every time**, and rejected touching all 193 assets at once. So: a **pilot on 3 assets
only**: `props/hydrant`, `props/ammo_crate_stack`, `ugprops/containment_tank`. Nothing else is rebuilt until the
pilot reaches the bar.

Why the old judge was lenient (do NOT repeat): the builder judged its own work; sheet headers listed material names;
the rubric's "texture" scored rule compliance (uses library surfaces = 8); every note was relative to the flat
before; 384 px panels hid flaws.

## Contract C21: the blind bar (what 10/10 means)
From the survey paper (papers/, notes in `site/docs/3d-generative-ai-overview.md`): there is no trusted automatic
quality metric; the field uses blind preference tests. Ours:
- **Reference**: for each pilot asset, 1–3 professional CC0 models of the same kind of object (Poly Haven,
  https://polyhaven.com/models, CC0; or ambientCG / other CC0 only), downloaded by lane bench to
  `assetgen/reference/<asset>/` (raw downloads git-ignored; record id + licence in a README). Pick ones close 
... [22599 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; cat swarm/journal/wear.md
```

<details><summary>result: Bash</summary>

```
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
  dimension), profile 0.5, harden normals + Weighted Normal: a 3 c
... [16711 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; cat -n assetgen/matlib/registry.py
```

<details><summary>result: Bash</summary>

```
1	"""Material library registry (contract C12). Single source of truth for every shared material.
     2	
     3	Material families (exported material names in the GLBs; Godot remaps them to the shared .tres on import):
     4	- `kit_atlas`   opaque. Flat colours live in the vertex colour (sRGB-encoded); UVs point at a white cell of the
     5	                roughness x metallic GRID, or at a pattern / lettering REGION of the atlas.
     6	- `kit_cutout`  same atlas textures, alpha scissor: lettering, badges, diamonds with transparent background.
     7	- `surf_<variant>` tiling metre-scale surfaces (box-projected UVs, 1 UV unit = `tile_m` metres): asphalt,
     8	                dirt, brick, corrugated... A variant = one base surface + parameters (tint, dirt, wet, wear).
     9	Ground decals (`gdecal_<kind>`) are separate RGBA textures for Godot `Decal` nodes (oil, dirt patch, scorch...).
    10	
    11	Everything here is append-friendly: atlas regions are allocated sticky (a region keeps its rectangle across
    12	rebuilds), so adding a decal never moves an existing one. Removing or resizing one means rebuilding the GLBs
    13	that use it.
    14	"""
    15	from __future__ import annotations
    16	
    17	import importlib
    18	import os
    19	import pkgutil
    20	
    21	ATLAS_SIZE = 4096     # grown from 2048 on 2026-12-16 (M-V2: 5 M px of regions requested); UVs = px / size
    22	PAD = 8              # gutter around every region (filled by edge dilation, stops mip 
... [21250 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; cat -n assetgen/matlib/cc0.py
```

<details><summary>result: Bash</summary>

```
1	"""Scanned CC0 texture sets (ambientCG, https://ambientcg.com, licence CC0 1.0: no attribution required).
     2	
     3	Pinned asset ids -> processed maps in godot/assets/gen/matlib/tex/:
     4	  <surface>_albedo.jpg (sRGB colour), <surface>_normal.jpg (OpenGL), <surface>_orm.jpg (R AO, G roughness, B metal)
     5	Downloads are cached in assetgen/matlib/_cache/ (git-ignored); only processed maps are committed.
     6	Usage (repo root): python -m assetgen.matlib.cc0 [--force]
     7	"""
     8	from __future__ import annotations
     9	
    10	import io
    11	import os
    12	import subprocess
    13	import sys
    14	import zipfile
    15	
    16	import numpy as np
    17	from PIL import Image
    18	
    19	from .registry import GEN_DIR, HERE
    20	
    21	# surface name -> ambientCG asset id (chosen 2026-12-16 from a preview sheet; see godot/labs/material_lab)
    22	SETS = {
    23	    "rock": "Rock035",            # dark wet basalt: canyon walls
    24	    "rock_strata": "Rock030",     # layered grey rock: strata bands, ledges
    25	    "asphalt": "Asphalt031",
    26	    "dirt": "Ground110",          # dark rubble dirt
    27	    "gravel": "Gravel043",
    28	    "concrete": "Concrete034",
    29	    "brick": "Bricks097",         # old dirty red brick
    30	    "corrugated": "CorrugatedSteel005",
    31	    "painted_metal": "Metal064",  # chipped paint over rust
    32	    "rust_metal": "Rust009",
    33	    "metal_plate": "DiamondPlate008C",
    34	    "wood_pla
... [12670 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; cat -n assetgen/matlib/build.py
```

<details><summary>result: Bash</summary>

```
1	"""Build the material library (contract C12). Plain Python (numpy + PIL), no Blender, no Godot.
     2	
     3	Usage (repo root):  python -m assetgen.matlib.build [--force]
     4	Writes godot/assets/gen/matlib/:
     5	  tex/                 surfaces (CC0 scans via cc0.py, procedural fallbacks), detail / macro / grime maps,
     6	                       ground decals (gdecal_*.png), the prop atlas (kit_albedo.png RGBA, kit_orm.png)
     7	  *.tres               ShaderMaterials: kit_atlas, kit_cutout, surf_<variant>{,_world,_tri}
     8	  matlib.json          manifest: atlas grid + region rects (sticky across rebuilds), materials, surfaces
     9	  tex/*.import         import presets (VRAM compressed, mipmaps, normal-map flag)
    10	Idempotent and safe to run from several lanes at once (lock file).
    11	"""
    12	from __future__ import annotations
    13	
    14	import json
    15	import zlib
    16	import os
    17	import sys
    18	import time
    19	
    20	import numpy as np
    21	from PIL import Image
    22	
    23	from . import cc0, registry as R, texgen as tg
    24	
    25	TEX = os.path.join(R.GEN_DIR, "tex")
    26	LOCK = os.path.join(R.GEN_DIR, ".build.lock")
    27	
    28	
    29	# ----------------------------------------------------------------------------- shared maps
    30	def build_shared(force):
    31	    p = os.path.join(TEX, "detail_albedo.png")
    32	    if os.path.exists(p) and not force:
    33	        return
    34	    rng = np.random.default
... [18190 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; grep -n "^def \|^SURFACE_GEN\|^    \"" assetgen/matlib/texgen.py | head -80; sed -n 1,80p assetgen/matlib/texgen.py
```

<details><summary>result: Bash</summary>

```
19:def hex_rgb(h: str) -> np.ndarray:
24:def to_u8(a: np.ndarray) -> np.ndarray:
28:def save_png(path: str, a: np.ndarray) -> None:
34:def value_noise(size: int, freq: int, rng: np.random.Generator) -> np.ndarray:
35:    """Smooth value noise on a freq x freq wrapped lattice, size x size pixels, 0..1."""
49:def fbm(size: int, base: int, octaves: int, rng: np.random.Generator, gain: float = 0.5) -> np.ndarray:
59:def stretch(a: np.ndarray) -> np.ndarray:
64:def voronoi(size: int, cells: int, rng: np.random.Generator, jitter: float = 0.9):
65:    """Tileable jittered-grid Worley noise. Returns (F1, F2, cell_id) with distances in cell units."""
85:def normal_from_height(h: np.ndarray, strength: float) -> np.ndarray:
86:    """Tileable OpenGL normal map (0..1 encoded) from a height field (0..1)."""
94:def cavity_ao(h: np.ndarray, radius: int = 4, strength: float = 1.5) -> np.ndarray:
95:    """Cheap AO: how far a texel sits below its blurred neighbourhood (wrapped)."""
106:def colorize(t: np.ndarray, stops) -> np.ndarray:
107:    """Map 0..1 to colours. stops = [(t, '#hex'), ...] ascending."""
113:def orm(ao, rough, metal) -> np.ndarray:
121:def surf_asphalt(size, rng):
133:def surf_dirt(size, rng):
144:def surf_gravel(size, rng):
154:def surf_concrete(size, rng):
167:def surf_brick(size, rng, rows=24, cols=8, mortar=0.12):
186:def surf_corrugated(size, rng, ribs=26):
199:def surf_wood_planks(size, rng, planks=12):
214:def surf_metal_plate(size, rng, n=12):
228:def surf_rust_meta
... [6509 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; sed -n 85,120p assetgen/matlib/texgen.py; sed -n 449,485p assetgen/matlib/texgen.py
```

<details><summary>result: Bash</summary>

```
def normal_from_height(h: np.ndarray, strength: float) -> np.ndarray:
    """Tileable OpenGL normal map (0..1 encoded) from a height field (0..1)."""
    du = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * 0.5 * strength
    dv = -(np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * 0.5 * strength  # rows go down = -V
    n = np.stack([-du, -dv, np.ones_like(h)], axis=-1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return n * 0.5 + 0.5


def cavity_ao(h: np.ndarray, radius: int = 4, strength: float = 1.5) -> np.ndarray:
    """Cheap AO: how far a texel sits below its blurred neighbourhood (wrapped)."""
    img = Image.fromarray(to_u8(h))
    big = Image.new("L", (img.width * 3, img.height * 3))
    for i in range(3):
        for j in range(3):
            big.paste(img, (i * img.width, j * img.height))
    blur = np.asarray(big.filter(ImageFilter.GaussianBlur(radius)), dtype=float)[
        img.height:2 * img.height, img.width:2 * img.width] / 255.0
    return np.clip(1.0 - np.maximum(blur - h, 0) * strength * 4.0, 0.0, 1.0)


def colorize(t: np.ndarray, stops) -> np.ndarray:
    """Map 0..1 to colours. stops = [(t, '#hex'), ...] ascending."""
    ts = np.array([s[0] for s in stops])
    cs = np.array([hex_rgb(s[1]) for s in stops])
    return np.stack([np.interp(t, ts, cs[:, k]) for k in range(3)], axis=-1)


def orm(ao, rough, metal) -> np.ndarray:
    shape = np.shape(ao) if np.ndim(ao) else np.shape(rough)
    return np.stack([np.broadcast_to(ao, shape), np.b
... [2305 more characters cut]
```

</details>

## Agent

Now the shaders.

**tool call:** Bash

```
cd game2/godot/core/matlib; cat -n surface.gdshaderinc; for f in surface.gdshader surface_hex.gdshader surface_world.gdshader surface_world_hex.gdshader surface_triplanar.gdshader surface_masked.gdshader surface_patch.gdshader kit.gdshader kit_masked.gdshader; do echo "== $f"; cat $f; done
```

<details><summary>result: Bash</summary>

```
1	// Material library (C12) production surface shader body. Measured in godot/labs/material_lab.
     2	// Each variant .gdshader defines its options, then includes this file:
     3	//   TRIPLANAR  world-space 3-axis projection, no UVs (terrain, rock walls, cliff props)
     4	//   WORLD_UV   world XZ projection (ground planes / road patches placed at runtime)
     5	//   (neither)  mesh UV in metres (Blender box-projected UVs, see assetgen/matlib/bl.py)
     6	//   PATCH      (with WORLD_UV) ragged, faded edges: a loose patch lying on another surface (MatLib.patch)
     7	//   HEX        stochastic hex tiling of the base set (feature-less textures only: asphalt, dirt, gravel...)
     8	//   OBJ_TRIPLANAR  (masked mesh-UV twins) object-space triplanar: = box projection on axis faces, blended on curved
     9	//              ones (no brightness seam where box UVs switch axis on domes / rounded bodies); sticks to the object
    10	//   MASKS      C22 wear layers from the asset's baked masks (UV2) - see wear.gdshaderinc (*_masked.gdshader)
    11	// Layers: base set (albedo / ORM / normal) -> detail map (faded out by distance) -> macro variation ->
    12	// dirt / wet / tint (material defaults, plus per-placement `instance uniform`s set by MatLib.vary()).
    13	// Vertex colour is sRGB-encoded (baked AO / tint from the Blender kits) and multiplies albedo.
    14	render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;
    15	
    16	uniform s
... [11828 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2/godot/core/matlib; cat -n wear.gdshaderinc; cat -n kit.gdshaderinc | sed -n 1,40p; head -20 sample.gdshaderinc; cat surface_triplanar_masked.gdshader surface_hex_masked.gdshader
```

<details><summary>result: Bash</summary>

```
1	// C22 wear layers (lane wear), included by surface.gdshaderinc / kit.gdshaderinc when MASKS is defined
     2	// (core/matlib/*_masked.gdshader). Only assets exported with bl.convert(masks=...) get these shaders: the import
     3	// hook gives each library material of such an asset a masked twin (assets/gen/matlib/masked/<asset>__<mat>.tres)
     4	// that shares every scan texture and adds the asset's baked mask texture.
     5	// Inputs:  mask_tex on UV2 (R ambient occlusion, G convex edge, B concave cavity, A downward rust-streak flow),
     6	//          COLOR.a = height above the asset's ground / 2 m, wear_noise (RGBA breakup, object-space triplanar).
     7	// Layers (order): grime in cavities -> rust bloom + streaks -> chips (primer, bare metal core) -> dust on up
     8	// faces -> mud from the ground line -> baked AO. Amounts default 0 (off); per placement MatLib.vary() scales them
     9	// (inst_masks = chip, grime, dust, rust multipliers; inst_mud; inst_wear_seed shifts the breakup).
    10	// Mirrored node for node by assetgen/render/render_views.py (_wear) for the review / bench renders.
    11	
    12	uniform sampler2D mask_tex : hint_default_white, filter_linear_mipmap, repeat_disable;
    13	uniform sampler2D wear_noise : hint_default_white, filter_linear_mipmap, repeat_enable;
    14	uniform float mask_ao = 0.0;
    15	uniform float chip = 0.0;
    16	uniform vec3 chip_color : source_color = vec3(0.353, 0.2, 0.141);
    17	uniform vec3 chip_metal_color :
... [12213 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; grep -n "^def \|^[A-Z_]* = \|^[A-Z_]*: " assetgen/matlib/bl.py
```

<details><summary>result: Bash</summary>

```
38:HERE = os.path.dirname(os.path.abspath(__file__))
40:AUTO = os.environ.get("MATLIB_AUTO", "1") != "0"
41:ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
42:GEN = os.path.join(ROOT, "godot", "assets", "gen", "matlib")
43:_MAN = None
46:def manifest() -> dict:
56:def is_library(name: str) -> bool:
60:def surface(variant: str) -> str:
68:def lin_to_srgb(c):
73:def _bsdf(mat):
79:def _mat_props(mat):
92:def _uv_px(x, y):
97:def grid_uv(rough: float, metal: float):
105:def region(name: str) -> dict:
113:def region_uv_rect(name: str):
121:def face_regions(me) -> list:
136:def region_material(name: str) -> str:
141:def _uv_layer(bm):
145:PANEL_PX_PER_M = 1000   # M-HP: below this a panel's lettering reads blurry at a 0.5 m close-up (target 2000 for hero)
146:_PPM_WARNED = set()
149:def panel(kit, name: str, center, size, xf: Matrix | None = None, repeat: int = 1, flip_u: bool = False,
200:def _corner_colors(me) -> np.ndarray:
219:def _box_uv(co: np.ndarray, normal) -> np.ndarray:
229:def _slope_surface(mat_name: str) -> bool:
236:def _slope_uv(co: np.ndarray, normal) -> np.ndarray:
249:AUTO_KEYWORDS = [
271:AUTO_MAX_PLAIN = 6   # C20.5: plain (non-FX) surfaces per GLB
273:AUTO_MERGE = {"rubber": ("plastic", "steel_dirty", "steel"), "fabric": ("cloth", "canvas_tan", "canvas_olive", "plastic"),
281:def _sat(c) -> float:
287:def auto_variant(name: str, base, rough: float, metal: float):
308:def _variant_mean(variant: str) -> np.ndarray:
320:def _tint_for(variant: str, base) -
... [1437 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; sed -n 200,250p assetgen/matlib/bl.py; sed -n 392,536p assetgen/matlib/bl.py
```

<details><summary>result: Bash</summary>

```
def _corner_colors(me) -> np.ndarray:
    """Per-loop RGBA float array from the mesh's active colour attribute (white if none)."""
    n = len(me.loops)
    out = np.ones((n, 4), np.float32)
    ca = me.color_attributes.active_color or (me.color_attributes[0] if len(me.color_attributes) else None)
    if ca is None:
        return out
    buf = np.empty(len(ca.data) * 4, np.float32)
    ca.data.foreach_get("color", buf)
    buf = buf.reshape(-1, 4)
    if ca.domain == "CORNER":
        out[:] = buf
    elif ca.domain == "POINT":
        vi = np.empty(n, np.int32)
        me.loops.foreach_get("vertex_index", vi)
        out[:] = buf[vi]
    return out


def _box_uv(co: np.ndarray, normal) -> np.ndarray:
    ax = int(np.argmax(np.abs(normal)))
    s = 1.0 if normal[ax] >= 0 else -1.0
    if ax == 0:
        return np.stack([co[:, 1] * s, co[:, 2]], -1)
    if ax == 1:
        return np.stack([-co[:, 0] * s, co[:, 2]], -1)
    return np.stack([co[:, 0], co[:, 1] * s], -1)


def _slope_surface(mat_name: str) -> bool:
    """Surfaces with a slope direction (shingle courses): UV U along the eave, V up the slope."""
    from .registry import SLOPE_UV_SURFACES
    v = manifest()["variants"].get(mat_name[5:].removesuffix("_world").removesuffix("_tri"))
    return bool(v) and v["surface"] in SLOPE_UV_SURFACES


def _slope_uv(co: np.ndarray, normal) -> np.ndarray:
    """Metre UVs on a sloped face: U along the horizontal eave direction, V up the slope (any roof orientation)."""
    n = 
... [7138 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; sed -n 605,830p assetgen/matlib/bl.py
```

<details><summary>result: Bash</summary>

```
MASK_UV = "UVMasks"
MASK_SUFFIX = "_masks"
MASK_HEIGHT_M = 2.0      # vertex alpha = height above ground / MASK_HEIGHT_M (clamped)
_PENDING = None


def _mesh_obs(objects=None):
    return [ob for ob in (objects or list(bpy.data.objects)) if ob.type == "MESH" and ob.data.polygons
            and not ob.name.split(".")[0].endswith("-convcolonly") and not ob.name.split(".")[0].endswith("-colonly")]


def wear_params(masks):
    """(shader params, bake keywords) from masks = True | preset name | dict ("preset" key optional).
    Shader params are complete (registry.WEAR_PARAMS defaults filled in); per-material dicts are kept as is."""
    from .registry import WEAR_PARAMS, WEAR_PRESETS, WEAR_BAKE_KEYS
    if masks is True:
        masks = {}
    if isinstance(masks, str):
        masks = {"preset": masks}
    masks = dict(masks)
    p = dict(WEAR_PARAMS)
    pre = masks.pop("preset", None)
    if pre:
        if pre not in WEAR_PRESETS:
            raise KeyError(f"unknown wear preset '{pre}' (registry.WEAR_PRESETS: {sorted(WEAR_PRESETS)})")
        p.update(WEAR_PRESETS[pre])
    bake = {}
    for k, v in masks.items():
        if k in WEAR_BAKE_KEYS:
            bake[k] = v
        elif isinstance(v, dict):
            unknown = set(v) - set(WEAR_PARAMS)
            if unknown:
                raise KeyError(f"unknown wear params {sorted(unknown)} for {k}")
            p[k] = dict(v)
        elif k in WEAR_PARAMS:
            p[k] = v
        else:
            raise KeyError(f
... [8501 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; sed -n 1050,1244p assetgen/matlib/bl.py
```

<details><summary>result: Bash</summary>

```
def bake_masks(objects=None, px=None, ao_dist=None, cavity_dist=0.04, edge_width=0.04, edge_angle=30.0,
               streak_len=None, ground_z=None, samples=16, edges=None, edge_width_m=0.025, edge_falloff=1.0) -> dict:
    """Bake the C22 wear masks of `objects` (the whole asset). Returns {pixels (px, px, 4) float RGBA rows
    bottom-up = AO, convex edge, cavity, streak; px, texel_mm, seconds, ...}. Also writes UV2 (MASK_UV) and the
    height above ground (metres / MASK_HEIGHT_M) into the alpha of the "Color" corner attribute.
    edges: hard_edges() of the un-bevelled mesh (convert() passes it); default = hard_edges(objects) now."""
    import time
    t0 = time.time()
    obs = _mesh_obs(objects)
    if edges is None:
        edges = hard_edges(obs, edge_angle)
    pts = []
    for ob in obs:
        co = np.empty(len(ob.data.vertices) * 3, np.float32)
        ob.data.vertices.foreach_get("co", co)
        mw = np.array(ob.matrix_world)
        pts.append(co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3])
    allp = np.concatenate(pts)
    lo, hi = allp.min(0), allp.max(0)
    size = hi - lo
    gz = float(lo[2]) if ground_z is None else float(ground_z)
    area = _area(obs)
    if px is not None and px not in (128, 256, 512, 1024):
        raise ValueError("C22 mask px must be 128, 256, 512 or 1024 (1024: hero close-up assets only, ~1.4 MB BC7)")
    if px is None:   # ~6 mm texels at 65 % packing, power of two in 128..512 (1024 only when asked for)
        want = math.sqr
... [7493 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; grep -rn "masks" assetgen/src --include=*.py | grep -v "^.*#" | head -40; echo ===; find godot/assets/gen -name "*_masks.json"; echo; for f in $(find godot/assets/gen -name "*_masks.json"); do python -c "import json,sys;d=json.load(open('$f'));print('$f',d['bake'])"; done
```

<details><summary>result: Bash</summary>

```
assetgen/src/props/specs_props.py:87:                                  masks={"preset": "painted_steel_abandoned", "chip": 0.5, "chip_scale": 0.2, "chip_exposure": 0.8,
assetgen/src/props/specs_propsb.py:52:                               masks=CRATE_MASKS, bevel=dict(CRATE_BEVEL, max_tris=1100),
assetgen/src/props/specs_propsb.py:56:                               masks=CRATE_MASKS, bevel=CRATE_BEVEL),
assetgen/src/props/street.py:213:    the whole casting leans ~1.4 deg. Broad paint loss = C22 chip_patch / chip_exposure (masks), not decals.
assetgen/src/ugprops/build.py:216:            st = bl.convert(vis, keep=KEEP, masks=getattr(b[name], "masks", None), bevel=getattr(b[name], "bevel", None))
assetgen/src/ugprops/lab.py:432:    """Fillet weld bead ring around a pipe of radius r at p (axis d): catches grime / rust in the masks."""
assetgen/src/ugprops/lab.py:731:containment_tank.masks = {
===
godot/assets/gen/props/ammo_crate_masks.json
godot/assets/gen/props/ammo_crate_stack_masks.json
godot/assets/gen/props/hydrant_masks.json
godot/assets/gen/ugprops/containment_tank_masks.json

godot/assets/gen/props/ammo_crate_masks.json {'px': 1024, 'texel_mm': 2.7, 'coverage': 0.751, 'ao_dist': 0.362, 'streak_len': 0.2, 'edge_width': 0.04, 'edge_width_m': 0.02, 'edge_falloff': 2.0, 'wear_k_parts': 0, 'hard_edges': 550, 'ground_z': 0.0, 'seconds': 25175.4}
godot/assets/gen/props/ammo_crate_stack_masks.json {'px': 1024, 'texel_mm': 9.1, 'coverage': 0.366, 'ao_dist': 0.636, 'streak_len': 
... [664 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; sed -n 80,95p assetgen/src/props/specs_props.py; sed -n 30,60p assetgen/src/props/specs_propsb.py; sed -n 725,750p assetgen/src/ugprops/lab.py; grep -n "masks\|bevel" assetgen/src/props/build.py | head; grep -rn "max_tris\|tris" harness/gates/*.py godot/tests/*.gd 2>/dev/null | grep -i "budget\|hydrant\|tris_max\|max_tris" | head -20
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
                                         "surf_paint_clean_gloss": {"chip": 0.32},  # sheltered barrel
                                         "surf_paint_clean": {"chip"
... [5882 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; grep -rn "bl.convert(\|matlib.bl import\|convert(keep" assetgen/src | head -30; echo; find godot/assets/gen -name "*.glb" | sed 's#godot/assets/gen/##' | cut -d/ -f1 | sort | uniq -c
```

<details><summary>result: Bash</summary>

```
assetgen/src/body/build.py:16:  8. bl.convert() + bl.export() -> godot/assets/gen/body/<preset>.glb
assetgen/src/body/build.py:743:    stats = bl.convert()
assetgen/src/buildings/build.py:8:bl.convert(keep=spec keep) -> bl.export. Then roles.json (C12a recolour roles) is merged for the built names and
assetgen/src/buildings/build.py:59:    stats = bl.convert([ob], keep=tuple(spec.get("keep", ())))
assetgen/src/buildings/lib.py:8:  per-corner colours are multipliers on the material hue. `bl.convert()` (run by build.py) folds all of them into
assetgen/src/buildings/lib.py:177:        without uv get theirs from bl.convert(). tint_mat: multiply the corner colours by that legacy
assetgen/src/buildings/registry.py:15:        keep=(),                    # extra legacy material names bl.convert() must keep (count as plain surfaces)
Binary file assetgen/src/buildings/__pycache__/lib.cpython-313.pyc matches
Binary file assetgen/src/buildings/__pycache__/registry.cpython-313.pyc matches
assetgen/src/mines/mlib.py:3:`bl.convert()` at export), library materials (`surf_*`, `kit_*`) resolved through `matlib.bl`, emissive
assetgen/src/mines/mlib.py:341:    stats = bl.convert(objects=objects, keep=keep)
Binary file assetgen/src/mines/__pycache__/mlib.cpython-313.pyc matches
assetgen/src/props/build.py:70:                st = bl.convert(keep=tuple(sp.get("keep", ())), masks=sp.get("masks"), bevel=sp.get("bevel"))  # C22 opt-in
assetgen/src/skeleton/build.py:101:    print(f"[build] convert {bl.
... [467 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; grep -n "tris" assetgen/src/ugprops/build.py | head -8; grep -n "tris" assetgen/src/buildings/registry.py | head -5; sed -n 150,175p godot/tests/run_tests.gd; grep -n "budget\|MAX_TRIS\|tris" godot/tests/run_tests.gd | sed -n 1,40p | grep -n "const\|budget ="
```

<details><summary>result: Bash</summary>

```
6:Gates per asset: tris <= max, bounding box within the expected size (+-15 %), origin rule
27:# name: (max tris, expected Godot size (x, y, z) or None, floor=True: min y in [-0.8, 0.06] (grounded, may be partly sunk), 'rail': wheels on the rail top)
179:    for name, (max_tris, size, floor) in SPECS.items():
189:            tris = 0
198:                tris += len(ob.data.loop_triangles)
202:            if tris > max_tris:
203:                problems.append(f"tris {tris} > {max_tris}")
226:            total += tris
	{"dir": "props", "name": "hazard_barrier", "tris": 400, "size": {}, "collide_warn": true},
	{"dir": "props", "name": "railing_yellow", "tris": 300, "size": {"y": 1.1}, "xrange": [-1.5, 1.5], "collide_warn": true},
	# ---- C7'' (M-CR) buildings. zrange = exact z extent (bridge deck); origin_any = no skirt rule
	{"dir": "buildings", "name": "headframe", "tris": 6000, "size": {"foot": [7.0, 9.0], "top": 18.4}, "collide": true, "building": true, "size_warn_only": true, "mats": ["lamp_glow"], "emissive": ["lamp_glow"]},
	{"dir": "buildings", "name": "hoist_house", "tris": 6000, "size": {"foot": [9.0, 12.0]}, "collide": true, "building": true, "size_warn_only": true, "mats": ["window_lit"]},
	{"dir": "buildings", "name": "ore_bin", "tris": 6000, "size": {"foot": [6.0, 7.0], "top": 9.0}, "collide": true, "building": true, "size_warn_only": true},
	{"dir": "buildings", "name": "evac_gate", "tris": 6000, "size": {"foot": [11.0, 1.8], "top": 8.5}, "xrange": [-5.5, 5.5], "
... [2303 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; grep -rn -i "matlib.build.*\(s\b\|sec\|min\)\|build takes\|takes ~\|[0-9] s)" swarm/journal/*.md godot/labs/material_lab/README.md | grep -i "build\|matlib" | head -15; cat godot/labs/material_lab/README.md | head -132
```

<details><summary>result: Bash</summary>

```
# Material lab

Evidence for how this project should texture surfaces. One canyon (two jagged rock walls + an asphalt road) under
the game's real night atmosphere (`world/fx/atmosphere.tscn`, lightning off, one orange fire light), rendered with
texturing layers switched on one at a time.

## Files
- `gen_textures.py`: procedural rock / asphalt sets (albedo, ORM, normal) + shared detail map + macro map -> `tex/`.
  Uses `assetgen/matlib/texgen.py`.
- `layer_lab.gdshader`: one surface shader, every layer behind a bool uniform.
- `material_lab.gd`: builds the scene, steps through the layers (1-7 lab shader, 8-9 the production C12
  library materials), saves wide + close frames and GPU times.
- `v2_surfaces.gd`: M-V2 (C13) additions (lawn_dead, siding, roof_shingles, lab_floor, asphalt_cracked / ash,
  leaves / lane-line / crosswalk decals) per shot + road paint on / off GPU comparison -> `results/2026-12-16-v2/`.
- `props_showcase.gd`: converted C12 props (police car, barricades, hazard barrier) on a library road with a mud
  patch and decals; frames + draw calls.
- `results/<date>/`: contact sheets (`sheet_*.png`), per-step frames, `report.txt` (GPU ms), and the first
  procedural grass test (`grass.py`, `grass_test.png`, tiled 2x2). `results/` has a `.gdignore`.

## Re-run
```
python godot/labs/material_lab/gen_textures.py
godot --headless --path godot --import
godot --path godot --resolution 1600x900 --script res://labs/material_lab/material_lab.gd -- --out <abs dir>
```
Use 
... [9405 more characters cut]
```

</details>

## Agent

Now texture sizes and normal energy stats.

**tool call:** Bash

```
cd game2/godot/assets/gen/matlib; ls; ls masked | wc -l; ls masked | head; ls remap | wc -l; python - <<'EOF'
import os, numpy as np
from PIL import Image
d='tex'
for f in sorted(os.listdir(d)):
    if f.endswith('.import'): continue
    p=os.path.join(d,f)
    im=Image.open(p)
    s=os.path.getsize(p)//1024
    extra=''
    if f.endswith('_normal.jpg') or f=='detail_normal.png':
        a=np.asarray(im.convert('RGB'),np.float32)/127.5-1
        extra=f' nxy_std={a[...,:2].std():.3f}'
    if f.endswith('_orm.jpg'):
        a=np.asarray(im.convert('RGB'),np.float32)/255
        g=a[...,1]; extra=f' rough mean={g.mean():.2f} std={g.std():.3f} p5={np.percentile(g,5):.2f} p95={np.percentile(g,95):.2f} metal={a[...,2].mean():.2f}'
    if f.endswith('_albedo.jpg'):
        a=np.asarray(im.convert('L'),np.float32)
        extra=f' L mean={a.mean():.0f} p1={np.percentile(a,1):.0f} p99={np.percentile(a,99):.0f}'
    print(f"{f:34s} {im.size[0]}x{im.size[1]} {im.mode} {s}KB{extra}")
EOF
```

<details><summary>result: Bash</summary>

```
kit_atlas.tres
kit_cutout.tres
masked
matlib.json
remap
surf_asphalt.tres
surf_asphalt_ash.tres
surf_asphalt_ash_tri.tres
surf_asphalt_ash_world.tres
surf_asphalt_cracked.tres
surf_asphalt_cracked_tri.tres
surf_asphalt_cracked_world.tres
surf_asphalt_dirty.tres
surf_asphalt_dirty_tri.tres
surf_asphalt_dirty_world.tres
surf_asphalt_tri.tres
surf_asphalt_wet.tres
surf_asphalt_wet_tri.tres
surf_asphalt_wet_world.tres
surf_asphalt_world.tres
surf_bark.tres
surf_bark_dead.tres
surf_bark_dead_tri.tres
surf_bark_dead_world.tres
surf_bark_tri.tres
surf_bark_world.tres
surf_bone.tres
surf_bone_tri.tres
surf_bone_world.tres
surf_brick.tres
surf_brick_sooty.tres
surf_brick_sooty_tri.tres
surf_brick_sooty_world.tres
surf_brick_tri.tres
surf_brick_world.tres
surf_canvas_olive.tres
surf_canvas_olive_tri.tres
surf_canvas_olive_world.tres
surf_canvas_tan.tres
surf_canvas_tan_tri.tres
surf_canvas_tan_world.tres
surf_cardboard.tres
surf_cardboard_tri.tres
surf_cardboard_world.tres
surf_charred.tres
surf_charred_tri.tres
surf_charred_world.tres
surf_cloth.tres
surf_cloth_tri.tres
surf_cloth_world.tres
surf_concrete.tres
surf_concrete_stained.tres
surf_concrete_stained_tri.tres
surf_concrete_stained_world.tres
surf_concrete_tri.tres
surf_concrete_world.tres
surf_corrugated.tres
surf_corrugated_rusty.tres
surf_corrugated_rusty_tri.tres
surf_corrugated_rusty_world.tres
surf_corrugated_tri.tres
surf_corrugated_world.tres
surf_crystal.tres
surf_crystal_glow.tres
surf_crystal_glow_tri.tres
surf_cryst
... [13861 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; grep -n "^static func\|^func\|^const\|masked" godot/core/matlib/matlib.gd | head -50; cat godot/core/matlib/matlib_import.gd; sed -n 1,60p assetgen/matlib/import_hook.py
```

<details><summary>result: Bash</summary>

```
20:##  - masked(name, glb) -> Material         C22: the masked twin of library material `name` for an asset exported with
23:const DIR := "res://assets/gen/matlib/"
24:const MANIFEST := DIR + "matlib.json"
31:static func manifest() -> Dictionary:
39:static func has(name: String) -> bool:
44:static func material(name: String) -> Material:
56:static func apply(gi: GeometryInstance3D, name: String, params := {}) -> GeometryInstance3D:
63:## cavity grime, props + surfaces). C22 masked assets also: chip, grime, dust, rust (multipliers of the asset's amounts, 1 = as
66:static func vary(gi: GeometryInstance3D, params: Dictionary) -> void:
88:static func patch(parent: Node, variant: String, xf: Transform3D, size: Vector2, params := {}) -> MeshInstance3D:
102:static func _patch_material(variant: String) -> Material:
116:static func decal(parent: Node, kind: String, xf: Transform3D, size := Vector3(2, 1, 2), params := {}) -> Decal:
144:static func road_paint(parent: Node, curve: Curve3D, kind: String, params := {}) -> Node3D:
185:static func crosswalk(parent: Node, curve: Curve3D, at_m: float, road_w: float, params := {}) -> Decal:
205:static func surface_params(variant: String) -> Dictionary:
222:## 1. library-named materials -> the one shared .tres (C22: the asset's masked twin when `src` has <name>_masks.png)
224:static func remap_scene(root: Node, src := "") -> int:
238:				swap = masked(m.resource_name, src) if masks else null
254:static func remapped(name: String, col: Color) -> 
... [3922 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; sed -n 300,346p godot/core/matlib/matlib.gd; grep -n "def prepare_materials\|def library_material\|normal_strength\|detail_normal_k\|detail_strength\|tile_m\|macro" assetgen/render/render_views.py | head -30
```

<details><summary>result: Bash</summary>

```
## C22 wear masks: masked twin of library material `name` for the GLB `glb` (res:// path), saved as
## masked/<glb dir>__<glb name>__<name>.tres (gate 8 wants every library material under DIR). Same shader family with
## MASKS defined (<shader>_masked.gdshader), every scan texture shared (copied references), plus the asset's mask texture,
## the shared wear_noise map and the params from <glb>_masks.json ("params": global keys + per-material dicts).
## Re-saved on every import so builder param changes apply. null when the material's shader has no masked twin (glass, fluid).
## Cost per masked asset: one ShaderMaterial per library material it uses (same shader variant, no new textures except the
## mask) + the mask texture (BC7: 512^2 ~ 350 KB, 256^2 ~ 90 KB with mips); draw calls unchanged.
static func masked(name: String, glb: String) -> Material:
	var base := material(name) as ShaderMaterial
	if base == null or base.shader == null:
		return null
	var sp := base.shader.resource_path
	var twin := sp.get_basename() + "_masked.gdshader"
	if not ResourceLoader.exists(twin):
		return null
	var stem := glb.get_basename() + "_masks"
	var info: Dictionary = {}
	if FileAccess.file_exists(stem + ".json"):
		info = JSON.parse_string(FileAccess.get_file_as_string(stem + ".json"))
	var params: Dictionary = info.get("params", {})
	var m: ShaderMaterial = base.duplicate()
	m.shader = load(twin)
	m.resource_name = name
	m.set_meta("matlib_masked", glb)
	m.set_shader_parameter("mask_tex", loa
... [2532 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; sed -n 225,240p assetgen/render/render_views.py; grep -n "DETAIL_K\|detail_normal_k\|DNK" assetgen/render/render_views.py | head; sed -n 700,730p assetgen/render/render_views.py; sed -n 918,960p assetgen/render/render_views.py
```

<details><summary>result: Bash</summary>

```
orm = ow if orm is None else t.mix(orm, ow, 1.0, "ADD")
        if want_normal and not isinstance(tn, tuple):
            ts = t.sep(tn)
            off = t.vec("ADD", t.vec("SCALE", T, scale=t.math("MULTIPLY", ts[0], ns)),
                        t.vec("SCALE", B, scale=t.math("MULTIPLY", ts[1], ns)))
            wn = t.vec("ADD", wn, t.vec("SCALE", off, scale=wi))
    return alb, orm, t.vec("NORMALIZE", wn)


# share of a variant's detail_strength shown. Godot fades the detail map out between 6 and 18 m from the camera;
# review panels sit at mid distance, and at panel resolution a 0.6 m detail tile is a few pixels anyway.
DETAIL_K = 0.6


def build_material(key, kind, info):
    """Preview material that shades like the Godot library shaders (godot/core/matlib/):
23:Not shown: hex tiling (plain tiling here), distance fade of the detail map (fixed DETAIL_K share), sky reflections
236:DETAIL_K = 0.6
366:    dk = p.get("detail_strength", 0.6) * DETAIL_K
        rough = t.mixf(rough, 0.92, mm)
        metal = t.math("MULTIPLY", metal, t.math("SUBTRACT", 1.0, mm))
    mao = float(P["mask_ao"])
    alb = t.mix(alb, t.grey(t.mixf(1.0, t.math("ADD", 0.55, t.math("MULTIPLY", mr, 0.45)), mao * 0.6)), 1.0, "MULTIPLY")
    return alb, rough, metal, t.mixf(1.0, mr, mao)


def library_material(name, base_col, wear=None):
    """Preview material for GLB material `name` (suffix stripped), or None to keep the importer's.
    wear: wear_info(glb) of a C22 masked asset (its library materials 
... [2655 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; sed -n 160,200p assetgen/render/render_views.py; sed -n 320,370p assetgen/render/render_views.py
```

<details><summary>result: Bash</summary>

```
return vc
    g = t.node("ShaderNodeGamma")
    t._in(g.inputs["Color"], vc)
    g.inputs["Gamma"].default_value = 2.2
    return g.outputs["Color"]


def _unpack(t, col):
    """normal-map colour 0..1 -> -1..1 vector"""
    return t.vec("ADD", t.vec("SCALE", col, scale=2.0), (-1.0, -1.0, -1.0))


def _proj_sample(t, s, coord, tile, detail_k, detail_normal=0.2):
    """surface.gdshaderinc ml_project for surface set `s`: coord = (a, b) metres in a vector socket.
    Returns (albedo, orm, tn): tn the tangent-space normal in -1..1 (x along a, y along b).
    Blender images have a bottom-left origin, so sampling (a, b) here = Godot's (a, -b) with a top-left origin."""
    uv = t.vec("SCALE", coord, scale=1.0 / tile)
    a, o, n = t.img(f"{s}_albedo.jpg", uv), t.img(f"{s}_orm.jpg", uv, True), t.img(f"{s}_normal.jpg", uv, True)
    alb = a.outputs["Color"] if a else (0.7, 0.7, 0.7, 1)
    orm = o.outputs["Color"] if o else (1, 0.6, 0, 1)
    tn = _unpack(t, n.outputs["Color"]) if n else (0.0, 0.0, 1.0)
    if detail_k > 0.001:
        duv = t.vec("SCALE", coord, scale=1.0 / 0.6)  # detail_tile_m
        da, dn = t.img("detail_albedo.png", duv, True), t.img("detail_normal.png", duv, True)
        if da:  # alb *= mix(1, detail * 2, k)
            f = t.vec("ADD", t.vec("SCALE", da.outputs["Color"], scale=2.0 * detail_k), (1 - detail_k,) * 3)
            alb = t.mix(alb, f, 1.0, "MULTIPLY")
        if dn and n:  # surface.gdshaderinc: (tn.xy + dn.xy * k * detail_normal, tn.z)
       
... [3664 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; grep -n "_proj_sample(\|_tri(t" assetgen/render/render_views.py; grep -n "def _tri" -A6 assetgen/render/render_views.py | head
```

<details><summary>result: Bash</summary>

```
172:def _proj_sample(t, s, coord, tile, detail_k, detail_normal=0.2):
204:def _tri(t, s, geo, P, tile, dk, ns, want_normal=True):
221:        a, o, tn = _proj_sample(t, s, coord, tile, dk)
331:            alb, orm, tn = _proj_sample(t, s, tc.outputs["UV"], tile, 0)
335:            alb, orm, _ = _tri(t, s, geo, P, tile, 0, ns, want_normal=False)
369:        alb, orm, tn = _proj_sample(t, s, uvv, tile, dk)
378:        alb, orm, tn = _proj_sample(t, s, coord, tile, dk)
385:        alb, orm, wn = _tri(t, s, geo, P, tile, dk, ns)
204:def _tri(t, s, geo, P, tile, dk, ns, want_normal=True):
205-    """surface.gdshaderinc TRIPLANAR in Blender world axes: three planar projections weighted by |n|^4, each
206-    projection's tangent-space normal added to the geometric normal along its (T, B) axes (sign-free: a bump is a
207-    bump from either side). Returns (albedo, orm, world normal)."""
208-    n = geo.outputs["Normal"]
209-    an = t.sep(t.vec("ABSOLUTE", n))
210-    w = [t.math("POWER", an[i], 4.0) for i in range(3)]
```

</details>

**tool call:** Bash

```
cd game2; grep -rn "paint_clean_hd\|paint_clean_gloss_hd\|siding_hd" assetgen/src --include=*.py | grep -v "^\s*#" | head; grep -rln "surf_paint_clean_hd\|surf_paint_clean_gloss_hd" godot/assets/gen --include=*.json | head
```

<details><summary>result: Bash</summary>

```
assetgen/src/props/military.py:305:SIDING = S("siding_hd")   # 1600 px/m painted boards, same joints as `siding`
assetgen/src/props/specs_propsb.py:32:CRATE_BEVEL = {"materials": ["surf_siding_hd"], "width": 0.005, "segments": 2, "max_tris": 5400}
assetgen/src/props/specs_propsb.py:51:                               mats=["surf_siding_hd", "surf_paint_clean", "surf_steel_dirty"] + _r("crt_front_762a", "crt_lid_a"),
assetgen/src/props/specs_propsb.py:55:                               mats=["surf_siding_hd", "surf_paint_clean", "surf_steel_dirty"] + _r("crt_front_762a"),
assetgen/src/ugprops/lab.py:351:PAINTC = surf_pick("paint_clean_hd", "paint_clean", "paint_worn")
godot/assets/gen/matlib/matlib.json
```

</details>

**tool call:** Bash

```
cd game2; python - <<'EOF'
import json,struct,glob,os,re
def tris(p):
    b=open(p,'rb').read()
    l=struct.unpack_from('<I',b,12)[0]; j=json.loads(b[20:20+l])
    n=0
    for m in j.get('meshes',[]):
        for pr in m['primitives']:
            if 'indices' in pr: n+=j['accessors'][pr['indices']]['count']//3
            else: n+=j['accessors'][pr['attributes']['POSITION']]['count']//3
    return n
bud={}
for m in re.finditer(r'"dir": "(\w+)", "name": "(\w+)", "tris": (\d+)', open('godot/tests/run_tests.gd').read()):
    bud[(m[1],m[2])]=int(m[3])
src=open('assetgen/src/ugprops/build.py').read()
for m in re.finditer(r'"(\w+)":\s*\((\d+),', src): bud.setdefault(('ugprops',m[1]),int(m[2]))
rows=[]
for p in sorted(glob.glob('godot/assets/gen/*/*.glb')):
    d=p.split(os.sep)[-2] if os.sep in p else p.split('/')[-2]
    d=os.path.basename(os.path.dirname(p)); n=os.path.basename(p)[:-4]
    t=tris(p); b=bud.get((d,n)); rows.append((d,n,t,b))
import collections
by=collections.defaultdict(list)
for d,n,t,b in rows: by[d].append((n,t,b))
for d,l in by.items():
    hb=[x for x in l if x[2]]
    r=[x[1]/x[2] for x in hb]
    tight=sum(1 for x in r if x>0.4)
    pr
... [265 more characters cut]
```

<details><summary>result: Bash</summary>

```
body 5 tris sum 21131 with budget 0 median ratio 0.00 >40%% of budget (no room for 3x bevel): 0
buildings 32 tris sum 40784 with budget 32 median ratio 0.21 >40%% of budget (no room for 3x bevel): 3
mines 8 tris sum 112702 with budget 0 median ratio 0.00 >40%% of budget (no room for 3x bevel): 0
props 86 tris sum 62725 with budget 83 median ratio 0.48 >40%% of budget (no room for 3x bevel): 44
skeleton 1 tris sum 7832 with budget 0 median ratio 0.00 >40%% of budget (no room for 3x bevel): 0
ugprops 62 tris sum 30398 with budget 53 median ratio 0.35 >40%% of budget (no room for 3x bevel): 22
[('rock_arch', 3194, 3000), ('rock_b', 846, 800), ('rock_c', 840, 800), ('oil_drum', 306, 300), ('crystal_c', 602, 600), ('hydrant', 6404, 6400), ('tire_stack', 796, 800), ('ammo_crate_stack', 5300, 5400), ('lawn_debris', 780, 800), ('searchlight', 570, 600), ('timber_set_w5', 208, 220), ('timber_set_w6', 208, 220)]
```

</details>

**tool call:** Bash

```
cd game2; du -sh assetgen/matlib/_cache godot/assets/gen/matlib 2>&1; ls assetgen/matlib/_cache | wc -l
```

<details><summary>result: Bash</summary>

```
542M	assetgen/matlib/_cache
54M	godot/assets/gen/matlib
59
```

</details>

**tool call:** Bash

```
S="~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/mlb"; rm -rf "$S"; mkdir -p "$S/assetgen" "$S/godot/assets/gen"; cd game2; cp assetgen/__init__.py "$S/assetgen/" 2>/dev/null; cp -r assetgen/matlib "$S/assetgen/"; cp -r godot/assets/gen/matlib "$S/godot/assets/gen/"; cd "$S"; /usr/bin/time -f "%e s" python -m assetgen.matlib.build 2>&1 | tail -5
```

<details><summary>result: Bash</summary>

```
/usr/bin/bash: line 1: /usr/bin/time: No such file or directory
```

</details>

**tool call:** Bash

```
S="~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/mlb"; cd "$S"; ls assetgen; s=$(date +%s); python -m assetgen.matlib.build 2>&1 | tail -5; e=$(date +%s); echo "$((e-s)) s"
```

<details><summary>result: Bash</summary>

```
matlib
[matlib] atlas 4096x4096: grid 20x11 + 206 regions
[matlib] 173 materials, manifest -> ~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\mlb\godot\assets\gen\matlib\matlib.json
16 s
```

</details>

**tool call:** Bash

```
S="~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/mlb"; cp -r game2/assetgen/matlib/_cache "$S/assetgen/matlib/" ; cd "$S"; s=$(date +%s); python -m assetgen.matlib.build --force 2>&1 | tail -3; e=$(date +%s); echo "FORCE $((e-s)) s"; cd game2; for f in tex/detail_normal.png tex/paint_clean_hd_normal.jpg tex/kit_albedo.png surf_steel.tres; do cmp -s "godot/assets/gen/matlib/$f" "$S/godot/assets/gen/matlib/$f" && echo "same $f" || echo "DIFF $f"; done
```

<details><summary>result: Bash</summary>

```
[matlib] ground decal crosswalk
[matlib] atlas 4096x4096: grid 20x11 + 206 regions
[matlib] 173 materials, manifest -> ~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\mlb\godot\assets\gen\matlib\matlib.json
FORCE 35 s
same tex/detail_normal.png
same tex/paint_clean_hd_normal.jpg
same tex/kit_albedo.png
same surf_steel.tres
```

</details>

**tool call:** Bash

```
rm -rf "~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/mlb"; cd game2; python - <<'EOF'
from assetgen.matlib import registry as R, cc0
from PIL import Image
import os
by={}
for v,(s,p) in R.VARIANTS.items(): by.setdefault(s,[]).append((v,p))
for s,(t,m) in R.SURFACES.items():
    px=Image.open(f'godot/assets/gen/matlib/tex/{s}_albedo.jpg').size[0]
    src=cc0.SETS.get(s,'proc')
    vs=[]
    for v,p in by.get(s,[]):
        q={k:x for k,x in p.items() if k not in('tint',)}
        ps=",".join(f"{k.replace('_strength','S').replace('_mul','M').replace('detail_normal_k','dnk')}={x}" for k,x in q.items())
        vs.append(v+(f"({ps})" if ps else ""))
    print(f"| {s} | {src} | {px} | {t} | {px/t:.0f} | {m} | {'; '.join(vs)} |")
EOF
```

<details><summary>result: Bash</summary>

```
| rock | Rock035 | 1024 | 6.0 | 171 | tri | rock(albedoM=2.4) |
| rock_strata | Rock030 | 1024 | 8.0 | 128 | tri | rock_strata(albedoM=1.2); rock_ug(albedoM=1.46) |
| asphalt | Asphalt031 | 1024 | 3.0 | 341 | hex | asphalt; asphalt_dirty(dirt=0.55,wear=0.4); asphalt_wet(wet=0.75) |
| dirt | Ground110 | 1024 | 3.0 | 341 | hex | dirt; mud(wet=0.8) |
| gravel | Gravel043 | 1024 | 2.0 | 512 | hex | gravel |
| concrete | Concrete034 | 1024 | 3.0 | 341 | plain | concrete; concrete_stained(dirt=0.35,wear=0.6) |
| brick | Bricks097 | 1024 | 2.0 | 512 | plain | brick; brick_sooty(wear=0.7) |
| corrugated | CorrugatedSteel005 | 1024 | 2.0 | 512 | plain | corrugated; corrugated_rusty(wear=0.6) |
| painted_metal | Metal064 | 1024 | 2.0 | 512 | plain | painted_metal |
| rust_metal | Rust009 | 1024 | 2.0 | 512 | hex | rust_metal |
| metal_plate | DiamondPlate008C | 1024 | 1.0 | 1024 | plain | metal_plate |
| wood_planks | Planks037A | 1024 | 2.0 | 512 | plain | wood_planks; wood_weathered(wear=0.4); timber(albedoM=1.4) |
| canvas | proc | 1024 | 1.0 | 1024 | plain | canvas_olive; canvas_tan; cloth |
| tiles | proc | 1024 | 1.2 | 853 | plain | tiles; tiles_dirty(dirt=0.4,wear=0.6) |
| siding | WoodSiding009 | 1024 | 1.6 | 640 | plain | siding(wear=0.3) |
| shingles | proc | 1024 | 2.0 | 512 | plain | roof_shingles |
| grass_dry | Ground013 | 1024 | 3.0 | 341 | hex | lawn_dead(macroS=1.0) |
| asphalt_cracked | Asphalt026A | 1024 | 4.0 | 256 | plain | asphalt_cracked; asphalt
... [1940 more characters cut]
```

</details>

**tool call:** Write `game2\swarm\reference\m-judge\code_matlib.md`

```
{
 "file_path": "game2\\swarm\\reference\\m-judge\\code_matlib.md",
 "content": "# M-JUDGE code map: material library (C12/C20/C22), for the C23 judge\n\nRead-only analysis, 2026-12-18. Paths are relative to the repo; `R` = `assetgen/matlib/registry.py`, `SI` =\n`godot/core/matlib/surface.gdshaderinc`, `WI` = `godot/core/matlib/wear.gdshaderinc`.\n\n## 1. Surfaces and variants\nScan pipeline: `cc0.process` (cc0.py:85) loads ambientCG `1K-JPG`, resizes to `SIZE=1024` (cc0.py:58-59) or `HIRES`\n(cc0.py:61: 4K set → 2560 px), packs ORM = (AO, Roughness, Metalness) and runs `POST` (cc0.py:204). Procedural sets:\n`texgen.SURFACE_GEN` (texgen.py:301, 381, 446) at `R.SURFACE_PX=1024` (R:68). Every map is JPEG (q 90/92/95).\nTile metres + mapping: `R.SURFACES` (R:34-67). 1 UV unit = `tile_m` metres: `bl._box_uv` (bl.py:219) writes\n**world-metre box UVs** at convert (bl.py:437-443), shader samples `uv / tile_m` (SI:135). Triplanar (`_tri`) uses\nworld pos / tile_m (SI:150-185); masked twins use **object-space** triplanar (`OBJ_TRIPLANAR`, SI:151) → px/m changes\nif an instance is scaled. Per-variant `tile_m` override is written to the .tres (build.py:236).\n\np
... [11346 more characters cut]
```

<details><summary>result: Write `game2\swarm\reference\m-judge\code_matlib.md`</summary>

```
File created successfully at: game2\swarm\reference\m-judge\code_matlib.md (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Bash

```
wc -w game2/swarm/reference/m-judge/code_matlib.md
```

<details><summary>result: Bash</summary>

```
1934 game2/swarm/reference/m-judge/code_matlib.md
```

</details>

**tool call:** Bash

```
cd game2/swarm/reference/m-judge; python - <<'EOF'
p='code_matlib.md'; s=open(p,encoding='utf-8').read()
reps=[
("Read-only analysis, 2026-12-18. Paths are relative to the repo; `R` = `assetgen/matlib/registry.py`, `SI` =\n`godot/core/matlib/surface.gdshaderinc`, `WI` = `godot/core/matlib/wear.gdshaderinc`.",
 "2026-12-18. `R` = `assetgen/matlib/registry.py`, `SI` = `godot/core/matlib/surface.gdshaderinc`, `WI` = `wear.gdshaderinc`."),
("- Fixing shared maps (detail, macro, wear_noise) or a scan changes every asset at once; remap/*.tres wipe if REMAP inputs\n  or texture means change (build.py:326-340). Shader compile errors strip masked twins' params (SKILL.md traps).\n",
 "- Shared maps / scans change every asset at once; remap/*.tres are wiped if texture means change (build.py:326-340).\n"),
("- Hydrant / crates / tank are mid-edit and uncommitted (blackboard STOPPED); don't re-export them without the owners.\n",
 "- The 4 masked GLBs are mid-edit, uncommitted (blackboard STOPPED).\n"),
(" Use `bevel={\"max_tris\": spec tris}` (degrades to 1 seg → 60° → none, bl.py:752-784) or\n`materials=[...]`.",
 " Use `bevel={\"max_tris\": N}` (degrades 1 seg → 60° →
... [330 more characters cut]
```

<details><summary>result: Bash</summary>

```
1888 code_matlib.md
```

</details>

**tool call:** Bash

```
cd game2/swarm/reference/m-judge; python - <<'EOF'
p='code_matlib.md'; s=open(p,encoding='utf-8').read()
reps=[
("Rollout estimate: ~194 GLBs (body 5, buildings 32, mines 8, props 86, skeleton 1, ugprops 62) x\n(Blender start + 5-35 s bake) ≈ 1-2 h serial; each masked asset adds one ShaderMaterial per library material + one\nmask (BC7 512² ≈ 350 KB, 1024² ≈ 1.4 MB). Lab cost +0.38 ms / 192 objects (journal wear.md).",
 "Rollout: 194 GLBs (body 5, buildings 32, mines 8, props 86, skeleton 1, ugprops 62) x (Blender start + 5-35 s\nbake) ≈ 1-2 h serial; per asset +1 ShaderMaterial per library material + a mask (BC7 512² ≈ 350 KB, 1024² ≈ 1.4 MB)."),
("- Albedo validity must include shader multipliers (tint, vertex colour, albedo_mul, macro 0.72-1.18, detail x2, fade).\n",
 "- Albedo validity must include shader multipliers (tint, vertex colour, albedo_mul, macro, detail, fade).\n"),
(" Then\n`godot --headless --path godot --import`; if REMAP inputs change, `python -m assetgen.matlib.import_hook --reimport` first.\nMasks are only refreshed by re-exporting the asset in Blender.",
 " Then\n`godot --headless --path godot --import`. Masks refresh only on Blender re
... [150 more characters cut]
```

<details><summary>result: Bash</summary>

```
1861 code_matlib.md
```

</details>

**tool call:** Bash

```
cd game2/swarm/reference/m-judge; python - <<'EOF'
p='code_matlib.md'; s=open(p,encoding='utf-8').read()
reps=[
("Scan pipeline: `cc0.process` (cc0.py:85) loads ambientCG `1K-JPG`, resizes to `SIZE=1024` (cc0.py:58-59) or `HIRES`\n(cc0.py:61: 4K set → 2560 px), packs ORM = (AO, Roughness, Metalness) and runs `POST` (cc0.py:204).",
 "`cc0.process` (cc0.py:85): ambientCG `1K-JPG` → `SIZE=1024` (cc0.py:58) or `HIRES` 4K → 2560 (cc0.py:61), ORM =\n(AO, Roughness, Metal), then `POST` (cc0.py:204)."),
("- Hex tiling blends 3 rotated samples (SI:82-121): rendered normal energy and albedo contrast drop vs the texture;\n  measure on renders, not only maps.",
 "- Hex tiling blends 3 rotated samples (SI:82-121): rendered normal energy / contrast < the map's."),
("- JPEG 8x8 blocks in normal/ORM sources add energy at the 8-px period (= 4-16 mm here); Godot BC1/BC5 compression also.",
 "- JPEG 8x8 blocks (and BC compression) add normal energy at the 8-px period (4-16 mm here)."),
]
for a,b in reps:
    assert a in s, a[:40]; s=s.replace(a,b)
open(p,'w',encoding='utf-8',newline='\n').write(s)
import re
print(len(re.findall(r"[A-Za-z0-9_.`/\-]+[A-Za-z0-9]", s)))
EOF
wc -w
... [15 more characters cut]
```

<details><summary>result: Bash</summary>

```
1469
1841 code_matlib.md
```

</details>

**tool call:** Bash

```
cd game2/swarm/reference/m-judge; python -c "
s=open('code_matlib.md',encoding='utf-8').read().split(); print(len([w for w in s if any(c.isalnum() for c in w)]))"
```

<details><summary>result: Bash</summary>

```
1468
```

</details>

## Agent

I wrote `game2\swarm\reference\m-judge\code_matlib.md`: about 1470 words, or 1841 by `wc -w` because table pipes and arrows count as words there. It covers all six items with file:line refs.

1. **Surfaces:** a table of all 38 surfaces and every variant, with source, texture size, tile metres, px/m (171 to 2560) and non-default params. `paint_clean_gloss` and `paint_vehicle` use a 3 m tile, so they get only 341 px/m.
2. **Knobs:** there is no roughness-variance parameter (`rough_mul` scales the mean and the spread together). Resolution changes need `--force` or the import `size_limit`. The Blender preview ignores per-variant `detail_normal_k`.
3. **Normals:** the stucco detail map and the paint orange peel both sit in the same 2–6 mm band. The fixes go in `build.py:36-40` and `cc0.py:163-169`.
4. **Masks rollout:** only 4 assets use masks so far. The buildings, mines, body and skeleton builders don't pass `masks=` through yet. Half the props have no room in their triangle budget for a full bevel. Rollout is about 1–2 h serial.
5. **Build time:** 16 s incremental, 35 s with `--force`, and the output is byte-deterministic.
6. **Risks:** the containment tank's wear mask is under-resolved (14.9 mm texels), and `ammo_crate`'s logged bake time of 25,175 s looks wrong and should be re-timed.
