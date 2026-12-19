"""Procedural texture generators (numpy + PIL, no Blender). Deterministic: every generator takes a seed.

Conventions
- Images are float arrays in 0..1, shape (H, W) or (H, W, C); row 0 is the top of the image.
- Tileable generators wrap in both directions (integer lattice frequencies, wrapped neighbours).
- Colours in specs are sRGB hex; albedo PNGs are written sRGB, ORM / normal PNGs are linear data.
- Normal maps are OpenGL style (green = +V, up the image), which is what Godot expects.
"""
from __future__ import annotations

import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


# ----------------------------------------------------------------------------- colour helpers
def hex_rgb(h: str) -> np.ndarray:
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)])


def to_u8(a: np.ndarray) -> np.ndarray:
    return (np.clip(a, 0.0, 1.0) * 255.0 + 0.5).astype(np.uint8)


def save_png(path: str, a: np.ndarray) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray(to_u8(a)).save(path, optimize=True)


# ----------------------------------------------------------------------------- tileable noise
def value_noise(size: int, freq: int, rng: np.random.Generator) -> np.ndarray:
    """Smooth value noise on a freq x freq wrapped lattice, size x size pixels, 0..1."""
    g = rng.random((freq, freq))
    x = np.arange(size) * freq / size
    i0 = np.floor(x).astype(int)
    f = x - i0
    i1 = (i0 + 1) % freq
    i0 %= freq
    s = f * f * (3 - 2 * f)
    sy, sx = s[:, None], s[None, :]
    a, b = g[np.ix_(i0, i0)], g[np.ix_(i0, i1)]
    c, d = g[np.ix_(i1, i0)], g[np.ix_(i1, i1)]
    return (a * (1 - sx) + b * sx) * (1 - sy) + (c * (1 - sx) + d * sx) * sy


def fbm(size: int, base: int, octaves: int, rng: np.random.Generator, gain: float = 0.5) -> np.ndarray:
    out = np.zeros((size, size))
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        out += value_noise(size, base * 2 ** o, rng) * amp
        tot += amp
        amp *= gain
    return out / tot


def stretch(a: np.ndarray) -> np.ndarray:
    lo, hi = np.percentile(a, 1), np.percentile(a, 99)
    return np.clip((a - lo) / max(hi - lo, 1e-6), 0, 1)


def voronoi(size: int, cells: int, rng: np.random.Generator, jitter: float = 0.9):
    """Tileable jittered-grid Worley noise. Returns (F1, F2, cell_id) with distances in cell units."""
    pts = (rng.random((cells, cells, 2)) - 0.5) * jitter + 0.5  # point offset inside each cell
    y, x = np.mgrid[0:size, 0:size] * (cells / size)
    cx, cy = np.floor(x).astype(int), np.floor(y).astype(int)
    f1 = np.full((size, size), 9.0)
    f2 = np.full((size, size), 9.0)
    cid = np.zeros((size, size), dtype=int)
    for oy in (-1, 0, 1):
        for ox in (-1, 0, 1):
            nx, ny = cx + ox, cy + oy
            wx, wy = nx % cells, ny % cells
            p = pts[wy, wx]
            d = np.hypot(nx + p[..., 0] - x, ny + p[..., 1] - y)
            closer = d < f1
            f2 = np.where(closer, f1, np.minimum(f2, d))
            cid = np.where(closer, wy * cells + wx, cid)
            f1 = np.where(closer, d, f1)
    return f1, f2, cid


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
    return np.stack([np.broadcast_to(ao, shape), np.broadcast_to(rough, shape),
                     np.broadcast_to(metal, shape)], axis=-1)


# ----------------------------------------------------------------------------- tiling surfaces
# Each returns (albedo RGB, orm RGB, normal RGB) at size x size covering one tile of `tile_m` metres.
def surf_asphalt(size, rng):
    base = fbm(size, 4, 5, rng)
    grit = value_noise(size, size // 4, rng)
    stones = (value_noise(size, size // 3, rng) > 0.78).astype(float)
    patch = stretch(fbm(size, 2, 3, rng))
    t = 0.35 + 0.25 * base + 0.2 * grit + 0.25 * stones
    col = colorize(np.clip(t, 0, 1), [(0, "#151517"), (0.5, "#2A2A2C"), (1, "#5A5854")])
    col *= (0.82 + 0.18 * patch)[..., None]
    h = 0.6 * grit + 0.4 * stones
    return col, orm(cavity_ao(h, 2), 0.88 - 0.1 * stones, 0.0), normal_from_height(h, 2.0)


def surf_dirt(size, rng):
    base = stretch(fbm(size, 3, 6, rng))
    f1, _, cid = voronoi(size, 48, rng)
    pebble = np.clip(1.0 - f1 * 2.4, 0, 1) * (rng.random(48 * 48)[cid] > 0.55)
    t = 0.3 + 0.45 * base + 0.25 * value_noise(size, size // 4, rng)
    col = colorize(t, [(0, "#2E241A"), (0.5, "#4E3E2C"), (1, "#7A6650")])
    col = col * (1 - pebble[..., None] * 0.4) + pebble[..., None] * hex_rgb("#7C766C") * 0.4
    h = 0.5 * base + 0.6 * pebble
    return col, orm(cavity_ao(h, 3), 0.95 - 0.15 * pebble, 0.0), normal_from_height(h, 3.0)


def surf_gravel(size, rng):
    f1, f2, cid = voronoi(size, 40, rng)
    edge = np.clip((f2 - f1) * 4.0, 0, 1)
    tone = rng.random(40 * 40)[cid]
    col = colorize(0.25 + 0.6 * tone, [(0, "#3A3836"), (0.5, "#6E6A64"), (1, "#9C968C")])
    col *= (0.35 + 0.65 * edge)[..., None]
    h = np.sqrt(edge) * (0.7 + 0.3 * tone)
    return col, orm(cavity_ao(h, 3), 0.9, 0.0), normal_from_height(h, 4.0)


def surf_concrete(size, rng):
    stain = stretch(fbm(size, 2, 5, rng))
    pores = (value_noise(size, size // 2, rng) > 0.82).astype(float)
    fine = value_noise(size, size // 8, rng)
    col = colorize(0.45 + 0.35 * stain + 0.1 * fine, [(0, "#5E5C58"), (0.6, "#8E8B84"), (1, "#A8A59C")])
    col *= (1 - 0.35 * pores)[..., None]
    y = np.arange(size)[:, None] / size  # one formwork seam per tile
    seam = np.exp(-((y - 0.5) * size / 1.5) ** 2) * np.ones((1, size))
    col *= (1 - 0.25 * seam)[..., None]
    h = 0.4 * fine - 0.5 * pores - 0.4 * seam + 0.2 * stain
    return col, orm(cavity_ao(h, 2), 0.92, 0.0), normal_from_height(h, 1.5)


def surf_brick(size, rng, rows=24, cols=8, mortar=0.12):
    y, x = np.mgrid[0:size, 0:size] / size
    r = np.floor(y * rows).astype(int)
    xs = x * cols + 0.5 * (r % 2)
    c = np.floor(xs).astype(int) % cols
    fu, fv = xs - np.floor(xs), y * rows - r
    mu = mortar * rows / cols * 0.5  # keep mortar width equal in u and v (bricks ~3:1)
    m = np.minimum(np.minimum(fu, 1 - fu) / mu, np.minimum(fv, 1 - fv) / (mortar * 0.5))
    brick = np.clip((m - 1.0) * 3.0, 0, 1)
    tone = rng.random(rows * cols)[r * cols + c]
    dirt = stretch(fbm(size, 4, 4, rng))
    bcol = colorize(0.2 + 0.6 * tone + 0.2 * value_noise(size, 64, rng),
                    [(0, "#4A1E14"), (0.5, "#7A3A28"), (1, "#9A5A40")])
    col = bcol * brick[..., None] + hex_rgb("#6E6A60") * (1 - brick[..., None])
    col *= (0.8 + 0.2 * dirt)[..., None]
    h = brick * (0.85 + 0.15 * value_noise(size, 96, rng))
    return col, orm(cavity_ao(h, 2), 0.9, 0.0), normal_from_height(h, 3.0)


def surf_corrugated(size, rng, ribs=26):
    x = np.arange(size)[None, :] / size
    prof = 0.5 + 0.5 * np.sin(x * ribs * 2 * math.pi)
    h = np.repeat(prof, size, axis=0)
    # vertical run-off streaks: noise constant down the sheet, varying across it
    streak = stretch(fbm(size, 3, 4, rng) * 0.6 + np.repeat(value_noise(size, 48, rng)[:1, :], size, 0) * 0.4)
    rust = np.clip((stretch(fbm(size, 3, 5, rng)) - 0.62) * 3.5, 0, 1)
    col = colorize(0.4 + 0.3 * streak, [(0, "#5C6064"), (1, "#9A9EA0")])
    col = col * (1 - rust[..., None]) + hex_rgb("#6A3A1E") * rust[..., None]
    o = orm(0.75 + 0.25 * h, 0.45 + 0.45 * rust, 0.75 * (1 - rust))
    return col, o, normal_from_height(h, 6.0)


def surf_wood_planks(size, rng, planks=12):
    y, x = np.mgrid[0:size, 0:size] / size
    p = np.floor(y * planks).astype(int)
    fv = y * planks - p
    gap = np.clip(np.minimum(fv, 1 - fv) * 30.0, 0, 1)
    tone = rng.random(planks)[p]
    grain = value_noise(size, 4, rng)
    gl = np.sin((y * planks * 6 + grain * 3.0 + tone * 10) * 2 * math.pi) * 0.5 + 0.5
    fine = np.repeat(value_noise(size, size // 2, rng)[:, :1], size, 1)
    t = 0.25 + 0.4 * tone + 0.2 * gl + 0.15 * fine
    col = colorize(t, [(0, "#3A2616"), (0.5, "#6A4A2C"), (1, "#9A7650")]) * gap[..., None]
    h = gap * (0.8 + 0.2 * gl)
    return col, orm(cavity_ao(h, 2), 0.88, 0.0), normal_from_height(h, 3.0)


def surf_metal_plate(size, rng, n=12):
    y, x = np.mgrid[0:size, 0:size] / size
    u, v = (x * n) % 1.0, (y * n) % 1.0
    row = np.floor(y * n).astype(int) % 2
    ang = np.where(row == 0, 1, -1) * math.radians(45)
    du, dv = u - 0.5, v - 0.5
    a = du * np.cos(ang) - dv * np.sin(ang)
    b = du * np.sin(ang) + dv * np.cos(ang)
    bump = np.clip(1.0 - (np.abs(a) / 0.32) ** 2 - (np.abs(b) / 0.07) ** 2, 0, 1)
    wear = stretch(fbm(size, 4, 4, rng))
    col = colorize(0.3 + 0.4 * wear + 0.3 * bump, [(0, "#3C3E40"), (1, "#8C9092")])
    return col, orm(0.9 + 0.1 * bump, 0.5 - 0.25 * bump * wear, 0.85), normal_from_height(bump, 5.0)


def surf_rust_metal(size, rng):
    rust = stretch(fbm(size, 3, 6, rng))
    pits = (value_noise(size, size // 3, rng) > 0.8).astype(float)
    flake = np.clip((rust - 0.45) * 4.0, 0, 1)
    col = colorize(rust, [(0, "#2E2C2A"), (0.45, "#4A3426"), (0.7, "#7A3E1C"), (1, "#9A5A2A")])
    col *= (1 - 0.3 * pits)[..., None]
    h = 0.5 * flake + 0.3 * rust - 0.3 * pits
    return col, orm(cavity_ao(h, 2), 0.55 + 0.4 * flake, 0.7 * (1 - flake)), normal_from_height(h, 2.5)


def surf_canvas(size, rng, threads=96):
    y, x = np.mgrid[0:size, 0:size] / size
    w1 = 0.5 + 0.5 * np.sin(x * threads * 2 * math.pi)
    w2 = 0.5 + 0.5 * np.sin(y * threads * 2 * math.pi)
    checker = ((np.floor(x * threads) + np.floor(y * threads)) % 2)
    h = np.where(checker > 0, w1, w2)
    stain = stretch(fbm(size, 3, 4, rng))
    # M-JD (C23 J1 vs fabric scans): more yarn / stain contrast (lum_cv 0.09 -> refs 0.11-0.74), roughness that varies
    # (was a constant 0.95: std 0.004, refs P50 0.57-0.82, std 0.036-0.13), a weave relief ~1/6 as strong (band 64
    # was 6x the refs' P90) over low-frequency wrinkles + fibre fuzz (bands 2-16 and 256+ were empty)
    fuzz = spectral_noise(size, rng, beta=1.0, lo=size / 8.0)
    yarn = value_noise(size, threads // 2, rng)
    col = colorize(0.42 + 0.22 * h + 0.36 * stain + 0.12 * (yarn - 0.5) + 0.08 * (fuzz - 0.5),
                   [(0, "#7A7A70"), (1, "#D0CEC0")])  # neutral: tint per variant
    rough = np.clip(0.74 + 0.10 * (h - 0.5) + 0.16 * (stain - 0.5) + 0.10 * (yarn - 0.5), 0.4, 1.0)
    wrinkle = spectral_noise(size, rng, beta=3.5, lo=1.0, hi=size / 64.0)
    hgt = 0.45 * h + 1.5 * wrinkle + 1.0 * fuzz
    return col, orm(0.85 + 0.15 * h, rough, 0.0), normal_from_height(hgt, 1.2)


def surf_tiles(size, rng, n=4, grout=0.04):
    y, x = np.mgrid[0:size, 0:size] / size
    u, v = (x * n) % 1.0, (y * n) % 1.0
    m = np.clip(np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)) / grout, 0, 1)
    cid = np.floor(x * n).astype(int) * n + np.floor(y * n).astype(int)
    tone = rng.random(n * n)[cid]
    dirt = stretch(fbm(size, 4, 4, rng))
    col = colorize(0.55 + 0.25 * tone + 0.2 * dirt, [(0, "#8C8A84"), (1, "#D8D4C8")])
    col = col * m[..., None] + hex_rgb("#4A4844") * (1 - m[..., None])
    return col, orm(cavity_ao(m, 2), 0.35 + 0.55 * (1 - m), 0.0), normal_from_height(m, 2.0)


def surf_rock(size, rng):
    base = stretch(fbm(size, 3, 6, rng))
    y = np.arange(size)[:, None] / size
    strata = 0.5 + 0.5 * np.sin((y * 9 + base * 0.8) * 2 * math.pi)
    f1, f2, _ = voronoi(size, 10, rng)
    crack = np.clip(1 - (f2 - f1) * 12.0, 0, 1)
    t = 0.35 * base + 0.35 * strata * np.ones((1, size)) + 0.3 * value_noise(size, 64, rng)
    col = colorize(t, [(0, "#3A3442"), (0.5, "#5E5668"), (1, "#857C8E")]) * (1 - 0.6 * crack)[..., None]
    h = 0.6 * base + 0.3 * strata - 0.5 * crack
    return col, orm(cavity_ao(h, 4), 0.9, 0.0), normal_from_height(h, 4.0)


def surf_shingles(size, rng, courses=14, tabs=6):
    """3-tab asphalt shingles (no CC0 scan fits: ambientCG roofing sets are clay / slate). Courses run along U,
    the exposed (butt) edge of each course is at its bottom (V up = up the roof slope). Tileable."""
    y, x = np.mgrid[0:size, 0:size] / size
    c = np.floor(y * courses).astype(int)                 # course index (row 0 = top of the image = ridge side)
    fv = y * courses - c                                  # 0 top of course .. 1 butt edge
    off = rng.random(courses)[c]                          # random stagger per course
    xs = x * tabs + off
    t = np.floor(xs).astype(int) % tabs
    fu = xs - np.floor(xs)
    tab_id = c * tabs + t
    tone = rng.random(courses * tabs)[tab_id]
    missing = rng.random(courses * tabs)[tab_id] > 0.96   # a few blown-off tabs show the dark felt
    granule = value_noise(size, size // 2, rng) * 0.6 + value_noise(size, size // 4, rng) * 0.4
    slot = np.clip(np.minimum(fu, 1 - fu) / 0.02 - 0.5, 0, 1)  # ~1 cm keyway between tabs
    slot = np.where(fv > 0.35, slot, 1.0)                 # keyways only cut the exposed lower part
    streak = stretch(np.repeat(value_noise(size, 24, rng)[:1, :], size, 0) * 0.5 + fbm(size, 3, 4, rng) * 0.5)
    t_ = 0.25 + 0.3 * tone + 0.3 * granule + 0.15 * streak
    col = colorize(np.clip(t_, 0, 1), [(0, "#1C1C1E"), (0.5, "#38383A"), (1, "#5E5C58")])
    shadow = np.clip(fv / 0.18, 0, 1) ** 0.7               # shadow under the course above
    col *= (0.45 + 0.55 * shadow)[..., None] * (0.3 + 0.7 * slot)[..., None]
    felt = hex_rgb("#141210") * (0.8 + 0.4 * granule[..., None])
    col = np.where(missing[..., None], felt, col)
    h = np.where(missing, 0.0, 0.25 + 0.75 * fv) * slot + 0.08 * granule
    rough = np.where(missing, 0.8, 0.92 - 0.06 * granule)
    return col, orm(cavity_ao(h, 2), rough, 0.0), normal_from_height(h, 6.0)   # M-JD: refs roofing relief 2x deeper


SURFACE_GEN = {
    "asphalt": surf_asphalt, "dirt": surf_dirt, "gravel": surf_gravel, "concrete": surf_concrete,
    "brick": surf_brick, "corrugated": surf_corrugated, "wood_planks": surf_wood_planks,
    "metal_plate": surf_metal_plate, "rust_metal": surf_rust_metal, "canvas": surf_canvas,
    "tiles": surf_tiles, "rock": surf_rock, "shingles": surf_shingles,
}


# M-SE (C20): procedural surfaces no scan fits. Light bases: colour comes from the tint / vertex colour.
def surf_crystal(size, rng):
    """Quartz / amethyst prism face (v2, M-SE review): growth striations running along V (= the crystal's length:
    bl.convert gives crystal faces V along their longest edge), smooth glossy body with a slow undulation, a few
    sparse LARGE internal fractures / veils, cloudy milky inclusions. No cell pattern. Luminance doubles as the
    emission mask of `crystal_glow` (veils + fractures glow, clear body less). Colour zoning (dark root, clear tip)
    belongs in the part's vertex colour."""
    y, x = np.mgrid[0:size, 0:size] / size
    warp = (value_noise(size, 3, rng) - 0.5) * 0.04
    # striations: 1-D noise across U, constant along V (+ a gentle warp so they are not ruler-straight)
    def lines(freq):
        row = rng.random(freq)
        u = ((x + warp) * freq) % freq
        i0 = np.floor(u).astype(int) % freq
        f = u - np.floor(u)
        f = f * f * (3 - 2 * f)
        return row[i0] * (1 - f) + row[(i0 + 1) % freq] * f
    stri = 0.55 * lines(24) + 0.3 * lines(70) + 0.15 * lines(180)
    body = stretch(fbm(size, 2, 4, rng))
    # sparse big fractures: edges of a 3x3 Voronoi, only where a low-frequency mask allows (a few long planes)
    # a few long straight internal fracture planes (tileable: integer direction vectors), each visible only
    # along part of its length, with a soft milky veil beside it
    frac = np.zeros((size, size))
    veil = np.zeros((size, size))
    for (kx, ky) in [(1, 3), (2, -1), (3, 1)]:
        g = (kx * x + ky * y + rng.random()) % 1.0
        d = np.minimum(g, 1.0 - g) / math.hypot(kx, ky)          # distance in tile units
        seg = np.clip((value_noise(size, 2, rng) - 0.5) * 6, 0, 1)
        frac = np.maximum(frac, np.clip(1.0 - d / 0.0025, 0, 1) * seg)
        veil = np.maximum(veil, np.clip(1.0 - d / 0.05, 0, 1) ** 2 * seg * (0.5 + 0.5 * value_noise(size, 6, rng)))
    cloud = stretch(fbm(size, 3, 5, rng))
    incl = np.clip((cloud - 0.62) * 3.0, 0, 1) * (0.6 + 0.4 * stretch(fbm(size, 12, 3, rng)))
    lum = 0.5 + 0.14 * (stri - 0.5) + 0.1 * body + 0.28 * incl + 0.18 * veil + 0.3 * frac
    col = np.repeat(np.clip(lum, 0, 1)[..., None], 3, -1) * hex_rgb("#F4F2FA")
    h = 1.0 * stri + 0.5 * body - 0.4 * frac
    n = normal_from_height(h, 3.0)
    rough = np.clip(0.05 + 0.03 * stri + 0.18 * incl + 0.15 * frac, 0, 1)
    return col, orm(1.0 - 0.15 * frac, rough, 0.0), n


def surf_bone(size, rng):
    """Porous weathered bone: ivory base, fibrous streaks along V, pits (small Voronoi cells), brown stains in
    the cavities. Light: tint per use (old bone -> tint darker / yellower)."""
    f1, _, _ = voronoi(size, 28, rng, jitter=0.95)
    pits = np.clip(1.0 - f1 / 0.3, 0, 1) ** 1.5 * np.clip((value_noise(size, 10, rng) - 0.45) * 4, 0, 1)
    streak = stretch(np.repeat(value_noise(size, 96, rng)[:1, :], size, 0) * 0.6 + fbm(size, 8, 4, rng) * 0.4)
    stain = stretch(fbm(size, 3, 5, rng))
    h = 0.5 + 0.25 * streak - 0.7 * pits + 0.1 * value_noise(size, 256, rng)
    ao = cavity_ao(h, 3, 1.2)
    t = np.clip(0.55 + 0.25 * streak + 0.2 * stain - 0.5 * pits, 0, 1)
    col = colorize(t, [(0, "#8C7A60"), (0.5, "#D8CDB4"), (1, "#F2ECDC")]) * ao[..., None]
    return col, orm(ao, 0.62 + 0.2 * pits + 0.1 * stain, 0.0), normal_from_height(h, 5.0)


def surf_glass(size, rng):
    """Dirty glass (transparent: core/matlib/surface_glass*.gdshader). albedo = grime colour; ORM R = grime
    coverage (0 clean .. 1 opaque dirt), G = roughness (smudges), B = smudge streaks. Normal: faint ripple."""
    a = stretch(fbm(size, 3, 6, rng))
    edge = stretch(fbm(size, 2, 3, rng))
    grime = np.clip((a * 0.6 + edge * 0.4 - 0.45) * 2.2, 0, 1)
    y = np.arange(size)[:, None] / size
    runs = np.repeat(value_noise(size, 40, rng)[:1, :], size, 0)        # rain runs (vertical streaks)
    runs = np.clip((runs - 0.6) * 4, 0, 1) * (0.4 + 0.6 * value_noise(size, 4, rng))
    f1, _, _ = voronoi(size, 10, rng)
    prints = np.clip(1.0 - f1 / 0.18, 0, 1) * (value_noise(size, 5, rng) > 0.62)   # smudges / prints
    cover = np.clip(0.75 * grime + 0.35 * runs + 0.25 * prints, 0, 1)
    col = colorize(stretch(fbm(size, 6, 4, rng)), [(0, "#4E463C"), (1, "#8E8676")])
    rough = np.clip(0.05 + 0.55 * cover + 0.3 * prints, 0, 1)
    nrm = normal_from_height(value_noise(size, 8, rng) * 0.3 + 0.2 * prints, 1.0)
    return col, np.stack([cover, rough, np.clip(runs + prints, 0, 1)], -1), nrm


SURFACE_GEN.update({"crystal": surf_crystal, "bone": surf_bone, "glass": surf_glass})


def surf_fluid(size, rng):
    """Murky glowing tank fluid (transparent emissive: core/matlib/surface_fluid*.gdshader). albedo = suspended
    murk colour (neutral: tint by vertex colour); ORM R = particle / floc density, G = cloud density,
    B = bubble mask. Normal: faint swirl. The shader scrolls two samples upward at different speeds."""
    cloud = stretch(fbm(size, 3, 6, rng))
    swirl = stretch(fbm(size, 6, 4, rng))
    f1, _, _ = voronoi(size, 40, rng, jitter=0.95)
    flocs = np.clip(1.0 - f1 / 0.16, 0, 1) ** 1.5 * (value_noise(size, 8, rng) > 0.4)
    b1, _, _ = voronoi(size, 14, rng, jitter=0.95)
    ring = np.clip(1.0 - np.abs(b1 - 0.1) / 0.03, 0, 1) * (rng.random((1, 1)) > -1) * (value_noise(size, 5, rng) > 0.66)
    col = colorize(np.clip(0.35 + 0.4 * cloud + 0.25 * flocs, 0, 1), [(0, "#5A5C58"), (0.6, "#B8BCB4"), (1, "#F2F2EC")])
    return col, np.stack([np.clip(flocs, 0, 1), cloud, np.clip(ring, 0, 1)], -1), \
        normal_from_height(0.5 * swirl + 0.3 * ring, 1.5)


def surf_skin(size, rng):
    """Skin: near-white (vertex colour = skin tone), fine pores, soft warm / cool mottling, faint creases.
    Low normal (variant normal_strength .4)."""
    f1, _, _ = voronoi(size, 160, rng, jitter=0.9)
    pores = np.clip(1.0 - f1 / 0.25, 0, 1) ** 2
    mott = stretch(fbm(size, 4, 5, rng))
    mott2 = stretch(fbm(size, 9, 3, rng))
    crease = np.zeros((size, size))
    l = 0.9 - 0.08 * pores - 0.05 * crease + 0.04 * (mott2 - 0.5)
    warm = np.stack([1.0 + 0.03 * (mott - 0.5), 1.0 - 0.03 * (mott - 0.5), 1.0 - 0.05 * (mott - 0.5)], -1)
    col = np.clip(l[..., None] * warm * hex_rgb("#F6EEEA"), 0, 1)
    h = 0.6 - 0.5 * pores - 0.4 * crease + 0.1 * mott2
    return col, orm(cavity_ao(h, 2, 0.6), 0.5 + 0.1 * pores + 0.06 * mott2, 0.0), normal_from_height(h, 2.0)


def surf_hair(size, rng, strands=220):
    """Hair: fine strands along V (light base, colour = vertex colour), clumps, a little waviness."""
    y, x = np.mgrid[0:size, 0:size] / size
    wave = 0.012 * np.sin(y * 2 * math.pi * 3 + value_noise(size, 4, rng) * 6)
    xs = x + wave
    s1 = 0.5 + 0.5 * np.sin(xs * strands * 2 * math.pi + value_noise(size, 16, rng) * 3)
    clump = stretch(np.repeat(value_noise(size, 24, rng)[:1, :], size, 0) * 0.7 + fbm(size, 4, 3, rng) * 0.3)
    h = 0.55 * s1 + 0.45 * clump
    col = np.repeat(np.clip(0.55 + 0.4 * h, 0, 1)[..., None], 3, -1) * hex_rgb("#F2EEE8")
    return col, orm(cavity_ao(h, 2, 0.8), 0.62 + 0.12 * (1 - s1), 0.0), normal_from_height(h, 2.5)


def surf_charred(size, rng):
    """Charred timber: alligator-cracked char blocks (elongated along U = the grain), ash-grey sheen in the cracks
    and on block edges. Mid-dark base so a vertex tint of ~.3-.5 still shows the cracks."""
    y, x = np.mgrid[0:size, 0:size] / size
    f1, f2, cid = voronoi(size, 14, rng, jitter=0.85)
    # stretch blocks along the grain: a second, finer cell set in V
    g1, g2, _ = voronoi(size, 28, rng, jitter=0.85)
    crack = np.maximum(np.clip(1.0 - (f2 - f1) * 14.0, 0, 1), np.clip(1.0 - (g2 - g1) * 22.0, 0, 1) * 0.7)
    grain = stretch(np.repeat(value_noise(size, 64, rng)[:, :1].T, size, 0).T * 0.5 + fbm(size, 6, 4, rng) * 0.5)
    tone = rng.random(14 * 14)[cid]
    dome = np.clip(f1 * 1.6, 0, 1)                      # blocks bulge, edges sink
    body = 0.16 + 0.07 * tone + 0.06 * grain - 0.05 * dome
    ash = stretch(fbm(size, 5, 4, rng))
    l = body * (1 - crack) + (0.42 + 0.2 * ash) * crack
    col = np.repeat(np.clip(l, 0, 1)[..., None], 3, -1) * hex_rgb("#F0ECE8")
    h = 0.7 - 0.3 * dome + 0.1 * grain - 0.8 * crack
    rough = 0.75 + 0.2 * crack - 0.15 * (1 - dome) * (tone > 0.6)   # glossy char on some blocks
    return col, orm(cavity_ao(h, 3, 1.0), rough, 0.0), normal_from_height(h, 5.0)


SURFACE_GEN.update({"fluid": surf_fluid, "skin": surf_skin, "hair": surf_hair, "charred": surf_charred})


def grime_tile(size, rng):
    """Greyscale grime/dirt overlay used by the kit shader (1 = clean, darker = grime). Tileable."""
    a = stretch(fbm(size, 3, 6, rng))
    b = stretch(fbm(size, 8, 4, rng))
    return np.clip(1.0 - np.clip((a - 0.45) * 1.6, 0, 1) * (0.5 + 0.5 * b), 0, 1)


def spectral_noise(size, rng, beta=2.0, lo=2.0, hi=None):
    """Isotropic tileable fbm: white noise filtered by 1/f^(beta/2) in the FFT domain, band lo..hi cycles per tile.
    No lattice (value noise shows square cells when thresholded). 0..1 (stretched)."""
    f = np.fft.fftfreq(size) * size
    r = np.hypot(f[:, None], f[None, :])
    amp = np.where(r >= lo, 1.0 / np.maximum(r, 1e-6) ** (beta / 2.0), 0.0)
    if hi:
        amp *= np.exp(-(r / hi) ** 2)
    w = np.fft.fft2(rng.standard_normal((size, size)))
    return stretch(np.real(np.fft.ifft2(w * amp)))


def wear_noise(size, rng):
    """C22 wear breakup (RGBA, tileable, linear data; sampled object-space triplanar at `chip_scale` m per tile):
    R chips (isotropic 1/f noise, rich in small scales: thresholded against the edge mask -> jagged chip outlines),
    G grime / dust / mud breakup (soft 1/f^2.6), B vertical streak lines (per-column intensity x slow drift along
    V; sampled stretched 6x along the height), A splatter specks (sparse dots, mud splashes / dust flecks)."""
    r = spectral_noise(size, rng, beta=1.7, lo=3.0)
    g = spectral_noise(size, rng, beta=2.6, lo=2.0)
    r = stretch(0.65 * r + 0.35 * g)   # chips cluster: some edge stretches worn through, others intact
    cols = np.repeat(spectral_noise(size, rng, beta=1.2, lo=8.0)[0:1, :], size, 0)
    drift = spectral_noise(size, rng, beta=3.0, lo=1.0)
    b = stretch(cols ** 2.2 * (0.45 + 0.55 * drift))
    sp = spectral_noise(size, rng, beta=0.6, lo=40.0)
    a = np.clip((sp - 0.72) / 0.1, 0, 1)
    return np.stack([r, g, b, a], -1)


# ----------------------------------------------------------------------------- ground decals (RGBA)
def _radial(size, rng, roughness=0.35):
    y, x = np.mgrid[0:size, 0:size] / size * 2 - 1
    r = np.hypot(x, y)
    n = fbm(size, 4, 5, rng)
    return np.clip(1.0 - (r + (n - 0.5) * roughness * 2) , 0, 1)


def gdecal(kind: str, size: int, rng):
    """Returns RGBA (albedo with alpha mask) for a ground decal."""
    if kind == "oil_stain":
        m = np.clip(_radial(size, rng, 0.5) * 3.0, 0, 1)
        col = np.zeros((size, size, 3)) + hex_rgb("#0A0A0C")
        return np.dstack([col, m * 0.85])
    if kind == "dirt_patch":
        m = np.clip(_radial(size, rng, 0.6) * 2.0, 0, 1) * (0.6 + 0.4 * fbm(size, 16, 3, rng))
        col = colorize(fbm(size, 8, 4, rng), [(0, "#3A2C1E"), (1, "#6A5640")])
        return np.dstack([col, m])
    if kind == "scorch":
        m = np.clip(_radial(size, rng, 0.4) * 2.2, 0, 1)
        col = colorize(m, [(0, "#2A241E"), (1, "#050404")])
        return np.dstack([col, m * 0.95])
    if kind == "puddle":
        m = np.clip(_radial(size, rng, 0.3) * 6.0, 0, 1)
        col = np.zeros((size, size, 3)) + hex_rgb("#08090C")
        return np.dstack([col, m * 0.7])
    if kind == "cracks":
        f1, f2, _ = voronoi(size, 6, rng)
        line = np.clip(1 - (f2 - f1) * 40.0, 0, 1) * np.clip(_radial(size, rng, 0.2) * 3, 0, 1)
        return np.dstack([np.zeros((size, size, 3)) + 0.02, line])
    if kind == "tire_marks":
        y, x = np.mgrid[0:size, 0:size] / size
        bands = sum(np.exp(-((x - c) / 0.05) ** 2) for c in (0.3, 0.7))
        fade = np.clip(np.sin(y * math.pi) * 1.5, 0, 1) * (0.5 + 0.5 * fbm(size, 8, 3, rng))
        return np.dstack([np.zeros((size, size, 3)) + 0.03, np.clip(bands, 0, 1) * fade * 0.8])
    if kind in ("lane_line_white", "lane_line_yellow"):
        # painted road line covering the whole decal: soft long edges, worn holes; tileable along v (length)
        w, h = size if isinstance(size, (tuple, list)) else (size, size)
        rng_n = lambda f: _vnoise_rect(w, h, f, rng)
        wear = 0.3 * rng_n(12) + 0.4 * rng_n(48) + 0.3 * rng_n(160)
        u = (np.arange(w) + 0.5) / w
        edge = np.clip(np.minimum(u, 1 - u) / 0.12, 0, 1)[None, :] * np.ones((h, 1))
        a = np.clip((wear - 0.2) * 5.0, 0, 1) * edge * 0.92
        c = hex_rgb("#E6E4DA" if kind == "lane_line_white" else "#E2A41A")
        col = c * (0.82 + 0.18 * rng_n(48))[..., None]
        return np.dstack([col, a])
    if kind == "crosswalk":
        # zebra block: 7 bars across (u), each bar runs the full length (v = direction of travel); worn
        w, h = size if isinstance(size, (tuple, list)) else (size, size)
        wear = 0.3 * _vnoise_rect(w, h, 16, rng) + 0.4 * _vnoise_rect(w, h, 64, rng) + 0.3 * _vnoise_rect(w, h, 200, rng)
        u = (np.arange(w) + 0.5) / w * 7.0
        f = u - np.floor(u)
        bar = np.clip((0.22 - np.abs(f - 0.5)) * 60.0, 0, 1)[None, :] * np.ones((h, 1))  # bar 56 % of period
        v = (np.arange(h) + 0.5) / h
        ends = np.clip(np.minimum(v, 1 - v) / 0.02, 0, 1)[:, None]
        a = bar * ends * np.clip((wear - 0.2) * 5.0, 0, 1) * 0.92
        col = hex_rgb("#E6E4DA") * (0.85 + 0.15 * wear)[..., None]
        return np.dstack([col, a])
    raise ValueError("unknown ground decal kind " + kind)


def _vnoise_rect(w, h, freq, rng):
    """Tileable value noise on a w x h rectangle (freq cells along the long side, square cells)."""
    n = max(w, h)
    if w == h:
        return value_noise(n, freq, rng)
    # resample so cells stay square and both axes wrap: integer cell counts per axis
    fw, fh = max(1, round(freq * w / n)), max(1, round(freq * h / n))
    g = rng.random((fh, fw))
    yy = np.arange(h) * fh / h
    xx = np.arange(w) * fw / w
    y0, x0 = np.floor(yy).astype(int), np.floor(xx).astype(int)
    sy, sx = yy - y0, xx - x0
    sy, sx = (sy * sy * (3 - 2 * sy))[:, None], (sx * sx * (3 - 2 * sx))[None, :]
    y1, x1 = (y0 + 1) % fh, (x0 + 1) % fw
    a, b = g[np.ix_(y0, x0)], g[np.ix_(y0, x1)]
    c, d = g[np.ix_(y1, x0)], g[np.ix_(y1, x1)]
    return (a * (1 - sx) + b * sx) * (1 - sy) + (c * (1 - sx) + d * sx) * sy


# ----------------------------------------------------------------------------- atlas regions (RGBA, PIL)
FONTS = {
    "bold": ["arialbd.ttf", "DejaVuSans-Bold.ttf"],
    "black": ["ariblk.ttf", "arialbd.ttf"],
    "condensed": ["bahnschrift.ttf", "arialbd.ttf"],
    "impact": ["impact.ttf", "ariblk.ttf"],
    "mono": ["consolab.ttf", "DejaVuSansMono-Bold.ttf"],
}
FONT_DIRS = [os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts"), "/usr/share/fonts/truetype/dejavu"]


def font(style: str, px: int):
    for name in FONTS.get(style, FONTS["bold"]):
        for d in FONT_DIRS:
            p = os.path.join(d, name)
            if os.path.exists(p):
                return ImageFont.truetype(p, px)
    return ImageFont.load_default(px)


def _rgba(h, a=1.0):
    c = hex_rgb(h)
    return tuple(int(v * 255 + 0.5) for v in c) + (int(a * 255 + 0.5),)


def _fit_text(draw, text, style, box_w, box_h, spacing=0.15):
    """Largest font size whose multiline text fits box_w x box_h."""
    lo, hi = 4, int(box_h * 1.5) + 2
    while lo < hi:
        mid = (lo + hi + 1) // 2
        f = font(style, mid)
        l, t, r, b = draw.multiline_textbbox((0, 0), text, font=f, spacing=int(mid * spacing), align="center")
        if r - l <= box_w and b - t <= box_h:
            lo = mid
        else:
            hi = mid - 1
    return font(style, lo), int(lo * spacing)


def draw_text(img, box, text, fg, style="bold", spacing=0.15):
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    f, sp = _fit_text(d, text, style, x1 - x0, y1 - y0, spacing)
    l, t, r, b = d.multiline_textbbox((0, 0), text, font=f, spacing=sp, align="center")
    ox = x0 + (x1 - x0 - (r - l)) / 2 - l
    oy = y0 + (y1 - y0 - (b - t)) / 2 - t
    d.multiline_text((ox, oy), text, font=f, fill=_rgba(fg), spacing=sp, align="center")


def region_image(spec: dict, rng) -> Image.Image:
    """Render one atlas region from its spec. Returns an RGBA PIL image of spec['px']."""
    w, h = spec["px"]
    kind = spec["kind"]
    S = 2  # supersample for clean edges
    W, H = w * S, h * S
    bg = spec.get("bg")
    img = Image.new("RGBA", (W, H), _rgba(bg) if bg else (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if kind == "text":
        pad = spec.get("pad", 0.06)
        draw_text(img, (W * pad, H * pad, W * (1 - pad), H * (1 - pad)), spec["text"], spec.get("fg", "#000000"),
                  spec.get("font", "bold"), spec.get("spacing", 0.15))
    elif kind == "stripes":
        # diagonal stripes, tileable along U: `n` stripe pairs across the width
        a, b = spec["colors"]
        n = spec.get("n", 4)
        period = W / n
        slope = math.tan(math.radians(spec.get("angle", 45))) * (1 if not spec.get("flip") else -1)
        for i in range(-n - 4, 2 * n + 4):
            x = i * period
            poly = [(x, H), (x + period / 2, H), (x + period / 2 + H * slope, 0), (x + H * slope, 0)]
            d.polygon(poly, fill=_rgba(a))
        img2 = Image.new("RGBA", (W, H), _rgba(b))
        img2.alpha_composite(img)
        img = img2
    elif kind == "plate":
        # sign plate: border colour frame, face, centred text
        border = spec.get("border", 0.05)
        bw = int(min(W, H) * border)
        d.rectangle((0, 0, W - 1, H - 1), fill=_rgba(spec.get("border_color", "#0C0C0C")))
        r = spec.get("radius", 0.06) * min(W, H)
        d.rounded_rectangle((bw, bw, W - 1 - bw, H - 1 - bw), radius=r, fill=_rgba(spec["face"]))
        if spec.get("text"):
            pad = border + spec.get("pad", 0.08)
            draw_text(img, (W * pad, H * pad, W * (1 - pad), H * (1 - pad)), spec["text"], spec.get("fg", "#0C0C0C"),
                      spec.get("font", "bold"), spec.get("spacing", 0.15))
    elif kind == "diamond":
        # warning diamond (transparent corners -> use with kit_cutout)
        bw = spec.get("border", 0.05) * W
        d.polygon([(W / 2, 0), (W, H / 2), (W / 2, H), (0, H / 2)], fill=_rgba(spec.get("border_color", "#0C0C0C")))
        d.polygon([(W / 2, bw * 1.5), (W - bw * 1.5, H / 2), (W / 2, H - bw * 1.5), (bw * 1.5, H / 2)],
                  fill=_rgba(spec["face"]))
        if spec.get("text"):
            draw_text(img, (W * 0.3, H * 0.25, W * 0.7, H * 0.75), spec["text"], spec.get("fg", "#0C0C0C"),
                      spec.get("font", "black"))
    elif kind == "badge":
        # police-style shield badge
        pts = [(0.5, 0.0), (0.95, 0.12), (0.9, 0.62), (0.5, 1.0), (0.1, 0.62), (0.05, 0.12)]
        d.polygon([(x * W, y * H) for x, y in pts], fill=_rgba(spec.get("border_color", "#8A6A10")))
        inner = [(0.5 + (x - 0.5) * 0.86, 0.07 + y * 0.86) for x, y in pts]
        d.polygon([(x * W, y * H) for x, y in inner], fill=_rgba(spec["face"]))
        if spec.get("text"):
            draw_text(img, (W * 0.22, H * 0.28, W * 0.78, H * 0.62), spec["text"], spec.get("fg", "#141619"),
                      spec.get("font", "black"))
    elif kind == "fn":
        img = spec["fn"](img, rng)
    else:
        raise ValueError("unknown region kind " + kind)
    if spec.get("grime", 0) > 0:
        g = grime_tile(max(W, H), rng)[:H, :W]
        a = np.asarray(img, dtype=float) / 255.0
        a[..., :3] *= (1 - spec["grime"] * (1 - g))[..., None]
        img = Image.fromarray(to_u8(a))
    return img.resize((w, h), Image.LANCZOS)
