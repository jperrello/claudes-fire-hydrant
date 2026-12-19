"""`compare(stats, ref_stats)`: the J1 check table (C23).

Every check -> {value, ref_p10, ref_p90, noise_floor, status: PASS|WARN|FAIL|NO_REF|INFO, why}.
- absolute checks (albedo validity, metallic, texel density, normal unit length, band shape) need no reference;
- scalar checks: value vs the reference P10-P90; PASS inside, WARN outside by <= the noise floor, FAIL beyond.
  Band energies are compared in log10 (noise floor in dex). Reference spread = the refs' whole-map values when there
  are >= 5 refs, else the refs' 3 x 3 cell values pooled with them (so one scan still gives >= 9 samples).
  Noise floor = median over refs of the crop-to-crop std (paper_dists.md req. 3, applied to scalars: OURS).
- distance checks (texture statistics, DISTS texture term, SWD, roughness-histogram W1): value = median distance
  from our crops to the crops of the NEAREST reference scan; noise floor = median over refs of the P90 of their own
  crop-vs-crop distances (D90, paper_dists.md req. 3). PASS <= floor x 1.5, WARN <= x 3, else FAIL.
`ref_stats` = list of material_stats / image_stats dicts, or a refs/stats/<category>.json dict with "refs".
"""
from __future__ import annotations

import itertools

import numpy as np

from . import bands as B
from . import dists_iqa as D
from . import swd_patch as S
from . import thresholds as T
from .stats import hist_w1


def _chk(value, status, why, p10=None, p90=None, floor=None, **kw):
    d = {"value": value, "ref_p10": p10, "ref_p90": p90, "noise_floor": floor, "status": status, "why": why}
    d.update(kw)
    return d


def _refs(ref_stats):
    if ref_stats is None:
        return []
    if isinstance(ref_stats, dict):
        ref_stats = ref_stats.get("refs") or ref_stats.get("stats") or []
    return [r for r in ref_stats if isinstance(r, dict)]


def _f(x, nd=4):
    if x is None:
        return "-"
    if isinstance(x, float) and (abs(x) >= 1e4 or (abs(x) < 1e-3 and x != 0)):
        return f"{x:.3g}"
    return f"{x:.{nd}g}" if isinstance(x, float) else str(x)


# ----------------------------------------------------------------------------------------------- absolute
def absolute_checks(st: dict) -> dict:
    out = {}
    cls = st.get("cls")
    a = st.get("albedo")
    if a:
        d = a.get("dielectric") or {}
        if d.get("lt30") is not None and d.get("frac", 0) > 0:
            floor_frac = d.get("lt_class_floor")
            lo = floor_frac if floor_frac is not None else d["lt30"]
            bad = lo + d["gt240"]
            st_ = "FAIL" if bad > T.ALBEDO_OUT_FRAC else "PASS"
            why = (f"dielectric texels out of 30-240 sRGB: {100 * d['lt30']:.2f}% < 30"
                   + (f" ({100 * floor_frac:.2f}% under the {cls} class floor)" if floor_frac is not None else "")
                   + f", {100 * d['gt240']:.2f}% > 240; FAIL above {100 * T.ALBEDO_OUT_FRAC:.0f}% (pbr-guide A1/A3)")
            out["albedo.dielectric_range"] = _chk(round(bad, 5), st_, why)
            w = d["lt50"]
            out["albedo.dielectric_dark"] = _chk(round(w, 5), "WARN" if w > T.ALBEDO_OUT_FRAC and floor_frac is None
                                                 else "PASS", f"{100 * w:.2f}% dielectric texels < 50 sRGB (pbr-guide A2)")
        m = a.get("metal")
        if m:
            v = m["m3_mean"]
            s = "FAIL" if v < T.METAL_MEAN_LIN_MIN else ("WARN" if m["y_srgb_p50"] < T.METAL_Y_WARN_SRGB else "PASS")
            out["albedo.metal_reflectance"] = _chk(round(v, 4), s, f"metal texels mean linear {v:.3f} (>= 0.45), "
                                                   f"Y p50 {m['y_srgb_p50']:.0f} sRGB (WARN < 186) (pbr-guide M1)")
        band = T.CLASS_LUM_BAND.get(cls)
        if band:
            p50 = a["lum_lin"]["p50"]
            ok = band[0] <= p50 <= band[1]
            out["albedo.class_band"] = _chk(p50, "PASS" if ok else "WARN",
                                            f"luminance p50 {p50:.3f} linear vs {cls} band {band} (pbr-guide req. 5)",
                                            p10=band[0], p90=band[1])
    m = st.get("metallic")
    if m:
        g = m["frac_grey"]
        out["metallic.binary"] = _chk(round(g, 5), "FAIL" if g > T.GREY_METAL_MAX else "PASS",
                                      f"{100 * g:.2f}% grey metallic texels (0.1-0.92), max 5% (pbr-guide M2)")
        if cls in ("painted_metal", "rusted_metal", "charred"):
            mm = m["mean"]
            out["metallic.dielectric_class"] = _chk(round(mm, 4), "FAIL" if mm >= T.DIELECTRIC_CLASS_METAL_MAX
                                                    else "PASS", f"{cls} mean metallic {mm:.3f} < 0.05 (pbr-guide M4)")
    dn = st.get("density") or {}
    if "albedo_px_per_m" in dn:
        v = dn["albedo_px_per_m"]
        s = "FAIL" if v < T.DENSITY_FLOOR else ("WARN" if v < T.DENSITY_HERO else "PASS")
        out["density.albedo"] = _chk(round(v, 1), s, f"albedo {v:.0f} px/m: floor {T.DENSITY_FLOOR}, hero "
                                     f"{T.DENSITY_HERO} (C23, paper_vistexres R3)", p10=T.DENSITY_FLOOR,
                                     p90=T.DENSITY_HERO)
    if "normal_px_per_m" in dn:
        v = dn["normal_px_per_m"]
        ref = dn.get("albedo_px_per_m", T.DENSITY_FLOOR / T.NORMAL_DENSITY_RATIO)
        need = max(T.DENSITY_FLOOR * T.NORMAL_DENSITY_RATIO, ref * T.NORMAL_DENSITY_RATIO)
        out["density.normal"] = _chk(round(v, 1), "FAIL" if v < need else "PASS",
                                     f"normal {v:.0f} px/m >= {need:.0f} (one octave under albedo, vistexres R4)")
    n = st.get("normal")
    if n:
        u = n["unit_err"]
        out["normal.unit_length"] = _chk(round(u, 4), "WARN" if u >= 0.05 else "PASS",
                                         f"mean | |n| - 1 | = {u:.3f} (< 0.05, pbr-guide N1)")
        for c, ratio in (n.get("shape") or {}).items():
            if ratio is not None and ratio > T.BAND_SHAPE_RATIO:
                out[f"normal.band_shape_{c}"] = _chk(round(ratio, 2), "WARN",
                                                     f"band {c} c/m is {ratio:.1f}x the log-linear fit of its "
                                                     f"neighbours (> {T.BAND_SHAPE_RATIO}): stacked layer (OURS)")
    return out


# ----------------------------------------------------------------------------------------------- scalars
def _is_log(key):
    return ".band_" in key or key.endswith(".total")


def _lg(v):
    return float(np.log10(max(v, 1e-12)))


def _band_c(key):
    """normal.band_<c> -> c (cycles/m), else None."""
    if key.startswith("normal.band_") and key[12:].replace(".", "", 1).isdigit():
        return float(key[12:])
    return None


def _resolves(st, c, cells=1):
    """True when stats `st` (whole map; `cells` = grid cells per side for crop cells) measure band c: >= 4 cycles per
    tile and <= Nyquist (thresholds.BAND_MIN_CYCLES_PER_TILE)."""
    t = st.get("tile_m")
    n = st.get("normal") or {}
    if t and c < T.BAND_MIN_CYCLES_PER_TILE * cells / float(t):
        return False
    if n.get("nyquist") and c > float(n["nyquist"]):
        return False
    return True


def scalar_check(key, value, refs):
    log = _is_log(key)
    c = _band_c(key)
    if c is not None:            # a reference votes only on bands it resolves itself
        refs = [r for r in refs if _resolves(r, c)]
    whole = [r["scalars"][key] for r in refs if key in r.get("scalars", {}) and r["scalars"][key] is not None]
    cells = [cc["scalars"][key] for r in refs for cc in r.get("crops", []) if key in cc.get("scalars", {})
             and cc["scalars"][key] is not None and (c is None or _resolves(r, c, T.CROP_GRID))]
    if not whole:
        if c is not None:
            return _chk(value, "INFO", f"no reference resolves band {c:g} c/m (>= {T.BAND_MIN_CYCLES_PER_TILE:g} "
                        f"cycles per ref tile, <= ref Nyquist)")
        return _chk(value, "NO_REF", "no reference value")
    if len(whole) < T.MIN_REFS_DIST:
        return _chk(value, "INFO", f"too few refs ({len(whole)} < {T.MIN_REFS_DIST}): distribution check not "
                    f"counted", n_refs=len(whole))
    pool = whole if len(whole) >= 5 else whole + cells
    tf = _lg if log else float
    pv = np.array([tf(v) for v in pool])
    p10, p90 = np.percentile(pv, [10, 90])
    stds = []
    for r in refs:
        cv = [tf(c["scalars"][key]) for c in r.get("crops", []) if key in c.get("scalars", {})
              and c["scalars"][key] is not None]
        if len(cv) >= 2:
            stds.append(float(np.std(cv)))
    floor = float(np.median(stds)) if stds else 0.0
    x = tf(value)
    out = max(p10 - x, x - p90, 0.0)
    status = "PASS" if out == 0 else ("WARN" if out <= floor else "FAIL")
    back = (lambda v: 10 ** v) if log else (lambda v: v)
    unit = " dex" if log else ""
    side = "below" if x < p10 else "above"
    why = (f"inside ref P10-P90" if out == 0 else
           f"{side} ref P10-P90 by {out:.3g}{unit} (noise floor {floor:.3g}{unit})")
    return _chk(value, status, why, round(back(p10), 8), round(back(p90), 8), round(floor, 5),
                n_refs=len(whole), scale="log10" if log else "linear")


def _total_check(stats, refs):
    """normal.total over the octave bands OUR map measures (thresholds.BAND_MIN_CYCLES_PER_TILE .. resolvable limit),
    refs summed over the same bands (j1-closeout): a 2K scan of a 0.3 m swatch holds slope variance at 1-3 kc/m that
    no 1 k px/m map can carry; that is the density check's business, not a relief difference."""
    bands = stats["normal"]["bands"]
    keep = [k for k, v in bands.items() if v is not None and _resolves(stats, float(k))]
    if not keep:
        return scalar_check("normal.total", stats["scalars"]["normal.total"], refs)

    def lim(sc):
        v = [sc.get(f"normal.band_{k}") for k in keep]
        v = [x for x in v if x is not None]
        return float(sum(v)) if v else None

    rr = []
    for r in refs:
        t = lim(r.get("scalars", {}))
        if t is None:
            continue
        crops = []
        for c in r.get("crops", []):
            ct = lim(c.get("scalars", {}))
            if ct is not None:
                crops.append({"scalars": {"normal.total": ct}})
        rr.append({"scalars": {"normal.total": t}, "crops": crops})
    ours = float(sum(bands[k] for k in keep))
    ch = scalar_check("normal.total", ours, rr)
    ch["why"] = f"bands {keep[0]}-{keep[-1]} c/m: " + ch["why"]
    ch["value_all_bands"] = stats["scalars"]["normal.total"]
    return ch


# ----------------------------------------------------------------------------------------------- distances
def _texstat_scale(refs, mp):
    vals = {}
    for r in refs:
        for c in r.get("crops", []):
            for k, v in (c.get("texstats", {}).get(mp) or {}).items():
                if v is not None:
                    vals.setdefault(k, []).append(v)
    return {k: float(np.std(v)) + 1e-6 for k, v in vals.items() if len(v) >= 2}


def _dist_fn(kind, mp, scale=None):
    if kind == "texstats":
        return lambda a, b: B.texstat_distance(a["texstats"].get(mp), b["texstats"].get(mp), scale) \
            if a.get("texstats", {}).get(mp) and b.get("texstats", {}).get(mp) else None
    if kind == "dists":
        return lambda a, b: D.texture_distance(a.get("dists", {}).get(mp), b.get("dists", {}).get(mp))
    if kind == "swd":
        return lambda a, b: S.distance(a.get("swd", {}).get(mp), b.get("swd", {}).get(mp))
    if kind == "rough_w1":
        return lambda a, b: hist_w1(a["rough_hist"], b["rough_hist"]) \
            if a.get("rough_hist") and b.get("rough_hist") else None
    raise ValueError(kind)


def _clean(xs):
    return [x for x in xs if x is not None and np.isfinite(x)]


def distance_check(kind, mp, st, refs, pass_k=T.DIST_PASS_K):
    ours = st.get("crops") or []
    scale = _texstat_scale(refs, mp) if kind == "texstats" else None
    fn = _dist_fn(kind, mp, scale)
    d90s, within_all, best, best_i = [], [], None, None
    for i, r in enumerate(refs):
        rc = r.get("crops") or []
        within = _clean([fn(a, b) for a, b in itertools.combinations(rc, 2)])
        if within:
            d90s.append(float(np.percentile(within, 90)))
            within_all += within
        cross = _clean([fn(a, b) for a in ours for b in rc])
        if cross:
            v = float(np.median(cross))
            if best is None or v < best:
                best, best_i = v, i
    if best is None or not d90s:
        return _chk(None, "NO_REF", "no comparable reference crops")
    floor = float(np.median(d90s))
    k = best / floor if floor > 0 else float("inf")
    status = "PASS" if k <= pass_k else ("WARN" if k <= T.DIST_WARN_K else "FAIL")
    p10, p90 = np.percentile(within_all, [10, 90])
    ref_id = refs[best_i].get("id") or refs[best_i].get("meta", {}).get("id") or best_i
    return _chk(round(best, 6), status, f"{k:.2f}x the scan-vs-scan floor D90 (PASS <= {pass_k}, WARN <= "
                f"{T.DIST_WARN_K}); nearest ref {ref_id}", round(float(p10), 6), round(float(p90), 6),
                round(floor, 6), ratio=round(k, 3), nearest_ref=ref_id)


# ----------------------------------------------------------------------------------------------- main
CHECKED_SCALARS_PREFIX = ("normal.band_", "normal.total", "roughness.std", "roughness.p50", "albedo.lum_cv",
                          "lum.band_", "lum.cv", "lum.total")


def compare(stats: dict, ref_stats) -> dict:
    """Per-check {value, ref_p10, ref_p90, noise_floor, status, why} (C23 J1 table)."""
    refs = _refs(ref_stats)
    out = absolute_checks(stats)
    few = 0 < len(refs) < T.MIN_REFS_DIST
    sc = stats.get("scalars", {})
    for key in sorted(sc):
        if not key.startswith(CHECKED_SCALARS_PREFIX):
            continue
        if sc[key] is None:
            continue
        if key == "normal.total" and refs and (stats.get("normal") or {}).get("bands"):
            out[key] = _total_check(stats, refs)
            continue
        out[key] = scalar_check(key, sc[key], refs) if refs else _chk(sc[key], "NO_REF", "no reference stats")
    if "albedo.lum_p50" in sc:
        if refs:
            rp = [r["scalars"]["albedo.lum_p50"] for r in refs if "albedo.lum_p50" in r.get("scalars", {})]
            if rp:
                d = min(abs(sc["albedo.lum_p50"] - v) for v in rp)
                out["albedo.ref_p50"] = _chk(sc["albedo.lum_p50"], "PASS" if d <= T.REF_P50_LUM_TOL else "WARN",
                                             f"nearest ref p50 differs by {d:.3f} linear (<= 0.1, pbr-guide req. 5; "
                                             f"tint-dependent: WARN only)", float(np.percentile(rp, 10)),
                                             float(np.percentile(rp, 90)))
        else:
            out["albedo.ref_p50"] = _chk(sc["albedo.lum_p50"], "NO_REF", "no reference stats")
    # roughness spread R2 relative floor + histogram distance (C23: W1 <= floor x 1.5)
    if "roughness.std" in sc and refs:
        rs = [r["scalars"]["roughness.std"] for r in refs if "roughness.std" in r.get("scalars", {})]
        if rs:
            need = T.ROUGH_STD_MIN_FRAC * float(np.median(rs))
            out["roughness.not_flat"] = _chk(sc["roughness.std"], "FAIL" if sc["roughness.std"] < need else "PASS",
                                             f"std {sc['roughness.std']:.3f} >= 0.25 x ref median std = {need:.3f} "
                                             f"(pbr-guide R2)")
    maps = set()
    for c in stats.get("crops") or []:
        maps |= set((c.get("texstats") or {}).keys()) | set((c.get("dists") or {}).keys())
    for mp in sorted(maps):
        for kind in ("texstats", "dists", "swd"):
            if not any((c.get(kind) or {}).get(mp) for c in stats.get("crops", [])):
                continue
            name = f"{kind}.{mp}"
            out[name] = distance_check(kind, mp, stats, refs) if refs else _chk(None, "NO_REF", "no reference stats")
    if any(c.get("rough_hist") for c in stats.get("crops", [])):
        out["roughness.hist_w1"] = distance_check("rough_w1", "roughness", stats, refs, T.ROUGH_W_FLOOR_K) \
            if refs else _chk(None, "NO_REF", "no reference stats")
    # proxy references (refs/stats/<cat>.json "proxy": no scan of the real material exists, e.g. glass = grime
    # overlays): distribution checks are capped at WARN, the reason is the reference data's (j1-closeout)
    proxy = ref_stats.get("proxy") if isinstance(ref_stats, dict) else None
    if proxy and not few:
        absk = set(absolute_checks(stats))
        for k, ch in out.items():
            if k not in absk and ch["status"] == "FAIL":
                out[k] = dict(ch, status="WARN", why=f"proxy refs ({proxy[:60]}...; would be FAIL): " + ch.get("why", ""))
    # too few reference scans (< MIN_REFS_DIST): every distribution check is INFO, absolute checks decide
    if few:
        absk = set(absolute_checks(stats))
        for k, ch in out.items():
            if k not in absk and ch["status"] in ("PASS", "WARN", "FAIL"):
                out[k] = dict(ch, status="INFO", why=f"too few refs ({len(refs)} < {T.MIN_REFS_DIST}; would be "
                              f"{ch['status']}): " + ch.get("why", ""))
    # bands our map does not measure (< 4 cycles per tile, > the resolvable limit): INFO (thresholds, j1-closeout)
    for k in list(out):
        c = _band_c(k)
        if c is None or out[k]["status"] == "INFO" or _resolves(stats, c):
            continue
        lo = stats.get("tile_m") and c < T.BAND_MIN_CYCLES_PER_TILE / float(stats["tile_m"])
        out[k] = dict(out[k], status="INFO", why=("under 4 cycles per tile" if lo else "above the resolvable band")
                      + f" (would be {out[k]['status']}): " + out[k].get("why", ""))
    return out


def worst(checks: dict) -> str:
    s = "PASS"
    for c in checks.values():
        if T.STATUS_ORDER.get(c["status"], 0) > T.STATUS_ORDER[s]:
            s = c["status"]
    return s


def noise_floors(ref_stats) -> dict:
    """Per distance metric, the category noise floor (median D90) and P10/P90 of scan-vs-scan crop distances: what
    lane refs stores in refs/stats/<category>.json["noise_floor"]."""
    refs = _refs(ref_stats)
    out = {}
    if not refs:
        return out
    maps = set()
    for r in refs:
        for c in r.get("crops", []):
            maps |= set((c.get("texstats") or {}).keys())
    for mp in sorted(maps):
        for kind in ("texstats", "dists", "swd"):
            scale = _texstat_scale(refs, mp) if kind == "texstats" else None
            fn = _dist_fn(kind, mp, scale)
            d90, allw = [], []
            for r in refs:
                w = _clean([fn(a, b) for a, b in itertools.combinations(r.get("crops", []), 2)])
                if w:
                    d90.append(float(np.percentile(w, 90))); allw += w
            if d90:
                out[f"{kind}.{mp}"] = {"floor": float(np.median(d90)), "p10": float(np.percentile(allw, 10)),
                                       "p90": float(np.percentile(allw, 90)), "n_pairs": len(allw)}
    return out


def table_md(checks: dict, title: str = "") -> str:
    rows = [f"### {title}" if title else "", "", "| check | value | ref P10 | ref P90 | floor | status | why |",
            "|---|---|---|---|---|---|---|"]
    order = sorted(checks, key=lambda k: (-T.STATUS_ORDER.get(checks[k]["status"], 0), k))
    for k in order:
        c = checks[k]
        rows.append(f"| {k} | {_f(c['value'])} | {_f(c['ref_p10'])} | {_f(c['ref_p90'])} | {_f(c['noise_floor'])} | "
                    f"**{c['status']}** | {c['why']} |")
    return "\n".join(rows)
