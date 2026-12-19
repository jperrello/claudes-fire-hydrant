"""Patch sliced-Wasserstein distance (paper_vlmaterial.md req. 2b; Heitz et al. CVPR 2021 / Bonneel 2015).

Numpy only: 5x5 patch vectors (all channels) at scales 1, 1/2, 1/4, projected on 64 fixed random unit directions
(seed 0), each projection summarised by Q quantiles. SWD = sqrt(mean over scales and projections of the mean
squared quantile difference). Quantile summaries are stored in stats, so distances need no pixels later.
"""
from __future__ import annotations

import numpy as np

from . import thresholds as T

_DIRS: dict[int, np.ndarray] = {}


def _dirs(dim: int) -> np.ndarray:
    if dim not in _DIRS:
        rng = np.random.default_rng(T.SWD_SEED)
        d = rng.normal(size=(dim, T.SWD_PROJ))
        _DIRS[dim] = d / np.linalg.norm(d, axis=0, keepdims=True)
    return _DIRS[dim]


def _patches(x: np.ndarray, p: int) -> np.ndarray:
    if x.ndim == 2:
        x = x[..., None]
    v = np.lib.stride_tricks.sliding_window_view(x, (p, p), axis=(0, 1))   # H', W', C, p, p
    return v.reshape(v.shape[0] * v.shape[1], -1)


def _down(x: np.ndarray, s: int) -> np.ndarray:
    if s == 1:
        return x
    h, w = (x.shape[0] // s) * s, (x.shape[1] // s) * s
    x = x[:h, :w]
    return x.reshape(h // s, s, w // s, s, *x.shape[2:]).mean((1, 3))


def summary(img: np.ndarray) -> list:
    """Quantile summary [scale][proj][q] of a float image (H x W or H x W x C)."""
    x = np.asarray(img, np.float32)
    qs = (np.arange(T.SWD_QUANTILES) + 0.5) / T.SWD_QUANTILES
    out = []
    for s in T.SWD_SCALES:
        xs = _down(x, s)
        if min(xs.shape[:2]) < T.SWD_PATCH + 2:
            out.append(None)
            continue
        P = _patches(xs, T.SWD_PATCH)
        proj = P @ _dirs(P.shape[1]).astype(np.float32)
        q = np.quantile(proj, qs, axis=0).T        # proj x Q
        out.append([[float(f"{v:.5g}") for v in row] for row in q])
    return out


def distance(sa: list, sb: list) -> float | None:
    acc = []
    for a, b in zip(sa or [], sb or []):
        if a is None or b is None:
            continue
        a, b = np.asarray(a), np.asarray(b)
        if a.shape != b.shape:
            continue
        acc.append(np.mean((a - b) ** 2))
    return float(np.sqrt(np.mean(acc))) if acc else None


def swd(img_a, img_b) -> float | None:
    return distance(summary(img_a), summary(img_b))
