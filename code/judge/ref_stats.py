"""C23 J1 reference statistics + noise floors per material category (lane refs).

  python assetgen/judge/ref_stats.py                 # every category in refs/index.json
  python assetgen/judge/ref_stats.py --category rock # one category
  python assetgen/judge/ref_stats.py --force         # recompute cached per-ref stats

For every reference scan in `refs/<category>/<id>/` (maps + meta.json, fetched by fetch_refs.py) this calls the
metrics lane's `assetgen.judge.metrics.material_stats(maps, tile_m, cls)` (blackboard Shared APIs), which also
returns a 3 x 3 grid of crops (>= 9 crops per scan: paper_dists.md req. 3). Then, with the metrics lane's own
distance functions, it measures:

- crop-vs-crop distances INSIDE one scan (36 pairs of 9 crops) -> per-ref median and D90 (P90);
- scan-vs-scan distances between two refs of the category (median over the 9 x 9 crop pairs) -> distribution;
- full-map roughness histogram Wasserstein-1 between scans (the C23 roughness check is "<= scan-vs-scan floor x 1.5").

Category noise floor (written in `noise_floor`): for each distance kind, `crop_d90` = median over refs of the
per-ref D90 (the floor the metrics lane's thresholds.py describes: "P90 of crop-vs-crop distances inside one
reference scan"), `crop_p50`, and `scan_p10/p50/p90` of scan-vs-scan distances. Scalars: P10 / P50 / P90 across refs
and `crop_std` = median over refs of the within-scan std of that scalar (thresholds.py "noise floor of a scalar").

Output: `refs/stats/<category>.json` {category, cls, metrics_version, refs: [{id, tile_m, tile_m_estimated, stats}],
scalars: {key: {p10, p50, p90, n, crop_std}}, noise_floor: {kind: {...}}, scan_pairs: [...]} and a per-ref cache in
`refs/_cache/stats/<category>/<id>.json` (skips recomputation unless --force or the metrics version changes).
"""
from __future__ import annotations

import argparse
import itertools
import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
REFS = ROOT / "assetgen" / "judge" / "refs"
STATS = REFS / "stats"
SCACHE = REFS / "_cache" / "stats"


def _metrics():
    try:
        from assetgen.judge import metrics as M  # noqa: PLC0415
    except Exception as e:  # noqa: BLE001
        raise SystemExit(f"[ref_stats] metrics lane not importable yet ({e}); poll swarm/journal/metrics.md") from e
    if not hasattr(M, "material_stats"):
        raise SystemExit("[ref_stats] assetgen.judge.metrics.material_stats missing: metrics lane not LIVE yet")
    return M


# refs category -> the metrics lane's class name (metrics/categories.py, thresholds.py class tables). material_stats
# gets this as `cls` so its class rules (bare_metal default metallic, class floors, luminance bands) apply.
METRICS_CLS = {"corrugated_metal": "bare_metal", "metal_plate": "bare_metal", "wood_planks": "wood",
               "wood_painted": "wood", "tiles": "ceramic_tiles", "rock": "stone", "gravel": "ground",
               "polished_stone": "other", "bone": "other",
               # j1-closeout categories
               "cliff_rock": "stone", "diamond_plate": "bare_metal", "wood_siding": "wood",
               "fabric_quilted": "fabric", "asphalt_wet": "asphalt", "mud_wet": "ground"}


# Categories whose references are PROXIES of a different physical thing (no scan of the real material exists):
# metrics.compare caps their distribution checks at WARN with this reason (a property of the reference data).
PROXY = {"glass": "no scanned glass exists (an opaque SVBRDF capture cannot record glass): the refs are grime / "
                  "fingerprint / smear OVERLAYS on a black or white field, so their contrast and relief describe a "
                  "decal, not a pane"}


def metrics_cls(cat: str) -> str:
    return METRICS_CLS.get(cat, cat)


def load_maps(d: Path, meta: dict) -> dict:
    """Maps as the Shared API wants them: albedo sRGB uint8 HxWx3, normal OpenGL uint8 HxWx3, others 2-D
    (uint8, or uint16 for 16-bit PNG height)."""
    out = {}
    for k, fn in meta["maps"].items():
        im = Image.open(d / fn)
        if k in ("albedo", "normal"):
            out[k] = np.asarray(im.convert("RGB"))
        elif im.mode in ("I;16", "I;16B", "I"):
            out[k] = np.asarray(im).astype(np.uint16)
        else:
            out[k] = np.asarray(im.convert("L"))
    return out


def ref_stats(M, cat: str, d: Path, meta: dict, force: bool) -> dict:
    cp = SCACHE / cat / f"{meta['id']}.json"
    ver = getattr(sys.modules.get("assetgen.judge.metrics.stats"), "VERSION", None) or getattr(M, "VERSION", None)
    if cp.exists() and not force:
        c = json.loads(cp.read_text(encoding="utf-8"))
        if c.get("_metrics_version") == ver and c.get("_tile_m") == meta["tile_m"]:
            return c["stats"]
    t0 = time.time()
    st = M.material_stats(load_maps(d, meta), float(meta["tile_m"]), metrics_cls(cat))
    cp.parent.mkdir(parents=True, exist_ok=True)
    cp.write_text(json.dumps({"_metrics_version": ver, "_tile_m": meta["tile_m"], "stats": st}), encoding="utf-8")
    print(f"[ref_stats] {cat}/{meta['id']}: {time.time() - t0:.1f} s", flush=True)
    return st


# ---------------------------------------------------------------------------------------------------------------
def _dist_fns(M):
    """Distance kinds -> (fn(crop_a, crop_b) -> float | None). Uses only the metrics lane's functions."""
    import importlib  # noqa: PLC0415
    B = importlib.import_module("assetgen.judge.metrics.bands")
    S = importlib.import_module("assetgen.judge.metrics.stats")
    D = M.dists if hasattr(M.dists, "texture_distance") else importlib.import_module("assetgen.judge.metrics.dists")
    W = M.swd if hasattr(M.swd, "distance") else importlib.import_module("assetgen.judge.metrics.swd")
    fns = {}
    for mp in ("albedo", "normal"):
        fns[f"dists.{mp}"] = (lambda a, b, mp=mp: D.texture_distance(a["dists"].get(mp), b["dists"].get(mp))
                              if a["dists"].get(mp) and b["dists"].get(mp) else None)
    for mp in ("albedo", "normal", "roughness"):
        fns[f"swd.{mp}"] = (lambda a, b, mp=mp: W.distance(a["swd"].get(mp), b["swd"].get(mp))
                            if a["swd"].get(mp) and b["swd"].get(mp) else None)
        fns[f"texstats.{mp}"] = (lambda a, b, mp=mp: B.texstat_distance(a["texstats"].get(mp), b["texstats"].get(mp))
                                 if a["texstats"].get(mp) and b["texstats"].get(mp) else None)
    fns["rough_hist_w1"] = (lambda a, b: S.hist_w1(a["rough_hist"], b["rough_hist"])
                            if a.get("rough_hist") and b.get("rough_hist") else None)
    return fns


def _q(v, q):
    v = [x for x in v if x is not None and np.isfinite(x)]
    return float(np.percentile(v, q)) if v else None


def _summ(v):
    v = [x for x in v if x is not None and np.isfinite(x)]
    if not v:
        return None
    return {"n": len(v), "p10": _q(v, 10), "p50": _q(v, 50), "p90": _q(v, 90)}


def category_stats(cat: str, force: bool = False) -> dict:
    M = _metrics()
    metas = []
    for mp in sorted((REFS / cat).glob("*/meta.json")):
        metas.append((mp.parent, json.loads(mp.read_text(encoding="utf-8"))))
    if not metas:
        raise SystemExit(f"[ref_stats] no references in refs/{cat}/")
    refs = [(m, ref_stats(M, cat, d, m, force)) for d, m in metas]
    fns = _dist_fns(M)

    # within-scan crop-vs-crop
    per_ref = {}
    for m, st in refs:
        cr = st.get("crops") or []
        e = {}
        for k, fn in fns.items():
            v = [fn(a, b) for a, b in itertools.combinations(cr, 2)]
            v = [x for x in v if x is not None]
            if v:
                e[k] = {"p50": _q(v, 50), "d90": _q(v, 90), "n": len(v)}
        per_ref[m["id"]] = e
    # scan-vs-scan: median over 9 x 9 crop pairs; plus full-map roughness W1
    pairs, scan = [], {k: [] for k in fns}
    import importlib  # noqa: PLC0415
    S = importlib.import_module("assetgen.judge.metrics.stats")
    scan["rough_hist_w1_full"] = []
    for (ma, sa), (mb, sb) in itertools.combinations(refs, 2):
        rec = {"a": ma["id"], "b": mb["id"]}
        for k, fn in fns.items():
            v = [fn(a, b) for a in sa.get("crops") or [] for b in sb.get("crops") or []]
            v = [x for x in v if x is not None]
            if v:
                rec[k] = float(np.median(v))
                scan[k].append(rec[k])
        ra, rb = (sa.get("roughness") or {}).get("hist"), (sb.get("roughness") or {}).get("hist")
        if ra and rb:
            rec["rough_hist_w1_full"] = S.hist_w1(ra, rb)
            scan["rough_hist_w1_full"].append(rec["rough_hist_w1_full"])
        pairs.append(rec)
    floor = {}
    for k in list(fns) + ["rough_hist_w1_full"]:
        d90 = [e[k]["d90"] for e in per_ref.values() if k in e]
        p50 = [e[k]["p50"] for e in per_ref.values() if k in e]
        s = _summ(scan.get(k, []))
        floor[k] = {"crop_d90": _q(d90, 50), "crop_p50": _q(p50, 50), "n_refs": len(d90),
                    "scan_p10": s and s["p10"], "scan_p50": s and s["p50"], "scan_p90": s and s["p90"],
                    "n_scan_pairs": s["n"] if s else 0}
    # scalars across refs + within-scan crop std
    keys = sorted({k for _, st in refs for k in (st.get("scalars") or {})})
    scal = {}
    for k in keys:
        v = [st["scalars"].get(k) for _, st in refs]
        s = _summ(v) or {"n": 0}
        cs = []
        for _, st in refs:
            cv = [c["scalars"].get(k) for c in st.get("crops") or [] if c.get("scalars", {}).get(k) is not None]
            if len(cv) >= 3:
                cs.append(float(np.std(cv)))
        s["crop_std"] = _q(cs, 50)
        scal[k] = s
    cls = metas[0][1]["cls"]
    mfloor = None
    if hasattr(M, "noise_floors"):
        try:
            mfloor = M.noise_floors([dict(st, id=m["id"]) for m, st in refs])
        except Exception as e:  # noqa: BLE001
            mfloor = {"error": str(e)[:300]}
    # layout agreed with lane metrics (journal 10:5x): refs = WHOLE material_stats dicts (incl. crops) + "id"
    out = {"category": cat, "cls": cls, "metrics_category": metrics_cls(cat),
           "metrics_version": refs[0][1].get("version"), "made": time.strftime("%Y-%m-%d %H:%M"), "n_refs": len(refs),
           "refs": [dict(st, id=m["id"], source=m["source"], ref_tile_m=m["tile_m"],
                         tile_m_estimated=m["tile_m_estimated"], within_scan=per_ref[m["id"]])
                    for m, st in refs],
           "noise_floor_metrics": mfloor,
           "scalars": scal, "noise_floor": floor, "scan_pairs": pairs}
    if cat in PROXY:
        out["proxy"] = PROXY[cat]
    STATS.mkdir(parents=True, exist_ok=True)
    (STATS / f"{cat}.json").write_text(json.dumps(out, indent=None, separators=(",", ":"), default=_jd),
                                       encoding="utf-8")
    nf = floor.get("dists.albedo", {})
    print(f"[ref_stats] {cat}: {len(refs)} refs -> refs/stats/{cat}.json  dists.albedo crop_d90={nf.get('crop_d90')} "
          f"scan_p50={nf.get('scan_p50')}")
    return out


def _jd(o):
    if isinstance(o, np.generic):
        return o.item()
    raise TypeError(type(o))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--category")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--edge-wear", action="store_true", help="only the edge-wear reference (refs/stats/wear.json)")
    a = ap.parse_args(argv)
    if a.edge_wear:
        edge_wear()
        return 0
    if a.category:
        cats = [a.category]
    else:
        idx = json.loads((REFS / "index.json").read_text(encoding="utf-8"))
        cats = sorted(idx["categories"])
    for c in cats:
        category_stats(c, a.force)
    return 0




# ---------------------------------------------------------------------------------------------------------------
# Edge-wear reference (C23 J1 "edge wear width (mm) and coverage ... vs widths measured on worn reference scans").
# Flat CC0 scans have no object edges, so the only professional source of EDGE wear is a worn model: the Poly Haven
# fire_hydrant (aged) in assetgen/reference/hydrant/raw/. We measure, in millimetres via the mesh's texel size:
#  - worn-patch width: 2 x distance-transform value on the medial axis of each worn patch (paint gone: low
#    saturation / grey-white primer or bare metal, or rust) inside red-paint UV islands;
#  - coverage profile vs distance from the UV-island border. On this model the island borders are mostly the
#    rims of turned parts (caps, flanges), i.e. real convex edges, so "distance from border" ~ distance from edge.
#    It is an approximation (some borders are seams on flat faces) and is recorded as such.
# Flat painted / rusted scans add a chip-size distribution (exposed metal mask = metallic >= 0.5).
WEAR_OUT = STATS / "wear.json"      # name / keys asked by lane metrics: {"refs": [...], "edge_mm": [...]}


def _gltf_arrays(gpath: Path):
    import base64  # noqa: F401, PLC0415 - external .bin only on Poly Haven
    g = json.loads(gpath.read_text(encoding="utf-8"))
    bins = [(gpath.parent / b["uri"]).read_bytes() for b in g["buffers"]]
    ctype = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}
    ncomp = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}

    def acc(i):
        a = g["accessors"][i]
        bv = g["bufferViews"][a["bufferView"]]
        dt = np.dtype(ctype[a["componentType"]])
        nc = ncomp[a["type"]]
        off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        stride = bv.get("byteStride") or dt.itemsize * nc
        raw = np.frombuffer(bins[bv["buffer"]], np.uint8, count=stride * (a["count"] - 1) + dt.itemsize * nc,
                            offset=off)
        out = np.lib.stride_tricks.as_strided(raw, (a["count"], dt.itemsize * nc), (stride, 1))
        return np.ascontiguousarray(out).view(dt).reshape(a["count"], nc)
    return g, acc


def _world_mats(g):
    """node index -> 4x4 world matrix (TRS or matrix)."""
    def local(n):
        if "matrix" in n:
            return np.array(n["matrix"], np.float64).reshape(4, 4).T
        t = np.array(n.get("translation", [0, 0, 0]), np.float64)
        q = np.array(n.get("rotation", [0, 0, 0, 1]), np.float64)
        s = np.array(n.get("scale", [1, 1, 1]), np.float64)
        x, y, z, w = q
        R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                      [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                      [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
        M = np.eye(4)
        M[:3, :3] = R * s
        M[:3, 3] = t
        return M
    out = {}

    def walk(i, P):
        W = P @ local(g["nodes"][i])
        out[i] = W
        for c in g["nodes"][i].get("children", []):
            walk(c, W)
    for sc in g.get("scenes", []):
        for r in sc["nodes"]:
            walk(r, np.eye(4))
    return out


def hydrant_edge_wear(gpath: Path, material: str = "fire_hydrant_aged", px: int = 2048) -> dict:
    from PIL import ImageDraw  # noqa: PLC0415
    from scipy import ndimage as ndi  # noqa: PLC0415
    g, acc = _gltf_arrays(gpath)
    mi = [k for k, m in enumerate(g["materials"]) if m.get("name") == material][0]
    tex_i = g["materials"][mi]["pbrMetallicRoughness"]["baseColorTexture"]["index"]
    diff_uri = g["images"][g["textures"][tex_i]["source"]]["uri"]
    W = _world_mats(g)
    island = Image.new("L", (px, px), 0)
    dr = ImageDraw.Draw(island)
    a3, auv = [], []
    for ni, n in enumerate(g["nodes"]):
        if "mesh" not in n or ni not in W:
            continue
        for pr in g["meshes"][n["mesh"]]["primitives"]:
            if pr.get("material") != mi or "TEXCOORD_0" not in pr["attributes"]:
                continue
            P = acc(pr["attributes"]["POSITION"]).astype(np.float64)
            P = (W[ni] @ np.c_[P, np.ones(len(P))].T).T[:, :3]
            T = acc(pr["attributes"]["TEXCOORD_0"]).astype(np.float64)
            I = acc(pr["indices"]).reshape(-1, 3) if "indices" in pr else np.arange(len(P)).reshape(-1, 3)
            p0, p1, p2 = P[I[:, 0]], P[I[:, 1]], P[I[:, 2]]
            t0, t1, t2 = T[I[:, 0]], T[I[:, 1]], T[I[:, 2]]
            a3.append(0.5 * np.linalg.norm(np.cross(p1 - p0, p2 - p0), axis=1))
            e1, e2 = t1 - t0, t2 - t0
            auv.append(0.5 * np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]))
            for tri in T[I] * px:
                dr.polygon([tuple(v) for v in tri], fill=255)
    a3, auv = np.concatenate(a3), np.concatenate(auv)
    ok = auv > 1e-12
    # texel size: area-weighted median of sqrt(world area / uv area) over triangles (metres per UV unit)
    m_per_uv = np.sqrt(a3[ok] / auv[ok])
    w = a3[ok] / a3[ok].sum()
    o = np.argsort(m_per_uv)
    m_uv = float(m_per_uv[o][np.searchsorted(np.cumsum(w[o]), 0.5)])
    mm_px = m_uv * 1000 / px
    isl = ndi.binary_erosion(np.asarray(island) > 127, iterations=1)
    im = Image.open(gpath.parent / diff_uri).convert("RGB").resize((px, px), Image.LANCZOS)
    hsv = np.asarray(im.convert("HSV"), np.float32) / 255
    rgb = np.asarray(im, np.float32) / 255
    hue, sat, val = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    red = ((hue < 0.06) | (hue > 0.94)) & (sat > 0.45) & (val > 0.35)
    # painted islands = islands where red paint dominates (cast-iron / brass parts are excluded)
    lab, nl = ndi.label(isl)
    frac = np.asarray(ndi.mean(red, lab, index=np.arange(1, nl + 1)))
    painted = np.isin(lab, 1 + np.flatnonzero(frac > 0.35))
    worn = painted & ~red & ((sat < 0.35) | (rgb.max(-1) - rgb.min(-1) < 0.12))
    worn = ndi.binary_opening(worn, iterations=1)
    dt = ndi.distance_transform_edt(worn)
    ridge = worn & (dt >= ndi.maximum_filter(dt, size=3) - 1e-6) & (dt > 0)   # medial ridge of each patch
    widths = list(2 * dt[ridge] * mm_px)
    db = ndi.distance_transform_edt(painted) * mm_px      # distance from the painted-island border
    bins = [0, 2, 4, 6, 8, 10, 15, 20, 30, 40, 60, 100]
    prof = []
    for lo, hi in zip(bins[:-1], bins[1:]):
        sel = painted & (db >= lo) & (db < hi)
        prof.append({"mm": [lo, hi], "coverage": float(worn[sel].mean()) if sel.any() else None,
                     "texels": int(sel.sum())})
    deep = painted & (db >= 40)
    interior = float(worn[deep].mean()) if deep.any() else None
    half = None
    if interior is not None and prof[0]["coverage"] is not None:
        target = interior + 0.5 * (prof[0]["coverage"] - interior)
        for e in prof:
            if e["coverage"] is not None and e["coverage"] <= target:
                half = e["mm"][0]
                break
    return {"source": "polyhaven fire_hydrant (aged), CC0, assetgen/reference/hydrant/raw/",
            "texture_px": px, "mm_per_texel": mm_px, "metres_per_uv": m_uv,
            "painted_coverage_worn": float(worn[painted].mean()),
            "worn_patch_width_mm": {"p10": _q(widths, 10), "p50": _q(widths, 50), "p90": _q(widths, 90),
                                    "n_ridge_texels": len(widths)},
            "coverage_vs_border_mm": prof, "interior_coverage_ge40mm": interior, "band_half_width_mm": half,
            "method": "worn = paint gone (low saturation or grey) inside UV islands that are >35 % red paint; widths "
                      "= 2 x EDT on the patch medial ridge; coverage profile vs distance from the island border "
                      "(UV borders ~ rims of turned parts on this model: approximation, not a true convexity map)"}


def scan_chip_widths(cat: str) -> list:
    """Exposed-metal chip widths (mm) on flat scans with a metallic map (mask = metallic >= 0.5)."""
    from scipy import ndimage as ndi  # noqa: PLC0415
    out = []
    for mp in sorted((REFS / cat).glob("*/meta.json")):
        m = json.loads(mp.read_text(encoding="utf-8"))
        if "metallic" not in m["maps"]:
            continue
        met = np.asarray(Image.open(mp.parent / m["maps"]["metallic"]).convert("L"), np.float32) / 255
        chip = met >= 0.5
        if chip.mean() < 0.002 or chip.mean() > 0.6:
            out.append({"id": m["id"], "chip_coverage": float(chip.mean()), "skipped": "chip coverage outside 0.2-60 %"})
            continue
        mm_px = m["tile_m"] * 1000 / met.shape[1]
        dt = ndi.distance_transform_edt(chip)
        ridge = chip & (dt >= ndi.maximum_filter(dt, size=3) - 1e-6) & (dt > 0)
        w = list(2 * dt[ridge] * mm_px)
        out.append({"id": m["id"], "source": m["source"], "tile_m": m["tile_m"],
                    "tile_m_estimated": m["tile_m_estimated"], "mm_per_texel": mm_px,
                    "chip_coverage": float(chip.mean()),
                    "chip_width_mm": {"p10": _q(w, 10), "p50": _q(w, 50), "p90": _q(w, 90)}})
    return out


def edge_wear() -> dict:
    g = ROOT / "assetgen" / "reference" / "hydrant" / "raw" / "fire_hydrant" / "fire_hydrant_4k.gltf"
    res = {"_doc": "C23 J1 edge-wear reference (lane refs). See ref_stats.py section 'Edge-wear reference'.",
           "hydrant": hydrant_edge_wear(g) if g.exists() else "missing: python assetgen/judge/fetch_refs.py models",
           "scan_chips": {c: scan_chip_widths(c) for c in ("painted_metal", "rusted_metal")}}
    h = res["hydrant"]
    refs = []
    if isinstance(h, dict):
        refs.append({"id": "fire_hydrant_aged", "kind": "model", "band_half_width_mm": h["band_half_width_mm"],
                     "patch_width_mm": h["worn_patch_width_mm"], "coverage": h["painted_coverage_worn"]})
    for c, rows in res["scan_chips"].items():
        for r in rows:
            if "chip_width_mm" in r:
                refs.append({"id": r["id"], "kind": f"flat scan ({c})", "patch_width_mm": r["chip_width_mm"],
                             "coverage": r["chip_coverage"], "tile_m_estimated": r["tile_m_estimated"]})
    res["refs"] = refs
    # edge_mm = measured edge-band widths. Only the hydrant model has edges: its coverage-vs-border half width.
    res["edge_mm"] = [h["band_half_width_mm"]] if isinstance(h, dict) and h["band_half_width_mm"] else []
    STATS.mkdir(parents=True, exist_ok=True)
    WEAR_OUT.write_text(json.dumps(res, indent=1, default=_jd), encoding="utf-8")
    h = res["hydrant"]
    if isinstance(h, dict):
        print(f"[ref_stats] edge wear: hydrant {h['mm_per_texel']:.2f} mm/texel, worn {h['painted_coverage_worn']:.3f}, "
              f"patch width p50 {h['worn_patch_width_mm']['p50']} mm, band half-width {h['band_half_width_mm']} mm")
    return res


if __name__ == "__main__":
    sys.exit(main())
