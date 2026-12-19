"""Blender side of the C16 review views: render GLBs into six panels each, with the material-library textures.

Batch mode (used by assetgen/render/views.py, which picks the stale GLBs, runs several of these in parallel and
composes the contact sheets):
  blender -b --factory-startup --python assetgen/render/render_views.py -- --list <jobs.txt> [--res 384]
      jobs.txt: one "<abs glb path>\t<abs panel dir>" per line. Per GLB writes <panel dir>/<view>.png for the views
      front, back, left, right, three_quarter, top, plus <panel dir>/stats.json (tris, Godot-axis size, materials).
Legacy skeleton mode (assetgen/build_skeleton.sh):
  blender -b --factory-startup --python assetgen/render/render_views.py -- [glb] [--prefix r1_]

Looks: Eevee, neutral grey sky + one sun + fill (even studio light, the C20 test bench), a light 1 m checker ground,
a blue 1.8 m mannequin beside the asset (screen-left in every view; hidden in the 3/4 close-up of assets under 1 m).
Library materials (contracts C12 / C20) are rebuilt from godot/assets/gen/matlib/matlib.json as preview materials
that follow the Godot shaders in godot/core/matlib/ (see build_material):
  kit_atlas / kit_cutout   atlas albedo x sRGB vertex colour x object-space grime (cutout: alpha)
  surf_<v>[_world|_tri]    scanned albedo + ORM + NORMAL map (mesh-UV tangent space, world XY, or triplanar), detail
                           map, macro, vertex colour x tint x albedo_mul, fade / dirt / wear / wet, emission
                           (crystal_glow); surf_glass_* = surface_glass (grime cover, alpha)
  remapped legacy names    the remap base (triplanar) tinted so its mean equals the GLB base colour
  C22 masked GLBs          (<glb>_masks.png / .json next to it) + the wear layers of godot/core/matlib/wear.gdshaderinc
                           (_wear: chips, grime, dust, mud, rust bloom / streaks, baked AO) on UV2 "UVMasks"
Anything else (emissive / transparent kept materials) keeps the glTF importer's material.
Not shown: hex tiling (plain tiling here), distance fade of the detail map (fixed DETAIL_K share), sky reflections
(metalness x 0.6). Shown since M-JD: per-variant detail_normal_k, roughness spread (rough_mid / rough_spread), metal
dropped under dirt.
Front = Blender -Y (= Godot +Z).
"""
import json
import math
import warnings
import os
import re
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "assetgen", "out")
GEN = os.path.join(ROOT, "godot", "assets", "gen", "matlib")
TEX = os.path.join(GEN, "tex")
VIEWS = ("front", "back", "left", "right", "three_quarter", "top")
FIG_H = 1.8
SUFFIX = re.compile(r"\.\d{3}$")


def argv():
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


# ----------------------------------------------------------------------------- colour helpers
def srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_lin(h):
    h = h.lstrip("#")
    return [srgb_to_lin(int(h[i:i + 2], 16) / 255.0) for i in (0, 2, 4)]


# ----------------------------------------------------------------------------- library preview materials
warnings.filterwarnings("ignore", category=DeprecationWarning)
MAN = json.load(open(os.path.join(GEN, "matlib.json")))
_CACHE = {}


class _NT:
    """Small node-building helper: sockets or constants in, sockets out."""

    def __init__(self, nt):
        self.nt = nt

    def node(self, kind, **props):
        n = self.nt.nodes.new(kind)
        for k, v in props.items():
            setattr(n, k, v)
        return n

    def _in(self, sock, val):
        if val is None:
            return
        if isinstance(val, bpy.types.NodeSocket):
            self.nt.links.new(val, sock)
        else:
            sock.default_value = val

    def img(self, fn, vec, data=False):
        """Image lookup at `vec` (None if the file is missing). Library textures are .jpg (scans) or .png."""
        for f in (fn, fn.replace(".jpg", ".png")):
            p = os.path.join(TEX, f)
            if os.path.exists(p):
                t = self.node("ShaderNodeTexImage")
                t.image = bpy.data.images.load(p, check_existing=True)
                if data:
                    t.image.colorspace_settings.name = "Non-Color"
                self._in(t.inputs["Vector"], vec)
                return t
        return None

    def math(self, op, a, b=None, clamp=False):
        n = self.node("ShaderNodeMath", operation=op, use_clamp=clamp)
        self._in(n.inputs[0], a)
        self._in(n.inputs[1], b)
        return n.outputs[0]

    def vec(self, op, a, b=None, scale=None):
        n = self.node("ShaderNodeVectorMath", operation=op)
        self._in(n.inputs[0], a)
        self._in(n.inputs[1], b)
        if scale is not None:
            self._in(n.inputs["Scale"], scale)
        return n.outputs["Value"] if op in ("DOT_PRODUCT", "LENGTH", "DISTANCE") else n.outputs["Vector"]

    def mix(self, a, b, fac, op="MIX"):
        """RGBA mix(a, b, fac), or blend `op` (MULTIPLY, ADD) with factor `fac`."""
        n = self.node("ShaderNodeMix", data_type="RGBA", blend_type=op)
        self._in(n.inputs[0], fac)
        self._in(n.inputs[6], a)
        self._in(n.inputs[7], b)
        return n.outputs[2]

    def mixf(self, a, b, fac):
        n = self.node("ShaderNodeMix", data_type="FLOAT")
        self._in(n.inputs[0], fac)
        self._in(n.inputs[2], a)
        self._in(n.inputs[3], b)
        return n.outputs[0]

    def sep(self, v):
        n = self.node("ShaderNodeSeparateXYZ")
        self._in(n.inputs[0], v)
        return n.outputs

    def comb(self, x, y, z):
        n = self.node("ShaderNodeCombineXYZ")
        for i, c in enumerate((x, y, z)):
            self._in(n.inputs[i], c)
        return n.outputs[0]

    def grey(self, f):
        return self.comb(f, f, f)

    def lum(self, c):
        return self.vec("DOT_PRODUCT", c, (0.299, 0.587, 0.114))

    def smooth(self, x, e0, e1):
        """smoothstep(e0, e1, x)"""
        n = self.node("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
        self._in(n.inputs["Value"], x)
        n.inputs["From Min"].default_value = e0
        n.inputs["From Max"].default_value = e1
        return n.outputs["Result"]


def _vcol(t, linear=False):
    """Vertex colour as the Godot shaders read it: sRGB-decoded (library faces) or as-is (remapped legacy).
    Verified: Blender's glTF importer hands the raw COLOR_0 value to the shader, so x^2.2 ~ ml_srgb_to_linear."""
    vc = t.node("ShaderNodeVertexColor").outputs["Color"]
    if linear:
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
            d, c = t.sep(_unpack(t, dn.outputs["Color"])), t.sep(tn)
            k = detail_k * detail_normal
            tn = t.comb(t.math("ADD", c[0], t.math("MULTIPLY", d[0], k)),
                        t.math("ADD", c[1], t.math("MULTIPLY", d[1], k)), c[2])
    return alb, orm, tn


def _uv_normal(t, b, tn, ns):
    """Tangent-space normal (mesh UV mapping) -> Normal Map node -> BSDF, xy scaled by normal_strength."""
    c = t.sep(tn)
    tn = t.comb(t.math("MULTIPLY", c[0], ns), t.math("MULTIPLY", c[1], ns), c[2])
    nm = t.node("ShaderNodeNormalMap")
    t._in(nm.inputs["Color"], t.vec("ADD", t.vec("SCALE", tn, scale=0.5), (0.5, 0.5, 0.5)))
    t._in(b.inputs["Normal"], nm.outputs["Normal"])


def _tri(t, s, geo, P, tile, dk, ns, want_normal=True, dnk=0.2):
    """surface.gdshaderinc TRIPLANAR in Blender world axes: three planar projections weighted by |n|^4, each
    projection's tangent-space normal added to the geometric normal along its (T, B) axes (sign-free: a bump is a
    bump from either side). Returns (albedo, orm, world normal)."""
    n = geo.outputs["Normal"]
    an = t.sep(t.vec("ABSOLUTE", n))
    w = [t.math("POWER", an[i], 4.0) for i in range(3)]
    ws = t.math("ADD", t.math("ADD", w[0], w[1]), w[2])
    w = [t.math("DIVIDE", wi, ws) for wi in w]
    negy = t.math("MULTIPLY", P[1], -1.0)
    # (a, b), T, B per Blender axis: x face (-y, z); y face (x, z); z face (x, -y)
    projs = ((t.comb(negy, P[2], 0), (0, -1, 0), (0, 0, 1)),
             (t.comb(P[0], P[2], 0), (1, 0, 0), (0, 0, 1)),
             (t.comb(P[0], negy, 0), (1, 0, 0), (0, -1, 0)))
    alb = orm = None
    wn = n
    for (coord, T, B), wi in zip(projs, w):
        a, o, tn = _proj_sample(t, s, coord, tile, dk, dnk)
        aw = t.mix((0, 0, 0, 1), a, wi)  # a * wi
        ow = t.mix((0, 0, 0, 1), o, wi)
        alb = aw if alb is None else t.mix(alb, aw, 1.0, "ADD")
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
      kit    kit.gdshaderinc: atlas x sRGB vertex colour x object-space triplanar grime (cutout: alpha)
      surf   surface.gdshaderinc: base scan (+ detail map) -> macro -> vertex colour x tint x albedo_mul -> fade ->
             dirt -> wear -> wet; ORM roughness / metal; normal map in every mapping (mesh UV tangent space, world
             XY, triplanar); emission (crystal_glow) = vertex colour x tint x strength, masked by base luminance
      glass  surface_glass.gdshaderinc: grime cover mask over clear vertex colour x tint, alpha glass_alpha..0.92
      remap  legacy names: triplanar scan, linear vertex colour, tint so the mean matches the GLB base colour"""
    m = bpy.data.materials.new("pv_" + key)
    m.use_fake_user = True  # survives the per-asset purge, shared by the whole batch
    m.use_nodes = True
    t = _NT(m.node_tree)
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Specular IOR Level"].default_value = 0.35
    tc = t.node("ShaderNodeTexCoord")
    geo = t.node("ShaderNodeNewGeometry")
    if kind == "kit":
        a, o = t.img("kit_albedo.png", tc.outputs["UV"]), t.img("kit_orm.png", tc.outputs["UV"], True)
        alb = t.mix(a.outputs["Color"], _vcol(t), 1.0, "MULTIPLY")
        orm = t.sep(o.outputs["Color"])
        # relief (kit.gdshaderinc): kit_orm alpha = 0.5 + height_px / 16 -> tangent normal from the 4 texels around
        ts = 1.0 / 4096.0
        uvs = tc.outputs["UV"]

        def ha(du, dv):
            im = _data_img(t, os.path.join(TEX, "kit_orm.png"), t.vec("ADD", uvs, (du, dv, 0.0)))
            return im.outputs["Alpha"]
        rhx = t.math("SUBTRACT", ha(ts, 0.0), ha(-ts, 0.0))
        rhy = t.math("SUBTRACT", ha(0.0, -ts), ha(0.0, ts))      # Godot +UV.y = Blender -v
        tn = t.vec("NORMALIZE", t.comb(t.math("MULTIPLY", rhx, -8.0), t.math("MULTIPLY", rhy, 8.0), 1.0))
        nm = t.node("ShaderNodeNormalMap", uv_map="UVMap")
        t._in(nm.inputs["Color"], t.vec("ADD", t.vec("SCALE", tn, scale=0.5), (0.5, 0.5, 0.5)))
        t._in(b.inputs["Normal"], nm.outputs["Normal"])
        gk = 0.25  # kit.gdshaderinc grime (default), tile 1.5 m, object space
        on = t.sep(t.vec("ABSOLUTE", tc.outputs["Normal"]))
        w = [t.math("POWER", on[i], 4.0) for i in range(3)]
        ws = t.math("ADD", t.math("ADD", w[0], w[1]), w[2])
        ps = t.sep(t.vec("SCALE", tc.outputs["Object"], scale=1 / 1.5))
        g = None
        for i, (u, v) in enumerate(((1, 2), (0, 2), (0, 1))):
            gi = t.img("grime.png", t.comb(ps[u], ps[v], 0), True)
            if gi:
                term = t.math("MULTIPLY", gi.outputs["Color"], t.math("DIVIDE", w[i], ws))
                g = term if g is None else t.math("ADD", g, term)
        if g is not None:
            alb = t.mix(alb, t.grey(t.mixf(1.0, g, gk)), 1.0, "MULTIPLY")
            rough = t.mixf(orm[1], 1.0, t.math("MULTIPLY", t.math("SUBTRACT", 1.0, g), gk * 0.5))
        else:
            rough = orm[1]
        metal = orm[2]
        if info.get("wear"):
            alb, rough, metal, aof = _wear(t, alb, rough, metal, 1.0, info["wear"], info["name"])
            alb = t.mix(alb, t.grey(t.mixf(1.0, aof, 0.5)), 1.0, "MULTIPLY")
        t._in(b.inputs["Base Color"], alb)
        t._in(b.inputs["Roughness"], rough)
        t._in(b.inputs["Metallic"], t.math("MULTIPLY", metal, 0.6))
        if info.get("cutout"):  # alpha = SDF (build._sdf_alpha): threshold 0.5 like kit.gdshaderinc
            sd = a.outputs["Alpha"]
            if info.get("wear"):  # stencils worn by the breakup + chipped with the paint
                P = wear_params_for(info["wear"], info["name"])
                cs = float(P["chip_scale"])
                tc2 = t.node("ShaderNodeTexCoord")
                O, N = t.sep(tc2.outputs["Object"]), t.sep(tc2.outputs["Normal"])
                bx, by, bz = (t.math("DIVIDE", O[i], cs) for i in range(3))
                nby, nbz = t.math("MULTIPLY", by, -1.0), t.math("MULTIPLY", bz, -1.0)
                w = [t.math("POWER", t.math("ABSOLUTE", N[i]), 4.0) for i in (0, 2, 1)]
                ws = t.math("ADD", t.math("ADD", w[0], w[1]), w[2])
                er = None
                for (u, v), wi in zip(((nby, nbz), (bx, by), (bx, nbz)), w):
                    r_ = t.sep(_data_img(t, os.path.join(TEX, "wear_noise.png"), t.comb(u, v, 0)).outputs["Color"])[0]
                    term = t.math("MULTIPLY", r_, t.math("DIVIDE", wi, ws))
                    er = term if er is None else t.math("ADD", er, term)
                U2 = t.sep(t.node("ShaderNodeUVMap", uv_map=MASK_UV).outputs["UV"])
                q = t.math("FLOOR", t.math("ADD", t.math("MULTIPLY", U2[0], 0.5), 1e-4))
                wk = t.mixf(1.0, t.math("MULTIPLY", t.math("SUBTRACT", q, 1.0), 0.25), t.math("GREATER_THAN", q, 0.5))
                mki = _data_img(t, info["wear"]["png"], t.comb(t.math("SUBTRACT", U2[0], t.math("MULTIPLY", q, 2.0)), U2[1], 0),
                                True)
                cut = t.math("ADD", t.math("MULTIPLY", _smooth(t, er, 0.3, 0.9), P.get("decal_wear", 0.0) * 0.3),
                             t.math("MULTIPLY", t.math("MULTIPLY", t.sep(mki.outputs["Color"])[1], er), P["chip"] * 0.6))
                cut = t.math("MULTIPLY", cut, wk)
                sd = t.math("SUBTRACT", sd, cut)
            t._in(b.inputs["Alpha"], _smooth(t, sd, 0.47, 0.53))
            m.surface_render_method = "DITHERED"
        return m

    s, mapping, tile = info["surface"], info["mapping"], info["tile"]
    p = info.get("params", {})
    ns = p.get("normal_strength", 1.0)
    ms = p.get("macro_strength", 1.0)
    P = t.sep(geo.outputs["Position"])
    if kind == "glass":
        if mapping == "uv":
            alb, orm, tn = _proj_sample(t, s, tc.outputs["UV"], tile, 0)
            if not isinstance(tn, tuple):
                _uv_normal(t, b, tn, ns)
        else:  # object-space triplanar in Godot; world triplanar here (same look on an unrotated asset)
            alb, orm, _ = _tri(t, s, geo, P, tile, 0, ns, want_normal=False)
        o = t.sep(orm)
        macro = t.img("macro.png", t.vec("SCALE", geo.outputs["Position"], scale=1 / p.get("macro_tile_m", 12.0)),
                      True)
        mm = macro.outputs["Color"] if macro else 0.5
        cover = t.math("ADD", t.math("MULTIPLY", o[0], t.mixf(1.0, t.mixf(0.5, 1.4, mm), ms)), p.get("dirt", 0.0),
                       clamp=True)
        clear = t.mix(_vcol(t), (*[c * 0.6 for c in info["factor"]], 1), 1.0, "MULTIPLY")
        # M-HP: fresnel opacity + thickness tint at grazing angles (surface_glass.gdshaderinc)
        ndv = t.math("SUBTRACT", 1.0, _facing(t))
        fr = t.math("MULTIPLY", t.math("POWER", t.math("SUBTRACT", 1.0, ndv), 3.0), p.get("fresnel_k", 1.0))
        thick = _clamp01(t, t.math("MULTIPLY", t.math("SUBTRACT", t.math("DIVIDE", 1.0, t.math("MAXIMUM", ndv, 0.08)), 1.0),
                                   p.get("thickness", 0.12)))
        et = hex_lin(p["edge_tint"]) if p.get("edge_tint") else [srgb_to_lin(c) for c in (0.62, 0.78, 0.72)]
        clear = t.mix(clear, t.mix((1, 1, 1, 1), (*et, 1), thick), 1.0, "MULTIPLY")
        galb = t.mix(alb, (*([p.get("albedo_mul", 1.0)] * 3), 1), 1.0, "MULTIPLY")
        t._in(b.inputs["Base Color"], t.mix(clear, galb, cover))
        b.inputs["Specular IOR Level"].default_value = 0.5 + 0.35 * p.get("reflect", 1.0)
        extra = t.math("MULTIPLY", t.math("ADD", t.math("MULTIPLY", fr, 0.9), t.math("MULTIPLY", thick, 0.3)),
                       t.math("SUBTRACT", 1.0, cover))
        t._in(b.inputs["Alpha"], _clamp01(t, t.math("ADD", t.mixf(p.get("glass_alpha", 0.22), 0.92, cover), extra)))
        r = t.mixf(0.04, o[1], t.math("MAXIMUM", cover, t.math("MULTIPLY", o[2], 0.6)))
        t._in(b.inputs["Roughness"], t.math("MAXIMUM", t.math("MULTIPLY", r, p.get("rough_mul", 1.0), clamp=True),
                                            0.03))
        b.inputs["Metallic"].default_value = 0.0
        m.surface_render_method = "BLENDED"
        return m

    if kind == "fluid":
        return _fluid(m, t, b, tc, geo, P, s, mapping, tile, info, p)

    dk = p.get("detail_strength", 0.6) * DETAIL_K
    dnk = p.get("detail_normal_k", 0.2)   # M-JD parity: per-variant detail weight (matlib.json, derived by the build)
    if mapping == "uv":
        uvv = tc.outputs["UV"]
        alb, orm, tn = _proj_sample(t, s, uvv, tile, dk, dnk)
        if not isinstance(tn, tuple):
            _uv_normal(t, b, tn, ns)
        u = t.sep(uvv)  # Godot macro_uv = UV / 40 + wpos.xz / 160 (Godot V = 1 - Blender V: a shift only)
        macro_uv = t.comb(t.math("ADD", t.math("DIVIDE", u[0], 40.0), t.math("DIVIDE", P[0], 160.0)),
                          t.math("ADD", t.math("DIVIDE", u[1], 40.0), t.math("DIVIDE", P[1], -160.0)), 0)
    elif mapping == "world":
        # WORLD_UV: Godot (wpos.x, wpos.z) = Blender (x, -y); wn = n + T tn.x + B tn.y, T = +x, B = -y
        coord = t.comb(P[0], t.math("MULTIPLY", P[1], -1.0), 0)
        alb, orm, tn = _proj_sample(t, s, coord, tile, dk, dnk)
        if not isinstance(tn, tuple):
            c = t.sep(tn)
            off = t.comb(t.math("MULTIPLY", c[0], ns), t.math("MULTIPLY", c[1], -ns), 0)
            t._in(b.inputs["Normal"], t.vec("NORMALIZE", t.vec("ADD", geo.outputs["Normal"], off)))
        macro_uv = t.vec("SCALE", coord, scale=1 / 40.0)
    else:
        alb, orm, wn = _tri(t, s, geo, P, tile, dk, ns, dnk=dnk)
        t._in(b.inputs["Normal"], wn)
        macro_uv = t.comb(t.math("DIVIDE", P[0], 40.0), t.math("DIVIDE", P[1], -40.0), 0)
    o = t.sep(orm)
    macro = t.img("macro.png", macro_uv, True)
    mm = macro.outputs["Color"] if macro else 0.5
    alb = t.mix(alb, t.grey(t.mixf(1.0, t.mixf(0.72, 1.18, mm), ms)), 1.0, "MULTIPLY")
    base_lum = t.lum(alb)
    vcol = t.mix(_vcol(t, linear=not info.get("srgb_vc", True)), (*info["tint"], 1), 1.0, "MULTIPLY")
    alb = t.mix(alb, vcol, 1.0, "MULTIPLY")
    am = info.get("albedo_mul", 1.0)
    if abs(am - 1.0) > 1e-3:
        alb = t.mix(alb, (am, am, am, 1), 1.0, "MULTIPLY")
    fade = p.get("fade", 0.0)
    if fade > 0:  # sun-bleach: mix(alb, lum * 1.25 + 0.04, fade * 0.6)
        alb = t.mix(alb, t.grey(t.math("ADD", t.math("MULTIPLY", t.lum(alb), 1.25), 0.04)), fade * 0.6)
    # M-JD roughness spread: mix(rough_mid, orm.g, rough_spread) (surface.gdshaderinc)
    rg = o[1]
    if abs(p.get("rough_spread", 1.0) - 1.0) > 1e-4:
        mid = p.get("rough_mid", 0.5)   # mid + (g - mid) * spread (a Mix node clamps its factor at 1)
        rg = t.math("ADD", t.math("MULTIPLY", t.math("SUBTRACT", o[1], mid), p["rough_spread"]), mid)
    rough = t.math("MULTIPLY", t.math("MULTIPLY", rg, p.get("rough_mul", 1.0)),
                   t.mixf(1.0, t.mixf(0.8, 1.08, mm), ms))
    dirt = p.get("dirt", 0.0)
    if dirt > 0:
        d = t.math("MULTIPLY", t.smooth(t.math("ADD", mm, 0.25), 0.25, 0.75), dirt)
        dc = hex_lin(p["dirt_color"]) if p.get("dirt_color") else [srgb_to_lin(c) for c in (0.16, 0.13, 0.10)]
        alb = t.mix(alb, t.mix((*dc, 1), t.grey(t.math("ADD", 0.8, t.math("MULTIPLY", mm, 0.4))), 1.0, "MULTIPLY"), d)
        rough = t.mixf(rough, 0.95, d)
    wear = p.get("wear", 0.0)
    if wear > 0:  # alb *= 1 - wear * (1 - ao) * 0.8
        alb = t.mix(alb, t.grey(t.math("SUBTRACT", 1.0, t.math("MULTIPLY", t.math("SUBTRACT", 1.0, o[0]),
                                                                  wear * 0.8))), 1.0, "MULTIPLY")
    wet = p.get("wet", 0.0)
    if wet > 0:
        alb = t.mix(alb, (*([1 - 0.45 * wet] * 3), 1), 1.0, "MULTIPLY")
        rough = t.mixf(rough, 0.08, wet * 0.9)
    metal = t.math("MULTIPLY", o[2], p.get("metal_mul", 1.0), clamp=True)
    if dirt > 0:  # M-JD: dirt is dielectric (metal *= 1 - d)
        metal = t.math("MULTIPLY", metal, t.math("SUBTRACT", 1.0, d))
    ao = o[0]
    if info.get("wear"):  # C22 masked asset: wear.gdshaderinc layers
        alb, rough, metal, aof = _wear(t, alb, rough, metal, o[0], info["wear"], info["name"])
        ao = t.math("MULTIPLY", ao, aof)
    # Godot applies the ORM occlusion to ambient light (AO_LIGHT_AFFECT 0.3); the studio is ambient-heavy
    alb = t.mix(alb, t.grey(t.mixf(1.0, ao, 0.5)), 1.0, "MULTIPLY")
    t._in(b.inputs["Base Color"], alb)
    t._in(b.inputs["Roughness"], t.math("MAXIMUM", t.math("MINIMUM", rough, 1.0), 0.04))
    # only a share of the metalness: there are no reflections to show in a grey studio
    t._in(b.inputs["Metallic"], t.math("MULTIPLY", metal, 0.6, clamp=True))
    em = p.get("emission", 0.0)
    if em > 0:  # EMISSION = vcol * emission * mix(1, clamp(base_lum * 2 - 0.2, 0, 2), emission_mask)
        lm = t.math("MINIMUM", t.math("MAXIMUM", t.math("SUBTRACT", t.math("MULTIPLY", base_lum, 2.0), 0.2), 0.0), 2.0)
        t._in(b.inputs["Emission Color"], t.mix(vcol, t.grey(t.mixf(1.0, lm, p.get("emission_mask", 0.8))), 1.0,
                                                "MULTIPLY"))
        b.inputs["Emission Strength"].default_value = em
    return m


def _fluid(m, t, b, tc, geo, P, s, mapping, tile, info, p):
    """surface_fluid.gdshaderinc (fluid_glow, glowing tank liquid) frozen at TIME = 0: two ORM samples (flocs, cloud,
    bubbles), murk albedo, emission following the cloud, alpha denser in the murk and at grazing angles."""
    if mapping == "uv":
        coords = [(tc.outputs["UV"], 1.0)]
    else:
        n = t.sep(t.vec("ABSOLUTE", geo.outputs["Normal"]))
        w = [t.math("POWER", n[i], 4.0) for i in range(3)]
        ws = t.math("ADD", t.math("ADD", w[0], w[1]), w[2])
        negy = t.math("MULTIPLY", P[1], -1.0)
        coords = list(zip((t.comb(negy, P[2], 0), t.comb(P[0], P[2], 0), t.comb(P[0], negy, 0)),
                          (t.math("DIVIDE", wi, ws) for wi in w)))

    def acc(fn, scale, off, data):
        tot = None
        for c, wi in coords:
            uv = t.vec("ADD", t.vec("SCALE", c, scale=scale / tile), (off, off, 0))
            im = t.img(fn, uv, data)
            if im is None:
                return (0.5, 0.5, 0.5, 1)
            term = im.outputs["Color"] if wi == 1.0 else t.mix((0, 0, 0, 1), im.outputs["Color"], wi)
            tot = term if tot is None else t.mix(tot, term, 1.0, "ADD")
        return tot
    o1, o2 = t.sep(acc(f"{s}_orm.jpg", 1.0, 0.0, True)), t.sep(acc(f"{s}_orm.jpg", 1.7, 0.37, True))
    murk = acc(f"{s}_albedo.jpg", 1.0, 0.0, False)
    # M-HP: two inner layers behind the surface along the view ray (Godot f_inner, object = world here)
    depth, cdark = p.get("depth_m", 0.3), p.get("core_dark", 0.65)
    I = t.sep(geo.outputs["Incoming"])
    wz = t.math("DIVIDE", t.math("ABSOLUTE", I[1]),
                t.math("ADD", t.math("ADD", t.math("ABSOLUTE", I[0]), t.math("ABSOLUTE", I[1])), 1e-4))

    def inner(d, sc, off):
        q = t.sep(t.vec("SUBTRACT", geo.outputs["Position"], t.vec("SCALE", geo.outputs["Incoming"], scale=d)))
        k = sc / tile
        ia = _data_img(t, os.path.join(TEX, f"{s}_orm.jpg"),
                       t.comb(t.math("ADD", t.math("MULTIPLY", q[0], k), off), t.math("SUBTRACT", t.math("MULTIPLY", q[2], k), off), 0))
        ib = _data_img(t, os.path.join(TEX, f"{s}_orm.jpg"),
                       t.comb(t.math("ADD", t.math("MULTIPLY", q[1], -k), off), t.math("SUBTRACT", t.math("MULTIPLY", q[2], k), off), 0))
        return t.sep(t.mix(ib.outputs["Color"], ia.outputs["Color"], wz))
    i1, i2 = inner(depth * 0.45, 1.3, 0.21), inner(depth, 0.8, 0.61)
    ndv = t.math("SUBTRACT", 1.0, _facing(t))
    core = t.math("MULTIPLY", ndv, ndv)
    flocs = t.math("MAXIMUM", o1[0], t.math("MULTIPLY", o2[0], 0.8))
    deep = t.math("MAXIMUM", t.math("MULTIPLY", i1[0], 0.8), t.math("MULTIPLY", i2[0], 0.6))
    cloud = _smooth(t, t.mixf(t.mixf(o1[1], o2[1], 0.4), t.mixf(i1[1], i2[1], 0.5), 0.55), 0.25, 0.85)
    bubbles = t.math("MAXIMUM", o1[2], o2[2])
    thick = t.mixf(1.0, 1.0 - cdark, core)
    col = t.mix(_vcol(t), (*info["tint"], 1), 1.0, "MULTIPLY")
    am = p.get("albedo_mul", 1.0)
    alb = t.mix(t.mix(col, murk, 1.0, "MULTIPLY"), t.grey(t.math("MULTIPLY", t.math("MULTIPLY", t.mixf(0.3, 0.8, cloud), am),
                                                                 thick)), 1.0, "MULTIPLY")
    alb = t.mix(alb, t.grey(t.math("MULTIPLY", bubbles, 0.25)), 1.0, "ADD")
    cc = t.math("MULTIPLY", cloud, cloud)
    ek = t.math("ADD", t.math("ADD", 0.08, t.math("MULTIPLY", cc, 0.9)),
                t.math("ADD", t.math("MULTIPLY", flocs, 0.7), t.math("MULTIPLY", deep, 0.45)))
    rimg = t.math("MULTIPLY", t.math("SUBTRACT", 1.0, ndv), t.math("SUBTRACT", 1.0, ndv))
    ek = t.math("MULTIPLY", t.math("MULTIPLY", ek, thick), t.math("SUBTRACT", 1.0, t.math("MULTIPLY", bubbles, 0.5)))
    ek = t.math("MULTIPLY", ek, t.math("ADD", 1.0, t.math("MULTIPLY", rimg, 0.8 * cdark)))
    t._in(b.inputs["Base Color"], alb)
    t._in(b.inputs["Emission Color"], t.mix(col, t.grey(ek), 1.0, "MULTIPLY"))
    b.inputs["Emission Strength"].default_value = p.get("emission", 1.6)
    a = t.mixf(p.get("fluid_alpha", 0.55) * 0.75, 0.97, t.math("MAXIMUM", t.math("MAXIMUM", t.math("MULTIPLY", flocs, 0.8),
                                                                                t.math("MULTIPLY", deep, 0.5)),
                                                                 t.math("MULTIPLY", cc, 0.6)))
    a = t.math("ADD", t.math("ADD", t.math("ADD", a, t.math("MULTIPLY", rimg, 0.35)), t.math("MULTIPLY", core, -cdark * 0.2)),
               t.math("MULTIPLY", bubbles, 0.2), clamp=True)
    t._in(b.inputs["Alpha"], a)
    t._in(b.inputs["Roughness"], t.math("MAXIMUM", t.math("MULTIPLY", t.mixf(0.05, 0.4, flocs), p.get("rough_mul", 1.0),
                                                          clamp=True), 0.03))
    b.inputs["Metallic"].default_value = 0.0
    m.surface_render_method = "BLENDED"
    return m


# ----------------------------------------------------------------------------- C22 wear layers (lane wear)
MASK_UV = "UVMasks"
WEAR_DEFAULTS = {"mask_ao": 0.0, "chip": 0.0, "chip_color": "#5A3324", "chip_metal_color": "#8E8E90", "chip_metal": 0.5,
                 "chip_scale": 0.35, "grime": 0.0, "grime_color": "#3A3026", "dust": 0.0, "dust_color": "#A49682",
                 "mud": 0.0, "mud_height": 0.25, "mud_color": "#43372A", "rust": 0.0, "rust_color": "#5E2C14",
                 "streaks": 0.7, "sun_fade": 0.0, "sun_fade_side": 0.45, "decal_wear": 0.0}


def wear_info(glb):
    """Masks of a GLB exported with bl.convert(masks=...): {png, params (json)} or None."""
    stem = os.path.splitext(glb)[0] + "_masks"
    if not (os.path.exists(stem + ".png") and os.path.exists(stem + ".json")):
        return None
    return {"png": stem + ".png", "params": json.load(open(stem + ".json")).get("params", {})}


def wear_params_for(info, name):
    """Global params + the material's own dict (same merge as MatLib.masked)."""
    p = dict(WEAR_DEFAULTS)
    p.update({k: v for k, v in info["params"].items() if not isinstance(v, dict)})
    p.update(info["params"].get(name, {}))
    return p


def _smooth(t, x, e0, e1):
    """smoothstep(e0, e1, x) with socket or constant edges"""
    n = t.node("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
    t._in(n.inputs["Value"], x)
    t._in(n.inputs["From Min"], e0)
    t._in(n.inputs["From Max"], e1)
    return n.outputs["Result"]


def _facing(t):
    """1 - |N.I| (0 facing the camera, 1 grazing) = 1 - Godot's dot(NORMAL, VIEW)."""
    lw = t.node("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    return lw.outputs["Facing"]


def _clamp01(t, x):
    return t.math("MAXIMUM", t.math("MINIMUM", x, 1.0), 0.0)


def _data_img(t, path, vec, extend=False):
    n = t.node("ShaderNodeTexImage")
    n.image = bpy.data.images.load(path, check_existing=True)
    n.image.colorspace_settings.name = "Non-Color"
    n.image.alpha_mode = "CHANNEL_PACKED"   # straight RGBA data: alpha is a mask, not coverage
    if extend:
        n.extension = "EXTEND"
    t._in(n.inputs["Vector"], vec)
    return n


def _wear(t, alb, rough, metal, scan_ao, info, name):
    """godot/core/matlib/wear.gdshaderinc wear_apply(), node for node (per-placement inst_* at defaults, seed 0).
    Godot object space (x, y, z) = Blender object (x, z, -y); Godot texture v points down = Blender -v.
    Returns (alb, rough, metal, ao factor)."""
    P = wear_params_for(info, name)
    cs = float(P["chip_scale"])
    col = lambda h: (*hex_lin(h), 1.0)  # noqa: E731
    uvm = t.node("ShaderNodeUVMap", uv_map=MASK_UV)
    U2 = t.sep(uvm.outputs["UV"])
    q = t.math("FLOOR", t.math("ADD", t.math("MULTIPLY", U2[0], 0.5), 1e-4))      # wear_k (wear.gdshaderinc wear_uv2)
    wk = t.mixf(1.0, t.math("MULTIPLY", t.math("SUBTRACT", q, 1.0), 0.25), t.math("GREATER_THAN", q, 0.5))
    uv2 = t.comb(t.math("SUBTRACT", U2[0], t.math("MULTIPLY", q, 2.0)), U2[1], 0)
    mki = _data_img(t, info["png"], uv2, extend=True)
    mk = t.sep(mki.outputs["Color"])
    mr, mg, mb, ma = mk[0], mk[1], mk[2], mki.outputs["Alpha"]
    hgt = t.math("MULTIPLY", t.node("ShaderNodeVertexColor", layer_name="Color").outputs["Alpha"], 2.0)
    tc = t.node("ShaderNodeTexCoord")
    O, N = t.sep(tc.outputs["Object"]), t.sep(tc.outputs["Normal"])
    bx, by, bz = (t.math("DIVIDE", O[i], cs) for i in range(3))
    nby, nbz = t.math("MULTIPLY", by, -1.0), t.math("MULTIPLY", bz, -1.0)
    wn_path = os.path.join(TEX, "wear_noise.png")
    w = [t.math("POWER", t.math("ABSOLUTE", N[i]), 4.0) for i in (0, 2, 1)]   # Godot n.x, n.y, n.z
    ws = t.math("ADD", t.math("ADD", w[0], w[1]), w[2])
    w = [t.math("DIVIDE", wi, ws) for wi in w]
    rgb, a = None, None
    for (u, v), wi in zip(((nby, nbz), (bx, by), (bx, nbz)), w):
        im = _data_img(t, wn_path, t.comb(u, v, 0))
        c = t.mix((0, 0, 0, 1), im.outputs["Color"], wi)
        aa = t.math("MULTIPLY", im.outputs["Alpha"], wi)
        rgb = c if rgb is None else t.mix(rgb, c, 1.0, "ADD")
        a = aa if a is None else t.math("ADD", a, aa)
    wr, wg, _ = t.sep(rgb)
    wa = a
    brk = _clamp01(t, t.math("ADD", t.math("MULTIPLY", wr, 0.85), t.math("MULTIPLY", t.math("SUBTRACT", 1.0, scan_ao), 0.6)))
    up = t.sep(t.node("ShaderNodeNewGeometry").outputs["Normal"])[2]
    if P.get("sun_fade", 0.0) > 0.001:  # 0 sun fade
        sk = t.math("MULTIPLY", t.math("MULTIPLY", _smooth(t, mr, 0.2, 0.85),
                                       t.mixf(P["sun_fade_side"], 1.0, _smooth(t, up, 0.0, 0.9))),
                    t.math("MULTIPLY", t.math("ADD", 0.75, t.math("MULTIPLY", wg, 0.25)), P["sun_fade"]))
        faded = t.vec("ADD", t.vec("SCALE", t.mix(t.grey(t.lum(alb)), alb, 0.35), scale=1.18), (0.025, 0.025, 0.025))
        alb = t.mix(alb, faded, sk)
        rough = t.mixf(rough, t.math("MINIMUM", t.math("MULTIPLY", rough, 1.15), 1.0), sk)
    # 1 grime
    occl = _clamp01(t, t.math("ADD", mb, t.math("MULTIPLY", t.math("SUBTRACT", 1.0, mr), 0.8)))
    gfac = t.math("ADD", t.math("ADD", 0.5, t.math("MULTIPLY", wg, 0.6)), t.math("MULTIPLY", wr, 0.4))
    gk = t.math("MULTIPLY", _smooth(t, t.math("MULTIPLY", occl, gfac), 0.1, 0.9),
                _clamp01(t, t.math("MULTIPLY", wk, min(max(P["grime"], 0.0), 1.0))))
    gcol = t.mix(col(P["grime_color"]), t.grey(t.math("ADD", 0.8, t.math("MULTIPLY", wg, 0.4))), 1.0, "MULTIPLY")
    alb = t.mix(alb, gcol, t.math("MULTIPLY", gk, 0.6))
    rough = t.mixf(rough, 0.9, t.math("MULTIPLY", gk, 0.6))
    metal = t.math("MULTIPLY", metal, t.math("SUBTRACT", 1.0, t.math("MULTIPLY", gk, 0.8)))
    # 2 rust
    rk = _clamp01(t, t.math("MULTIPLY", wk, min(max(P["rust"], 0.0), 1.0)))
    awx = t.math("ADD", t.math("ABSOLUTE", N[0]), 1e-4)
    awz = t.math("ADD", t.math("ABSOLUTE", N[1]), 1e-4)   # Godot |n.z| = Blender |n.y|
    aws = t.math("ADD", awx, awz)
    sv = t.math("DIVIDE", O[2], -cs * 6.0)
    s1 = t.sep(_data_img(t, wn_path, t.comb(nby, sv, 0)).outputs["Color"])[2]
    s2 = t.sep(_data_img(t, wn_path, t.comb(bx, sv, 0)).outputs["Color"])[2]
    sl = t.math("DIVIDE", t.math("ADD", t.math("MULTIPLY", s1, awx), t.math("MULTIPLY", s2, awz)), aws)
    streak = t.math("MULTIPLY", t.math("MULTIPLY", ma, t.mixf(0.55, 1.0, _smooth(t, sl, 0.2, 0.7))),
                    t.math("MULTIPLY", t.math("ADD", 0.6, t.math("MULTIPLY", wg, 0.4)), P["streaks"]))
    bloom_v = t.math("MULTIPLY", t.math("ADD", t.math("MULTIPLY", mg, 0.9), t.math("MULTIPLY", mb, 0.6)),
                     t.math("ADD", 0.3, t.math("MULTIPLY", brk, 1.1)))
    bloom = _smooth(t, bloom_v, t.math("SUBTRACT", 1.05, t.math("MULTIPLY", rk, 0.75)),
                    t.math("SUBTRACT", 1.25, t.math("MULTIPLY", rk, 0.75)))
    rm = _clamp01(t, t.math("MAXIMUM", bloom, t.math("MULTIPLY", streak, t.math("MULTIPLY", rk, 1.2))))
    rc = t.mix(col(P["rust_color"]), t.grey(t.mixf(0.65, 1.35, wg)), 1.0, "MULTIPLY")
    alb = t.mix(alb, rc, rm)
    rough = t.mixf(rough, 0.88, rm)
    metal = t.mixf(metal, 0.05, rm)
    # 3 chips
    ck0 = min(max(P["chip"], 0.0), 1.0)
    if ck0 > 0.001:
        # exposure: tops that see the sky + the kick zone 10-45 cm up (wear.gdshaderinc expo)
        expo = _clamp01(t, t.math("ADD", 0.3, t.math("MULTIPLY", 0.7, t.math(
            "MAXIMUM", t.math("MULTIPLY", _smooth(t, up, 0.2, 0.9), mr), t.math("SUBTRACT", 1.0, _smooth(t, hgt, 0.1, 0.45))))))
        ce = float(P.get("chip_exposure", 0.0))
        ck = _clamp01(t, t.math("MULTIPLY", t.math("MULTIPLY", ck0, wk), t.mixf(1.0, t.math("MULTIPLY", expo, 1.4), ce)))
        # fine octave on the dominant axis (Godot: x -> p.zy, y(up) -> p.xz, z -> p.xy), 3.7x finer
        ax, ay, az = t.math("ABSOLUTE", N[0]), t.math("ABSOLUTE", N[2]), t.math("ABSOLUTE", N[1])
        sx = t.math("GREATER_THAN", ax, t.math("MAXIMUM", ay, az))
        sy = t.math("MULTIPLY", t.math("SUBTRACT", 1.0, sx), t.math("GREATER_THAN", ay, az))
        sz = t.math("SUBTRACT", t.math("SUBTRACT", 1.0, sx), sy)
        hf = None
        for (u, v), wi in zip(((nby, nbz), (bx, by), (bx, nbz)), (sx, sy, sz)):
            r_ = t.sep(_data_img(t, wn_path, t.vec("SCALE", t.comb(u, v, 0), scale=3.7)).outputs["Color"])[0]
            term = t.math("MULTIPLY", r_, wi)
            hf = term if hf is None else t.math("ADD", hf, term)
        eg = t.math("MULTIPLY", mg, t.mixf(0.55, 1.5, wg))
        patch = t.math("MULTIPLY", t.math("MULTIPLY", expo, float(P.get("chip_patch", 0.0))),
                       t.math("MULTIPLY", _smooth(t, t.math("ADD", t.math("MULTIPLY", wg, 0.75), t.math("MULTIPLY", mg, 0.35)),
                                                  0.5, 0.85), t.math("ADD", 0.45, t.math("MULTIPLY", brk, 0.9))))
        cv = t.math("ADD", t.math("MAXIMUM", t.math("MULTIPLY", eg, t.math("ADD", 0.35, t.math("MULTIPLY", brk, 1.1))), patch),
                    t.math("MULTIPLY", t.math("MULTIPLY", t.math("SUBTRACT", hf, 0.5), 0.22),
                           _smooth(t, t.math("MAXIMUM", eg, patch), 0.05, 0.3)))
        th = t.math("SUBTRACT", 1.0, t.math("MULTIPLY", ck, 0.95))
        aa = 0.012   # Godot: clamp(fwidth(cv), .006, .05)

        def thp(c):
            return t.math("ADD", th, c)
        primer = _smooth(t, cv, thp(-aa), thp(aa + 0.02))
        bare = t.math("MULTIPLY", _smooth(t, cv, thp(0.15 - aa), thp(0.17 + aa)), P["chip_metal"])
        rim = t.math("MAXIMUM", t.math("SUBTRACT", _smooth(t, cv, thp(-0.07), th), primer), 0.0)
        alb = t.mix(alb, t.grey(t.math("SUBTRACT", 1.0, t.math("MULTIPLY", rim, 0.45))), 1.0, "MULTIPLY")
        alb = t.mix(alb, t.mix(col(P["chip_color"]), t.grey(t.math("ADD", 0.85, t.math("MULTIPLY", wg, 0.3))), 1.0,
                               "MULTIPLY"), primer)
        rough = t.mixf(rough, 0.7, primer)
        metal = t.mixf(metal, 0.0, primer)
        rwg = t.math("MULTIPLY", wg, rk)
        alb = t.mix(alb, t.mix(col(P["chip_metal_color"]), rc, t.math("MULTIPLY", rwg, 0.6)), bare)
        rough = t.mixf(rough, t.mixf(0.38, 0.8, rwg), bare)
        metal = t.mixf(metal, t.math("MULTIPLY", t.math("SUBTRACT", 1.0, rwg), 0.45), bare)
    # 4 dust (up = world normal z)
    dk_amt = min(max(P["dust"], 0.0), 1.0)
    if dk_amt > 0.001:
        brk_d = _clamp01(t, t.math("ADD", t.math("ADD", 0.35, t.math("MULTIPLY", wr, 0.45)),
                                   t.math("ADD", t.math("MULTIPLY", wg, 0.2), t.math("MULTIPLY", mb, 0.5))))
        dk = t.math("MULTIPLY", t.math("MULTIPLY", _smooth(t, up, 0.3, 0.95), _smooth(t, mr, 0.3, 0.85)),
                    t.math("MULTIPLY", brk_d, _clamp01(t, t.math("MULTIPLY", wk, dk_amt))))
        dcol = t.mix(col(P["dust_color"]), t.grey(t.math("ADD", 0.92, t.math("MULTIPLY", wa, 0.16))), 1.0, "MULTIPLY")
        alb = t.mix(alb, dcol, t.math("MULTIPLY", dk, 0.75))
        rough = t.mixf(rough, 0.95, dk)
        metal = t.math("MULTIPLY", metal, t.math("SUBTRACT", 1.0, dk))
    # 5 mud
    mud = min(max(P["mud"], 0.0), 1.0)
    if mud > 0.001:
        line = t.math("MULTIPLY", t.math("ADD", 0.5, wg), P["mud_height"])
        band = t.math("SUBTRACT", 1.0, _smooth(t, hgt, t.math("MULTIPLY", line, 0.7), line))
        splash = t.math("MULTIPLY", t.math("SUBTRACT", 1.0, _smooth(t, hgt, line, t.math("MULTIPLY", line, 2.4))),
                        t.math("MULTIPLY", wa, t.math("GREATER_THAN", wr, 0.5)))
        mm = _clamp01(t, t.math("MULTIPLY", t.math("MAXIMUM", band, t.math("MULTIPLY", splash, 0.9)), mud * 1.4))
        mcol = t.mix(col(P["mud_color"]), t.grey(t.math("ADD", 0.8, t.math("MULTIPLY", wr, 0.4))), 1.0, "MULTIPLY")
        alb = t.mix(alb, mcol, mm)
        rough = t.mixf(rough, 0.92, mm)
        metal = t.math("MULTIPLY", metal, t.math("SUBTRACT", 1.0, mm))
    mao = float(P["mask_ao"])
    alb = t.mix(alb, t.grey(t.mixf(1.0, t.math("ADD", 0.55, t.math("MULTIPLY", mr, 0.45)), mao * 0.6)), 1.0, "MULTIPLY")
    return alb, rough, metal, t.mixf(1.0, mr, mao)


def library_material(name, base_col, wear=None):
    """Preview material for GLB material `name` (suffix stripped), or None to keep the importer's.
    wear: wear_info(glb) of a C22 masked asset (its library materials get the wear layers, like Godot's masked twins)."""
    if name in ("kit_atlas", "kit_cutout"):
        key, kind, info = name, "kit", {"cutout": name == "kit_cutout"}
    elif name.startswith("surf_") and name in MAN["materials"]:
        mapping = "tri" if name.endswith("_tri") else "world" if name.endswith("_world") else "uv"
        vname = name[5:].removesuffix("_world").removesuffix("_tri")
        v = MAN["variants"].get(vname)
        if not v:
            return None
        s = v["surface"]
        key = name
        kind = "glass" if s == "glass" else "fluid" if s == "fluid" else "surf"
        if kind in ("glass", "fluid") and mapping == "world":
            mapping = "tri"
        info = {"surface": s, "mapping": mapping, "tile": v.get("tile_m", MAN["surfaces"][s]["tile_m"]),
                "tint": hex_lin(v["tint"]) if v.get("tint") else [1.0, 1.0, 1.0], "albedo_mul": v.get("albedo_mul", 1.0),
                "params": v}
        info["factor"] = info["tint"]
    elif name in MAN["remap"] and base_col is not None:
        r = MAN["remap"][name]
        s = r["surface"]
        mean = MAN["surfaces"][s]["mean_linear"]
        fac = [base_col[i] / max(mean[i], 1e-4) for i in range(3)]
        key = f"{name}_{''.join(f'{int(c * 255):02x}' for c in base_col[:3])}"
        kind = "surf"
        info = {"surface": s, "mapping": "tri", "tile": MAN["surfaces"][s]["tile_m"], "tint": fac, "srgb_vc": False,
                "params": {"macro_strength": 0.0, "detail_strength": 0.0}}
    else:
        return None
    if wear and kind in ("kit", "surf") and not key.startswith(tuple(MAN["remap"])):
        info = dict(info, wear=wear, name=name)
        if kind == "surf" and info.get("mapping") == "uv":   # Godot masked twin: OBJ_TRIPLANAR (no dome seams)
            info["mapping"] = "tri"
        key = f"{key}|{wear['png']}"
    if key not in _CACHE:
        _CACHE[key] = build_material(key, kind, info)
    return _CACHE[key]


def base_color(mat):
    if not mat or not mat.node_tree:
        return None
    b = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if not b:
        return None
    return list(b.inputs["Base Color"].default_value)[:3]


def is_emissive(mat):
    if not mat or not mat.node_tree:
        return False
    for n in mat.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            s = n.inputs["Emission Strength"].default_value
            c = n.inputs["Emission Color"].default_value
            if s > 0 and max(c[:3]) > 0.01:
                return True
        if n.type == "EMISSION":
            return True
    return False


# ----------------------------------------------------------------------------- studio
def studio(res):
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    ee = sc.eevee
    ee.taa_render_samples = 16
    for attr, val in (("use_shadows", True), ("use_gtao", True), ("shadow_ray_count", 1), ("shadow_step_count", 4)):
        if hasattr(ee, attr):
            setattr(ee, attr, val)
    sc.render.resolution_x = sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.0
    w = bpy.data.worlds.new("studio")
    sc.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.42, 0.45, 0.5, 1)
    bg.inputs["Strength"].default_value = 1.0
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 3.2
    sun.angle = math.radians(6)
    so = bpy.data.objects.new("sun", sun)
    sc.collection.objects.link(so)
    so.rotation_euler = (Vector((-0.55, -0.9, 1.3))).to_track_quat("Z", "Y").to_euler()
    fill = bpy.data.lights.new("fill", "SUN")
    fill.energy = 0.8
    fill.use_shadow = False
    fo = bpy.data.objects.new("fill", fill)
    sc.collection.objects.link(fo)
    fo.rotation_euler = (Vector((0.8, 0.9, 0.5))).to_track_quat("Z", "Y").to_euler()
    # ground: light grey, faint 1 m checker
    bpy.ops.mesh.primitive_plane_add(size=600, location=(0, 0, 0))
    g = bpy.context.active_object
    g.name = "_ground"
    gm = bpy.data.materials.new("_ground")
    gm.use_nodes = True
    nt = gm.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    ch = nt.nodes.new("ShaderNodeTexChecker")
    ch.inputs["Scale"].default_value = 300.0  # 600 m plane, generated coords 0..1 -> 1 m cells
    ch.inputs["Color1"].default_value = (0.20, 0.20, 0.195, 1)
    ch.inputs["Color2"].default_value = (0.235, 0.235, 0.23, 1)
    nt.links.new(ch.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.9
    g.data.materials.append(gm)
    # below-ground occluder: buildings carry a foundation skirt below their origin (= ground level) that sinks
    # into the terrain in game; in edge-on ortho views a plane would not hide it, a solid block does
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -50))
    ob = bpy.context.active_object
    ob.name = "_underground"
    ob.scale = (600, 600, 100)
    ob.data.materials.append(gm)
    ob.hide_render = True
    g["occluder"] = ob.name
    emission_glow(sc)
    fig = mannequin()
    cam = bpy.data.objects.new("_cam", bpy.data.cameras.new("_cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.clip_start = 0.05
    cam.data.clip_end = 2000
    return g, fig, cam


GLOW_STRENGTH = 1.0


def emission_glow(sc):
    """Make emissive parts readable under the even studio light (crystal_glow, lamp / screen / LED FX): Godot shows
    them with HDR glow, a flat-lit render just clips them to a bright colour that looks like paint. Bloom only the
    Emission render pass and add it over the image, so lit white surfaces never bloom and non-emissive assets render
    unchanged. Blender 5.x compositor (node group on the scene); skipped silently on an older API."""
    try:
        sc.view_layers[0].use_pass_emit = True
        ng = bpy.data.node_groups.new("_review_comp", "CompositorNodeTree")
        ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        rl = ng.nodes.new("CompositorNodeRLayers")
        gl = ng.nodes.new("CompositorNodeGlare")
        gl.inputs["Type"].default_value = "Bloom"
        gl.inputs["Threshold"].default_value = 0.15
        gl.inputs["Strength"].default_value = GLOW_STRENGTH
        ng.links.new(rl.outputs["Emission"], gl.inputs["Image"])
        mx = ng.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.blend_type = "ADD"
        mx.inputs[0].default_value = 1.0
        ng.links.new(rl.outputs["Image"], mx.inputs[6])
        ng.links.new(gl.outputs["Glare"], mx.inputs[7])
        out = ng.nodes.new("NodeGroupOutput")
        ng.links.new(mx.outputs[2], out.inputs[0])
        sc.compositing_node_group = ng
        sc.render.use_compositing = True
    except (AttributeError, KeyError, TypeError, RuntimeError) as e:
        print("[views] emission glow off:", repr(e))


def mannequin():
    """1.8 m blue figure (legs, torso, arms, head), origin at its feet. Flat colour: clearly not part of an asset."""
    mat = bpy.data.materials.new("_figure")
    mat.use_nodes = True
    b = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (0.08, 0.25, 0.75, 1)
    b.inputs["Roughness"].default_value = 0.6
    parts = []
    for x in (-0.1, 0.1):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.075, depth=0.86, location=(x, 0, 0.43), vertices=12)
        parts.append(bpy.context.active_object)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.19, depth=0.62, location=(0, 0, 1.17), vertices=16)
    parts.append(bpy.context.active_object)
    for x in (-0.25, 0.25):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.05, depth=0.62, location=(x, 0, 1.15), vertices=10)
        parts.append(bpy.context.active_object)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.05, depth=0.08, location=(0, 0, 1.52), vertices=10)
    parts.append(bpy.context.active_object)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.12, location=(0, 0, 1.68), segments=16, ring_count=10)
    parts.append(bpy.context.active_object)
    for p in parts:
        p.data.materials.append(mat)
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    fig = bpy.context.active_object
    fig.name = "_figure"
    return fig


# ----------------------------------------------------------------------------- one asset
def import_glb(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path, disable_bone_shape=True)  # no icosphere bone-shape helper mesh
    new = [o for o in bpy.data.objects if o not in before]
    meshes, colliders = [], 0
    for o in new:
        if o.type == "MESH" and SUFFIX.sub("", o.name).endswith("colonly"):
            colliders += 1
            o.hide_render = True
        elif o.type == "MESH" and not o.hide_get() and not o.hide_render:
            meshes.append(o)
    return new, meshes, colliders


def prepare_materials(meshes, glb=None):
    """Swap library / remapped materials for previews. glb: its path; a C22 masked GLB (<glb>_masks.png / .json)
    gets the wear layers (UV2 renamed to MASK_UV)."""
    names, swapped, kept, emissive = set(), 0, set(), set()
    wear = wear_info(glb) if glb else None
    for o in meshes:
        me = o.data
        if me.color_attributes:
            me.color_attributes.render_color_index = 0
        if wear and len(me.uv_layers) > 1:
            me.uv_layers[1].name = MASK_UV
        for i, m in enumerate(me.materials):
            if m is None:
                continue
            n = SUFFIX.sub("", m.name)
            names.add(n)
            pm = library_material(n, base_color(m), wear)
            if pm:
                me.materials[i] = pm
                swapped += 1
            else:
                kept.add(n)
                if is_emissive(m):
                    emissive.add(n)
    return sorted(names), sorted(kept), sorted(emissive)


def gather_points(meshes):
    import numpy as np
    pts = []
    tris = 0
    dg = bpy.context.evaluated_depsgraph_get()
    for o in meshes:
        me = o.data
        if not me.vertices:
            continue
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        mw = np.array(o.matrix_world)
        pts.append(co @ mw[:3, :3].T + mw[:3, 3])
        me.calc_loop_triangles()
        tris += len(me.loop_triangles)
    del dg
    P = np.concatenate(pts) if pts else np.zeros((1, 3), np.float32)
    return P, tris


def view_dirs():
    a, e = math.radians(35), math.radians(24)
    tq = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    return {
        "front": (Vector((0, -1, 0)), Vector((0, 0, 1))),
        "back": (Vector((0, 1, 0)), Vector((0, 0, 1))),
        "left": (Vector((1, 0, 0)), Vector((0, 0, 1))),    # the asset's own left (it faces -Y)
        "right": (Vector((-1, 0, 0)), Vector((0, 0, 1))),
        "three_quarter": (tq, Vector((0, 0, 1))),
        "top": (Vector((0, 0, 1)), Vector((0, 1, 0))),
    }


def render_asset(glb, panel_dir, ground, fig, cam):
    import numpy as np
    os.makedirs(panel_dir, exist_ok=True)
    new, meshes, colliders = import_glb(glb)
    names, kept, emissive = prepare_materials(meshes, glb)
    P, tris = gather_points(meshes)
    lo, hi = P.min(0), P.max(0)
    size = hi - lo
    lo0 = float(lo[2])
    # building origin = ground level; geometry below it (foundation skirts) is buried in game, so bury it here too.
    # Hanging props (everything below the origin) keep the ground under their lowest point.
    # only buildings: mines are level shells placed in world space, not on a ground origin
    fam = os.path.basename(os.path.dirname(os.path.abspath(glb)))
    buried = fam == "buildings" and float(lo[2]) < -0.05 and float(hi[2]) > 0.5
    gz = 0.0 if buried else float(lo[2])
    ground.location.z = gz - 0.003
    occ = bpy.data.objects[ground["occluder"]]
    occ.hide_render = not buried
    occ.location.z = gz - 0.006 - 50
    if buried:
        keep = P[:, 2] >= gz - 0.01
        P = P[keep] if keep.any() else P
        lo, hi = P.min(0), P.max(0)
        lo[2] = gz
    ctr = (lo + hi) / 2
    big = float(max(size)) >= 1.0
    fig_pts = np.array([[x, y, z] for x in (-0.3, 0.3) for y in (-0.2, 0.2) for z in (0.0, FIG_H)], np.float32)
    sc = bpy.context.scene
    for view, (d, up) in view_dirs().items():
        fwd = -d
        right = fwd.cross(up).normalized()
        upv = right.cross(fwd).normalized()
        R, U, D = np.array(right), np.array(upv), np.array(d)
        rel = P - ctr
        xr = rel @ R
        # figure to the screen-left of the asset, on the ground, centred in depth
        hr = Vector((right.x, right.y, 0))
        show_fig = not (view == "three_quarter" and not big)
        fig.hide_render = not show_fig
        if hr.length < 1e-6:
            hr = Vector((1, 0, 0))
        hr.normalize()
        xr_h = rel @ np.array(hr)
        fpos = Vector(ctr) + hr * (float(xr_h.min()) - 0.55)
        fpos.z = gz
        fig.location = fpos
        fig.rotation_euler = (0, 0, 0)
        pts = P
        if show_fig:
            pts = np.concatenate([P, fig_pts + np.array(fpos)])
        rel = pts - ctr
        xr, yu = rel @ R, rel @ U
        if view == "three_quarter":
            cam.data.type = "PERSP"
            cam.data.lens = 50
            cam.data.sensor_width = 36
            mid = Vector(ctr) + right * float((xr.max() + xr.min()) / 2) + upv * float((yu.max() + yu.min()) / 2)
            rad = float(np.linalg.norm(pts - np.array(mid), axis=1).max())
            half = math.atan(18 / 50)
            dist = rad / math.sin(half) * 1.02
            cam.location = mid + d * dist
        else:
            cam.data.type = "ORTHO"
            w, h = float(xr.max() - xr.min()), float(yu.max() - yu.min())
            cam.data.ortho_scale = max(w, h, 0.2) * 1.08
            mid = Vector(ctr) + right * float((xr.max() + xr.min()) / 2) + upv * float((yu.max() + yu.min()) / 2)
            depth = float(np.abs(rel @ D).max())
            cam.location = mid + d * (depth + 400)  # outside the 600 m ground block (rays must not start inside it)
        cam.rotation_euler = fwd.to_track_quat("-Z", "Y").to_euler() if view != "top" else (0, 0, 0)
        sc.render.filepath = os.path.join(panel_dir, view + ".png")
        bpy.ops.render.render(write_still=True)
    gsize = [float(size[0]), float(size[2]), float(size[1])]  # Godot x, y (up), z (length)
    stats = {"glb": glb, "tris": int(tris), "size": [round(s, 3) for s in gsize], "materials": names,
             "kept_materials": kept, "emissive": emissive, "meshes": len(meshes), "colliders": colliders,
             "min_z": round(lo0, 3), "buried_below_origin": buried, "views": list(VIEWS)}
    json.dump(stats, open(os.path.join(panel_dir, "stats.json"), "w"), indent=1)
    # clean up
    for o in new:
        bpy.data.objects.remove(o, do_unlink=True)
    for blk in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.armatures):
        for x in list(blk):
            if x.users == 0:
                blk.remove(x)
    return stats


def batch(list_file, res):
    ground, fig, cam = studio(res)
    # keep the preview materials alive between assets (users == 0 would purge them)
    jobs = [ln.rstrip("\n").split("\t") for ln in open(list_file, encoding="utf-8") if ln.strip()]
    for i, (glb, pdir) in enumerate(jobs):
        try:
            s = render_asset(glb, pdir, ground, fig, cam)
            print(f"[views] {i + 1}/{len(jobs)} {os.path.basename(glb)} tris={s['tris']}", flush=True)
        except Exception as e:  # one broken GLB must not stop the batch
            import traceback
            traceback.print_exc()
            os.makedirs(pdir, exist_ok=True)
            json.dump({"glb": glb, "error": repr(e)}, open(os.path.join(pdir, "stats.json"), "w"))
            print(f"[views] ERROR {glb}: {e!r}", flush=True)


# ----------------------------------------------------------------------------- legacy skeleton shots
def legacy(args):
    glb = os.path.join(ROOT, "godot", "assets", "gen", "skeleton", "skeleton.glb")
    prefix = ""
    i = 0
    while i < len(args):
        if args[i] == "--prefix":
            prefix = args[i + 1]
            i += 1
        else:
            glb = os.path.abspath(args[i])
        i += 1
    os.makedirs(OUT, exist_ok=True)
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.ops.import_scene.gltf(filepath=glb)
    for m in bpy.data.materials:
        if m.node_tree:
            b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if b:
                m.diffuse_color = b.inputs["Base Color"].default_value
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.render.resolution_x = sc.render.resolution_y = 512
    sh = sc.display.shading
    sh.light, sh.color_type, sh.show_cavity, sh.cavity_type = "STUDIO", "MATERIAL", True, "BOTH"
    sh.show_shadows, sh.show_specular_highlight = True, False
    w = bpy.data.worlds.new("W")
    sc.world = w
    w.color = (0.18, 0.24, 0.32)
    bpy.ops.mesh.primitive_plane_add(size=4, location=(0, 0, 0))
    g = bpy.context.active_object
    gm = bpy.data.materials.new("Ground")
    gm.diffuse_color = (0.25, 0.3, 0.27, 1)
    g.data.materials.append(gm)

    def shoot(name, loc, target, lens=50, ortho=None):
        cd = bpy.data.cameras.new(name)
        if ortho:
            cd.type, cd.ortho_scale = "ORTHO", ortho
        cd.lens = lens
        cam = bpy.data.objects.new(name, cd)
        sc.collection.objects.link(cam)
        cam.location = Vector(loc)
        cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        sc.camera = cam
        sc.render.filepath = os.path.join(OUT, name + ".png")
        bpy.ops.render.render(write_still=True)
        print(f"[render] {sc.render.filepath}")

    c = (0, 0, 0.9)
    a = math.radians(35)
    shoot(prefix + "front", (0, -6, 0.95), c, ortho=2.0)
    shoot(prefix + "side", (6, 0, 0.95), c, ortho=2.0)
    shoot(prefix + "three_quarter", (3.2 * math.sin(a), -3.2 * math.cos(a), 1.5), (0, 0, 0.95), lens=40)
    shoot(prefix + "back", (0, 6, 0.95), c, ortho=2.0)
    shoot(prefix + "face", (0.25, -1.2, 1.68), (0, 0, 1.6), lens=60)
    shoot(prefix + "far6m", (6 * math.sin(a), -6 * math.cos(a), 2.2), (0, 0, 0.9), lens=35)


def main():
    a = argv()
    if "--list" in a:
        res = int(a[a.index("--res") + 1]) if "--res" in a else 384
        batch(a[a.index("--list") + 1], res)
    else:
        legacy(a)


main()
