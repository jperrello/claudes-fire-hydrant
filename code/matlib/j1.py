"""C23 J1 per library surface variant (lane library, M-JD).

`python -m assetgen.matlib.j1 [--out DIR] [--only v1,v2] [--crops] [--tag before]`

For every variant in godot/assets/gen/matlib/matlib.json: the library maps with the shader's multipliers applied
(assetgen.judge.measure.effective_maps: tint, albedo_mul, rough_mul / rough_spread, metal_mul, normal_strength,
close-range detail albedo) + the shared detail normal's band energy (measure.detail_bands) -> metrics.material_stats
-> metrics.compare against assetgen/judge/refs/stats/<category>.json (category from refs/categories.json; absolute
checks only while a category has no stats). Density = albedo px / tile_m (the shader's density on a metre-UV face).
Tint paths: white plus the dull pigments of the materials skill for tintable (light-base) surfaces.
Writes <out>/j1_<tag>.json + .md (per variant: status, counts, failing checks).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from assetgen.judge import measure as M                      # noqa: E402
from assetgen.judge.metrics import thresholds as T           # noqa: E402
from assetgen.judge.metrics.bands import band_shape          # noqa: E402
from assetgen.judge.metrics import compare, worst              # noqa: E402
from assetgen.judge.metrics.stats import material_stats      # noqa: E402

CATS = json.loads((ROOT / "assetgen" / "judge" / "refs" / "categories.json").read_text())
FX = ("glass_dirty", "crystal_glow", "fluid_glow")
# tint paths (sRGB vertex colours): white + the materials skill pigments (red, yellow, olive) for light-base surfaces
PIGMENTS = {"white": (1, 1, 1), "red": (0x8C / 255, 0x2A / 255, 0x22 / 255), "yellow": (0xB9 / 255, 0x8F / 255, 0x1E / 255),
            "olive": (0x4A / 255, 0x51 / 255, 0x32 / 255)}
TINTABLE = ("paint", "paint_clean", "paint_clean_hd", "plastic")   # = conform.PIGMENT_SURFACES (paint-colour bases)


def ref_category(variant, surface):
    v = CATS["variants"].get(variant) or {}
    s = CATS["surfaces"].get(surface) or {}
    return v.get("category") or s.get("category")


_REFS = {}


def load_refs(cat):
    if cat not in _REFS:
        p = M.REFSTATS / f"{cat}.json"
        _REFS[cat] = json.loads(p.read_text()) if (cat and p.exists()) else None
    return _REFS[cat]


def measure_variant(man, variant, crops=False, tints=None):
    p = M.variant_params(man, variant)
    s = p["surface"]
    cat, mcat = M.ref_category(variant, s)
    alb = M.load_tex(f"{s}_albedo.jpg")
    px = alb.shape[1] if alb is not None else 0
    ppm = px / p["tile_m"] if px else 0
    refs = load_refs(cat)
    out = {"variant": variant, "surface": s, "category": cat, "metrics_category": mcat, "tile_m": p["tile_m"],
           "px": px, "px_per_m": round(ppm, 1), "refs": bool(refs), "tints": {}}
    white_tint = p.get("tint", "#FFFFFF").upper() in ("#FFFFFF", "#FFFFFFFF")
    names = tints or (list(PIGMENTS) if (s in TINTABLE and white_tint) else ["white"])
    for tn in names:
        maps, _ = M.effective_maps(p, PIGMENTS[tn] + (1,))
        if maps is None:
            continue
        # M-JD roughness-spread knob (surface.gdshaderinc: mix(rough_mid, orm.g, rough_spread) x rough_mul, then wet)
        orm = M.load_tex(f"{s}_orm.jpg")
        if orm is not None and "roughness" in maps:
            g = orm[..., 1] / 255.0
            mid, sp = p.get("rough_mid") or 0.5, p.get("rough_spread") or 1.0
            r = (mid + (g - mid) * sp) * p["rough_mul"]
            r = r + (0.08 - r) * p["wet"] * 0.9
            maps["roughness"] = np.clip(r, 0.04, 1.0).astype(np.float32)
        if variant in FX or s in ("glass", "fluid"):
            maps.pop("metallic", None)   # ORM B is a data channel (glass streaks / fluid), not metalness
        st = material_stats(maps, p["tile_m"], mcat, crops=crops and tn == "white")
        st["density"]["albedo_px_per_m"] = ppm
        nrm = M.load_tex(f"{s}_normal.jpg")
        st["density"]["normal_px_per_m"] = (nrm.shape[1] / p["tile_m"]) if nrm is not None else ppm
        db, w = M.detail_bands(p)
        if db and st.get("normal"):
            base = dict(st["normal"]["bands"])
            comb = {k: (base.get(k) or 0.0) + (db.get(k) or 0.0) if (base.get(k) is not None or db.get(k)) else None
                    for k in base}
            st["normal"].update(bands_base=base, bands_detail=db, bands=comb,
                                total=float(sum(v for v in comb.values() if v)))
            st["normal"]["nyquist"] = max(st["normal"]["nyquist"], 512 / p["detail_tile_m"] / 2)   # detail resolves
            st["normal"]["shape"] = band_shape(comb, nyquist=st["normal"]["nyquist"])
            for k, v in comb.items():
                if v is not None:
                    st["scalars"][f"normal.band_{k}"] = v
            st["scalars"]["normal.total"] = st["normal"]["total"]
        ch = compare(st, refs)
        if db and st.get("normal"):
            nyq = ppm / 2
            share = {k: db[k] / st["normal"]["bands"][k] for k in db
                     if db.get(k) and st["normal"]["bands"].get(k) and float(k) <= nyq}
            if share:
                k = max(share, key=share.get)
                ch["normal.detail_share"] = {"value": round(share[k], 3), "status": "WARN" if share[k] > 0.5 else "PASS",
                                             "why": f"shared detail = {100 * share[k]:.0f}% of band {k}"}
        # bands under 4 cycles per tile / above max(map Nyquist, detail Nyquist) and categories with < 6 refs report
        # INFO inside metrics.compare (thresholds.BAND_MIN_CYCLES_PER_TILE, MIN_REFS_DIST; j1-closeout)
        if tn != "white":   # tint paths: only albedo validity matters (the rest is identical to white)
            ch = {k: v for k, v in ch.items() if k.startswith("albedo.") and k != "albedo.ref_p50"
                  and k != "albedo.class_band"}
        cnt = {}
        for c in ch.values():
            cnt[c["status"]] = cnt.get(c["status"], 0) + 1
        sc = st["scalars"]
        out["tints"][tn] = {
            "status": worst(ch), "counts": cnt,
            "bad": {k: {"value": c.get("value"), "status": c["status"], "p10": c.get("ref_p10"),
                        "p90": c.get("ref_p90"), "why": c.get("why", "")[:160]}
                    for k, c in ch.items() if c["status"] in ("FAIL", "WARN")},
            "key": {"lum_p50": sc.get("albedo.lum_p50"), "rough_mean": sc.get("roughness.mean"),
                    "rough_std": sc.get("roughness.std"), "normal_total": sc.get("normal.total"),
                    "bands": {k: v for k, v in (st.get("normal") or {}).get("bands", {}).items() if v},
                    "metal_mean": (st.get("metallic") or {}).get("mean"),
                    "grey_metal": (st.get("metallic") or {}).get("frac_grey")}}
    out["status"] = worst({k: {"status": v["status"]} for k, v in out["tints"].items()})
    return out


def run(only=None, crops=False, tag="now", out=None):
    man = json.loads((M.MATLIB / "matlib.json").read_text())
    vs = [v for v in man["variants"] if (not only or v in only)]
    res = {"tag": tag, "time": time.strftime("%Y-%m-%d %H:%M"), "variants": {}}
    for v in vs:
        t0 = time.time()
        r = measure_variant(man, v, crops=crops)
        res["variants"][v] = r
        bad = sorted({k for t in r["tints"].values() for k, c in t["bad"].items() if c["status"] == "FAIL"})
        print(f"[j1] {v:22s} {r['status']:6s} {r['px_per_m']:7.0f} px/m  refs={int(r['refs'])}  "
              f"FAIL {','.join(bad)}  ({time.time() - t0:.1f}s)", flush=True)
    od = Path(out) if out else ROOT / "godot" / "labs" / "material_lab" / "results" / "2026-12-18-judge"
    od.mkdir(parents=True, exist_ok=True)
    (od / f"j1_{tag}.json").write_text(json.dumps(res, indent=1, default=float))
    (od / f"j1_{tag}.md").write_text(to_md(res))
    return res


def to_md(res):
    L = [f"# J1 per library variant ({res['tag']}, {res['time']})", "",
         "| variant | surface | category | refs | px/m | status | PASS/WARN/FAIL/NO_REF | FAIL / WARN checks |",
         "|---|---|---|---|---|---|---|---|"]
    for v, r in res["variants"].items():
        cnt = {}
        for t in r["tints"].values():
            for k, n in t["counts"].items():
                cnt[k] = cnt.get(k, 0) + n
        bad = []
        for tn, t in r["tints"].items():
            for k, c in t["bad"].items():
                bad.append(f"{c['status']} {k}" + ("" if tn == "white" else f" [{tn}]"))
        L.append(f"| {v} | {r['surface']} | {r['category']} | {'y' if r['refs'] else '-'} | {r['px_per_m']:.0f} | "
                 f"{r['status']} | {cnt.get('PASS', 0)}/{cnt.get('WARN', 0)}/{cnt.get('FAIL', 0)}/{cnt.get('NO_REF', 0)} | "
                 f"{'; '.join(sorted(set(bad)))[:400]} |")
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--crops", action="store_true")
    ap.add_argument("--tag", default="now")
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    run([x for x in a.only.split(",") if x] or None, a.crops, a.tag, a.out)


if __name__ == "__main__":
    main()
