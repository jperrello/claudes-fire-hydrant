"""Build the material library (contract C12). Plain Python (numpy + PIL), no Blender, no Godot.

Usage (repo root):  python -m assetgen.matlib.build [--force]
Writes godot/assets/gen/matlib/:
  tex/                 surfaces (CC0 scans via cc0.py, procedural fallbacks), detail / macro / grime maps,
                       ground decals (gdecal_*.png), the prop atlas (kit_albedo.png RGBA, kit_orm.png)
  *.tres               ShaderMaterials: kit_atlas, kit_cutout, surf_<variant>{,_world,_tri}
  matlib.json          manifest: atlas grid + region rects (sticky across rebuilds), materials, surfaces
  tex/*.import         import presets (VRAM compressed, mipmaps, normal-map flag)
Idempotent and safe to run from several lanes at once (lock file).
"""
from __future__ import annotations

import json
import zlib
import os
import sys
import time

import numpy as np
from PIL import Image

from . import cc0, registry as R, texgen as tg

TEX = os.path.join(R.GEN_DIR, "tex")
LOCK = os.path.join(R.GEN_DIR, ".build.lock")


# ----------------------------------------------------------------------------- shared maps
def build_shared(force):
    p = os.path.join(TEX, "detail_albedo.png")
    if os.path.exists(p) and not force:
        return
    rng = np.random.default_rng(5)
    s = 512
    grit = 0.6 * tg.value_noise(s, 128, rng) + 0.4 * tg.value_noise(s, 256, rng)
    pits = (tg.value_noise(s, 96, rng) > 0.8).astype(float)
    h = grit - 0.6 * pits
    tg.save_png(p, np.repeat((0.5 + 0.22 * (h - h.mean()))[..., None], 3, -1))
    tg.save_png(os.path.join(TEX, "detail_normal.png"), tg.normal_from_height(tg.stretch(h), 3.0))
    m = tg.stretch(tg.fbm(512, 2, 6, np.random.default_rng(9)))
    tg.save_png(os.path.join(TEX, "macro.png"), np.repeat(m[..., None], 3, -1))
    g = tg.grime_tile(512, np.random.default_rng(13))
    tg.save_png(os.path.join(TEX, "grime.png"), np.repeat(g[..., None], 3, -1))
    print("[matlib] shared detail / macro / grime maps")


DETAIL_VER = "m-jd-1"   # bump to regenerate detail_normal.png


def build_detail_normal(force):
    """M-JD (C23 normal bands): the shared detail normal was value noise at 128 + 256 cells minus pits: a narrow
    2-6 mm bump ("stucco") stacked on every scan. Now: isotropic red noise (height PSD ~ f^-4 = equal slope variance
    per octave) high-passed at 128 c/m (7.8 mm), so it only continues a spectrum above the scans' resolution; its
    per-variant weight (detail_normal_k) is derived from each scan by conform.detail_weight."""
    p = os.path.join(TEX, "detail_normal.png")
    stamp = os.path.join(R.GEN_DIR, ".detail_normal.ver")
    if os.path.exists(p) and not force and os.path.exists(stamp) and open(stamp).read().strip() == DETAIL_VER:
        return
    s = 512
    lo = 128.0 * 0.6                     # cycles per 0.6 m tile
    h = tg.spectral_noise(s, np.random.default_rng(5), beta=4.0, lo=lo)
    n = tg.normal_from_height(h, 1.0) * 2 - 1
    n[..., :2] *= 0.25 / max(float(n[..., :2].std()), 1e-6)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    tg.save_png(p, n * 0.5 + 0.5)
    with open(stamp, "w") as f:
        f.write(DETAIL_VER)
    print("[matlib] shared detail normal (red noise > 128 c/m)")


def build_wear(force):
    """C22: wear-mask breakup map (RGBA data, see texgen.wear_noise)."""
    p = os.path.join(TEX, "wear_noise.png")
    if os.path.exists(p) and not force:
        return
    tg.save_png(p, tg.wear_noise(512, np.random.default_rng(22)))
    print("[matlib] C22 wear_noise map")


def build_surfaces(force):
    cc0.main(["--force"] if force else [])
    for name in R.SURFACES:
        if name in cc0.SETS:
            continue
        p = os.path.join(TEX, f"{name}_albedo.jpg")
        if os.path.exists(p) and not force:
            continue
        alb, orm, nrm = tg.SURFACE_GEN[name](R.SURFACE_PX, np.random.default_rng(zlib.crc32(name.encode())))
        from .conform import conform   # C23 J1: binary metal, 30-240 sRGB for every variant
        a8, o8 = conform(name, tg.to_u8(alb), tg.to_u8(orm))
        Image.fromarray(a8).save(p, quality=92)
        Image.fromarray(o8).save(os.path.join(TEX, f"{name}_orm.jpg"), quality=92, subsampling=0)
        from .conform import shape_normal   # reference equaliser (j1-closeout)
        n8 = shape_normal(name, tg.to_u8(nrm)[..., :3], R.SURFACES[name][0])
        Image.fromarray(n8).save(os.path.join(TEX, f"{name}_normal.jpg"), quality=95)
        print(f"[matlib] {name:14s} <- procedural")


def build_ground_decals(force):
    for i, kind in enumerate(R.GROUND_DECALS):
        p = os.path.join(TEX, f"gdecal_{kind}.png")
        if os.path.exists(p) and not force:
            continue
        if kind in cc0.DECAL_SETS:
            cc0.process_decal(kind, cc0.DECAL_SETS[kind], p, R.GROUND_DECAL_PX)
            continue
        size = R.GROUND_DECAL_SIZE.get(kind, R.GROUND_DECAL_PX)
        tg.save_png(p, tg.gdecal(kind, size, np.random.default_rng(100 + i)))
        print(f"[matlib] ground decal {kind}")


# ----------------------------------------------------------------------------- atlas
def grid_rect():
    c = R.GRID_CELL
    return [0, 0, c * len(R.GRID_ROUGH), c * len(R.GRID_METAL)]


def allocate(regions: dict, old: dict) -> dict:
    """Sticky allocation: keep each region's old rect if its size is unchanged, first-fit the rest."""
    A, G = R.ATLAS_SIZE, R.ALLOC
    occ = np.zeros((A // G, A // G), bool)

    def mark(x, y, w, h):
        occ[y // G:(y + h + G - 1) // G, x // G:(x + w + G - 1) // G] = True

    gx, gy, gw, gh = grid_rect()
    mark(gx, gy, gw + R.PAD, gh + R.PAD)
    rects = {}
    for name, spec in regions.items():
        w, h = spec["px"]
        o = old.get(name)
        if o and o[2] == w and o[3] == h:
            rects[name] = o
            mark(o[0] - R.PAD, o[1] - R.PAD, w + 2 * R.PAD, h + 2 * R.PAD)
    for name, spec in regions.items():
        if name in rects:
            continue
        w, h = spec["px"]
        cw, ch = (w + 2 * R.PAD + G - 1) // G, (h + 2 * R.PAD + G - 1) // G
        for cy in range(0, A // G - ch + 1):
            row = occ[cy:cy + ch]
            for cx in range(0, A // G - cw + 1):
                if not row[:, cx:cx + cw].any():
                    occ[cy:cy + ch, cx:cx + cw] = True
                    rects[name] = [cx * G + R.PAD, cy * G + R.PAD, w, h]
                    break
            if name in rects:
                break
        if name not in rects:
            raise RuntimeError(f"atlas full: no room for region '{name}' {w}x{h}")
    return rects


SDF_SPREAD = 6.0   # px: kit_cutout alpha = signed distance to the 0.5 contour, 0.5 +- spread (M-HP, lane wear)


def _sdf_alpha(a):
    """Cutout alpha -> signed distance field with the SAME 0.5 contour (shapes unchanged under the 0.5 scissor):
    crisp edges when magnified (0.5 m close-ups), fwidth-antialiased in kit.gdshaderinc, and erodable by wear."""
    from scipy.ndimage import distance_transform_edt
    inside = a >= 0.5
    if inside.all() or not inside.any():
        return a
    d = distance_transform_edt(inside) - distance_transform_edt(~inside)   # + inside, - outside (px)
    d = np.where(inside, d - 0.5, d + 0.5)
    return np.clip(0.5 + d / (2.0 * SDF_SPREAD), 0.0, 1.0).astype(np.float32)


RELIEF_PX = 8.0    # kit_orm alpha = 0.5 + height_px / (2 * RELIEF_PX): region relief, in atlas texels


def _relief(spec, a, img):
    """Height (atlas px) of a region for kit.gdshaderinc's relief normal (M-HP): spec `relief` (px, + raised /
    - engraved; default 1.0 = stencil paint thickness for alpha regions, 0 for opaque ones), `relief_from`
    ("alpha": the shape from the alpha's signed distance, soft 3 px shoulder; "lum": brightness = height, for cast /
    embossed badges and plates). None = flat."""
    rel = float(spec.get("relief", 1.0 if spec.get("alpha") else 0.0))
    if rel == 0.0:
        return None
    src = spec.get("relief_from", "alpha" if spec.get("alpha") else "lum")
    if src == "alpha":
        from scipy.ndimage import distance_transform_edt
        inside = a >= 0.5
        if inside.all() or not inside.any():
            return None
        d = distance_transform_edt(inside) - distance_transform_edt(~inside)
        t = np.clip((d + 1.5) / 3.0, 0.0, 1.0)
        return rel * t * t * (3 - 2 * t)
    from scipy.ndimage import gaussian_filter
    lum = img[..., :3] @ np.array([0.299, 0.587, 0.114], np.float32)
    lum = gaussian_filter(lum, 0.8)
    return rel * np.clip((lum - np.median(lum)) / (lum.std() * 2.0 + 1e-6), -1.0, 1.0)


def build_atlas(regions: dict, rects: dict):
    A = R.ATLAS_SIZE
    alb = np.ones((A, A, 4), np.float32)
    orm = np.ones((A, A, 4), np.float32)
    orm[..., 1] = 0.8
    orm[..., 2] = 0.0
    orm[..., 3] = 0.5          # relief height: flat
    c = R.GRID_CELL
    for j, metal in enumerate(R.GRID_METAL):
        for i, rough in enumerate(R.GRID_ROUGH):
            orm[j * c:(j + 1) * c, i * c:(i + 1) * c] = (1.0, rough, metal, 0.5)
    for name, spec in regions.items():
        x, y, w, h = rects[name]
        img = np.asarray(tg.region_image(spec, np.random.default_rng(zlib.crc32(name.encode()))),
                         np.float32) / 255.0
        a = img[..., 3].copy()
        hpx = _relief(spec, a, img)
        if (a < 0.5).any() and (a >= 0.5).any():  # bleed colour under transparent texels (no dark mip fringes)
            img[a < 0.5, :3] = img[a >= 0.5, :3].mean(axis=0)
        if spec.get("alpha"):
            img[..., 3] = _sdf_alpha(a)
        P = R.PAD
        pad = np.pad(img, ((P, P), (P, P), (0, 0)), mode="edge")
        alb[y - P:y + h + P, x - P:x + w + P] = pad
        orm[y - P:y + h + P, x - P:x + w + P] = (1.0, spec.get("rough", 0.6), spec.get("metal", 0.0), 0.5)
        if hpx is not None:
            hh = 0.5 + np.clip(hpx, -RELIEF_PX, RELIEF_PX) / (2 * RELIEF_PX)
            orm[y - P:y + h + P, x - P:x + w + P, 3] = np.pad(hh, ((P, P), (P, P)), mode="edge")
    Image.fromarray(tg.to_u8(alb), "RGBA").save(os.path.join(TEX, "kit_albedo.png"), optimize=True)
    Image.fromarray(tg.to_u8(orm), "RGBA").save(os.path.join(TEX, "kit_orm.png"), optimize=True)
    print(f"[matlib] atlas {A}x{A}: grid {len(R.GRID_ROUGH)}x{len(R.GRID_METAL)} + {len(regions)} regions")


# ----------------------------------------------------------------------------- godot resources
def _fmt(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(float(v))
    if isinstance(v, str) and v.startswith("#"):
        r, g, b = tg.hex_rgb(v)
        return f"Color({r:.4f}, {g:.4f}, {b:.4f}, 1)"
    if isinstance(v, (tuple, list)) and len(v) == 2:
        return f"Vector2({float(v[0])}, {float(v[1])})"
    raise TypeError(v)


def write_tres(name: str, shader: str, textures: dict, params: dict):
    lines = []
    ext = [("Shader", R.RES_CORE + shader)] + [("Texture2D", R.RES_GEN + "tex/" + f) for f in textures.values()]
    lines.append(f'[gd_resource type="ShaderMaterial" load_steps={len(ext) + 1} format=3]\n')
    for i, (t, p) in enumerate(ext, 1):
        lines.append(f'[ext_resource type="{t}" path="{p}" id="{i}"]')
    lines += ["", "[resource]", f'resource_name = "{name}"', 'shader = ExtResource("1")']
    for i, k in enumerate(textures, 2):
        lines.append(f'shader_parameter/{k} = ExtResource("{i}")')
    for k, v in params.items():
        lines.append(f"shader_parameter/{k} = {_fmt(v)}")
    with open(os.path.join(R.GEN_DIR, name + ".tres"), "w", newline="\n") as f:
        f.write("\n".join(lines) + "\n")


def write_materials(consts=None):
    consts = consts or {}
    shared = {"detail_albedo": "detail_albedo.png", "detail_normal": "detail_normal.png", "macro_tex": "macro.png"}
    for variant, (surf, params) in R.VARIANTS.items():
        tile, mapping = R.SURFACES[surf]
        tex = {"albedo_tex": f"{surf}_albedo.jpg", "orm_tex": f"{surf}_orm.jpg",
               "normal_tex": f"{surf}_normal.jpg", **shared}
        p = {"tile_m": params.get("tile_m", tile)}
        if variant not in R.VARIANT_SHADER:   # M-JD: roughness-spread pivot, derived detail weight / normal strength
            p.update(consts.get(variant, {}))
        for k in ("tint", "dirt_color", "albedo_mul", "dirt", "wet", "wear", "rough_mul", "metal_mul", "normal_strength", "macro_strength",
                  "detail_strength", "detail_normal_k", "rough_spread", "fresnel_k", "reflect", "thickness", "edge_tint", "depth_m", "core_dark", "fade", "emission", "emission_mask", "glass_alpha", "fluid_alpha", "flow"):
            if k in params:
                p[k] = params[k]
        hex_ = mapping == "hex"
        shaders = (("", "surface_hex" if hex_ else "surface"),
                   ("_world", "surface_world_hex" if hex_ else "surface_world"),
                   ("_tri", "surface_triplanar"))
        if variant in R.VARIANT_SHADER:
            b = R.VARIANT_SHADER[variant]
            shaders = (("", b), ("_world", b + "_tri"), ("_tri", b + "_tri"))
        for suffix, shader in shaders:
            write_tres(R.surface_material(variant) + suffix, shader + ".gdshader", tex, p)
    kit_tex = {"atlas_albedo": "kit_albedo.png", "atlas_orm": "kit_orm.png", "grime_tex": "grime.png"}
    write_tres("kit_atlas", "kit.gdshader", kit_tex, {})
    write_tres("kit_cutout", "kit_cutout.gdshader", kit_tex, {})


IMPORT = """[remap]

importer="texture"
type="CompressedTexture2D"

[params]

compress/mode=2
compress/high_quality=false
compress/lossy_quality=0.7
compress/hdr_compression=1
compress/normal_map={normal}
compress/channel_pack=0
mipmaps/generate=true
mipmaps/limit=-1
roughness/mode=0
process/fix_alpha_border=true
process/premult_alpha=false
process/normal_map_invert_y=false
process/hdr_as_srgb=false
process/size_limit=0
detect_3d/compress_to=0
"""


def write_imports():
    """VRAM-compressed + mipmapped presets. Godot keeps [params] and fills in the rest on import."""
    for f in os.listdir(TEX):
        if not f.lower().endswith((".png", ".jpg")):
            continue
        p = os.path.join(TEX, f + ".import")
        normal = 1 if "_normal." in f else 2
        body = IMPORT.format(normal=normal)
        data_rgba = f in ("wear_noise.png", "kit_orm.png")  # C22: RGBA data (alpha = specks): never bleed RGB into alpha-0 texels
        if data_rgba:
            body = body.replace("fix_alpha_border=true", "fix_alpha_border=false").replace(
                "high_quality=false", "high_quality=true")
        if os.path.exists(p):
            txt = open(p).read()
            if "compress/mode=2" in txt and f"compress/normal_map={normal}" in txt and (
                    not data_rgba or "fix_alpha_border=false" in txt):
                continue
        with open(p, "w", newline="\n") as fh:
            fh.write(body)


# ----------------------------------------------------------------------------- main
def build(force=False):
    os.makedirs(TEX, exist_ok=True)
    old = {}
    if os.path.exists(R.MANIFEST):
        old = json.load(open(R.MANIFEST)).get("atlas", {}).get("regions", {})
        old = {k: v["rect"] for k, v in old.items()}
    regions = R.load_regions()
    rects = allocate(regions, old)
    build_shared(force)
    build_detail_normal(force)
    build_wear(force)
    build_surfaces(force)
    build_ground_decals(force)
    build_atlas(regions, rects)
    from .conform import variant_constants
    consts = variant_constants(TEX, R.VARIANTS, R.SURFACES)
    write_materials(consts)
    write_imports()
    means = {}
    for surf in R.SURFACES:
        a = np.asarray(Image.open(os.path.join(TEX, f"{surf}_albedo.jpg")).convert("RGB").resize((64, 64)),
                       np.float64) / 255.0
        lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
        means[surf] = [round(float(v), 5) for v in lin.reshape(-1, 3).mean(0)]
    # remap/*.tres are written by the Godot import hook and referenced by imported legacy GLBs. Only wipe them
    # when their inputs change (table, bases, texture means); wiping on every build broke legacy GLBs for
    # every lane that ran the build (dnorth, M-V2). After a wipe: import_hook --reimport + godot --import.
    remap_dir = os.path.join(R.GEN_DIR, "remap")
    stamp_key = json.dumps([R.REMAP, R.REMAP_BASE, {s: means[s] for s in R.REMAP_BASE},
                            {v: R.VARIANTS[v] for v in R.REMAP_BASE.values()}], sort_keys=True)
    stamp = os.path.join(remap_dir, "inputs.stamp")
    old_key = open(stamp).read() if os.path.exists(stamp) else None
    if old_key != stamp_key:
        if os.path.isdir(remap_dir) and old_key is not None:
            for f in os.listdir(remap_dir):
                if f.endswith(".tres"):
                    os.remove(os.path.join(remap_dir, f))
            print("[matlib] remap inputs changed: remap/*.tres cleared; run `python -m assetgen.matlib.import_hook "
                  "--reimport` then godot --import")
        os.makedirs(remap_dir, exist_ok=True)
        with open(stamp, "w", newline="\n") as f:
            f.write(stamp_key)
    man = {
        "contract": "C12+C20",
        "atlas": {
            "size": R.ATLAS_SIZE,
            "grid": {"rect": grid_rect(), "cell": R.GRID_CELL, "rough": R.GRID_ROUGH, "metal": R.GRID_METAL},
            "regions": {n: {"rect": rects[n], "alpha": bool(regions[n].get("alpha"))} for n in regions},
        },
        "kit_materials": list(R.KIT_MATERIALS),
        "surfaces": {s: {"tile_m": t, "mapping": m, "mean_linear": means[s]} for s, (t, m) in R.SURFACES.items()},
        "remap": {n: {"surface": sf, "base": R.surface_material(R.REMAP_BASE[sf]) + "_tri"} for n, sf in R.REMAP.items()},
        "variants": {v: {"surface": s, **({"detail_normal_k": 0.0} if v in R.VARIANT_SHADER else consts.get(v, {})), **p}
                     for v, (s, p) in R.VARIANTS.items()},
        "fx_variants": sorted(R.FX_VARIANTS),
        "mappings": list(R.MAPPINGS),
        "materials": R.all_material_names(),
        "ground_decals": R.GROUND_DECALS,
        "ground_decal_px": {k: list(R.GROUND_DECAL_SIZE.get(k, (R.GROUND_DECAL_PX, R.GROUND_DECAL_PX)))
                            for k in R.GROUND_DECALS},
    }
    with open(R.MANIFEST, "w", newline="\n") as f:
        json.dump(man, f, indent=1)
    print(f"[matlib] {len(man['materials'])} materials, manifest -> {R.MANIFEST}")


def main():
    os.makedirs(R.GEN_DIR, exist_ok=True)
    for _ in range(120):  # other lanes may be building: wait for the lock
        try:
            fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            break
        except FileExistsError:
            if time.time() - os.path.getmtime(LOCK) > 600:
                os.remove(LOCK)  # stale
            time.sleep(1)
    else:
        sys.exit("[matlib] lock held too long: " + LOCK)
    try:
        build("--force" in sys.argv[1:])
    finally:
        os.close(fd)
        os.remove(LOCK)


if __name__ == "__main__":
    main()
