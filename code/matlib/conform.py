"""C23 J1 conformance of every library surface's maps (lane library, M-JD). Applied once when a surface's maps are
made (cc0.process after its POST, build.build_surfaces for procedural sets), and at build time for the per-variant
shader constants (`variant_constants`). Numbers: swarm/reference/m-judge/paper_pbr-guide.md (A1-A3, M1-M4),
paper_vistexres.md (density), C23 (normal bands, roughness spread).

1. metallic is binary (pbr-guide M2): metal classes threshold at 0.5; painted / rusted classes keep bare-metal
   texels only while they stay < 3 % of the map (M4: mean < 0.05), else none; dielectric classes 0.
2. metal texels: mean linear albedo >= 0.52 (M1 >= 0.45 + margin), scaled in linear RGB.
3. dielectric albedo inside 30-240 sRGB for EVERY variant of the surface (A1/A3): a soft knee in log luminance
   lifts the dark tail / compresses the bright tail of the stored map just enough that the variant with the darkest
   multiplier (tint x albedo_mul x wet x detail albedo) stays >= LO and the brightest (incl. fade) <= HI. Hue kept.
4. `variant_constants`: rough_mid (the map's mean roughness, pivot of the roughness-spread knob) and the shared
   detail normal's weight detail_normal_k, derived so the detail continues the scan's own slope spectrum above its
   resolution and never stacks a band inside it (C23 "stucco" defect, code_matlib.md section 3).
"""
from __future__ import annotations

import os

import numpy as np

LO_SRGB, HI_SRGB = 33.0, 236.0          # targets inside the 30 / 240 FAIL lines (pbr-guide A1 / A3) + margin
CLASS_FLOOR_LIN = {"asphalt": 0.033, "asphalt_cracked": 0.033, "rubber": 0.018}   # pbr-guide req. 2 (x 1.1 margin)
METAL_MEAN_MIN = 0.52                    # pbr-guide M1 0.45 + margin
CHIP_MAX = 0.03                          # painted classes: bare-metal texels kept only below 3 % (M4 mean < 0.05)
KNEE = 0.15                              # log2 width of the soft knee (0.35 greyed white paint by 25 %)
# paint-colour bases are recoloured by the face colour: their floor must hold for the darkest pigment the materials
# skill prescribes (red #8C2A22 / olive #4A5132: luminance ~0.073 linear), not only for white
PIGMENT_SURFACES = {"paint", "paint_clean", "paint_clean_hd", "plastic"}
PIGMENT_MIN_Y = 0.073

# surface -> PBR class (refs/categories.json `cls`; kept here so the build never depends on the judge package)
METAL = {"corrugated", "metal_plate", "steel"}
PAINTED = {"painted_metal", "rust_metal", "paint", "paint_clean", "paint_clean_hd"}
# transparent FX sets: ORM B is a data channel (glass streaks), not metalness; albedo is grime / murk
SKIP = {"glass", "fluid"}

Y_W = np.array([0.2126729, 0.7151522, 0.0721750], np.float32)


def srgb_to_lin(s):
    return np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4)


def lin_to_srgb(y):
    y = np.clip(y, 0, None)
    return np.where(y <= 0.0031308, 12.92 * y, 1.055 * np.power(y, 1 / 2.4) - 0.055)


def _hex_lin(h):
    h = h.lstrip("#")
    return srgb_to_lin(np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float64))


def _detail_factor(ds):
    """p1 / p99 of the close-range detail albedo multiplier mix(1, detail * 2, ds) (surface.gdshaderinc)."""
    from . import registry as R
    p = os.path.join(R.GEN_DIR, "tex", "detail_albedo.png")
    if ds <= 0 or not os.path.exists(p):
        return 1.0, 1.0
    from PIL import Image
    d = np.asarray(Image.open(p).convert("L"), np.float32) / 255.0
    f = 1 - ds + d * 2 * ds
    return float(np.percentile(f, 0.5)), float(np.percentile(f, 99.5))


def multipliers(surface):
    """[(variant, m_lo, m_hi, off_hi)] luminance multipliers of every variant on `surface` (white vertex colour)."""
    from . import registry as R
    out = []
    for v, (s, p) in R.VARIANTS.items():
        if s != surface or v in R.FX_VARIANTS and v != "crystal_glow":
            continue
        y = float(_hex_lin(p.get("tint", "#FFFFFF")) @ Y_W) * p.get("albedo_mul", 1.0) * (1 - 0.45 * p.get("wet", 0.0))
        dlo, dhi = _detail_factor(p.get("detail_strength", 0.6))
        f = p.get("fade", 0.0)
        ylo = y * (PIGMENT_MIN_Y if surface in PIGMENT_SURFACES else 1.0)
        out.append((v, ylo * dlo, y * dhi * (1 + 0.15 * f), 0.024 * f))
    return out


def _softplus(z):
    return np.where(z > 20, z, np.log1p(np.exp(np.minimum(z, 20))))


def fit_albedo(c_lin, diel, surface, log=print):
    """Soft-knee the luminance of the dielectric texels so every variant lands inside [LO, HI] sRGB."""
    ms = multipliers(surface)
    if not ms:
        return c_lin
    lo = max(float(srgb_to_lin(LO_SRGB / 255)), CLASS_FLOOR_LIN.get(surface, 0.0))
    hi = float(srgb_to_lin(HI_SRGB / 255))
    a = max(lo / m_lo for _, m_lo, _, _ in ms)                       # texture floor
    b = min((hi - off) / m_hi for _, _, m_hi, off in ms)             # texture ceiling
    Y = np.maximum(c_lin @ Y_W, 1e-5)
    yd = Y[diel] if diel is not None else Y.ravel()
    if yd.size == 0:
        return c_lin
    if a >= b:
        log(f"[conform] {surface}: variants span more than 30-240 sRGB (floor {a:.3f} > ceiling {b:.3f}): retune "
            f"their tint / albedo_mul; fitting to the floor")
        b = a * 1.5
    x = np.log2(Y)
    y2 = x.copy()
    lo_hit = np.percentile(yd, 0.2) < a * 1.25
    hi_hit = np.percentile(yd, 99.8) > b / 1.25
    if lo_hit:
        xa = np.log2(a)
        y2 = xa + KNEE * _softplus((y2 - xa) / KNEE)
    if hi_hit:
        xb = np.log2(b)
        y2 = xb - KNEE * _softplus((xb - y2) / KNEE)
    if not (lo_hit or hi_hit):
        return c_lin
    k = np.power(2.0, y2 - x)
    if diel is not None:
        k = np.where(diel, k, 1.0)
    out = c_lin * k[..., None]
    # a saturated colour scaled up can clip a channel: pull it back toward its luminance instead
    mx = out.max(-1, keepdims=True)
    over = mx > 1.0
    if over.any():
        Yo = (out @ Y_W)[..., None]
        t = np.clip((mx - 1.0) / np.maximum(mx - Yo, 1e-6), 0, 1)
        out = np.where(over, out + (Yo - out) * t, out)
    log(f"[conform] {surface:15s} albedo knee: floor {a:.4f} ({'on' if lo_hit else 'off'}), ceiling {b:.3f} "
        f"({'on' if hi_hit else 'off'}); p1 {np.percentile(yd, 1):.4f}->{np.percentile((out @ Y_W)[diel] if diel is not None else out @ Y_W, 1):.4f}")
    return out


def _surface_refs(surface):
    from . import registry as R
    v = next((v for v, (s, _) in R.VARIANTS.items() if s == surface), surface)
    return ref_ranges(v, surface)


def fit_contrast(c_lin, diel, surface, log=print, margin=1.15):
    """Luminance contrast (std / mean of linear Y, metrics `albedo.lum_cv`) into the reference category's P10-P90:
    Y' = mean x (Y / mean)^g, g by bisection (hue kept). No refs or already inside: unchanged."""
    rr = _surface_refs(surface)
    r = rr.get("albedo.lum_cv") if rr else None
    if r is None or diel is None or not diel.any() or r[2] < 1.3 * r[0]:   # degenerate range (1-2 scans): skip
        return c_lin
    Y = np.maximum(c_lin @ Y_W, 1e-5)
    yd = Y[diel]
    cv = float(yd.std() / yd.mean())
    if r[0] * 1.02 <= cv <= r[2] * 0.98:
        return c_lin
    target = r[0] * margin if cv < r[0] else r[2] / (margin - 0.05)
    m = float(np.exp(np.log(yd).mean()))
    lo, hi = (1.0, 4.0) if cv < r[0] else (0.05, 1.0)
    for _ in range(30):
        g = 0.5 * (lo + hi)
        y2 = m * (yd / m) ** g
        if y2.std() / y2.mean() < target:    # cv rises with g
            lo = g
        else:
            hi = g
    g = 0.5 * (lo + hi)
    k = np.where(diel, (m * (Y / m) ** g) / Y, 1.0)
    log(f"[conform] {surface:15s} albedo contrast cv {cv:.3f} -> {target:.3f} (refs {r[0]:.3f}-{r[2]:.3f}), g {g:.2f}")
    return c_lin * k[..., None]


def conform(surface, col, orm, log=print):
    """col: uint8 sRGB HxWx3, orm: uint8 HxWx3 (AO, rough, metal) -> conformed (col, orm) uint8 arrays."""
    if surface in SKIP:
        return col, orm
    c = srgb_to_lin(np.asarray(col, np.float32)[..., :3] / 255.0).astype(np.float32)
    o = np.asarray(orm).astype(np.float32).copy()
    m = o[..., 2] / 255.0
    if surface in METAL:
        metal = m >= 0.5
    elif surface in PAINTED:
        metal = m >= 0.5
        if metal.mean() > CHIP_MAX:
            metal = np.zeros_like(metal)
    else:
        metal = np.zeros(m.shape, bool)
    o[..., 2] = np.where(metal, 255.0, 0.0)
    if metal.any():
        mean = float(c[metal].mean())
        if mean < METAL_MEAN_MIN:
            c[metal] *= METAL_MEAN_MIN / max(mean, 1e-3)
    for it in range(3):   # the validity knee lowers contrast: fit, knee, re-check with a wider margin
        c = fit_contrast(c, ~metal, surface, log, margin=1.15 + 0.15 * it)
        c = fit_albedo(c, ~metal, surface, log if it == 0 else (lambda *a: None))
    if metal.any():
        log(f"[conform] {surface:15s} metal texels {100 * metal.mean():.1f} %, mean linear {float(c[metal].mean()):.3f}")
    col = np.clip(np.round(lin_to_srgb(np.clip(c, 0, 1)) * 255), 0, 255).astype(np.uint8)
    return col, np.clip(np.round(o), 0, 255).astype(np.uint8)


# ----------------------------------------------------------------------------- per-variant shader constants
BAND_CENTRES = [2.0 ** k for k in range(0, 12)]       # = assetgen/judge/metrics/thresholds.BAND_CENTRES (c/m)
DETAIL_SHARE_IN = 0.25     # inside the scan's resolution the detail adds at most 25 % of a band's slope variance
DETAIL_SHARE_EDGE = 0.75  # in the band straddling the scan's Nyquist: detail <= 0.75 x scan (share < 43 %)
DETAIL_K_MAX = 0.5


def band_energy(sx, sy, px_per_m):
    """Slope variance per octave band (log-radial raised cosine, = metrics.bands.band_energy for periodic maps)."""
    h, w = sx.shape
    fy = np.fft.fftfreq(h)[:, None] * px_per_m
    fx = np.fft.fftfreq(w)[None, :] * px_per_m
    r = np.hypot(fy, fx)
    P = np.zeros((h, w))
    for f in (sx, sy):
        F = np.fft.fft2(f - f.mean())
        P += np.abs(F) ** 2 / (h * w) ** 2
    out = {}
    nyq, fund = px_per_m / 2, px_per_m / min(h, w)
    with np.errstate(divide="ignore"):
        lr = np.log2(np.where(r > 0, r, 1e-30))
    for c in BAND_CENTRES:
        if c > nyq * 2:
            out[c] = 0.0
        elif c < fund:
            out[c] = None
        else:
            x = lr - np.log2(c)
            msk = np.where(np.abs(x) < 1, np.cos(np.pi / 2 * x), 0.0)
            msk[r == 0] = 0
            out[c] = float(np.sum(P * msk ** 2))
    return out, nyq


def _slopes(nrm_u8, strength=1.0):
    n = np.asarray(nrm_u8, np.float32)[..., :3] / 127.5 - 1.0
    z = np.maximum(n[..., 2], 0.05)
    return n[..., 0] / z * strength, n[..., 1] / z * strength


def detail_weight(scan_nrm, scan_ppm, det_nrm, det_ppm, log=None):
    """Effective weight w (= detail_strength x detail_normal_k) of the shared detail normal for one surface.
    Inside the scan's resolved bands (support fully under its Nyquist) the detail may add DETAIL_SHARE_IN of the
    scan's own energy; above, it may fill the gap between the scan and the power law fitted to the scan's top
    resolved octaves (a detail map extends a spectrum, it does not stack a bump on it)."""
    S, nyq = band_energy(*_slopes(scan_nrm), scan_ppm)
    D, _ = band_energy(*_slopes(det_nrm), det_ppm)
    res = [c for c in BAND_CENTRES if S.get(c) and 2 * c <= nyq]
    if len(res) < 2:
        return 0.0
    top = res[-3:]
    xs, ys = np.log2(top), np.log2([max(S[c], 1e-12) for c in top])
    slope = float(np.polyfit(xs, ys, 1)[0]) if len(top) > 1 else 0.0
    slope = min(slope, 0.5)          # never extrapolate a rising spectrum steeply
    w2 = np.inf
    for c, d in D.items():
        if not d or d < 1e-10:
            continue
        s = S.get(c) or 0.0
        if 2 * c <= nyq:
            allow = DETAIL_SHARE_IN * s
        else:
            ext = 2 ** (ys[-1] + slope * (np.log2(c) - xs[-1]))
            allow = max(0.0, ext - s) + DETAIL_SHARE_IN * s
            if c <= nyq:                     # band straddles the scan's Nyquist: the scan still leads it
                allow = min(allow, DETAIL_SHARE_EDGE * s)
        w2 = min(w2, allow / d)
    return float(np.sqrt(w2)) if np.isfinite(w2) else 0.0


# ----------------------------------------------------------------------------- reference-driven (C23 J1)
REFS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "judge", "refs")
_REF_CACHE = {}


def ref_ranges(variant, surface):
    """{scalar: (p10, p50, p90)} of the variant's reference category (lane refs' refs/stats/<category>.json), or None
    while that category has no stats. Only scalars are read."""
    import json
    try:
        cats = json.load(open(os.path.join(REFS_DIR, "categories.json")))
        e = cats.get("variants", {}).get(variant) or cats.get("surfaces", {}).get(surface) or {}
        cat = e.get("category")
    except Exception:  # noqa: BLE001
        return None
    if not cat:
        return None
    if cat not in _REF_CACHE:
        p = os.path.join(REFS_DIR, "stats", f"{cat}.json")
        rr = None
        if os.path.exists(p):
            refs = json.load(open(p)).get("refs", [])
            if len(refs) >= MIN_REFS_FIT:        # = metrics thresholds.MIN_REFS_DIST: fewer refs = no distribution
                keys = {k for r in refs for k in r.get("scalars", {})}
                rr = {}
                for k in keys:
                    c = float(k[12:]) if k.startswith("normal.band_") else None
                    v = [r["scalars"][k] for r in refs if r.get("scalars", {}).get(k) is not None
                         and (c is None or _ref_resolves(r, c))]
                    if len(v) >= MIN_REFS_FIT:
                        rr[k] = _pct(v, log=k.startswith("normal."))
                rr["_bands"] = [((r.get("normal") or {}).get("bands") or {}) for r in refs]
                rr["_wet"] = cat in WET_CATEGORIES
        _REF_CACHE[cat] = rr
    return _REF_CACHE[cat]


WET_CATEGORIES = ("mud_wet", "asphalt_wet")   # refs are wet scans: a wet variant's roughness is fitted to them
MIN_REFS_FIT = 6            # metrics thresholds.MIN_REFS_DIST (j1-closeout): < 6 refs -> no reference-driven fit
BAND_MIN_CYCLES = 4.0       # metrics thresholds.BAND_MIN_CYCLES_PER_TILE: a ref votes only on bands it resolves


def _ref_resolves(r, c):
    t = r.get("tile_m")
    nyq = (r.get("normal") or {}).get("nyquist")
    return not ((t and c < BAND_MIN_CYCLES / float(t)) or (nyq and c > float(nyq)))


_BANDS = {}


def _bands_cached(key, nrm, ppm):
    if key not in _BANDS:
        _BANDS[key] = band_energy(*_slopes(nrm), ppm)
    return _BANDS[key]


DETAIL_EDGE_P10_MARGIN = 1.4
DETAIL_SHARE_REF = 0.22   # hydrant-final: inside the scan's resolution the detail is at most 22 % of a band (J1 share <= 0.25)


def _w_ref(S1, D1, ns, rr, fallback, nyq=None):
    """largest w with ns^2 (scan + w^2 detail) <= the reference P50 in every band the detail reaches (fill up to the
    median scan, never toward P90: a generic layer must not dominate, the M-HP "stucco" lesson), and, in every band
    the scan itself resolves (c <= its Nyquist), w^2 detail <= DETAIL_SHARE_REF of the band: the weight is relative
    to the scan's own (equalised) energy, so a NORMAL_EQ that lowers a band never hands it to the shared layer
    (hydrant-final: paint / rust detail_share 0.86-0.96 after the j1-closeout EQ)."""
    dmax = max((d or 0.0) for d in D1.values())
    w2 = np.inf
    for c, d in D1.items():
        if not d:
            continue
        s = S1.get(c) or 0.0
        r = rr.get(f"normal.band_{c:g}")
        if nyq and c <= nyq and d >= 1e-3 * dmax:
            cap = DETAIL_SHARE_REF / (1 - DETAIL_SHARE_REF) * s
            if r is not None:   # a band the scan lacks (under the refs' P10, e.g. Nyquist edge bands of 512 px/m
                cap = max(cap, r[0] * DETAIL_EDGE_P10_MARGIN / (ns * ns) - s)   # maps) may be lifted to the P10
            w2 = min(w2, max(0.0, cap) / d)
        if d < 0.01 * dmax or r is None:
            continue
        w2 = min(w2, max(0.0, r[1] / (ns * ns) - s) / d)
    return float(np.sqrt(w2)) if np.isfinite(w2) else fallback


def detail_weight_ref(scan_nrm, scan_ppm, det_nrm, det_ppm, ns, rr, fallback, key=None):
    """Detail weight from the category's reference bands: the largest w with scan + w^2 detail <= the reference P50 in
    every band the detail reaches (it fills bands where the scan sits under the reference, never stacks above it)."""
    S1, nyq = _bands_cached(("s", key) if key else id(scan_nrm), scan_nrm, scan_ppm)
    D1, _ = _bands_cached(("d", det_ppm), det_nrm, det_ppm)
    return _w_ref(S1, D1, ns, rr, fallback, nyq)


DETAIL_K_MAX_REF = 1.0
NS_GRID = [round(0.5 + 0.05 * i, 2) for i in range(31)]      # 0.5 .. 2.0: at most 2 octaves of slope variance either way (a fit to 12 scans with estimated tiles must not flatten rock walls)


def fit_normal_strength(scan_nrm, scan_ppm, det_nrm, det_ppm, rr, w_fallback, ds, key=None):
    """(normal_strength, detail weight) that put the most octave bands inside the reference P10-P90 (least squared
    dex outside), over the bands the map resolves well (>= 4 cycles per tile, <= max(Nyquist, detail Nyquist)).
    Ties -> closest to 1."""
    S1, nyq = _bands_cached(("s", key) if key else id(scan_nrm), scan_nrm, scan_ppm)
    D1, _ = _bands_cached(("d", det_ppm), det_nrm, det_ppm)
    fund = scan_ppm / scan_nrm.shape[1]
    used = [c for c in BAND_CENTRES if c >= BAND_MIN_CYCLES * fund and c <= max(nyq, 427.0)]
    best = None
    for ns in NS_GRID:
        w = min(_w_ref(S1, D1, ns, rr, w_fallback, nyq), DETAIL_K_MAX_REF * ds)
        err = 0.0
        for c in BAND_CENTRES:
            r = rr.get(f"normal.band_{c:g}")
            if r is None or c < 4 * fund or c > max(nyq, 427.0):
                continue
            e = ns * ns * ((S1.get(c) or 0.0) + w * w * (D1.get(c) or 0.0))
            le = np.log10(max(e, 1e-14))
            if r[2] > 0 and le > np.log10(r[2]):
                err += (le - np.log10(r[2])) ** 2
            elif r[0] > 0 and le < np.log10(r[0]):
                err += (np.log10(r[0]) - le) ** 2
        rt = _total_range(rr, used)
        tot = ns * ns * sum((S1.get(c) or 0.0) + w * w * (D1.get(c) or 0.0) for c in used)
        if rt and rt[0] > 0 and tot > 0:
            lt = np.log10(tot)
            err += 2.0 * (max(0.0, lt - np.log10(rt[2])) + max(0.0, np.log10(rt[0]) - lt)) ** 2
        k = (round(err, 4), abs(ns - 1.0))
        if best is None or k < best[0]:
            best = (k, ns, w)
    return best[1], best[2]


def _total_range(rr, used):
    """P10 / P50 / P90 of the refs' slope variance summed over the bands `used` (= metrics checks._total_check:
    normal.total is compared over the bands our map measures)."""
    tots = [sum((b.get(f"{c:g}") or 0.0) for c in used) for b in rr.get("_bands", []) if b]
    tots = [t for t in tots if t > 0]
    if len(tots) < MIN_REFS_FIT:
        return None
    return _pct(tots, log=True)


def _pct(v, log=False):
    """P10 / P50 / P90 as metrics.checks computes them (band energies interpolated in log10)."""
    if log:
        return tuple(float(10 ** x) for x in np.percentile(np.log10(np.maximum(v, 1e-12)), [10, 50, 90]))
    return tuple(float(x) for x in np.percentile(v, [10, 50, 90]))


def rough_mul_ref(g, mid, p, rr):
    """rough_mul that puts the roughness median inside the reference P10-P90, for variants without an explicit
    rough_mul (explicit = a deliberate gloss / matte choice) and without wet (a wet variant is glossy on purpose)."""
    r = rr.get("roughness.p50") if rr else None
    wet = p.get("wet", 0.0)
    if r is None or "rough_mul" in p or (wet and not rr.get("_wet")):
        return None
    sp = p.get("rough_spread", 1.0)
    k = 0.9 * wet                     # shader: r + (0.08 - r) x wet x 0.9 after rough_mul (surface.gdshaderinc)
    med = float(np.median(np.clip(mid + (g - mid) * sp, 0, 1)))
    after = med * (1 - k) + 0.08 * k
    if med <= 1e-3 or r[0] <= after <= r[2]:
        return None
    t = r[0] * 1.06 if after < r[0] else r[2] * 0.95
    return float(np.clip((t - 0.08 * k) / (1 - k) / med, 0.5, 2.0))


def rough_spread_ref(g, rough_mul, rr):
    """Roughness spread so the variant's roughness std sits inside the reference P10-P90 (C23), else 1."""
    r = rr.get("roughness.std") if rr else None
    if r is None:
        return 1.0
    std = float(np.std(np.clip(g * rough_mul, 0, 1)))
    if r[0] <= std <= r[2] or std < 1e-4:
        return 1.0
    return float(np.clip(r[1] / std, 0.3, 4.0))


def variant_constants(tex_dir, variants, surfaces, log=print):
    """{variant: {"rough_mid", "detail_normal_k", "rough_spread"}} for every non-FX variant (explicit registry values
    win). Reference-driven (refs/stats of the variant's category) when lane refs has it, else spectrum continuation."""
    from PIL import Image
    det_p = os.path.join(tex_dir, "detail_normal.png")
    det = np.asarray(Image.open(det_p).convert("RGB")) if os.path.exists(det_p) else None
    cache, out = {}, {}
    for v, (s, p) in variants.items():
        tile = p.get("tile_m", surfaces[s][0])
        key = (s, tile)
        if key not in cache:
            orm = np.asarray(Image.open(os.path.join(tex_dir, f"{s}_orm.jpg")).convert("RGB"))
            nrm = np.asarray(Image.open(os.path.join(tex_dir, f"{s}_normal.jpg")).convert("RGB"))
            w = detail_weight(nrm, nrm.shape[1] / tile, det, det.shape[1] / 0.6) if det is not None else 0.0
            cache[key] = (round(float(orm[..., 1].mean()) / 255.0, 4), w, orm[..., 1] / 255.0, nrm)
        mid, w, g, nrm = cache[key]
        rr = ref_ranges(v, s)
        ns = p.get("normal_strength", 1.0)
        src = "continuation"
        kmax = DETAIL_K_MAX
        fit_ns = None
        if rr and det is not None:
            ds_ = p.get("detail_strength", 0.6)
            if "normal_strength" not in p:   # explicit registry strengths win
                fit_ns, w = fit_normal_strength(nrm, nrm.shape[1] / tile, det, det.shape[1] / 0.6, rr, w, ds_,
                                                key=key)
                ns = fit_ns
            else:
                w = detail_weight_ref(nrm, nrm.shape[1] / tile, det, det.shape[1] / 0.6, ns, rr, w, key=key)
            src = "refs"
            kmax = DETAIL_K_MAX_REF
        ds = p.get("detail_strength", 0.6)
        k = min(kmax, w / ds) if ds > 0 else 0.0
        rm = rough_mul_ref(g, mid, p, rr)
        sp = rough_spread_ref(g, rm if rm is not None else p.get("rough_mul", 1.0), rr)
        out[v] = {"rough_mid": mid, "detail_normal_k": round(float(p.get("detail_normal_k", k)), 4),
                  "rough_spread": round(float(p.get("rough_spread", sp)), 3)}
        if fit_ns is not None:
            out[v]["normal_strength"] = round(float(fit_ns), 3)
        if rm is not None:
            out[v]["rough_mul"] = round(rm, 3)
        log(f"[conform] {v:20s} detail_normal_k {out[v]['detail_normal_k']:.3f} ({src}), rough_spread "
            f"{out[v]['rough_spread']:.2f}, normal_strength {ns:.2f}")
    return out


NORMAL_HIGHPASS_CPM = {"steel": 2.0}   # c/m: Metal055A carries a tile-wide tilt (band 1 above the refs' P90)


def highpass_normal(surface, nrm_u8, tile_m):
    """Remove the normal map's slope below NORMAL_HIGHPASS_CPM[surface] cycles/m (FFT, tileable)."""
    f = NORMAL_HIGHPASS_CPM.get(surface)
    if not f:
        return nrm_u8
    n = np.asarray(nrm_u8, np.float32)[..., :3] / 127.5 - 1.0
    h, w = n.shape[:2]
    ppm = w / tile_m
    r = np.hypot(np.fft.fftfreq(h)[:, None] * ppm, np.fft.fftfreq(w)[None, :] * ppm)
    keep = (r >= f) | (r == 0)
    for c in (0, 1):
        n[..., c] = np.real(np.fft.ifft2(np.fft.fft2(n[..., c]) * keep))
    n[..., 2] = np.sqrt(np.clip(1 - n[..., 0] ** 2 - n[..., 1] ** 2, 0.01, 1))
    return np.clip(np.round((n * 0.5 + 0.5) * 255), 0, 255).astype(np.uint8)


# ----------------------------------------------------------------------------- normal spectrum fix (j1-closeout)
# Surfaces whose scan / generator spectrum cannot be brought inside the reference P10-P90 by one global
# normal_strength (the slope of its spectrum differs from the refs': low bands under P10 while high bands sit at P90,
# or the other way round). Their stored normal map gets a per-octave equaliser: bands outside the reference range
# (the bands the map measures: >= 4 cycles per tile, <= Nyquist) are scaled to 0.1 dex inside the nearest edge;
# bands inside are untouched (gain 1). The filter is the band partition itself (raised cosines in log2 f, squared
# masks sum to 1), applied to the slope fields (dh/du, dh/dv), so one band's gain leaks only into its neighbours.
# The value per surface = how far (dex) a band may move at most (OURS: keeps character, never a full re-synthesis).
NORMAL_EQ = {"painted_metal": 1.5, "plastic": 1.0, "shingles": 1.0, "corrugated": 1.0, "rock": 0.5, "rock_strata": 0.5,
             "metal_plate": 0.5, "concrete": 0.6}
EQ_MARGIN_DEX = 0.15


def _slope_fields(nrm_u8):
    n = np.asarray(nrm_u8, np.float32)[..., :3] / 127.5 - 1.0
    z = np.maximum(n[..., 2], 0.05)
    return n[..., 0] / z, n[..., 1] / z


def _encode_slopes(sx, sy):
    n = np.stack([sx, sy, np.ones_like(sx)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return np.clip(np.round((n * 0.5 + 0.5) * 255), 0, 255).astype(np.uint8)


def eq_gains(nrm_u8, tile_m, rr, max_dex, ns=1.0):
    """{band c: energy gain} that moves every measured band of the map (x ns) inside the refs' P10-P90."""
    ppm = nrm_u8.shape[1] / tile_m
    S, nyq = band_energy(*_slope_fields(nrm_u8), ppm)
    fund = ppm / nrm_u8.shape[1]
    g = {}
    for c in BAND_CENTRES:
        r = rr.get(f"normal.band_{c:g}") if rr else None
        e = (S.get(c) or 0.0) * ns * ns
        if r is None or e <= 0 or c < BAND_MIN_CYCLES * fund or c > nyq or r[0] <= 0:
            continue
        le, lo, hi = np.log10(e), np.log10(r[0]) + EQ_MARGIN_DEX, np.log10(r[2]) - EQ_MARGIN_DEX
        if hi < lo:
            lo = hi = 0.5 * (np.log10(r[0]) + np.log10(r[2]))
        d = (lo - le) if le < lo else ((hi - le) if le > hi else 0.0)
        if d:
            g[c] = float(10 ** float(np.clip(d, -max_dex, max_dex)))
    return g


def eq_normal(nrm_u8, tile_m, gains):
    """Apply per-band energy gains to the slope fields of a tileable normal map (FFT, periodic)."""
    if not gains:
        return nrm_u8
    out = np.asarray(nrm_u8)[..., :3]
    h, w = out.shape[:2]
    ppm = w / tile_m
    r = np.hypot(np.fft.fftfreq(h)[:, None] * ppm, np.fft.fftfreq(w)[None, :] * ppm)
    with np.errstate(divide="ignore"):
        lr = np.log2(np.where(r > 0, r, 1e-30))
    H2 = np.zeros((h, w))
    cover = np.zeros((h, w))
    for c in BAND_CENTRES:
        x = lr - np.log2(c)
        m2 = np.where(np.abs(x) < 1, np.cos(np.pi / 2 * x), 0.0) ** 2
        H2 += m2 * gains.get(c, 1.0)
        cover += m2
    H = np.sqrt(np.where(cover > 1e-6, H2 / np.maximum(cover, 1e-6), 1.0))
    H[r == 0] = 1.0
    sx, sy = _slope_fields(out)
    sx = np.real(np.fft.ifft2(np.fft.fft2(sx) * H))
    sy = np.real(np.fft.ifft2(np.fft.fft2(sy) * H))
    return _encode_slopes(sx, sy)


# Slope knee (j1-closeout): Rock035 / Rock030 (procedural cliffs) hold 1-10 % near-vertical texels (slope p99 15-17
# = 86 deg; cliff scans p99 0.7-2.8): those texels are 95 % of the map's slope variance, 10x the steepest cliff ref at
# every band. A soft knee on the slope magnitude, |s| -> s0 tanh(|s| / s0), removes the tail and keeps the median
# relief (p50 0.49 -> 0.45): the carved look stays, the stucco-spike energy goes. s0 = 1 (45 deg).
NORMAL_SLOPE_KNEE = {"rock": 1.0, "rock_strata": 1.0}


def slope_knee(nrm_u8, s0):
    sx, sy = _slope_fields(nrm_u8)
    m = np.hypot(sx, sy)
    k = np.where(m > 1e-6, s0 * np.tanh(m / s0) / np.maximum(m, 1e-6), 1.0)
    return _encode_slopes(sx * k, sy * k)


def shape_normal(surface, nrm_u8, tile_m, log=print):
    """Stored-normal fixes applied once when a surface's maps are made: high-pass (NORMAL_HIGHPASS_CPM), slope knee
    (NORMAL_SLOPE_KNEE) and the reference equaliser (NORMAL_EQ, refs of the surface's category)."""
    nrm_u8 = highpass_normal(surface, nrm_u8, tile_m)
    if surface in NORMAL_SLOPE_KNEE:
        nrm_u8 = slope_knee(nrm_u8, NORMAL_SLOPE_KNEE[surface])
        log(f"[conform] {surface:15s} slope knee s0 {NORMAL_SLOPE_KNEE[surface]}")
    if surface not in NORMAL_EQ:
        return nrm_u8
    rr = _surface_refs(surface)
    if not rr:
        log(f"[conform] {surface}: NORMAL_EQ skipped (no / too few refs)")
        return nrm_u8
    from . import registry as R
    det_p = os.path.join(R.GEN_DIR, "tex", "detail_normal.png")
    det = None
    if os.path.exists(det_p):
        from PIL import Image
        det = np.asarray(Image.open(det_p).convert("RGB"))
    ds = next((p.get("detail_strength", 0.6) for v, (s_, p) in R.VARIANTS.items() if s_ == surface), 0.6)
    ns = 1.0
    for rnd in range(3):   # EQ at the strength the variant fit will pick, refit, EQ the residual
        g = eq_gains(nrm_u8, tile_m, rr, NORMAL_EQ[surface], ns)
        if not g:
            break
        log(f"[conform] {surface:15s} normal EQ {rnd} (ns {ns:.2f}) "
            + ", ".join(f"{c:g}:{np.log10(v):+.2f}dex" for c, v in g.items()))
        nrm_u8 = eq_normal(nrm_u8, tile_m, g)
        if det is not None:
            ns, _ = fit_normal_strength(nrm_u8, nrm_u8.shape[1] / tile_m, det, det.shape[1] / 0.6, rr, 0.0, ds,
                                        key=("eq", surface, rnd))
    return nrm_u8
