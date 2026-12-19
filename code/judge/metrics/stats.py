"""J1 statistics: `material_stats` on texture maps, `image_stats` on rendered crops (C23, blackboard Shared APIs).

Output layout (JSON-safe, consumed by `compare`):
  scalars  {key: value}            whole-map values checked against the reference P10-P90
  crops    [9 x {scalars, rough_hist, texstats{map}, dists{map}, swd{map}}]   3 x 3 grid; scalars / rough_hist on
           native cells, texstats / DISTS / SWD on judge crops (0.25 m resampled to 1024 px/m, 256 px)
  albedo / metallic / normal / roughness / ao / height / density   readable sections
"""
from __future__ import annotations

import numpy as np

from . import bands as B
from . import dists_iqa as D
from . import swd_patch as S
from . import thresholds as T
from .core import (LUM_W, decode_normal, gray, grid_cells, judge_crops, lin_to_srgb, pct, r5, resize, rgb,
                   srgb_to_lin)

VERSION = "j1-1"


def _match(a: np.ndarray, shape) -> np.ndarray:
    return a if a.shape[:2] == tuple(shape[:2]) else resize(a, shape[0], shape[1])


def rough_hist(r: np.ndarray) -> list:
    h, _ = np.histogram(np.clip(r, 0, 1), bins=T.ROUGH_BINS, range=(0, 1))
    return [float(x) for x in h / max(1, h.sum())]


def hist_w1(a: list, b: list) -> float:
    """Wasserstein-1 between two histograms on [0, 1] (bin width 1 / bins)."""
    return float(np.sum(np.abs(np.cumsum(a) - np.cumsum(b))) / len(a))


def _albedo(alb, met, cls):
    lin = srgb_to_lin(rgb(alb))
    Y = lin @ LUM_W
    Ys = lin_to_srgb(Y) * 255.0
    if met is None:
        m = np.full(Y.shape, 1.0 if cls == "bare_metal" else 0.0, np.float32)
    else:
        m = _match(gray(met), Y.shape)
    metal = m >= T.METAL_MIN
    diel = m <= T.DIELECTRIC_MAX
    out = {"lum_lin": pct(Y), "lum_srgb": pct(Ys), "mean_linear": [float(v) for v in lin.reshape(-1, 3).mean(0)],
           "m3_mean": float(lin.mean()), "frac_metal_texels": float(metal.mean())}
    yd = Ys[diel]
    out["dielectric"] = {
        "frac": float(diel.mean()),
        "lt30": float(np.mean(yd < T.ALBEDO_FAIL_LO)) if yd.size else None,
        "lt50": float(np.mean(yd < T.ALBEDO_WARN_LO)) if yd.size else None,
        "gt240": float(np.mean(yd > T.ALBEDO_FAIL_HI)) if yd.size else None,
        "lum_lin": pct(Y[diel]) if yd.size else None,
    }
    fl = T.CLASS_FLOOR_LIN.get(cls)
    if fl is not None and yd.size:
        out["dielectric"]["lt_class_floor"] = float(np.mean(Y[diel] < fl))
    if metal.any():
        lm = lin[metal]
        out["metal"] = {"m3_mean": float(lm.mean()), "y_srgb_p50": float(np.median(Ys[metal]))}
    mu, sd = float(Y.mean()), float(Y.std())
    out["lum_cv"] = sd / mu if mu > 1e-6 else 0.0
    return out, Y


def _cells(a, n=T.CROP_GRID):
    return [a[y0:y0 + h, x0:x0 + w] for (y0, x0, h, w) in grid_cells(a.shape, n)]


def _normal_texstats(sx, sy, ppm, periodic):
    pyr = B.pyramid(sx.shape[0], sx.shape[1], ppm, periodic)
    a = B.texstats(sx, ppm, periodic, pyr)
    b = B.texstats(sy, ppm, periodic, pyr)
    return {k: (a[k] + b[k]) / 2 for k in a if k in b}


def material_stats(maps: dict, tile_m: float, cls: str, crops: bool = True) -> dict:
    """J1 statistics of one material's maps. maps keys: albedo (sRGB uint8 HxWx3), normal (OpenGL +Y uint8),
    roughness, metallic, ao, height (linear); any may be missing. `tile_m` = metres per map width, `cls` = category."""
    st = {"version": VERSION, "kind": "material", "cls": cls, "tile_m": float(tile_m), "px": {}, "density": {},
          "scalars": {}, "crops": []}
    maps = {k: v for k, v in maps.items() if v is not None}
    for k, a in maps.items():
        st["px"][k] = [int(a.shape[0]), int(a.shape[1])]
        st["density"][f"{k}_px_per_m"] = a.shape[1] / tile_m
    sc = st["scalars"]
    alb, nrm, rgh, met = maps.get("albedo"), maps.get("normal"), maps.get("roughness"), maps.get("metallic")
    Y = sx = sy = r = None
    if alb is not None:
        st["albedo"], Y = _albedo(alb, met, cls)
        sc["albedo.lum_p50"] = st["albedo"]["lum_lin"]["p50"]
        sc["albedo.lum_cv"] = st["albedo"]["lum_cv"]
    if met is not None:
        m = gray(met)
        st["metallic"] = {"mean": float(m.mean()), "frac_metal": float(np.mean(m >= T.METAL_MIN)),
                          "frac_dielectric": float(np.mean(m <= T.DIELECTRIC_MAX)),
                          "frac_grey": float(np.mean((m > T.GREY_LO) & (m < T.GREY_HI)))}
    if nrm is not None:
        sx, sy, _, uerr = decode_normal(nrm)
        ppm = nrm.shape[1] / tile_m
        be = B.band_energy([sx, sy], ppm, periodic=True)
        st["normal"] = {"unit_err": uerr, "bands": be["bands"], "total": be["total"], "nyquist": be["nyquist"],
                        "fundamental": be["fundamental"], "shape": B.band_shape(be["bands"], nyquist=be["nyquist"])}
        sc["normal.total"] = be["total"]
        for c, v in be["bands"].items():
            if v is not None:
                sc[f"normal.band_{c}"] = v
    if rgh is not None:
        r = gray(rgh)
        st["roughness"] = {"hist": rough_hist(r), "mean": float(r.mean()), "std": float(r.std()), **pct(r)}
        sc["roughness.mean"] = float(r.mean())
        sc["roughness.std"] = float(r.std())
        sc["roughness.p50"] = float(np.median(r))
    for k in ("ao", "height"):
        if k in maps:
            g = gray(maps[k])
            st[k] = {"mean": float(g.mean()), "std": float(g.std()), **pct(g)}
    if crops:
        st["crops"] = _material_crops(maps, tile_m, Y, sx, sy, r)
    return r5(st)


def _material_crops(maps, tile_m, Y, sx, sy, r):
    n = T.CROP_GRID * T.CROP_GRID
    out = [{"scalars": {}, "texstats": {}, "dists": {}, "swd": {}} for _ in range(n)]
    # native cells: scalars + roughness histograms (noise floors of the scalar checks)
    if Y is not None:
        for o, c in zip(out, _cells(Y)):
            o["scalars"]["albedo.lum_p50"] = float(np.median(c))
            o["scalars"]["albedo.lum_cv"] = float(c.std() / c.mean()) if c.mean() > 1e-6 else 0.0
    if sx is not None:
        ppm = maps["normal"].shape[1] / tile_m
        for o, cx, cy in zip(out, _cells(sx), _cells(sy)):
            be = B.band_energy([cx, cy], ppm, periodic=False)
            o["scalars"]["normal.total"] = be["total"]
            for c, v in be["bands"].items():
                if v is not None:
                    o["scalars"][f"normal.band_{c}"] = v
    if r is not None:
        for o, c in zip(out, _cells(r)):
            o["rough_hist"] = rough_hist(c)
            o["scalars"].update({"roughness.mean": float(c.mean()), "roughness.std": float(c.std()),
                                 "roughness.p50": float(np.median(c))})
    # judge crops: one physical scale for every map
    jp = T.JUDGE_PX_PER_M
    if "albedo" in maps:
        a = rgb(maps["albedo"])
        for o, c in zip(out, judge_crops(a, a.shape[1] / tile_m, tile_m)):
            c = np.clip(c, 0, 1)
            lum = lin_to_srgb(srgb_to_lin(c) @ LUM_W)
            o["texstats"]["albedo"] = B.texstats(lum, jp)
            o["dists"]["albedo"] = D.feature_means(c)
            o["swd"]["albedo"] = S.summary(c)
    if sx is not None:
        ppm = maps["normal"].shape[1] / tile_m
        nimg = rgb(maps["normal"])
        for o, cx, cy, cn in zip(out, judge_crops(sx, ppm, tile_m), judge_crops(sy, ppm, tile_m),
                                 judge_crops(nimg, ppm, tile_m)):
            o["texstats"]["normal"] = _normal_texstats(cx, cy, jp, False)
            o["dists"]["normal"] = D.feature_means(np.clip(cn, 0, 1))
            o["swd"]["normal"] = S.summary(np.stack([cx, cy], -1))
    if r is not None:
        for o, c in zip(out, judge_crops(r, r.shape[1] / tile_m, tile_m)):
            o["texstats"]["roughness"] = B.texstats(c, jp)
            o["swd"]["roughness"] = S.summary(c)
    return out


def image_stats(img: np.ndarray, m_per_px: float, crops: bool = True) -> dict:
    """J1 statistics of a rendered image / crop (sRGB). Bands of luminance in cycles/m (Hann-windowed), texture
    statistics, DISTS feature means, SWD summary; plus a 3 x 3 grid of cells when the image is >= 192 px."""
    x = rgb(img)
    ppm = 1.0 / float(m_per_px)
    Ylin = srgb_to_lin(x) @ LUM_W
    lum = lin_to_srgb(Ylin)
    st = {"version": VERSION, "kind": "image", "px_per_m": ppm, "px": [int(x.shape[0]), int(x.shape[1])],
          "lum": pct(lum), "scalars": {}, "crops": []}
    be = B.band_energy(lum, ppm, periodic=False)
    st["bands"] = be["bands"]
    st["shape"] = B.band_shape(be["bands"], nyquist=be["nyquist"])
    sc = st["scalars"]
    sc["lum.p50"] = float(np.median(lum))
    sc["lum.cv"] = float(lum.std() / lum.mean()) if lum.mean() > 1e-6 else 0.0
    sc["lum.total"] = be["total"]
    for c, v in be["bands"].items():
        if v is not None:
            sc[f"lum.band_{c}"] = v
    st["texstats"] = B.texstats(lum, ppm)
    if crops:
        n = T.CROP_GRID
        cells = grid_cells(x.shape, n) if min(x.shape[:2]) >= 64 * n else [(0, 0, x.shape[0], x.shape[1])]
        for (y0, x0, h, w) in cells:
            c, cl = x[y0:y0 + h, x0:x0 + w], lum[y0:y0 + h, x0:x0 + w]
            cb = B.band_energy(cl, ppm, periodic=False)
            s2 = {"lum.p50": float(np.median(cl)), "lum.cv": float(cl.std() / cl.mean()) if cl.mean() > 1e-6 else 0.0,
                  "lum.total": cb["total"]}
            s2.update({f"lum.band_{k}": v for k, v in cb["bands"].items() if v is not None})
            st["crops"].append({"scalars": s2, "texstats": {"image": B.texstats(cl, ppm)},
                                "dists": {"image": D.feature_means(c)}, "swd": {"image": S.summary(c)}})
    return r5(st)
