"""C22 wear-mask policy (lane infra, M-JD): one place that decides masks + bevel for an asset of any family.

Precedence (every family build script):
  1. builder function attribute `fn.masks` / `fn.bevel` (set even to False/None-on-purpose = explicit, wins)
  2. the family's spec row / entry (`masks=` / `bevel=` keys: props specs, buildings SPECS)
  3. only with the switch (`--masks-default` on the build script, or env `G2_MASKS_DEFAULT=1`): `default()` below,
     a preset by the asset's dominant surface (face area, after the C20 auto map), bevel only when the tris budget
     has headroom, bake px by asset size.
Without the switch and without an explicit setting an asset stays unmasked (unchanged output).

Usable from any Blender family script: sys.path.insert(0, <assetgen/src/props>); import wear_policy.
`bpy` is imported lazily so the tables can be read from plain Python (tests, reports).
"""
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
RUN_TESTS = os.path.join(ROOT, "godot", "tests", "run_tests.gd")
ENV = "G2_MASKS_DEFAULT"
UNSET = object()   # "no explicit setting" (an attribute / key that is absent)

# Wanted presets (requested from lane library, swarm/journal/infra.md REQUESTS) -> the stand-in used meanwhile:
# an existing registry.WEAR_PRESETS preset + WEAR_PARAMS overrides. When library adds the name it is used as is.
FALLBACK = {
    "bare_steel": {"preset": "painted_steel", "chip": 0.0, "chip_metal": 0.0, "sun_fade": 0.0, "decal_wear": 0.0,
                   "rust": 0.35, "streaks": 0.7},
    "wood": {"preset": "clean", "grime": 0.5, "dust": 0.35, "mud": 0.35, "mud_height": 0.2, "sun_fade": 0.5,
             "streaks": 0.3},
    "rock": {"preset": "clean", "mask_ao": 0.8, "grime": 0.45, "dust": 0.45, "mud": 0.3, "mud_height": 0.3},
    "cloth": {"preset": "plastic", "sun_fade": 0.6, "grime": 0.55, "dust": 0.45},
    "skin": {"preset": "clean", "mask_ao": 0.5, "grime": 0.1, "dust": 0.0},
    "bone": {"preset": "clean", "mask_ao": 0.8, "grime": 0.5, "dust": 0.1},
}

# dominant library variant -> wanted preset. None = no masks (FX / glowing / organic foliage).
VARIANT_PRESET = {}
for _p, _vs in {
    "painted_steel": ("paint_worn", "paint_vehicle", "paint_clean", "paint_clean_gloss", "paint_clean_hd",
                      "paint_clean_gloss_hd", "painted_metal", "corrugated", "metal_plate"),
    "painted_steel_abandoned": ("corrugated_rusty", "rust_metal"),
    "bare_steel": ("steel", "steel_dirty"),
    "plastic": ("plastic", "plastic_worn", "rubber"),
    "concrete": ("concrete", "concrete_stained", "brick", "brick_sooty", "tiles", "tiles_dirty", "lab_floor",
                 "asphalt", "asphalt_dirty", "asphalt_wet", "asphalt_cracked", "asphalt_ash", "roof_shingles"),
    "wood": ("timber", "wood_planks", "wood_weathered", "siding", "siding_hd", "cardboard", "bark", "bark_dead",
             "charred"),
    "rock": ("rock", "rock_strata", "rock_ug", "dirt", "mud", "gravel", "lawn_dead"),
    "cloth": ("cloth", "canvas_olive", "canvas_tan", "fabric", "leather"),
    "skin": ("skin", "hair"),
    "bone": ("bone",),
    None: ("crystal", "crystal_glow", "glass_dirty", "fluid_glow"),
}.items():
    for _v in _vs:
        VARIANT_PRESET[_v] = _p

# family / builder-module overrides of the painted presets (olive army paint chips to olive-grey primer)
MILITARY_MODULES = {"military"}   # sitegear is construction kit (hazard yellow), not army olive

# px by the asset's largest extent (m); 1024 is for hero close-ups and only ever set explicitly
PX_STEPS = ((0.75, 256), (1e9, 512))
BEVEL_HEADROOM = 0.85   # bevel only when tris <= 85 % of the budget; bevel() then degrades within max_tris


def enabled(argv=()):
    return "--masks-default" in argv or os.environ.get(ENV, "") not in ("", "0", "false", "False")


def _registry():
    import sys
    src = os.path.join(ROOT, "assetgen")
    if src not in sys.path:
        sys.path.insert(0, src)
    from matlib import registry
    return registry


def preset_masks(name):
    """masks value for a wanted preset name: the registry preset when it exists, else the FALLBACK dict."""
    if name is None:
        return None
    if name in _registry().WEAR_PRESETS:
        return {"preset": name}
    return dict(FALLBACK[name])


_BUDGETS = None


def budget(dir_, name, fallback=None):
    """Gate 4 tris budget of godot/assets/gen/<dir_>/<name>.glb from run_tests.gd (else `fallback`)."""
    global _BUDGETS
    if _BUDGETS is None:
        _BUDGETS = {}
        try:
            txt = open(RUN_TESTS, encoding="utf-8").read()
            for m in re.finditer(r'\{"dir": "(\w+)", "name": "(\w+)", "tris": (\d+)', txt):
                _BUDGETS[(m.group(1), m.group(2))] = int(m.group(3))
        except OSError:
            pass
    return _BUDGETS.get((dir_, name), fallback)


def _obs(objects):
    import bpy
    obs = objects if objects is not None else list(bpy.data.objects)
    return [o for o in obs if o.type == "MESH" and o.data.polygons and "colonly" not in o.name]


def dominant(objects=None, keep=()):
    """[(variant, area m2)] of the visual meshes, largest first. Flat-colour materials are resolved through the
    same C20 auto map convert() will apply (bl.plan_auto); kept / FX materials count as their own names."""
    import numpy as np
    _registry()
    from matlib import bl
    obs = _obs(objects)
    auto = bl.plan_auto(obs, keep)
    area = {}
    for ob in obs:
        me = ob.data
        s = max(abs(v) for v in ob.matrix_world.to_scale())
        a = np.empty(len(me.polygons), np.float32)
        me.polygons.foreach_get("area", a)
        idx = np.empty(len(me.polygons), np.int32)
        me.polygons.foreach_get("material_index", idx)
        per = np.bincount(idx, weights=a, minlength=len(me.materials)) * s * s
        for i, m in enumerate(me.materials):
            if m is None or i >= len(per) or per[i] <= 0:
                continue
            n = m.name.split(".")[0]
            if n.startswith("surf_"):
                v = n[5:].removesuffix("_world").removesuffix("_tri")
            elif n in auto:
                v = auto[n]
            else:
                v = n   # atlas (kit_*), FX or kept material
            area[v] = area.get(v, 0.0) + float(per[i])
    return sorted(area.items(), key=lambda kv: -kv[1])


def _extent(obs):
    lo, hi = [1e9] * 3, [-1e9] * 3
    for ob in obs:
        for c in ob.bound_box:
            w = ob.matrix_world @ __import__("mathutils").Vector(c)
            for i in range(3):
                lo[i], hi[i] = min(lo[i], w[i]), max(hi[i], w[i])
    return max(hi[i] - lo[i] for i in range(3)) if obs else 0.0


def _tris(obs):
    n = 0
    for ob in obs:
        ob.data.calc_loop_triangles()
        n += len(ob.data.loop_triangles)
    return n


def default(objects=None, keep=(), tris_budget=None, module=None, bevel_ok=True, ground_z=None):
    """(masks, bevel, why) chosen by policy for the current scene / `objects`. ground_z: Blender z of the ground
    (buildings: 0, their skirt reaches -2 and would sink the mud line)."""
    obs = _obs(objects)
    if not obs:
        return None, None, "no meshes"
    dom = [(v, a) for v, a in dominant(obs, keep) if v in VARIANT_PRESET]   # library surfaces only (not atlas / FX)
    if not dom:
        return None, None, "no library surface"
    var = dom[0][0]
    want = VARIANT_PRESET[var]
    if want is None:
        return None, None, f"dominant {var}: FX, unmasked"
    if want in ("painted_steel", "painted_steel_abandoned") and module in MILITARY_MODULES:
        want = "military"
    masks = preset_masks(want)
    d = _extent(obs)
    masks["px"] = next(px for lim, px in PX_STEPS if d <= lim)
    if ground_z is not None:
        masks["ground_z"] = ground_z
    t = _tris(obs)
    if not bevel_ok or not tris_budget or t > BEVEL_HEADROOM * tris_budget:
        bevel = False
    else:
        bevel = {"max_tris": int(tris_budget)}
    real = want if want in _registry().WEAR_PRESETS else f"{want}->fallback({masks.get('preset')})"
    why = (f"dominant {var} ({dom[0][1]:.1f} m2) -> {real}, px {masks['px']} (extent {d:.1f} m), "
           f"bevel {'max_tris ' + str(tris_budget) if bevel else 'off'} (tris {t}/{tris_budget})")
    return masks, bevel, why


def resolve(fn=None, spec=None, argv=(), objects=None, keep=(), tris_budget=None, module=None, bevel_ok=True,
            name="?", ground_z=None):
    """(masks, bevel) for convert(): fn attribute > spec key > policy (when enabled()) > (None, None)."""
    m = getattr(fn, "masks", UNSET) if fn is not None else UNSET
    b = getattr(fn, "bevel", UNSET) if fn is not None else UNSET
    if m is UNSET and spec is not None:
        m = spec.get("masks", UNSET)
    if b is UNSET and spec is not None:
        b = spec.get("bevel", UNSET)
    if m is not UNSET:
        return m, (None if b is UNSET else b)
    if not enabled(argv):
        return None, (None if b is UNSET else b)
    pm, pb, why = default(objects, keep, tris_budget, module, bevel_ok, ground_z)
    print(f"[wear_policy] {name}: {why}")
    return pm, (pb if b is UNSET else b)
