"""J3 score (contract C23): critic verdicts + hidden key -> reliability, Bradley-Terry ladder position, report.

  python -m assetgen.judge.pairwise.score hydrant --round 0            # verdict_<set>.json for every set of round 0
  python -m assetgen.judge.pairwise.score hydrant --round 2 --merge 0,1  # pool earlier rounds (same bench hash only)
  [--partial] score with missing verdict files (they count as errors)  [--boot 1000] [--no-report]

Steps: validate every verdict (format errors count toward the error rate), un-blind, combine both orders of a pair
(agree = win, disagree = tie 0.5; C23 J3), reliability (paper_judging-the-judges.md: position consistency Eq. 2,
preference fairness Eq. 3, repetition stability Eq. 1; ladder-order accuracy paper_3d-defectbench.md req. 5), VOID
per the C23 thresholds, anchored Bradley-Terry (assetgen/judge/bt.py) -> ours' ladder position S in [0, 10] with a
1000-resample bootstrap CI, per-framing positions, free-fit cross-check, un-blinded defects of OUR images.
Validated ladder (key.json "valid", from ladder/<base>/valid.json at make time): each level's representative rung is
pinned at the level's perceptual position (lowest level 0, top level 10) instead of its rung index, so S is on the
0-10 scale of the VALID levels; if ours beats the top level (both orders agree) in every framing, S = 10 and the
report says "at or above the ladder top (ref <base>)". Thresholds and the both-order rule are unchanged.
Writes round_<n>/j3.json and (via assetgen/judge/report.py) report.json + report.md.
Exit 0 scored, 1 scored but VOID, 2 missing / invalid input.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

from .. import bt
from .common import (JUDGMENTS, N_RUNGS, OUT, TH_ERR, TH_LADDER, TH_PC_FAR, TH_PF, TH_RS, combine_orders,
                     position_consistency, preference_fairness, read_json, repetition_stability, rung_index,
                     write_json)

PAIRED = ("ours", "ladder", "far", "knob")


class ScoreError(RuntimeError):
    pass


def _defects_ok(d) -> bool:
    return isinstance(d, list) and len(d) == 3 and all(
        isinstance(x, dict) and str(x.get("where", "")).strip() and str(x.get("what", "")).strip() for x in d)


def validate(verdict: dict | None, set_tok: str, key: dict) -> tuple[dict, list[str]]:
    """-> ({img: entry with "j" in A|B|C}, errors). An entry whose judgment is valid stays usable even when its
    defect lists are malformed (that still counts as an error)."""
    imgs = [i for i, m in key["images"].items() if m["set"] == set_tok]
    if not isinstance(verdict, dict):
        return {}, [f"set {set_tok}: verdict missing or not JSON"] + [f"{i}: missing" for i in imgs]
    if verdict.get("set") != set_tok:
        return {}, [f"set {set_tok}: verdict names set {verdict.get('set')!r}"] + [f"{i}: unusable" for i in imgs]
    pv = verdict.get("pairs") or {}
    good, errs = {}, []
    for i in imgs:
        e = pv.get(i)
        if not isinstance(e, dict):
            errs.append(f"{i}: missing")
            continue
        j = JUDGMENTS.get(str(e.get("judgment", "")).strip())
        if j is None:
            errs.append(f"{i}: judgment {e.get('judgment')!r} not [[A]]/[[B]]/[[C]]")
            continue
        bad = [s for s in ("left_defects", "right_defects") if not _defects_ok(e.get(s))]
        if not str(e.get("analysis", "")).strip():
            bad.append("analysis")
        if bad:
            errs.append(f"{i}: malformed {', '.join(bad)}")
        good[i] = dict(e, j=j)
    extra = set(pv) - set(imgs)
    if extra:
        errs.append(f"set {set_tok}: {len(extra)} unknown pair id(s)")
    return good, errs


def parse_round(rd: Path, partial: bool = False) -> dict:
    key = read_json(rd / "pairs" / "key.json")
    if not key:
        raise ScoreError(f"{rd}/pairs/key.json missing: run assetgen.judge.pairwise.make first")
    judged, errors, missing = {}, [], []
    for st in key["sets"]:
        vp = rd / f"verdict_{st}.json"
        if not vp.exists():
            missing.append(vp.name)
        good, errs = validate(read_json(vp), st, key)
        judged.update(good)
        errors += errs
    if missing and not partial:
        raise ScoreError(f"{rd.name}: missing {missing} (run the critics, or --partial)")
    return {"round": key["round"], "key": key, "judged": judged, "errors": errors, "missing": missing}


def analyze(parsed: list[dict], n_boot: int = 1000, seed: int = 0) -> dict:
    """Pool one or more parsed rounds (same bench hash) into the J3 result."""
    hashes = {p["key"].get("bench_hash") for p in parsed}
    if len(hashes) > 1:
        raise ScoreError(f"refusing to merge rounds with different bench hashes {sorted(map(str, hashes))}: "
                         "re-render the old rounds from their stored GLB")
    vset = {json.dumps(p["key"].get("valid"), sort_keys=True) for p in parsed}
    if len(vset) > 1:
        raise ScoreError("refusing to merge rounds made on different validated ladders (or validated + raw)")
    valid = parsed[0]["key"].get("valid")
    pos_of = {lv["rep"]: float(lv["pos"]) for lv in valid["levels"]} if valid else {}
    n_img = sum(len(p["key"]["images"]) for p in parsed)
    pairs: list[dict] = []       # both-order groups with both judgments
    reps: dict[str, list] = {}
    defects, tells = [], []
    tie_n = sum(1 for p in parsed for e in p["judged"].values() if e["j"] == "C")
    for p in parsed:
        key, judged = p["key"], p["judged"]
        by_group: dict[str, dict] = {}
        for img, m in key["images"].items():
            if img not in judged:
                continue
            by_group.setdefault(m["group"], {})[(m["order"], img)] = (m, judged[img])
        for gid, got in by_group.items():
            g = key["groups"][gid]
            uid = f"r{p['round']}:{gid}"
            if g["kind"] == "rep":
                reps[uid] = [v[1]["j"] for v in got.values()]
            else:
                o = {k[0]: v for k, v in got.items()}
                if 0 in o and 1 in o:
                    j1, j2 = o[0][1]["j"], o[1][1]["j"]  # order 0 = a LEFT, order 1 = a RIGHT
                    pairs.append({"uid": uid, "kind": g["kind"], "a": g["a"], "b": g["b"], "framing": g["framing"],
                                  "set": o[0][0]["set"], "j": (j1, j2), "s": combine_orders(g["a"], g["b"], j1, j2)})
            for (_, img), (m, e) in got.items():
                if "ours" not in (m["left"], m["right"]):
                    continue
                side = "left" if m["left"] == "ours" else "right"
                opp = m["right"] if side == "left" else m["left"]
                won = {"A": "left", "B": "right"}.get(e["j"])
                for d in (e.get(f"{side}_defects") or []):
                    if isinstance(d, dict):
                        defects.append({"framing": m["framing"], "vs": opp, "where": d.get("where", ""),
                                        "what": d.get("what", "")})
                tells.append({"framing": m["framing"], "vs": opp,
                              "ours": "won" if won == side else "tie" if won is None else "lost",
                              "tell": e.get("tell", "")})
    n_err_img = sum(len({e.split(":")[0] for e in p["errors"]} & set(p["key"]["images"])) for p in parsed)
    err_rate = n_err_img / n_img if n_img else 1.0

    # ---------------- reliability
    far = [q["j"] for q in pairs if q["kind"] == "far"]
    lad = [q for q in pairs if q["kind"] == "ladder"]
    lad_ok = sum(q["s"] == 1.0 for q in lad)   # a = higher rung: both orders must pick it
    rel = {
        "pc_far": position_consistency(far), "n_far": len(far),
        "pc_all": position_consistency([q["j"] for q in pairs]), "n_pairs": len(pairs),
        "pf": preference_fairness([q["j"] for q in pairs]),
        "rs": repetition_stability(list(reps.values())), "n_rep": len(reps),
        "ladder_correct": lad_ok, "ladder_n": len(lad),
        "error_rate": err_rate, "n_images": n_img, "n_errors": n_err_img,
        "tie_rate": tie_n / max(1, sum(len(p["judged"]) for p in parsed)),
        "pc_by_kind": {k: position_consistency([q["j"] for q in pairs if q["kind"] == k]) for k in PAIRED},
    }
    per_set = {}
    for st in sorted({q["set"] for q in pairs}):
        sp = [q["j"] for q in pairs if q["set"] == st]
        per_set[st] = {"pc": position_consistency(sp), "pf": preference_fairness(sp), "n": len(sp)}
    rel["per_set"] = per_set
    void = []
    if rel["pc_far"] is None or rel["pc_far"] < TH_PC_FAR:
        void.append(f"position consistency on far rung pairs {_f(rel['pc_far'])} < {TH_PC_FAR}")
    # PF is a FLAG, not a void condition: paper_judging-the-judges.md req. 5 ("Flag |PF| > 0.2"); position bias
    # peaks on near-equal pairs (p. 7) and the both-order rule already turns position-driven picks into ties.
    # Void conditions are RS < 0.85, far-pair PC < 0.8, error rate (req. 2-4).
    if rel["pf"] is None or abs(rel["pf"]) > TH_PF:
        rel.setdefault("flags", []).append(f"|preference fairness| {_f(rel['pf'])} > {TH_PF} (position bias; both-order rule applied)")
    if rel["rs"] is None or rel["rs"] < TH_RS:
        void.append(f"repetition stability {_f(rel['rs'])} < {TH_RS}")
    need = math.ceil(TH_LADDER / 6 * max(1, rel["ladder_n"]))
    if rel["ladder_n"] == 0 or lad_ok < need:
        void.append(f"ladder order {lad_ok}/{rel['ladder_n']} < {need}")
    if err_rate > TH_ERR:
        void.append(f"error rate {err_rate:.3f} > {TH_ERR}")

    # ---------------- Bradley-Terry
    def rk_free(x: str):
        k = rung_index(x)
        return k if k is not None else x

    def rk(x: str):  # anchored position: rung index, or the valid level's perceptual position
        return pos_of[x] if x in pos_of else rk_free(x)

    ctrl = [(rk(q["a"]), rk(q["b"]), q["s"]) for q in pairs if q["kind"] in ("ladder", "far")]
    ours = [("ours", rk(q["b"]), q["s"]) for q in pairs if q["kind"] == "ours"]
    comps = ours + ctrl
    fit = bt.ladder_position(comps)
    S = fit["S"].get("ours")
    at_top = False
    if valid and ours:
        top = valid["levels"][-1]["rep"]
        fr_top: dict[str, list] = {}
        for q in pairs:
            if q["kind"] == "ours" and q["b"] == top:
                fr_top.setdefault(q["framing"], []).append(q["s"])
        ours_frs = {q["framing"] for q in pairs if q["kind"] == "ours"}
        at_top = bool(fr_top) and set(fr_top) == ours_frs and all(s == 1.0 for v in fr_top.values() for s in v)
        if at_top:
            S = 10.0

    def stat(sample):
        return bt.ladder_position(sample)["S"].get("ours", float("nan"))

    ci = bt.bootstrap(comps, stat, n=n_boot, seed=seed) if ours else {"lo": None, "hi": None, "median": None, "n": 0}
    free = bt.free_position([("ours", rk_free(q["b"]), q["s"]) for q in pairs if q["kind"] == "ours"]
                            + [(rk_free(q["a"]), rk_free(q["b"]), q["s"]) for q in pairs if q["kind"] in ("ladder", "far")])
    per_framing = {}
    for fr in sorted({q["framing"] for q in pairs if q["kind"] == "ours"}):
        fc = [("ours", rk(q["b"]), q["s"]) for q in pairs if q["kind"] == "ours" and q["framing"] == fr]
        ff = bt.ladder_position(fc, fixed_beta=fit["beta"])
        fci = bt.bootstrap(fc, lambda smp: bt.ladder_position(smp, fixed_beta=fit["beta"])["S"].get("ours", float("nan")),
                           n=max(100, n_boot // 5), seed=seed + 1)
        per_framing[fr] = {"S": ff["S"]["ours"], "lo": fci["lo"], "hi": fci["hi"], "n": len(fc),
                           "win_rate": sum(c[2] for c in fc) / len(fc)}
    vs_rung = {}
    for k in range(N_RUNGS):
        ss = [q["s"] for q in pairs if q["kind"] == "ours" and rung_index(q["b"]) == k]
        if ss:
            vs_rung[f"L{k}"] = {"ours_score": sum(ss) / len(ss), "n": len(ss),
                                "wins": sum(s == 1 for s in ss), "ties": sum(s == 0.5 for s in ss),
                                "losses": sum(s == 0 for s in ss)}
    knob = _knobs([q for q in pairs if q["kind"] == "knob"])
    flips = [q for q in pairs if q["s"] == 0.5 and "C" not in q["j"]]
    return {
        "rounds": [p["round"] for p in parsed],
        "bench_hash": next(iter(hashes)),
        "prompt_hash": _one({p["key"].get("prompt_hash") for p in parsed}),
        "base": _one({p["key"].get("base") for p in parsed}),
        "void": bool(void), "void_reasons": void, "reliability": rel,
        "S": S, "S_raw": fit["pos"].get("ours"), "ci": [ci["lo"], ci["hi"]], "boot_n": ci["n"],
        "beta": fit["beta"], "elo": {"ours": bt.elo(fit["beta"] * fit["pos"].get("ours", 0.0)),
                                     **({r: bt.elo(fit["beta"] * v) for r, v in pos_of.items()} if valid else
                                        {f"L{k}": bt.elo(fit["beta"] * k) for k in range(N_RUNGS)})} if ours else {},
        "valid_ladder": valid, "at_top": at_top,
        "free_fit": free, "per_framing": per_framing, "vs_rung": vs_rung, "knobs": knob,
        "position_flips": len(flips), "defects_ours": defects, "tells": tells,
        "errors": [e for p in parsed for e in p["errors"]], "missing": [m for p in parsed for m in p["missing"]],
    }


def _knobs(qs: list[dict]) -> dict:
    """ours vs knob_<name>_<v>: ours' mean score per variant, and the variant where ours stops losing."""
    out: dict[str, dict] = {}
    for q in qs:
        nm = q["b"][len("knob_"):]
        name, v = nm.rsplit("_", 1) if "_" in nm else (nm, "")
        out.setdefault(name, {}).setdefault(v, []).append(q["s"])

    def key(v):
        try:
            return (0, -float(v))
        except ValueError:
            return (1, v)
    res = {}
    for name, d in out.items():
        rows = [{"value": v, "ours_score": sum(s) / len(s), "n": len(s)} for v, s in sorted(d.items(), key=lambda x: key(x[0]))]
        eq = next((r["value"] for r in rows if r["ours_score"] >= 0.5), None)
        res[name] = {"variants": rows, "ours_ties_at": eq}
    return res


def _one(vals: set):
    """A single value, or the sorted list when merged rounds differ."""
    return next(iter(vals)) if len(vals) == 1 else sorted(vals, key=str)


def _f(x, nd=2):
    return "n/a" if x is None else f"{x:.{nd}f}"


def score_round(asset: str, round_n: int, merge: list[int] | None = None, partial: bool = False,
                n_boot: int = 1000, out_root: Path = OUT, write_report: bool = True, log=print) -> dict:
    out_root = Path(out_root)
    ad = out_root / asset
    rounds = [round_n] + [m for m in (merge or []) if m != round_n]
    parsed = [parse_round(ad / f"round_{r}", partial) for r in rounds]
    j3 = analyze(parsed, n_boot=n_boot)
    j3["asset"] = asset
    rd = ad / f"round_{round_n}"
    setup = read_json(rd / "judge_setup.json")
    if setup:
        j3["judge_setup"] = setup
    write_json(rd / "j3.json", j3)
    rel = j3["reliability"]
    log(f"{asset} round {round_n} (rounds {j3['rounds']}): S = {_f(j3['S'])} "
        f"[{_f(j3['ci'][0])}, {_f(j3['ci'][1])}]  {'VOID' if j3['void'] else 'valid'}"
        + (f"  (validated ladder, K {j3['valid_ladder']['K']})" if j3.get("valid_ladder") else "")
        + (f"  at or above the ladder top (ref {j3['base']})" if j3.get("at_top") else ""))
    log(f"  reliability: PC_far {_f(rel['pc_far'])} PF {_f(rel['pf'])} RS {_f(rel['rs'])} "
        f"ladder {rel['ladder_correct']}/{rel['ladder_n']} errors {rel['error_rate']:.3f} ties {rel['tie_rate']:.2f}")
    for r in j3["void_reasons"]:
        log(f"  VOID: {r}")
    for fr, v in j3["per_framing"].items():
        log(f"  framing {fr:24} S {_f(v['S'])} [{_f(v['lo'])}, {_f(v['hi'])}]")
    if j3["defects_ours"]:
        log("  OUR defects (un-blinded):")
        for d in j3["defects_ours"][:40]:
            log(f"   - [{d['framing']} vs {d['vs']}] {d['where']}: {d['what']}")
    if write_report:
        from .. import report
        report.build(asset, round_n, j3=j3, out_root=out_root, log=log)
    return j3


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("asset")
    ap.add_argument("--round", type=int, required=True)
    ap.add_argument("--merge", default="", help="comma list of earlier rounds to pool (same bench hash only)")
    ap.add_argument("--partial", action="store_true")
    ap.add_argument("--boot", type=int, default=1000)
    ap.add_argument("--no-report", action="store_true")
    a = ap.parse_args(argv)
    try:
        j3 = score_round(a.asset, a.round, [int(x) for x in a.merge.split(",") if x.strip()], a.partial, a.boot,
                         write_report=not a.no_report)
    except ScoreError as e:
        print(f"score: {e}", file=sys.stderr)
        return 2
    return 1 if j3["void"] else 0


if __name__ == "__main__":
    sys.exit(main())
