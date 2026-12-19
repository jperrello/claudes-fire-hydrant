"""Octave bands in PHYSICAL frequency (cycles/m) and Portilla-Simoncelli-style texture statistics.

Bands are log-radial raised-cosine masks centred on fixed physical frequencies (thresholds.BAND_CENTRES), so a
2 m / 1024 px map and a 4 m / 4096 px scan are measured on the same band grid. The squared masks partition unity
(cos^2 + sin^2 between neighbouring octaves), so band variances add up to the total variance (Parseval): this is the
radial part of the frequency-domain steerable pyramid (Simoncelli & Freeman 1995; Portilla & Simoncelli, IJCV 2000,
cited in paper_dists.md). Oriented sub-bands use one-sided angular masks cos^(K-1) (K = 4 orientations), giving
complex responses whose real part is the steerable band and whose modulus is the local magnitude.
"""
from __future__ import annotations

import numpy as np
from scipy import fft as sfft

from . import thresholds as T

N_ORIENT = 4


def _freq(h: int, w: int, px_per_m: float):
    fy = sfft.fftfreq(h)[:, None] * px_per_m
    fx = sfft.fftfreq(w)[None, :] * px_per_m
    r = np.hypot(fy, fx)
    th = np.arctan2(fy, fx)
    return r, th


def _radial(r: np.ndarray, c: float) -> np.ndarray:
    with np.errstate(divide="ignore"):
        x = np.log2(np.where(r > 0, r, 1e-30) / c)
    m = np.where(np.abs(x) < 1.0, np.cos(np.pi / 2 * x), 0.0)
    m[r == 0] = 0.0
    return m


def hann2(h: int, w: int) -> np.ndarray:
    return np.outer(np.hanning(h), np.hanning(w)).astype(np.float32)


def band_energy(fields, px_per_m: float, periodic: bool = True, centres=None) -> dict:
    """Variance per octave band of one field or the sum over several fields (e.g. slope x + slope y).

    Returns {"bands": {centre: energy | None}, "total": var, "nyquist": c/m, "fundamental": c/m}. Bands above the
    map's Nyquist carry 0 (the map has no energy there: that IS the measurement); bands below the fundamental (one
    cycle per map) are None (unknown). Non-periodic fields (render crops) are Hann-windowed, energy renormalised."""
    centres = centres or T.BAND_CENTRES
    if isinstance(fields, np.ndarray):
        fields = [fields]
    h, w = fields[0].shape
    r, _ = _freq(h, w, px_per_m)
    win = None if periodic else hann2(h, w)
    wnorm = 1.0 if win is None else float(np.mean(win ** 2))
    P = np.zeros((h, w), np.float64)
    tot = 0.0
    for f in fields:
        f = np.asarray(f, np.float64)
        f = f - f.mean()
        tot += float(f.var())
        if win is not None:
            f = f * win
        F = sfft.fft2(f, workers=-1)
        P += (np.abs(F) ** 2) / (h * w) ** 2 / wnorm
    nyq = px_per_m / 2.0
    fund = px_per_m / min(h, w)
    out = {}
    for c in centres:
        if c > nyq * 2:              # the whole raised-cosine support [c/2, 2c] is above Nyquist
            out[f"{c:g}"] = 0.0
        elif c < fund:
            out[f"{c:g}"] = None
        else:
            out[f"{c:g}"] = float(np.sum(P * _radial(r, c) ** 2))
    return {"bands": out, "total": tot, "nyquist": nyq, "fundamental": fund}


def band_shape(bands: dict, ratio: float = T.BAND_SHAPE_RATIO, nyquist: float | None = None) -> dict:
    """Reference-free stacked-band test: each band vs the log-linear interpolation of its two neighbours.
    Natural surfaces have smooth (power-law) slope spectra; a band > `ratio` x its neighbours' fit is a stacked layer
    (code_matlib.md section 3, "stucco"). OURS."""
    ks = [k for k, v in bands.items() if v is not None and v > T.BAND_MIN_ENERGY
          and (nyquist is None or float(k) <= nyquist)]
    out = {}
    for i in range(1, len(ks) - 1):
        if nyquist is not None and 2 * float(ks[i]) > 1.25 * nyquist:   # upper neighbour cut by Nyquist: no fit
            continue
        a, b, c = bands[ks[i - 1]], bands[ks[i]], bands[ks[i + 1]]
        fit = float(np.sqrt(a * c))
        out[ks[i]] = b / fit if fit > 0 else None
    return out


class Pyramid:
    """Complex steerable pyramid in the frequency domain at fixed physical band centres."""

    def __init__(self, h: int, w: int, px_per_m: float, periodic: bool = False):
        self.h, self.w, self.ppm = h, w, px_per_m
        r, th = _freq(h, w, px_per_m)
        nyq, fund = px_per_m / 2.0, px_per_m / min(h, w)
        self.centres = [c for c in T.BAND_CENTRES if 2 * fund <= c <= nyq]
        K = N_ORIENT
        self.radial = {c: _radial(r, c) for c in self.centres}
        self.angular = []
        for j in range(K):
            d = np.angle(np.exp(1j * (th - np.pi * j / K)))       # wrap to (-pi, pi]
            a = np.where(np.abs(d) < np.pi / 2, np.cos(d) ** (K - 1), 0.0)
            self.angular.append(2.0 * a)
        self.periodic = periodic
        self.win = None if periodic else hann2(h, w)
        self.wnorm = 1.0 if self.win is None else float(np.mean(self.win ** 2))

    def decompose(self, f: np.ndarray) -> dict:
        f = np.asarray(f, np.float64)
        f = f - f.mean()
        if self.win is not None:
            f = f * self.win
        F = sfft.fft2(f.astype(np.float32), workers=-1)          # complex64: half the memory
        out = {}
        for c in self.centres:
            Fr = F * self.radial[c].astype(np.float32)
            out[c] = [sfft.ifft2(Fr * a.astype(np.float32), workers=-1) for a in self.angular]
        return out


_PYR: dict = {}


def pyramid(h: int, w: int, px_per_m: float, periodic: bool = False) -> "Pyramid":
    key = (h, w, round(float(px_per_m), 6), periodic)
    if key not in _PYR:
        if len(_PYR) > 16:
            _PYR.clear()
        _PYR[key] = Pyramid(h, w, px_per_m, periodic)
    return _PYR[key]


def _skew_kurt(x):
    x = np.asarray(x, np.float32).ravel()
    m = float(x.mean())
    z = x - m
    z2 = z * z
    v = float(z2.mean())
    if v < 1e-20:
        return 0.0, 3.0
    return float(np.dot(z2, z) / z.size / v ** 1.5), float(np.dot(z2, z2) / z.size / v ** 2)


def _corr(a, b):
    a = a.ravel() - a.mean(); b = b.ravel() - b.mean()
    d = np.sqrt((a * a).sum() * (b * b).sum())
    return float((a * b).sum() / d) if d > 1e-20 else 0.0


def _autocorr(x, lags):
    x = x - x.mean()
    v = float((x * x).mean())
    if v < 1e-20:
        return [0.0] * len(lags)
    F = sfft.fft2(x, workers=-1)
    ac = np.real(sfft.ifft2(np.abs(F) ** 2, workers=-1)) / x.size / v
    return [float(ac[dy % x.shape[0], dx % x.shape[1]]) for dy, dx in lags]


def texstats(field: np.ndarray, px_per_m: float, periodic: bool = False, pyr: Pyramid | None = None) -> dict:
    """Portilla-Simoncelli-style statistics vector of one scalar field, keys aligned by physical band centre:
    pixel marginals; per band: energy, magnitude mean / cv, skew / kurtosis of the real response, magnitude
    autocorrelation at quarter- and half-wavelength lags, cross-orientation magnitude correlation; cross-scale
    magnitude correlation with the next coarser octave."""
    f = np.asarray(field, np.float64)
    pyr = pyr or pyramid(f.shape[0], f.shape[1], px_per_m, periodic)
    out = {}
    m, s = float(f.mean()), float(f.std())
    sk, ku = _skew_kurt(f)
    lo, hi = np.percentile(f, [1, 99])
    out.update({"m.mean": m, "m.std": s, "m.skew": sk, "m.kurt": ku, "m.p1": float(lo), "m.p99": float(hi)})
    sub = pyr.decompose(f)
    prev_mag = None
    for c in pyr.centres:
        bands = sub[c]
        mags = [np.abs(z) for z in bands]
        re = np.concatenate([z.real.ravel() for z in bands])
        # sum_j cos^6(theta - theta_j) = 1.25 for K = 4, so sum of the 4 real-part variances = 1.25 x band variance
        e = float(np.mean(re ** 2)) * N_ORIENT / 1.25 / pyr.wnorm
        key = f"b{int(c)}"
        out[f"{key}.e"] = e
        mm = float(np.mean([g.mean() for g in mags]))
        out[f"{key}.mag"] = mm
        out[f"{key}.cv"] = float(np.mean([g.std() for g in mags])) / mm if mm > 1e-12 else 0.0
        sk, ku = _skew_kurt(re)
        out[f"{key}.skew"], out[f"{key}.kurt"] = sk, ku
        lam = px_per_m / c
        L = max(1, int(round(lam / 4)))
        msum = np.sum(mags, 0)
        ac = _autocorr(msum, [(0, L), (L, 0), (L, L), (0, 2 * L), (2 * L, 0)])
        for i, v in enumerate(ac):
            out[f"{key}.ac{i}"] = v
        xo = [_corr(mags[i], mags[j]) for i in range(N_ORIENT) for j in range(i + 1, N_ORIENT)]
        out[f"{key}.xo"] = float(np.mean(xo))
        if prev_mag is not None:
            out[f"{key}.xs"] = float(np.mean([_corr(prev_mag[o], mags[o]) for o in range(N_ORIENT)]))
        prev_mag = mags
    return out


def texstat_distance(a: dict, b: dict, scale: dict | None = None) -> float | None:
    """RMS of per-entry differences over the common finite entries, each divided by `scale[key]` (the pooled
    reference spread) or, without one, by (|a| + |b|)/2 + 1e-3 (relative)."""
    ks = [k for k in a if k in b and a[k] is not None and b[k] is not None]
    if not ks:
        return None
    d = []
    for k in ks:
        s = (scale or {}).get(k)
        if s is None or not np.isfinite(s) or s <= 0:
            s = (abs(a[k]) + abs(b[k])) / 2 + 1e-3
        d.append((a[k] - b[k]) / s)
    return float(np.sqrt(np.mean(np.square(d))))
