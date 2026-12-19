"""Shared helpers for J1: colour conversion, map decoding, resampling, crop grids. numpy / pillow only."""
from __future__ import annotations

import numpy as np
from PIL import Image

from . import thresholds as T

# Rec.709 luminance weights on LINEAR rgb (paper_pbr-guide.md helpers `Y`)
LUM_W = np.array([0.2126729, 0.7151522, 0.0721750], np.float32)


def to_float(a) -> np.ndarray:
    """uint8 / uint16 / float image -> float32 in [0, 1]."""
    a = np.asarray(a)
    if a.dtype == np.uint8:
        return a.astype(np.float32) / 255.0
    if a.dtype == np.uint16:
        return a.astype(np.float32) / 65535.0
    if a.dtype == bool:
        return a.astype(np.float32)
    a = a.astype(np.float32)
    if a.size and float(np.nanmax(a)) > 1.5:   # float image stored 0..255
        a = a / 255.0
    return a


def srgb_to_lin(s: np.ndarray) -> np.ndarray:
    s = np.asarray(s, np.float32)
    return np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4).astype(np.float32)


def lin_to_srgb(y: np.ndarray) -> np.ndarray:
    y = np.clip(np.asarray(y, np.float32), 0, None)
    return np.where(y <= 0.0031308, 12.92 * y, 1.055 * np.power(y, 1 / 2.4) - 0.055).astype(np.float32)


def rgb(a) -> np.ndarray:
    """-> float HxWx3 (gray broadcast, alpha dropped)."""
    a = to_float(a)
    if a.ndim == 2:
        a = np.repeat(a[..., None], 3, -1)
    return a[..., :3]


def gray(a) -> np.ndarray:
    """Data map (roughness, metallic, ao, height): first channel, linear, float [0, 1]."""
    a = to_float(a)
    return a if a.ndim == 2 else a[..., 0]


def lum_lin(albedo_srgb) -> np.ndarray:
    """sRGB albedo -> linear luminance Y (Rec.709)."""
    return srgb_to_lin(rgb(albedo_srgb)) @ LUM_W


def decode_normal(n, strength: float = 1.0):
    """OpenGL (+Y) tangent normal map -> (sx, sy, nz, unit_err): slope field of the implied height (m/m).

    slope = -n.xy / n.z (dimensionless), so slope variance compares across tile sizes when measured per band in
    cycles/m. `strength` scales n.xy like the shader (surface.gdshaderinc `o.tn.xy *= normal_strength`)."""
    c = rgb(n)
    v = c * 2.0 - 1.0
    unit_err = float(np.mean(np.abs(np.linalg.norm(v, axis=-1) - 1.0)))   # paper_pbr-guide.md N1
    nx, ny, nz = v[..., 0] * strength, v[..., 1] * strength, np.clip(v[..., 2], 0.05, None)
    return (-nx / nz).astype(np.float32), (-ny / nz).astype(np.float32), nz, unit_err


def encode_normal(sx, sy) -> np.ndarray:
    """slope field -> uint8 OpenGL normal map (inverse of decode_normal)."""
    v = np.stack([-sx, -sy, np.ones_like(sx)], -1)
    v /= np.linalg.norm(v, axis=-1, keepdims=True)
    return np.clip(np.round((v * 0.5 + 0.5) * 255), 0, 255).astype(np.uint8)


def resize(a: np.ndarray, h: int, w: int) -> np.ndarray:
    """Lanczos resize of a float image (any channel count), per channel in PIL 'F' mode."""
    a = np.asarray(a, np.float32)
    if a.shape[0] == h and a.shape[1] == w:
        return a.copy()
    if a.ndim == 2:
        return np.asarray(Image.fromarray(a, "F").resize((w, h), Image.LANCZOS), np.float32)
    return np.stack([resize(a[..., i], h, w) for i in range(a.shape[2])], -1)


def wrap_region(a: np.ndarray, y0: int, x0: int, h: int, w: int) -> np.ndarray:
    """Region of a tiling map with wrap-around."""
    ys = np.arange(y0, y0 + h) % a.shape[0]
    xs = np.arange(x0, x0 + w) % a.shape[1]
    return a[ys][:, xs]


def grid_cells(shape, n: int = T.CROP_GRID):
    """n x n native cells (y0, x0, h, w) covering the image."""
    H, W = shape[:2]
    h, w = H // n, W // n
    return [(i * h, j * w, h, w) for i in range(n) for j in range(n)]


def judge_crops(a: np.ndarray, px_per_m: float, tile_m: float | None, n: int = T.CROP_GRID,
                out_px: int = T.CROP_PX, judge_px_per_m: float = T.JUDGE_PX_PER_M):
    """n x n crops at one physical scale: each crop covers out_px / judge_px_per_m metres (0.25 m), resampled to
    out_px. Crop centres sit on an n x n grid over the map (wrap for tiling maps), so every map is sampled the same
    way (paper_dists.md req. 9: grid, never "most textured")."""
    H, W = a.shape[:2]
    src = max(2, int(round(out_px / judge_px_per_m * px_per_m)))
    periodic = tile_m is not None
    out = []
    for i in range(n):
        for j in range(n):
            cy, cx = int((i + 0.5) * H / n), int((j + 0.5) * W / n)
            if periodic:
                reg = wrap_region(a, cy - src // 2, cx - src // 2, src, src)
            else:
                s = min(src, H, W)
                y0 = int(np.clip(cy - s // 2, 0, H - s)); x0 = int(np.clip(cx - s // 2, 0, W - s))
                reg = a[y0:y0 + s, x0:x0 + s]
            out.append(resize(reg, out_px, out_px))
    return out


def pct(a, qs=(1, 5, 10, 50, 90, 95, 99)) -> dict:
    a = np.asarray(a, np.float64).ravel()
    if a.size == 0:
        return {f"p{q}": None for q in qs}
    v = np.percentile(a, qs)
    return {f"p{q}": round(float(x), 5) for q, x in zip(qs, v)}


def r5(x):
    """Round floats (recursively) for compact JSON."""
    if isinstance(x, dict):
        return {k: r5(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [r5(v) for v in x]
    if isinstance(x, (float, np.floating)):
        x = float(x)
        if not np.isfinite(x):
            return None
        return float(f"{x:.6g}")
    if isinstance(x, np.integer):
        return int(x)
    return x


def load_image(path) -> np.ndarray:
    im = Image.open(path)
    if im.mode in ("I;16", "I;16B", "I"):
        return np.asarray(im).astype(np.uint16)
    if im.mode not in ("RGB", "RGBA", "L"):
        im = im.convert("RGBA" if "A" in im.mode else "RGB")
    return np.asarray(im)
