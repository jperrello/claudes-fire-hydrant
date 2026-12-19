"""M-SE before / after review pairs: the snapshot sheets vs the current sheets, side by side.

  python assetgen/render/compare.py                    # every asset with a before or an after sheet
  python assetgen/render/compare.py props/cone ugprops/crystal_mass
  options: --before DIR (default assetgen/out/views_before_mse)  --after DIR (default assetgen/out/views)
           --out DIR (default assetgen/out/views_compare)  --changed (only assets whose after sheet is newer)

Writes, per asset id "<family>/<asset>":
  <out>/<family>/<asset>.png       both six-view sheets side by side, labelled BEFORE (left) / AFTER (right)
  <out>/<family>/<asset>_34.png    just the three-quarter panels, side by side, 1.5x
  <out>/index.json                 {"changed": [ids whose after sheet is newer than the snapshot sheet], "new": [...],
                                    "removed": [...], "assets": {id: {before, after, pair, pair_34, changed}}}
Sheets are views.py contact sheets: a header over a 3 x 2 grid of square panels (three_quarter = row 2, col 2), so
the panel size is width / 3 and the header height - 2 x panel. The before snapshot is read-only.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BEFORE = ROOT / "assetgen" / "out" / "views_before_mse"
AFTER = ROOT / "assetgen" / "out" / "views"
OUT = ROOT / "assetgen" / "out" / "views_compare"
GAP = 12
BAR = 40
SCALE_34 = 1.5
COL_BEFORE = (200, 90, 70)
COL_AFTER = (70, 170, 100)


def _font(px: int):
    from PIL import ImageFont
    for f in ("arialbd.ttf", "arial.ttf", "DejaVuSans-Bold.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(f, px)
        except OSError:
            continue
    return ImageFont.load_default()


def ids(root: Path) -> set[str]:
    return {"/".join(p.relative_to(root).with_suffix("").parts) for p in root.rglob("*.png")}


def _placeholder(size: tuple[int, int], text: str):
    from PIL import Image, ImageDraw
    im = Image.new("RGB", size, (40, 42, 48))
    d = ImageDraw.Draw(im)
    f = _font(28)
    w = d.textlength(text, font=f)
    d.text(((size[0] - w) / 2, size[1] / 2 - 14), text, fill=(200, 200, 200), font=f)
    return im


def three_quarter(sheet):
    """the three_quarter panel of a views.py sheet"""
    res = sheet.width // 3
    head = sheet.height - 2 * res
    return sheet.crop((res, head + res, 2 * res, head + 2 * res))


def side_by_side(left, right, title: str, labels=("BEFORE", "AFTER")):
    from PIL import Image, ImageDraw
    h = max(left.height, right.height)
    w = left.width + GAP + right.width
    im = Image.new("RGB", (w, h + BAR), (14, 15, 18))
    im.paste(left, (0, BAR))
    im.paste(right, (left.width + GAP, BAR))
    d = ImageDraw.Draw(im)
    f, ft = _font(26), _font(18)
    for x0, x1, lab, col in ((0, left.width, labels[0], COL_BEFORE),
                             (left.width + GAP, w, labels[1], COL_AFTER)):
        d.rectangle([x0, 0, x1, BAR - 4], fill=col)
        d.text((x0 + 10, 5), lab, fill=(255, 255, 255), font=f)
    tw = d.textlength(title, font=ft)
    d.text((w - tw - 12, 10), title, fill=(255, 255, 255), font=ft)
    return im


def compare(aid: str, before: Path = BEFORE, after: Path = AFTER, out: Path = OUT) -> dict:
    from PIL import Image
    b, a = before / (aid + ".png"), after / (aid + ".png")
    bi = Image.open(b).convert("RGB") if b.exists() else None
    ai = Image.open(a).convert("RGB") if a.exists() else None
    ref = ai or bi
    left = bi or _placeholder(ref.size, "no sheet before M-SE")
    right = ai or _placeholder(ref.size, "no sheet (removed?)")
    dst = out / (aid + ".png")
    dst.parent.mkdir(parents=True, exist_ok=True)
    side_by_side(left, right, aid).save(dst, compress_level=3)
    lq = three_quarter(bi) if bi else None
    rq = three_quarter(ai) if ai else None
    rq0 = rq or lq
    sz = (int(rq0.width * SCALE_34), int(rq0.height * SCALE_34))
    lq = lq.resize(sz, Image.LANCZOS) if lq else _placeholder(sz, "no sheet before M-SE")
    rq = rq.resize(sz, Image.LANCZOS) if rq else _placeholder(sz, "no sheet")
    d34 = out / (aid + "_34.png")
    side_by_side(lq, rq, aid + "  three_quarter").save(d34, compress_level=3)
    changed = bool(bi and ai and a.stat().st_mtime > b.stat().st_mtime)
    return {"before": b.relative_to(ROOT).as_posix() if bi else None,
            "after": a.relative_to(ROOT).as_posix() if ai else None,
            "pair": dst.relative_to(ROOT).as_posix(), "pair_34": d34.relative_to(ROOT).as_posix(),
            "changed": changed}


def run(sel: list[str] | None = None, before: Path = BEFORE, after: Path = AFTER, out: Path = OUT,
        only_changed: bool = False) -> dict:
    bset, aset = ids(before), ids(after)
    todo = sorted(sel) if sel else sorted(bset | aset)
    if only_changed:
        todo = [i for i in todo if i in bset and i in aset
                and (after / (i + ".png")).stat().st_mtime > (before / (i + ".png")).stat().st_mtime]
    idxp = out / "index.json"
    try:
        idx = json.loads(idxp.read_text(encoding="utf-8")) if idxp.exists() else {}
    except ValueError:
        idx = {}
    assets = idx.get("assets", {})
    for i in todo:
        assets[i] = compare(i, before, after, out)
    assets = {k: v for k, v in assets.items() if k in bset or k in aset}
    idx = {"before": before.relative_to(ROOT).as_posix(), "after": after.relative_to(ROOT).as_posix(),
           "changed": sorted(k for k, v in assets.items() if v["changed"]),
           "new": sorted(aset - bset), "removed": sorted(bset - aset), "assets": dict(sorted(assets.items()))}
    out.mkdir(parents=True, exist_ok=True)
    idxp.write_text(json.dumps(idx, indent=1), encoding="utf-8")
    return idx


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--before", default=str(BEFORE))
    ap.add_argument("--after", default=str(AFTER))
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--changed", action="store_true")
    a = ap.parse_args()
    idx = run(a.ids or None, Path(a.before), Path(a.after), Path(a.out), a.changed)
    print(f"[compare] {len(idx['assets'])} pairs -> {Path(a.out)}; changed since the snapshot: {len(idx['changed'])}, "
          f"new: {len(idx['new'])}, removed: {len(idx['removed'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
