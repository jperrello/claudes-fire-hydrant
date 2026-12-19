"""J1 for one GLB (C23): `python -m assetgen.judge.measure <asset> [--no-crops] [--out DIR]`.

<asset> = "hydrant", "props/hydrant" or a .glb path. Steps:
1. read the GLB JSON + BIN: materials, positions (node transforms applied), UV0, UV1, vertex colours;
2. each `surf_<variant>` material -> library surface via godot/assets/gen/matlib/matlib.json (tile_m, mapping,
   tint / albedo_mul / rough_mul / metal_mul / normal_strength / detail params; shader defaults from
   godot/core/matlib/surface.gdshaderinc);
3. per-face world texel density from UV0 vs texture size (area-weighted P5 / P10 / P50 / P95 px/m; atlas materials in
   atlas px). Masked twins (C22) sample object-space triplanar (`OBJ_TRIPLANAR`), so their shader density is
   px / tile_m whatever the UVs: the checked value is the shader density when the asset has masks;
4. per surface and per dominant vertex-colour tint: the library maps with the shader's multipliers applied
   (albedo x vertex colour x tint x albedo_mul x close-range detail albedo; roughness x rough_mul, wet; metallic x
   metal_mul; normal xy x normal_strength) -> `material_stats`; the shared detail normal (0.6 m, 512 px, weight
   detail_strength x detail_normal_k) is added to the normal band energies (independent layers add in variance);
5. wear masks `<glb>_masks.png/.json`: convex-edge band width in mm (2 x area / outer perimeter, texel_mm from the
   json), coverage fractions of edge / cavity / occlusion / streak inside the UV2 islands;
6. compare with assetgen/judge/refs/stats/<category>.json when present, else status NO_REF.
Writes assetgen/out/judge/<asset>/measure.json + measure.md.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

from .metrics import thresholds as T
from .metrics.bands import band_energy, band_shape
from .metrics.categories import category
from .metrics.checks import compare, table_md, worst, _chk
from .metrics.core import decode_normal, encode_normal, lin_to_srgb, r5, srgb_to_lin
from .metrics.stats import material_stats

ROOT = Path(__file__).resolve().parents[2]
GEN = ROOT / "godot" / "assets" / "gen"
MATLIB = GEN / "matlib"
TEX = MATLIB / "tex"
REFSTATS = ROOT / "assetgen" / "judge" / "refs" / "stats"
OUT = ROOT / "assetgen" / "out" / "judge"

# shader defaults (godot/core/matlib/surface.gdshaderinc:24-43)
SHADER_DEFAULTS = {"tile_m": 4.0, "normal_strength": 1.0, "rough_mul": 1.0, "metal_mul": 1.0, "tint": "#FFFFFF",
                   "albedo_mul": 1.0, "detail_tile_m": 0.6, "detail_strength": 0.6, "detail_normal_k": 0.2,
                   "wet": 0.0, "dirt": 0.0, "wear": 0.0, "fade": 0.0, "macro_strength": 1.0,
                   "rough_mid": None, "rough_spread": 1.0}
ATLAS_MATS = ("kit_atlas", "kit_cutout")
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


# ------------------------------------------------------------------------------------------------ GLB
def find_glb(asset: str) -> Path:
    p = Path(asset)
    if p.suffix == ".glb" and p.exists():
        return p.resolve()
    if (GEN / f"{asset}.glb").exists():
        return GEN / f"{asset}.glb"
    hits = sorted(GEN.rglob(f"{Path(asset).name}.glb"))
    if not hits:
        sys.exit(f"measure: no GLB named {asset} under {GEN}")
    if len(hits) > 1:
        print(f"measure: {len(hits)} matches, using {hits[0].relative_to(GEN)}")
    return hits[0]


def read_glb(path: Path):
    b = path.read_bytes()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n])
    off = 20 + n
    binc = b[off + 8: off + 8 + struct.unpack("<I", b[off:off + 4])[0]] if off < len(b) else b""
    return j, binc


def accessor(j, binc, i):
    a = j["accessors"][i]
    bv = j["bufferViews"][a["bufferView"]]
    dt = np.dtype(CT[a["componentType"]])
    nc = NC[a["type"]]
    start = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    stride = bv.get("byteStride", 0) or dt.itemsize * nc
    raw = np.frombuffer(binc, np.uint8, count=stride * (a["count"] - 1) + dt.itemsize * nc, offset=start)
    arr = np.lib.stride_tricks.as_strided(raw, (a["count"], dt.itemsize * nc), (stride, 1)).copy()
    arr = arr.view(dt).reshape(a["count"], nc)
    if a.get("normalized") and dt != np.float32:
        arr = arr.astype(np.float32) / np.iinfo(dt).max
    return arr


def _node_matrix(nd):
    if "matrix" in nd:
        return np.array(nd["matrix"], np.float64).reshape(4, 4).T
    t = np.array(nd.get("translation", [0, 0, 0]), np.float64)
    q = np.array(nd.get("rotation", [0, 0, 0, 1]), np.float64)
    s = np.array(nd.get("scale", [1, 1, 1]), np.float64)
    x, y, z, w = q
    R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                  [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                  [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    M = np.eye(4)
    M[:3, :3] = R * s
    M[:3, 3] = t
    return M


def primitives(j, binc):
    """Yield (material_name, world_pos[tri,3,3], uv0[tri,3,2]|None, uv1|None, col[tri,3,4]|None)."""
    nodes = j.get("nodes", [])
    parent = {}
    for i, nd in enumerate(nodes):
        for c in nd.get("children", []):
            parent[c] = i

    def world(i):
        M = _node_matrix(nodes[i])
        while i in parent:
            i = parent[i]
            M = _node_matrix(nodes[i]) @ M
        return M

    for ni, nd in enumerate(nodes):
        if "mesh" not in nd:
            continue
        M = world(ni)
        for p in j["meshes"][nd["mesh"]]["primitives"]:
            if p.get("mode", 4) != 4 or "material" not in p:
                continue
            at = p["attributes"]
            pos = accessor(j, binc, at["POSITION"]).astype(np.float64)
            pos = pos @ M[:3, :3].T + M[:3, 3]
            idx = accessor(j, binc, p["indices"]).ravel() if "indices" in p else np.arange(len(pos))
            tri = idx.reshape(-1, 3)
            g = lambda k: accessor(j, binc, at[k]).astype(np.float64)[tri] if k in at else None  # noqa: E731
            name = j["materials"][p["material"]].get("name", f"mat{p['material']}")
            yield name, pos[tri], g("TEXCOORD_0"), g("TEXCOORD_1"), g("COLOR_0")


def tri_area3(t):
    return 0.5 * np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)


def tri_area2(t):
    a, b = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]
    return 0.5 * np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0])


def wpct(v, w, qs=(5, 10, 50, 95)):
    o = np.argsort(v)
    v, w = v[o], w[o]
    c = np.cumsum(w) / w.sum()
    return {f"p{q}": float(v[min(len(v) - 1, np.searchsorted(c, q / 100))]) for q in qs}


# ------------------------------------------------------------------------------------------------ library
def load_tex(name, mode="RGB"):
    p = TEX / name
    return np.asarray(Image.open(p).convert(mode)) if p.exists() else None


def hex_rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


def variant_params(man, variant):
    v = man["variants"].get(variant)
    if v is None:
        return None
    surf = v.get("surface", variant)
    p = dict(SHADER_DEFAULTS)
    p["tile_m"] = man["surfaces"].get(surf, {}).get("tile_m", SHADER_DEFAULTS["tile_m"])
    p.update({k: val for k, val in v.items() if k != "surface"})
    p["surface"] = surf
    p["mapping"] = man["surfaces"].get(surf, {}).get("mapping")
    return p


def effective_maps(p, vcol_srgb):
    """Library maps of a surface with the shader's per-material multipliers + one vertex-colour tint applied."""
    s = p["surface"]
    alb, nrm, orm = load_tex(f"{s}_albedo.jpg"), load_tex(f"{s}_normal.jpg"), load_tex(f"{s}_orm.jpg")
    if alb is None:
        return None, {}
    lin = srgb_to_lin(alb.astype(np.float32) / 255)
    # close-range detail albedo (surface.gdshaderinc ml_project: alb *= mix(1, detail * 2, detail_k)), nearest sample
    det = load_tex("detail_albedo.png")
    if det is not None and p["detail_strength"] > 0:
        H, W = lin.shape[:2]
        ppm = W / p["tile_m"]
        dpx = det.shape[1] / p["detail_tile_m"]
        ys = (np.arange(H) / ppm * dpx).astype(int) % det.shape[0]
        xs = (np.arange(W) / ppm * dpx).astype(int) % det.shape[1]
        d = det[ys][:, xs].astype(np.float32) / 255     # sampled without source_color: linear
        lin = lin * (1 - p["detail_strength"] + d[..., :3] * 2 * p["detail_strength"])
    tint = srgb_to_lin(hex_rgb(p["tint"])) * srgb_to_lin(np.asarray(vcol_srgb[:3], np.float32))
    lin = lin * tint * p["albedo_mul"]
    if p["fade"]:
        g = lin @ np.array([0.299, 0.587, 0.114], np.float32)
        lin = lin + (g[..., None] * 1.25 + 0.04 - lin) * p["fade"] * 0.6
    if p["wet"]:
        lin = lin * (1 - 0.45 * p["wet"])
    maps = {"albedo": np.clip(np.round(lin_to_srgb(np.clip(lin, 0, 1)) * 255), 0, 255).astype(np.uint8)}
    if orm is not None:
        g = orm[..., 1] / 255
        mid = p["rough_mid"] if p.get("rough_mid") is not None else float(g.mean())
        rough = (mid + (g - mid) * p["rough_spread"]) * p["rough_mul"]   # shader: mix(rough_mid, g, rough_spread)
        rough = rough + (0.08 - rough) * p["wet"] * 0.9
        maps["roughness"] = np.clip(rough, 0.04, 1.0).astype(np.float32)
        maps["metallic"] = np.clip(orm[..., 2] / 255 * p["metal_mul"], 0, 1).astype(np.float32)
        maps["ao"] = orm[..., 0]
    if nrm is not None:
        sx, sy, _, _ = decode_normal(nrm, p["normal_strength"])
        maps["normal"] = encode_normal(sx, sy)
    notes = ["macro (40 m) and dirt patches not modelled; detail albedo nearest-sampled"]
    return maps, {"notes": notes}


_DETAIL = {}


def detail_bands(p):
    """Band energies of the shared detail normal (tex/detail_normal.png over detail_tile_m), x its shader weight^2."""
    key = p["detail_tile_m"]
    if key not in _DETAIL:
        dn = load_tex("detail_normal.png")
        if dn is None:
            _DETAIL[key] = None
        else:
            sx, sy, _, _ = decode_normal(dn)
            _DETAIL[key] = band_energy([sx, sy], dn.shape[1] / p["detail_tile_m"], periodic=True)
    be = _DETAIL[key]
    if be is None:
        return None, 0.0
    w = p["detail_strength"] * p["detail_normal_k"] * p["normal_strength"]
    return {c: (v * w * w if v is not None else None) for c, v in be["bands"].items()}, w


# ------------------------------------------------------------------------------------------------ masks
def raster_cover(uv_tris, H, W):
    cov = np.zeros((H, W), bool)
    P = uv_tris * np.array([W, H])
    for t in P:
        x0, y0 = np.floor(t.min(0)).astype(int)
        x1, y1 = np.ceil(t.max(0)).astype(int)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W - 1), min(y1, H - 1)
        if x1 < x0 or y1 < y0:
            continue
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        (ax, ay), (bx, by), (cx, cy) = t
        d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(d) < 1e-12:
            continue
        l1 = ((by - cy) * (xs - cx) + (cx - bx) * (ys - cy)) / d
        l2 = ((cy - ay) * (xs - cx) + (ax - cx) * (ys - cy)) / d
        inside = (l1 >= -1e-3) & (l2 >= -1e-3) & (1 - l1 - l2 >= -1e-3)
        cov[y0:y1 + 1, x0:x1 + 1] |= inside
    return cov


def band_width_px(region, cov):
    """2 x area / outer perimeter of a band region (perimeter pixels whose outside neighbour is still on the island:
    band sides cut by a UV seam are not counted)."""
    A = int(region.sum())
    if A == 0:
        return None
    per = np.zeros_like(region)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nb = np.roll(region, (dy, dx), (0, 1))
        nc = np.roll(cov, (dy, dx), (0, 1))
        per |= region & ~nb & nc
    P = int(per.sum())
    return 2.0 * A / P if P else None


def measure_masks(glb: Path, uv1_tris):
    png, js = glb.with_name(glb.stem + "_masks.png"), glb.with_name(glb.stem + "_masks.json")
    if not png.exists():
        return None
    meta = json.loads(js.read_text()) if js.exists() else {}
    m = np.asarray(Image.open(png).convert("RGBA")).astype(np.float32) / 255
    H, W = m.shape[:2]
    cov = raster_cover(uv1_tris, H, W) if uv1_tris is not None and len(uv1_tris) else np.any(m > 0, -1)
    bake = meta.get("bake", {})
    tmm = bake.get("texel_mm")
    edge, cav, ao, streak = m[..., 1], m[..., 2], m[..., 0], m[..., 3]
    n = max(1, int(cov.sum()))
    out = {"png": png.relative_to(ROOT).as_posix(), "px": [H, W], "texel_mm": tmm, "uv2_coverage": round(n / (H * W), 4),
           "json_coverage": bake.get("coverage"), "edge_width_m_param": bake.get("edge_width_m"),
           "coverage": {"edge_core": float(((edge > T.WEAR_EDGE_THRESH) & cov).sum() / n),
                        "edge_any": float(((edge > T.WEAR_EDGE_EXTENT) & cov).sum() / n),
                        "cavity": float(((cav > 0.5) & cov).sum() / n),
                        "occluded_ao_lt_0.5": float(((ao < 0.5) & cov).sum() / n),
                        "streak": float(((streak > 0.5) & cov).sum() / n)}}
    for nm, th in (("edge_core", T.WEAR_EDGE_THRESH), ("edge_any", T.WEAR_EDGE_EXTENT)):
        w = band_width_px((edge > th) & cov, cov)
        out[f"{nm}_width_px"] = w
        out[f"{nm}_width_mm"] = (w * tmm) if (w is not None and tmm) else None
    out["edge_core_texels_across"] = out["edge_core_width_px"]
    return out


# ------------------------------------------------------------------------------------------------ main
def ref_category(variant, surface):
    """(refs stats category, metrics cls) from lane refs' assetgen/judge/refs/categories.json, else our mapping."""
    p = ROOT / "assetgen" / "judge" / "refs" / "categories.json"
    if p.exists():
        try:
            d = json.loads(p.read_text())
            e = d.get("variants", {}).get(variant) or d.get("surfaces", {}).get(surface)
            if e and e.get("category"):
                return e["category"], e.get("metrics_category") or category(surface)
        except Exception:  # noqa: BLE001
            pass
    return category(surface), category(surface)


def load_refs(cat):
    p = REFSTATS / f"{cat}.json"
    if not p.exists():
        return None, None
    d = json.loads(p.read_text())
    return d, p.relative_to(ROOT).as_posix()


def tint_groups(col, area, k=3, min_frac=0.05, tol=0.08):
    """Dominant vertex-colour tints of a material: faces greedily merged (largest area first) when every sRGB channel
    is within `tol` of a group's colour; groups >= min_frac of the area, at most k."""
    if col is None:
        return [(np.ones(4, np.float32), 1.0)]
    c = col.mean(1)[:, :3]
    q = np.round(c * 64) / 64
    keys, inv = np.unique(q, axis=0, return_inverse=True)
    inv = inv.ravel()
    ka = np.bincount(inv, weights=area, minlength=len(keys))
    groups = []   # [colour_sum_weighted, area]
    for g in np.argsort(-ka):
        for G in groups:
            if np.max(np.abs(G[0] / G[1] - keys[g])) <= tol:
                G[0] += keys[g] * ka[g]; G[1] += ka[g]
                break
        else:
            groups.append([keys[g] * ka[g], ka[g]])
    tot = area.sum()
    out = [(G[0] / G[1], G[1] / tot) for G in groups]
    out.sort(key=lambda x: -x[1])
    return [g for g in out if g[1] >= min_frac][:k] or out[:1]


def to_hex(c):
    return "#" + "".join(f"{int(round(float(x) * 255)):02X}" for x in c[:3])


def run(asset: str, crops: bool = True, out_dir: Path | None = None) -> dict:
    t0 = time.time()
    glb = find_glb(asset)
    rel = glb.relative_to(GEN).with_suffix("")
    name = rel.name
    j, binc = read_glb(glb)
    man = json.loads((MATLIB / "matlib.json").read_text())
    masked = glb.with_name(glb.stem + "_masks.png").exists()
    by_mat = {}
    uv1_all = []
    for mname, pos, uv0, uv1, col in primitives(j, binc):
        d = by_mat.setdefault(mname, {"pos": [], "uv0": [], "col": []})
        d["pos"].append(pos); d["uv0"].append(uv0); d["col"].append(col)
        if uv1 is not None:
            uv1_all.append(uv1)
    res = {"asset": str(rel).replace("\\", "/"), "glb": str(glb.relative_to(ROOT)).replace("\\", "/"),
           "glb_sha256": hashlib.sha256(glb.read_bytes()).hexdigest(), "metrics_version": "j1-1",
           "masked": masked, "materials": [], "checks_flat": {}}
    from .metrics import dists_iqa as Dm
    res["dists_backend"] = Dm.backend() + (f" ({Dm.backend_why()})" if Dm.backend() != "vgg16" else "")
    for mname, d in by_mat.items():
        pos = np.concatenate(d["pos"])
        area = tri_area3(pos)
        uv0 = np.concatenate(d["uv0"]) if all(u is not None for u in d["uv0"]) else None
        col = np.concatenate(d["col"]) if all(c is not None for c in d["col"]) else None
        ent = {"material": mname, "tris": int(len(pos)), "area_m2": round(float(area.sum()), 4)}
        good = area > 1e-10
        if mname in ATLAS_MATS:
            px = 4096
            if uv0 is not None:
                dens = np.sqrt(tri_area2(uv0[good]) * px * px / area[good])
                ent["density"] = {"uv_px_per_m": wpct(dens, area[good]), "value": wpct(dens, area[good])["p10"],
                                  "basis": "atlas px over UV0 (regions / lettering)"}
                v = ent["density"]["value"]
                ent["checks"] = {"density.atlas": _chk(round(v, 1), "FAIL" if v < T.DENSITY_FLOOR else (
                    "WARN" if v < T.DENSITY_HERO else "PASS"), f"atlas regions P10 {v:.0f} px/m (C23 floor 512, "
                    f"hero 1024; lettering wants >= 2000 for hero close-ups, materials skill)")}
            res["materials"].append(ent)
            continue
        if not mname.startswith("surf_"):
            ent["note"] = "not a library surface (FX / named material): not measured"
            res["materials"].append(ent)
            continue
        variant = mname[5:]
        for suf in ("_world", "_tri"):
            if variant.endswith(suf) and variant[:-len(suf)] in man["variants"]:
                variant = variant[:-len(suf)]
        p = variant_params(man, variant)
        if p is None:
            ent["note"] = f"variant {variant} not in matlib.json"
            res["materials"].append(ent)
            continue
        ref_cat, cat = ref_category(variant, p["surface"])
        alb = load_tex(f"{p['surface']}_albedo.jpg")
        px = alb.shape[1] if alb is not None else T.JUDGE_PX_PER_M
        shader_ppm = px / p["tile_m"]
        ent.update({"variant": variant, "surface": p["surface"], "category": cat, "ref_category": ref_cat,
                    "mapping": p["mapping"],
                    "tile_m": p["tile_m"], "texture_px": px,
                    "params": {k: p[k] for k in ("tint", "albedo_mul", "rough_mul", "metal_mul", "normal_strength",
                                                 "rough_mid", "rough_spread", "detail_strength", "detail_normal_k", "wet", "dirt", "wear", "fade")}})
        dens = {"shader_px_per_m": shader_ppm}
        if uv0 is not None:
            # UV0 is in metres (bl._box_uv); the shader samples uv / tile_m
            dd = np.sqrt(tri_area2(uv0[good]) / area[good]) * px / p["tile_m"]
            dens["uv_px_per_m"] = wpct(dd, area[good])
        if masked:
            dens["basis"] = "masked twin: object-space triplanar (OBJ_TRIPLANAR) -> px / tile_m"
            dens["value"] = shader_ppm
        else:
            dens["basis"] = "mesh UV0 (metres) / tile_m, area-weighted P10"
            dens["value"] = dens.get("uv_px_per_m", {}).get("p10", shader_ppm)
        ent["density"] = dens
        refs, refpath = load_refs(ref_cat) if ref_cat else (None, None)
        ent["ref_stats"] = refpath
        ent["tints"] = []
        for c, frac in tint_groups(col, area):
            maps, info = effective_maps(p, c)
            if maps is None:
                continue
            st = material_stats(maps, p["tile_m"], cat, crops=crops)
            st["density"]["albedo_px_per_m"] = dens["value"]
            st["density"]["normal_px_per_m"] = dens["value"]
            # + shared detail normal (independent layer: band variances add)
            db, w = detail_bands(p)
            if db and st.get("normal"):
                base = dict(st["normal"]["bands"])
                comb = {k: (base.get(k) or 0.0) + (db.get(k) or 0.0) if (base.get(k) is not None or db.get(k))
                        else None for k in base}
                st["normal"]["bands_base"] = base
                st["normal"]["bands_detail"] = db
                st["normal"]["detail_weight"] = w
                st["normal"]["bands"] = comb
                st["normal"]["total"] = float(sum(v for v in comb.values() if v))
                st["normal"]["nyquist"] = max(st["normal"]["nyquist"], 512 / p["detail_tile_m"] / 2)
                st["normal"]["shape"] = band_shape(comb, nyquist=st["normal"]["nyquist"])
                for k, v in comb.items():
                    if v is not None:
                        st["scalars"][f"normal.band_{k}"] = v
                st["scalars"]["normal.total"] = st["normal"]["total"]
            checks = compare(st, refs)
            if db and st.get("normal"):
                nyq_b = st["normal"]["bands_base"] and (px / p["tile_m"]) / 2
                share = {k: db[k] / st["normal"]["bands"][k] for k in db
                         if db.get(k) and st["normal"]["bands"].get(k) and float(k) <= nyq_b}
                if share:
                    kmax = max(share, key=share.get)
                    v = share[kmax]
                    checks["normal.detail_share"] = _chk(
                        round(v, 3), "WARN" if v > 0.5 else "PASS",
                        f"shared detail normal (0.6 m 'stucco', weight {w:.3f}) is {100 * v:.0f}% of the slope variance "
                        f"in band {kmax} c/m (inside the scan's own resolution): a generic layer should not dominate the "
                        f"scan's relief (code_matlib.md section 3; OURS)")
            lean = {k: v for k, v in st.items() if k != "crops"}
            ent["tints"].append({"vertex_colour": to_hex(c), "area_frac": round(float(frac), 4), "notes": info.get("notes"),
                                 "stats": r5(lean), "checks": checks, "status": worst(checks)})
            for k, v in checks.items():
                res["checks_flat"][f"{mname}[{to_hex(c)}].{k}"] = v["status"]
        res["materials"].append(ent)
    res["masks"] = measure_masks(glb, np.concatenate(uv1_all) if uv1_all else None)
    if res["masks"]:
        mk = res["masks"]
        wear, _ = load_refs("wear")
        ref = None
        if wear:
            ref = wear.get(name) if isinstance(wear.get(name), dict) else None
            if ref is None and wear.get("edge_mm"):
                e = np.asarray(wear["edge_mm"], float)
                ref = {"worn_patch_width_mm": {"p10": float(np.percentile(e, 10)), "p90": float(np.percentile(e, 90))}}
        v = mk.get("edge_core_width_mm")
        if ref and ref.get("worn_patch_width_mm") and v is not None:
            w = ref["worn_patch_width_mm"]
            ok = w["p10"] <= v <= w["p90"]
            c_w = _chk(round(v, 2), "PASS" if ok else "WARN",
                       f"mask convex-edge core band {v:.1f} mm vs worn-patch widths on the worn reference "
                       f"{w['p10']:.1f}-{w['p90']:.1f} mm (different quantities: band = where chips may go; WARN only)",
                       round(w["p10"], 3), round(w["p90"], 3))
        else:
            c_w = _chk(v, "NO_REF", "convex-edge core band width vs worn reference scans: no reference (lane refs)")
        mk["checks"] = {"wear.edge_width_mm": c_w,
                        "wear.edge_resolved": _chk(mk.get("edge_core_width_px"),
                                                   "WARN" if (mk.get("edge_core_width_px") or 0) < 3 else "PASS",
                                                   "core edge band >= 3 mask texels across (else under-resolved, "
                                                   "code_matlib.md section 4; OURS)")}
        if ref and ref.get("painted_coverage_worn") is not None:
            rc, oc = ref["painted_coverage_worn"], mk["coverage"]["edge_core"]
            mk["checks"]["wear.edge_coverage"] = _chk(round(oc, 4), "PASS" if 0.5 * rc <= oc <= 2 * rc else "WARN",
                                                      f"edge-core coverage {100 * oc:.1f}% of UV2 vs worn coverage "
                                                      f"{100 * rc:.1f}% on the reference (within x2; WARN only, OURS)",
                                                      round(0.5 * rc, 4), round(2 * rc, 4))
    st_all = [t["status"] for m in res["materials"] for t in m.get("tints", [])]
    st_all += [c["status"] for m in res["materials"] for c in (m.get("checks") or {}).values()]
    cnt = {}
    for m in res["materials"]:
        for t in m.get("tints", []):
            for c in t["checks"].values():
                cnt[c["status"]] = cnt.get(c["status"], 0) + 1
        for c in (m.get("checks") or {}).values():
            cnt[c["status"]] = cnt.get(c["status"], 0) + 1
    res["summary"] = {"status": max(st_all, key=lambda s: T.STATUS_ORDER.get(s, 0)) if st_all else "NO_REF",
                      "counts": cnt, "seconds": round(time.time() - t0, 1)}
    od = out_dir or (OUT / name)
    od.mkdir(parents=True, exist_ok=True)
    (od / "measure.json").write_text(json.dumps(r5(res), indent=1))
    (od / "measure.md").write_text(to_md(res))
    res["out"] = str(od)
    return res


def to_md(res) -> str:
    L = [f"# J1 measure: {res['asset']}", "", f"GLB `{res['glb']}` sha256 `{res['glb_sha256'][:16]}`, metrics "
         f"{res['metrics_version']}, DISTS backend {res['dists_backend']}, masked: {res['masked']}.",
         f"Overall: **{res['summary']['status']}** {res['summary']['counts']} ({res['summary']['seconds']} s)", ""]
    L += ["## Materials", "", "| material | surface (category) | tile m | tris | area m2 | px/m checked | UV P10 / P50 |",
          "|---|---|---|---|---|---|---|"]
    for m in res["materials"]:
        dn = m.get("density") or {}
        uv = dn.get("uv_px_per_m") or {}
        L.append(f"| {m['material']} | {m.get('surface', '-')} ({m.get('category', '-')}) | {m.get('tile_m', '-')} | "
                 f"{m['tris']} | {m['area_m2']} | {dn.get('value', 0):.0f} | "
                 f"{uv.get('p10', 0):.0f} / {uv.get('p50', 0):.0f} |")
    for m in res["materials"]:
        if m.get("checks"):
            L += ["", table_md(m["checks"], m["material"])]
        for t in m.get("tints", []):
            n = t["stats"].get("normal") or {}
            L += ["", f"## {m['material']} tint {t['vertex_colour']} ({100 * t['area_frac']:.0f}% of its area): "
                  f"**{t['status']}**", "", f"refs: `{m.get('ref_stats') or 'none (NO_REF)'}`; params {m.get('params')}"]
            if n:
                L.append("")
                L.append("normal slope variance per octave band (cycles/m): "
                         + ", ".join(f"{k}: {v:.2e}" for k, v in n["bands"].items() if v))
                if n.get("bands_detail"):
                    L.append(f"(of which shared detail normal, weight {n['detail_weight']:.3f}: "
                             + ", ".join(f"{k}: {v:.2e}" for k, v in n["bands_detail"].items() if v) + ")")
            L += ["", table_md(t["checks"])]
    mk = res.get("masks")
    if mk:
        L += ["", "## Wear masks", "", f"`{mk['png']}` {mk['px']} px, texel {mk['texel_mm']} mm, UV2 coverage "
              f"{mk['uv2_coverage']}", "",
              f"- convex-edge core (> {T.WEAR_EDGE_THRESH}) band width: {mk['edge_core_width_mm'] and round(mk['edge_core_width_mm'], 1)} mm "
              f"({mk['edge_core_width_px'] and round(mk['edge_core_width_px'], 1)} texels); full extent (> {T.WEAR_EDGE_EXTENT}): "
              f"{mk['edge_any_width_mm'] and round(mk['edge_any_width_mm'], 1)} mm (bake edge_width_m {mk['edge_width_m_param']})",
              "- coverage of UV2 islands: " + ", ".join(f"{k} {100 * v:.1f}%" for k, v in mk["coverage"].items()),
              "", table_md(mk["checks"])]
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("asset")
    ap.add_argument("--no-crops", action="store_true", help="skip texture-statistics / DISTS / SWD crops (fast)")
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    res = run(a.asset, crops=not a.no_crops, out_dir=Path(a.out) if a.out else None)
    print(f"measure {res['asset']}: {res['summary']['status']} {res['summary']['counts']} -> {res['out']}")
    for m in res["materials"]:
        for t in m.get("tints", []):
            bad = {k: (v["value"], v["status"]) for k, v in t["checks"].items() if v["status"] in ("FAIL", "WARN")}
            print(f"  {m['material']} {t['vertex_colour']}: {t['status']} {bad}")
        for k, v in (m.get("checks") or {}).items():
            print(f"  {m['material']}: {k} {v['value']} {v['status']}")
    if res.get("masks"):
        mk = res["masks"]
        print(f"  masks: edge core {mk['edge_core_width_mm']} mm ({mk['edge_core_width_px']} texels), coverage {mk['coverage']}")


if __name__ == "__main__":
    main()
