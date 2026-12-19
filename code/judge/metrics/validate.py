"""J2 monotonicity validator (C23: "every metric is validated on the J2 ladder: it must be monotonic along each knob
sweep, or it is not used as a gate"; paper_dists.md req. 5: Spearman >= 0.9).

  python -m assetgen.judge.metrics.validate <ladder_dir> [--max-images N]   # bench ladders (renders)
  python -m assetgen.judge.metrics.validate --synthetic [paint_clean]        # numpy-degraded library maps

<ladder_dir> may be one ladder (holds ladder.json or L*/knob_* folders) or any parent (assetgen/out/judge/ladder,
.../swatch): every ladder below is validated. Rung quality q: L<k> -> k; knob_albedo_<v> (resolution divisor) ->
-log2 v; other knobs (fraction of the original) -> v. Metrics per rung = distance to the top rung (L10 / knob value 1)
on the same image (DISTS D + texture term, SWD, texture-statistics distance) and scalars (luminance cv, band
energies). A metric RESPONDS to a knob when its range there is >= 20 % of its largest range over the knobs of that
ladder; it is a valid gate when |Spearman(q, metric)| >= 0.9 on every knob it responds to.
Writes / merges assetgen/judge/metrics/valid.json {"sources": {src: {knob: {metric: {rho, range}}}}, "gates": ...}.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import time
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

from . import bands as B
from . import dists_iqa as D
from . import swd_patch as S
from . import thresholds as T
from .core import decode_normal, encode_normal, gray, load_image, resize, rgb
from .stats import hist_w1, image_stats, material_stats

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
VALID = HERE / "valid.json"
TEX = ROOT / "godot" / "assets" / "gen" / "matlib" / "tex"
RESPOND_FRAC = 0.2


# ------------------------------------------------------------------------------------------------ evaluation
def spearman(q, v):
    q, v = np.asarray(q, float), np.asarray(v, float)
    ok = np.isfinite(v)
    if ok.sum() < 3 or np.ptp(v[ok]) < 1e-12:
        return 0.0
    r = spearmanr(q[ok], v[ok]).statistic
    return 0.0 if not np.isfinite(r) else float(r)


def evaluate(series: dict) -> dict:
    """series {knob: {"q": [..], "metrics": {name: [..]}}} -> {knob: {metric: {rho, range}}}"""
    out = {}
    for knob, s in series.items():
        out[knob] = {}
        for m, vals in s["metrics"].items():
            v = np.asarray([np.nan if x is None else x for x in vals], float)
            rng = float(np.nanmax(v) - np.nanmin(v)) if np.isfinite(v).any() else 0.0
            out[knob][m] = {"rho": round(spearman(s["q"], v), 4), "range": rng,
                            "values": [None if not np.isfinite(x) else float(f"{x:.5g}") for x in v],
                            "q": [float(f"{x:.4g}") for x in s["q"]]}
    return out


def gates(sources: dict) -> dict:
    res = {}
    for src, knobs in sources.items():
        names = {m for k in knobs.values() for m in k}
        for m in names:
            rngs = {k: knobs[k][m]["range"] for k in knobs if m in knobs[k]}
            top = max(rngs.values()) if rngs else 0.0
            g = res.setdefault(m, {"valid": True, "monotone_on": [], "erratic_on": [], "silent_on": []})
            for k, r in rngs.items():
                rho = knobs[k][m]["rho"]
                tag = f"{src}:{k}"
                if top <= 0 or r < RESPOND_FRAC * top:
                    g["silent_on"].append(tag)
                elif abs(rho) >= T.SPEARMAN_MIN:
                    g["monotone_on"].append(f"{tag} ({rho:+.2f})")
                else:
                    g["erratic_on"].append(f"{tag} ({rho:+.2f})")
    for m, g in res.items():
        g["valid"] = bool(g["monotone_on"]) and not g["erratic_on"]
    return dict(sorted(res.items()))


def write_valid(new_sources: dict) -> dict:
    d = {}
    if VALID.exists():
        try:
            d = json.loads(VALID.read_text())
        except Exception:  # noqa: BLE001
            d = {}
    srcs = d.get("sources", {})
    srcs.update(new_sources)
    out = {"contract": "C23 J2 monotonicity", "spearman_min": T.SPEARMAN_MIN, "respond_frac": RESPOND_FRAC,
           "dists_backend": D.backend(), "updated": time.strftime("%Y-%m-%d %H:%M"), "gates": gates(srcs),
           "sources": srcs}
    VALID.write_text(json.dumps(out, indent=1))
    return out


# ------------------------------------------------------------------------------------------------ maps (synthetic)
def degrade(maps: dict, knob: str, v: float) -> dict:
    """numpy stand-ins for the C23 knobs on texture maps: albedo / normal_res = resolution divisor v (Lanczos down
    then up, paper_vistexres R8); normal = strength v; rough = roughness variance v (flattened toward the mean)."""
    m = dict(maps)

    def res(a, div):
        if div <= 1:
            return a
        h, w = a.shape[:2]
        f = a.astype(np.float32) / (255.0 if a.dtype == np.uint8 else 1.0)
        f = resize(resize(f, max(2, round(h / div)), max(2, round(w / div))), h, w)
        return np.clip(np.round(f * 255), 0, 255).astype(np.uint8) if a.dtype == np.uint8 else f
    if knob == "albedo":
        m["albedo"] = res(maps["albedo"], v)
    elif knob == "normal_res":
        m["normal"] = res(maps["normal"], v)
    elif knob == "normal":
        sx, sy, _, _ = decode_normal(maps["normal"], v)
        m["normal"] = encode_normal(sx, sy)
    elif knob == "rough":
        r = gray(maps["roughness"])
        m["roughness"] = (r.mean() + (r - r.mean()) * v).astype(np.float32)
    return m


def combined(maps: dict, k: int, n: int = 11) -> dict:
    f = k / (n - 1)
    m = degrade(maps, "albedo", 16.0 ** (1 - f))
    m = degrade(m, "normal", f)
    return degrade(m, "rough", f)


def stats_metrics(st: dict, top: dict) -> dict:
    """Distances (aligned crops, median) + scalars of one rung's material_stats vs the top rung's."""
    out = {}
    pairs = list(zip(st["crops"], top["crops"]))
    for mp in ("albedo", "normal", "roughness"):
        v = [B.texstat_distance(a["texstats"].get(mp), b["texstats"].get(mp)) for a, b in pairs
             if a["texstats"].get(mp) and b["texstats"].get(mp)]
        if v:
            out[f"texstats.{mp}"] = float(np.median(v))
        v = [D.texture_distance(a["dists"].get(mp), b["dists"].get(mp)) for a, b in pairs if a["dists"].get(mp)]
        v = [x for x in v if x is not None]
        if v:
            out[f"dists.{mp}"] = float(np.median(v))
        v = [S.distance(a["swd"].get(mp), b["swd"].get(mp)) for a, b in pairs if a["swd"].get(mp)]
        v = [x for x in v if x is not None]
        if v:
            out[f"swd.{mp}"] = float(np.median(v))
    v = [hist_w1(a["rough_hist"], b["rough_hist"]) for a, b in pairs if a.get("rough_hist")]
    if v:
        out["roughness.hist_w1"] = float(np.median(v))
    for k, x in st["scalars"].items():
        if x is not None:
            out[k] = float(np.log10(max(x, 1e-12))) if (".band_" in k or k.endswith(".total")) else float(x)
    return out


def load_surface(surface: str, px: int = 512) -> dict:
    """Library maps of one surface (godot/assets/gen/matlib/tex), centre px x px region (crop keeps texel density)."""
    from PIL import Image

    def L(name, mode="RGB"):
        a = np.asarray(Image.open(TEX / name).convert(mode))
        h, w = a.shape[:2]
        y0, x0 = (h - px) // 2, (w - px) // 2
        return a[y0:y0 + px, x0:x0 + px] if px < h else a
    orm = L(f"{surface}_orm.jpg")
    return {"albedo": L(f"{surface}_albedo.jpg"), "normal": L(f"{surface}_normal.jpg"),
            "roughness": orm[..., 1], "metallic": orm[..., 2]}


def synthetic(surface: str = "paint_clean", px: int = 512, tile_m: float | None = None, knobs=None,
              log=print) -> dict:
    """Build the synthetic map ladder of a library surface and evaluate every metric's monotonicity."""
    tile_full = json.loads((ROOT / "godot/assets/gen/matlib/matlib.json").read_text())["surfaces"][surface]["tile_m"]
    maps = load_surface(surface, px)
    from PIL import Image
    w_full = Image.open(TEX / f"{surface}_albedo.jpg").size[0]
    tile_m = tile_m or tile_full * maps["albedo"].shape[1] / w_full
    cls = "painted_metal"
    plan = {"albedo": [1, 2 ** .5, 2, 2 * 2 ** .5, 4, 8, 16], "normal_res": [1, 2, 4, 8, 16],
            "normal": [1, .75, .5, .25, 0], "rough": [1, .75, .5, .25, 0], "combined": list(range(11))}
    if knobs:
        plan = {k: v for k, v in plan.items() if k in knobs}
    t0 = time.time()
    top = material_stats(maps, tile_m, cls)
    series = {}
    for knob, vals in plan.items():
        q, mets = [], {}
        for v in vals:
            if knob == "combined":
                m = combined(maps, v)
                qq = v
            else:
                m = degrade(maps, knob, v)
                qq = -math.log2(v) if knob in ("albedo", "normal_res") else v
            st = top if (knob != "combined" and v == 1) or (knob == "combined" and v == 10) else \
                material_stats(m, tile_m, cls)
            q.append(qq)
            for name, x in stats_metrics(st, top).items():
                mets.setdefault(name, [None] * (len(q) - 1)).append(x)
            for name in mets:
                if len(mets[name]) < len(q):
                    mets[name].append(None)
        series[knob] = {"q": q, "metrics": mets}
        log(f"  synthetic {surface} knob {knob}: {len(vals)} rungs ({time.time() - t0:.0f} s)")
    return evaluate(series)


# ------------------------------------------------------------------------------------------------ renders
RUNG = re.compile(r"^(L(\d+)|knob_([a-z]+)_([0-9.]+))$")


def find_ladders(root: Path) -> list[Path]:
    out = []
    for p in [root] + [d for d in root.rglob("*") if d.is_dir()]:
        if (p / "ladder.json").exists() or any(RUNG.match(c.name) for c in p.iterdir() if c.is_dir()):
            if not RUNG.match(p.name):
                out.append(p)
    return sorted(set(out))


def _images(d: Path) -> dict:
    return {str(p.relative_to(d)).replace("\\", "/"): p for p in d.rglob("*.png")
            if not p.stem.endswith(("_mask", "_nraw"))}


def ladder_series(lad: Path, max_images: int = 6, log=print) -> dict:
    meta = json.loads((lad / "ladder.json").read_text()) if (lad / "ladder.json").exists() else {}
    m_per_px = float(meta.get("m_per_px") or 1e-3)
    copies = meta.get("copies", {})
    rungs = {c.name: c for c in lad.iterdir() if c.is_dir() and RUNG.match(c.name)}
    for f, src in copies.items():
        if f not in rungs and src in rungs:
            rungs[f] = rungs[src]
    groups = {}
    for name, d in rungs.items():
        mt = RUNG.match(name)
        if mt.group(2) is not None:
            groups.setdefault("combined", []).append((float(mt.group(2)), d, mt.group(2) == str(max(
                int(RUNG.match(n).group(2)) for n in rungs if RUNG.match(n).group(2) is not None))))
        else:
            knob, v = mt.group(3), float(mt.group(4))
            q = -math.log2(v) if knob == "albedo" else v
            groups.setdefault(knob, []).append((q, d, abs(v - 1) < 1e-9))
    series = {}
    cache = {}
    for knob, rs in groups.items():
        rs.sort(key=lambda x: x[0])
        tops = [r for r in rs if r[2]]
        if not tops or len(rs) < 3:
            log(f"  {lad.name}/{knob}: no top rung or < 3 rungs, skipped")
            continue
        topd = tops[0][1]
        common = set(_images(topd))
        for _, d, _ in rs:
            common &= set(_images(d))
        names = sorted(common)
        if len(names) > max_images:
            idx = np.linspace(0, len(names) - 1, max_images).round().astype(int)
            names = [names[i] for i in idx]
        if not names:
            continue
        q, mets = [], {}
        for qq, d, _ in rs:
            per = {}
            for nm in names:
                a = load_image(d / nm)
                b = load_image(topd / nm)
                kind = "normal" if Path(nm).stem.endswith("_n") else "rgb"
                dd = D.dists(b, a)
                per.setdefault(f"dists.{kind}", []).append(dd["D"])
                per.setdefault(f"dists_texture.{kind}", []).append(dd["texture"])
                per.setdefault(f"swd.{kind}", []).append(S.swd(rgb(a), rgb(b)))
                key = (str(d / nm))
                if key not in cache:
                    cache[key] = image_stats(a, m_per_px, crops=False)
                tk = str(topd / nm)
                if tk not in cache:
                    cache[tk] = image_stats(b, m_per_px, crops=False)
                ia, ib = cache[key], cache[tk]
                per.setdefault(f"texstats.{kind}", []).append(B.texstat_distance(ia["texstats"], ib["texstats"]))
                for k, x in ia["scalars"].items():
                    if x is not None:
                        per.setdefault(f"{k}.{kind}", []).append(
                            float(np.log10(max(x, 1e-12))) if (".band_" in k or k.endswith(".total")) else float(x))
            q.append(qq)
            for k, v in per.items():
                v = [x for x in v if x is not None]
                mets.setdefault(k, [None] * (len(q) - 1)).append(float(np.median(v)) if v else None)
            for k in mets:
                if len(mets[k]) < len(q):
                    mets[k].append(None)
        series[knob] = {"q": q, "metrics": mets}
        log(f"  {lad.relative_to(ROOT) if lad.is_relative_to(ROOT) else lad} knob {knob}: {len(rs)} rungs x "
            f"{len(names)} images")
    return series


def validate_dir(path: Path, max_images: int = 6, log=print) -> dict:
    out = {}
    for lad in find_ladders(path):
        s = ladder_series(lad, max_images, log)
        if s:
            src = str(lad.relative_to(ROOT) if lad.is_relative_to(ROOT) else lad).replace("\\", "/")
            out[src] = evaluate(s)
    return out


def summary_lines(res: dict) -> list[str]:
    g = gates(res)
    return [f"  {m:32s} {'VALID' if v['valid'] else 'not valid'}: monotone {v['monotone_on']} "
            f"erratic {v['erratic_on']}" for m, v in g.items()]


def main(argv=None):
    ap = argparse.ArgumentParser(description="C23 J2 metric monotonicity validator")
    ap.add_argument("ladder_dir", nargs="?")
    ap.add_argument("--synthetic", nargs="?", const="paint_clean", default=None,
                    help="validate on numpy-degraded library maps of this surface (default paint_clean)")
    ap.add_argument("--max-images", type=int, default=6)
    ap.add_argument("--px", type=int, default=512)
    a = ap.parse_args(argv)
    if not a.ladder_dir and not a.synthetic:
        ap.error("give a ladder dir or --synthetic")
    new = {}
    if a.synthetic:
        new[f"synthetic:{a.synthetic}"] = synthetic(a.synthetic, a.px)
    if a.ladder_dir:
        p = Path(a.ladder_dir)
        if not p.exists():
            raise SystemExit(f"validate: {p} does not exist (bench ladders land in assetgen/out/judge/ladder/)")
        r = validate_dir(p, a.max_images)
        if not r:
            print(f"validate: no ladders found under {p}")
        new.update(r)
    out = write_valid(new)
    print("\n".join(summary_lines(new)))
    print(f"-> {VALID.relative_to(ROOT)} ({sum(v['valid'] for v in out['gates'].values())} valid gates of "
          f"{len(out['gates'])})")


if __name__ == "__main__":
    main()
