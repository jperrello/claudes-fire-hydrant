"""C21 bench: download the professional CC0 reference models listed in assetgen/bench/refs.json.

  python assetgen/bench/fetch_refs.py            # everything missing
  python assetgen/bench/fetch_refs.py hydrant    # one pilot asset

Poly Haven: the public API (https://api.polyhaven.com/files/<id>) gives the glTF and its texture includes with md5s.
Files land in assetgen/reference/<asset>/raw/<id>/ (git-ignored; the README next to raw/ records source, id, licence).
Existing files with the right md5 are skipped. Downloaded files are data only: nothing in them is executed.
"""
from __future__ import annotations

import hashlib
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REFS = json.loads((ROOT / "assetgen" / "bench" / "refs.json").read_text(encoding="utf-8"))
REF_DIR = ROOT / "assetgen" / "reference"
UA = {"User-Agent": "game2-bench/1.0 (asset reference fetch)"}


def _get(url: str) -> bytes:
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
        return r.read()


def _md5(p: Path) -> str:
    h = hashlib.md5()
    with open(p, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def _fetch(url: str, dest: Path, md5: str | None) -> bool:
    if dest.exists() and (md5 is None or _md5(dest) == md5):
        return False
    dest.parent.mkdir(parents=True, exist_ok=True)
    data = _get(url)
    if md5 and hashlib.md5(data).hexdigest() != md5:
        raise RuntimeError(f"md5 mismatch for {url}")
    dest.write_bytes(data)
    return True


def gltf_path(asset: str, ref: dict) -> Path:
    """Local glTF of a reference (after fetching)."""
    d = REF_DIR / asset / "raw" / ref["id"]
    hits = sorted(d.glob("*.gltf")) + sorted(d.glob("*.glb"))
    return hits[0] if hits else d / f"{ref['id']}_{ref.get('res', '4k')}.gltf"


def fetch_polyhaven(asset: str, ref: dict) -> Path:
    rid, res = ref["id"], ref.get("res", "4k")
    files = json.loads(_get(f"https://api.polyhaven.com/files/{rid}"))
    g = files["gltf"].get(res) or files["gltf"][sorted(files["gltf"])[-1]]
    g = g["gltf"]
    d = REF_DIR / asset / "raw" / rid
    main = d / Path(g["url"]).name
    n = int(_fetch(g["url"], main, g.get("md5")))
    for rel, inc in g.get("include", {}).items():
        n += _fetch(inc["url"], d / rel, inc.get("md5"))
    info = json.loads(_get(f"https://api.polyhaven.com/info/{rid}"))
    (d / "info.json").write_text(json.dumps(info, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"[fetch] {asset}/{rid} {res}: {n} file(s) downloaded -> {main.relative_to(ROOT).as_posix()}")
    return main


def main() -> int:
    want = sys.argv[1:] or list(REFS["assets"])
    for asset in want:
        for ref in REFS["assets"][asset]["refs"]:
            if ref["source"] != "polyhaven":
                print(f"[fetch] {asset}/{ref['id']}: source {ref['source']} is manual, see the README")
                continue
            fetch_polyhaven(asset, ref)
    return 0


if __name__ == "__main__":
    sys.exit(main())
