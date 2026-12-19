"""C23 J1 reference materials (lane refs): professional CC0 PBR scans per material category.

  python assetgen/judge/fetch_refs.py categories          # write refs/categories.json from the matlib registry
  python assetgen/judge/fetch_refs.py catalog             # (re)build source catalogs in refs/_cache/
  python assetgen/judge/fetch_refs.py plan [--category c] # show what would be fetched
  python assetgen/judge/fetch_refs.py fetch [--category c] [--jobs N]
  python assetgen/judge/fetch_refs.py index               # rebuild refs/index.json (+ tile_m estimates)
  python assetgen/judge/fetch_refs.py models              # pilot reference models (J2 object bases)
  python assetgen/judge/fetch_refs.py all                 # categories + catalog + fetch + index + models

Sources (all CC0 1.0):
- Poly Haven  api.polyhaven.com (/assets?t=textures, /files/<id>): 2K JPG maps, `dimensions` [w, h] in mm.
- ambientCG   ambientcg.com/api/v2/full_json: 2K-JPG zip (Color, NormalGL, Roughness, Metalness, AO, Displacement),
              `dimensionX` in cm (0 = unknown).
- MatSynth    huggingface.co/datasets/gvecchio/MatSynth (paper_matsynth / site/docs/matsynth.md p. 3): 431 parquet
              shards, ONE row group of ~14 materials each. We read the metadata columns of every shard by HTTP range
              requests (~70 kB / shard) and the image values of a chosen row page by page (parquet page headers
              parsed here), so one material costs ~60 MB of 4K PNGs instead of the 1 GB shard. Only rows with
              licence CC0 whose source is NOT ambientcg / polyhaven are used (those are fetched from the libraries
              directly; textures_heaven = old Poly Haven; `matsynth` rows are synthetic blends;
              Deschaintre rows are CC BY-NC-ND: all excluded, see MS_SOURCES). Stored downsampled to 2048 px.

Independence: the exact ambientCG ids the library uses (assetgen/matlib/cc0.py SETS) AND their letter-suffixed
siblings (Metal055A -> Metal055B/C: same scan, other tint) are excluded, so references never share a source with us.

Output per reference: refs/<category>/<id>/{albedo,normal,roughness,metallic,ao,height}.<jpg|png> + meta.json
{source, licence, url, tile_m, tile_m_estimated, tile_m_method, category, cls, normal_convention, ...}.
Normals are OpenGL (+Y): ambientCG NormalGL / Poly Haven nor_gl are taken as is; every normal map is then CHECKED
against the height map (sign of corr(n_y, dh/drow)); a map that reads DirectX is flipped (G = 255 - G) and
`normal_flipped_g: true` is recorded (site/docs/matsynth.md "Normal maps" takeaway).
Downloaded files are data only: nothing in them is executed. Images are decoded with Pillow only.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import io
import json
import re
import struct
import sys
import time
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None

ROOT = Path(__file__).resolve().parents[2]
REFS = ROOT / "assetgen" / "judge" / "refs"
CACHE = REFS / "_cache"
MODELS = ROOT / "assetgen" / "reference"
UA = {"User-Agent": "game2-judge-refs/1.0 (CC0 reference fetch; research use)"}
PX = 2048                      # stored map size (paper_vistexres: stats need >= 1K; 2K keeps crops >= 9 per scan)
PER_CAT = 12                   # target references per category (8-15 asked)
MS_MAX_ROW = 4                 # only rows 0..4 of a shard (download = prefix of the dictionary page, ~1/3 of it)
MS_PER_CAT = 3                 # at most this many MatSynth rows per category (~60 MB download each; only for categories that Poly Haven +
                               # ambientCG cover thinly: rubber, bare_metal, plastic, cardboard; coordinator 10:50)
MS_URL = "https://huggingface.co/datasets/gvecchio/MatSynth/resolve/main/data/{split}-{i:05d}-of-{n:05d}.parquet"
MS_SHARDS = {"train": 431, "test": 8}
# MatSynth sources used: independent CC0 libraries only. Excluded: ambientcg (fetched directly), textures_heaven
# (= Poly Haven's former name: duplicates), matsynth (the paper's synthetic blends of two materials, not scans or
# authored materials), deschaintre_2020 (CC BY-NC-ND), julio_sillet (CC-BY).
MS_SOURCES = ("sharetextures", "texturecan", "cgbookcase")
MAPS = ("albedo", "normal", "roughness", "metallic", "ao", "height")


# --------------------------------------------------------------------------------------------------------------
# categories: library surface / variant -> reference category + PBR class
# cls: "dielectric" | "metal" | "painted"  (painted = paint over metal and rust: mean metallic < 0.05,
#      paper_pbr-guide M4; metal = bare metal: M1 reflectance >= 0.45 on metal texels)
SURFACE_CAT = {
    "rock": "cliff_rock", "rock_strata": "cliff_rock",   # j1-closeout: canyon walls vs cliff / rock-face scans
    "asphalt": "asphalt", "asphalt_cracked": "asphalt",
    "dirt": "ground", "grass_dry": "ground", "gravel": "gravel",
    "concrete": "concrete", "brick": "brick",
    "corrugated": "corrugated_metal", "painted_metal": "painted_metal", "rust_metal": "rusted_metal",
    "metal_plate": "diamond_plate", "steel": "bare_metal",
    "paint": "painted_metal", "paint_clean": "painted_metal", "paint_clean_hd": "painted_metal",
    "wood_planks": "wood_planks", "siding": "wood_siding", "siding_hd": "wood_siding",
    "shingles": "roofing", "tiles": "tiles", "lab_tiles": "tiles",
    "canvas": "fabric", "fabric": "fabric_quilted", "leather": "leather",
    "plastic": "plastic", "rubber": "rubber", "cardboard": "cardboard",
    "bark": "bark", "bark_bleached": "bark",
    "glass": "glass", "crystal": "polished_stone", "bone": "bone", "charred": "charred",
    "fluid": None, "skin": None, "hair": None,
}
# variant-level overrides (j1-closeout): wet-on-purpose variants are judged against WET scans, not dry ones
VARIANT_CAT = {"asphalt_wet": "asphalt_wet", "mud": "mud_wet"}
CAT_CLS = {
    "rock": "dielectric", "asphalt": "dielectric", "ground": "dielectric", "gravel": "dielectric",
    "concrete": "dielectric", "brick": "dielectric", "corrugated_metal": "metal", "painted_metal": "painted",
    "rusted_metal": "painted", "metal_plate": "metal", "bare_metal": "metal", "wood_planks": "dielectric",
    "wood_painted": "dielectric", "roofing": "dielectric", "tiles": "dielectric", "fabric": "dielectric",
    "leather": "dielectric", "plastic": "dielectric", "rubber": "dielectric", "cardboard": "dielectric",
    "bark": "dielectric", "glass": "dielectric", "polished_stone": "dielectric", "bone": "dielectric",
    "charred": "dielectric",
    # j1-closeout
    "cliff_rock": "dielectric", "diamond_plate": "metal", "wood_siding": "dielectric", "fabric_quilted": "dielectric",
    "asphalt_wet": "dielectric", "mud_wet": "dielectric",
}
NO_REF = {
    "fluid": "transparent emissive murk: no scanned PBR analogue exists; J1 absolute checks only",
    "skin": "no CC0 skin scans in Poly Haven / ambientCG / MatSynth CC0 rows; J1 absolute checks only",
    "hair": "no CC0 hair scans in Poly Haven / ambientCG / MatSynth CC0 rows; J1 absolute checks only",
}
CAT_NOTE = {
    "glass": "no scanned glass exists (glass is not capturable as an opaque SVBRDF). References = scanned grime / "
             "smudge / fingerprint overlays (ambientCG Smear, Fingerprints, SurfaceImperfections): compare the "
             "library glass grime mask, roughness and normal bands with them, not albedo",
    "polished_stone": "our crystal is procedural sci-fi mineral; nearest scanned class = polished onyx / marble",
    "roofing": "our shingles are procedural 3-tab asphalt shingles; no CC0 asphalt-shingle scan exists: reference = "
               "roofing tiles + thatch (Poly Haven / ambientCG Roofing Tiles). Use band / roughness checks loosely",
    "bone": "few scans: ambientCG Ivory + MatSynth bone rows",
    "charred": "no charred-wood scan in Poly Haven / ambientCG; burned ground + MatSynth burnt rows",
    "corrugated_metal": "galvanised / painted corrugated sheet; cls metal (bare zinc) but several refs are painted",
    "cliff_rock": "j1-closeout: rock walls / cliff faces / quarry walls (Poly Haven Rock & Cliffs faces + ambientCG "
                  "photogrammetry cliffs), not riverbed / flat rock or ground: our rock / rock_strata are canyon walls",
    "diamond_plate": "j1-closeout: diamond / tread plate only (walkway grates and plain plates dropped)",
    "wood_siding": "j1-closeout: lap / clapboard / board siding (ambientCG Wood Siding + Poly Haven Clapboard & "
                   "Siding + painted plank walls), not loose painted planks",
    "fabric_quilted": "j1-closeout: quilted / padded fabric (MatSynth CC0 quilted coverlets, padded jackets, padded "
                      "upholstery); Poly Haven and ambientCG have no quilted scan",
    "asphalt_wet": "j1-closeout: wet asphalt (ambientCG Asphalt024C / 025B / 025C, the only CC0 wet-asphalt sets): "
                   "< 6 refs, distribution checks INFO",
    "mud_wet": "j1-closeout: wet mud / damp soil (Poly Haven Wet Mud + Tire-Tracked Mud, ambientCG wet / muddy ground)",
}

# selectors per category: ambientCG displayCategory list, Poly Haven category-path prefixes / explicit ids,
# MatSynth (category, tag words), plus id/tag excludes. Order of ids in `ph_ids` / `acg_ids` = preference.
SEL = {
    "painted_metal": dict(acg_cat=["Painted Metal"], ph_ids=["container_side", "blue_metal_plate",
                          "painted_metal_shutter", "green_metal_rust", "worn_corrugated_iron"],
                          ),
    "rusted_metal": dict(acg_cat=["Rust"], acg_ids=["Metal063", "Metal064"], ph_ids=[
                         "rust_coarse_01", "rusty_metal_03", "rusty_metal_04", "rusty_metal_05", "rusty_metal_sheet",
                         "metal_plate_02", "rusted_shutter", "rusty_metal", "rusty_metal_02", "rusty_painted_metal"],
                         ),
    "corrugated_metal": dict(acg_cat=["Corrugated Steel", "Sheet Metal"],
                             ph_ids=[
                             "corrugated_iron", "corrugated_iron_02", "corrugated_iron_03", "box_profile_metal_sheet",
                             "factory_wall", "rusty_corrugated_iron", "worn_shutter", "rusty_metal_shutter"]),
    "metal_plate": dict(acg_cat=["Diamond Plate", "Metal Walkway"], ph_ids=["metal_plate",
                        "metal_grate_rusty"]),
    "bare_metal": dict(acg_cat=["Metal"], acg_tags=["brushed", "steel", "aluminum", "scratched", "iron"],
                       acg_tags_none=["painted", "rust", "rusty", "gold", "copper", "brass", "bronze", "silver"],
                       ms=("Metal", ["brushed", "steel", "aluminium", "aluminum", "iron", "galvanized"])),
    "wood_planks": dict(acg_cat=["Planks"], acg_tags_none=["painted", "floor", "parquet"],
                        ph_cat=["Wood/Boards & Planks/Raw Sawn Timber", "Wood/Boards & Planks/Weathered Planks",
                                "Wood/Boards & Planks/Log & Timber Walls", "Wood/Boards & Planks"],
                        ph_tags_none=["painted", "parquet", "floor", "table", "furniture", "kitchen", "veneer"]),
    "wood_painted": dict(acg_cat=["Painted Wood", "Wood Siding"], ph_cat=["Wood/Boards & Planks/Painted Planks",
                         "Wood/Boards & Planks/Clapboard & Siding"]),
    "concrete": dict(acg_cat=["Concrete"], ph_cat=["Concrete/Cast Walls & Floors/Bare Cast",
                     "Concrete/Cast Walls & Floors/Trowel & Brushed Finish", "Concrete/Cast Walls & Floors"],
                     ph_tags_none=["painted", "tiles"]),
    "asphalt": dict(acg_cat=["Asphalt", "Road"], acg_tags_none=["marking", "markings", "lines"],
                    ph_cat=["Asphalt & Bitumen/Asphalt", "Asphalt & Bitumen/Roads"], ph_no_aerial=True),
    "brick": dict(acg_cat=["Bricks"], acg_tags_none=["painted", "floor"], ph_cat=["Brick & Block/Clay Brick/Running-Bond",
                  "Brick & Block/Clay Brick"], ph_tags_none=["floor", "herringbone", "painted", "pavement"]),
    "tiles": dict(acg_cat=["Tiles"], acg_tags=["floor", "ceramic", "vinyl", "square"], ph_cat=[
                  "Ceramic/Glazed Tiles", "Ceramic/Quarry & Unglazed", "Plastic & Rubber/Vinyl & Linoleum",
                  "Ceramic/Terrazzo & Mosaic"], ph_tags_none=["roof", "roofing"], acg_tags_none=["roof"]),
    "roofing": dict(acg_cat=["Roofing Tiles"], ph_cat=["Ceramic/Terracotta", "Organic/Thatch & Reed"],
                    ph_tags=["roof", "roofing", "roof tiles", "thatch", "reed"]),
    "rock": dict(acg_cat=["Rock", "Rocks"], ph_cat=["Stone/Rock & Cliffs/Rough Rock Faces",
                 "Stone/Rock & Cliffs/Stratified & Layered Rock", "Stone/Rock & Cliffs/Boulder Surfaces",
                 "Stone/Rock & Cliffs"], ph_tags_none=["moss", "mossy"]),
    "ground": dict(acg_cat=["Ground"], acg_tags_none=["snow", "leaves", "moss", "grass"], ph_cat=[
                   "Ground & Terrain/Soil & Mud", "Ground & Terrain/Grass & Vegetation/Dry & Sparse Grass",
                   "Ground & Terrain/Rocky Ground/Stony Dirt"]),
    "gravel": dict(acg_cat=["Gravel"], ph_cat=["Ground & Terrain/Gravel & Pebbles"]),
    "fabric": dict(acg_cat=["Fabric"], acg_tags_none=["pattern", "patterned", "print", "floral", "checkered"],
                   ph_cat=["Textiles & Leather/Sackcloth", "Textiles & Leather/Woven/Linen & Hessian-weave",
                           "Textiles & Leather/Woven/Plain Weave Cotton", "Textiles & Leather/Denim",
                           "Textiles & Leather/Technical"]),
    "leather": dict(acg_cat=["Leather"], ph_cat=["Textiles & Leather/Leather"]),
    "plastic": dict(acg_cat=["Plastic"], ph_ids=["weathered_pvc_tank", "polystyrene"],
                    ms=("Plastic", ["plastic", "scratched", "worn"])),
    "rubber": dict(acg_cat=["Rubber"], ph_cat=["Plastic & Rubber/Rubber"], ms=("Plastic", ["rubber"])),
    "cardboard": dict(acg_cat=["Cardboard", "Paper"], ph_ids=["decrepit_wallpaper"],
                      ms=("Misc", ["cardboard", "paper", "carton"])),
    "bark": dict(acg_cat=["Bark"], ph_cat=["Wood/Bark"]),
    "glass": dict(acg_cat=["Smear", "Fingerprints", "Surface Imperfections"]),
    "polished_stone": dict(acg_cat=["Onyx", "Marble"], ph_cat=["Stone/Rock & Cliffs/Marble & Metamorphic"]),
    "bone": dict(acg_cat=["Ivory"], ms=("Misc", ["bone", "ivory", "skull"])),
    "charred": dict(ph_ids=["burned_ground_01"], ms=("Wood", ["burnt", "burned", "charred"])),
    # ---- j1-closeout: categories that match what the surface IS (refs of the old categories stay as they were)
    "cliff_rock": dict(ph_ids=["cliff_side", "dark_rock", "dark_rock_02", "quarry_wall", "quarry_wall_02", "rock_06",
                               "rock_face", "rock_face_03", "rock_face_04", "tiger_rock", "seaside_rock",
                               "rock_boulder_cracked", "marble_cliff_01"],
                       acg_ids=["Rock051", "Rock050", "Rock056", "Rock055", "Rock052", "Rock049", "Rock026",
                                "Rock022", "Rock023", "Rock063", "Rock027", "Rock044", "Rock045"]),
    "diamond_plate": dict(acg_cat=["Diamond Plate"], ph_ids=["metal_plate"]),
    "wood_siding": dict(acg_cat=["Wood Siding"], ph_cat=["Wood/Boards & Planks/Clapboard & Siding"]),
    # MatSynth rows named explicitly (any row / category; quilted + padded: the only CC0 quilted materials found)
    "fabric_quilted": dict(ms_ids=["tc_fabrics_080", "tc_fabric_020", "tc_fabric_021", "cgbc_quilt_001",
                                   "st_padded_leather_001", "st_padded_leather_002", "st_padded_leather_004"]),
    # Asphalt025B / C are two wetness variants of ONE material: the family rule keeps one (=> 2 refs)
    "asphalt_wet": dict(acg_ids=["Asphalt025C", "Asphalt025B", "Asphalt024C"]),
    "mud_wet": dict(ph_cat=["Ground & Terrain/Soil & Mud/Wet Mud", "Ground & Terrain/Soil & Mud/Tire-Tracked Mud"],
                    ph_no_aerial=True,
                    acg_ids=["Ground025", "Ground083", "Ground050", "Ground106", "Ground094C", "Ground092C",
                             "Ground100", "Ground095B"]),
}
# per-category prior tile size (m) used only when no reference of the category states its size
TILE_PRIOR = {"rock": 2.0, "asphalt": 2.0, "ground": 2.0, "gravel": 1.0, "concrete": 2.0, "brick": 2.0,
              "corrugated_metal": 2.0, "painted_metal": 2.0, "rusted_metal": 2.0, "metal_plate": 1.0,
              "bare_metal": 1.0, "wood_planks": 2.0, "wood_painted": 2.0, "roofing": 2.0, "tiles": 1.0,
              "fabric": 0.4, "leather": 0.4, "plastic": 1.0, "rubber": 0.75, "cardboard": 0.5, "bark": 1.0,
              "glass": 0.4, "polished_stone": 1.0, "bone": 0.3, "charred": 1.0,
              "cliff_rock": 2.0, "diamond_plate": 0.5, "wood_siding": 1.5, "fabric_quilted": 0.5, "asphalt_wet": 2.0,
              "mud_wet": 2.0}


# --------------------------------------------------------------------------------------------------------------
def _get(url: str, headers: dict | None = None, timeout: int = 300) -> bytes:
    h = dict(UA)
    h.update(headers or {})
    last = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=timeout) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001 - retry any network error
            last = e
            time.sleep(2 + 4 * attempt)
    raise RuntimeError(f"GET {url}: {last}")


def _json(url: str):
    return json.loads(_get(url))


def _wjson(p: Path, obj) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=1, ensure_ascii=False, default=_jdefault), encoding="utf-8")


def _jdefault(o):
    if isinstance(o, (np.floating,)):
        return None if not np.isfinite(o) else float(o)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    raise TypeError(type(o))


def library_ids() -> dict[str, str]:
    """surface -> ambientCG id used by our library (cc0.py SETS + DECAL_SETS), parsed without importing cc0."""
    tree = ast.parse((ROOT / "assetgen" / "matlib" / "cc0.py").read_text(encoding="utf-8"))
    out = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") in ("SETS", "DECAL_SETS") for t in node.targets):
            out.update(ast.literal_eval(node.value))
    return out


def _family(acg_id: str) -> str:
    """Metal055A -> Metal055 (letter suffixes are tints / crops of one scan)."""
    return re.sub(r"[A-Z]$", "", acg_id)


def excluded_families() -> set[str]:
    return {_family(v) for v in library_ids().values()}


def registry():
    sys.path.insert(0, str(ROOT))
    from assetgen.matlib import registry as R  # noqa: PLC0415 - plain data module
    return R


# --------------------------------------------------------------------------------------------------------------
def cmd_categories(_args) -> None:
    R = registry()
    lib = library_ids()
    procedural = set(R.SURFACES) - set(lib)
    sys.path.insert(0, str(ROOT))
    from assetgen.judge.ref_stats import metrics_cls  # noqa: PLC0415
    out = {"_doc": "C23 J1 (lane refs): library surface / variant -> reference material category + PBR class "
                   "(cls: dielectric | metal | painted; painted = paint over metal or rust: mean metallic < 0.05, "
                   "paper_pbr-guide M2/M4). category null = no scanned reference exists (reason in `why`). "
                   "metrics_category = the metrics lane's class name (metrics/categories.py), passed to "
                   "material_stats as cls. Reference stats: refs/stats/<category>.json.",
           "classes": {c: {"cls": k, "metrics_category": metrics_cls(c), "note": CAT_NOTE.get(c, "")}
                       for c, k in CAT_CLS.items()},
           "surfaces": {}, "variants": {}}
    for s in R.SURFACES:
        c = SURFACE_CAT.get(s, "MISSING")
        if c == "MISSING":
            raise SystemExit(f"surface {s} has no category: add it to SURFACE_CAT")
        e = {"category": c, "cls": CAT_CLS.get(c, "dielectric") if c else "dielectric",
             "metrics_category": metrics_cls(c) if c else "other",
             "source": lib.get(s, "procedural" if s in procedural else None), "tile_m": R.SURFACES[s][0]}
        if c is None:
            e["why"] = NO_REF[s]
        out["surfaces"][s] = e
    for v, (base, params) in R.VARIANTS.items():
        e = dict(out["surfaces"][base])
        e["surface"] = base
        e.pop("source", None)
        if "tile_m" in params:
            e["tile_m"] = params["tile_m"]
        if v in VARIANT_CAT:              # j1-closeout: wet-on-purpose variants -> wet scans
            c = VARIANT_CAT[v]
            e.update(category=c, cls=CAT_CLS[c], metrics_category=metrics_cls(c), why_category=CAT_NOTE.get(c, ""))
        out["variants"][v] = e
    _wjson(REFS / "categories.json", out)
    print(f"[refs] categories.json: {len(out['surfaces'])} surfaces, {len(out['variants'])} variants, "
          f"{len(CAT_CLS)} categories")


# --------------------------------------------------------------------------------------------------------------
# catalogs
def catalog_ph() -> dict:
    p = CACHE / "polyhaven_textures.json"
    if not p.exists():
        _wjson(p, _json("https://api.polyhaven.com/assets?t=textures"))
    return json.loads(p.read_text(encoding="utf-8"))


def catalog_acg() -> list:
    p = CACHE / "ambientcg_materials.json"
    if not p.exists():
        allm, off = [], 0
        while True:
            d = _json("https://ambientcg.com/api/v2/full_json?type=Material&include=downloadData,dimensionsData,"
                      f"tagData,displayData&limit=250&offset={off}")
            allm += d["foundAssets"]
            off += 250
            if len(d["foundAssets"]) < 250:
                break
        _wjson(p, allm)
    return json.loads(p.read_text(encoding="utf-8"))


class RangeFile(io.RawIOBase):
    """Seekable read-only file over HTTP range requests (for pyarrow footers / metadata columns)."""

    def __init__(self, url: str):
        self.url, self.pos, self.nread = url, 0, 0
        r = urllib.request.urlopen(urllib.request.Request(url, method="HEAD", headers=UA), timeout=60)
        self.size, self.final = int(r.headers["Content-Length"]), r.geturl()

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, o, w=0):
        self.pos = o if w == 0 else (self.pos + o if w == 1 else self.size + o)
        return self.pos

    def pread(self, start: int, n: int) -> bytes:
        try:
            d = _get(self.final, {"Range": f"bytes={start}-{start + n - 1}"})
        except RuntimeError:          # signed redirect URLs expire: re-resolve once
            r = urllib.request.urlopen(urllib.request.Request(self.url, method="HEAD", headers=UA), timeout=60)
            self.final = r.geturl()
            d = _get(self.final, {"Range": f"bytes={start}-{start + n - 1}"})
        self.nread += len(d)
        return d

    def read(self, n=-1):
        if n is None or n < 0:
            n = self.size - self.pos
        n = min(n, self.size - self.pos)
        if n <= 0:
            return b""
        d = self.pread(self.pos, n)
        self.pos += len(d)
        return d

    def readinto(self, b):
        d = self.read(len(b))
        b[:len(d)] = d
        return len(d)


def _ms_shard_meta(split: str, i: int) -> list:
    import pyarrow.parquet as pq  # noqa: PLC0415
    url = MS_URL.format(split=split, i=i, n=MS_SHARDS[split])
    f = RangeFile(url)
    pf = pq.ParquetFile(f)
    rows = pf.read_row_group(0, columns=["name", "metadata"]).to_pylist()
    out = []
    for r, row in enumerate(rows):
        m = row["metadata"] or {}
        out.append({"split": split, "shard": i, "row": r, "name": row["name"], "source": m.get("source"),
                    "license": m.get("license"), "link": m.get("link"), "category": m.get("category"),
                    "tags": m.get("tags") or [], "method": m.get("method"), "physical_size_cm": m.get("physical_size"),
                    "maps": m.get("maps") or [], "title": m.get("name"), "authors": m.get("authors") or [],
                    "stationary": m.get("stationary")})
    return out


def catalog_ms(jobs: int = 16) -> list:
    p = CACHE / "matsynth_index.json"
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    todo = [(s, i) for s, n in MS_SHARDS.items() for i in range(n)]
    out, fails = [], []
    with ThreadPoolExecutor(jobs) as ex:
        futs = {ex.submit(_ms_shard_meta, s, i): (s, i) for s, i in todo}
        for k, fu in enumerate(as_completed(futs)):
            try:
                out += fu.result()
            except Exception as e:  # noqa: BLE001
                fails.append((futs[fu], str(e)))
            if k % 50 == 0:
                print(f"[refs] matsynth index {k}/{len(todo)}", flush=True)
    if fails:
        print(f"[refs] matsynth index: {len(fails)} shard(s) failed: {fails[:3]}")
    out.sort(key=lambda r: (r["split"], r["shard"], r["row"]))
    for r in out:
        ps = r["physical_size_cm"]
        r["physical_size_cm"] = None if ps is None or not np.isfinite(ps) else float(ps)
    _wjson(p, out)
    return out


def cmd_catalog(args) -> None:
    print(f"[refs] Poly Haven textures: {len(catalog_ph())}")
    print(f"[refs] ambientCG materials: {len(catalog_acg())}")
    ms = catalog_ms(args.jobs)
    ok = [r for r in ms if r["license"] == "CC0" and r["source"] not in ("ambientcg", "polyhaven")]
    print(f"[refs] MatSynth rows: {len(ms)}; CC0 outside ambientCG / Poly Haven: {len(ok)}")


# --------------------------------------------------------------------------------------------------------------
# selection
def _acg_method_score(m: str) -> int:
    return {"PBRPhotogrammetry": 3, "PBRMultiAngle": 3, "PBRApproximated": 1}.get(m, 0)


def candidates(cat: str) -> list[dict]:
    sel = SEL[cat]
    excl = excluded_families()
    out = []
    # Poly Haven
    ph = catalog_ph()
    seen = set()
    ph_ids = [(k, 0) for k in sel.get("ph_ids", [])]
    for pi, pref in enumerate(sel.get("ph_cat", [])):
        for k, v in sorted(ph.items(), key=lambda kv: -kv[1].get("download_count", 0)):
            cp = v.get("category", "")
            if not (cp == pref or cp.startswith(pref + "/")):
                continue
            tags = [t.strip().lower() for t in v.get("tags", [])] + [x.lower() for x in v.get("categories", [])]
            if any(t in tags for t in sel.get("ph_tags_none", [])):
                continue
            if sel.get("ph_tags") and not any(t in tags for t in sel["ph_tags"]):
                continue
            if sel.get("ph_no_aerial") and (v.get("attributes", {}).get("aerial") or "aerial" in tags):
                continue
            ph_ids.append((k, 1 + pi))
    for k, pi in ph_ids:
        if k in seen or k not in ph:
            continue
        seen.add(k)
        v = ph[k]
        dims = v.get("dimensions") or []
        out.append({"source": "polyhaven", "id": k, "score": 4 + (2 if dims else 0) + (1 if k in sel.get("ph_ids", [])
                    else 0), "pop": v.get("download_count", 0), "dims_m": dims[0] / 1000 if dims else None,
                    "title": v.get("name"), "authors": list(v.get("authors", {})), "src_category": v.get("category"),
                    "url": f"https://polyhaven.com/a/{k}", "pref": pi})
    # ambientCG
    acg = catalog_acg()
    for a in acg:
        aid = a["assetId"]
        if _family(aid) in excl:
            continue
        tags = [t.lower() for t in a.get("tags", [])]
        acats = sel.get("acg_cat", [])
        if aid in sel.get("acg_ids", []):
            pi = 0
        elif a.get("displayCategory") in acats:
            pi = 1 + acats.index(a["displayCategory"])
            if sel.get("acg_tags") and not any(t in tags for t in sel["acg_tags"]):
                continue
            if any(t in tags for t in sel.get("acg_tags_none", [])):
                continue
        else:
            continue
        dx = a.get("dimensionX") or 0
        out.append({"source": "ambientcg", "id": aid, "score": _acg_method_score(a.get("creationMethod", ""))
                    + (2 if dx else 0) + (1 if aid in sel.get("acg_ids", []) else 0),
                    "pop": a.get("downloadCount", 0), "dims_m": dx / 100 if dx else None,
                    "title": a.get("displayName"), "authors": [], "src_category": a.get("displayCategory"),
                    "method": a.get("creationMethod"), "url": f"https://ambientcg.com/a/{aid}", "pref": pi})
    # MatSynth (CC0, not ambientCG / Poly Haven duplicates)
    if sel.get("ms") or sel.get("ms_ids"):
        mcat, words = sel.get("ms") or (None, [])
        ids = sel.get("ms_ids") or []
        msi = catalog_ms()
        for r in msi:
            if r["license"] != "CC0" or r["source"] not in MS_SOURCES:
                continue
            if ids:                        # explicit rows (j1-closeout): any category / row, download cost accepted
                if r["name"] not in ids:
                    continue
            else:
                if r["category"] != mcat:
                    continue
                tags = " ".join(r["tags"] + [r["name"] or "", r["title"] or ""]).lower()
                if not any(re.search(rf"\b{w}\b", tags) for w in words):
                    continue
                if r["row"] > MS_MAX_ROW:  # dictionary page is read from its start: late rows cost the whole page
                    continue
            if "basecolor" not in r["maps"] or "normal" not in r["maps"]:
                continue
            ps = r.get("physical_size_cm")
            out.append({"source": "matsynth", "id": r["name"], "score": 2 + (2 if ps else 0), "pop": -r["row"],
                        "dims_m": ps / 100 if ps else None, "title": r["title"], "authors": r["authors"],
                        "src_category": r["category"], "method": r["method"], "url": r["link"],
                        "ms": {k: r[k] for k in ("split", "shard", "row", "source")}, "pref": 0})
    return out


def plan(cat: str) -> list[dict]:
    """Pick up to PER_CAT refs: best score first, sources interleaved, MatSynth capped (download cost)."""
    c = candidates(cat)
    by, fams = {}, set()
    for x in sorted(c, key=lambda x: (x["pref"], -x["score"], -x["pop"])):
        if x["source"] == "ambientcg":     # one per scan family (letter suffixes = tints / crops of one scan)
            if _family(x["id"]) in fams:
                continue
            fams.add(_family(x["id"]))
        by.setdefault(x["source"], []).append(x)
    by["matsynth"] = by.get("matsynth", [])[:max(MS_PER_CAT, len(SEL[cat].get("ms_ids") or []))]
    picked, order = [], ["polyhaven", "ambientcg", "matsynth"]
    while len(picked) < PER_CAT and any(by.get(s) for s in order):
        for s in order:
            if by.get(s) and len(picked) < PER_CAT:
                picked.append(by[s].pop(0))
    return picked


def cmd_plan(args) -> None:
    for cat in _cats(args):
        p = plan(cat)
        n = {s: sum(1 for x in p if x["source"] == s) for s in ("polyhaven", "ambientcg", "matsynth")}
        print(f"{cat:18s} {len(p):2d} {n}  " + " ".join(x["id"] for x in p))


def _cats(args) -> list[str]:
    return [args.category] if getattr(args, "category", None) else list(SEL)


# --------------------------------------------------------------------------------------------------------------
# download + normalise
def _save_bytes(d: Path, name: str, data: bytes, ext: str) -> str:
    fn = f"{name}.{ext}"
    (d / fn).write_bytes(data)
    return fn


def _resize_save(d: Path, name: str, im: Image.Image) -> str:
    if im.size[0] != PX:
        if im.mode == "I;16" or im.mode == "I":
            a = np.asarray(im, dtype=np.float32)
            a = np.asarray(Image.fromarray(a, mode="F").resize((PX, PX), Image.LANCZOS))
            im = Image.fromarray(np.clip(a, 0, 65535).astype(np.uint16))
        else:
            im = im.resize((PX, PX), Image.LANCZOS)
    fn = f"{name}.png"
    im.save(d / fn, optimize=False, compress_level=6)
    return fn


def fetch_ph(ref: dict, d: Path) -> dict:
    files = _json(f"https://api.polyhaven.com/files/{ref['id']}")
    got = {}
    want = {"albedo": ["Diffuse", "diff", "coll1", "col1"],   # col(l)1 = first colourway of multi-colour fabrics
            "normal": ["nor_gl"], "roughness": ["Rough"], "ao": ["AO"],
            "height": ["Displacement"], "metallic": ["Metal", "metal"]}
    for name, keys in want.items():
        for k in keys:
            ent = files.get(k, {}).get("2k") or {}
            src = ent.get("jpg") or ent.get("png")
            if src:
                ext = "jpg" if ent.get("jpg") is src else "png"
                data = _get(src["url"])
                if src.get("md5") and hashlib.md5(data).hexdigest() != src["md5"]:
                    raise RuntimeError(f"md5 mismatch {src['url']}")
                got[name] = _save_bytes(d, name, data, ext)
                break
    if "metallic" not in got:          # Poly Haven packs AO / rough / metal in `arm` (B = metal)
        ent = files.get("arm", {}).get("2k") or {}
        src = ent.get("jpg") or ent.get("png")
        if src:
            arm = Image.open(io.BytesIO(_get(src["url"]))).convert("RGB")
            b = np.asarray(arm)[:, :, 2]
            if b.max() > 8:            # all-black B = dielectric: store nothing (metallic absent = 0)
                Image.fromarray(b).save(d / "metallic.png")
                got["metallic"] = "metallic.png"
    info = _json(f"https://api.polyhaven.com/info/{ref['id']}")
    return {"maps": got, "source_info": {k: info.get(k) for k in ("name", "authors", "dimensions", "category",
                                                                   "tags", "max_resolution", "date_published")}}


def fetch_acg(ref: dict, d: Path) -> dict:
    zp = CACHE / "acg" / f"{ref['id']}_2K-JPG.zip"
    if not zp.exists():
        zp.parent.mkdir(parents=True, exist_ok=True)
        zp.write_bytes(_get(f"https://ambientcg.com/get?file={ref['id']}_2K-JPG.zip"))
    with zipfile.ZipFile(zp) as z:
        got = _acg_extract(z, d)
    zp.unlink()                        # zip is a cache only: keep disk use down
    return {"maps": got}


def _acg_extract(z: zipfile.ZipFile, d: Path) -> dict:
    got = {}
    kinds = {"albedo": ["Color"], "normal": ["NormalGL"], "roughness": ["Roughness"], "metallic": ["Metalness"],
             "ao": ["AmbientOcclusion"], "height": ["Displacement"]}
    names = z.namelist()
    for name, ks in kinds.items():
        for k in ks:
            hit = [n for n in names if re.search(rf"_{k}\.(jpg|png)$", n)]
            if hit:
                ext = hit[0].rsplit(".", 1)[1]
                got[name] = _save_bytes(d, name, z.read(hit[0]), ext)
                break
    if "normal" not in got:            # DX only: flip G later (recorded)
        hit = [n for n in names if re.search(r"_NormalDX\.(jpg|png)$", n)]
        if hit:
            im = np.asarray(Image.open(io.BytesIO(z.read(hit[0]))).convert("RGB")).copy()
            im[:, :, 1] = 255 - im[:, :, 1]
            Image.fromarray(im).save(d / "normal.png")
            got["normal"] = "normal.png"
            got["_dx_converted"] = True
    return got


# --- parquet page reader (MatSynth): Thrift compact protocol, just enough to walk PageHeaders ---
class _TC:
    def __init__(self, b: bytes):
        self.b, self.i = b, 0

    def byte(self):
        v = self.b[self.i]
        self.i += 1
        return v

    def varint(self):
        s = r = 0
        while True:
            x = self.byte()
            r |= (x & 0x7F) << s
            s += 7
            if not x & 0x80:
                return r

    def zz(self):
        v = self.varint()
        return (v >> 1) ^ -(v & 1)

    def skip(self, t):
        if t in (1, 2):
            return t == 1
        if t == 3:
            return self.byte()
        if t in (4, 5, 6):
            return self.zz()
        if t == 7:
            self.i += 8
            return None
        if t == 8:
            n = self.varint()
            self.i += n
            return None
        if t in (9, 10):
            h = self.byte()
            n, et = h >> 4, h & 0x0F
            if n == 15:
                n = self.varint()
            for _ in range(n):
                self.skip(et)
            return None
        if t == 11:
            n = self.varint()
            if n:
                kv = self.byte()
                for _ in range(n):
                    self.skip(kv >> 4)
                    self.skip(kv & 0x0F)
            return None
        if t == 12:
            return self.struct()
        raise ValueError(f"thrift type {t}")

    def struct(self):
        out, fid = {}, 0
        while True:
            h = self.byte()
            if h == 0:
                return out
            d, t = h >> 4, h & 0x0F
            fid = fid + d if d else self.zz()
            out[fid] = self.skip(t)


def _snappy_stream(f: RangeFile, start: int, clen: int, want_bytes, chunk: int = 8 << 20) -> bytes:
    """Raw-snappy decode of [start, start + clen) fetched in `chunk` range requests, stopping as soon as
    want_bytes(out) returns True. Parquet image values are PNGs (incompressible), so snappy stores them as long
    literals: decoding is cheap and we only download the prefix of the page we need."""
    buf, got, i, out = bytearray(), 0, 0, bytearray()

    def need(n):
        nonlocal got
        while len(buf) - i < n and got < clen:
            k = min(chunk, clen - got)
            buf.extend(f.pread(start + got, k))
            got += k
        return len(buf) - i >= n

    def varint():
        nonlocal i
        r = s_ = 0
        while True:
            need(1)
            x = buf[i]
            i += 1
            r |= (x & 0x7F) << s_
            s_ += 7
            if not x & 0x80:
                return r
    total = varint()
    while len(out) < total:
        if want_bytes(out):
            return bytes(out)
        if not need(1):
            break
        tag = buf[i]
        i += 1
        t = tag & 3
        if t == 0:
            ln = tag >> 2
            if ln >= 60:
                nb = ln - 59
                need(nb)
                ln = int.from_bytes(buf[i:i + nb], "little")
                i += nb
            ln += 1
            need(ln)
            out += buf[i:i + ln]
            i += ln
        else:
            if t == 1:
                need(1)
                ln, off = ((tag >> 2) & 7) + 4, ((tag >> 5) << 8) | buf[i]
                i += 1
            elif t == 2:
                need(2)
                ln, off = (tag >> 2) + 1, int.from_bytes(buf[i:i + 2], "little")
                i += 2
            else:
                need(4)
                ln, off = (tag >> 2) + 1, int.from_bytes(buf[i:i + 4], "little")
                i += 4
            p = len(out) - off
            if off >= ln:
                out += out[p:p + ln]
            else:
                for k in range(ln):
                    out.append(out[p + k])
        if len(buf) > (64 << 20) and i > (32 << 20):    # drop consumed input
            del buf[:i]
            i = 0
    return bytes(out)


def _ms_read_value(f: RangeFile, col_meta, row: int) -> bytes | None:
    """Bytes of the `row`-th value of a dictionary-encoded BYTE_ARRAY column chunk (MatSynth image columns: one
    SNAPPY dictionary page holding the 14 PNGs in row order, data page = indices)."""
    pos = col_meta.dictionary_page_offset or col_meta.data_page_offset
    hb = f.pread(pos, 512)
    tc = _TC(hb)
    h = tc.struct()
    if h[1] != 2:
        raise RuntimeError(f"expected a dictionary page, got page type {h[1]}")
    if col_meta.compression != "SNAPPY":
        raise RuntimeError(f"codec {col_meta.compression} not supported")

    def entry(out, k=row):
        j = 0
        for _ in range(k):
            if j + 4 > len(out):
                return None
            j += 4 + int.from_bytes(out[j:j + 4], "little")
        if j + 4 > len(out):
            return None
        n = int.from_bytes(out[j:j + 4], "little")
        return (j + 4, n) if j + 4 + n <= len(out) else None
    idx = _ms_dict_indices(f, col_meta)
    if row >= len(idx):
        raise RuntimeError("row outside the data page")
    k = idx[row]
    out = _snappy_stream(f, pos + tc.i, h[3], lambda o: entry(o, k) is not None)
    e = entry(out, k)
    return out[e[0]:e[0] + e[1]] if e else None


def _rle_bp(data: bytes, bw: int, n: int) -> list[int]:
    """Parquet RLE / bit-packed hybrid decode of n values of width bw."""
    out, i = [], 0
    while len(out) < n and i < len(data):
        h = s_ = 0
        while True:
            x = data[i]
            i += 1
            h |= (x & 0x7F) << s_
            s_ += 7
            if not x & 0x80:
                break
        if h & 1:                       # bit-packed: (h >> 1) groups of 8
            cnt = (h >> 1) * 8
            nb = (h >> 1) * bw
            v = int.from_bytes(data[i:i + nb], "little")
            i += nb
            out += [(v >> (bw * j)) & ((1 << bw) - 1) for j in range(cnt)]
        else:                           # RLE run
            cnt = h >> 1
            w = (bw + 7) // 8
            out += [int.from_bytes(data[i:i + w], "little")] * cnt
            i += w
    return out[:n]


def _ms_dict_indices(f: RangeFile, col_meta) -> list[int]:
    """Dictionary index of each row (data page v1: def levels RLE with 4-byte length, then bit width + indices)."""
    pos = col_meta.data_page_offset
    hb = f.pread(pos, 512)
    tc = _TC(hb)
    h = tc.struct()
    if h[1] != 0:
        raise RuntimeError(f"expected DATA_PAGE v1, got {h[1]}")
    nv = h[5][1]
    body = _decompress("SNAPPY", f.pread(pos + tc.i, h[3]), h[2])
    ln = struct.unpack("<I", body[:4])[0]
    defs = _rle_bp(body[4:4 + ln], 2, nv)          # struct<bytes> optional + bytes optional: max def level 2
    vals = body[4 + ln:]
    idx = _rle_bp(vals[1:], vals[0], sum(1 for d in defs if d == 2))
    if len(idx) != nv:
        raise RuntimeError("null image values in MatSynth row group")
    return idx


def _decompress(codec: str, data: bytes, size: int) -> bytes:
    import pyarrow as pa  # noqa: PLC0415
    return pa.decompress(data, decompressed_size=size, codec=codec.lower(), asbytes=True)


def fetch_ms(ref: dict, d: Path) -> dict:
    import pyarrow.parquet as pq  # noqa: PLC0415
    m = ref["ms"]
    f = RangeFile(MS_URL.format(split=m["split"], i=m["shard"], n=MS_SHARDS[m["split"]]))
    pf = pq.ParquetFile(f)
    rg = pf.metadata.row_group(0)
    cols = {rg.column(i).path_in_schema: rg.column(i) for i in range(rg.num_columns)}
    names = pf.read_row_group(0, columns=["name"]).column(0).to_pylist()
    if names[m["row"]] != ref["id"]:
        raise RuntimeError(f"MatSynth row mismatch {names[m['row']]} != {ref['id']}")
    got = {}
    # height skipped: its page is the biggest (~250 MB / shard) and the J1 checks read albedo / normal / roughness
    for name, col in (("albedo", "basecolor"), ("normal", "normal"), ("roughness", "roughness"),
                      ("metallic", "metallic")):
        cm = cols.get(f"{col}.bytes")
        if cm is None:
            continue
        data = _ms_read_value(f, cm, m["row"])
        if not data:
            continue
        im = Image.open(io.BytesIO(data))
        im.load()
        if name in ("albedo", "normal"):
            im = im.convert("RGB")
        elif im.mode not in ("L", "I;16", "I"):
            im = im.convert("L")
        got[name] = _resize_save(d, name, im)
    return {"maps": got, "download_bytes": f.nread}


def _load(d: Path, fn: str, gray=False) -> np.ndarray:
    im = Image.open(d / fn)
    if gray:
        if im.mode in ("I;16", "I"):
            return np.asarray(im, dtype=np.float32) / 65535.0
        return np.asarray(im.convert("L"), dtype=np.float32) / 255.0
    return np.asarray(im.convert("RGB"))


def normal_check(d: Path, maps: dict) -> dict:
    """OpenGL check: with height h(row, col), OpenGL n_y ~ +dh/drow and n_x ~ -dh/dcol (V up, rows down).
    Returns correlations on a 512 px downsample; convention = sign of corr_y (|corr| < .05 = undetermined)."""
    if "normal" not in maps:
        return {"normal_convention": "unchecked (no normal map)"}
    if "height" not in maps:
        return _normal_check_curl(d, maps)
    n = Image.open(d / maps["normal"]).convert("RGB").resize((512, 512), Image.BILINEAR)
    n = np.asarray(n, dtype=np.float32) / 127.5 - 1
    h = Image.open(d / maps["height"])
    h = np.asarray(h.convert("F") if h.mode not in ("I;16", "I") else h, dtype=np.float32)
    h = np.asarray(Image.fromarray(h, mode="F").resize((512, 512), Image.BILINEAR))
    gy = np.gradient(h, axis=0)
    gx = np.gradient(h, axis=1)

    def corr(a, b):
        a, b = a - a.mean(), b - b.mean()
        den = np.sqrt((a * a).sum() * (b * b).sum())
        return float((a * b).sum() / den) if den > 0 else 0.0
    cy, cx = corr(n[:, :, 1], gy), corr(n[:, :, 0], gx)
    disc = float(np.mean(np.sign(n[:, :, 1]) != np.sign(gy))[()]) if np.abs(gy).max() > 0 else None
    conv = "opengl" if cy > 0.05 else ("directx" if cy < -0.05 else "undetermined")
    out = {"normal_convention": conv, "normal_corr_y": round(cy, 3), "normal_corr_x": round(cx, 3),
           "normal_y_discordant": None if disc is None else round(disc, 3)}
    if conv == "undetermined":         # flat / unrelated height map: fall back to the integrability test
        out.update(_normal_check_curl(d, maps))
        out["normal_check"] = "integrability (height map uncorrelated)"
    return out


def _normal_check_curl(d: Path, maps: dict) -> dict:
    """No height map: integrability test. A height field's gradient is curl-free. OpenGL (gx = -n_x, g_row = +n_y)
    gives -d(n_x)/d(row) = d(n_y)/d(col); a DirectX map (n_y negated) gives +d(n_x)/d(row) = d(n_y)/d(col).
    corr(-dnx/drow, dny/dcol) > 0 = OpenGL."""
    n = Image.open(d / maps["normal"]).convert("RGB").resize((512, 512), Image.BILINEAR)
    n = np.asarray(n, dtype=np.float32) / 127.5 - 1
    a = -np.gradient(n[:, :, 0], axis=0)
    b = np.gradient(n[:, :, 1], axis=1)
    a, b = a - a.mean(), b - b.mean()
    den = float(np.sqrt((a * a).sum() * (b * b).sum()))
    c = float((a * b).sum() / den) if den > 0 else 0.0
    conv = "opengl" if c > 0.05 else ("directx" if c < -0.05 else "undetermined")
    return {"normal_convention": conv, "normal_curl_corr": round(c, 3), "normal_check": "integrability (no height)"}


def fetch_one(cat: str, ref: dict, force: bool = False) -> dict:
    d = REFS / cat / ref["id"]
    mp = d / "meta.json"
    if mp.exists() and not force:
        return json.loads(mp.read_text(encoding="utf-8"))
    d.mkdir(parents=True, exist_ok=True)
    fn = {"polyhaven": fetch_ph, "ambientcg": fetch_acg, "matsynth": fetch_ms}[ref["source"]]
    res = fn(ref, d)
    maps = {k: v for k, v in res["maps"].items() if not k.startswith("_")}
    if "albedo" not in maps or "normal" not in maps:
        raise RuntimeError(f"{ref['id']}: missing albedo / normal ({list(maps)})")
    with Image.open(d / maps["albedo"]) as im:
        size = im.size
    nc = normal_check(d, maps)
    flipped = bool(res["maps"].get("_dx_converted"))
    if nc.get("normal_convention") == "directx":
        im = np.asarray(Image.open(d / maps["normal"]).convert("RGB")).copy()
        im[:, :, 1] = 255 - im[:, :, 1]
        (d / maps["normal"]).unlink()
        Image.fromarray(im).save(d / "normal.png")
        maps["normal"] = "normal.png"
        flipped = not flipped
        nc = normal_check(d, maps)
    meta = {"id": ref["id"], "category": cat, "cls": CAT_CLS[cat], "source": ref["source"], "licence": "CC0 1.0",
            "url": ref["url"], "title": ref.get("title"), "authors": ref.get("authors") or [],
            "src_category": ref.get("src_category"), "method": ref.get("method"),
            "tile_m": ref["dims_m"], "tile_m_estimated": ref["dims_m"] is None,
            "tile_m_method": "stated by source" if ref["dims_m"] else None,
            "px": list(size), "maps": maps, "normal_flipped_g": flipped, **nc,
            "fetched": time.strftime("%Y-%m-%d")}
    if ref["source"] == "matsynth":
        meta["matsynth"] = ref["ms"]
        meta["download_bytes"] = res.get("download_bytes")
    if "source_info" in res:
        meta["source_info"] = res["source_info"]
    _wjson(mp, meta)
    return meta


def cmd_fetch(args) -> None:
    jobs = []
    for cat in _cats(args):
        for ref in plan(cat):
            jobs.append((cat, ref))
    print(f"[refs] fetching {len(jobs)} references with {args.jobs} worker(s)")
    fails = []
    with ThreadPoolExecutor(args.jobs) as ex:
        futs = {ex.submit(fetch_one, c, r, args.force): (c, r["id"]) for c, r in jobs}
        for k, fu in enumerate(as_completed(futs)):
            c, rid = futs[fu]
            try:
                m = fu.result()
                print(f"[refs] {k + 1}/{len(jobs)} {c}/{rid} {m['source']} maps={sorted(m['maps'])} "
                      f"{m.get('normal_convention')}", flush=True)
            except Exception as e:  # noqa: BLE001
                fails.append((c, rid, str(e)[:200]))
                print(f"[refs] FAIL {c}/{rid}: {e}", flush=True)
    if fails:
        _wjson(CACHE / "fetch_failures.json", fails)
    cmd_index(args)


# --------------------------------------------------------------------------------------------------------------
def cmd_index(_args) -> None:
    """index.json + tile_m estimates for refs whose source states no size."""
    metas = []
    for mp in sorted(REFS.glob("*/*/meta.json")):
        metas.append((mp, json.loads(mp.read_text(encoding="utf-8"))))
    stated = {}
    for _, m in metas:
        if not m["tile_m_estimated"] and m.get("tile_m"):
            stated.setdefault((m["category"], m["source"]), []).append(m["tile_m"])
            stated.setdefault((m["category"], "*"), []).append(m["tile_m"])
    for mp, m in metas:
        if not m["tile_m_estimated"]:
            continue
        same = stated.get((m["category"], m["source"]), [])
        anyc = stated.get((m["category"], "*"), [])
        if len(same) >= 2:
            m["tile_m"] = float(np.median(same))
            m["tile_m_method"] = (f"median stated size of {len(same)} same-source {m['category']} refs "
                                  f"({m['source']}); source states no size")
        elif len(anyc) >= 2:
            m["tile_m"] = float(np.median(anyc))
            m["tile_m_method"] = f"median stated size of {len(anyc)} {m['category']} refs (all sources)"
        else:
            m["tile_m"] = TILE_PRIOR[m["category"]]
            m["tile_m_method"] = "category prior (no ref of this category states its size)"
        _wjson(mp, m)
    idx = {"_doc": "C23 J1 reference materials (lane refs). Maps: albedo sRGB, normal OpenGL, others linear. "
                   "tile_m = physical tile width in metres (tile_m_estimated: see tile_m_method).",
           "categories": {}, "excluded_library_ids": sorted(library_ids().values()), "total_bytes": 0}
    for mp, m in metas:
        d = mp.parent
        b = sum(p.stat().st_size for p in d.iterdir() if p.is_file())
        idx["total_bytes"] += b
        c = idx["categories"].setdefault(m["category"], {"cls": m["cls"], "note": CAT_NOTE.get(m["category"], ""),
                                                         "refs": []})
        c["refs"].append({"id": m["id"], "dir": d.relative_to(REFS).as_posix(), "source": m["source"],
                          "tile_m": m["tile_m"], "tile_m_estimated": m["tile_m_estimated"],
                          "maps": sorted(m["maps"]), "normal_convention": m.get("normal_convention"), "bytes": b})
    for c in idx["categories"].values():
        c["n"] = len(c["refs"])
    _wjson(REFS / "index.json", idx)
    print(f"[refs] index.json: {len(metas)} refs in {len(idx['categories'])} categories, "
          f"{idx['total_bytes'] / 1e9:.2f} GB")
    for k, c in sorted(idx["categories"].items()):
        print(f"  {k:18s} {c['n']:2d}")


# --------------------------------------------------------------------------------------------------------------
# J2 object bases: Poly Haven models
MODEL_REFS = {
    "hydrant": [{"id": "fire_hydrant", "res": "4k"}],
    "ammo_crate_stack": [{"id": "wooden_military_crate", "res": "4k"}, {"id": "old_military_crate", "res": "4k"}],
}


def _fetch_file(url: str, dest: Path, md5: str | None) -> int:
    if dest.exists() and (md5 is None or hashlib.md5(dest.read_bytes()).hexdigest() == md5):
        return 0
    dest.parent.mkdir(parents=True, exist_ok=True)
    data = _get(url)
    if md5 and hashlib.md5(data).hexdigest() != md5:
        raise RuntimeError(f"md5 mismatch for {url}")
    dest.write_bytes(data)
    return len(data)


def cmd_models(_args) -> None:
    for asset, refs in MODEL_REFS.items():
        for ref in refs:
            rid = ref["id"]
            files = _json(f"https://api.polyhaven.com/files/{rid}")
            g = (files["gltf"].get(ref["res"]) or files["gltf"][sorted(files["gltf"])[-1]])["gltf"]
            d = MODELS / asset / "raw" / rid
            n = _fetch_file(g["url"], d / Path(g["url"]).name, g.get("md5"))
            for rel, inc in g.get("include", {}).items():
                n += _fetch_file(inc["url"], d / rel, inc.get("md5"))
            info = _json(f"https://api.polyhaven.com/info/{rid}")
            _wjson(d / "info.json", info)
            size = sum(p.stat().st_size for p in d.rglob("*") if p.is_file())
            print(f"[refs] model {asset}/{rid}: {n / 1e6:.1f} MB new, {size / 1e6:.1f} MB total, "
                  f"authors={list(info.get('authors', {}))}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["categories", "catalog", "plan", "fetch", "index", "models", "all"])
    ap.add_argument("--category")
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd in ("categories", "all"):
        cmd_categories(a)
    if a.cmd in ("catalog", "all"):
        cmd_catalog(a)
    if a.cmd == "plan":
        cmd_plan(a)
    if a.cmd in ("fetch", "all"):
        cmd_fetch(a)
    if a.cmd == "index":
        cmd_index(a)
    if a.cmd in ("models", "all"):
        cmd_models(a)
    return 0


if __name__ == "__main__":
    sys.exit(main())
