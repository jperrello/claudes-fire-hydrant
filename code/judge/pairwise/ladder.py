"""J2 ladder VALIDATION for the J3 pairwise judge (contract C23; lane ladder-validate).

  python -m assetgen.judge.pairwise.ladder make  <base> [--crops 6] [--rep 12] [--max-per-set 60] [--seed N]
                                                  [--panel 768] [--run N] [--force] [--instructions DIR]
  python -m assetgen.judge.pairwise.ladder score <base> [--run N] [--boot 1000] [--partial] [--ci-rule overlap|step]
                                                  [--margin 1.0] [--min-levels 5]

Why: round_2 (hydrant, ladder v2) had a reliable judge (PC 1.00, PF 0.01, RS 0.97) but the ladder was not
perceptually monotone (L0 > L1, L8 > L10, L2~L3 ...), so "ladder order 4/6" voided the round because the SCALE was
invalid. Literature rule: keep only ladder steps the judge can tell apart, merge the rest (paper_blendergym.md req. 8
"keep only rung steps ... distinguishes ... merge the rest"; paper_textured-mesh-qa.md req. 5 "pilot-check that
adjacent rungs are distinguishable; equal parameter steps were not equal perceptual steps", req. 3 "expect rungs
>= 50 to be indistinguishable").

make: blind critic sets of RUNG-vs-RUNG pairs only: every k vs k+1 and k vs k+2, on `whole` + K crop framings
  spread round-robin over every view (never `far`: rungs are near pixel-identical there by design), each pair in
  both orders; a subset of --rep groups gets a second copy (both orders) for repetition stability. Same composer and
  the same CRITIC.md Part 2 prompt as asset rounds (prompt hash recorded), ladder bench_hash recorded. Hidden key in
  assetgen/out/judge/ladder/<base>/lv_<n>/key.json; set folders + verdicts in a neutral path
  assetgen/out/judge/blind/<tok>/ (the path never names the ladder or the base: critics must not learn a ladder exists).
score: both-order rule (agree = win, else tie), reliability (PF, RS, error rate: same thresholds as asset rounds),
  free Bradley-Terry over the 11 rungs (centred) + 1000-resample bootstrap, then the VALID ladder:
   1. pool-adjacent-violators on the rung strengths (inverted or tied neighbours merge),
   2. greedily merge the adjacent level pair whose strengths are least separated while their 95% CIs overlap
      (--ci-rule overlap, default; --ci-rule step = merge while the bootstrap CI of the step contains 0),
   3. K levels, each with its original rungs, a representative rung (closest to the level strength, ties -> higher)
      and a perceptual position pos = 10 (x - x_bottom) / (x_top - x_bottom).
  Per framing: a per-framing BT gives each framing's level strengths; framing f "separates" levels i < j when
  x_f(j) - x_f(i) >= --margin logits. Asset rounds only use a framing for a ladder-order control between levels it
  separated. K < --min-levels (5) -> base REJECTED (the report says why).
  Writes ladder/<base>/lv_<n>/{valid.json, validation.md} and the live copy ladder/<base>/valid.json.
Exit: make 0 / 2; score 0 valid, 1 rejected or VOID, 2 missing / invalid input.
"""
from __future__ import annotations

import argparse
import math
import secrets
import sys
import time
from pathlib import Path

import numpy as np

from .. import bt
from .common import (N_RUNGS, OUT, TH_ERR, TH_PF, TH_RS, bench_hash_of, combine_orders, compose, critic_prompt,
                     position_consistency, preference_fairness, prompt_hash, read_json, repetition_stability,
                     rung, rung_index, write_json)
from .make import find_img, interleave, sample_crops
from .score import validate

MIN_LEVELS = 5       # valid ladder must keep >= 5 distinct levels (orchestrator rule, 2026-12-18)
MARGIN = 1.0         # logits: a framing separates two levels when its BT gap >= 1 (P(win) >= 0.73)
N_VIEWS_DEFAULT = 6  # bench crop views: front, back, left, right, top34, low34


class LadderError(RuntimeError):
    pass


def fclass(fr: str) -> str:
    """Framing class: 'whole' / 'far' / 'crop:<view>' (asset crops are not aligned with the ladder grid, views are)."""
    if fr.startswith("crop:"):
        n = fr.split(":", 1)[1]
        return "crop:" + (n.rsplit("_", 1)[0] if "_" in n else n)
    return fr


def _fname(fr: str) -> str:
    return fr.split(":", 1)[1] if fr.startswith("crop:") else fr


def ladder_dir(base: str, out_root: Path = OUT) -> Path:
    return Path(out_root) / "ladder" / base


def _runs(lad: Path) -> list[int]:
    return sorted(int(p.name[3:]) for p in lad.glob("lv_*") if p.name[3:].isdigit())


def latest_run(lad: Path) -> int | None:
    r = [n for n in _runs(lad) if (lad / f"lv_{n}" / "key.json").exists()]
    return r[-1] if r else None


# ====================================================================== make

def make_validation(base: str, k_crops: int = N_VIEWS_DEFAULT, n_rep: int = 12, max_per_set: int = 60,
                    seed: int | None = None, panel: int = 768, run: int | None = None, force: bool = False,
                    out_root: Path = OUT, instructions: Path | None = None, log=print) -> dict:
    out_root = Path(out_root)
    lad = ladder_dir(base, out_root)
    rungs = [lad / rung(k) for k in range(N_RUNGS)]
    missing = [r.name for r in rungs if not r.exists()]
    if missing:
        raise LadderError(f"ladder {lad} lacks {missing}")
    hashes = {bench_hash_of(r) for r in rungs}
    if len(hashes) > 1:
        raise LadderError(f"rungs of {lad} have different bench hashes {sorted(map(str, hashes))}")
    bh = next(iter(hashes))
    if not bh:
        log(f"WARN ladder {lad}: no bench hash")
    if run is None:
        prev = _runs(lad)
        run = (prev[-1] + 1) if prev else 0
    rd = lad / f"lv_{run}"
    if (rd / "key.json").exists():
        old = read_json(rd / "key.json", {})
        if any(Path(s["verdict"]).exists() for s in old.get("sets", {}).values()):
            raise LadderError(f"{rd} already has verdicts: validation runs are append-only, make a new run")
        if not force:
            raise LadderError(f"{rd}/key.json exists: pass --force to rebuild (no verdicts yet)")
        import shutil
        for s in old.get("sets", {}).values():
            shutil.rmtree(s["dir"], ignore_errors=True)

    seed = int(seed if seed is not None else secrets.randbits(32))
    rng = np.random.default_rng(seed)
    c0 = rungs[0] / "crops"
    crop_names = sorted(p.stem for p in c0.glob("*.png") if not p.stem.endswith(("_n", "_mask"))) if c0.exists() else []
    crop_ok = [c for c in crop_names if all(find_img(r, c)[0] is not None for r in rungs)]
    framings = ["whole"] if all(find_img(r, "whole")[0] is not None for r in rungs) else []
    framings += [f"crop:{c}" for c in sample_crops(crop_ok, k_crops, rng)]
    if not framings:
        raise LadderError("no framing present in every rung")

    groups: dict[str, dict] = {}
    units: list[list[tuple]] = []

    def add(kind, hi, lo, fr, of=None):
        gid = f"g{len(groups):03d}"
        groups[gid] = {"kind": kind, "a": rung(hi), "b": rung(lo), "framing": fr, **({"of": of} if of else {})}
        return gid, [(of or gid, gid, 0, rung(hi), rung(lo), fr), (of or gid, gid, 1, rung(lo), rung(hi), fr)]

    by_gid: dict[str, list] = {}
    for fr in framings:
        for gap, kind in ((1, "adj1"), (2, "adj2")):
            for k in range(N_RUNGS - gap):
                gid, imgs = add(kind, k + gap, k, fr)
                by_gid[gid] = imgs
    # repeat subset: n_rep groups spread over framings and both gaps, one extra copy (both orders) each
    base_ids = sorted(by_gid)
    pick = sorted(rng.choice(len(base_ids), size=min(n_rep, len(base_ids)), replace=False)) if n_rep else []
    for i in pick:
        g0 = base_ids[i]
        g = groups[g0]
        gid, imgs = add("rep", rung_index(g["a"]), rung_index(g["b"]), g["framing"], of=g0)
        by_gid[g0] = by_gid[g0] + imgs
    units = list(by_gid.values())

    total = sum(len(u) for u in units)
    nsets = max(1, math.ceil(total / max_per_set))
    sets: list[list] = [[] for _ in range(nsets)]
    sizes = [0] * nsets
    order = list(rng.permutation(len(units)))
    for i in sorted(order, key=lambda i: -len(units[i])):  # big units first, then balance
        j = int(np.argmin(sizes))
        sets[j].append(units[i])
        sizes[j] += len(units[i])

    used: set[str] = set()

    def tok(n: int) -> str:
        while True:
            t = "".join(f"{x:02x}" for x in rng.integers(0, 256, n))
            if t not in used:
                used.add(t)
                return t

    blind = out_root / "blind" / tok(4)
    ph = prompt_hash()
    key = {"kind": "ladder_validation", "base": base, "run": run, "seed": seed, "k_crops": k_crops, "panel": panel,
           "created": time.strftime("%Y-%m-%d %H:%M:%S"), "bench_hash": bh, "ladder_bench_hash": bh,
           "prompt_hash": ph, "framings": framings, "blind_dir": str(blind), "groups": groups, "sets": {}, "images": {}}
    for s_units in sets:
        st = tok(3)
        sd = blind / f"set_{st}"
        seq = interleave(s_units, rng)
        listing = []
        for _u, gid, o, l, r, fr in seq:
            it = tok(4)
            lr, ln = find_img(lad / l, _fname(fr))
            rr, rn = find_img(lad / r, _fname(fr))
            compose(lr, rr, ln, rn, sd / f"{it}.png", panel=panel)
            listing.append({"pair": it, "file": f"{it}.png", "framing": fr.split(":", 1)[0]})
            key["images"][it] = {"set": st, "group": gid, "order": o, "left": l, "right": r, "framing": fr}
        write_json(sd / "pairs.json", {"set": st, "n": len(listing), "pairs": listing})
        key["sets"][st] = {"dir": str(sd), "n": len(listing), "verdict": str(blind / f"verdict_{st}.json")}
    write_json(rd / "key.json", key)
    log(f"ladder {base} validation run {run}: {total} pair images in {nsets} set(s), framings {framings}, "
        f"seed {seed}, prompt {ph}, bench {bh}")
    for st, s in key["sets"].items():
        log(f"  set {st}: {s['n']} images  {s['dir']}  -> {s['verdict']}")
    if instructions:
        for p in write_instructions(key, Path(instructions)):
            log(f"  critic instructions: {p}")
    return key


def write_instructions(key: dict, dest: Path) -> list[Path]:
    """One private folder per critic: dest/c_<set>/instructions.txt = CRITIC.md Part 2 with the set filled in."""
    prompt = critic_prompt()
    out = []
    for st, s in key["sets"].items():
        p = Path(dest) / f"c_{st}" / "instructions.txt"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(prompt.replace("{SET_DIR}", s["dir"]).replace("{VERDICT_PATH}", s["verdict"]), encoding="utf-8")
        out.append(p)
    return out


# ====================================================================== score

def _combined(key: dict, judged: dict) -> tuple[list[dict], dict]:
    """-> (both-order pairs [{gid, kind, framing, hi, lo, j, s}], repeats {(of-group, order): [judgments]})."""
    by_group: dict[str, dict] = {}
    for img, m in key["images"].items():
        if img in judged:
            by_group.setdefault(m["group"], {})[m["order"]] = judged[img]["j"]
    pairs, reps = [], {}
    for gid, o in by_group.items():
        g = key["groups"][gid]
        root = g.get("of", gid)
        for k, j in o.items():
            reps.setdefault((root, k), []).append(j)
        if 0 in o and 1 in o:
            pairs.append({"gid": gid, "kind": g["kind"], "framing": g["framing"], "hi": rung_index(g["a"]),
                          "lo": rung_index(g["b"]), "j": (o[0], o[1]), "s": combine_orders(g["a"], g["b"], o[0], o[1])})
    rep_groups = {k: v for k, v in reps.items() if any(key["groups"][g].get("of") == k[0] for g in key["groups"])}
    return pairs, rep_groups


def _level_stats(samples: np.ndarray, point: np.ndarray, blocks: list[list[int]], w: np.ndarray):
    """Level strength (weighted mean of member rungs) for the point fit and every bootstrap sample."""
    pt, sm = [], []
    for b in blocks:
        ww = w[b] / w[b].sum()
        pt.append(float(point[b] @ ww))
        sm.append(samples[:, b] @ ww)
    return np.array(pt), np.array(sm).T  # (K,), (B, K)


def derive_levels(point: np.ndarray, samples: np.ndarray, w: np.ndarray, ci_rule: str = "overlap") -> dict:
    """PAV on rung strengths, then greedy CI merge. Returns {blocks, merges, pav_blocks}."""
    blocks, _ = bt.pav_blocks(point, w)
    merges = [{"rungs": [rung(i) for i in b], "why": "inverted or tied (pool-adjacent-violators)"}
              for b in blocks if len(b) > 1]
    pav = [list(b) for b in blocks]
    while len(blocks) > 1:
        pt, sm = _level_stats(samples, point, blocks, w)
        lo, hi = np.percentile(sm, 2.5, axis=0), np.percentile(sm, 97.5, axis=0)
        cand = []
        for i in range(len(blocks) - 1):
            step = sm[:, i + 1] - sm[:, i]
            if ci_rule == "step":
                bad = np.percentile(step, 2.5) <= 0
            else:
                bad = hi[i] >= lo[i + 1]
            if bad:
                sd = float(np.std(step)) or 1e-9
                cand.append(((pt[i + 1] - pt[i]) / sd, i))
        if not cand:
            break
        _, i = min(cand)
        merges.append({"rungs": [rung(k) for k in blocks[i] + blocks[i + 1]],
                       "why": f"CI {'of the step contains 0' if ci_rule == 'step' else 'overlap'} "
                              f"({'+'.join(rung(k) for k in blocks[i])} vs {'+'.join(rung(k) for k in blocks[i + 1])})"})
        blocks = blocks[:i] + [blocks[i] + blocks[i + 1]] + blocks[i + 2:]
    return {"blocks": blocks, "merges": merges, "pav_blocks": pav}


def framing_separation(pairs: list[dict], blocks: list[list[int]], w: np.ndarray, margin: float = MARGIN) -> dict:
    """Per framing: BT over that framing's rung pairs, level strengths, which level pairs it separates, notes."""
    out = {}
    K = len(blocks)
    level_of = {k: i for i, b in enumerate(blocks) for k in b}
    for fr in sorted({p["framing"] for p in pairs}):
        fp = [p for p in pairs if p["framing"] == fr]
        comps = [(p["hi"], p["lo"], p["s"]) for p in fp]
        x = bt.centered_strengths(comps, list(range(N_RUNGS)))
        lv = [float(x[b] @ (w[b] / w[b].sum())) for b in blocks]
        sep = [[i, j] for i in range(K) for j in range(i + 1, K) if lv[j] - lv[i] >= margin]
        fails = [i for i in range(K - 1) if lv[i + 1] - lv[i] < margin]
        a1 = [p["s"] == 1.0 for p in fp if p["hi"] - p["lo"] == 1]
        a2 = [p["s"] == 1.0 for p in fp if p["hi"] - p["lo"] == 2]
        wrong = [f"L{p['hi']}<L{p['lo']}" for p in fp if p["s"] == 0.0]
        if not fails:
            note = "separates every adjacent valid level"
        elif fails == list(range(fails[0], K - 1)) and fails[0] > 0:
            note = (f"cannot separate levels >= V{fails[0]} (rungs >= L{min(blocks[fails[0]])}): "
                    "not used for ladder-order controls there")
        else:
            note = "does not separate " + ", ".join(f"V{i}|V{i + 1}" for i in fails)
        out[fr] = {"class": fclass(fr), "level_strength": lv, "separates": sep, "fails_adjacent": fails,
                   "acc_adj1": sum(a1) / len(a1) if a1 else None, "acc_adj2": sum(a2) / len(a2) if a2 else None,
                   "inverted_pairs": wrong, "pc": position_consistency([p["j"] for p in fp]), "n": len(fp), "note": note}
    return out


def score_validation(base: str, run: int | None = None, n_boot: int = 1000, partial: bool = False,
                     ci_rule: str = "overlap", margin: float = MARGIN, min_levels: int = MIN_LEVELS,
                     out_root: Path = OUT, seed: int = 0, log=print) -> dict:
    out_root = Path(out_root)
    lad = ladder_dir(base, out_root)
    run = latest_run(lad) if run is None else run
    if run is None:
        raise LadderError(f"{lad}: no validation run (ladder make {base} first)")
    rd = lad / f"lv_{run}"
    key = read_json(rd / "key.json")
    if not key:
        raise LadderError(f"{rd}/key.json missing")
    cur = bench_hash_of(lad / rung(0))
    if key.get("bench_hash") and cur and cur != key["bench_hash"]:
        raise LadderError(f"ladder re-rendered since run {run} (bench {key['bench_hash']} -> {cur}): make a new run")
    judged, errors, missing = {}, [], []
    for st, s in key["sets"].items():
        vp = Path(s["verdict"])
        if not vp.exists():
            missing.append(str(vp))
        good, errs = validate(read_json(vp), st, key)
        judged.update(good)
        errors += errs
    if missing and not partial:
        raise LadderError(f"missing verdicts {missing} (run the critics, or --partial)")
    n_img = len(key["images"])
    n_err = len({e.split(":")[0] for e in errors} & set(key["images"]))
    pairs, reps = _combined(key, judged)

    rel = {"pf": preference_fairness([p["j"] for p in pairs]), "pc_all": position_consistency([p["j"] for p in pairs]),
           "pc_adj1": position_consistency([p["j"] for p in pairs if p["hi"] - p["lo"] == 1]),
           "pc_adj2": position_consistency([p["j"] for p in pairs if p["hi"] - p["lo"] == 2]),
           "rs": repetition_stability(list(reps.values())), "n_rep": len(reps), "n_pairs": len(pairs),
           "error_rate": n_err / n_img if n_img else 1.0, "n_images": n_img, "n_errors": n_err,
           "tie_rate": sum(e["j"] == "C" for e in judged.values()) / max(1, len(judged))}
    void = []
    # PF is a FLAG, not a void condition: paper_judging-the-judges.md req. 5 ("Flag |PF| > 0.2"); position bias
    # peaks on near-equal pairs (p. 7) and the both-order rule already turns position-driven picks into ties.
    # Void conditions are RS < 0.85, far-pair PC < 0.8, error rate (req. 2-4).
    if rel["pf"] is None or abs(rel["pf"]) > TH_PF:
        rel.setdefault("flags", []).append(f"|preference fairness| {_f(rel['pf'])} > {TH_PF} (position bias; both-order rule applied)")
    if rel["rs"] is None or rel["rs"] < TH_RS:
        void.append(f"repetition stability {_f(rel['rs'])} < {TH_RS}")
    if rel["error_rate"] > TH_ERR:
        void.append(f"error rate {rel['error_rate']:.3f} > {TH_ERR}")

    items = list(range(N_RUNGS))
    comps = [(p["hi"], p["lo"], p["s"]) for p in pairs]
    if not comps:
        raise LadderError("no usable both-order pairs")
    point = bt.centered_strengths(comps, items)
    rng = np.random.default_rng(seed)
    samples = np.empty((n_boot, N_RUNGS))
    for b in range(n_boot):
        pick = rng.integers(0, len(comps), len(comps))
        samples[b] = bt.centered_strengths([comps[i] for i in pick], items)
    w = np.array([max(1, sum(k in (c[0], c[1]) for c in comps)) for k in items], dtype=float)
    d = derive_levels(point, samples, w, ci_rule)
    blocks = d["blocks"]
    pt, sm = _level_stats(samples, point, blocks, w)
    lo_, hi_ = np.percentile(sm, 2.5, axis=0), np.percentile(sm, 97.5, axis=0)
    span = pt[-1] - pt[0] if len(pt) > 1 else 1.0
    levels = []
    for i, b in enumerate(blocks):
        rep = min(b, key=lambda k: (abs(point[k] - pt[i]) - 1e-6 * k))  # nearest; tie -> higher rung
        levels.append({"level": i, "name": f"V{i}", "rungs": [rung(k) for k in b], "rep": rung(rep),
                       "strength": float(pt[i]), "ci": [float(lo_[i]), float(hi_[i])],
                       "pos": float(10.0 * (pt[i] - pt[0]) / span) if span > 0 else 0.0})
    # outlier rungs: own strength outside its level's CI by > 1 logit (possible render defect, flagged only)
    outliers = [f"L{k}" for i, b in enumerate(blocks) for k in b
                if len(b) > 1 and (point[k] < lo_[i] - 1.0 or point[k] > hi_[i] + 1.0)]
    fsep = framing_separation(pairs, blocks, w, margin)
    K = len(levels)
    why = list(void)
    status = "void" if void else "valid"
    if not void and K < min_levels:
        status = "rejected"
        why.append(f"only {K} distinguishable level(s) < {min_levels}: "
                   + "; ".join(f"{l['name']} = {'+'.join(l['rungs'])}" for l in levels)
                   + ". The judge cannot tell the remaining rung steps apart: re-space the ladder (bench) or pick "
                     "another base.")
    valid = {"base": base, "run": run, "status": status, "why": why, "created": time.strftime("%Y-%m-%d %H:%M:%S"),
             "bench_hash": key.get("bench_hash"), "prompt_hash": key.get("prompt_hash"), "ci_rule": ci_rule,
             "margin": margin, "min_levels": min_levels, "boot_n": n_boot, "K": K, "levels": levels,
             "rung_strength": {rung(k): {"x": float(point[k]), "lo": float(np.percentile(samples[:, k], 2.5)),
                                         "hi": float(np.percentile(samples[:, k], 97.5)), "n": int(w[k])}
                               for k in items},
             "free_tau": bt.kendall_tau(items, list(point)), "pav_blocks": [[rung(k) for k in b] for b in d["pav_blocks"]],
             "merges": d["merges"], "outlier_rungs": outliers, "framings": fsep, "reliability": rel,
             "errors": errors, "missing": missing}
    write_json(rd / "valid.json", valid)
    write_json(lad / "valid.json", valid)
    (rd / "validation.md").write_text(render_md(valid), encoding="utf-8")
    log(f"ladder {base} run {run}: {status.upper()}  K = {K} levels  (tau of free rung order {_f(valid['free_tau'])})")
    for l in levels:
        log(f"  {l['name']}: {'+'.join(l['rungs']):18} rep {l['rep']:4} pos {l['pos']:5.2f}  "
            f"x {l['strength']:+.2f} [{l['ci'][0]:+.2f}, {l['ci'][1]:+.2f}]")
    for r in why:
        log(f"  {status.upper()}: {r}")
    for fr, v in fsep.items():
        log(f"  framing {fr:20} {v['note']}")
    return valid


def _f(x, nd=2):
    return "n/a" if x is None else f"{x:.{nd}f}"


def render_md(v: dict) -> str:
    rel = v["reliability"]
    L = [f"# Ladder validation: {v['base']} run {v['run']}", "",
         f"**{v['status'].upper()}**: K = {v['K']} distinguishable levels (need >= {v['min_levels']})."
         + (f"  {' '.join(v['why'])}" if v["why"] else ""), "",
         f"Bench `{v['bench_hash']}`, critic prompt `{v['prompt_hash']}`, CI rule `{v['ci_rule']}`, "
         f"{v['boot_n']} bootstrap resamples. Rule: keep only ladder steps the judge can tell apart "
         "(paper_blendergym.md req. 8, paper_textured-mesh-qa.md req. 5).", "",
         "| reliability | value | bar |", "|---|---|---|",
         f"| preference fairness | {_f(rel['pf'])} | flag above {TH_PF} |",
         f"| repetition stability | {_f(rel['rs'])} (n {rel['n_rep']}) | >= {TH_RS} |",
         f"| error rate | {_f(rel['error_rate'], 3)} ({rel['n_errors']}/{rel['n_images']}) | <= {TH_ERR} |",
         f"| position consistency k/k+1 (info: resolution) | {_f(rel['pc_adj1'])} | |",
         f"| position consistency k/k+2 (info) | {_f(rel['pc_adj2'])} | |",
         f"| tie rate (info) | {_f(rel['tie_rate'])} | |", "",
         *([f"Flags (reported, not voiding): {'; '.join(rel['flags'])}", ""] if rel.get("flags") else []),
         "Rung strengths (free BT, centred, 95% CI):", "", "| rung | x | CI |", "|---|---|---|"]
    for r, s in v["rung_strength"].items():
        L.append(f"| {r} | {s['x']:+.2f} | {s['lo']:+.2f} .. {s['hi']:+.2f} |")
    L += ["", "Valid levels:", "", "| level | rungs | rep | position (0-10) | strength CI |", "|---|---|---|---|---|"]
    for l in v["levels"]:
        L.append(f"| {l['name']} | {'+'.join(l['rungs'])} | {l['rep']} | {l['pos']:.2f} | "
                 f"{l['ci'][0]:+.2f} .. {l['ci'][1]:+.2f} |")
    L += ["", "Merges:", ""] + [f"- {'+'.join(m['rungs'])}: {m['why']}" for m in v["merges"]]
    if v["outlier_rungs"]:
        L += ["", f"Outlier rungs (far below / above their level; check the render): {', '.join(v['outlier_rungs'])}"]
    L += ["", "Per framing:", "", "| framing | k/k+1 correct | k/k+2 correct | inverted pairs | note |", "|---|---|---|---|---|"]
    for fr, f in v["framings"].items():
        L.append(f"| {fr} | {_f(f['acc_adj1'])} | {_f(f['acc_adj2'])} | {', '.join(f['inverted_pairs']) or '-'} | {f['note']} |")
    return "\n".join(L) + "\n"


# ====================================================================== use in asset rounds

def load_valid(lad: Path, bench_hash: str | None) -> dict | None:
    """The live valid.json of a ladder, or None. Raises when it is stale (other bench hash) or not usable."""
    v = read_json(Path(lad) / "valid.json")
    if not v:
        return None
    if bench_hash and v.get("bench_hash") and v["bench_hash"] != bench_hash:
        raise LadderError(f"{lad}/valid.json is for bench {v['bench_hash']}, ladder is {bench_hash}: re-validate")
    if v.get("status") != "valid":
        raise LadderError(f"{lad}/valid.json status {v.get('status')}: {'; '.join(v.get('why', []))}")
    return v


def frames_for(valid: dict, i: int, j: int) -> list[str]:
    """Validated framings (never far) that separated levels i < j."""
    return [fr for fr, f in valid["framings"].items() if fr != "far" and [i, j] in f["separates"]]


def plan_controls(valid: dict, rng, n_ladder: int = 6, n_far: int = 4, n_rep: int = 12) -> dict:
    """Ladder-order controls between valid levels >= 2 apart, on framings that separated them; far = the widest
    level pairs; rep = adjacent / 2-apart level pairs. -> {kind: [(hi_rep, lo_rep, framing)]}."""
    K = valid["K"]
    rep = [l["rep"] for l in valid["levels"]]

    def pick(pairs, n):
        got = []
        for i, j in pairs:
            fs = frames_for(valid, i, j)
            if fs:
                got.append((rep[j], rep[i], fs[int(rng.integers(len(fs)))]))
            if len(got) >= n:
                break
        return got
    lad = []
    for g in range(2, K):
        ps = [(i, i + g) for i in range(K - g)]
        need = n_ladder - len(lad)
        if need <= 0:
            break
        if len(ps) > need:
            ps = [ps[int(round(t))] for t in np.linspace(0, len(ps) - 1, need)]
        lad += pick(ps, need)
    far = pick(sorted(((i, j) for i in range(K) for j in range(i + 2, K)), key=lambda p: (-(p[1] - p[0]), p[0])), n_far)
    cyc = [(i, i + 1) for i in range(K - 1)] + [(i, i + 2) for i in range(K - 2)]
    reps = []
    for t in range(3):  # cycle if a short ladder has fewer than n_rep distinct pairs
        reps += pick(cyc, n_rep - len(reps))
        if len(reps) >= n_rep:
            break
    return {"ladder": lad, "far": far, "rep": reps[:n_rep]}


# ====================================================================== CLI

def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("make")
    m.add_argument("base")
    m.add_argument("--crops", type=int, default=N_VIEWS_DEFAULT, help="crop framings, round-robin over the views")
    m.add_argument("--rep", type=int, default=12, help="groups judged twice (repetition stability)")
    m.add_argument("--max-per-set", type=int, default=60)
    m.add_argument("--seed", type=int, default=None)
    m.add_argument("--panel", type=int, default=768)
    m.add_argument("--run", type=int, default=None)
    m.add_argument("--force", action="store_true")
    m.add_argument("--instructions", default=None, help="write <dir>/c_<set>/instructions.txt per critic")
    s = sub.add_parser("score")
    s.add_argument("base")
    s.add_argument("--run", type=int, default=None)
    s.add_argument("--boot", type=int, default=1000)
    s.add_argument("--partial", action="store_true")
    s.add_argument("--ci-rule", choices=("overlap", "step"), default="overlap")
    s.add_argument("--margin", type=float, default=MARGIN)
    s.add_argument("--min-levels", type=int, default=MIN_LEVELS)
    a = ap.parse_args(argv)
    try:
        if a.cmd == "make":
            make_validation(a.base, a.crops, a.rep, a.max_per_set, a.seed, a.panel, a.run, a.force,
                            instructions=Path(a.instructions) if a.instructions else None)
            return 0
        v = score_validation(a.base, a.run, a.boot, a.partial, a.ci_rule, a.margin, a.min_levels)
        return 0 if v["status"] == "valid" else 1
    except LadderError as e:
        print(f"ladder: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
