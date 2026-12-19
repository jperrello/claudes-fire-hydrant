"""Mesh-building kit for the C6 props (pure bmesh, no bpy.ops except export).

Blender space: meters, +Z up, prop front faces -Y (= Godot +Z after glTF export).
A Kit accumulates primitives for one mesh object. Each primitive is built in a temp bmesh,
gets material slots + a vertex colour, then is appended into the kit.
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

_ASSETGEN = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
if _ASSETGEN not in sys.path:
    sys.path.insert(0, _ASSETGEN)
from matlib import bl  # noqa: E402  (C12 material library, Blender side)


def surf(variant):
    """Material name of a library tiling surface (big faces): k.box(..., surf("concrete"))."""
    return bl.surface(variant)

# ----------------------------------------------------------------------------- materials
# name: (srgb hex, roughness, metallic, emission hex or None, emission strength)
MATS = {
    # vehicles
    "olive_paint": ("#4A5232", 0.75, 0.15, None, 0),
    "olive_dark": ("#2E3320", 0.8, 0.1, None, 0),
    "canvas": ("#5B5A3C", 0.95, 0.0, None, 0),
    "tire_rubber": ("#1A1A1A", 0.95, 0.0, None, 0),
    "metal_dark": ("#2B2B2B", 0.6, 0.6, None, 0),
    "chrome_dull": ("#8C8A84", 0.45, 0.8, None, 0),
    "glass": ("#10161C", 0.25, 0.0, None, 0),
    "glass_broken": ("#5E6A70", 0.35, 0.0, None, 0),
    "interior": ("#141210", 0.95, 0.0, None, 0),
    "headlight": ("#D8D6C8", 0.2, 0.0, None, 0),
    "tail_light": ("#6A0A08", 0.3, 0.0, "#5A0806", 0.6),
    "flasher": ("#FF8A1C", 0.3, 0.0, "#FF7A10", 6.0),
    "wagon_paint": ("#A88B5E", 0.85, 0.05, None, 0),
    "wood_panel": ("#5C3A1E", 0.8, 0.0, None, 0),
    "rust": ("#6B3418", 0.95, 0.1, None, 0),
    "rust_dark": ("#3E2010", 0.95, 0.1, None, 0),
    "sedan_paint": ("#3A3E43", 0.4, 0.4, None, 0),
    "star_white": ("#C9C6B4", 0.8, 0.0, None, 0),
    # roadside
    "stripe_red": ("#B8140E", 0.6, 0.0, None, 0),
    "stripe_white": ("#E6E6E0", 0.5, 0.0, None, 0),
    "barricade_frame": ("#C8C4B8", 0.6, 0.3, None, 0),
    "sign_white": ("#ECECE6", 0.5, 0.0, None, 0),
    "sign_yellow": ("#F2C21A", 0.45, 0.0, None, 0),
    "sign_black": ("#0C0C0C", 0.6, 0.0, None, 0),
    "cone_orange": ("#F2560E", 0.55, 0.0, None, 0),
    "cone_base": ("#202020", 0.9, 0.0, None, 0),
    "reflective_white": ("#F4F4F0", 0.3, 0.0, None, 0),
    "steel_galv": ("#8E9396", 0.45, 0.7, None, 0),
    "steel_post": ("#5D6164", 0.6, 0.6, None, 0),
    "wood_pole": ("#4A3626", 0.9, 0.0, None, 0),
    "insulator": ("#7C9A8E", 0.2, 0.0, None, 0),
    "lamp_metal": ("#4C5052", 0.5, 0.6, None, 0),
    "lamp_glow": ("#FFD08A", 0.3, 0.0, "#FFB860", 12.0),
    "concrete": ("#9A978E", 0.9, 0.0, None, 0),
    "asphalt": ("#2A2A2C", 0.95, 0.0, None, 0),
    "wood_plank": ("#6E5236", 0.9, 0.0, None, 0),
    # nature
    "bark": ("#3D2C20", 0.95, 0.0, None, 0),
    "bark_dead": ("#5A5148", 0.95, 0.0, None, 0),
    "pine_needles": ("#1F3A24", 0.9, 0.0, None, 0),
    "leaves_autumn": ("#B8601C", 0.85, 0.0, None, 0),
    "rock": ("#7E7C78", 0.9, 0.0, None, 0),
    # ---- M-4L (C6') additions
    "police_black": ("#141619", 0.35, 0.35, None, 0),
    "police_white": ("#E6E6E2", 0.4, 0.1, None, 0),
    "lightbar_red": ("#FF2216", 0.3, 0.0, "#FF140A", 6.0),
    "lightbar_blue": ("#2048FF", 0.3, 0.0, "#1838FF", 6.0),
    "pickup_paint": ("#6F8C84", 0.9, 0.05, None, 0),
    "hazard_yellow": ("#E9B416", 0.5, 0.0, None, 0),
    "sandbag": ("#8C7A57", 0.97, 0.0, None, 0),
    "razor_wire": ("#B2B6B8", 0.3, 0.85, None, 0),
    "barbed_wire": ("#6C6258", 0.65, 0.55, None, 0),
    "tent_canvas": ("#575B37", 0.95, 0.0, None, 0),
    "tent_inner": ("#9A8556", 0.9, 0.0, "#FFA850", 0.45),
    "crate_olive": ("#4C5330", 0.8, 0.05, None, 0),
    "crate_stencil": ("#D9C266", 0.7, 0.0, None, 0),
    "flare_red": ("#B8180E", 0.5, 0.0, None, 0),
    "flare_glow": ("#FF5030", 0.3, 0.0, "#FF2410", 16.0),
    "crystal": ("#24085A", 0.12, 0.0, "#4A10C8", 0.6),     # dark saturated violet body, faint glow
    "crystal_core": ("#9A5CFF", 0.1, 0.0, "#8A3CFF", 2.6),  # bright tips (facets stay readable under bloom)
    "drum_paint": ("#36424C", 0.75, 0.3, None, 0),
    "suitcase_brown": ("#6E4527", 0.8, 0.0, None, 0),
    "suitcase_teal": ("#3B6864", 0.75, 0.0, None, 0),
    "leather_dark": ("#2A1C12", 0.8, 0.0, None, 0),
    "bin_green": ("#2E5A36", 0.6, 0.3, None, 0),
    "pump_red": ("#AE1E16", 0.45, 0.2, None, 0),
    "pump_white": ("#E2DED2", 0.5, 0.1, None, 0),
    "pump_globe": ("#F4ECD8", 0.3, 0.0, "#FFE6B8", 2.0),
    # ---- M-CR (C6'') additions
    "rock_basalt": ("#5E5668", 0.88, 0.0, None, 0),   # x vertex colour 0.45..1.0 -> dark purple-grey basalt
    "railing_yellow": ("#E8B514", 0.5, 0.25, None, 0),
    "chainlink": ("#9AA0A4", 0.4, 0.8, None, 0),
    "chainlink_mesh": ("#9AA0A4", 0.5, 0.6, None, 0),  # alpha 0.35 (blended fabric panel)
    "steel_yellow": ("#D9A514", 0.55, 0.3, None, 0),
    "trailer_grey": ("#55595C", 0.65, 0.5, None, 0),
    "cable_black": ("#151515", 0.7, 0.0, None, 0),
    "spool_wood": ("#7A5A38", 0.9, 0.0, None, 0),
    "pallet_wood": ("#9C7C52", 0.9, 0.0, None, 0),
    "wrap_film": ("#B8BCC0", 0.3, 0.0, None, 0),
    "brick_red": ("#7A3A2A", 0.9, 0.0, None, 0),
    "rebar": ("#5A3A26", 0.7, 0.5, None, 0),
    # ---- M-V2 (props lane, C12): flat colours fold into kit_atlas at export; only `plexi` stays (transparent)
    "fence_white": ("#D8D4C6", 0.85, 0.0, None, 0),
    "mailbox_grey": ("#7E8286", 0.5, 0.6, None, 0),
    "flag_red": ("#B01E14", 0.6, 0.1, None, 0),
    "hydrant_red": ("#A8241A", 0.6, 0.1, None, 0),
    "hydrant_cap": ("#C8B23A", 0.55, 0.2, None, 0),
    "signal_body": ("#3A4A2E", 0.6, 0.3, None, 0),
    "shelter_green": ("#2E4A3C", 0.55, 0.5, None, 0),
    "plexi": ("#8A9CA4", 0.15, 0.0, None, 0),
    "news_blue": ("#22406E", 0.5, 0.4, None, 0),
    "cart_steel": ("#A4A8AA", 0.35, 0.85, None, 0),
    "cart_red": ("#A8201A", 0.5, 0.1, None, 0),
    "bench_iron": ("#24282A", 0.6, 0.6, None, 0),
    "school_yellow": ("#E3A010", 0.55, 0.1, None, 0),
    "hatch_paint": ("#6A1E22", 0.45, 0.35, None, 0),
    "minivan_paint": ("#8E8A7E", 0.45, 0.4, None, 0),
    "tow_paint": ("#D8D6CE", 0.5, 0.2, None, 0),
    "tow_red": ("#8E1A14", 0.5, 0.2, None, 0),
    "tractor_paint": ("#5A1E18", 0.5, 0.3, None, 0),
    "tank_white": ("#CFCDC4", 0.5, 0.5, None, 0),
}
ALPHA = {"chainlink_mesh": 0.35, "plexi": 0.3}

# ---- C20 (M-SE, street lane): every visible face on a library surface. Legacy flat-colour name -> (surface
# variant, sRGB tint). Opt in per kit with Kit(name, c20=True): add() swaps the name for surf_<variant> and multiplies
# the tint into the vertex colour (colour = tint over a light scan; dark scans like rubber / rust / wood get a light
# tint). Kits without c20 build exactly as before. Other lanes: opt in and add your names (REQUESTS: street).
C20 = {
    # painted steel / painted parts -> paint_worn in the part colour
    "olive_paint": ("paint_worn", "#4A5232"), "olive_dark": ("paint_worn", "#2E3320"),
    "barricade_frame": ("paint_worn", "#D2CEC2"), "lamp_metal": ("paint_worn", "#5E6264"),
    "drum_paint": ("paint_worn", "#4A5866"), "bin_green": ("paint_worn", "#3A6A44"),
    "pump_red": ("paint_worn", "#B42418"), "pump_white": ("paint_worn", "#E6E2D6"),
    "hazard_yellow": ("paint_worn", "#E9B416"), "steel_yellow": ("paint_worn", "#D9A514"),
    "railing_yellow": ("paint_worn", "#E8B514"), "trailer_grey": ("paint_worn", "#62666A"),
    "fence_white": ("paint_worn", "#E4E0D4"), "mailbox_grey": ("paint_worn", "#8E9296"),
    "flag_red": ("paint_worn", "#C02418"), "hydrant_red": ("paint_worn", "#B42A1E"),
    "hydrant_cap": ("paint_worn", "#D2BA3E"), "signal_body": ("paint_worn", "#4A5A3A"),
    "shelter_green": ("paint_worn", "#3A5A4A"), "news_blue": ("paint_worn", "#2A4C80"),
    "bench_iron": ("paint_worn", "#3A3E40"), "police_white": ("paint_worn", "#E6E6E2"),
    "pb_olive": ("paint_worn", "#4C5330"), "pb_olive_dark": ("paint_worn", "#2E3320"),
    "pb_yellow": ("paint_worn", "#D9A514"), "pb_red": ("paint_worn", "#B0241C"), "pb_white": ("paint_worn", "#DEDCD2"),
    "pb_paint_blue": ("paint_worn", "#466A8A"), "pb_paint_red": ("paint_worn", "#A8322A"),
    # bare steel
    "steel_galv": ("steel", "#C4C8CA"), "chrome_dull": ("steel", "#D0CEC8"), "cart_steel": ("steel", "#D4D6D8"),
    "chainlink": ("steel", "#C0C4C8"), "pb_galv": ("steel", "#C4C8CA"),
    "metal_dark": ("steel_dirty", "#5A5C5E"), "steel_post": ("steel_dirty", "#9A9EA0"),
    "pb_steel": ("steel_dirty", "#A0A4A6"), "pb_steel_dark": ("steel_dirty", "#5A5C5E"),
    "rebar": ("rust_metal", "#C8B0A0"),
    # rust
    "rust": ("rust_metal", "#FFFFFF"), "rust_dark": ("rust_metal", "#8A8078"), "pb_rust": ("rust_metal", "#E8DCD0"),
    # rubber (near-black scan: light tints)
    "tire_rubber": ("rubber", "#E0E0E0"), "cone_base": ("rubber", "#D0D0D0"), "pb_rubber": ("rubber", "#E0E0E0"),
    "cable_black": ("rubber", "#C8C8C8"),
    # plastic
    "cone_orange": ("plastic", "#F06414"), "reflective_white": ("plastic", "#F4F4F0"),
    "cart_red": ("plastic", "#B8281E"), "insulator": ("plastic", "#7C9A8E"), "pb_insulator": ("plastic", "#7C9A8E"),
    "suitcase_brown": ("plastic_worn", "#7A5030"), "suitcase_teal": ("plastic_worn", "#447870"),
    "pb_plastic_red": ("plastic_worn", "#B8301E"), "pb_plastic_yellow": ("plastic_worn", "#E0B030"),
    "pb_plastic_blue": ("plastic_worn", "#3066A8"), "pb_plastic_white": ("plastic_worn", "#E2E0D6"),
    "pb_hose": ("plastic", "#3A8040"), "pb_mat_black": ("plastic", "#3A3A3A"),
    "glass": ("plastic", "#1E262C"), "pb_glass": ("plastic", "#1E262C"), "interior": ("rubber", "#909090"),
    "headlight": ("plastic", "#D8D6C8"),
    # leather / fabric
    "leather_dark": ("leather", "#6A5040"),
    "pb_cloth_blue": ("fabric", "#3A4E70"), "pb_cloth_red": ("fabric", "#8A2C26"),
    "pb_paper": ("cloth", "#D8D4C4"),
    # wood (dark scan: light tints)
    "wood_plank": ("wood_weathered", "#FFFFFF"), "wood_pole": ("wood_weathered", "#D8C8B0"),
    "pallet_wood": ("timber", "#FFFFFF"), "spool_wood": ("timber", "#E8D8C0"), "wood_panel": ("timber", "#B08060"),
    "pb_wood": ("timber", "#E8E0D8"), "pb_wood_dark": ("wood_weathered", "#8A7E70"),
    "pb_char": ("wood_weathered", "#4A4440"), "pb_twig": ("wood_weathered", "#B0A090"),
    "pb_bark": ("wood_weathered", "#9A8470"), "pb_bark_dead": ("wood_weathered", "#C0B4A4"),
    # mineral
    "concrete": ("concrete", "#E0DCD4"), "pb_concrete": ("concrete", "#D8D4CC"), "asphalt": ("asphalt", "#909094"),
    "brick_red": ("brick", "#FFFFFF"), "pb_brick": ("brick", "#FFFFFF"),
    "pb_ash": ("dirt", "#B4B0AC"), "pb_terracotta": ("concrete", "#D07850"),
}
C20_FX = {"plexi", "lamp_glow", "pump_globe", "flasher", "tail_light", "lightbar_red", "lightbar_blue",
          "flare_glow", "tent_inner", "crystal", "crystal_core", "chainlink_mesh", "wrap_film"}


def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_lin(h):
    h = h.lstrip("#")
    return tuple(srgb_to_linear(int(h[i:i + 2], 16) / 255.0) for i in (0, 2, 4))


def get_material(name):
    m = bpy.data.materials.get(name)
    if m:
        return m
    if name not in MATS and bl.is_library(name):
        return bl.material(name)
    hx, rough, metal, ehx, estr = MATS[name]
    rgb = hex_lin(hx)
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1.0)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if ehx:
        bsdf.inputs["Emission Color"].default_value = (*hex_lin(ehx), 1.0)
        bsdf.inputs["Emission Strength"].default_value = estr
    if name in ALPHA:
        bsdf.inputs["Alpha"].default_value = ALPHA[name]
        m.surface_render_method = "BLENDED"
    return m


# ----------------------------------------------------------------------------- helpers
def V(*a):
    return Vector(a[0]) if len(a) == 1 else Vector(a)


def rot(x=0.0, y=0.0, z=0.0):
    """4x4 rotation from XYZ euler degrees."""
    from mathutils import Euler
    return Euler((math.radians(x), math.radians(y), math.radians(z)), "XYZ").to_matrix().to_4x4()


def T(x=0.0, y=0.0, z=0.0):
    return Matrix.Translation((x, y, z))


def S(x, y=None, z=None):
    y = x if y is None else y
    z = x if z is None else z
    return Matrix.Diagonal((x, y, z, 1.0))


def frame(p0, p1):
    """4x4 whose local +Z runs from p0 toward p1, origin at p0."""
    p0, p1 = Vector(p0), Vector(p1)
    d = (p1 - p0).normalized()
    q = d.to_track_quat("Z", "Y" if abs(d.y) < 0.9 else "X")
    return Matrix.Translation(p0) @ q.to_matrix().to_4x4()


class Kit:
    def __init__(self, name, c20=False):
        self.name = name
        self.c20 = c20  # C20: resolve legacy flat-colour names to library surfaces (see C20 above)
        self.bm = bmesh.new()
        self.col = self.bm.loops.layers.float_color.new("Color")
        self.slots = []
        self.xf = None  # optional frame applied to everything added (see `placed`)

    def placed(self, m):
        """Context manager: everything added inside is additionally transformed by matrix m (sub-assemblies, e.g.
        a jack-knifed tractor):  with k.placed(T(...) @ rot(z=50)): build_tractor(k)"""
        kit = self

        class _Ctx:
            def __enter__(self_):
                self_.prev = kit.xf
                kit.xf = m if kit.xf is None else kit.xf @ m
                return kit

            def __exit__(self_, *a):
                kit.xf = self_.prev
        return _Ctx()

    def tint(self, mat, color):
        """Multiply the vertex colour of every face using `mat` (e.g. paint a tiling surface on part of a loft)."""
        if mat not in self.slots:
            return
        i = self.slots.index(mat)
        c = Vector((*color, 1.0))
        for f in self.bm.faces:
            if f.material_index == i:
                for lp in f.loops:
                    lp[self.col] = Vector(lp[self.col]) * c

    def slot(self, mat):
        if mat not in self.slots:
            self.slots.append(mat)
        return self.slots.index(mat)

    # -- core -----------------------------------------------------------------
    def add(self, tmp, mat, xf=None, color=(1, 1, 1), smooth=False, recalc=True, face_mats=None, vcol=None,
            outward=None):
        """Append temp bmesh. face_mats: optional list (per face) of material names overriding mat.
        outward: a point inside the shape; faces are flipped to point away from it (library materials cull
        back faces, so shells with degenerate rings that confuse recalc_face_normals need this)."""
        if xf is not None:
            bmesh.ops.transform(tmp, matrix=xf, verts=tmp.verts)
        if self.xf is not None:
            bmesh.ops.transform(tmp, matrix=self.xf, verts=tmp.verts)
            if outward is not None:
                outward = self.xf @ Vector(outward)
        if recalc and tmp.faces:
            bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
        if outward is not None:
            o = Vector(outward)
            for f in tmp.faces:
                f.normal_update()
                if f.normal.dot(f.calc_center_median() - o) < 0:
                    f.normal_flip()
        vmap = {}
        for v in tmp.verts:
            vmap[v] = self.bm.verts.new(v.co)
        col = Vector((*color, 1.0)) if len(color) == 3 else Vector(color)
        res = {}

        def resolve(name):  # -> (slot index, linear tint or None); "region:<r>" keeps the face's own UVs
            if name not in res:
                if name.startswith("region:"):
                    res[name] = (self.slot(bl.region_material(name[7:])), None)
                elif self.c20 and name in C20:
                    v, t = C20[name]
                    res[name] = (self.slot(bl.surface(v)), Vector((*hex_lin(t), 1.0)))
                else:
                    res[name] = (self.slot(name), None)
            return res[name]
        resolve(mat)  # slot order as before (the primitive's own material first)
        tuv = tmp.loops.layers.uv.get("UVMap")
        kuv = (self.bm.loops.layers.uv.get("UVMap") or self.bm.loops.layers.uv.new("UVMap")) if tuv else None
        for i, f in enumerate(tmp.faces):
            try:
                nf = self.bm.faces.new([vmap[v] for v in f.verts])
            except ValueError:
                continue
            idx, tint = resolve(face_mats[i] if face_mats and face_mats[i] else mat)
            nf.material_index = idx
            nf.smooth = smooth or f.smooth
            for lp, tl in zip(nf.loops, f.loops):
                c = col if vcol is None else Vector((*vcol(lp.vert.co), 1.0))
                lp[self.col] = c if tint is None else Vector([a * b for a, b in zip(c, tint)])
                if tuv:
                    lp[kuv].uv = tl[tuv].uv
        tmp.free()

    def fit(self, height=None, max_xy=None):
        """Uniformly scale about the origin so max z == height (or max xy extent == max_xy)."""
        lo = Vector((min(v.co[i] for v in self.bm.verts) for i in range(3)))
        hi = Vector((max(v.co[i] for v in self.bm.verts) for i in range(3)))
        k = height / hi.z if height else max_xy / max(hi.x - lo.x, hi.y - lo.y)
        for v in self.bm.verts:
            v.co *= k
            if v.co.z < 0:  # tube/flare rings dipping just below the ground
                v.co.z = 0.0
        return k

    def tris(self):
        return sum(len(f.verts) - 2 for f in self.bm.faces)

    # -- primitives -----------------------------------------------------------
    def box(self, center, size, mat, bevel=0.0, xf=None, color=(1, 1, 1), taper=None):
        """Axis box at center with size (sx, sy, sz); optional bevel; taper=(tx, ty) scales the top face."""
        b = bmesh.new()
        bmesh.ops.create_cube(b, size=1.0)
        for v in b.verts:
            if taper and v.co.z > 0:
                v.co.x *= taper[0]
                v.co.y *= taper[1]
            v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
        if bevel > 0:
            bmesh.ops.bevel(b, geom=list(b.edges), offset=bevel, segments=1, affect="EDGES",
                            profile=0.5, clamp_overlap=True)
        m = Matrix.Translation(center)
        if xf is not None:
            m = xf @ m
        self.add(b, mat, m, color)

    def boxp(self, lo, hi, mat, **kw):
        lo, hi = Vector(lo), Vector(hi)
        self.box((lo + hi) / 2, hi - lo, mat, **kw)

    def lathe(self, profile, segs, mat, xf=None, color=(1, 1, 1), smooth=True, cap_lo=False, cap_hi=False,
              phase=0.0, face_mats=None, jitter=None, wrap_repeat=1):
        """Revolve profile [(r, z), ...] around local Z. face_mats: per-profile-segment material names; an entry
        "region:<name>" wraps that atlas region around the band (wrap_repeat times round; v = up the band)."""
        b = bmesh.new()
        rings = []
        for k, (r, z) in enumerate(profile):
            if r < 1e-6:
                rings.append([b.verts.new((0, 0, z))] * segs)
                continue
            ring = []
            for s in range(segs):
                a = 2 * math.pi * s / segs + phase
                rr = r * (jitter(k, s) if jitter else 1.0)
                ring.append(b.verts.new((rr * math.cos(a), rr * math.sin(a), z)))
            rings.append(ring)
        fm = []
        wrap = any(m and m.startswith("region:") for m in (face_mats or []))
        uvl = b.loops.layers.uv.new("UVMap") if wrap else None
        for k in range(len(rings) - 1):
            for s in range(segs):
                q = [rings[k][s], rings[k][(s + 1) % segs], rings[k + 1][(s + 1) % segs], rings[k + 1][s]]
                f = b.faces.new(_dedupe(q))
                f.smooth = smooth
                fm.append(face_mats[k] if face_mats else None)
                if wrap and fm[-1] and fm[-1].startswith("region:"):
                    # C20: the profile band shows the region wrapped around (u = angle x wrap_repeat, v = up)
                    u0, v0, u1, v1 = bl.region_uv_rect(fm[-1][7:])
                    ua, ub = s * wrap_repeat / segs, (s + 1) * wrap_repeat / segs
                    base = math.floor(ua + 1e-9)
                    ta, tb = ua - base, min(1.0, ub - base)
                    for lp in f.loops:
                        top = lp.vert in (rings[k + 1][s], rings[k + 1][(s + 1) % segs]) and \
                            lp.vert not in (rings[k][s], rings[k][(s + 1) % segs])
                        right = lp.vert in (rings[k][(s + 1) % segs], rings[k + 1][(s + 1) % segs])
                        t = tb if right else ta
                        lp[uvl].uv = (u0 + (u1 - u0) * t, v1 if top else v0)
        if cap_lo and profile[0][0] > 1e-6:
            b.faces.new(rings[0])
            fm.append(None)
        if cap_hi and profile[-1][0] > 1e-6:
            b.faces.new(rings[-1])
            fm.append(None)
        bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-6)
        self.add(b, mat, xf, color, face_mats=fm if face_mats else None)

    def cyl(self, p0, p1, r0, r1=None, segs=8, mat="metal_dark", caps=True, smooth=True, color=(1, 1, 1),
            phase=None):
        r1 = r0 if r1 is None else r1
        L = (Vector(p1) - Vector(p0)).length
        self.lathe([(r0, 0.0), (r1, L)], segs, mat, frame(p0, p1), color, smooth, caps, caps,
                   phase=math.pi / segs if phase is None else phase)

    def tube(self, pts, radii, sides, mat, color=(1, 1, 1), cap_end=True, smooth=True):
        """Polyline tube with per-point radii and parallel-transport frames."""
        pts = [Vector(p) for p in pts]
        if not hasattr(radii, "__len__"):
            radii = [radii] * len(pts)
        b = bmesh.new()
        rings = []
        d0 = (pts[1] - pts[0]).normalized()
        ref = Vector((0, 0, 1)) if abs(d0.z) < 0.9 else Vector((1, 0, 0))
        n = d0.cross(ref).normalized()
        for i, p in enumerate(pts):
            if i == 0:
                d = d0
            elif i == len(pts) - 1:
                d = (pts[i] - pts[i - 1]).normalized()
            else:
                d = ((pts[i] - pts[i - 1]).normalized() + (pts[i + 1] - pts[i]).normalized()).normalized()
            n = (n - d * n.dot(d)).normalized()
            bn = d.cross(n)
            ring = []
            for s in range(sides):
                a = 2 * math.pi * s / sides
                ring.append(b.verts.new(p + (n * math.cos(a) + bn * math.sin(a)) * radii[i]))
            rings.append(ring)
        for k in range(len(rings) - 1):
            for s in range(sides):
                f = b.faces.new([rings[k][s], rings[k][(s + 1) % sides], rings[k + 1][(s + 1) % sides],
                                 rings[k + 1][s]])
                f.smooth = smooth
        if cap_end and radii[-1] > 0.004:
            b.faces.new(rings[-1])
        b.faces.new(list(reversed(rings[0])))
        self.add(b, mat, None, color)

    def prism(self, poly, depth, mat, xf=None, color=(1, 1, 1), y0=None, side_mat=None):
        """2D polygon in local XZ (x right, z up), extruded along +Y from y0 (default -depth/2)."""
        y0 = -depth / 2 if y0 is None else y0
        b = bmesh.new()
        front = [b.verts.new((x, y0, z)) for x, z in poly]
        back = [b.verts.new((x, y0 + depth, z)) for x, z in poly]
        fm = []
        b.faces.new(front); fm.append(None)
        b.faces.new(list(reversed(back))); fm.append(None)
        n = len(poly)
        for i in range(n):
            j = (i + 1) % n
            b.faces.new([front[j], front[i], back[i], back[j]]); fm.append(side_mat)
        self.add(b, mat, xf, color, face_mats=fm if side_mat else None)

    def loft(self, sections, mat, mat_fn=None, cap_start=True, cap_end=True, color=(1, 1, 1), smooth=False,
             xf=None, outward=None):
        """Loft closed rings (each a list of points, same count). mat_fn(i, j) -> material name or None."""
        b = bmesh.new()
        rings = [[b.verts.new(Vector(p)) for p in sec] for sec in sections]
        n = len(sections[0])
        fm = []
        for i in range(len(rings) - 1):
            for j in range(n):
                k = (j + 1) % n
                q = _dedupe([rings[i][j], rings[i][k], rings[i + 1][k], rings[i + 1][j]])
                if len(q) < 3:
                    continue
                f = b.faces.new(q)
                f.smooth = smooth
                fm.append(mat_fn(i, j) if mat_fn else None)
        if cap_start:
            b.faces.new(rings[0]); fm.append(mat_fn(-1, 0) if mat_fn else None)
        if cap_end:
            b.faces.new(rings[-1]); fm.append(mat_fn(len(rings), 0) if mat_fn else None)
        self.add(b, mat, xf, color, face_mats=fm, outward=outward)

    def hull(self, pts, mat, xf=None, color=(1, 1, 1), smooth=False):
        b = bmesh.new()
        for p in pts:
            b.verts.new(Vector(p))
        res = bmesh.ops.convex_hull(b, input=b.verts)
        bmesh.ops.delete(b, geom=list({v for v in res["geom_unused"] + res["geom_interior"]
                                       if isinstance(v, bmesh.types.BMVert) and v.is_valid}), context="VERTS")
        for f in b.faces:
            f.smooth = smooth
        self.add(b, mat, xf, color)

    def ico(self, center, radius, mat, subdiv=1, xf=None, color=(1, 1, 1), jitter=0.0, rng=None, scale=(1, 1, 1)):
        b = bmesh.new()
        bmesh.ops.create_icosphere(b, subdivisions=subdiv, radius=1.0)
        rng = rng or random.Random(1)
        for v in b.verts:
            k = 1.0 + rng.uniform(-jitter, jitter)
            v.co = Vector((v.co.x * scale[0], v.co.y * scale[1], v.co.z * scale[2])) * radius * k
        for f in b.faces:
            f.smooth = True
        m = Matrix.Translation(center)
        if xf is not None:
            m = xf @ m
        self.add(b, mat, m, color)

    def text(self, body, size, mat, xf, color=(1, 1, 1), spacing=1.0, line_dist=1.0, bold_offset=0.0):
        """Flat text mesh, centered at origin in XY facing +Z, then transformed by xf."""
        cu = bpy.data.curves.new("txt", "FONT")
        cu.body = body
        cu.size = size
        cu.align_x = "CENTER"
        cu.align_y = "CENTER"
        cu.resolution_u = 2
        cu.space_character = spacing
        cu.space_line = line_dist
        cu.offset = bold_offset
        ob = bpy.data.objects.new("txt", cu)
        bpy.context.scene.collection.objects.link(ob)
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        b = bmesh.new()
        b.from_mesh(me)
        bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5)
        bmesh.ops.dissolve_limit(b, angle_limit=math.radians(1), verts=b.verts, edges=b.edges)
        bmesh.ops.triangulate(b, faces=b.faces)
        for f in b.faces:  # make all face +Z
            if f.normal.z < 0:
                f.normal_flip()
        bpy.data.objects.remove(ob)
        bpy.data.curves.remove(cu)
        bpy.data.meshes.remove(me)
        self.add(b, mat, xf, color, recalc=False)

    # -- C12 atlas detail -------------------------------------------------------
    def panel(self, region, center, size, xf=None, **kw):
        """Flat quad showing atlas `region` (lettering, stripes, plates). Local XZ plane facing -Y; see bl.panel."""
        if self.xf is not None:
            xf = self.xf @ (xf if xf is not None else Matrix.Identity(4))
        if not kw.pop("both_sides", False):
            return bl.panel(self, region, center, size, xf=xf, **kw)
        # double-sided: the back is its own quad 1.5 mm behind, turned 180 deg (reads correctly from behind).
        # bl.panel(both_sides=True) shares the vertex positions, so Kit.to_object's remove_doubles welds the two
        # faces together and drops one.
        base = xf if xf is not None else Matrix.Identity(4)
        front = bl.panel(self, region, center, size, xf=base, **kw)
        back = bl.panel(self, region, (0, 0, 0), size,
                        xf=base @ Matrix.Translation((center[0], center[1] + 0.0015, center[2])) @ rot(z=180), **kw)
        return front + back

    def _rect_uv(self, region, inset=1.0):
        x, y, w, h = bl.region(region)["rect"]
        u0, v1 = bl._uv_px(x + inset, y + inset)
        u1, v0 = bl._uv_px(x + w - inset, y + h - inset)
        return u0, v0, u1, v1

    def quad2(self, region, pts, gap=0.0015, **kw):
        """Double-sided quad: front as `quad`, back offset `gap` m behind (see panel(both_sides))."""
        p = [Vector(v) for v in pts]
        n = (p[1] - p[0]).cross(p[3] - p[0]).normalized()
        f = self.quad(region, pts, **kw)
        b = self.quad(region, [p[1] - n * gap, p[0] - n * gap, p[3] - n * gap, p[2] - n * gap], **kw)
        return [f, b]

    def quad(self, region, pts, color=(1, 1, 1), flip_u=False, inset=1.0):
        """Arbitrary quad (p0 lower-left, p1 lower-right, p2 upper-right, p3 upper-left as seen from the front)
        showing atlas `region`. The front is the side the points wind counter-clockwise around."""
        u0, v0, u1, v1 = self._rect_uv(region, inset)
        if flip_u:
            u0, u1 = u1, u0
        uvs = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        uvl = self.bm.loops.layers.uv.get("UVMap") or self.bm.loops.layers.uv.new("UVMap")
        m = self.xf if self.xf is not None else Matrix.Identity(4)
        vs = [self.bm.verts.new(m @ Vector(p)) for p in pts]
        f = self.bm.faces.new(vs)
        f.material_index = self.slot(bl.region_material(region))
        for lp, uv in zip(f.loops, uvs):
            lp[uvl].uv = uv
            lp[self.col] = (*color, 1.0)
        return f

    def disc(self, region, center, r, segs=12, xf=None, color=(1, 1, 1), inset=1.0, rz=None):
        """Flat n-gon disc in the local XZ plane facing -Y (radius r, or r x rz ellipse) showing the circle
        inscribed in atlas `region` (wheels, lenses, dials)."""
        u0, v0, u1, v1 = self._rect_uv(region, inset)
        rz = r if rz is None else rz
        m = (xf if xf is not None else Matrix.Identity(4)) @ Matrix.Translation(center)
        if self.xf is not None:
            m = self.xf @ m
        uvl = self.bm.loops.layers.uv.get("UVMap") or self.bm.loops.layers.uv.new("UVMap")
        vs, uvs = [], []
        for i in range(segs):
            a = 2 * math.pi * i / segs
            c, s_ = math.cos(a), math.sin(a)
            vs.append(self.bm.verts.new(m @ Vector((r * c, 0.0, rz * s_))))
            uvs.append((u0 + (u1 - u0) * (0.5 + 0.5 * c), v0 + (v1 - v0) * (0.5 + 0.5 * s_)))
        f = self.bm.faces.new(vs)
        f.material_index = self.slot(bl.region_material(region))
        for lp, uv in zip(f.loops, uvs):
            lp[uvl].uv = uv
            lp[self.col] = (*color, 1.0)
        f.normal_update()
        front = (m.to_3x3() @ Vector((0, -1, 0))).normalized()
        if f.normal.dot(front) < 0:
            f.normal_flip()
        return f

    # -- output ---------------------------------------------------------------
    def to_object(self, name=None):
        name = name or self.name
        if self.c20:
            flat = [s for s in self.slots if not bl.is_library(s) and s not in C20_FX]
            if flat:
                print(f"[c20] WARNING {name}: flat legacy materials left (would fold into kit_atlas): {flat}")
        me = bpy.data.meshes.new(name)
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts, dist=1e-6)
        self.bm.to_mesh(me)
        self.bm.free()
        for s in self.slots:
            me.materials.append(get_material(s))
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        me.color_attributes.active_color = me.color_attributes.get("Color")
        # Without a render colour the Blender 5.1 glTF exporter writes an all-white COLOR_0 (what Godot uses)
        # and the real colours as COLOR_1. Make "Color" the render colour so COLOR_0 carries the shading.
        me.color_attributes.render_color_index = me.color_attributes.active_color_index
        return ob


def _dedupe(q):
    out = []
    for v in q:
        if v not in out:
            out.append(v)
    return out


def collider(name, pts=None, lo=None, hi=None, xf=None):
    """Convex collision hull object named '<name>-convcolonly' (points, or an axis box lo..hi)."""
    if pts is None:
        lo, hi = Vector(lo), Vector(hi)
        pts = [Vector((x, y, z)) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
    b = bmesh.new()
    for p in pts:
        b.verts.new(Vector(p))
    res = bmesh.ops.convex_hull(b, input=b.verts)
    bmesh.ops.delete(b, geom=list({v for v in res["geom_unused"] + res["geom_interior"]
                                   if isinstance(v, bmesh.types.BMVert) and v.is_valid}), context="VERTS")
    if xf is not None:
        bmesh.ops.transform(b, matrix=xf, verts=b.verts)
    me = bpy.data.meshes.new(name + "-convcolonly")
    b.to_mesh(me)
    b.free()
    ob = bpy.data.objects.new(name + "-convcolonly", me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def clear_scene():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.curves):
        for d in list(coll):
            coll.remove(d)


def export(path):
    import os
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=False, export_yup=True,
                              export_apply=True, export_vertex_color="ACTIVE", export_lights=False,
                              export_animations=False, export_cameras=False)
