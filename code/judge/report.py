"""C23 verdict: J1 (measure.json) + J3 (j3.json) + J4 status (calib/result.json) -> report.json + report.md.

  python -m assetgen.judge.report hydrant --round 0      # rebuild from round_0/j3.json and the current J1 / J4 files

Inputs (each optional except J3 for a J3 verdict):
  J1  assetgen/out/judge/<asset>/measure.json (lane metrics): any nested dict with "status": PASS|WARN|FAIL is a check.
  J3  assetgen/out/judge/<asset>/round_<n>/j3.json (assetgen.judge.pairwise.score).
  J4  assetgen/out/judge/calib/result.json (lane calib): "trusted" bool, agreement / self_agreement / kappa / tau.
10/10 (C23 Verdict) = every J1 check PASS AND J3 valid (not VOID) AND S >= 9.5 AND bootstrap CI lower bound >= 9.
Otherwise the score is J3's S (at most 9.9), or none when J3 is VOID / missing.
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

from .pairwise.common import OUT, read_json, write_json

S_BAR, CI_BAR = 9.5, 9.0


def j1_checks(measure) -> list[dict]:
    """Flatten every {"status": PASS|WARN|FAIL, ...} dict in measure.json into rows {check, status, value, why}."""
    rows: list[dict] = []

    def walk(x, path):
        if isinstance(x, dict):
            st = x.get("status")
            if isinstance(st, str) and st.upper() in ("PASS", "WARN", "FAIL"):
                rows.append({"check": "/".join(path) or "(root)", "status": st.upper(), "value": x.get("value"),
                             "ref": [x.get("ref_p10"), x.get("ref_p90")], "why": x.get("why", "")})
                return
            for k, v in x.items():
                walk(v, path + [str(k)])
        elif isinstance(x, list):
            for i, v in enumerate(x):
                walk(v, path + [str(v.get("name", i)) if isinstance(v, dict) else str(i)])
    walk(measure, [])
    return rows


def j4_status(calib) -> dict:
    if not isinstance(calib, dict):
        return {"status": "not yet run", "trusted": None}
    trusted = calib.get("trusted")
    if trusted is None and calib.get("agreement") is not None and calib.get("self_agreement") is not None:
        a, s = calib["agreement"], calib["self_agreement"]
        trusted = a >= 0.75 and a >= 0.85 * s  # C23 J4
    keys = ("agreement", "self_agreement", "kappa", "tau", "n")
    return {"status": "trusted" if trusted else "not trusted", "trusted": bool(trusted),
            **{k: calib.get(k) for k in keys if k in calib}}


def verdict(j1: list[dict] | None, j3: dict | None) -> dict:
    j1_pass = bool(j1) and all(r["status"] == "PASS" for r in j1)
    j3_ok = bool(j3) and not j3.get("void") and j3.get("S") is not None
    S = j3.get("S") if j3 else None
    lo = (j3.get("ci") or [None])[0] if j3 else None
    ten = j1_pass and j3_ok and S >= S_BAR and lo is not None and lo >= CI_BAR
    why = []
    if not j1:
        why.append("J1 not measured")
    elif not j1_pass:
        why.append(f"J1: {sum(r['status'] == 'FAIL' for r in j1)} FAIL, {sum(r['status'] == 'WARN' for r in j1)} WARN")
    if not j3:
        why.append("J3 not judged")
    elif j3.get("void"):
        why.append("J3 round VOID: " + "; ".join(j3.get("void_reasons", [])))
    elif S is not None and (S < S_BAR or lo is None or lo < CI_BAR):
        why.append(f"J3 S {S:.2f} (CI lo {lo if lo is None else round(lo, 2)}) below {S_BAR} / {CI_BAR}")
    score = 10.0 if ten else (min(round(S, 1), 9.9) if j3_ok else None)
    return {"ten": ten, "score": score, "why": why}


def build(asset: str, round_n: int, j3: dict | None = None, out_root: Path = OUT, log=print) -> dict:
    out_root = Path(out_root)
    rd = out_root / asset / f"round_{round_n}"
    j3 = j3 if j3 is not None else read_json(rd / "j3.json")
    measure = read_json(out_root / asset / "measure.json")
    j1 = j1_checks(measure) if measure is not None else None
    j4 = j4_status(read_json(out_root / "calib" / "result.json"))
    v = verdict(j1, j3)
    rep = {"asset": asset, "round": round_n, "created": time.strftime("%Y-%m-%d %H:%M:%S"),
           "bench_hash": (j3 or {}).get("bench_hash"), "prompt_hash": (j3 or {}).get("prompt_hash"),
           **v,
           "j1": {"present": j1 is not None, "checks": j1 or [],
                  "counts": {s: sum(r["status"] == s for r in (j1 or [])) for s in ("PASS", "WARN", "FAIL")}},
           "j3": None if not j3 else {k: j3.get(k) for k in (
               "rounds", "S", "S_raw", "ci", "boot_n", "void", "void_reasons", "reliability", "per_framing",
               "vs_rung", "knobs", "free_fit", "elo", "position_flips", "defects_ours", "base", "judge_setup",
               "valid_ladder", "at_top")},
           "j4": j4}
    write_json(rd / "report.json", rep)
    (rd / "report.md").write_text(render_md(rep), encoding="utf-8")
    log(f"report: {asset} round {round_n}: {'10/10' if v['ten'] else v['score']}  ({'; '.join(v['why']) or 'all bars met'})"
        f"  -> {rd / 'report.md'}")
    return rep


def _f(x, nd=2):
    return "n/a" if x is None else f"{x:.{nd}f}" if isinstance(x, (int, float)) else str(x)


def render_md(r: dict) -> str:
    L = [f"# Judge report: {r['asset']} round {r['round']}", "",
         f"**Verdict: {'10/10' if r['ten'] else (str(r['score']) + '/10') if r['score'] is not None else 'no score'}**"
         + (f"  ({'; '.join(r['why'])})" if r["why"] else ""), "",
         f"Bench hash `{r['bench_hash']}`, critic prompt `{r['prompt_hash']}`, built {r['created']}.",
         "Rule (C23): 10/10 = every J1 check PASS and J3 valid with S >= 9.5 and CI lower bound >= 9.", ""]
    L += ["## J1 measurements", ""]
    if not r["j1"]["present"]:
        L += ["Not measured (`python -m assetgen.judge.measure <asset>`).", ""]
    else:
        c = r["j1"]["counts"]
        L += [f"{c['PASS']} PASS, {c['WARN']} WARN, {c['FAIL']} FAIL.", "", "| check | status | value | ref P10-P90 | why |",
              "|---|---|---|---|---|"]
        for x in r["j1"]["checks"]:
            ref = x["ref"] if any(v is not None for v in x["ref"]) else ""
            L.append(f"| {x['check']} | {x['status']} | {_f(x['value'], 3)} | {ref} | {x['why']} |")
        L.append("")
    j3 = r["j3"]
    L += ["## J3 pairwise ladder position", ""]
    if not j3:
        L += ["Not judged (`python -m assetgen.judge.pairwise.make` / `score`).", ""]
    else:
        vl = j3.get("valid_ladder")
        scale = (f"the validated ladder ({vl['K']} levels, run {vl.get('run')}; lowest level = 0, top level = 10)"
                 if vl else "the ladder L0..L10")
        if j3.get("at_top"):
            L += [f"**At or above the ladder top (ref {j3['base']})**: ours beat the top level in every framing "
                  "(both orders agree), so S = 10.", ""]
        L += [f"S = **{_f(j3['S'])}** on {scale} (95% bootstrap CI {_f(j3['ci'][0])} - {_f(j3['ci'][1])}, "
              f"{j3['boot_n']} resamples; rounds {j3['rounds']}; base {j3['base']}). "
              f"Free-fit cross-check S = {_f((j3.get('free_fit') or {}).get('S'))}, rung-order tau "
              f"{_f((j3.get('free_fit') or {}).get('tau'))}.", ""]
        if j3["void"]:
            L += ["**Round VOID**: " + "; ".join(j3["void_reasons"]), ""]
        if (j3.get("reliability") or {}).get("flags"):
            L += ["Flags (reported, not voiding): " + "; ".join(j3["reliability"]["flags"]), ""]
        if vl:
            L += ["Valid levels (merged rungs the judge cannot tell apart; `python -m assetgen.judge.pairwise.ladder`):", "",
                  "| level | rungs | opponent | position |", "|---|---|---|---|"]
            L += [f"| {lv['name']} | {'+'.join(lv['rungs'])} | {lv['rep']} | {lv['pos']:.2f} |" for lv in vl["levels"]]
            L.append("")
        rel = j3["reliability"]
        L += ["| reliability | value | bar |", "|---|---|---|",
              f"| position consistency, rung pairs >= 4 apart | {_f(rel['pc_far'])} (n {rel['n_far']}) | >= 0.8 |",
              f"| preference fairness | {_f(rel['pf'])} | flag above 0.2 |",
              f"| repetition stability | {_f(rel['rs'])} (n {rel['n_rep']}) | >= 0.85 |",
              f"| ladder order, pairs 2 apart ({'valid levels' if vl else 'rungs'}) | {rel['ladder_correct']}/{rel['ladder_n']} | >= 5/6 |",
              f"| error rate | {_f(rel['error_rate'], 3)} ({rel['n_errors']}/{rel['n_images']}) | <= 0.05 |",
              f"| position consistency, all pairs (info) | {_f(rel['pc_all'])} (n {rel['n_pairs']}) | |",
              f"| tie rate (info) | {_f(rel['tie_rate'])} | |", ""]
        if j3["per_framing"]:
            L += ["Per framing (which views fall short):", "", "| framing | S | CI | ours win rate |", "|---|---|---|---|"]
            for fr, v in sorted(j3["per_framing"].items(), key=lambda kv: kv[1]["S"]):
                L.append(f"| {fr} | {_f(v['S'])} | {_f(v['lo'])} - {_f(v['hi'])} | {_f(v['win_rate'])} |")
            L.append("")
        if j3["vs_rung"]:
            L += ["Ours vs each rung (both orders combined, all framings):", "", "| rung | ours score | W/T/L |",
                  "|---|---|---|"]
            for k, v in j3["vs_rung"].items():
                L.append(f"| {k} | {_f(v['ours_score'])} | {v['wins']}/{v['ties']}/{v['losses']} |")
            L.append("")
        if j3.get("knobs"):
            L += ["Per-knob diagnosis (ours vs the professional asset with ONE knob degraded; `ties at` = the least "
                  "degraded value where ours stops losing):", ""]
            for name, v in j3["knobs"].items():
                rows = ", ".join(f"{x['value']}: {_f(x['ours_score'])}" for x in v["variants"])
                L.append(f"- {name}: ties at {v['ours_ties_at']}; {rows}")
            L.append("")
        else:
            L += ["Per-knob diagnosis: not judged this round (`make --knobs`).", ""]
        if j3["defects_ours"]:
            L += ["Defects of OUR images (un-blinded):", ""]
            for d in j3["defects_ours"][:60]:
                L.append(f"- [{d['framing']} vs {d['vs']}] {d['where']}: {d['what']}")
            L.append("")
    j4 = r["j4"]
    L += ["## J4 human calibration", "",
          "J4: not yet run." if j4["status"] == "not yet run" else
          f"J4: {j4['status']} (" + ", ".join(f"{k} {_f(v)}" for k, v in j4.items() if k not in ("status", "trusted")) + ")",
          ""]
    return "\n".join(L)


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("asset")
    ap.add_argument("--round", type=int, required=True)
    a = ap.parse_args(argv)
    build(a.asset, a.round)
    return 0


if __name__ == "__main__":
    sys.exit(main())
