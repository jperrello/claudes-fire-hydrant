"""J3 blind pair sets (contract C23): ours vs every ladder rung, both orders, + reliability controls.

  python -m assetgen.judge.pairwise.make hydrant --round 0 [--base fire_hydrant] [--crops 4] [--max-per-set 60]
                                                  [--seed N] [--knobs] [--panel 768] [--force]

Reads lane bench's layout: assetgen/out/judge/<asset>/round_<n>/{crops/<view>_<i>.png (+ _n.png), whole.png, far.png,
bench.json} and assetgen/out/judge/ladder/<base>/L<k>/ (same names, in crops/ or at the top). Writes
round_<n>/pairs/set_<tok>/{pairs.json, <img>.png} (one fresh critic per set, <= --max-per-set images each) and the
hidden round_<n>/pairs/key.json.

Static plan, one critic pass, no adaptive bracket:
  ours  : ours vs L0..L10 on framings {whole, far, K crops round-robin over the views}, each pair in both orders.
  ladder: 6 rung pairs 2 apart, both orders            -> ladder-order accuracy (>= 5/6, paper_3d-defectbench.md req. 5)
  far   : 4 rung pairs >= 4 apart, both orders         -> position consistency (>= 0.8, paper_judging-the-judges.md req. 4)
  rep   : 12 fixed rung pairs, one order, 3 identical copies -> repetition stability (>= 0.85, ibid. req. 2)
  knob  : (--knobs) ours vs every knob_<name>_<v> on whole + 2 crops, both orders -> per-knob diagnosis.
Both orders / all repeats of a pair go to the same set, shuffled so copies are never adjacent.

Validated ladder (ladder/<base>/valid.json from `python -m assetgen.judge.pairwise.ladder score <base>`): when present
the plan uses it (refused if its status is not `valid` or its bench hash is stale; --raw-ladder skips it):
  ours  : vs the representative rung of every VALID level only.
  ladder: 6 level pairs >= 2 levels apart, each on a framing the validation showed separates them (never far).
  far   : 4 widest level pairs; rep: 12 adjacent / 2-apart level pairs x 3. key.json carries the valid snapshot.
"""
from __future__ import annotations

import argparse
import math
import secrets
import sys
import time
from pathlib import Path

import numpy as np

from .common import OUT, N_RUNGS, bench_hash_of, compose, prompt_hash, read_json, rung, write_json

LADDER_PAIRS = [(2, 0), (4, 2), (6, 4), (8, 6), (10, 8), (5, 3)]          # 2 apart, higher first
FAR_PAIRS = [(10, 0), (5, 1), (8, 3), (10, 6)]                            # >= 4 apart
REP_PAIRS = [(1, 0), (3, 2), (5, 4), (7, 6), (9, 8), (10, 9),             # 12 fixed close pairs
             (2, 0), (5, 3), (7, 5), (10, 8), (4, 1), (9, 6)]
REPEATS = 3


class MakeError(RuntimeError):
    pass


def find_img(d: Path, name: str) -> tuple[Path | None, Path | None]:
    """(rgb, normal) for framing `name` (whole / far / crop stem) in folder d (crops/ first, then top level)."""
    for sub in (d / "crops", d):
        p = sub / f"{name}.png"
        if p.exists():
            n = sub / f"{name}_n.png"
            return p, (n if n.exists() else None)
    return None, None


def resolve_base(rd: Path, out_root: Path, base: str | None) -> str:
    if base:
        return base
    b = read_json(rd / "bench.json", {}) or {}
    for k in ("ladder_base", "base"):
        if isinstance(b.get(k), str):
            return b[k]
    lad = out_root / "ladder"
    cands = sorted(p.name for p in lad.iterdir() if p.is_dir()) if lad.exists() else []
    if len(cands) == 1:
        return cands[0]
    raise MakeError(f"ladder base ambiguous ({cands or 'none'}): pass --base")


def sample_crops(names: list[str], k: int, rng) -> list[str]:
    """K crops spread over all views: round-robin over views (shuffled), random crop within each view."""
    by: dict[str, list[str]] = {}
    for n in sorted(names):
        by.setdefault(n.rsplit("_", 1)[0] if "_" in n else n, []).append(n)
    views = sorted(by)
    rng.shuffle(views)
    for v in views:
        rng.shuffle(by[v])
    out = []
    while len(out) < k and any(by.values()):
        for v in views:
            if by[v] and len(out) < k:
                out.append(by[v].pop())
    return out


def interleave(units: list[list[tuple]], rng, gap: int = 3) -> list[tuple]:
    """Flatten groups of images into one sequence; images of the same group never within `gap` of each other when
    avoidable."""
    pool = [img for u in units for img in u]
    order = list(rng.permutation(len(pool)))
    pool = [pool[i] for i in order]
    seq: list[tuple] = []
    while pool:
        recent = {g[0] for g in seq[-gap:]}
        i = next((i for i, x in enumerate(pool) if x[0] not in recent), None)
        if i is None:
            recent = {g[0] for g in seq[-1:]}
            i = next((i for i, x in enumerate(pool) if x[0] not in recent), 0)
        seq.append(pool.pop(i))
    return seq


def make_round(asset: str, round_n: int, base: str | None = None, k_crops: int = 4, max_per_set: int = 60,
               seed: int | None = None, knobs: bool = False, panel: int = 768, force: bool = False,
               out_root: Path = OUT, log=print, raw_ladder: bool = False) -> dict:
    out_root = Path(out_root)
    rd = out_root / asset / f"round_{round_n}"
    if not rd.exists():
        raise MakeError(f"{rd} missing: render the round first (assetgen/bench/render.py {asset} --round {round_n})")
    pd = rd / "pairs"
    if (pd / "key.json").exists():
        if any(rd.glob("verdict_*.json")):
            raise MakeError(f"{pd} already has verdicts: rounds are append-only, render a new round")
        if not force:
            raise MakeError(f"{pd}/key.json exists: pass --force to rebuild (no verdicts yet)")
    base = resolve_base(rd, out_root, base)
    lad = out_root / "ladder" / base
    rungs = [lad / rung(k) for k in range(N_RUNGS)]
    missing = [r.name for r in rungs if not r.exists()]
    if missing:
        raise MakeError(f"ladder {lad} lacks {missing}")
    bh_ours, bh_lad = bench_hash_of(rd), bench_hash_of(rungs[0])
    if bh_ours and bh_lad and bh_ours != bh_lad:
        raise MakeError(f"bench hash differs: round {bh_ours} vs ladder {bh_lad}; re-render one of them")
    if not (bh_ours and bh_lad):
        log(f"WARN bench hash missing (round {bh_ours}, ladder {bh_lad})")

    valid = None
    if not raw_ladder:
        from .ladder import LadderError, load_valid, plan_controls
        try:
            valid = load_valid(lad, bh_lad)
        except LadderError as e:
            raise MakeError(f"{e} (or pass --raw-ladder)")
    opps = [lv["rep"] for lv in valid["levels"]] if valid else [rung(k) for k in range(N_RUNGS)]

    seed = int(seed if seed is not None else secrets.randbits(32))
    rng = np.random.default_rng(seed)

    def have_all(name: str, dirs) -> bool:
        return all(find_img(d, name)[0] is not None for d in dirs)

    crop_names = sorted(p.stem for p in (rd / "crops").glob("*.png") if not p.stem.endswith(("_n", "_mask"))) \
        if (rd / "crops").exists() else []
    crop_ok = [c for c in crop_names if have_all(c, [rd, *rungs])]
    if len(crop_ok) < len(crop_names):
        log(f"WARN {len(crop_names) - len(crop_ok)} crop(s) missing in some rung: skipped")
    framings = [f for f in ("whole", "far") if have_all(f, [rd, *rungs])]
    framings += [f"crop:{c}" for c in sample_crops(crop_ok, k_crops, rng)]
    if not framings:
        raise MakeError("no framing present in the round and in every rung")

    def fname(fr: str) -> str:
        return fr.split(":", 1)[1] if fr.startswith("crop:") else fr

    def src(item: str) -> Path:
        return rd if item == "ours" else lad / item

    groups: dict[str, dict] = {}
    units: dict[str, list] = {"rep": [], "ladder": [], "far": [], "knob": [], "ours": []}

    def add(kind: str, a: str, b: str, fr: str, orders: list[tuple[str, str]]):
        gid = f"g{len(groups):03d}"
        groups[gid] = {"kind": kind, "a": a, "b": b, "framing": fr}
        units[kind].append([(gid, i, l, r, fr) for i, (l, r) in enumerate(orders)])

    for fr in framings:
        for o in opps:
            add("ours", "ours", o, fr, [("ours", o), (o, "ours")])
    # reliability controls use close-up crops (+ whole) only: at the 20 m 'far' view the rungs are near
    # pixel-identical by design, so a far control measures nothing but coin flips (round_1 VOID, 2026-12-18)
    cyc = [f for f in framings if f != "far"] or list(framings)
    rng.shuffle(cyc)
    if valid:  # controls between VALID levels, each on a framing the ladder validation showed separates them
        plan = plan_controls(valid, rng)
        for hi, lo, fr in plan["ladder"]:
            add("ladder", hi, lo, fr, [(hi, lo), (lo, hi)])
        for hi, lo, fr in plan["far"]:
            add("far", hi, lo, fr, [(hi, lo), (lo, hi)])
        for i, (hi, lo, fr) in enumerate(plan["rep"]):
            add("rep", hi, lo, fr, [(hi, lo) if i % 2 == 0 else (lo, hi)] * REPEATS)
    for i, (hi, lo) in enumerate([] if valid else LADDER_PAIRS):
        fr = cyc[i % len(cyc)]
        add("ladder", rung(hi), rung(lo), fr, [(rung(hi), rung(lo)), (rung(lo), rung(hi))])
    for i, (hi, lo) in enumerate([] if valid else FAR_PAIRS):
        fr = cyc[(i + 2) % len(cyc)]
        add("far", rung(hi), rung(lo), fr, [(rung(hi), rung(lo)), (rung(lo), rung(hi))])
    for i, (hi, lo) in enumerate([] if valid else REP_PAIRS):
        fr = cyc[(i + 1) % len(cyc)]
        l, r = (rung(hi), rung(lo)) if i % 2 == 0 else (rung(lo), rung(hi))  # half better-left, half better-right
        add("rep", rung(hi), rung(lo), fr, [(l, r)] * REPEATS)
    if knobs:
        kdirs = sorted(p for p in lad.glob("knob_*") if p.is_dir())
        kfr = [f for f in framings if not f.startswith("crop:")][:1] + [f for f in framings if f.startswith("crop:")][:2]
        for kd in kdirs:
            for fr in kfr:
                if find_img(kd, fname(fr))[0] is None:
                    continue
                add("knob", "ours", kd.name, fr, [("ours", kd.name), (kd.name, "ours")])
        if not kdirs:
            log("WARN --knobs: no knob_* folders in the ladder")

    total = sum(len(u) for us in units.values() for u in us)
    nsets = max(1, math.ceil(total / max_per_set))
    sets: list[list] = [[] for _ in range(nsets)]
    sizes = [0] * nsets
    for kind in ("rep", "ladder", "far", "knob", "ours"):
        us = list(units[kind])
        rng.shuffle(us)
        for u in us:
            i = int(np.argmin(sizes))
            sets[i].append(u)
            sizes[i] += len(u)

    used: set[str] = set()

    def tok(n: int) -> str:
        while True:
            t = "".join(f"{x:02x}" for x in rng.integers(0, 256, n))
            if t not in used:
                used.add(t)
                return t

    ph = prompt_hash()
    key = {"asset": asset, "round": round_n, "base": base, "seed": seed, "k_crops": k_crops, "panel": panel,
           "created": time.strftime("%Y-%m-%d %H:%M:%S"), "bench_hash": bh_ours, "ladder_bench_hash": bh_lad,
           "prompt_hash": ph, "framings": framings, "groups": groups, "sets": {}, "images": {}}
    if valid:
        key["valid"] = {"run": valid.get("run"), "K": valid["K"], "created": valid.get("created"),
                        "levels": [{k: lv[k] for k in ("level", "name", "rungs", "rep", "pos")} for lv in valid["levels"]]}
    if pd.exists():  # only reached with --force and no verdicts: an unjudged pair set is disposable
        import shutil
        for old in pd.glob("set_*"):
            shutil.rmtree(old)
    for s_units in sets:
        st = tok(3)
        sd = pd / f"set_{st}"
        seq = interleave(s_units, rng)
        listing = []
        for gid, order, l, r, fr in seq:
            it = tok(4)
            lr, ln = find_img(src(l), fname(fr))
            rr, rn = find_img(src(r), fname(fr))
            compose(lr, rr, ln, rn, sd / f"{it}.png", panel=panel)
            listing.append({"pair": it, "file": f"{it}.png", "framing": fr.split(":", 1)[0]})
            key["images"][it] = {"set": st, "group": gid, "order": order, "left": l, "right": r, "framing": fr}
        write_json(sd / "pairs.json", {"set": st, "n": len(listing), "pairs": listing})
        key["sets"][st] = {"dir": str(sd), "n": len(listing),
                           "verdict": str(rd / f"verdict_{st}.json")}
    write_json(pd / "key.json", key)
    if valid:
        log(f"valid ladder {base} run {valid.get('run')}: K {valid['K']}, opponents {opps}")
    log(f"{asset} round {round_n}: {total} pair images in {nsets} set(s), base {base}, framings {framings}, "
        f"seed {seed}, prompt {ph}, bench {bh_ours}")
    for st, s in key["sets"].items():
        log(f"  set {st}: {s['n']} images  {s['dir']}  -> {s['verdict']}")
    return key


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("asset")
    ap.add_argument("--round", type=int, required=True)
    ap.add_argument("--base", default=None, help="ladder base under assetgen/out/judge/ladder/")
    ap.add_argument("--crops", type=int, default=4, help="crop framings sampled across the views (default 4)")
    ap.add_argument("--max-per-set", type=int, default=60)
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--knobs", action="store_true", help="also ours vs knob_* ladders (per-knob diagnosis)")
    ap.add_argument("--panel", type=int, default=768, help="max panel width in px")
    ap.add_argument("--force", action="store_true", help="rebuild an unjudged pair set")
    ap.add_argument("--raw-ladder", action="store_true", help="ignore ladder/<base>/valid.json (all 11 rungs)")
    a = ap.parse_args(argv)
    try:
        make_round(a.asset, a.round, a.base, a.crops, a.max_per_set, a.seed, a.knobs, a.panel, a.force,
                   raw_ladder=a.raw_ladder)
    except MakeError as e:
        print(f"make: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
