"""C23 bench self-check: the instrument is deterministic and versioned.

  python assetgen/bench/check.py [asset]      # default hydrant; ~1.5 min

Renders the asset's round twice into a temp folder and verifies:
  1. same file list; every PNG bit-identical or mean |diff| < 1/255 (and reports the max)
  2. bench_hash equal in both bench.json files and equal to version.bench_hash() now (stable across processes)
  3. an existing round is refused (never overwritten)
Exit 0 = pass. Nothing is written outside the temp folder.
"""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import render  # noqa: E402
import version as V  # noqa: E402


def main() -> int:
    asset = sys.argv[1] if len(sys.argv) > 1 else "hydrant"
    tmp = Path(tempfile.mkdtemp(prefix="bench_check_"))
    ok = True
    try:
        for k in ("a", "b"):
            render.main([asset, "--round", "0", "--out", str(tmp / k)])
        A, B = tmp / "a" / "round_0", tmp / "b" / "round_0"
        fa = sorted(p.relative_to(A).as_posix() for p in A.rglob("*.png"))
        fb = sorted(p.relative_to(B).as_posix() for p in B.rglob("*.png"))
        if fa != fb:
            print(f"[check] FAIL file lists differ: {set(fa) ^ set(fb)}")
            ok = False
        same = worst_mean = worst_max = 0.0
        worst = ""
        for f in fa:
            if f not in fb:
                continue
            x = np.asarray(Image.open(A / f), dtype=np.int16)
            y = np.asarray(Image.open(B / f), dtype=np.int16)
            d = np.abs(x - y)
            same += float(d.max() == 0)
            if d.mean() > worst_mean:
                worst_mean, worst = float(d.mean()), f
            worst_max = max(worst_max, float(d.max()))
        print(f"[check] {len(fa)} PNGs: {int(same)} bit-identical; worst mean |diff| {worst_mean:.4f}/255 ({worst or '-'}),"
              f" max {worst_max:.0f}/255")
        if worst_mean >= 1.0:
            print("[check] FAIL renders differ by >= 1/255 mean")
            ok = False
        ha = json.loads((A / "bench.json").read_text(encoding="utf-8"))["bench_hash"]
        hb = json.loads((B / "bench.json").read_text(encoding="utf-8"))["bench_hash"]
        now = V.bench_hash()
        print(f"[check] bench_hash {ha[:12]} / {hb[:12]} / now {now[:12]}")
        if not (ha == hb == now):
            print("[check] FAIL bench_hash unstable")
            ok = False
        try:
            render.main([asset, "--round", "0", "--out", str(tmp / "a")])
            print("[check] FAIL an existing round was not refused")
            ok = False
        except SystemExit as e:
            print(f"[check] existing round refused: {str(e)[:90]}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("[check] PASS" if ok else "[check] FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
