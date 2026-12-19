"""Blender side of the material library (contract C12). Import from any lane's Blender script:

    sys.path.insert(0, "<repo>/assetgen"); from matlib import bl

- bl.panel(kit, region, center, size, ...)  flat quad showing an atlas region (stripes, lettering, sign plate).
                                           Replaces building detail out of geometry (striped prisms, 3D text).
- bl.surface(name)                         material name for a tiling surface, e.g. bl.surface("brick").
                                           Faces using it get metre box-UVs in convert().
- bl.convert(keep=...)                     run once before export. C20 (surface everywhere): every plain
                                           flat-colour material that was not given bl.surface(...) is AUTO-MAPPED
                                           to a surface variant (auto_variant(): material-name keywords, then
                                           metal / darkness / saturation), its colour kept as an sRGB vertex-colour
                                           tint matched to the scan's mean, metre box UVs. Nothing exported lands
                                           on a flat kit_atlas grid cell any more. Atlas regions (bl.panel) stay on
                                           kit_atlas / kit_cutout. Emissive / transparent / `keep` materials stay as
                                           they are (FX scripts and recolouring look them up by name). Returns
                                           stats incl. `auto` (faces auto-mapped) and `auto_map` {material: variant}
                                           so a lane sees what it didn't map explicitly (also printed).
- bl.export(path)                          glTF export without embedded images (Godot remaps library materials
                                           to the shared .tres on import, see godot/core/matlib/matlib_import.gd).
- bl.material(name)                        Blender preview material for a library name (renders only).

Kits must provide: kit.bm (bmesh), kit.slot(mat_name) -> slot index, kit.col (loop float colour layer) and
resolve library names in their get_material via `bl.is_library(name)` / `bl.material(name)`.
"""
from __future__ import annotations

import json
import math
import os
import re

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
# C20 safety net on (default). False only restores the old kit_atlas grid fallback (gate 8 c20_flat will FAIL it).
AUTO = os.environ.get("MATLIB_AUTO", "1") != "0"
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
GEN = os.path.join(ROOT, "godot", "assets", "gen", "matlib")
_MAN = None


def manifest() -> dict:
    global _MAN
    if _MAN is None:
        p = os.path.join(GEN, "matlib.json")
        if not os.path.exists(p):
            raise RuntimeError("material library not built: run `python -m assetgen.matlib.build` from the repo root")
        _MAN = json.load(open(p))
    return _MAN


def is_library(name: str) -> bool:
    return name in manifest()["materials"]


def surface(variant: str) -> str:
    n = "surf_" + variant
    if not is_library(n):
        raise KeyError(f"unknown surface variant '{variant}' (see assetgen/matlib/registry.py VARIANTS)")
    return n


# ----------------------------------------------------------------------------- colour helpers
def lin_to_srgb(c):
    c = np.clip(c, 0.0, 1.0)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055)


def _bsdf(mat):
    if mat is None or not mat.use_nodes:
        return None
    return next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)


def _mat_props(mat):
    """(base linear rgb, roughness, metallic, emissive?, transparent?) from a Principled material."""
    b = _bsdf(mat)
    if b is None:
        c = mat.diffuse_color if mat else (1, 1, 1, 1)
        return np.array(c[:3]), 0.8, 0.0, False, False
    base = np.array(b.inputs["Base Color"].default_value[:3])
    em = b.inputs["Emission Strength"].default_value > 0 and max(b.inputs["Emission Color"].default_value[:3]) > 0
    alpha = b.inputs["Alpha"].default_value < 0.999 or getattr(mat, "surface_render_method", "") == "BLENDED"
    return base, b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value, em, alpha


# ----------------------------------------------------------------------------- atlas UVs
def _uv_px(x, y):
    a = manifest()["atlas"]["size"]
    return (x / a, 1.0 - y / a)  # Blender UV origin bottom-left; atlas pixel rows go down


def grid_uv(rough: float, metal: float):
    g = manifest()["atlas"]["grid"]
    i = int(np.argmin([abs(r - rough) for r in g["rough"]]))
    j = int(np.argmin([abs(m - metal) for m in g["metal"]]))
    c = g["cell"]
    return _uv_px((i + 0.5) * c, (j + 0.5) * c)


def region(name: str) -> dict:
    r = manifest()["atlas"]["regions"].get(name)
    if r is None:
        raise KeyError(f"unknown atlas region '{name}': add it to assetgen/matlib/decals/<lane>.py and run "
                       f"`python -m assetgen.matlib.build`")
    return r


def region_uv_rect(name: str):
    """(u_min, v_min, u_max, v_max) of a region in Blender UV space (for gates: which faces show a region)."""
    x, y, w, h = region(name)["rect"]
    u0, v1 = _uv_px(x, y)
    u1, v0 = _uv_px(x + w, y + h)
    return u0, v0, u1, v1


def face_regions(me) -> list:
    """Per polygon: the atlas region name its UV centroid falls in ("" if none). For gates (front markers)."""
    regs = {n: region_uv_rect(n) for n in manifest()["atlas"]["regions"]}
    uvl = me.uv_layers.active
    out = []
    for p in me.polygons:
        if uvl is None:
            out.append("")
            continue
        u = sum(uvl.data[i].uv[0] for i in p.loop_indices) / p.loop_total
        v = sum(uvl.data[i].uv[1] for i in p.loop_indices) / p.loop_total
        out.append(next((n for n, (a, b, c, d) in regs.items() if a <= u <= c and b <= v <= d), ""))
    return out


def region_material(name: str) -> str:
    return "kit_cutout" if region(name)["alpha"] else "kit_atlas"


# ----------------------------------------------------------------------------- builders
def _uv_layer(bm):
    return bm.loops.layers.uv.get("UVMap") or bm.loops.layers.uv.new("UVMap")


PANEL_PX_PER_M = 1000   # M-HP: below this a panel's lettering reads blurry at a 0.5 m close-up (target 2000 for hero)
_PPM_WARNED = set()


def panel(kit, name: str, center, size, xf: Matrix | None = None, repeat: int = 1, flip_u: bool = False,
          inset: float = 0.0, both_sides: bool = False):
    """Quad in the local XZ plane facing -Y (a prop's front), `size` = (width x, height z) metres, showing atlas
    region `name`. repeat > 1 tiles the region `repeat` times along X (long striped boards). xf places it.
    inset shrinks the UV rect by that many pixels (avoids sampling the gutter at grazing mips)."""
    r = region(name)
    x, y, w, h = r["rect"]
    ppm = w / max(size[0] / repeat, 1e-6)
    if ppm < PANEL_PX_PER_M and name not in _PPM_WARNED:
        _PPM_WARNED.add(name)
        print(f"[matlib] panel '{name}': {ppm:.0f} px/m (< {PANEL_PX_PER_M}: blurry in 0.5 m close-ups; hero assets want "
              f">= 2000 px/m: add a bigger region, regions are sticky, never resize in place)")
    u0, v1 = _uv_px(x + inset, y + inset)
    u1, v0 = _uv_px(x + w - inset, y + h - inset)
    if flip_u:
        u0, u1 = u1, u0
    mat = kit.slot(region_material(name))
    uvl = _uv_layer(kit.bm)
    cx, cy, cz = center
    W, H = size
    m = (xf if xf is not None else Matrix.Identity(4)) @ Matrix.Translation((cx, cy, cz))
    faces = []
    for k in range(repeat):
        xa = -W / 2 + W * k / repeat
        xb = -W / 2 + W * (k + 1) / repeat
        corners = [(xa, -H / 2, u0, v0), (xb, -H / 2, u1, v0), (xb, H / 2, u1, v1), (xa, H / 2, u0, v1)]
        sides = [False, True] if both_sides else [False]
        for back in sides:
            vs = [kit.bm.verts.new(m @ Vector((px, 0.0, pz))) for px, pz, _, _ in corners]
            order = [0, 1, 2, 3] if not back else [1, 0, 3, 2]
            f = kit.bm.faces.new([vs[i] for i in order])
            f.material_index = mat
            for lp, i in zip(f.loops, order):
                lp[uvl].uv = (corners[i][2], corners[i][3])
                lp[kit.col] = (1.0, 1.0, 1.0, 1.0)
            faces.append(f)
    # make the face normal point to local -Y (front); flip if the winding came out the other way
    front = (m.to_3x3() @ Vector((0, -1, 0))).normalized()
    for f in faces[::2] if both_sides else faces:
        f.normal_update()
        if f.normal.dot(front) < 0:
            f.normal_flip()
    if both_sides:
        for f in faces[1::2]:
            f.normal_update()
            if f.normal.dot(front) > 0:
                f.normal_flip()
    return faces


# ----------------------------------------------------------------------------- convert + export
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
    n = normal / max(np.linalg.norm(normal), 1e-9)
    eave = np.cross([0.0, 0.0, 1.0], n)
    eave /= max(np.linalg.norm(eave), 1e-9)
    up = np.cross(n, eave)
    return np.stack([co @ eave, co @ up], -1)


# ----------------------------------------------------------------------------- C20 auto map
# (keywords, variant) in priority order; matched against the words of the lower-cased legacy material name
# (split on "_", digits, ...; plural s / es stripped): "tyre_black" and "tyres" match "tyre", "cable" does not match "cab".
# "steel" = metal in general: a coloured, non-metallic "metal" part is painted steel -> paint_worn.
AUTO_KEYWORDS = [
    (("glass", "window", "screen", "lens", "visor"), None),          # keep: glass is a named FX material
    (("rust",), "rust_metal"),
    (("tyre", "tire", "rubber", "hose", "gasket", "seal", "cable", "cord", "wheel"), "rubber"),
    (("crystal", "shard", "geode"), "crystal"),
    (("bone", "skull", "femur"), "bone"),
    (("leather", "saddle", "strap", "holster", "belt"), "leather"),
    (("sleeping", "bedroll", "mattress", "quilt", "duvet", "puffer", "padding"), "fabric"),
    (("cloth", "fabric", "canvas", "tarp", "tent", "sandbag", "bag", "bed", "curtain", "shirt", "pants", "jacket",
      "uniform", "rope", "flag"), "cloth"),
    (("wood", "timber", "plank", "pallet", "log", "sleeper", "board", "bark", "branch", "trunk"), "timber"),
    (("concrete", "cement", "curb", "kerb", "jersey"), "concrete"),
    (("brick",), "brick"),
    (("asphalt",), "asphalt"),
    (("rock", "stone", "boulder", "gravel"), "rock_strata"),
    (("plastic", "cone", "bin", "bucket", "housing", "console", "toy", "pvc", "jerrycan", "helmet", "casing",
      "keyboard", "monitor"), "plastic"),
    (("paint", "body", "hull", "door", "hood", "fender", "cab"), "paint_worn"),
    (("steel", "metal", "iron", "chrome", "pipe", "rail", "pole", "frame", "bolt", "grate", "grill", "chain",
      "wire", "cage", "beam", "girder", "truss", "rod", "tank", "barrel", "drum", "ladder", "post", "hinge",
      "handle", "rim", "hub", "axle", "spring", "blade", "gun", "nozzle", "valve"), "steel"),
]
AUTO_MAX_PLAIN = 6   # C20.5: plain (non-FX) surfaces per GLB
AUTO_MAX_PLAIN_SMALL = 3     # M-JD (perf): assets whose largest extent < SMALL_EXTENT_M (props: hydrant, cone, bin)
SMALL_EXTENT_M = 2.0
# over budget: a dropped auto variant folds into the first of these that the GLB already uses, else the most-used
AUTO_MERGE = {"rubber": ("plastic", "steel_dirty", "steel"), "fabric": ("cloth", "canvas_tan", "canvas_olive", "plastic"),
              "cloth": ("fabric", "canvas_tan", "canvas_olive"), "leather": ("plastic", "cloth", "fabric"),
              "bone": ("plastic", "concrete"), "crystal": ("plastic",), "plastic": ("paint_worn", "paint_vehicle"),
              "paint_worn": ("paint_vehicle", "plastic"), "steel": ("steel_dirty", "metal_plate", "paint_worn"),
              "rust_metal": ("steel_dirty", "corrugated_rusty", "painted_metal"), "timber": ("wood_planks", "wood_weathered"),
              "concrete": ("concrete_stained", "brick"), "rock_strata": ("rock", "concrete")}


def _sat(c) -> float:
    c = np.asarray(c, float)
    mx, mn = float(c.max()), float(c.min())
    return 0.0 if mx <= 1e-6 else (mx - mn) / mx


def auto_variant(name: str, base, rough: float, metal: float):
    """Surface variant for a plain flat-colour material (C20 safety net). None = keep the material as is."""
    toks = {t for t in re.split(r"[^a-z]+", name.lower()) if t}
    toks |= {t[:-1] for t in toks if t.endswith("s")} | {t[:-2] for t in toks if t.endswith("es")}
    for keys, v in AUTO_KEYWORDS:
        if toks & set(keys):
            if v == "steel" and metal <= 0.5 and _sat(base) > 0.25:
                return "paint_worn"      # coloured "metal" part = painted steel
            if v == "paint_worn" and metal > 0.5 and _sat(base) <= 0.25:
                return "steel"
            return v
    if metal > 0.5:
        return "steel"
    lum = float(np.dot(np.asarray(base, float), [0.2126, 0.7152, 0.0722]))
    if lum < 0.03 and rough >= 0.75:
        return "rubber"              # near-black and matte: rubber / tyre-like
    if _sat(base) > 0.25:
        return "paint_worn"
    return "plastic"


def _variant_mean(variant: str) -> np.ndarray:
    """Mean linear albedo of a variant as rendered with a white vertex colour (scan mean x tint x albedo_mul)."""
    man = manifest()
    v = man["variants"][variant]
    mean = np.array(man["surfaces"][v["surface"]].get("mean_linear", [0.5, 0.5, 0.5]), float)
    t = v.get("tint")
    if t:
        t = np.array([int(t.lstrip("#")[i:i + 2], 16) / 255.0 for i in (0, 2, 4)])
        mean = mean * np.where(t <= 0.04045, t / 12.92, ((t + 0.055) / 1.055) ** 2.4)
    return np.maximum(mean * float(v.get("albedo_mul", 1.0)), 1e-3)


def _tint_for(variant: str, base) -> np.ndarray:
    """Linear vertex colour so the variant's average matches the part's flat colour (can only darken: clamped)."""
    return np.clip(np.asarray(base, float) / _variant_mean(variant), 0.0, 1.0)


def plan_auto(objects, keep=()) -> dict:
    """{material name: variant} for every plain flat-colour material on `objects`, merged so the GLB keeps
    <= AUTO_MAX_PLAIN plain surfaces (AUTO_MAX_PLAIN_SMALL under SMALL_EXTENT_M): the least-used auto variants fold
    into the most-used plain surface."""
    fx = set(manifest().get("fx_variants", []))
    use, lib, auto = {}, set(), {}
    for ob in objects:
        me = ob.data
        if not me.polygons:
            continue
        idx = np.empty(len(me.polygons), np.int32)
        me.polygons.foreach_get("material_index", idx)
        counts = np.bincount(idx, minlength=len(me.materials))
        for i, m in enumerate(me.materials):
            if m is None or i >= len(counts) or counts[i] == 0:
                continue
            if is_library(m.name):
                v = m.name[5:].removesuffix("_world").removesuffix("_tri") if m.name.startswith("surf_") else m.name
                if v not in fx:
                    lib.add(m.name)
                    use[m.name] = use.get(m.name, 0) + int(counts[i])
                continue
            if m.name in keep:
                continue
            base, rough, metal, em, alpha = _mat_props(m)
            if em or alpha:
                continue
            v = auto.get(m.name) or auto_variant(m.name, base, rough, metal)
            if v is None:
                continue
            auto[m.name] = v
            use[surface(v)] = use.get(surface(v), 0) + int(counts[i])
    new = sorted({surface(v) for v in auto.values()} - lib, key=lambda n: -use.get(n, 0))
    cap = AUTO_MAX_PLAIN
    pts = [ob.matrix_world @ Vector(c) for ob in objects for c in ob.bound_box]
    if pts:
        ext = max(max(p[i] for p in pts) - min(p[i] for p in pts) for i in range(3))
        if ext < SMALL_EXTENT_M:
            cap = AUTO_MAX_PLAIN_SMALL
    room = cap - len(lib)
    if len(new) > max(room, 0):
        kept = new[:max(room, 0)]
        cands = kept + sorted((n for n in lib if n.startswith("surf_")), key=lambda n: -use.get(n, 0))
        target = (max(cands, key=lambda n: use.get(n, 0)) if cands else new[0])[5:]
        avail = {n[5:] for n in cands}
        for mname, v in auto.items():
            if surface(v) in new and surface(v) not in kept:
                auto[mname] = next((p for p in AUTO_MERGE.get(v, ()) if p in avail), target)
    return auto


def _axis_surface(mat_name: str) -> bool:
    """Surfaces whose texture follows a body's length (crystal striations): V along the face's longest edge."""
    from .registry import AXIS_UV_SURFACES
    v = manifest()["variants"].get(mat_name[5:].removesuffix("_world").removesuffix("_tri"))
    return bool(v) and v["surface"] in AXIS_UV_SURFACES


def _axis_uv(co: np.ndarray, normal) -> np.ndarray:
    """Metre UVs with V along the polygon's longest edge (pointed up), U across it in the face plane."""
    n = np.asarray(normal, float)
    n /= max(np.linalg.norm(n), 1e-9)
    e = np.roll(co, -1, axis=0) - co
    d = e[int(np.argmax(np.linalg.norm(e, axis=1)))].astype(float)
    d -= n * float(d @ n)
    if np.linalg.norm(d) < 1e-9:
        return _box_uv(co, normal)
    d /= np.linalg.norm(d)
    if d[2] < 0:
        d = -d
    u = np.cross(d, n)
    return np.stack([co @ u, co @ d], -1)


def convert_object(ob, keep=(), auto=None) -> dict:
    me = ob.data
    if not me.polygons:
        return {}
    mats = [m for m in me.materials]
    names = [m.name if m else "" for m in mats]
    props = [_mat_props(m) if m and not is_library(m.name) else None for m in mats]
    col = _corner_colors(me)
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    uvl = me.uv_layers.active
    uv = np.empty(len(me.loops) * 2, np.float32)
    uvl.data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    vi = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", vi)
    mw = np.array(ob.matrix_world)
    co_w = co @ mw[:3, :3].T + mw[:3, 3]

    new_names, remap = [], {}
    stats = {"kit": 0, "kept": 0, "surf": 0, "panel": 0, "auto": 0}
    auto = auto if auto is not None else (plan_auto([ob], keep) if AUTO else {})

    def slot(n):
        if n not in new_names:
            new_names.append(n)
        return new_names.index(n)

    poly_mat = np.empty(len(me.polygons), np.int32)
    out_col = col.copy()
    encode = np.zeros(len(me.loops), bool)
    for p in me.polygons:
        li = slice(p.loop_start, p.loop_start + p.loop_total)
        n = names[p.material_index] if p.material_index < len(names) else ""
        pr = props[p.material_index] if p.material_index < len(props) else None
        if is_library(n):
            if n.startswith("surf_"):
                if _slope_surface(n) and abs(p.normal[2]) < 0.98:
                    uv[li] = _slope_uv(co_w[vi[li]], np.array(p.normal))
                elif _axis_surface(n):
                    uv[li] = _axis_uv(co_w[vi[li]], np.array(p.normal))
                else:
                    uv[li] = _box_uv(co_w[vi[li]], np.array(p.normal))
                stats["surf"] += 1
            else:
                stats["panel"] += 1
            encode[li] = True
            poly_mat[p.index] = slot(n)
        elif pr is None or n in keep or pr[3] or pr[4] or (n not in auto and AUTO):
            poly_mat[p.index] = slot(n)  # legacy material, legacy linear vertex colour
            stats["kept"] += 1
        elif n in auto:
            v = auto[n]                  # C20 safety net: flat colour -> surface variant, colour as tint
            out_col[li, :3] = col[li, :3] * _tint_for(v, pr[0])
            uv[li] = (_axis_uv if _axis_surface(surface(v)) else _box_uv)(co_w[vi[li]], np.array(p.normal))
            encode[li] = True
            poly_mat[p.index] = slot(surface(v))
            stats["auto"] += 1
            stats.setdefault("auto_map", {})[n] = v
        else:
            base, rough, metal = pr[0], pr[1], pr[2]
            out_col[li, :3] = col[li, :3] * base
            uv[li] = grid_uv(rough, metal)
            encode[li] = True
            poly_mat[p.index] = slot("kit_atlas")
            stats["kit"] += 1
    out_col[encode, :3] = lin_to_srgb(out_col[encode, :3])
    uvl.data.foreach_set("uv", uv.ravel())
    for a in [a for a in me.color_attributes]:
        me.color_attributes.remove(a)
    ca = me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
    ca.data.foreach_set("color", out_col.ravel())
    me.color_attributes.active_color = ca
    me.color_attributes.render_color_index = me.color_attributes.active_color_index
    by_name = {m.name: m for m in mats if m}
    me.materials.clear()
    for n in new_names:
        me.materials.append(by_name.get(n) or material(n))
    me.polygons.foreach_set("material_index", poly_mat)
    me.update()
    return stats


# ----------------------------------------------------------------------------- M-JD draw calls: join static nodes
# Godot draws one call per (mesh surface x material) per node: a material used by 3 static nodes of a GLB is 3 draws
# (perf journal: C20 took GLB surfaces 993 -> 1353, spawn view 1479 -> 1970 draws). export() joins the static mesh
# nodes of a GLB that share a parent into one node, so each material is one surface. Never joined: nodes named in
# `keep_nodes` or with a custom property `keep_node`, names with a Godot import suffix ('-col', '-rigid', ...),
# animated / constrained / parented-to-bone / instanced (shared mesh) / shape-keyed / modifier-carrying nodes, nodes
# with children, names containing a MOVING token, and anything in a scene with an armature. Done in export() on
# joined copies (originals untouched, callers' object references stay valid); export(path, keep_nodes=(...)).
JOIN = True
MOVING_TOKENS = ("wheel", "tire", "tyre", "door", "rotor", "blade", "fan", "propeller", "turret", "hatch", "lid",
                 "arm", "boom", "searchlight", "beacon", "spin", "yaw", "pitch", "pivot", "flag", "cage", "cable",
                 "lift", "gate", "anim", "move", "rot", "socket", "anchor", "light", "lamp", "glow", "fx")


def _uv_key(ob):
    """UV layer names after export normalisation (one layer -> 'UVMap'); None = layers join can't merge safely."""
    names = [u.name for u in ob.data.uv_layers]
    if len(names) <= 1:
        return ("UVMap",)
    return tuple(names) if names[0] == "UVMap" and len(set(names)) == len(names) else None


def _joinable(ob, keep_nodes) -> bool:
    nm = ob.name.split(".")[0]
    low = nm.lower()
    toks = {t for t in re.split(r"[^a-z]+", low) if t}
    return not (nm in keep_nodes or ob.get("keep_node") or "-" in nm or ob.children or ob.animation_data
                or ob.constraints or ob.modifiers or ob.parent_type != "OBJECT"
                or (ob.parent is not None and ob.parent.type == "ARMATURE") or ob.data.users > 1
                or ob.data.shape_keys or _uv_key(ob) is None or toks & set(MOVING_TOKENS))


def _join_groups(keep_nodes=()):
    """{parent name: [joinable mesh objects]} with >= 2 members (see JOIN)."""
    if not JOIN or any(o.type == "ARMATURE" for o in bpy.data.objects):
        return {}
    groups = {}
    for ob in _mesh_obs(None):
        if ob.name in bpy.context.scene.objects and _joinable(ob, set(keep_nodes)):
            groups.setdefault((ob.parent.name if ob.parent else "", _uv_key(ob)), []).append(ob)
    return {k: g for k, g in groups.items() if len(g) > 1}


def _join_for_export(keep_nodes=()):
    """Non-destructive: joined COPIES of each group are linked to the scene and the originals unlinked for the export
    (callers keep valid references to their objects). Returns an undo record for _unjoin_after_export."""
    groups = _join_groups(keep_nodes)
    rec = {"copies": [], "unlinked": []}
    scol = bpy.context.scene.collection
    for _, g in groups.items():
        copies = []
        for ob in g:
            c = ob.copy()
            c.data = ob.data.copy()
            if len(c.data.uv_layers) == 1:   # same layer name, or join keeps two layers and the exporter picks one
                c.data.uv_layers[0].name = "UVMap"
            scol.objects.link(c)
            c.parent = ob.parent
            c.matrix_world = ob.matrix_world.copy()
            copies.append(c)
        for ob in g:
            cols = list(ob.users_collection)
            for col in cols:
                col.objects.unlink(ob)
            rec["unlinked"].append((ob, cols))
        act = max(copies, key=lambda o: len(o.data.polygons))
        act.name = max(g, key=lambda o: len(o.data.polygons)).name.split(".")[0] + "_static"
        with bpy.context.temp_override(active_object=act, object=act, selected_objects=copies,
                                       selected_editable_objects=copies):
            bpy.ops.object.join()
        rec["copies"].append(act)
    if groups:
        n = sum(len(g) for g in groups.values())
        print(f"[matlib] M-JD export: {n} static mesh nodes joined into {len(groups)} (draw calls: one surface per "
              f"material per node)")
    return rec


def _unjoin_after_export(rec):
    for c in rec["copies"]:
        me = c.data
        bpy.data.objects.remove(c)
        if me.users == 0:
            bpy.data.meshes.remove(me)
    for ob, cols in rec["unlinked"]:
        for col in cols:
            col.objects.link(ob)


def convert(objects=None, keep=(), masks=None, bevel=None) -> dict:
    """Convert every visual mesh in the scene (colliders '-convcolonly' skipped). Returns summed stats.
    C22 (opt-in): masks = True | preset name | dict (registry.WEAR_PARAMS / WEAR_PRESETS keys, bake keys,
    per-material dicts) bevels hard edges (see bevel()), bakes the wear masks (bake_masks()) and makes export()
    write `<glb>_masks.png` + `<glb>_masks.json`. bevel = None (on when masks are on) | False | True | dict of
    bevel() keywords (width, segments, angle, max_tris)."""
    global _PENDING
    _PENDING = None
    tot = {}
    obs = _mesh_obs(objects)
    if bevel is None:
        bevel = bool(masks)
    edges = None
    if masks:
        edges = hard_edges(obs, (wear_params(masks)[1].get("edge_angle", 30.0)))
    if bevel:
        bst = globals()["bevel"](obs, **(bevel if isinstance(bevel, dict) else {}))
        tot["bevel"] = bst
    auto = plan_auto(obs, keep) if AUTO else {}
    for ob in obs:
        for k, v in convert_object(ob, keep, auto).items():
            if isinstance(v, dict):
                tot.setdefault(k, {}).update(v)
            else:
                tot[k] = tot.get(k, 0) + v
    if tot.get("auto"):
        print(f"[matlib] C20 auto-mapped {tot['auto']} faces (map these explicitly with bl.surface): "
              + ", ".join(f"{m}->{v}" for m, v in sorted(tot.get("auto_map", {}).items())))
    if masks:
        shader, bake = wear_params(masks)
        res = bake_masks(obs, edges=edges, **bake)
        _PENDING = {"pixels": res.pop("pixels"), "params": shader, "bake": res}
        tot["masks"] = res
        print(f"[matlib] C22 masks baked: {res}")
    return tot


def export(path: str, **kw) -> None:
    """glTF export. After convert(masks=...) also writes the wear masks next to the GLB (`<name>_masks.png`,
    `<name>_masks.json`, the png's Godot import preset); without masks, stale mask files of this GLB are removed."""
    global _PENDING
    os.makedirs(os.path.dirname(path), exist_ok=True)
    args = dict(filepath=path, export_format="GLB", use_selection=False, export_yup=True, export_apply=True,
                export_vertex_color="ACTIVE", export_lights=False, export_animations=False, export_cameras=False,
                export_image_format="NONE")
    keep_nodes = kw.pop("keep_nodes", ())
    args.update(kw)
    rec = _join_for_export(keep_nodes) if not args.get("use_selection") else {"copies": [], "unlinked": []}
    try:
        bpy.ops.export_scene.gltf(**args)
    finally:
        _unjoin_after_export(rec)
    stem = os.path.splitext(path)[0] + MASK_SUFFIX
    if _PENDING is not None:
        save_masks(stem, _PENDING)
        _PENDING = None
    else:
        for ext in (".png", ".json"):
            if os.path.exists(stem + ext):
                os.remove(stem + ext)


# ----------------------------------------------------------------------------- preview materials
def material(name: str):
    """Blender material for a library name, textured for review renders (export ignores the images)."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tex_dir = os.path.join(GEN, "tex")

    def img(fn, data=False):
        p = os.path.join(tex_dir, fn)
        if not os.path.exists(p):
            return None
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(p, check_existing=True)
        if data:
            t.image.colorspace_settings.name = "Non-Color"
        return t

    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Color"
    gam = nt.nodes.new("ShaderNodeGamma")  # vertex colour is sRGB-encoded
    gam.inputs["Gamma"].default_value = 2.2
    nt.links.new(vc.outputs["Color"], gam.inputs["Color"])
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    nt.links.new(gam.outputs["Color"], mul.inputs[7])
    if name in ("kit_atlas", "kit_cutout"):
        a, o = img("kit_albedo.png"), img("kit_orm.png", True)
    else:
        v = manifest()["variants"][name[5:].removesuffix("_world").removesuffix("_tri")]
        s = v["surface"]
        a, o = img(f"{s}_albedo.jpg"), img(f"{s}_orm.jpg", True)
        tile = manifest()["surfaces"][s]["tile_m"]
        for t in (a, o):
            if t:
                mp = nt.nodes.new("ShaderNodeMapping")
                mp.inputs["Scale"].default_value = (1 / tile, 1 / tile, 1)
                tc = nt.nodes.new("ShaderNodeTexCoord")
                nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
                nt.links.new(mp.outputs["Vector"], t.inputs["Vector"])
    if a:
        nt.links.new(a.outputs["Color"], mul.inputs[6])
        if name == "kit_cutout":
            nt.links.new(a.outputs["Alpha"], b.inputs["Alpha"])
            m.surface_render_method = "DITHERED"
    nt.links.new(mul.outputs[2], b.inputs["Base Color"])
    if o:
        sep = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(o.outputs["Color"], sep.inputs["Color"])
        nt.links.new(sep.outputs["Green"], b.inputs["Roughness"])
        nt.links.new(sep.outputs["Blue"], b.inputs["Metallic"])
    return m


# ----------------------------------------------------------------------------- C22 wear masks (lane wear)
# Opt-in per asset: bl.convert(masks="painted_steel") (or True / a dict). Pipeline:
#   hard_edges()  convex edges > edge_angle of the un-bevelled mesh (world space) = where paint chips
#   bevel()       Bevel (1-3 cm, 1-2 segments, harden normals) + Weighted Normal on hard edges, within max_tris
#   bake_masks()  UV2 "UVMasks" (smart project, all parts packed together), Cycles bake of AO (big) + AO (small,
#                 = cavity), texel positions / normals; numpy: distance to the hard edges (G) and a downward flow
#                 from edges / crevices (A, rust streaks); height above ground -> vertex-colour alpha (m / 2)
#   export()      <glb>_masks.png (RGBA: AO, edge, cavity, streak; linear data) + <glb>_masks.json (shader params)
# Godot: core/matlib/matlib.gd remap_scene() binds the png to a masked twin of each library material
# (core/matlib/*_masked.gdshader, layers in wear.gdshaderinc). Blender preview: assetgen/render/render_views.py.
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
            raise KeyError(f"unknown wear key '{k}' (registry.WEAR_PARAMS / WEAR_BAKE_KEYS)")
    return p, bake


def _tris(obs) -> int:
    n = 0
    for ob in obs:
        ob.data.calc_loop_triangles()
        n += len(ob.data.loop_triangles)
    return n


def _weld(ob, dist=1e-5):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist)
    bm.to_mesh(ob.data)
    bm.free()


def _face_size(f) -> float:
    """Smallest dimension of a face: its shortest edge (a 3 cm bar's side -> 0.03)."""
    return min(e.calc_length() for e in f.edges)


def hard_edges(objects=None, angle=30.0):
    """Convex edges sharper than `angle` degrees (world space) as (A (n,3), B (n,3), weight (n,), n1 (n,3), n2 (n,3),
    size (n,)). weight = smoothstep(angle, 80 deg); size = smallest dimension of the two faces (thin parts get thin
    chip bands). Boundary edges (open panels / decal quads) are skipped."""
    A, B, W, N1, N2, S = [], [], [], [], [], []
    lo = math.radians(angle)
    for ob in _mesh_obs(objects):
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bm.transform(ob.matrix_world)
        bm.normal_update()
        for e in bm.edges:
            if len(e.link_faces) != 2 or not e.is_convex:
                continue
            a = e.calc_face_angle(0.0)
            if a <= lo:
                continue
            t = min(max((a - lo) / max(math.radians(80) - lo, 1e-6), 0.0), 1.0)
            A.append(e.verts[0].co[:])
            B.append(e.verts[1].co[:])
            W.append(t * t * (3 - 2 * t))
            N1.append(e.link_faces[0].normal[:])
            N2.append(e.link_faces[1].normal[:])
            S.append(min(_face_size(e.link_faces[0]), _face_size(e.link_faces[1])))
        bm.free()

    def f(x, k):
        return np.array(x, np.float64).reshape(-1, k)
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
    vertices first (bevels need connected faces), shades smooth (harden_normals keeps the flat faces flat, the
    bevel strips round, so edges catch the light). Bevel width per edge = min(width, rel x the smallest dimension
    of its faces) (thin parts get thin bevels: no pillows). Respects max_tris (whole asset): drops to 1 segment,
    then to edges > 60 deg, then gives up (no bevel) and says so. materials: list of material names (e.g.
    ["surf_siding_hd"]): only edges touching a face on one of them are bevelled (crate boards, not every strap / latch);
    the rest keeps its hard edges and flat shading. Returns {tris_before, tris_after, segments, angle}."""
    obs = _mesh_obs(objects)
    before = _tris(obs)
    saved = {ob.name: ob.data.copy() for ob in obs}
    tries = [(segments, angle)]
    if max_tris:
        tries += [(1, angle), (1, max(angle, 60.0))]
    for seg, ang in tries:
        for ob in obs:
            old = ob.data
            ob.data = saved[ob.name].copy()
            if old.users == 0:
                bpy.data.meshes.remove(old)
            _weld(ob)
            _bevel_weights(ob, ang, width, rel, materials)
            if materials is None:
                ob.data.shade_smooth()
            else:   # smooth only the bevelled material's faces: unbevelled hardware keeps flat shading
                me = ob.data
                idx = {i for i, m in enumerate(me.materials) if m and m.name in set(materials)}
                sharp = np.array([p.material_index not in idx for p in me.polygons], bool)
                at = me.attributes.get("sharp_face") or me.attributes.new("sharp_face", "BOOLEAN", "FACE")
                at.data.foreach_set("value", sharp)
            m = ob.modifiers.new("c22_bevel", "BEVEL")
            m.width = width
            m.segments = seg
            m.profile = profile
            m.limit_method = "WEIGHT"
            m.harden_normals = True
            m.use_clamp_overlap = True
            m.loop_slide = True
            w = ob.modifiers.new("c22_wnormal", "WEIGHTED_NORMAL")
            w.keep_sharp = True
            w.mode = "FACE_AREA"
            dg = bpy.context.evaluated_depsgraph_get()
            new = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
            for mod in [m, w]:
                ob.modifiers.remove(mod)
            old = ob.data
            ob.data = new
            if old.users == 0:
                bpy.data.meshes.remove(old)
        after = _tris(obs)
        if not max_tris or after <= max_tris:
            for me in saved.values():
                bpy.data.meshes.remove(me)
            return {"tris_before": before, "tris_after": after, "segments": seg, "angle": ang, "width": width,
                    "materials": list(materials) if materials else "all"}
    for ob in obs:  # over budget even at 1 segment / 60 deg: keep the original meshes
        old = ob.data
        ob.data = saved[ob.name]
        if old.users == 0:
            bpy.data.meshes.remove(old)
    print(f"[matlib] C22 bevel skipped: {before} tris + bevel > max_tris {max_tris}")
    return {"tris_before": before, "tris_after": before, "segments": 0, "angle": angle, "width": 0.0}


def _area(obs) -> float:
    a = 0.0
    for ob in obs:
        s = max(abs(v) for v in ob.matrix_world.to_scale())
        a += sum(p.area for p in ob.data.polygons) * s * s
    return a


def unwrap_masks(objects, px=512):
    """UV2 layer MASK_UV on every object, all parts packed into one 0..1 square (smart project, ~4 px margins).
    The first UV layer stays the active / render one (glTF TEXCOORD_0 = UV, TEXCOORD_1 = UV2)."""
    obs = _mesh_obs(objects)
    vl = bpy.context.view_layer
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    for o in vl.objects:
        o.select_set(False)
    for ob in obs:
        me = ob.data
        if not me.uv_layers:
            me.uv_layers.new(name="UVMap")
        lay = me.uv_layers.get(MASK_UV) or me.uv_layers.new(name=MASK_UV)
        me.uv_layers.active = lay
        ob.hide_set(False)
        ob.select_set(True)
    vl.objects.active = obs[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=4.0 / px, area_weight=0.0,
                             correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    for ob in obs:
        me = ob.data
        me.uv_layers.active = me.uv_layers[0]
        me.uv_layers[0].active_render = True


def _encode_wear_k(obs):
    """Per-part wear multiplier (crates request): mesh attribute `wear_k` (FACE or POINT float) or object custom
    property ob["wear_k"] (0..2, 1 = as the asset's params) -> integer offset of UV2.x (q = 0 for 1.0, else
    round(k * 4) + 1, i.e. 0.25 steps): UV2 itself stays in 0..1, wear.gdshaderinc wear_uv2() decodes. Call AFTER
    the bake (the bake reads UV2). Returns how many parts / faces carry a non-default k."""
    n = 0
    for ob in obs:
        me = ob.data
        lay = me.uv_layers.get(MASK_UV)
        if lay is None:
            continue
        att = me.attributes.get("wear_k")
        if att is not None and att.domain in ("FACE", "POINT"):
            v = np.empty(len(att.data), np.float32)
            att.data.foreach_get("value", v)
            if att.domain == "FACE":
                pi = np.repeat(np.arange(len(me.polygons)), [p.loop_total for p in me.polygons])
                li = pi
                k = v[li]
            else:
                vi = np.empty(len(me.loops), np.int32)
                me.loops.foreach_get("vertex_index", vi)
                k = v[vi]
        elif "wear_k" in ob.keys():
            k = np.full(len(me.loops), float(ob["wear_k"]), np.float32)
        else:
            continue
        q = np.where(np.abs(k - 1.0) < 1e-3, 0, np.round(np.clip(k, 0.0, 2.0) * 4.0) + 1).astype(np.float32)
        uv = np.empty(len(me.loops) * 2, np.float32)
        lay.data.foreach_get("uv", uv)
        uv = uv.reshape(-1, 2)
        uv[:, 0] += 2.0 * q
        lay.data.foreach_set("uv", uv.ravel())
        n += int((q > 0).any())
    return n


def _bake_mesh(obs, cutout=False):
    """Temporary object with the parts joined in world space (keeps MASK_UV): the solid faces, or (cutout=True) only
    the transparent atlas panels (kit_cutout stencils / lettering). Those are baked separately so a stencil quad
    floating 1-2 mm off a wall doesn't occlude the wall under it (its transparent board would show a dark
    rectangle of grime / AO). None when there are no such faces."""
    bm = bmesh.new()
    for ob in obs:
        tmp = ob.data.copy()
        tmp.transform(ob.matrix_world)
        b2 = bmesh.new()
        b2.from_mesh(tmp)
        names = [m.name if m else "" for m in tmp.materials]
        kill = [f for f in b2.faces if (f.material_index < len(names) and names[f.material_index] == "kit_cutout") != cutout]
        bmesh.ops.delete(b2, geom=kill, context="FACES")
        b2.to_mesh(tmp)
        b2.free()
        bm.from_mesh(tmp)
        bpy.data.meshes.remove(tmp)
    if not bm.faces:
        bm.free()
        return None
    me = bpy.data.meshes.new("_c22_bake")
    bm.to_mesh(me)
    bm.free()
    lay = me.uv_layers.get(MASK_UV)
    me.uv_layers.active = lay
    lay.active_render = True
    me.materials.clear()
    ob = bpy.data.objects.new("_c22_bake", me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def _bake(ob, img, emit_fn, margin, samples):
    """Cycles EMIT bake of the shader built by emit_fn(node_tree) -> colour socket into image `img`."""
    m = bpy.data.materials.new("_c22_bake_mat")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(emit_fn(nt), em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    tn = nt.nodes.new("ShaderNodeTexImage")
    tn.image = img
    nt.nodes.active = tn
    ob.data.materials.clear()
    ob.data.materials.append(m)
    sc = bpy.context.scene
    sc.cycles.samples = samples
    sc.render.bake.margin = margin
    sc.render.bake.margin_type = "EXTEND"
    sc.render.bake.use_clear = False
    sc.render.bake.target = "IMAGE_TEXTURES"
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.bake(type="EMIT", margin=margin, use_clear=False)
    a = np.empty(img.size[0] * img.size[1] * 4, np.float32)
    img.pixels.foreach_get(a)
    ob.data.materials.clear()
    bpy.data.materials.remove(m)
    return a.reshape(img.size[1], img.size[0], 4)


def _dilate(v, cov, it=12):
    """Fill uncovered texels from covered neighbours (mean), `it` px deep, so mips / bilinear don't pull in 0."""
    v = v.copy()
    c = cov.astype(np.float32)
    for _ in range(it):
        s = np.zeros_like(v)
        n = np.zeros_like(c)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            s += np.roll(np.roll(v * c, dy, 0), dx, 1)
            n += np.roll(np.roll(c, dy, 0), dx, 1)
        grow = (c == 0) & (n > 0)
        v[grow] = s[grow] / n[grow]
        c[grow] = 1.0
    return v


def _edge_mask(P, N, edges, width):
    """Per texel: max over convex edges of weight x (1 - d / width), d = distance to the edge segment, only
    for texels whose normal leans towards one of the edge's two faces (keeps a neighbouring part clean)."""
    A, B, W, N1, N2, S = edges
    EW = np.minimum(width, np.maximum(0.35 * S, 0.004))   # thin parts: chip band <= 35 % of their size
    out = np.zeros(len(P), np.float32)
    if not len(A):
        return out
    lo = P.min(0) - width
    cell = max(width, 1e-3)
    idx = np.floor((P - lo) / cell).astype(np.int64)
    dims = idx.max(0) + 3
    key = (idx[:, 0] * dims[1] + idx[:, 1]) * dims[2] + idx[:, 2]
    buckets = {}
    for i in range(len(A)):
        a0 = np.floor((np.minimum(A[i], B[i]) - width - lo) / cell).astype(int)
        a1 = np.floor((np.maximum(A[i], B[i]) + width - lo) / cell).astype(int)
        a0, a1 = np.maximum(a0, 0), np.minimum(a1, dims - 1)
        for x in range(a0[0], a1[0] + 1):
            for y in range(a0[1], a1[1] + 1):
                for z in range(a0[2], a1[2] + 1):
                    buckets.setdefault((x * dims[1] + y) * dims[2] + z, []).append(i)
    order = np.argsort(key, kind="stable")
    ks, starts = np.unique(key[order], return_index=True)
    ends = np.append(starts[1:], len(order))
    for k, s0, s1 in zip(ks, starts, ends):
        segs = buckets.get(int(k))
        if not segs:
            continue
        ti = order[s0:s1]
        p, n = P[ti], N[ti]
        sg = np.array(segs)
        a, b = A[sg], B[sg]
        ab = b - a
        t = np.clip(((p[:, None, :] - a[None]) * ab[None]).sum(-1) / np.maximum((ab * ab).sum(-1), 1e-12)[None], 0, 1)
        d = np.linalg.norm(p[:, None, :] - (a[None] + t[..., None] * ab[None]), axis=-1)
        lean = np.maximum((n[:, None, :] * N1[sg][None]).sum(-1), (n[:, None, :] * N2[sg][None]).sum(-1)) > 0.3
        v = np.where(lean, W[sg][None] * np.clip(1.0 - d / EW[sg][None], 0, 1), 0.0)
        out[ti] = np.maximum(out[ti], v.max(1))
    return out


def _convexity(P, N, radius, falloff=1.0, max_q=60000):
    """C22 edge band from a WORLD-SPACE radius (independent of face sizes, segment counts or bevels): for each texel,
    how far the surface within `radius` drops below its tangent plane (weighted 1 - (d / r)^2, only points on the same
    sheet: neighbour normal . n > -0.2, so the far side of a thin plate doesn't count). 0 on flat / gently curved
    faces, ~0.2 on the line of a 90 deg edge (two half planes), fading to 0 at `radius` from it; mapped to 0..1 and
    raised to `falloff` (> 1 = tighter to the edge, < 1 = broader plateau). Neighbours are a random subset (max_q)."""
    out = np.zeros(len(P), np.float32)
    if not len(P):
        return out
    rng = np.random.default_rng(22)
    qi = rng.choice(len(P), size=min(len(P), max_q), replace=False)
    Q, QN = P[qi], N[qi]
    lo = P.min(0) - radius
    ip = np.floor((P - lo) / radius).astype(np.int64)
    iq = np.floor((Q - lo) / radius).astype(np.int64)
    dims = np.maximum(ip.max(0), iq.max(0)) + 3

    def key(i):
        return (i[..., 0] * dims[1] + i[..., 1]) * dims[2] + i[..., 2]
    kq = key(iq)
    oq = np.argsort(kq, kind="stable")
    kq_s = kq[oq]
    kp = key(ip)
    op = np.argsort(kp, kind="stable")
    ks, starts = np.unique(kp[op], return_index=True)
    ends = np.append(starts[1:], len(op))
    offs = np.array([(dx * dims[1] + dy) * dims[2] + dz for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1)])
    r2 = radius * radius
    for k, s0, s1 in zip(ks, starts, ends):
        a = np.searchsorted(kq_s, k + offs, "left")
        b = np.searchsorted(kq_s, k + offs, "right")
        nb = np.concatenate([oq[x:y] for x, y in zip(a, b) if y > x]) if (b > a).any() else None
        if nb is None:
            continue
        ti = op[s0:s1]
        p, n = P[ti], N[ti]
        d = Q[nb][None] - p[:, None]                          # (m, k, 3)
        w = np.clip(1.0 - (d * d).sum(-1) / r2, 0.0, None) * ((QN[nb][None] * n[:, None]).sum(-1) > -0.2)
        h = (d * n[:, None]).sum(-1)
        c = -(w * h).sum(1) / np.maximum(w.sum(1), 1e-6) / radius
        out[ti] = c
    return (np.clip((out - 0.03) / 0.16, 0.0, 1.0) ** falloff).astype(np.float32)


def _streaks(P, N, src, length, vox):
    """Downward flow: sources deposited in a voxel grid, carried down with a linear fade over `length` metres,
    read back (cross-shaped column max) by texels on walls (full) / tops (0.35) / undersides (0)."""
    lo = P.min(0) - vox
    idx = np.floor((P - lo) / vox).astype(np.int64)
    dims = idx.max(0) + 2
    g = np.zeros(tuple(dims), np.float32)
    m = src > 0.05
    np.maximum.at(g, (idx[m, 0], idx[m, 1], idx[m, 2]), src[m].astype(np.float32))
    step = vox / max(length, vox)
    for z in range(dims[2] - 2, -1, -1):
        np.maximum(g[:, :, z], g[:, :, z + 1] - step, out=g[:, :, z])
    h = g.copy()
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        np.maximum(h, np.roll(np.roll(g, dx, 0), dy, 1), out=h)
    v = h[idx[:, 0], idx[:, 1], idx[:, 2]]
    nz = N[:, 2]
    recv = np.where(nz < -0.3, 0.0, np.where(nz > 0.7, 0.35, 1.0))
    return v * recv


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
        want = math.sqrt(area / 0.65) / 0.006
        px = int(min(512, max(128, 2 ** math.ceil(math.log2(max(want, 1.0))))))
    if ao_dist is None:
        ao_dist = float(np.clip(0.35 * max(size), 0.15, 1.0))
    if streak_len is None:
        streak_len = float(np.clip(0.45 * size[2], 0.1, 1.2))
    # height above ground -> vertex alpha (exact on planar faces: height is linear in position)
    for ob in obs:
        me = ob.data
        ca = me.color_attributes.get("Color")
        if ca is None:
            ca = me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
            ca.data.foreach_set("color", np.ones(len(ca.data) * 4, np.float32))
            me.color_attributes.active_color = ca
        if ca.domain != "CORNER":
            continue
        vi = np.empty(len(me.loops), np.int32)
        me.loops.foreach_get("vertex_index", vi)
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", co)
        mw = np.array(ob.matrix_world)
        z = (co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3])[vi, 2]
        c = np.empty(len(ca.data) * 4, np.float32)
        ca.data.foreach_get("color", c)
        c = c.reshape(-1, 4)
        c[:, 3] = np.clip((z - gz) / MASK_HEIGHT_M, 0.0, 1.0)
        ca.data.foreach_set("color", c.ravel())
    unwrap_masks(obs, px)
    # Cycles bake on a joined copy, everything else hidden, a ground plane for contact occlusion
    sc = bpy.context.scene
    old_engine = sc.render.engine
    hidden = {o.name: o.hide_render for o in sc.objects}
    for o in sc.objects:
        o.hide_render = True
    bob = _bake_mesh(obs)
    dob = _bake_mesh(obs, cutout=True)
    gme = bpy.data.meshes.new("_c22_ground")
    r = float(max(size)) * 6 + 2
    c = (lo + hi) / 2
    gme.from_pydata([(c[0] - r, c[1] - r, gz), (c[0] + r, c[1] - r, gz), (c[0] + r, c[1] + r, gz),
                     (c[0] - r, c[1] + r, gz)], [], [(0, 1, 2, 3)])
    gob = bpy.data.objects.new("_c22_ground", gme)
    sc.collection.objects.link(gob)
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    img = bpy.data.images.new("_c22_mask", px, px, alpha=True, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"

    def occl(nt):
        big = nt.nodes.new("ShaderNodeAmbientOcclusion")
        big.samples = 16
        big.inputs["Distance"].default_value = ao_dist
        small = nt.nodes.new("ShaderNodeAmbientOcclusion")
        small.samples = 16
        small.inputs["Distance"].default_value = cavity_dist
        cc = nt.nodes.new("ShaderNodeCombineColor")
        nt.links.new(big.outputs["AO"], cc.inputs[0])
        nt.links.new(small.outputs["AO"], cc.inputs[2])
        return cc.outputs[0]

    def geo(sock):
        def f(nt):
            return nt.nodes.new("ShaderNodeNewGeometry").outputs[sock]
        return f

    try:
        img.pixels.foreach_set(np.zeros(px * px * 4, np.float32))
        def both(fn, margin, smp):   # solid parts with the panels hidden, then the panels in front of the solids
            if dob:
                dob.hide_render = True
            r = _bake(bob, img, fn, margin, smp)
            if dob:
                dob.hide_render = False
                r = _bake(dob, img, fn, margin, smp)
            return r
        pos = both(geo("Position"), 0, 1)
        cov = pos[..., 3] > 0.5
        img.pixels.foreach_set(np.zeros(px * px * 4, np.float32))
        nrm = both(geo("True Normal"), 0, 1)
        img.pixels.foreach_set(np.zeros(px * px * 4, np.float32))
        snrm = both(geo("Normal"), 0, 1)   # smooth / custom shading normal: facets of a round body are not edges
        img.pixels.foreach_set(np.zeros(px * px * 4, np.float32))
        occ = both(occl, 8, samples)
    finally:
        bpy.data.images.remove(img)
        for o in (bob, dob):
            if o:
                bme = o.data
                bpy.data.objects.remove(o)
                bpy.data.meshes.remove(bme)
        bpy.data.objects.remove(gob)
        bpy.data.meshes.remove(gme)
        sc.render.engine = old_engine
        for o in sc.objects:
            if o.name in hidden:
                o.hide_render = hidden[o.name]
    P = pos[cov, :3].astype(np.float64)
    N = nrm[cov, :3].astype(np.float64)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    ao = np.clip(occ[..., 0], 0, 1)
    cav = np.clip((1.0 - occ[..., 2]) * 2.0, 0, 1)
    edge = np.zeros((px, px), np.float32)
    # G = max(world-radius convexity (broad chipped rims, any face size), hard-edge distance band (crisp core))
    SN = snrm[cov, :3].astype(np.float64)
    SN /= np.maximum(np.linalg.norm(SN, axis=1, keepdims=True), 1e-9)
    edge[cov] = np.maximum(_convexity(P, SN, edge_width_m, edge_falloff), _edge_mask(P, N, edges, edge_width))
    # streak sources = features: crevices / bolts / cap seams always (cavity), edges only at sparse drip points
    # (hashed 5 cm cells), so streaks start under things instead of a curtain under every edge (vertical grain)
    cell = np.floor(P / 0.05)
    hsh = np.modf(np.abs(np.sin(cell @ np.array([12.9898, 78.233, 37.719])) * 43758.5453))[0]
    drip = np.clip((hsh - 0.6) / 0.15, 0.0, 1.0)
    src = np.maximum(edge[cov] * (N[:, 2] > -0.2) * drip, cav[cov] * (N[:, 2] > -0.2) * np.where(N[:, 2] > 0.3, 1.0, 0.8))
    vox = float(max(0.01, max(size) / 160.0))
    strk = np.zeros((px, px), np.float32)
    strk[cov] = _streaks(P, N, src, streak_len, vox)
    edge = _dilate(edge, cov)
    strk = _dilate(strk, cov)
    pix = np.stack([ao, edge, cav, strk], -1).astype(np.float32)
    wk_parts = _encode_wear_k(obs)
    texel = math.sqrt(area / max(cov.sum(), 1)) * 1000.0
    return {"pixels": pix, "px": px, "texel_mm": round(texel, 1), "coverage": round(float(cov.mean()), 3),
            "ao_dist": round(ao_dist, 3), "streak_len": round(streak_len, 3), "edge_width": edge_width,
            "edge_width_m": edge_width_m, "edge_falloff": edge_falloff, "wear_k_parts": wk_parts,
            "hard_edges": int(len(edges[0])), "ground_z": round(gz, 3), "seconds": round(time.time() - t0, 1)}


MASK_IMPORT = """[remap]

importer="texture"
type="CompressedTexture2D"

[params]

compress/mode=2
compress/high_quality=true
compress/lossy_quality=0.7
compress/hdr_compression=1
compress/normal_map=2
compress/channel_pack=1
mipmaps/generate=true
mipmaps/limit=-1
roughness/mode=0
process/fix_alpha_border=false
process/premult_alpha=false
process/normal_map_invert_y=false
process/hdr_as_srgb=false
process/size_limit=0
detect_3d/compress_to=0
"""


def save_masks(stem: str, pending: dict) -> None:
    """<stem>.png (RGBA8 linear data, BC7 in Godot: fix_alpha_border OFF or the streak alpha would smear RGB),
    <stem>.json (shader params + bake stats, read by the Godot import hook and the Blender preview)."""
    pix = pending["pixels"]
    h, w = pix.shape[:2]
    img = bpy.data.images.new("_c22_save", w, h, alpha=True)
    img.colorspace_settings.name = "Non-Color"
    img.alpha_mode = "STRAIGHT"
    img.pixels.foreach_set(np.clip(pix, 0, 1).astype(np.float32).ravel())
    img.filepath_raw = stem + ".png"
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)
    with open(stem + ".json", "w", newline="\n") as f:
        json.dump({"contract": "C22", "params": pending["params"], "bake": pending["bake"]}, f, indent=1)
    imp = stem + ".png.import"
    if not os.path.exists(imp) or "fix_alpha_border=false" not in open(imp).read():
        with open(imp, "w", newline="\n") as f:
            f.write(MASK_IMPORT)
