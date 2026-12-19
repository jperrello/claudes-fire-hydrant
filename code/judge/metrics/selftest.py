"""J1 metrics self-test: `python -m assetgen.judge.metrics.selftest [--quick | --full]`.

Default: 512 px library crops, synthetic ladder on 3 knobs at 256 px with the active DISTS backend. --quick: the
synthetic ladder on the filter-bank backend. --full: every synthetic knob at 512 px.

Exercises every piece on real library textures (godot/assets/gen/matlib/tex) and a synthetic ladder: colour /
normal decoding, Parseval + physical band placement, scale invariance of the band grid, material_stats / compare
(self-reference PASS, cross-category discrimination), DISTS (both backends) and SWD orderings, image_stats, the
monotonicity validator on maps and on a fake render ladder, and measure.py on props/hydrant (--no-crops).
Exit code 1 on any failure.
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import time
import traceback
from pathlib import Path

import numpy as np
from PIL import Image

from . import bands as B
from . import checks as C
from . import dists_iqa as D
from . import swd_patch as S
from . import thresholds as T
from . import validate as V
from .core import decode_normal, encode_normal, lin_to_srgb, resize, srgb_to_lin
from .stats import image_stats, material_stats

ROOT = Path(__file__).resolve().parents[3]
TEX = ROOT / "godot" / "assets" / "gen" / "matlib" / "tex"
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond), detail))
    print(f"  [{'ok' if cond else 'FAIL'}] {name} {detail}")


def tex(name, px=None):
    a = np.asarray(Image.open(TEX / name).convert("RGB"))
    if px:
        a = a[:px, :px]
    return a


def surface_maps(s, px=None):
    orm = tex(f"{s}_orm.jpg", px)
    return {"albedo": tex(f"{s}_albedo.jpg", px), "normal": tex(f"{s}_normal.jpg", px), "roughness": orm[..., 1],
            "metallic": orm[..., 2], "ao": orm[..., 0]}


def t_core():
    x = np.linspace(0, 1, 101, dtype=np.float32)
    check("srgb round trip", np.allclose(lin_to_srgb(srgb_to_lin(x)), x, atol=1e-5))
    rng = np.random.default_rng(1)
    sx, sy = rng.normal(0, .2, (64, 64)).astype(np.float32), rng.normal(0, .2, (64, 64)).astype(np.float32)
    dx, dy, _, ue = decode_normal(encode_normal(sx, sy))
    check("normal encode/decode", np.abs(dx - sx).max() < 0.02 and ue < 0.01, f"max err {np.abs(dx - sx).max():.4f}")


def t_bands():
    rng = np.random.default_rng(0)
    f = rng.normal(size=(256, 256))
    be = B.band_energy(f, 1024.0)
    s = sum(v for v in be["bands"].values() if v)
    check("Parseval: bands sum to variance", abs(s - be["total"]) < 1e-6 * be["total"] + 1e-9, f"{s:.6f} vs {be['total']:.6f}")
    # 64 cycles/m sinusoid on a 2 m, 512 px map
    y, x = np.mgrid[0:512, 0:512] / 256.0
    sig = np.sin(2 * np.pi * 64 * x)
    b = B.band_energy(sig, 256.0)["bands"]
    check("sinusoid lands in its band", max(b, key=lambda k: b[k] or 0) == "64", str({k: round(v, 3) for k, v in b.items() if v}))
    # scale invariance: the same physical field at 2 resolutions (one octave apart) -> same bands below Nyquist
    g = np.real(np.fft.ifft2(np.fft.fft2(rng.normal(size=(1024, 1024))) /
                             np.maximum(np.hypot(*np.meshgrid(np.fft.fftfreq(1024), np.fft.fftfreq(1024))), 1e-3)))
    hi = B.band_energy(g, 512.0)["bands"]        # 2 m tile
    lo = B.band_energy(resize(g.astype(np.float32), 512, 512), 256.0)["bands"]
    rel = [abs(hi[k] - lo[k]) / hi[k] for k in ("2", "4", "8", "16", "32", "64")]
    check("band grid is resolution-invariant (2-64 c/m)", max(rel) < 0.1, f"max rel diff {max(rel):.3f}")
    # a band above Nyquist reads 0
    check("band above Nyquist = 0", lo["512"] == 0.0)
    ts = B.texstats(f, 1024.0, periodic=True)
    check("texstats vector", len(ts) > 50 and all(np.isfinite(v) for v in ts.values()), f"{len(ts)} entries")


def t_material(quick):
    t0 = time.time()
    px = 512 if quick else None
    tile = lambda t: t * (512 / 1024) if quick else t   # noqa: E731 (centre crop keeps texel density)
    paint = material_stats(surface_maps("paint_clean", px), tile(2.0), "painted_metal")
    check("material_stats on paint_clean", "crops" in paint and len(paint["crops"]) == 9, f"{time.time() - t0:.1f} s")
    json.dumps(paint)
    check("stats JSON-serialisable", True, f"{len(json.dumps(paint)) / 1e6:.2f} MB")
    check("paint density 512 px/m", abs(paint["density"]["albedo_px_per_m"] - 512) < 1)
    g = paint["metallic"]["frac_grey"]
    mb = C.absolute_checks(paint).get("metallic.binary", {})
    check("metallic binariness check consistent with the map", (mb.get("status") == "FAIL") == (g > T.GREY_METAL_MAX),
          f"grey {g:.3f} -> {mb.get('status')}")
    rust = material_stats(surface_maps("rust_metal", px), tile(2.0), "rusted_metal")
    rubber = material_stats(surface_maps("rubber", px), tile(1.0), "rubber")
    # self-reference: comparing a material with itself passes every scalar / distance check
    # (x MIN_REFS_DIST copies: with fewer refs distribution checks are INFO "too few refs", tested below)
    selfc = C.compare(paint, [paint] * T.MIN_REFS_DIST)
    bad = {k: v["status"] for k, v in selfc.items() if k.startswith(("texstats", "dists", "swd", "roughness.hist",
                                                                       "normal.band", "roughness.std"))
           and v["status"] not in ("PASS", "NO_REF") and not (v["status"] == "INFO" and ("cycles per" in v["why"] or "resolv" in v["why"]))}
    check("compare(self, [self]) passes ref checks", not bad, str(bad))
    cross = C.compare(rubber, [paint, rust] * (T.MIN_REFS_DIST // 2))
    fails = [k for k, v in cross.items() if v["status"] == "FAIL"]
    check("compare(rubber, paint+rust refs) fails some checks", len(fails) >= 2, str(fails[:6]))
    check("every check has the C23 fields", all(set(v) >= {"value", "ref_p10", "ref_p90", "noise_floor", "status", "why"}
                                                for v in cross.values()))
    nf = C.noise_floors([paint, rust])
    check("noise_floors", "dists.albedo" in nf and nf["dists.albedo"]["floor"] > 0, str({k: round(v["floor"], 4) for k, v in list(nf.items())[:4]}))
    few = C.compare(rubber, [paint, rust])
    fs = {k: v["status"] for k, v in few.items() if k.startswith(("normal.band", "normal.total", "dists", "swd",
                                                                  "texstats", "roughness.p50", "albedo.lum_cv"))}
    check(f"< {T.MIN_REFS_DIST} refs -> distribution checks INFO, absolute checks kept",
          fs and all(v in ("INFO", "NO_REF") for v in fs.values()) and few["density.albedo"]["status"] != "INFO"
          and "too few refs" in few["normal.total"]["why"], str(sorted(set(fs.values()))))
    lo = C.T.BAND_MIN_CYCLES_PER_TILE / paint["tile_m"]
    under = [k for k in cross if k.startswith("normal.band_") and float(k[12:]) < lo]
    check("bands under 4 cycles per tile -> INFO", under and all(cross[k]["status"] == "INFO" for k in under),
          str({k: cross[k]["status"] for k in under}))
    over = [k for k in cross if k.startswith("normal.band_") and float(k[12:]) > paint["normal"]["nyquist"]]
    check("bands above Nyquist -> INFO", all(cross[k]["status"] == "INFO" for k in over), str(over))
    noref = C.compare(paint, [])
    check("no refs -> NO_REF", noref["normal.total"]["status"] == "NO_REF" and noref["density.albedo"]["status"] in ("WARN", "PASS"))
    print("  " + C.table_md({k: v for k, v in cross.items() if v["status"] != "NO_REF"}, "rubber vs painted/rusted refs")
          .replace("\n", "\n  ")[:3000])


def t_dists():
    a = tex("concrete_albedo.jpg")[:512, :512].astype(np.float32) / 255
    rng = np.random.default_rng(0)
    from scipy import ndimage
    blur = lambda s: np.stack([ndimage.gaussian_filter(a[..., i], s) for i in range(3)], -1)  # noqa: E731
    for bk in ("torch", "fbank"):
        if bk == "fbank":
            os.environ["GAME2_NO_TORCH"] = "1"
        try:
            name = D.backend()
            d0 = D.dists(a, a)["D"]
            dn1 = D.dists(a, np.clip(a + rng.normal(0, .03, a.shape), 0, 1))["D"]
            dn2 = D.dists(a, np.clip(a + rng.normal(0, .12, a.shape), 0, 1))["D"]
            db1, db2 = D.dists(a, blur(1))["D"], D.dists(a, blur(4))["D"]
            ok = d0 < 1e-3 and d0 < dn1 < dn2 and d0 < db1 < db2
            check(f"DISTS [{name}] identity ~0 and noise / blur ladders ordered", ok,
                  f"D0 {d0:.4f} noise {dn1:.3f}<{dn2:.3f} blur {db1:.3f}<{db2:.3f}")
            # two different crops of one texture are closer than two different materials (texture term)
            c1, c2 = D.feature_means(a[:256, :256]), D.feature_means(a[256:, 256:])
            o = D.feature_means(tex("rubber_albedo.jpg")[:256, :256])
            same, diff = D.texture_distance(c1, c2), D.texture_distance(c1, o)
            check(f"DISTS [{name}] texture: crop-vs-crop < material-vs-material", same < diff, f"{same:.4f} < {diff:.4f}")
        finally:
            os.environ.pop("GAME2_NO_TORCH", None)
    s1 = S.swd(a[:256, :256], a[256:, 256:])
    s2 = S.swd(a[:256, :256], tex("rubber_albedo.jpg")[:256, :256].astype(np.float32) / 255)
    check("SWD identity 0", S.swd(a, a) == 0.0)
    check("SWD crop-vs-crop < material-vs-material", s1 < s2, f"{s1:.4f} < {s2:.4f}")


def t_image():
    a = tex("brick_albedo.jpg")[:384, :384]
    st = image_stats(a, 2.0 / 1024)
    check("image_stats", len(st["crops"]) == 9 and "lum.band_64" in st["scalars"], f"px/m {st['px_per_m']:.0f}")
    st2 = image_stats(a[::2, ::2], 4.0 / 1024)
    k = "lum.band_16"
    r = st2["scalars"][k] / st["scalars"][k]
    check("image_stats bands are physical (half-res render, same band)", 0.7 < r < 1.3, f"ratio {r:.2f}")
    c = C.compare(st2, [st])
    check("compare on image stats", "lum.band_16" in c and "dists.image" in c, str({k: v["status"] for k, v in list(c.items())[:5]}))


def t_validate(quick):
    t0 = time.time()
    if quick:   # quick: the filter-bank backend (the full run, `validate --synthetic`, uses the VGG16 DISTS)
        os.environ["GAME2_NO_TORCH"] = "1"
    try:
        full = "--full" in sys.argv
        res = V.synthetic("paint_clean", px=512 if full else 256, knobs=None if full else
                          ["albedo", "normal", "rough"], log=lambda *a: None)
    finally:
        os.environ.pop("GAME2_NO_TORCH", None)
    g = V.gates({"synthetic": res})
    want = {"dists.albedo": "albedo", "texstats.albedo": "albedo", "normal.total": "normal",
            "roughness.std": "rough", "roughness.hist_w1": "rough", "swd.normal": "normal"}
    for m, knob in want.items():
        rho = res.get(knob, {}).get(m, {}).get("rho")
        check(f"synthetic ladder: {m} monotone on {knob}", rho is not None and abs(rho) >= T.SPEARMAN_MIN, f"rho {rho}")
    nval = sum(v["valid"] for v in g.values())
    check("synthetic ladder evaluated", nval > 5, f"{nval} valid of {len(g)} ({time.time() - t0:.0f} s)")
    # fake render ladder in the bench layout (L0..L10 + knob_albedo_*) -> validate_dir
    with tempfile.TemporaryDirectory() as td:
        lad = Path(td) / "ladder" / "fake"
        base = tex("concrete_albedo.jpg")[:256, :256]
        for k in range(11):
            m = V.degrade({"albedo": base}, "albedo", 16.0 ** (1 - k / 10))["albedo"]
            (lad / f"L{k}" / "crops").mkdir(parents=True)
            Image.fromarray(m).save(lad / f"L{k}" / "crops" / "front_0.png")
        for v in (1.414, 2, 4, 8, 16):
            m = V.degrade({"albedo": base}, "albedo", v)["albedo"]
            (lad / f"knob_albedo_{v:g}" / "crops").mkdir(parents=True)
            Image.fromarray(m).save(lad / f"knob_albedo_{v:g}" / "crops" / "front_0.png")
        (lad / "ladder.json").write_text(json.dumps({"m_per_px": 0.25 / 256, "copies": {"knob_albedo_1": "L10"}}))
        r = V.validate_dir(Path(td), log=lambda *a: None)
        src = next(iter(r)) if r else None
        rho = r[src]["combined"]["dists.rgb"]["rho"] if src else None
        rho2 = r[src]["albedo"]["dists.rgb"]["rho"] if src else None
        check("render-ladder validator (fake bench layout)", rho is not None and abs(rho) >= 0.9 and abs(rho2) >= 0.9,
              f"DISTS rho combined {rho}, albedo {rho2}")


def t_measure():
    from .. import measure as Mz
    with tempfile.TemporaryDirectory() as td:
        res = Mz.run("props/hydrant", crops=False, out_dir=Path(td))
        mats = {m["material"]: m for m in res["materials"]}
        pv = mats.get("surf_paint_vehicle")
        st = pv and pv["tints"][0]["checks"]["density.albedo"]
        want = pv["texture_px"] / pv["tile_m"]       # library may change: check against the live tile_m / px
        exp = "FAIL" if want < T.DENSITY_FLOOR else ("WARN" if want < T.DENSITY_HERO else "PASS")
        check(f"measure hydrant: paint_vehicle density {want:.0f} px/m -> {exp}", st and st["status"] == exp
              and abs(st["value"] - want) < 1, str(st and (st["value"], st["status"])))
        mk = res.get("masks") or {}
        check("measure hydrant: wear mask edge width measured", mk.get("edge_core_width_mm") is not None,
              f"{mk.get('edge_core_width_mm')} mm")
        check("measure hydrant: md + json written", (Path(td) / "measure.md").exists() and (Path(td) / "measure.json").exists())


def main():
    quick = "--quick" in sys.argv
    t0 = time.time()
    print(f"metrics selftest (DISTS backend {D.backend()}: {D.backend_why()})")
    for f in (t_core, t_bands, lambda: t_material(quick), t_dists, t_image, lambda: t_validate(quick), t_measure):
        try:
            f()
        except Exception as e:  # noqa: BLE001
            traceback.print_exc()
            check(f"{getattr(f, '__name__', 'test')} raised", False, repr(e))
    n_bad = sum(1 for _, ok, _ in RESULTS if not ok)
    print(f"selftest: {len(RESULTS) - n_bad}/{len(RESULTS)} ok in {time.time() - t0:.0f} s")
    sys.exit(1 if n_bad else 0)


if __name__ == "__main__":
    main()
