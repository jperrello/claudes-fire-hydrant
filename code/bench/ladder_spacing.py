"""J2 ladder spacing: DISTS (assetgen.judge.metrics, VGG16 when torch is present) between ladder rungs on the crops.

  python assetgen/bench/ladder_spacing.py <ladder_dir> [--noise <dir>] [--images 24] [--fit]

  <ladder_dir>  a bench ladder (L0..L10/), e.g. assetgen/out/judge/ladder/fire_hydrant
  --noise       a second render of the same ladder's L10 (another --out of `render.py ... --ladder --configs L10`):
                rung-vs-itself re-render noise = DISTS(L10, L10') on the same crops
  --fit         print the rung_t that makes DISTS(L_k, L10) fall linearly (inverse interpolation of the measured
                curve over the current rung_t), to paste into version.SETTINGS["rung_t"]
Images: whole.png + an evenly spaced subset of crops (RGB only). Per pair the median over images is reported.
Writes <ladder_dir>/spacing.json.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from assetgen.judge.metrics import dists_iqa as D  # noqa: E402
from assetgen.judge.metrics.core import load_image  # noqa: E402


def pick(d: Path, n: int) -> list[str]:
    cj = json.loads((d / "crops.json").read_text(encoding="utf-8"))["crops"]
    names = [c["file"] for c in cj]
    if len(names) > n:
        names = [names[i] for i in np.linspace(0, len(names) - 1, n).round().astype(int)]
    return ["whole.png"] + names


def dist(a: Path, b: Path, names: list[str]) -> float:
    return float(np.median([D.dists(load_image(b / f), load_image(a / f))["D"] for f in names]))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("ladder")
    ap.add_argument("--noise")
    ap.add_argument("--images", type=int, default=24)
    ap.add_argument("--fit", action="store_true")
    a = ap.parse_args(argv)
    lad = Path(a.ladder)
    meta = json.loads((lad / "ladder.json").read_text(encoding="utf-8"))
    n = meta["settings"]["rungs"]
    t = meta["settings"]["rung_t"]
    R = [lad / f"L{k}" for k in range(n)]
    names = pick(R[-1], a.images)
    top = [dist(R[k], R[-1], names) for k in range(n)]
    adj2 = [dist(R[k], R[k + 2], names) for k in range(n - 2)]
    adj1 = [dist(R[k], R[k + 1], names) for k in range(n - 1)]
    noise = dist(Path(a.noise), R[-1], names) if a.noise else None
    out = {"backend": D.backend(), "images": len(names), "rung_t": t, "to_top": top, "two_apart": adj2,
           "one_apart": adj1, "noise": noise,
           "monotone_to_top": all(top[k] > top[k + 1] for k in range(n - 1)),
           "min_two_apart_over_noise": (min(adj2) / noise) if noise else None}
    print(f"backend {out['backend']}, {len(names)} images (median DISTS)")
    print("rung   t      D(Lk,L10)  D(Lk,Lk+1)  D(Lk,Lk+2)")
    for k in range(n):
        print(f"L{k:<4} {t[k]:.3f}  {top[k]:.4f}     {adj1[k] if k < n - 1 else float('nan'):.4f}      "
              f"{adj2[k] if k < n - 2 else float('nan'):.4f}")
    if noise is not None:
        print(f"re-render noise D(L10, L10') = {noise:.5f}; min two-apart / noise = {out['min_two_apart_over_noise']:.1f}")
    print(f"monotone to top: {out['monotone_to_top']}")
    if a.fit:
        P = np.array(top)
        target = np.linspace(P[0], 0.0, n)
        # P decreases with t: interpolate t(P) on the measured (P, t), monotone-enforced
        Pm = np.minimum.accumulate(P)
        order = np.argsort(Pm)
        tt = np.interp(target, Pm[order], np.array(t)[order])
        tt[0], tt[-1] = 0.0, 1.0
        out["fit_rung_t"] = [round(float(x), 3) for x in tt]
        print("fit rung_t:", out["fit_rung_t"])
    (lad / "spacing.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
