"""C16 review views: every generated GLB -> one contact sheet assetgen/out/views/<family>/<asset>.png.

  python assetgen/render/views.py --all                 # stale GLBs only (GLB newer than its sheet, or no sheet)
  python assetgen/render/views.py --all --force         # everything
  python assetgen/render/views.py godot/assets/gen/props/cone.glb [more.glb ...]
  options: --jobs N (parallel Blender processes, default 3)  --res PX (panel size, default 384)  --dry (list only)

Sheet: a header (family/asset, Godot size x/y/z in m, tris, materials) over a 3 x 2 grid of panels
front, back, left / right, three_quarter, top. A blue 1.8 m mannequin stands screen-left in every panel (left out
of the 3/4 close-up of assets under 1 m). Library textures (C12) are shown: see render_views.py.
Also writes <asset>.json next to the sheet (stats from Blender: tris, size, materials) and
assetgen/out/views/index.json (every sheet's stats). Assets live in godot/assets/gen/<family>/**.glb (matlib/ skipped);
the asset id is "<family>/<path under the family without .glb>" (nested dirs joined with "__").
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GEN = ROOT / "godot" / "assets" / "gen"
OUT = ROOT / "assetgen" / "out" / "views"
BLENDER = os.environ.get("BLENDER", r"C:\Program Files\Blender Foundation\Blender 5.1\blender.exe")
SCRIPT = Path(__file__).resolve().parent / "render_views.py"
VIEWS = ("front", "back", "left", "right", "three_quarter", "top")
SKIP_FAMILIES = {"matlib"}


def asset_id(glb: Path) -> str:
    rel = glb.resolve().relative_to(GEN.resolve())
    fam = rel.parts[0]
    rest = "__".join(rel.parts[1:])
    return f"{fam}/{rest[:-4]}"


def all_glbs(gen: Path = GEN) -> list[Path]:
    out = []
    for p in sorted(gen.rglob("*.glb")):
        rel = p.relative_to(gen)
        if len(rel.parts) < 2 or rel.parts[0] in SKIP_FAMILIES:
            continue
        out.append(p)
    return out


def sheet_path(aid: str, out: Path = OUT) -> Path:
    return out / (aid + ".png")


def stale(glb: Path, out: Path = OUT) -> bool:
    s = sheet_path(asset_id(glb), out)
    return not s.exists() or s.stat().st_mtime < glb.stat().st_mtime


# ----------------------------------------------------------------------------- compose
def _font(px: int):
    from PIL import ImageFont
    for f in ("arialbd.ttf", "arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(f, px)
        except OSError:
            continue
    return ImageFont.load_default()


def compose(aid: str, pdir: Path, res: int, out: Path = OUT) -> dict | None:
    from PIL import Image, ImageDraw
    st = json.loads((pdir / "stats.json").read_text(encoding="utf-8"))
    if "error" in st:
        return st
    head = 58
    sheet = Image.new("RGB", (res * 3, res * 2 + head), (24, 26, 30))
    d = ImageDraw.Draw(sheet)
    f1, f2, f3 = _font(22), _font(15), _font(14)
    sx, sy, sz = st["size"]
    d.text((10, 6), aid, fill=(240, 240, 240), font=f1)
    d.text((10, 34), f"size x {sx:.2f}  y {sy:.2f}  z {sz:.2f} m   tris {st['tris']}   "
                     f"materials: {', '.join(st['materials'])}", fill=(190, 200, 210), font=f2)
    d.text((res * 3 - 205, 10), "blue figure = 1.8 m", fill=(120, 160, 255), font=f2)
    for i, v in enumerate(VIEWS):
        im = Image.open(pdir / f"{v}.png").convert("RGB")
        if im.size != (res, res):
            im = im.resize((res, res))
        x, y = (i % 3) * res, head + (i // 3) * res
        sheet.paste(im, (x, y))
        d.rectangle([x + 4, y + 4, x + 12 + int(d.textlength(v, font=f3)), y + 24], fill=(0, 0, 0))
        d.text((x + 8, y + 6), v, fill=(255, 255, 255), font=f3)
    for i in range(1, 3):
        d.line([(i * res, head), (i * res, head + 2 * res)], fill=(10, 10, 10), width=2)
    d.line([(0, head + res), (3 * res, head + res)], fill=(10, 10, 10), width=2)
    sp = sheet_path(aid, out)
    sp.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(sp, optimize=True)
    st["sheet"] = _rel(sp)
    st["glb"] = _rel(Path(st["glb"]))
    (sp.with_suffix(".json")).write_text(json.dumps(st, indent=1), encoding="utf-8")
    return st


def _rel(p: Path) -> str:
    """repo-relative posix path (absolute when outside the repo, e.g. a scratch --out)"""
    try:
        return str(p.resolve().relative_to(ROOT)).replace("\\", "/")
    except ValueError:
        return str(p.resolve()).replace("\\", "/")


def write_index(out: Path = OUT) -> dict:
    idx = {}
    for j in sorted(out.rglob("*.json")):
        if j.name == "index.json":
            continue
        rel = j.relative_to(out).with_suffix("")
        aid = "/".join(rel.parts)
        try:
            idx[aid] = json.loads(j.read_text(encoding="utf-8"))
        except ValueError:
            continue
    (out / "index.json").write_text(json.dumps(idx, indent=1), encoding="utf-8")
    return idx


# ----------------------------------------------------------------------------- render
def render(glbs: list[Path], jobs: int = 3, res: int = 384, out: Path = OUT, verbose: bool = True) -> list[str]:
    """Render + compose sheets for `glbs`. Returns the asset ids that failed."""
    if not glbs:
        return []
    tmp = Path(tempfile.mkdtemp(prefix="views_"))
    items = [(g, asset_id(g), tmp / asset_id(g).replace("/", "__")) for g in glbs]
    jobs = max(1, min(jobs, len(items)))
    chunks = [items[i::jobs] for i in range(jobs)]
    procs = []
    t0 = time.time()
    for k, ch in enumerate(chunks):
        lf = tmp / f"jobs_{k}.txt"
        lf.write_text("".join(f"{g.resolve()}\t{p}\n" for g, _, p in ch), encoding="utf-8")
        log = open(tmp / f"log_{k}.txt", "w", encoding="utf-8", errors="replace")
        procs.append((subprocess.Popen([BLENDER, "-b", "--factory-startup", "--python", str(SCRIPT), "--",
                                        "--list", str(lf), "--res", str(res)],
                                       stdout=log, stderr=subprocess.STDOUT, cwd=ROOT), log))
    for p, log in procs:
        p.wait()
        log.close()
    failed = []
    for g, aid, pdir in items:
        ok = (pdir / "stats.json").exists() and all((pdir / f"{v}.png").exists() for v in VIEWS)
        st = compose(aid, pdir, res, out) if ok else None
        if not ok or st is None or "error" in st:
            failed.append(aid)
            if verbose:
                print(f"[views] FAILED {aid}: {st.get('error') if st else 'no panels'}")
    if failed and verbose:
        print("[views] Blender logs kept in", tmp)
    else:
        shutil.rmtree(tmp, ignore_errors=True)
    write_index(out)
    if verbose:
        print(f"[views] {len(items) - len(failed)}/{len(items)} sheets in {time.time() - t0:.0f} s "
              f"({jobs} Blender processes) -> {out}")
    return failed


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("glbs", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--res", type=int, default=384)
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--out", default=str(OUT), help="sheet root (default assetgen/out/views; use a scratch dir to "
                                                    "try a renderer change without touching the review sheets)")
    a = ap.parse_args()
    glbs = all_glbs() if a.all else [Path(g).resolve() for g in a.glbs]
    if not a.force:
        glbs = [g for g in glbs if stale(g, Path(a.out))]
    print(f"[views] {len(glbs)} GLB(s) to render")
    if a.dry:
        for g in glbs:
            print("  ", asset_id(g))
        return 0
    return 1 if render(glbs, a.jobs, a.res, Path(a.out)) else 0


if __name__ == "__main__":
    sys.exit(main())
