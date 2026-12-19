"""J3 self-test on a synthetic ladder (no Blender, no critic agents).

  python -m assetgen.judge.pairwise.selftest [--keep]

Builds a fake round + ladder (L0..L10, same bench hash) in a temp folder, runs `make`, then simulates critics
from the hidden key (simulation only: a real critic never sees it): P(LEFT) from the quality gap with a per-image
noise term shared by identical repeats, a tie band, and optional position bias. Checks:
  1. good critic: round valid, BT recovers ours' true position (|S - S_true| <= 0.8, CI covers it), the framing
     made deliberately worse ranks lowest, the far rung pairs are consistent.
  2. LEFT-biased critic: preference fairness < -0.2 -> VOID.
  3. random critic: ladder order / position consistency fail -> VOID.
  4. 10 % of answers missing -> error rate > 0.05 -> VOID.
  5. merging rounds with different bench hashes is refused.
  6. report: 10/10 rule (J1 all PASS + S >= 9.5 + CI lo >= 9), J1 FAIL blocks it, VOID blocks it.
  7. set sizes <= 60, both orders + repeats in one set, never adjacent; key.json outside the set folders.
  8. bt: anchored fit recovers a known position from exact probabilities; tie = half win.
  9. ladder validation (assetgen.judge.pairwise.ladder) on a synthetic NON-monotone ladder (L0 > L1, L9 > L10,
     L4 = L5 = L6, and 'whole' blind above L3): plan (k/k+1 + k/k+2, both orders, no far, neutral blind path),
     merged valid ladder (>= 5 levels, the inverted / flat rungs merged, positions monotone 0..10), 'whole' flagged;
     an asset round on it scores sanely (valid, S near truth, opponents = level reps, no control on a framing that
     failed to separate it), ours above the top in every framing -> S = 10 "at or above the ladder top", a 3-level
     ladder is REJECTED and make refuses it.
Exit 0 if every check passes.
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path

import numpy as np

from .. import bt, report
from .common import N_RUNGS, read_json, write_json
from .make import make_round
from .score import ScoreError, score_round

TRUE_S = 6.3
WORSE = "crop:"  # first sampled crop framing gets ours - 2.5


def _img(path: Path, q: float, seed: int, size: int = 48) -> None:
    from PIL import Image
    rng = np.random.default_rng(seed)
    base = np.full((size, size, 3), 128.0)
    base += rng.normal(0, 4 + 6 * q, (size, size, 1))
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).save(path)


def build_fixture(root: Path, asset: str = "synth", round_n: int = 0, bench: str = "benchAAA") -> None:
    views = ["front", "back", "left", "right", "top"]
    names = ["whole", "far"] + [f"crops/{v}_{i}" for v in views for i in range(3)]

    def fill(d: Path, q: float, salt: int):
        for j, n in enumerate(names):
            _img(d / f"{n}.png", q, salt * 100 + j)
            _img(d / f"{n}_n.png", q, salt * 100 + j + 50)
    rd = root / asset / f"round_{round_n}"
    fill(rd, TRUE_S, 99)
    write_json(rd / "bench.json", {"bench_hash": bench, "ladder_base": "synthbase"})
    lad = root / "ladder" / "synthbase"
    write_json(lad / "bench.json", {"bench_hash": "benchAAA"})
    if not (lad / "L10").exists():
        for k in range(N_RUNGS):
            fill(lad / f"L{k}", k, k)


def simulate(key: dict, rd: Path, alpha=1.2, bias=0.0, sig_img=0.6, sig_q=0.15, tie=0.25, drop=0.0, seed=0,
             worse: str | None = None) -> None:
    rng = np.random.default_rng(seed)
    img_noise: dict = {}

    def q(item: str, fr: str) -> float:
        if item == "ours":
            return TRUE_S - (2.5 if fr == worse else 0.0)
        return float(item[1:])
    per_set: dict[str, dict] = {s: {} for s in key["sets"]}
    for img, m in key["images"].items():
        if drop and rng.random() < drop:
            continue
        g = key["groups"][m["group"]]
        nk = (m["group"], m["order"], m["left"])
        if nk not in img_noise:
            img_noise[nk] = rng.normal(0, sig_img)
        z = alpha * (q(m["left"], m["framing"]) - q(m["right"], m["framing"])) + bias + img_noise[nk] + rng.normal(0, sig_q)
        j = "[[C]]" if abs(z) < tie else "[[A]]" if z > 0 else "[[B]]"
        dfx = [{"where": f"region {i}", "what": f"synthetic defect {i} ({g['kind']})"} for i in range(3)]
        per_set[m["set"]][img] = {"analysis": "synthetic.", "judgment": j, "tell": "synthetic",
                                  "left_defects": dfx, "right_defects": dfx}
    for st, pairs in per_set.items():
        write_json(rd / f"verdict_{st}.json", {"set": st, "pairs": pairs})


LQ = [1.2, 0.0, 2.5, 4.0, 5.5, 5.5, 5.5, 7.0, 8.5, 9.6, 9.0]  # true quality per rung: inverted ends, flat middle
WHOLE_CAP = 4.0  # 'whole' cannot show anything above this quality


def simulate_q(key: dict, qfun, alpha=1.2, bias=0.0, sig_img=0.6, sig_q=0.15, tie=0.25, seed=0) -> None:
    """Critic simulation from any quality function q(item, framing); verdicts go to key['sets'][s]['verdict']."""
    rng = np.random.default_rng(seed)
    noise: dict = {}
    per_set: dict[str, dict] = {s: {} for s in key["sets"]}
    for img, m in key["images"].items():
        g = key["groups"][m["group"]]
        nk = (g.get("of", m["group"]), m["order"], m["left"])
        if nk not in noise:
            noise[nk] = rng.normal(0, sig_img)
        z = alpha * (qfun(m["left"], m["framing"]) - qfun(m["right"], m["framing"])) + bias + noise[nk] \
            + rng.normal(0, sig_q)
        j = "[[C]]" if abs(z) < tie else "[[A]]" if z > 0 else "[[B]]"
        dfx = [{"where": f"region {i}", "what": "synthetic"} for i in range(3)]
        per_set[m["set"]][img] = {"analysis": "synthetic.", "judgment": j, "tell": "synthetic",
                                  "left_defects": dfx, "right_defects": dfx}
    for st, pairs in per_set.items():
        write_json(Path(key["sets"][st]["verdict"]), {"set": st, "pairs": pairs})


def qfun_for(lq, ours=6.3, cap_whole=True):
    def q(item, fr):
        v = ours if item == "ours" else lq[int(item[1:])]
        return min(v, WHOLE_CAP) if cap_whole and fr == "whole" else v
    return q


def ladder_tests(check, quiet) -> None:
    from . import ladder as LV
    from .make import MakeError
    tmp = Path(tempfile.mkdtemp(prefix="j3_ladder_"))
    try:
        build_fixture(tmp)
        key = LV.make_validation("synthbase", seed=11, out_root=tmp, log=quiet, panel=96,
                                 instructions=tmp / "critics")
        fr = key["framings"]
        gs = list(key["groups"].values())
        check("lv plan: whole + 5 views, no far", "far" not in fr and "whole" in fr and
              len({LV.fclass(f) for f in fr if f.startswith("crop:")}) == 5, str(fr))
        base_g = [g for g in gs if g["kind"] != "rep"]
        check("lv plan: every k/k+1 and k/k+2 per framing", len(base_g) == 19 * len(fr) and all(
            {(int(g["a"][1:]), int(g["b"][1:])) for g in base_g if g["framing"] == f}
            == {(k + d, k) for d in (1, 2) for k in range(11 - d)} for f in fr))
        check("lv plan: 12 repeat groups, both orders", sum(g["kind"] == "rep" for g in gs) == 12
              and len(key["images"]) == 2 * len(key["groups"]))
        rel = [str(Path(s[k]).relative_to(tmp)) for s in key["sets"].values() for k in ("dir", "verdict")]
        check("lv plan: sets <= 60, blind path neutral", max(s["n"] for s in key["sets"].values()) <= 60 and all(
            "ladder" not in r and "synthbase" not in r for r in rel), str(rel[:2]))
        ins = list((tmp / "critics").glob("c_*/instructions.txt"))
        check("lv critic instructions per set", len(ins) == len(key["sets"]) and all(
            "{SET_DIR}" not in p.read_text(encoding="utf-8") for p in ins))
        simulate_q(key, qfun_for(LQ), seed=21)
        v = LV.score_validation("synthbase", n_boot=300, out_root=tmp, log=quiet)
        lvl = {r: lv["level"] for lv in v["levels"] for r in lv["rungs"]}
        names = " | ".join("+".join(lv["rungs"]) for lv in v["levels"])
        check("lv: valid ladder, >= 5 levels", v["status"] == "valid" and v["K"] >= 5, f"K {v['K']}: {names}; {v['why']}")
        check("lv: inverted ends merged", lvl["L0"] == lvl["L1"] and lvl["L9"] == lvl["L10"], names)
        check("lv: flat middle merged", lvl["L4"] == lvl["L5"] == lvl["L6"], names)
        pos = [lv["pos"] for lv in v["levels"]]
        check("lv: positions 0..10 increasing", pos[0] == 0 and abs(pos[-1] - 10) < 1e-9 and all(
            b > a for a, b in zip(pos, pos[1:])), str([round(x, 2) for x in pos]))
        wf = v["framings"]["whole"]
        top_lv = lvl["L4"]
        check("lv: whole flagged blind in the upper levels", any(i >= top_lv - 1 for i in wf["fails_adjacent"])
              and not any(i >= top_lv for i, j in wf["separates"]), wf["note"])
        check("lv: valid.json + validation.md written", (tmp / "ladder" / "synthbase" / "valid.json").exists()
              and (tmp / "ladder" / "synthbase" / "lv_0" / "validation.md").exists())

        # asset round on the valid ladder
        k2 = make_round("synth", 0, seed=7, out_root=tmp, log=quiet, panel=96)
        reps = [lv["rep"] for lv in v["levels"]]
        opp = {g["b"] for g in k2["groups"].values() if g["kind"] == "ours"}
        check("asset round: opponents = valid level reps", opp == set(reps), f"{sorted(opp)} vs {reps}")
        lad_c = [g for g in k2["groups"].values() if g["kind"] == "ladder"]
        ok_fr = all([lvl[g["b"]], lvl[g["a"]]] in v["framings"][g["framing"]]["separates"] and g["framing"] != "far"
                    for g in lad_c)
        check("asset round: 6 controls >= 2 levels apart on separating framings",
              len(lad_c) == 6 and ok_fr and all(lvl[g["a"]] - lvl[g["b"]] >= 2 for g in lad_c),
              str([(g["a"], g["b"], g["framing"]) for g in lad_c]))
        simulate_q(k2, qfun_for(LQ, 6.3), seed=31)
        j3 = score_round("synth", 0, n_boot=200, out_root=tmp, log=quiet)
        qlev = [float(np.mean([LQ[int(r[1:])] for r in lv["rungs"]])) for lv in v["levels"]]
        truth = float(np.interp(6.3, qlev, pos))
        check("asset round on valid ladder: valid, S near truth", not j3["void"] and abs(j3["S"] - truth) <= 1.2,
              f"S {j3['S']:.2f} truth {truth:.2f}; {j3['void_reasons']}; ladder {j3['reliability']['ladder_correct']}"
              f"/{j3['reliability']['ladder_n']}")
        # ours above the top level everywhere -> S = 10, at top
        build_fixture(tmp, round_n=1)
        k3 = make_round("synth", 1, seed=8, out_root=tmp, log=quiet, panel=96)
        simulate_q(k3, qfun_for(LQ, 13.0, cap_whole=False), seed=32)
        j3 = score_round("synth", 1, n_boot=100, out_root=tmp, log=quiet)
        md = (tmp / "synth" / "round_1" / "report.md").read_text(encoding="utf-8")
        check("ours above top: S = 10, 'at or above the ladder top'", j3["at_top"] and j3["S"] == 10.0
              and "at or above the ladder top (ref synthbase)" in md.lower().replace("**", ""), f"S {j3['S']}")
        try:
            score_round("synth", 1, merge=[0], n_boot=20, out_root=tmp, log=quiet, write_report=False)
            merged = True
        except ScoreError:
            merged = False
        check("rounds on the same valid ladder merge", merged)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    tmp = Path(tempfile.mkdtemp(prefix="j3_ladder_rej_"))
    try:
        build_fixture(tmp)
        key = LV.make_validation("synthbase", seed=12, out_root=tmp, log=quiet, panel=96)
        simulate_q(key, qfun_for([0, 0, 0, 0, 3, 3, 3, 3, 6, 6, 6], cap_whole=False), seed=22)
        v = LV.score_validation("synthbase", n_boot=200, out_root=tmp, log=quiet)
        check("3-level ladder REJECTED with reason", v["status"] == "rejected" and v["K"] < 5 and bool(v["why"]),
              f"K {v['K']}: {v['why'][:1]}")
        try:
            make_round("synth", 0, seed=7, out_root=tmp, log=quiet, panel=96)
            refused = False
        except MakeError as e:
            refused = "rejected" in str(e)
        check("make refuses a rejected ladder", refused)
        k = make_round("synth", 0, seed=7, out_root=tmp, log=quiet, panel=96, raw_ladder=True)
        check("--raw-ladder keeps the 11-rung plan", "valid" not in k and
              sum(g["kind"] == "ladder" for g in k["groups"].values()) == 6)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def run(keep: bool = False) -> int:
    tmp = Path(tempfile.mkdtemp(prefix="j3_selftest_"))
    ok_all = []

    def check(name: str, cond: bool, info: str = "") -> None:
        ok_all.append(bool(cond))
        print(f"  {'ok ' if cond else 'BAD'} {name}" + (f"  ({info})" if info else ""))

    quiet = lambda *a, **k: None
    try:
        # 8. bt unit checks
        comps = []
        for k in range(N_RUNGS):
            p = float(bt.sigmoid(1.0 * (TRUE_S - k)))
            comps += [("ours", k, 1.0)] * round(100 * p) + [("ours", k, 0.0)] * round(100 * (1 - p))
        fit = bt.ladder_position(comps)
        check("bt anchored fit recovers position", abs(fit["S"]["ours"] - TRUE_S) < 0.15, f"S {fit['S']['ours']:.2f}")
        t = bt.fit_bt([("x", "y", 0.5)] * 10, pinned={"y": 0.0})
        check("bt tie = half win", abs(t["x"]) < 1e-3, f"x {t['x']:.4f}")
        check("elo c=400", abs(bt.elo(math.log(10)) - 1400) < 1e-6)

        # 1. good critic
        build_fixture(tmp)
        rd = tmp / "synth" / "round_0"
        key = make_round("synth", 0, seed=7, out_root=tmp, log=quiet, panel=128)
        worse = next(f for f in key["framings"] if f.startswith("crop:"))
        sizes = [s["n"] for s in key["sets"].values()]
        check("sets <= 60 images", max(sizes) <= 60, f"{len(sizes)} sets {sizes}")
        same = all(len({key["images"][i]["set"] for i in key["images"] if key["images"][i]["group"] == g}) == 1
                   for g in key["groups"])
        check("both orders / repeats share a set", same)
        adj = 0
        for st in key["sets"]:
            seq = [p["pair"] for p in read_json(Path(key["sets"][st]["dir"]) / "pairs.json")["pairs"]]
            adj += sum(key["images"][a]["group"] == key["images"][b]["group"] for a, b in zip(seq, seq[1:]))
        check("copies never adjacent", adj == 0, f"{adj} adjacent")
        check("key.json outside set folders", not any(Path(s["dir"]).joinpath("key.json").exists()
                                                       for s in key["sets"].values()))
        kinds = [g["kind"] for g in key["groups"].values()]
        check("plan: 6 ladder, 4 far, 12 rep, 11 x framings ours",
              kinds.count("ladder") == 6 and kinds.count("far") == 4 and kinds.count("rep") == 12
              and kinds.count("ours") == 11 * len(key["framings"]), f"framings {key['framings']}")
        simulate(key, rd, seed=1, worse=worse)
        j3 = score_round("synth", 0, n_boot=200, out_root=tmp, log=quiet)
        rel = j3["reliability"]
        check("good critic: round valid", not j3["void"], "; ".join(j3["void_reasons"]))
        truth = TRUE_S - 2.5 / len(key["framings"])  # one framing planted 2.5 rungs worse
        check("good critic: S recovered", abs(j3["S"] - truth) <= 0.6, f"S {j3['S']:.2f} truth {truth:.2f}")
        check("good critic: CI covers truth", j3["ci"][0] - 0.2 <= truth <= j3["ci"][1] + 0.2,
              f"[{j3['ci'][0]:.2f}, {j3['ci'][1]:.2f}]")
        low = min(j3["per_framing"], key=lambda f: j3["per_framing"][f]["S"])
        check("good critic: weak framing found", low == worse, f"lowest {low}, planted {worse}")
        check("good critic: PC_far / PF / RS", rel["pc_far"] >= 0.8 and abs(rel["pf"]) <= 0.2 and rel["rs"] >= 0.85,
              f"PC {rel['pc_far']:.2f} PF {rel['pf']:.2f} RS {rel['rs']:.2f}")
        check("report written", (rd / "report.json").exists() and (rd / "report.md").exists())

        # 2. LEFT-biased critic
        simulate(key, rd, bias=2.5, seed=2)
        j3 = score_round("synth", 0, n_boot=50, out_root=tmp, log=quiet, write_report=False)
        check("biased critic: PF flags primacy, VOID", j3["void"] and j3["reliability"]["pf"] < -0.2,
              f"PF {j3['reliability']['pf']:.2f}; {j3['void_reasons']}")
        # 3. random critic
        simulate(key, rd, alpha=0.0, sig_img=1.0, seed=3)
        j3 = score_round("synth", 0, n_boot=50, out_root=tmp, log=quiet, write_report=False)
        check("random critic: VOID", j3["void"] and (j3["reliability"]["ladder_correct"] < 5
                                                    or j3["reliability"]["pc_far"] < 0.8), f"{j3['void_reasons']}")
        # 4. missing answers
        simulate(key, rd, seed=4, drop=0.1)
        j3 = score_round("synth", 0, n_boot=50, out_root=tmp, log=quiet, write_report=False)
        check("10% missing: error-rate VOID", j3["void"] and j3["reliability"]["error_rate"] > 0.05,
              f"err {j3['reliability']['error_rate']:.3f}")
        # 5. merge refusal
        build_fixture(tmp, round_n=1, bench="benchBBB")
        write_json(tmp / "ladder" / "synthbase" / "bench.json", {"bench_hash": "benchBBB"})
        k1 = make_round("synth", 1, seed=8, out_root=tmp, log=quiet, panel=128)
        simulate(k1, tmp / "synth" / "round_1", seed=5)
        try:
            score_round("synth", 1, merge=[0], n_boot=20, out_root=tmp, log=quiet, write_report=False)
            refused = False
        except ScoreError:
            refused = True
        check("merge with different bench hash refused", refused)
        try:
            make_round("synth", 1, seed=9, out_root=tmp, log=quiet, force=True)
            again = True
        except Exception:
            again = False
        check("judged pair set is never rebuilt", not again)

        # 6. report rule
        good = {"S": 9.8, "ci": [9.2, 10.0], "void": False}
        j1p = [{"check": "x", "status": "PASS"}]
        check("10/10 when J1 pass + S 9.8 + lo 9.2", report.verdict(j1p, good)["ten"])
        check("no 10/10 when CI lo 8.8", not report.verdict(j1p, dict(good, ci=[8.8, 10]))["ten"])
        check("no 10/10 when J1 FAIL", not report.verdict([{"check": "x", "status": "FAIL"}], good)["ten"])
        check("no 10/10 when VOID", not report.verdict(j1p, dict(good, void=True))["ten"])
        check("no 10/10 without J1", not report.verdict(None, good)["ten"])
        rows = report.j1_checks({"albedo": {"status": "PASS", "value": 1}, "mats": [{"name": "paint", "n": {"status": "WARN"}}]})
        check("J1 flattening", [r["status"] for r in rows] == ["PASS", "WARN"], json.dumps([r["check"] for r in rows]))

        # 9. ladder validation
        ladder_tests(check, quiet)
    finally:
        if keep:
            print(f"  kept {tmp}")
        else:
            shutil.rmtree(tmp, ignore_errors=True)
    n_ok = sum(ok_all)
    print(f"J3 SELFTEST: {n_ok}/{len(ok_all)}")
    return 0 if n_ok == len(ok_all) else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--keep", action="store_true")
    a = ap.parse_args(argv)
    return run(a.keep)


if __name__ == "__main__":
    sys.exit(main())
