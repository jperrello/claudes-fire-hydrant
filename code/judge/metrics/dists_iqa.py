"""DISTS (Ding, Ma, Wang, Simoncelli, TPAMI 2020; paper_dists.md) with a numpy filter-bank stand-in.

Backends
- "vgg16": exact DISTS. torchvision VGG16 (ImageNet IMAGENET1K_V1, sha 397923af) with every max-pool replaced by
  the 5x5 Hanning l2 pool, stride 2 (Eq. 1, p. 3), stages RGB / conv1_2 / conv2_2 / conv3_3 / conv4_3 / conv5_3
  (1475 channels), c1 = c2 = 1e-6 (p. 7), the authors' learned alpha / beta (DISTS_pytorch weights.pt, exported to
  `dists_alpha_beta.npz`, sha256 f445672c...: sum alpha 0.876 > sum beta 0.124, texture term dominates, p. 12).
  Port of the authors' DISTS_pt.py. Input rescaled so the short side is 256 px (p. 7).
- "fbank": torch-free stand-in (paper_dists.md option 3): RGB + 4-level Gaussian pyramid of rectified oriented
  derivative / centre-surround filters on opponent channels, same l / s terms, uniform weights. It loses the learned
  calibration (TQD SRCC ~0.4-0.68 for this model family, p. 9): fallback only.

Env `GAME2_NO_TORCH=1` forces the stand-in. `backend()` says which one is active.

For two DIFFERENT crops of a material the structure term needs co-located features and falls toward 0 (paper_dists
caveat), so material comparisons use the texture term only: `texture_distance(mu_a, mu_b)` = 1 - sum(alpha l)/sum(alpha)
on stored per-channel feature means. Aligned images (ladder rungs, same framing) use the full D (`dists`).
"""
from __future__ import annotations

import os
from pathlib import Path

import numpy as np
from scipy import ndimage

from . import thresholds as T
from .core import resize, rgb

HERE = Path(__file__).resolve().parent
_MODEL = None
_STATE = {"backend": None, "why": ""}


# ------------------------------------------------------------------------------------------------ torch
def _load_torch():
    global _MODEL
    if os.environ.get("GAME2_NO_TORCH"):
        _STATE.update(backend="fbank", why="GAME2_NO_TORCH set")
        return None
    if _MODEL is not None:
        _STATE.update(backend="vgg16", why="exact DISTS (torch)")
        return _MODEL
    try:
        import torch
        import torch.nn as nn
        import torch.nn.functional as F
        import torchvision
    except Exception as e:  # noqa: BLE001
        _STATE.update(backend="fbank", why=f"torch unavailable: {type(e).__name__}")
        return None
    try:
        vgg = torchvision.models.vgg16(weights=torchvision.models.VGG16_Weights.IMAGENET1K_V1).features.eval()
    except Exception as e:  # noqa: BLE001
        _STATE.update(backend="fbank", why=f"VGG16 weights unavailable: {e}")
        return None

    class L2pool(nn.Module):
        def __init__(self, ch):
            super().__init__()
            a = np.hanning(5)[1:-1]
            g = torch.tensor(a[:, None] * a[None, :], dtype=torch.float32)
            g = g / g.sum()
            self.register_buffer("filt", g[None, None].repeat(ch, 1, 1, 1))
            self.ch = ch

        def forward(self, x):
            out = F.conv2d(x * x, self.filt, stride=2, padding=1, groups=self.ch)
            return (out + 1e-12).sqrt()

    stages = [nn.Sequential(*[vgg[i] for i in range(0, 4)]),
              nn.Sequential(L2pool(64), *[vgg[i] for i in range(5, 9)]),
              nn.Sequential(L2pool(128), *[vgg[i] for i in range(10, 16)]),
              nn.Sequential(L2pool(256), *[vgg[i] for i in range(17, 23)]),
              nn.Sequential(L2pool(512), *[vgg[i] for i in range(24, 30)])]
    for s in stages:
        s.eval()
        for p in s.parameters():
            p.requires_grad = False
    _MODEL = {"torch": torch, "stages": stages,
              "mean": torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1),
              "std": torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1)}
    _STATE.update(backend="vgg16", why="exact DISTS (torch)")
    return _MODEL


def backend() -> str:
    _load_torch()
    return _STATE["backend"]


def backend_why() -> str:
    _load_torch()
    return _STATE["why"]


def _alpha_beta(nch: list[int], name: str):
    if name == "vgg16":
        w = np.load(HERE / "dists_alpha_beta.npz")
        a, b = w["alpha"].astype(np.float64), w["beta"].astype(np.float64)
    else:
        n = sum(nch)
        a, b = np.full(n, 0.5 / n), np.full(n, 0.5 / n)
    s = a.sum() + b.sum()
    return a / s, b / s


def _prep(img) -> np.ndarray:
    """-> float RGB [0, 1], short side 256 (paper_dists p. 7)."""
    x = rgb(img)
    h, w = x.shape[:2]
    if min(h, w) != T.CROP_PX:
        k = T.CROP_PX / min(h, w)
        x = resize(x, max(1, round(h * k)), max(1, round(w * k)))
    return np.clip(x, 0, 1)


def _feats_torch(x: np.ndarray) -> list[np.ndarray]:
    M = _MODEL
    torch = M["torch"]
    with torch.no_grad():
        t = torch.from_numpy(np.ascontiguousarray(x.transpose(2, 0, 1)))[None].float()
        out = [t[0].numpy().astype(np.float64)]
        h = (t - M["mean"]) / M["std"]
        for s in M["stages"]:
            h = s(h)
            out.append(h[0].numpy().astype(np.float64))
    return out


# ------------------------------------------------------------------------------------------------ fbank
def _fbank_level(img3: np.ndarray) -> list[np.ndarray]:
    L = img3.mean(-1)
    RG = img3[..., 0] - img3[..., 1]
    BY = (img3[..., 0] + img3[..., 1]) / 2 - img3[..., 2]
    out = []
    for c in (L, RG, BY):
        gx = ndimage.gaussian_filter(c, 1.0, order=(0, 1), mode="reflect")
        gy = ndimage.gaussian_filter(c, 1.0, order=(1, 0), mode="reflect")
        for th in np.arange(4) * np.pi / 4:
            d = np.cos(th) * gx + np.sin(th) * gy
            out += [np.maximum(d, 0), np.maximum(-d, 0)]
        dog = ndimage.gaussian_filter(c, 1.0) - ndimage.gaussian_filter(c, 1.6)
        out += [np.maximum(dog, 0), np.maximum(-dog, 0)]
    return out


def _feats_fbank(x: np.ndarray) -> list[np.ndarray]:
    out = [x.transpose(2, 0, 1).astype(np.float64)]
    cur = x.astype(np.float64)
    a = np.hanning(5)[1:-1]
    g = np.outer(a, a); g /= g.sum()
    for lvl in range(4):
        out.append(np.stack(_fbank_level(cur)))
        cur = np.stack([ndimage.convolve(cur[..., i], g, mode="reflect")[::2, ::2] for i in range(3)], -1)
    return out


def features(img) -> tuple[str, list[np.ndarray]]:
    x = _prep(img)
    if _load_torch() is not None:
        return "vgg16", _feats_torch(x)
    return "fbank", _feats_fbank(x)


def feature_means(img) -> dict:
    """Per-channel feature means (the DISTS texture statistics) for storage: {"backend", "mu": [...]}."""
    name, fs = features(img)
    mu = np.concatenate([f.reshape(f.shape[0], -1).mean(1) for f in fs])
    return {"backend": name, "mu": [float(f"{v:.6g}") for v in mu], "nch": [int(f.shape[0]) for f in fs]}


def texture_distance(fa: dict, fb: dict) -> float | None:
    """DISTS texture term only, from stored means: 1 - sum(alpha l) / sum(alpha). None when backends differ."""
    if not fa or not fb or fa.get("backend") != fb.get("backend"):
        return None
    a, _ = _alpha_beta(fa["nch"], fa["backend"])
    x, y = np.asarray(fa["mu"]), np.asarray(fb["mu"])
    c = T.DISTS_C
    l = (2 * x * y + c) / (x * x + y * y + c)
    return float(1.0 - np.sum(a * l) / np.sum(a))


def dists(img_a, img_b) -> dict:
    """Full DISTS D (Eq. 7) between two ALIGNED images (same framing); sizes are matched to a's after the 256 px
    rescale. Returns {"D", "texture", "structure", "backend"} with texture = 1 - sum(alpha l)/sum(alpha) and
    structure = 1 - sum(beta s)/sum(beta) reported separately (paper_dists req. 2)."""
    xa = _prep(img_a)
    xb = rgb(img_b)
    xb = np.clip(resize(xb, xa.shape[0], xa.shape[1]), 0, 1)
    if _load_torch() is not None:
        name, fa, fb = "vgg16", _feats_torch(xa), _feats_torch(xb)
    else:
        name, fa, fb = "fbank", _feats_fbank(xa), _feats_fbank(xb)
    nch = [f.shape[0] for f in fa]
    alpha, beta = _alpha_beta(nch, name)
    c1 = c2 = T.DISTS_C
    L, S = [], []
    for f0, f1 in zip(fa, fb):
        a = f0.reshape(f0.shape[0], -1); b = f1.reshape(f1.shape[0], -1)
        ma, mb = a.mean(1), b.mean(1)
        va, vb = a.var(1), b.var(1)
        cov = (a * b).mean(1) - ma * mb
        L.append((2 * ma * mb + c1) / (ma ** 2 + mb ** 2 + c1))
        S.append((2 * cov + c2) / (va + vb + c2))
    L, S = np.concatenate(L), np.concatenate(S)
    D = 1.0 - float(np.sum(alpha * L) + np.sum(beta * S))
    return {"D": D, "texture": float(1 - np.sum(alpha * L) / np.sum(alpha)),
            "structure": float(1 - np.sum(beta * S) / np.sum(beta)), "backend": name}
