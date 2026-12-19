"""C23 bench renderer (contract C23, replaces the C21 bench: old code in assetgen/bench/legacy_c21/).

  python assetgen/bench/render.py hydrant --round 0            # our GLB -> assetgen/out/judge/hydrant/round_0/
  python assetgen/bench/render.py hydrant --force-new          # next free round number
  python assetgen/bench/render.py --ref <gltf|glb> --name fire_hydrant          # a CC0 reference, same code
  python assetgen/bench/render.py --ref <gltf> --name fire_hydrant --ladder     # J2 ladder of a reference
  python assetgen/bench/render.py hydrant --ladder                              # J2 ladder of our GLB (+ wear knob)
  python assetgen/bench/render.py --swatch paint_clean [--tint #8C2A22]         # library surface swatch + ladder
  python assetgen/bench/render.py --swatch assetgen/judge/refs/painted_metal/<id>   # reference material swatch
  options: --glb <path> (render this GLB as ours, e.g. a round's stored glb/<sha>.glb), --keep <regex> (reference
           objects to keep; default from assetgen/bench/refs.json), --workers N (parallel Blender processes for
           ladders, default 3), --out <dir> (parent folder instead of out/judge/<asset> | out/judge/ladder |
           out/judge/swatch: check.py), --no-ladder (swatch frames only), --knobs albedo,normal (subset of a
           ladder), --configs L0,knob_edge_0 (debug: only these ladder configs)
  An interrupted ladder / swatch resumes (configs with done.json are kept) when bench_hash + inputs are unchanged;
  otherwise it is refused, and --force-new renames the old folder to <name>@<hash8>_<time> (never deleted).

Round folder (append-only: an existing round is never overwritten; --force-new picks the next number):
  assetgen/out/judge/<asset>/round_<n>/
    bench.json      {bench_hash, settings, blender, glb_sha1, inputs, time, seconds, crop_m, crops}
    glb/<sha1>.glb  (+ <sha1>_masks.png/.json): the exact GLB rendered (ours; renders read this copy)
    whole.png (+ whole_n.png world normal, whole_mask.png coverage)   3/4 view, 1024 px, fills 90 %
    far.png         20 m, game vertical FOV 62 deg, eye 1.7 m, 1.8 m mannequin beside it (casts no shadow)
    crops/<view>_<i>.png, <view>_<i>_n.png, <view>_<i>_mask.png
                    views front, back, left, right, top34, low34; orthographic crops of FIXED physical width
                    (version.crop_width: 0.25 m under 1.5 m), every grid cell over the object with > 40 % coverage
                    (full coverage, no "most textured" pick). crops.json lists view, i, row, col, centre, m_per_px.
Ladder (J2): assetgen/out/judge/ladder/<base>/knob_<name>_<v>/ and L0..L10/, same file names as a round, ladder.json.
  ladder v2 knobs: albedo (resolution divisor 1 .. 64, geometric), detail (albedo lerped to its 1/64 low-pass, 0 =
  local mean colour), normal (strength), rough (variance), edge (softness: shading normal -> face normal), wear (mask
  contrast; ours with C22 masks only). L<k>: every knob at t_k = settings.rung_t[k] (albedo divisor 64^(1 - t_k),
  others t_k); t_k eased so DISTS to L10 falls evenly. knob_<name>_1 = copies of L10.
Swatch: assetgen/out/judge/swatch/<name>/ head.png (head-on, key along the view), rake.png (key 60 deg off the
  normal), head_n.png, + the swatch ladder (albedo, normal, rough) in knob_*/ and L*/.
Studio, knobs and treat-alike rules: assetgen/bench/bl_bench.py docstring. Settings + hash: assetgen/bench/version.py.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import version as V  # noqa: E402

ROOT = V.ROOT
OUT = ROOT / "assetgen" / "out" / "judge"
GEN = ROOT / "godot" / "assets" / "gen"
REFS_JSON = HERE / "refs.json"
STALL_S = int(os.environ.get("BENCH_STALL_S", "600"))


# ----------------------------------------------------------------------------- helpers
def fmt(v: float) -> str:
    return f"{v:g}"


def log(msg: str) -> None:
    print(f"[bench] {msg}", flush=True)


def find_glb(asset: str) -> Path:
    p = Path(asset)
    if p.suffix == ".glb" and p.exists():
        return p.resolve()
    refs = json.loads(REFS_JSON.read_text(encoding="utf-8"))["assets"] if REFS_JSON.exists() else {}
    if asset in refs:
        return ROOT / refs[asset]["glb"]
    hits = sorted(GEN.rglob(f"{asset}.glb"))
    if len(hits) != 1:
        raise SystemExit(f"[bench] cannot resolve asset '{asset}' to one GLB ({len(hits)} hits)")
    return hits[0]


def ref_defaults(name: str) -> dict:
    """keep / yaw / real size of a reference id from assetgen/bench/refs.json (C21 list, still the pilot refs)"""
    if REFS_JSON.exists():
        for a in json.loads(REFS_JSON.read_text(encoding="utf-8"))["assets"].values():
            for r in a["refs"]:
                if r["id"] == name:
                    return r
    return {}


def ref_files(path: Path) -> list[Path]:
    """the glTF and every file it references (buffers, textures); a GLB alone"""
    if path.suffix.lower() == ".glb":
        return [path]
    g = json.loads(path.read_text(encoding="utf-8"))
    uris = [b.get("uri") for b in g.get("buffers", [])] + [i.get("uri") for i in g.get("images", [])]
    return [path] + [path.parent / u for u in uris if u and not u.startswith("data:")]


def matlib_inputs() -> str:
    tex = GEN / "matlib" / "tex"
    files = [GEN / "matlib" / "matlib.json"] + sorted(p for p in tex.iterdir() if p.is_file()) if tex.exists() else []
    return V.tree_sha1(files)


def settings_from(a) -> dict:
    s = json.loads(json.dumps(V.SETTINGS))
    for k in ("res", "crop_res", "samples"):
        if getattr(a, k, None):
            s[k] = getattr(a, k)
    return s


def run_blender(jobs: list[dict], tmp: Path) -> list[dict]:
    """one Blender process per job, all in parallel; returns the reports"""
    procs = []
    for k, job in enumerate(jobs):
        jp = tmp / f"job_{k}.json"
        job["report_out"] = str(tmp / f"report_{k}.json")
        jp.write_text(json.dumps(job, indent=1), encoding="utf-8")
        lf = open(tmp / f"blender_{k}.log", "w", encoding="utf-8", errors="replace")
        procs.append((subprocess.Popen([V.BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "--python",
                                        str(HERE / "bl_bench.py"), "--", "--job", str(jp)],
                                       stdout=lf, stderr=subprocess.STDOUT, cwd=str(ROOT)), lf, k))
    # watchdog: a Blender whose log has not moved for STALL_S seconds is hung (seen on a GPU shared with many other
    # Blender processes): kill it, so the run fails fast and finished configs are kept (run_configs)
    live = {k for _, _, k in procs}
    while live:
        time.sleep(2)
        for p, lf, k in procs:
            if k not in live:
                continue
            if p.poll() is not None:
                live.discard(k)
                continue
            lp = tmp / f"blender_{k}.log"
            if time.time() - lp.stat().st_mtime > STALL_S:
                log(f"Blender job {k} stalled > {STALL_S} s: killed")
                p.kill()
                p.wait()
                live.discard(k)
    reps = []
    bad = []
    for p, lf, k in procs:
        p.wait()
        lf.close()
        rp = tmp / f"report_{k}.json"
        if p.returncode != 0 or not rp.exists():
            bad.append(str(tmp / f"blender_{k}.log"))
        else:
            reps.append(json.loads(rp.read_text(encoding="utf-8")))
    if bad:
        for b in bad:
            print(Path(b).read_text(encoding="utf-8", errors="replace")[-3000:])
        raise SystemExit(f"[bench] Blender failed, logs: {bad}")
    return reps


def split_normal_passes(d: Path) -> None:
    """<x>_nraw.png (RGBA: world normal, alpha = coverage) -> <x>_n.png (RGB over 0.5 grey) + <x>_mask.png (L)"""
    import numpy as np
    from PIL import Image
    for p in sorted(d.rglob("*_nraw.png")):
        a = np.asarray(Image.open(p).convert("RGBA")).astype(np.float32) / 255.0
        al = a[..., 3:4]
        rgb = a[..., :3] * al + 0.5 * (1 - al)
        stem = str(p)[:-len("_nraw.png")]
        Image.fromarray((rgb * 255 + 0.5).astype(np.uint8), "RGB").save(stem + "_n.png")
        Image.fromarray((al[..., 0] * 255 + 0.5).astype(np.uint8), "L").save(stem + "_mask.png")
        p.unlink()   # intermediate of this render, inside a temp folder


def write_crops_json(d: Path, report: dict) -> list[dict]:
    import numpy as np
    from PIL import Image
    crops = []
    for c in report["crops"]:
        c = dict(c)
        mp = d / "crops" / f"{c['view']}_{c['i']}_mask.png"
        if mp.exists():
            c["cover"] = round(float(np.asarray(Image.open(mp)).mean()) / 255.0, 3)
        c["file"] = f"crops/{c['view']}_{c['i']}.png"
        crops.append(c)
    (d / "crops.json").write_text(json.dumps({"crop_m": report["crop_m"], "crops": crops}, indent=1),
                                  encoding="utf-8")
    return crops


def base_size(base: dict, S: dict, tmp: Path) -> list[float]:
    """size of the base (Blender probe with 0 configs) to fix the crop width before the real jobs"""
    rep = run_blender([{"settings": S, "base": base, "crop_m": 1.0, "configs": [], "probe": True}], tmp)[0]
    return rep["size_m"]


def crop_cells(base: dict, S: dict, crop_m: float, tmp: Path) -> list[dict]:
    """the crop grid (deterministic from the base's geometry) without rendering anything"""
    return run_blender([{"settings": S, "base": base, "crop_m": crop_m, "configs": [], "probe": True}], tmp)[0]["crops"]


def next_round(base: Path) -> int:
    n = 0
    while (base / f"round_{n}").exists():
        n += 1
    return n


# ----------------------------------------------------------------------------- rounds (ours / reference)
def do_round(a, S) -> int:
    t0 = time.time()
    if a.ref:
        src = Path(a.ref).resolve()
        name = a.name or src.stem
        d = ref_defaults(name)
        base = {"kind": "ref", "path": str(src), "keep": a.keep if a.keep is not None else d.get("keep"),
                "yaw_deg": d.get("yaw_deg"), "real_size_m": d.get("real_size_m")}
        inputs = {"ref_path": src.relative_to(ROOT).as_posix() if src.is_relative_to(ROOT) else str(src),
                  "ref_sha1": V.tree_sha1(ref_files(src)), "keep": base["keep"]}
        asset = name
    else:
        asset = a.asset
        src = Path(a.glb).resolve() if a.glb else find_glb(asset)
        name = asset
    top = Path(a.out) if a.out else OUT / asset
    n = a.round if a.round is not None else next_round(top)
    if (top / f"round_{n}").exists():
        if not a.force_new:
            raise SystemExit(f"[bench] {top / f'round_{n}'} exists: rounds are never overwritten (--force-new picks "
                             f"round_{next_round(top)})")
        n = next_round(top)
    rd = top / f"round_{n}"
    work = top / f"_tmp_round_{n}_{os.getpid()}"
    work.mkdir(parents=True)
    tmp = Path(tempfile.mkdtemp(prefix=f"bench_{asset}_"))
    if not a.ref:
        sha = V.file_sha1(src)
        gd = work / "glb"
        gd.mkdir()
        shutil.copy2(src, gd / f"{sha}.glb")
        for ext in (".png", ".json"):
            m = src.with_name(src.stem + "_masks" + ext)
            if m.exists():
                shutil.copy2(m, gd / f"{sha}_masks{ext}")
        masks = (gd / f"{sha}_masks.png").exists()
        base = {"kind": "ours", "path": str(gd / f"{sha}.glb")}
        inputs = {"glb": src.relative_to(ROOT).as_posix() if src.is_relative_to(ROOT) else str(src), "glb_sha1": sha,
                  "masks_sha1": V.file_sha1(gd / f"{sha}_masks.png") if masks else None,
                  "matlib_sha1": matlib_inputs()}
    size = base_size(base, S, tmp)
    crop_m = a.crop_m or V.crop_width(max(size), S)
    job = {"settings": S, "base": base, "crop_m": crop_m, "configs": [{"name": "base", "out": str(work), "knobs": {}}]}
    rep = run_blender([job], tmp)[0]
    split_normal_passes(work)
    crops = write_crops_json(work, rep)
    secs = round(time.time() - t0, 1)
    bench = {"asset": asset, "kind": base["kind"], "round": n, "bench_hash": V.bench_hash(S), "settings": S,
             "blender": V.blender_version(), "code_sha1": V.code_sha1(),
             "glb_sha1": inputs.get("glb_sha1"), "inputs": inputs, "base": {k: v for k, v in base.items() if k != "path"},
             "time": time.strftime("%Y-%m-%d %H:%M:%S"), "seconds": secs, "size_m": rep["size_m"], "tris": rep["tris"],
             "crop_m": crop_m, "m_per_px": crop_m / S["crop_res"], "n_crops": len(crops),
             "materials": rep["materials"], "images": rep["images"]}
    (work / "bench.json").write_text(json.dumps(bench, indent=1), encoding="utf-8")
    if rd.exists():   # raced with another writer: keep both, never overwrite
        rd = top / f"round_{next_round(top)}"
    work.rename(rd)
    shutil.rmtree(tmp, ignore_errors=True)
    log(f"{asset} round {rd.name.split('_')[1]}: whole + far + {len(crops)} crops ({crop_m} m, "
        f"{crop_m / S['crop_res'] * 1000:.2f} mm/px) in {secs} s -> {rd.relative_to(ROOT).as_posix() if rd.is_relative_to(ROOT) else rd}")
    return 0


# ----------------------------------------------------------------------------- ladders
def ladder_configs(S, names: list[str]) -> tuple[list[dict], dict]:
    """(configs to render, copies {folder: source folder})"""
    K = S["knobs"]
    cfgs, copies = [], {}
    for k in range(S["rungs"]):
        f = float(S["rung_t"][k])
        kn = {}
        for nm in names:
            kn[nm] = round(float(S["albedo_max_div"]) ** (1 - f), 4) if nm == "albedo" else round(f, 4)
        cfgs.append({"name": f"L{k}", "knobs": kn})
    for nm in names:
        for v in K[nm]:
            folder = f"knob_{nm}_{fmt(v)}"
            if abs(v - 1) < 1e-9:
                copies[folder] = f"L{S['rungs'] - 1}"
            else:
                cfgs.append({"name": folder, "knobs": {nm: v}})
    return cfgs, copies


def prepare_dir(d: Path, meta: dict, force_new: bool) -> None:
    """ladder / swatch folders: resume if the same bench + inputs, else refuse (or move aside with --force-new)"""
    lj = d / "ladder.json"
    if lj.exists():
        old = json.loads(lj.read_text(encoding="utf-8"))
        same = old.get("bench_hash") == meta["bench_hash"] and old.get("inputs") == meta["inputs"]
        if not same:
            if not force_new:
                raise SystemExit(f"[bench] {d} was rendered with another bench / inputs (bench {old.get('bench_hash', '?')[:8]}"
                                 f"): pass --force-new to move it aside (never deleted)")
            aside = d.with_name(f"{d.name}@{old.get('bench_hash', 'x')[:8]}_{time.strftime('%Y%m%d%H%M%S')}")
            d.rename(aside)
            log(f"moved old {d.name} -> {aside.name}")
    elif d.exists() and any(d.iterdir()):
        if not force_new:
            raise SystemExit(f"[bench] {d} exists without ladder.json: --force-new moves it aside")
        d.rename(d.with_name(f"{d.name}@old_{time.strftime('%Y%m%d%H%M%S')}"))
    d.mkdir(parents=True, exist_ok=True)
    if not lj.exists():   # written now so an interrupted run resumes (same bench + inputs) instead of refusing
        lj.write_text(json.dumps(meta, indent=1), encoding="utf-8")


def run_configs(base: dict, S: dict, crop_m: float, cfgs: list[dict], d: Path, workers: int, swatch=None,
                grid=None) -> dict:
    todo = [c for c in cfgs if not (d / c["name"] / "done.json").exists()]
    if not todo:
        return {}
    tmp = Path(tempfile.mkdtemp(prefix="bench_ladder_"))
    stage = d / f"_tmp_{os.getpid()}"
    chunks = [todo[i::workers] for i in range(min(workers, len(todo)))]
    jobs = [{"settings": S, "base": base, "swatch": swatch, "crop_m": crop_m,
             "configs": [{"name": c["name"], "out": str(stage / c["name"]), "knobs": c["knobs"]} for c in ch]}
            for ch in chunks]
    failed = None
    try:
        reps = run_blender(jobs, tmp)
    except SystemExit as e:
        failed, reps = e, []
    times = {}
    for c in todo:   # promote every config Blender finished (it writes _cfg_done.json last), even after a failure
        sd = stage / c["name"]
        if not (sd / "_cfg_done.json").exists():
            continue
        times[c["name"]] = json.loads((sd / "_cfg_done.json").read_text(encoding="utf-8"))["seconds"]
        (sd / "_cfg_done.json").unlink()
        split_normal_passes(sd)
        if not swatch:
            write_crops_json(sd, {"crop_m": crop_m, "crops": grid})
        (sd / "done.json").write_text(json.dumps({"knobs": c["knobs"], "seconds": times.get(c["name"])}, indent=1),
                                      encoding="utf-8")
        dst = d / c["name"]
        if dst.exists():
            dst.rename(d / f"{c['name']}@partial_{time.strftime('%Y%m%d%H%M%S')}")
        sd.rename(dst)
    shutil.rmtree(stage, ignore_errors=True)   # this run's own staging folder (unfinished configs only)
    if failed is not None:
        raise SystemExit(f"{failed} ({len(times)} finished configs kept; rerun the same command to resume)")
    shutil.rmtree(tmp, ignore_errors=True)
    return {"report": reps[0], "times": times}


def do_ladder(a, S) -> int:
    t0 = time.time()
    tmp = Path(tempfile.mkdtemp(prefix="bench_probe_"))
    if a.ref:
        src = Path(a.ref).resolve()
        name = a.name or src.stem
        d0 = ref_defaults(name)
        base = {"kind": "ref", "path": str(src), "keep": a.keep if a.keep is not None else d0.get("keep"),
                "yaw_deg": d0.get("yaw_deg"), "real_size_m": d0.get("real_size_m")}
        inputs = {"ref_sha1": V.tree_sha1(ref_files(src)), "keep": base["keep"]}
        names = ["albedo", "detail", "normal", "rough", "edge"]
    else:
        src = Path(a.glb).resolve() if a.glb else find_glb(a.asset)
        name = a.name or a.asset
        sha = V.file_sha1(src)
        store = (Path(a.out) if a.out else OUT / "ladder") / name / "glb"
        masks = src.with_name(src.stem + "_masks.png")
        base = {"kind": "ours", "path": str(store / f"{sha}.glb")}
        inputs = {"glb_sha1": sha, "masks_sha1": V.file_sha1(masks) if masks.exists() else None,
                  "matlib_sha1": matlib_inputs()}
        names = ["albedo", "detail", "normal", "rough", "edge"] + (["wear"] if masks.exists() else [])
    if a.knobs:
        names = [n for n in names if n in a.knobs.split(",")]
    d = (Path(a.out) if a.out else OUT / "ladder") / name
    meta = {"base": name, "kind": base["kind"], "source": str(src.relative_to(ROOT).as_posix()
                                                              if src.is_relative_to(ROOT) else src),
            "bench_hash": V.bench_hash(S), "settings": S, "blender": V.blender_version(), "inputs": inputs,
            "knobs": names}
    prepare_dir(d, meta, a.force_new)
    if base["kind"] == "ours":   # the exact GLB (+ masks) the ladder renders, kept with it
        store.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, store / f"{sha}.glb")
        for ext in (".png", ".json"):
            m = src.with_name(src.stem + "_masks" + ext)
            if m.exists():
                shutil.copy2(m, store / f"{sha}_masks{ext}")
    size = base_size(base, S, tmp)
    crop_m = a.crop_m or V.crop_width(max(size), S)
    cfgs, copies = ladder_configs(S, names)
    if a.configs:
        cfgs, copies = [c for c in cfgs if c["name"] in a.configs.split(",")], {}
    grid = crop_cells(base, S, crop_m, tmp)
    r = run_configs(base, S, crop_m, cfgs, d, a.workers, grid=grid)
    for folder, srcf in copies.items():
        if not (d / folder / "done.json").exists():
            if (d / folder).exists():
                (d / folder).rename(d / f"{folder}@partial_{time.strftime('%Y%m%d%H%M%S')}")
            shutil.copytree(d / srcf, d / folder)
            (d / folder / "done.json").write_text(json.dumps({"copied_from": srcf}), encoding="utf-8")
    old = json.loads((d / "ladder.json").read_text(encoding="utf-8")) if (d / "ladder.json").exists() else {}
    times = dict(old.get("seconds_per_config", {}))
    times.update(r.get("times", {}))
    meta.update({"crop_m": crop_m, "m_per_px": crop_m / S["crop_res"], "size_m": size,
                 "rungs": {c["name"]: c["knobs"] for c in cfgs}, "copies": copies,
                 "seconds_per_config": times, "seconds_last_run": round(time.time() - t0, 1),
                 "time": time.strftime("%Y-%m-%d %H:%M:%S"),
                 "rung_rule": "ladder v2: L<k>: every knob at t = settings.rung_t[k] (albedo divisor 64^(1-t), detail / normal / rough / edge / wear = t); L10 = original"})
    (d / "ladder.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    shutil.rmtree(tmp, ignore_errors=True)
    log(f"ladder {name}: {len(cfgs)} configs ({len(r.get('times', {}))} rendered now) + {len(copies)} copies, "
        f"{a.workers} workers, {time.time() - t0:.0f} s -> {d.relative_to(ROOT).as_posix() if d.is_relative_to(ROOT) else d}")
    return 0


# ----------------------------------------------------------------------------- swatches
MAP_PAT = {"albedo": r"(albedo|basecolou?r|base_colou?r|diff|_col(or)?\b|_color)", "normal": r"(normal|nor_gl|_nrm)",
           "roughness": r"rough", "metallic": r"metal", "ao": r"(_ao\b|ambientocclusion|occlusion|_ao[._])"}


def ref_maps(d: Path) -> dict:
    files = [p for p in sorted(d.iterdir()) if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".tif", ".tiff", ".exr")]
    out = {}
    for k, pat in MAP_PAT.items():
        hits = [p for p in files if re.search(pat, p.stem, re.I)]
        if k == "normal":
            hits = sorted(hits, key=lambda p: (bool(re.search(r"dx", p.stem, re.I)), not re.search(r"gl", p.stem, re.I)))
        if k == "metallic":
            hits = [p for p in hits if not re.search(r"rough", p.stem, re.I)]
        if hits:
            out[k] = str(hits[0])
    return out


def do_swatch(a, S) -> int:
    t0 = time.time()
    arg = a.swatch
    p = Path(arg).resolve()
    if p.is_dir():
        meta = json.loads((p / "meta.json").read_text(encoding="utf-8")) if (p / "meta.json").exists() else {}
        if not meta.get("tile_m"):
            raise SystemExit(f"[bench] {p}/meta.json has no tile_m (physical size of one texture tile)")
        name = a.name or p.name
        maps = {k: str(p / v) for k, v in meta["maps"].items() if (p / v).exists()} if meta.get("maps") else ref_maps(p)
        if meta.get("normal_convention", "opengl") != "opengl":
            raise SystemExit(f"[bench] {p}: normal map is {meta['normal_convention']}, the swatch expects OpenGL (+Y)")
        sw = {"kind": "ref", "name": name, "tile_m": float(meta["tile_m"]), "maps": maps}
        inputs = {"ref_dir": p.resolve().relative_to(ROOT).as_posix() if p.resolve().is_relative_to(ROOT) else str(p),
                  "ref_sha1": V.tree_sha1([Path(x) for x in maps.values()]), "tile_m": sw["tile_m"]}
    else:
        v = arg.removeprefix("surf_")
        name = a.name or v
        sw = {"kind": "surf", "variant": v, "neutral": a.tint is None}
        if a.tint:
            h = a.tint.lstrip("#")
            sw["tint_srgb"] = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        inputs = {"variant": v, "tint": a.tint or "neutral", "matlib_sha1": matlib_inputs()}
    d = (Path(a.out) if a.out else OUT / "swatch") / name
    names = [] if a.no_ladder else ["albedo", "detail", "normal", "rough"]
    meta = {"swatch": name, "kind": sw["kind"], "bench_hash": V.bench_hash(S), "settings": S,
            "blender": V.blender_version(), "inputs": inputs, "knobs": names, "maps": sw.get("maps")}
    prepare_dir(d, meta, a.force_new)
    cfgs, copies = ladder_configs(S, names) if names else ([{"name": "L10", "knobs": {}}], {})
    r = run_configs({"kind": "swatch"}, S, 1.0, cfgs, d, a.workers, swatch=sw)
    for folder, srcf in copies.items():
        if not (d / folder / "done.json").exists():
            shutil.copytree(d / srcf, d / folder)
            (d / folder / "done.json").write_text(json.dumps({"copied_from": srcf}), encoding="utf-8")
    for f in ("head.png", "head_n.png", "head_mask.png", "rake.png"):   # the original swatch at the top level
        if (d / "L10" / f).exists():
            shutil.copy2(d / "L10" / f, d / f)
    meta.update({"rungs": {c["name"]: c["knobs"] for c in cfgs}, "copies": copies, "m_per_px": 1.0 / S["swatch_res"],
                 "seconds_per_config": (r or {}).get("times", {}), "seconds_last_run": round(time.time() - t0, 1),
                 "time": time.strftime("%Y-%m-%d %H:%M:%S")})
    (d / "ladder.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    log(f"swatch {name}: {len(cfgs)} configs in {time.time() - t0:.0f} s -> "
        f"{d.relative_to(ROOT).as_posix() if d.is_relative_to(ROOT) else d}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("asset", nargs="?")
    ap.add_argument("--round", type=int)
    ap.add_argument("--force-new", action="store_true")
    ap.add_argument("--glb")
    ap.add_argument("--ref")
    ap.add_argument("--name")
    ap.add_argument("--keep")
    ap.add_argument("--ladder", action="store_true")
    ap.add_argument("--knobs")
    ap.add_argument("--configs", help="ladder: render only these config names (debug), e.g. L0,knob_normal_0")
    ap.add_argument("--swatch")
    ap.add_argument("--tint")
    ap.add_argument("--no-ladder", action="store_true")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--out")
    ap.add_argument("--crop-m", type=float)
    ap.add_argument("--res", type=int)
    ap.add_argument("--crop-res", type=int)
    ap.add_argument("--samples", type=int)
    a = ap.parse_args(argv)
    S = settings_from(a)
    if a.swatch:
        return do_swatch(a, S)
    if not a.asset and not a.ref:
        ap.error("name an asset (our GLB), --ref <path> --name <id>, or --swatch <surf|dir>")
    if a.ladder:
        return do_ladder(a, S)
    return do_round(a, S)


if __name__ == "__main__":
    sys.exit(main())
