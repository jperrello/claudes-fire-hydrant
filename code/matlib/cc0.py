"""Scanned CC0 texture sets (ambientCG, https://ambientcg.com, licence CC0 1.0: no attribution required).

Pinned asset ids -> processed maps in godot/assets/gen/matlib/tex/:
  <surface>_albedo.jpg (sRGB colour), <surface>_normal.jpg (OpenGL), <surface>_orm.jpg (R AO, G roughness, B metal)
Downloads are cached in assetgen/matlib/_cache/ (git-ignored); only processed maps are committed.
Usage (repo root): python -m assetgen.matlib.cc0 [--force]
"""
from __future__ import annotations

import io
import os
import subprocess
import sys
import zipfile

import numpy as np
from PIL import Image

from .registry import GEN_DIR, HERE

# surface name -> ambientCG asset id (chosen 2026-12-16 from a preview sheet; see godot/labs/material_lab)
SETS = {
    "rock": "Rock035",            # dark wet basalt: canyon walls
    "rock_strata": "Rock030",     # layered grey rock: strata bands, ledges
    "asphalt": "Asphalt031",
    "dirt": "Ground110",          # dark rubble dirt
    "gravel": "Gravel043",
    "concrete": "Concrete034",
    "brick": "Bricks097",         # old dirty red brick
    "corrugated": "CorrugatedSteel005",
    "painted_metal": "Metal064",  # chipped paint over rust
    "rust_metal": "Rust009",
    "metal_plate": "DiamondPlate008C",
    "wood_planks": "Planks037A",
    # M-V2 (C13), chosen 2026-12-16 from preview sheets (godot/labs/material_lab/results/2026-12-16-v2/)
    "siding": "WoodSiding009",        # painted (cream) wood lap siding: light base, recolour with tint / vary
    "grass_dry": "Ground013",         # dry dead grass over dirt: suburb lawns gone to seed
    "asphalt_cracked": "Asphalt026A", # alligator-cracked asphalt: crater loop (+ ash via dirt_color)
    "lab_tiles": "Tiles040",          # light speckled vinyl floor tiles (0.3 m): underground labs
    "paint": "PaintedMetal012",       # white paint over steel, grey bare-metal chips, ~no rust: tint to any colour
    # M-SE (C20), chosen 2026-12-17 from preview sheets (godot/labs/material_lab/results/2026-12-17-se/)
    "plastic": "Plastic004",          # scuffed moulded plastic; POST relights it to near-white (colour = tint)
    "rubber": "Rubber004",            # dark worn rubber, fine grain
    "steel": "Metal055A",             # light brushed / scuffed bare steel (metal 1: damp with metal_mul)
    "leather": "Leather033A",         # worn scuffed leather; POST lifts it to a light warm base (colour = tint)
    "fabric": "Fabric048",            # white quilted nylon (sleeping bags, bedrolls, padding)
    "bark": "Bark002",                # deep vertical furrows, grey-brown (nature request)
    "bark_bleached": "Bark002",       # same scan relit pale grey (POST): dead / bleached trunks
    "paint_clean_hd": "PaintedMetal012",  # M-HP hero: 2560 px over 1.6 m + orange peel / brush normal (paint_clean_hd)
    "siding_hd": "WoodSiding009",     # M-HP hero variant: same scan from the 4K set at 2560 px (1600 px/m)
    "paint_clean": "PaintedMetal012",  # C22 (M-HP): same scan, every chip healed: wear comes from the masks
    "cardboard": "Cardboard003",      # kraft corrugated board with torn patches (lab request)
}
# Ground decals made from scans (Color + Opacity) instead of texgen: kind -> ambientCG id
DECAL_SETS = {
    "leaves": "ScatteredLeaves004",   # round pile of dry leaves (alpha from the Opacity map)
}
RES = "1K-JPG"
SIZE = 1024
# hi-res hero surfaces (M-HP): surface -> (ambientCG resolution set, px). Same tile as the base surface, more px/m.
HIRES = {"siding_hd": ("4K-JPG", 2560), "paint_clean_hd": ("4K-JPG", 2560),
         # M-JD (C23 J1 density >= 512 px/m, lane library): 2K sets for the big-feature surfaces
         "rock": ("2K-JPG", 2048), "rock_strata": ("2K-JPG", 2048), "asphalt_cracked": ("2K-JPG", 2048),
         "lab_tiles": ("2K-JPG", 2048)}
CACHE = os.path.join(HERE, "_cache")
TEX = os.path.join(GEN_DIR, "tex")


def _download(asset: str, res: str = RES) -> bytes:
    path = os.path.join(CACHE, f"{asset}_{res}.zip")
    if not os.path.exists(path):
        os.makedirs(CACHE, exist_ok=True)
        url = f"https://ambientcg.com/get?file={asset}_{res}.zip"
        # curl: ambientCG's CDN refuses Python's default user agent
        subprocess.run(["curl", "-sS", "-L", "-m", "300", "-o", path, url], check=True)
    with open(path, "rb") as f:
        return f.read()


def _map(z: zipfile.ZipFile, asset: str, kind: str, size: int = SIZE):
    for n in z.namelist():
        if n.endswith(f"_{kind}.jpg") or n.endswith(f"_{kind}.png"):
            im = Image.open(io.BytesIO(z.read(n)))
            return im.resize((size, size), Image.LANCZOS) if im.size != (size, size) else im
    return None


def process(surface: str, asset: str, force: bool = False) -> None:
    out = os.path.join(TEX, f"{surface}_albedo.jpg")
    if os.path.exists(out) and not force:
        return
    res, size = HIRES.get(surface, (RES, SIZE))
    z = zipfile.ZipFile(io.BytesIO(_download(asset, res)))
    col = _map(z, asset, "Color", size)
    nrm = _map(z, asset, "NormalGL", size)
    if col is None or nrm is None:
        raise RuntimeError(f"{asset}: missing Color / NormalGL map in {z.namelist()}")
    rough = _map(z, asset, "Roughness", size)
    ao = _map(z, asset, "AmbientOcclusion", size)
    metal = _map(z, asset, "Metalness", size)

    def ch(im, default):
        return np.asarray(im.convert("L")) if im is not None else np.full((size, size), default, np.uint8)

    orm = np.dstack([ch(ao, 255), ch(rough, 200), ch(metal, 0)])
    if surface in POST:
        col, nrm, orm = POST[surface](col, nrm, orm)
    from .conform import conform   # C23 J1: binary metal, metal reflectance, 30-240 sRGB for every variant
    c8, orm = conform(surface, np.asarray(col.convert("RGB")), orm)
    col = Image.fromarray(c8)
    from .conform import shape_normal   # high-pass + reference equaliser (j1-closeout)
    from .registry import SURFACES
    nrm = Image.fromarray(shape_normal(surface, np.asarray(nrm.convert("RGB")), SURFACES[surface][0]))
    os.makedirs(TEX, exist_ok=True)
    col.convert("RGB").save(out, quality=90)
    nrm.convert("RGB").save(os.path.join(TEX, f"{surface}_normal.jpg"), quality=95)
    Image.fromarray(orm).save(os.path.join(TEX, f"{surface}_orm.jpg"), quality=92, subsampling=0)  # 4:4:4: no metal bleed (M-JD)
    print(f"[cc0] {surface:14s} <- {asset}")


def _heal_chips(col, nrm, orm, keep=0.32, seed=7):
    """Lightly worn paint from a chipped-paint scan: keep the bare-metal chips only inside clustered low-frequency
    patches (~`keep` of the area, like worn edges / scuffed zones) and repaint the rest with the paint's own colour,
    roughness and a flat normal. Tileable (wrapped noise), deterministic."""
    from . import texgen as tg
    c = np.asarray(col.convert("RGB"), np.float32)
    n = np.asarray(nrm.convert("RGB"), np.float32)
    o = orm.astype(np.float32)
    chip = o[..., 2] > 96                                   # bare steel = metal
    paint = ~chip
    zone = tg.stretch(tg.fbm(c.shape[0], 3, 4, np.random.default_rng(seed)))
    zone = np.clip((zone - (1.0 - keep)) / 0.08, 0, 1)      # 1 = keep chips here
    k = (chip * (1.0 - zone))[..., None]                    # chip pixels to heal
    c = c * (1 - k) + c[paint].mean(0) * k
    n = n * (1 - k) + np.array([128, 128, 255], np.float32) * k
    o = o * (1 - k) + np.array([255, o[..., 1][paint].mean(), 0], np.float32) * k
    return (Image.fromarray(c.clip(0, 255).astype(np.uint8)), Image.fromarray(n.clip(0, 255).astype(np.uint8)),
            o.clip(0, 255).astype(np.uint8))


def _clean_paint(col, nrm, orm):
    """C22 paint_clean: every chip AND every rust / dirt spot healed (pixels darker than 85 % of the paint mean or
    clearly saturated, grown by a few px and feathered): only the paint's orange-peel, fine scratches and roughness
    variation remain. Placed wear comes from the asset's baked masks."""
    from PIL import ImageFilter
    col, nrm, orm = _heal_chips(col, nrm, orm, keep=0.0)
    c = np.asarray(col, np.float32)
    n = np.asarray(nrm, np.float32)
    o = orm.astype(np.float32)
    lum = c @ np.array([0.299, 0.587, 0.114], np.float32)
    sat = (c.max(-1) - c.min(-1)) / np.maximum(c.max(-1), 1.0)
    spot = ((lum < np.median(lum) * 0.85) | (sat > 0.12)).astype(np.uint8) * 255
    k = c.shape[0] / 1024.0                                   # filters scale with the map size (hi-res sets)
    m = Image.fromarray(spot).filter(ImageFilter.MaxFilter(int(round(7 * k)) | 1)).filter(ImageFilter.GaussianBlur(3 * k))
    k = (np.asarray(m, np.float32) / 255.0)[..., None]
    good = k[..., 0] < 0.05
    c = c * (1 - k) + c[good].mean(0) * k
    n = n * (1 - k) + np.array([128, 128, 255], np.float32) * k
    o = o * (1 - k) + o[good].mean(0) * k
    return (Image.fromarray(c.clip(0, 255).astype(np.uint8)), Image.fromarray(n.clip(0, 255).astype(np.uint8)),
            o.clip(0, 255).astype(np.uint8))


PEEL_SLOPE_STD = 0.012


def _clean_paint_hd(col, nrm, orm):
    """paint_clean at 2560 px (1600 px/m over 1.6 m) + fine sprayed-paint structure in the normal: orange peel
    (isotropic bumps ~2-4 mm) and faint horizontal brush / runs (~1 mm across, long along U), so painted steel holds
    up at 0.2-0.5 m. Roughness gets the same structure faintly (gloss varies with the peel)."""
    from . import texgen as tg
    col, nrm, orm = _clean_paint(col, nrm, orm)
    s = col.size[0]
    rng = np.random.default_rng(1600)
    # M-JD (C23 normal bands): the old peel (beta 2.2, 3-6 px = 2-4 mm, xy std 0.06 = 2x the scan) stacked in the same
    # 2-6 mm band as the shared detail normal ("hammered paint"). Real orange peel is a low, long wave (~5-15 mm):
    # red-noise band 8-24 px (5-15 mm at 1600 px/m), scaled to a fixed slope std so it sits on the scan's spectrum.
    peel = tg.spectral_noise(s, rng, beta=3.0, lo=s / 24.0, hi=s / 8.0)
    brush = tg.spectral_noise(s, rng, beta=1.0, lo=s / 2.5, hi=s / 1.6)          # fine grain
    brush = np.asarray(
        Image.fromarray((brush * 255).astype(np.uint8)).resize((s // 24, s), Image.BILINEAR).resize((s, s), Image.BILINEAR),
        np.float32) / 255.0                                                     # stretched along U: brush marks
    h = 0.85 * peel + 0.15 * brush
    dn = tg.normal_from_height(h, 1.0) * 2 - 1
    dn[..., :2] *= PEEL_SLOPE_STD / max(float(dn[..., :2].std()), 1e-6)      # xy std PEEL_SLOPE_STD (scan: ~0.03)
    base = np.asarray(nrm.convert("RGB"), np.float32) / 127.5 - 1
    m = np.concatenate([base[..., :2] + dn[..., :2], base[..., 2:] * dn[..., 2:]], -1)
    m /= np.linalg.norm(m, axis=-1, keepdims=True)
    nrm = Image.fromarray(((m * 0.5 + 0.5) * 255).clip(0, 255).astype(np.uint8))
    o = orm.astype(np.float32)
    o[..., 1] = np.clip(o[..., 1] * (0.92 + 0.16 * peel), 0, 255)
    return col, nrm, o.astype(np.uint8)


def _relight(target, sat=0.0, bump=0.0, bump_from="rough"):
    """Light, (de)saturated base from a dark / coloured scan so vertex colour and tint can recolour it: keeps the
    scan's luminance variation around `target` (sRGB mean), keeps `sat` of its saturation. bump > 0 adds a fine
    normal from the roughness map (scuffs the scan's own normal lacks)."""
    def post(col, nrm, orm):
        from . import texgen as tg
        c = np.asarray(col.convert("RGB"), np.float32) / 255.0
        lum = c @ np.array([0.299, 0.587, 0.114], np.float32)
        k = target / max(float(lum.mean()), 1e-3)
        grey = lum[..., None]
        c = (grey + (c - grey) * sat) * k
        c = np.clip(target + (c - target) * 1.4, 0, 1)          # keep contrast after the lift
        n = nrm
        if bump > 0:
            h = orm[..., 1].astype(np.float32) / 255.0
            dn = tg.normal_from_height(h, bump) * 2 - 1
            base = np.asarray(nrm.convert("RGB"), np.float32) / 127.5 - 1
            m = np.concatenate([base[..., :2] + dn[..., :2], (base[..., 2:] * dn[..., 2:])], -1)
            m /= np.linalg.norm(m, axis=-1, keepdims=True)
            n = Image.fromarray(((m * 0.5 + 0.5) * 255).clip(0, 255).astype(np.uint8))
        return Image.fromarray((c * 255).astype(np.uint8)), n, orm
    return post


def _lift(k):
    """x k in linear light, stored: a near-black scan keeps its tonal steps in 8 bits (the variant's albedo_mul drops
    by k, same rendered colour). M-JD: Rock035 sat at sRGB 5-52 and its J1 contrast fit left ~10 code values."""
    def post(col, nrm, orm):
        c = np.asarray(col.convert("RGB"), np.float32) / 255.0
        lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4) * k
        s = np.where(lin <= 0.0031308, 12.92 * lin, 1.055 * np.power(np.clip(lin, 0, 1), 1 / 2.4) - 0.055)
        return Image.fromarray((np.clip(s, 0, 1) * 255 + 0.5).astype(np.uint8)), nrm, orm
    return post


# surface -> post-process(col PIL, nrm PIL, orm uint8 array) -> same; applied once when the scan is processed
POST = {"rock": _lift(4.0),"paint": _heal_chips,
        "paint_clean": _clean_paint,
        "paint_clean_hd": _clean_paint_hd,
        "plastic": _relight(0.86, 0.0, bump=6.0),     # near-white, scuffs from the roughness map
        "leather": _relight(0.66, 0.22, bump=4.0),
        "bark_bleached": _relight(0.62, 0.12)}    # light warm leather: hue from the part colour


def process_decal(kind: str, asset: str, out: str, size: int) -> None:
    """RGBA ground decal: Color (sRGB) with alpha from the Opacity map, edge-bled so mips don't go dark."""
    z = zipfile.ZipFile(io.BytesIO(_download(asset)))
    col = _map(z, asset, "Color")
    op = _map(z, asset, "Opacity")
    if col is None or op is None:
        raise RuntimeError(f"{asset}: decal needs Color + Opacity maps")
    rgb = np.asarray(col.convert("RGB").resize((size, size), Image.LANCZOS), np.float32)
    a = np.asarray(op.convert("L").resize((size, size), Image.LANCZOS), np.float32)
    m = a > 127
    if m.any():
        rgb[~m] = rgb[m].mean(axis=0)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    Image.fromarray(np.dstack([rgb, a]).clip(0, 255).astype(np.uint8), "RGBA").save(out, optimize=True)
    print(f"[cc0] decal {kind:12s} <- {asset}")


def main(argv=None):
    force = "--force" in (argv or sys.argv[1:])
    for s, a in SETS.items():
        process(s, a, force)


if __name__ == "__main__":
    main()
