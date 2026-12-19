# Lane pairwise (J3 judge)

## User / orchestrator

You are lane **pairwise** in the game2 swarm (repo game2, Windows, Git Bash + PowerShell, Python numpy/scipy/pillow). Read first: CLAUDE.md, swarm/blackboard.md (contract C23 J3 + Verdict, your lane row, Shared APIs: implement EXACTLY), swarm/reference/m-judge/code_bench.md (old score.py, gate plugin skeleton), and the extractions paper_gpteval3d.md, paper_mllm-as-a-judge.md, paper_judging-the-judges.md, paper_blendergym.md, paper_3dcodebench.md, paper_3dgen-bench.md, paper_3d-defectbench.md. Also read assetgen/bench/CRITIC.md (old prompt; keep its blindness rules).

Scope (write only here): `assetgen/judge/pairwise/**`, `assetgen/judge/bt.py`, `assetgen/judge/report.py`, `harness/gates/judge.py`, `harness/gates/bench.py`, `swarm/journal/pairwise.md`. (Lane metrics creates assetgen/judge/__init__.py; if absent when you start, create an empty one and journal it.) Journal STARTED, LIVE, DONE.

Build J3:
1. `assetgen/judge/pairwise/CRITIC.md`: Part 1 orchestrator protocol, Part 2 the verbatim critic prompt. The critic agent gets one folder of pair images; each pair image = a single composite PNG made by you: LEFT and RIGHT panels side by side, each panel = RGB crop on top + its world-normal crop below, the labels "LEFT"/"RIGHT" drawn in the image, same physical crop. Per pair it writes one short analysis paragraph (no multi-step reasoning), then `[[A]]` (left better), `[[B]]` (right better) or `[[C]]` (equal), the decisive tell, and top-3 located defects per side. Criterion = overall craft of surface, material, wear and edges ("which looks more like a shipped professional asset"). JSON output schema. No names, no code, no scores.
2. `python -m assetgen.judge.pairwise.make <asset> --round N [--base <ladder base>]`: builds the blind set from lane bench's layout (`assetgen/out/judge/<asset>/round_<n>/crops`, `whole.png`, `far.png` and the ladder `assetgen/out/judge/ladder/<base>/L<k>/`): ours vs rungs plan = binary-search-free static plan that works in ONE critic pass: ours vs every rung L0..L10 on a fixed sample of framings (whole, far, and K crops sampled across all views), each pair in BOTH orders (separate pair images, shuffled sequence, random file tokens), + control pairs (rung vs rung: 6 pairs 2 apart for ladder-order check, 4 pairs >= 4 apart for position consistency, 12 fixed control pairs repeated 3x for repetition stability; repeats interleaved). Keep sets ≤ ~60 pair images per critic folder; split into several folders (one fresh critic each) if larger. Hidden `key.json` outside the critic folders. Record bench_hash and prompt hash.
3. `python -m assetgen.judge.pairwise.score <asset> --round N`: validates verdict JSONs (`verdict_<set>.json`), un-blinds, combines both orders (agree = win, disagree = tie 0.5), computes reliability (position consistency, preference fairness, repetition stability, ladder-order accuracy; formulas from paper_judging-the-judges) and VOIDs the round per C23 thresholds; Bradley-Terry MLE (`bt.py`: ties = half wins, rung k pinned at k via anchored fit or fit-then-affine-map onto rung indices, Elo display with c=400 optional) -> ours' ladder position S in [0,10] + 1000-resample bootstrap CI (resample pairs); per-framing positions (which views fall short); un-blinded defect list for OUR images. Refuses to merge rounds with different bench_hash.
4. `assetgen/judge/report.py`: merges J1 (`assetgen/out/judge/<asset>/measure.json` from lane metrics, if present) + J3 + J4 status (`assetgen/out/judge/calib/result.json` from lane calib, if present) into `assetgen/out/judge/<asset>/round_<n>/report.json` + `report.md`, with the C23 10/10 rule.
5. Gate plugins: `harness/gates/judge.py` (gate 13 `judge`, DEFAULT False, `--only judge`: reads latest report per asset, PASS/WARN/FAIL per C23) and retire `harness/gates/bench.py` (make it a no-op SKIP pointing to judge, or remove its registration; keep harness working). Follow the C14 plugin skeleton (harness/gates/_example.py).
6. Self-test `python -m assetgen.judge.pairwise.selftest`: simulate a critic with known position bias / noise on a synthetic ladder, check BT recovers positions, reliability metrics flag the biased critic, VOID logic works.

Until lane bench's renders exist, develop on synthetic images. End: if `assetgen/out/judge/hydrant/round_0/` and the ladder exist, build the hydrant pair set (do NOT run critics: the orchestrator spawns them) and journal its path. Reply ≤ 150 words.

**tool call:** Bash

```
wc -l swarm/blackboard.md swarm/reference/m-judge/*.md assetgen/bench/CRITIC.md harness/gates/_example.py harness/gates/bench.py; ls assetgen/judge assetgen/out/judge 2>&1; ls harness/gates
```

<details><summary>result: Bash</summary>

```
121 swarm/blackboard.md
   133 swarm/reference/m-judge/code_assets.md
   112 swarm/reference/m-judge/code_bench.md
   122 swarm/reference/m-judge/code_matlib.md
    48 swarm/reference/m-judge/paper_3d-defectbench.md
    76 swarm/reference/m-judge/paper_3dcodebench.md
    99 swarm/reference/m-judge/paper_3dgen-bench.md
    74 swarm/reference/m-judge/paper_blendergym.md
    66 swarm/reference/m-judge/paper_dists.md
    75 swarm/reference/m-judge/paper_gpteval3d.md
    94 swarm/reference/m-judge/paper_judging-the-judges.md
    65 swarm/reference/m-judge/paper_mllm-as-a-judge.md
    89 swarm/reference/m-judge/paper_pbr-guide.md
    96 swarm/reference/m-judge/paper_textured-mesh-qa.md
    76 swarm/reference/m-judge/paper_vistexres.md
    80 swarm/reference/m-judge/paper_vlmaterial.md
   104 assetgen/bench/CRITIC.md
    15 harness/gates/_example.py
    80 harness/gates/bench.py
  1625 total
ls: cannot access 'assetgen/out/judge': No such file or directory
assetgen/judge:
metrics
__pycache__
_example.py
bench.py
body.py
coverage.py
shape.py
views.py
```

</details>

**tool call:** Grep

```
{
 "pattern": "C23|pairwise|J3|Verdict|Shared API",
 "path": "game2\\swarm\\blackboard.md",
 "output_mode": "content"
}
```

<details><summary>result: Grep</summary>

```
6:Godot rules) except C21, which C23 replaces.
21:## Contract C23: the judge (replaces C21)
22:Four instruments. An asset's verdict = J1 (all checks) + J3 (ladder position), J2 defines the scale, J4 validates J3.
49:**J3 pairwise judge (a vision model, only pairwise).**
66:`python -m assetgen.judge.calib <choices.json>` computes agreement with J3, Cohen's kappa, Kendall tau, self-agreement.
67:J3 is trusted when agreement >= 0.85 x self-agreement (and >= 0.75); until a choices file exists the report says
68:"J4: not yet run" and J1+J3 still score.
75:**Verdict.** `assetgen/out/judge/<asset>/round_<n>/report.json` + `report.md`: J1 table (pass/warn/fail per check per
76:material), J3 position S +- CI and the per-knob diagnosis (which knob ladder ours falls short on), defects, reliability.
85:| **pairwise** | `assetgen/judge/pairwise/**`, `assetgen/judge/bt.py`, `assetgen/judge/report.py`, `harness/gates/judge.py`, `harness/gates/bench.py` | J3: pair sets (both orders, repeats, controls), critic prompt file, verdict validation, Bradley-Terry + bootstrap, reliability metrics, asset report, gate 13 |
90:| **docs** (wave D) | `site/lab/**`, `CLAUDE.md`, `.claude/skills/assetqa/SKILL.md`, `assetgen/review/RUBRIC.md` | site pages for C23 + the 13 papers, lessons, rules |
94:- Wave A (refs, metrics, bench, pairwise, calib) starts now in parallel; APIs are agreed in this file (below).
100:## Shared APIs (agreed; implement exactly)
115:- `python -m assetgen.judge.pairwise.make <asset> 
... [271 more characters cut]
```

</details>

**tool call:** Bash

```
cat swarm/blackboard.md && cat swarm/reference/m-judge/code_bench.md
```

<details><summary>result: Bash</summary>

```
# Blackboard: Milestone "Judge" (M-JD)

Single source of truth. Only the orchestrator edits it; agents append to `swarm/journal/<lane>.md` (`STARTED`,
`LIVE: <thing>`, `DONE`, `REQUESTS: <lane>`). Previous: M-HP (`swarm/archive/blackboard_M-HP.md`, journals in
`swarm/archive/journal_M-HP/`). **All earlier contracts stay in force** (C12, C14, C15, C16, C20, C22, budgets,
Godot rules) except C21, which C23 replaces.

## Goal (user, 2026-12-18)
The C21 blind bench was a flawed instrument: the critic picked the reference in 117/117 framings (no gradient),
0-10 scores drifted (same reference image 6.3-7.4, r = -0.47 with ours), one A/B order, no calibration, one
"most textured" crop, mismatched object references (a lantern for a tank), bench changed mid-run, GLBs not kept.
The user wants the whole system rebuilt on what the literature supports, every part implemented this milestone,
and at the end one fire hydrant rendered on the new system.

Evidence: 13 paper notes in `site/docs/` (3d-defectbench, 3dgen-bench, 3dcodebench, blendergym, gpteval3d, dists,
judging-the-judges, mllm-as-a-judge, matsynth, textured-mesh-qa, vlmaterial, vistexres, pbr-guide) and their
game2 extractions in `swarm/reference/m-judge/paper_*.md`. Code maps: `swarm/reference/m-judge/code_{bench,matlib,assets}.md`.
**Read the extractions your lane cites before coding.** Cite them (`paper_x.md` / page) in code comments where a
number comes from a paper.

## Contract C23: the judge (replaces C21)
Four instrument
... [21012 more characters cut]
```

</details>

**tool call:** Bash

```
cat harness/gates/_example.py harness/gates/bench.py; grep -n "^NUM\|^NAME\|^DEFAULT" harness/gates/*.py; cat assetgen/bench/CRITIC.md
```

<details><summary>result: Bash</summary>

```
"""Template for a plugin gate (contract C14). Copy to harness/gates/<name>.py; files starting with _ are ignored."""
NUM = "99"
NAME = "example"
DEFAULT = False  # True: runs in a plain `python harness/run.py`; False: only with --only example


def run(h):
    g = h.Gate(NUM, NAME)
    g.details.append("PASS something: what was measured")
    return g.set("PASS", "one-line summary")


def selftest(h):
    """Run the gate on a known-bad fixture and check it FAILs. Return (expectations met, total)."""
    return 0, 0
"""Gate 13 `bench` (contract C21): latest blind-bench score per pilot asset, from assetgen/out/bench/<asset>/history.json.

PASS  every pilot asset's latest scored round is 10/10 and was rendered from the current GLB
WARN  below 10, not judged yet, or the GLB changed since the scored render (re-render + re-judge)
Never FAILs: the bench is a target, not a build break. DEFAULT False: only `--only bench`.
Pilot assets and their GLBs: assetgen/bench/refs.json.
"""
from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

NUM = "13"
NAME = "bench"
DEFAULT = False


def check(root: Path, refs: dict, out: Path) -> list[tuple[str, str, str]]:
    """[(status, asset, message)]"""
    res = []
    for asset, cfg in refs["assets"].items():
        glb = root / cfg["glb"]
        hp = out / asset / "history.json"
        hist = json.loads(hp.read_text(encoding="utf-8")) if hp.exists() else []
        rounds = sorted(p.name for p in 
... [10858 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2/swarm/reference/m-judge && cat paper_judging-the-judges.md paper_mllm-as-a-judge.md paper_gpteval3d.md
```

<details><summary>result: Bash</summary>

```
# Judging the Judges (Shi et al., arXiv:2406.07791v9): extraction for the M-JUDGE rebuild

Full note: `site/docs/judging-the-judges.md`.

## Metric definitions
- **Repetition Stability (RS)** (Eq. 1, p. 3; the paper writes it as "RC"):
  - Formula: `RS = mean_j( max_k count_jk / n_j )`, the share of the modal answer over identical re-queries.
  - Range: chance level is about 1/|options|; 1.0 means fully stable.
- **Position Consistency (PC)** (Eq. 2, p. 3): the share of order-permuted series that pick the same winner.
  - Pairs are (original, swapped). Consistent pairs are (A,B), (B,A) and (C,C).
  - Primacy pairs are (A,A), (A,C) and (C,A). Recency pairs are (B,B), (B,C) and (C,B) (Fig. 1b, p. 2).
- **Preference Fairness (PF)** (Eq. 3, p. 4):
  - Raw score: `PF_raw = rcn*irr − pcn*ipr`.
    - pcn and rcn are the primacy and recency pair counts, divided by all pairs.
    - ipr and irr are the primacy and recency shares among inconsistent pairs, with ipr + irr = 1.
  - Scaled score: `PF = (PF_raw − S_min)/(S_max − S_min)·2 − 1`.
    - S_min and S_max are the extreme PF_raw values achievable for that judge and task.
  - Reading it: 0 is fair, + means recency bias, − means primacy bias. ±1 means PC = 0 with every inconsistent pair on one side. PC = 1 gives PF = 0.
- **Overall win rate (owr) and quality gap** (p. 5):
  - `owr = (C_w + (C_t + C_I)/p)/n`, where an order flip counts as a tie.
  - `δq = |owr − 1/p|`, where p is the number of candidates.

## Qual
... [20619 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2/swarm/reference/m-judge && cat paper_blendergym.md paper_3dcodebench.md paper_3dgen-bench.md paper_3d-defectbench.md; ls ../../journal/; cat ../../journal/*.md 2>/dev/null | head -80
```

<details><summary>result: Bash</summary>

```
# paper_blendergym: extraction for the M-JUDGE rebuild

Source: Gu et al., "BlenderGym", arXiv:2504.01786 (2025), 24 pp. Full note: `site/docs/blendergym.md`.

## What it is
- 245 Blender start→goal edit tasks: geometry 50, lighting 40, material 40, blend shape 75, placement 40 (p. 3).
- Final scoring is deterministic against a known goal: photometric loss, N-CLIP (1 − CLIP) and Chamfer distance. There is no human or AI judge (p. 2).
- Inside the generation loop, a **pairwise VLM verifier** picks the candidate render "visually more similar to the goal" (p. 22).
- The paper measures that verifier against humans.

## Protocols
- **Verifier** (pp. 5, 20, 22):
  - Candidates are paired "in sequential order", giving a single-elimination bracket.
  - Both renders are concatenated horizontally beside the goal image, and the answer is "left" or "right".
  - Each pair is shown in **one order only**.
  - The same model generates and verifies.
- **ScaledSelect** (Alg. 1, p. 7): run the bracket k times over a **shuffled** candidate list, then run a bracket among the k winners. k ∈ {1, 2, 4, 8, 16, 32, 64}.
- **Views** (pp. 4, 10):
  - At least 3 fixed, hand-picked views per scene, including one elevated "comprehensive view". Every object appears in at least one view.
  - 2 views go to the model, and the rest are evaluation-only.
- **Human alignment** (p. 6):
  - 1 instance per task. Every pairwise decision the verifier made was re-asked of humans: 7,950 judgments fro
... [28252 more characters cut]
```

</details>

**tool call:** Bash

```
ls assetgen/judge assetgen/judge/metrics assetgen/bench; ls assetgen/out 2>&1 | head; sed -n 800,930p harness/run.py
```

<details><summary>result: Bash</summary>

```
assetgen/bench:
CRITIC.md
__pycache__
fetch_refs.py
refs.json
render.py
score.py

assetgen/judge:
metrics

assetgen/judge/metrics:
bench
buildings
final_back.png
final_face.png
final_far6m.png
final_front.png
final_side.png
final_three_quarter.png
props
r1_back.png
        for d in g.details:
            if d.startswith("FAIL runtime"):
                dead_all.append(d)
            parts = d.split(" ", 2)
            if len(parts) == 3 and parts[0] in ("PASS", "WARN", "FAIL", "SKIP") and parts[1].endswith(":"):
                got[(f"carve_{kind}", "carve", parts[1][:-1])] = (parts[0], parts[2])
    ok = 0
    n = 0
    pending = 0
    for k, want in SELFTEST_EXPECT.items():
        if only and k[0] not in only:
            continue
        if k[0] == "materials_fix" and not mat_args_supported:
            pending += 1
            print(f"... {k[0]:13} {k[1]:9} {k[2]:26} want {want:4} PENDING: check_materials.gd has no --gen-dir/--tex-dir yet (REQUESTS: matlib)")
            continue
        n += 1
        st, msg = got.get(k, ("MISSING", ""))
        good = st == want
        ok += good
        print(f"{'ok ' if good else 'BAD'} {k[0]:13} {k[1]:9} {k[2]:26} want {want:4} got {st:7} {msg[:110]}")
    for d in dead_all:
        print(f"BAD runner died: {d}")
    for m in plugins():
        if hasattr(m, "selftest") and (not only or m.NAME in only):
            try:
                pm, pn = m.selftest(sys.modules[__name__])
            except Exception as e:
                pm
... [5560 more characters cut]
```

</details>

**tool call:** Bash

```
ls assetgen/judge/__init__.py 2>&1; [ -f assetgen/judge/__init__.py ] || : > assetgen/judge/__init__.py; mkdir -p assetgen/judge/pairwise; printf '# pairwise (M-JD)\n\n- STARTED 2026-12-18: J3 pairwise judge (CRITIC.md, make, score, bt, report, gate 13 judge, selftest).\n- Created empty assetgen/judge/__init__.py (absent at start; metrics lane owns it, overwrite freely).\n' > swarm/journal/pairwise.md; python -c "import numpy,scipy,PIL;print(numpy.__version__,scipy.__version__,PIL.__version__)"; sed -n 1,60p assetgen/bench/score.py
```

<details><summary>result: Bash</summary>

```
ls: cannot access 'assetgen/judge/__init__.py': No such file or directory
2.4.3 1.17.1 12.1.1
"""C21 score: blind critic verdicts + the hidden key -> the 10/10 bar, appended to history.json.

  python assetgen/bench/score.py hydrant --round 0        # merge round_0/verdict_<set>.json -> verdict.json, score
  python assetgen/bench/score.py hydrant --round 0 --verdict some/file.json [...]   # extra verdict files to merge
  python assetgen/bench/score.py hydrant --show            # print history

Rule (swarm/blackboard.md C21), per set = ours vs one reference judged by one fresh critic:
  pass = (critic picked ours or "cant_tell" in >= 2 of the 3 framings)
         AND (for every criterion: mean of ours over the framings >= mean of the reference - 1)
  asset score = 10 if every set passes, else the mean of all of ours' criterion scores (at most 9.9).
Prints OUR defects (un-blinded) for the builder. Exit 0 when scored, 2 when verdicts are missing / invalid.
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assetgen" / "out" / "bench"
CRITERIA = ("texture_detail", "wear", "material_read", "edges_light", "silhouette", "believability")
PICKS = ("A", "B", "cant_tell")


def validate(set_verdict: dict, set_key: dict) -> list[str]:
    errs = []
    pv = set_verdict.get("pairs", {})
    for pid in set_key["pairs"]:
        v = pv.get(pid)
      
... [1249 more characters cut]
```

</details>

**tool call:** Bash

```
ls -la assetgen/bench/ assetgen/out/ ; grep -n "bench_hash\|bench.json\|glb_src\|_n.png\|crops\|ladder" assetgen/bench/*.py | head -40; cat swarm/journal/bench.md
```

<details><summary>result: Bash</summary>

```
assetgen/bench/:
total 60
drwxr-xr-x 1 jperr 197610     0 Dec 18 01:07 .
drwxr-xr-x 1 jperr 197610     0 Dec 18 10:17 ..
-rw-r--r-- 1 jperr 197610  7428 Dec 17 21:47 CRITIC.md
drwxr-xr-x 1 jperr 197610     0 Dec 17 21:43 __pycache__
-rw-r--r-- 1 jperr 197610  3132 Dec 17 21:39 fetch_refs.py
-rw-r--r-- 1 jperr 197610  2857 Dec 17 21:45 refs.json
-rw-r--r-- 1 jperr 197610 26012 Dec 18 01:14 render.py
-rw-r--r-- 1 jperr 197610  7588 Dec 18 01:08 score.py

assetgen/out/:
total 6992
drwxr-xr-x 1 jperr 197610      0 Dec 18 08:32 .
drwxr-xr-x 1 jperr 197610      0 Dec 18 10:17 ..
drwxr-xr-x 1 jperr 197610      0 Dec 17 21:45 bench
drwxr-xr-x 1 jperr 197610      0 Dec 15 18:13 buildings
-rw-r--r-- 1 jperr 197610 292704 Dec 15 17:29 final_back.png
-rw-r--r-- 1 jperr 197610 321237 Dec 15 17:29 final_face.png
-rw-r--r-- 1 jperr 197610 276307 Dec 15 17:29 final_far6m.png
-rw-r--r-- 1 jperr 197610 297681 Dec 15 17:29 final_front.png
-rw-r--r-- 1 jperr 197610 278708 Dec 15 17:29 final_side.png
-rw-r--r-- 1 jperr 197610 288450 Dec 15 17:29 final_three_quarter.png
drwxr-xr-x 1 jperr 197610      0 Dec 16 23:55 props
-rw-r--r-- 1 jperr 197610 292042 Dec 15 17:27 r1_back.png
-rw-r--r-- 1 jperr 197610 318560 Dec 15 17:27 r1_face.png
-rw-r--r-- 1 jperr 197610 276456 Dec 15 17:27 r1_far6m.png
-rw-r--r-- 1 jperr 197610 296167 Dec 15 17:27 r1_front.png
-rw-r--r-- 1 jperr 197610 278727 Dec 15 17:27 r1_side.png
-rw-r--r-- 1 jperr 197610 288401 Dec 15 17:27 r1_three_quarter.png
-rw-r--r-- 1 jperr 19761
... [1005 more characters cut]
```

</details>

**tool call:** Write `game2\assetgen\judge\bt.py`

```
{
 "file_path": "game2\\assetgen\\judge\\bt.py",
 "content": "\"\"\"Bradley-Terry fits for the J3 pairwise judge (contract C23).\n\nComparisons are (a, b, s): item a vs item b, s = a's score in [0, 1] (1 win, 0.5 tie, 0 loss). A tie counts as half a\nwin for each side (paper_mllm-as-a-judge.md req. 2; 3DCodeBench p. 6 \"ties scored 0.5/0.5\", paper_3dcodebench.md).\nThe likelihood of one comparison is p^s (1-p)^(1-s) with p = sigmoid(x_a - x_b) (natural-log logits).\n\nItems are either ladder rungs (int k, 0..10) or free items (str, e.g. \"ours\", \"ours@whole\").\n\n* `ladder_position`: the anchored fit. Rung k is pinned at strength beta*k (one shared slope beta > 0, fitted), free\n  item x at beta*u_x, so u_x is directly its position on the rung scale: S = u_x, clipped to [0, 10]. This is\n  \"rung k pinned at k\" (C23 J3; paper_gpteval3d.md req. 7 pins one anchor, we pin the whole ladder up to scale).\n  A weak prior keeps separated data finite (ours beats every rung -> u > 10 -> clipped to 10).\n* `fit_bt`: plain BT MLE with optional pinned items, for the free-fit cross-check (`free_position`: fit every rung\n  freely, then affine-map the rung stren
... [7751 more characters cut]
```

<details><summary>result: Write `game2\assetgen\judge\bt.py`</summary>

```
File created successfully at: game2\assetgen\judge\bt.py (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Write `game2\assetgen\judge\pairwise\common.py`

```
{
 "file_path": "game2\\assetgen\\judge\\pairwise\\common.py",
 "content": "\"\"\"Shared bits of the J3 pairwise judge (contract C23): paths, hashes, pair-image composer, reliability metrics.\"\"\"\nfrom __future__ import annotations\n\nimport hashlib\nimport json\nimport re\nfrom pathlib import Path\n\nROOT = Path(__file__).resolve().parents[3]\nOUT = ROOT / \"assetgen\" / \"out\" / \"judge\"\nCRITIC = Path(__file__).resolve().parent / \"CRITIC.md\"\nN_RUNGS = 11\nJUDGMENTS = {\"[[A]]\": \"A\", \"[[B]]\": \"B\", \"[[C]]\": \"C\"}\n\n# C23 J3 reliability thresholds (round VOID if broken)\nTH_PC_FAR = 0.8      # position consistency on rung pairs >= 4 apart (paper_judging-the-judges.md req. 4)\nTH_PF = 0.2          # |preference fairness| (paper_judging-the-judges.md req. 5)\nTH_RS = 0.85         # repetition stability on 12 fixed control pairs x 3 (paper_judging-the-judges.md req. 2)\nTH_LADDER = 5        # of 6 control pairs 2 rungs apart ordered correctly (paper_3d-defectbench.md req. 5)\nTH_ERR = 0.05        # error rate (invalid / missing answers) (paper_judging-the-judges.md req. 3, our choice)\n\n\ndef rung(k: int) -> str:\n    return f\"L{k}\"\n\
... [6104 more characters cut]
```

<details><summary>result: Write `game2\assetgen\judge\pairwise\common.py`</summary>

```
File created successfully at: game2\assetgen\judge\pairwise\common.py (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Edit `game2\assetgen\judge\pairwise\common.py`

```
{
 "replace_all": false,
 "file_path": "game2\\assetgen\\judge\\pairwise\\common.py",
 "old_string": "    if t == 0:\n        return \"consistent\" if (j1 == \"C\") == (j2 == \"C\") else \"consistent\"\n    return",
 "new_string": "    if t == 0:  # only (A,B), (B,A), (C,C)\n        return \"consistent\"\n    return"
}
```

<details><summary>result: Edit `game2\assetgen\judge\pairwise\common.py`</summary>

```
The file game2\assetgen\judge\pairwise\common.py has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Write `game2\assetgen\judge\pairwise\CRITIC.md`

```
{
 "file_path": "game2\\assetgen\\judge\\pairwise\\CRITIC.md",
 "content": "# C23 J3 pairwise critic protocol\n\nTwo parts. **Part 1 is for the orchestrator** (how to run a J3 round). **Part 2 is the exact prompt** a fresh critic\nagent gets, with `{SET_DIR}` and `{VERDICT_PATH}` filled in. The prompt hash (sha256 of the Part 2 fenced block,\n12 hex) is stored in `key.json` and in the report: editing Part 2 starts a new judge setup, never mix them in one\nround. Never give the critic Part 1, `key.json`, `bench.json`, `report.*`, asset names, the builder's journal, code\nor any earlier verdict.\n\n## Part 1: orchestrator\n\n1. Lane bench renders the round and the ladder: `assetgen/out/judge/<asset>/round_<n>/{crops,whole.png,far.png,bench.json}`\n   and `assetgen/out/judge/ladder/<base>/L0..L10/` (same crop names, same bench hash).\n2. Build the blind pair sets: `python -m assetgen.judge.pairwise.make <asset> --round <n> [--base <base>]`.\n   It prints one or more set folders `assetgen/out/judge/<asset>/round_<n>/pairs/set_<tok>/` (<= ~60 pair images\n   each) and writes the hidden `round_<n>/pairs/key.json` (outside every set folder). Plan per round (on
... [6646 more characters cut]
```

<details><summary>result: Write `game2\assetgen\judge\pairwise\CRITIC.md`</summary>

```
File created successfully at: game2\assetgen\judge\pairwise\CRITIC.md (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Write `game2\assetgen\judge\pairwise\make.py`

```
{
 "file_path": "game2\\assetgen\\judge\\pairwise\\make.py",
 "content": "\"\"\"J3 blind pair sets (contract C23): ours vs every ladder rung, both orders, + reliability controls.\n\n  python -m assetgen.judge.pairwise.make hydrant --round 0 [--base fire_hydrant] [--crops 4] [--max-per-set 60]\n                                                  [--seed N] [--knobs] [--panel 768] [--force]\n\nReads lane bench's layout: assetgen/out/judge/<asset>/round_<n>/{crops/<view>_<i>.png (+ _n.png), whole.png, far.png,\nbench.json} and assetgen/out/judge/ladder/<base>/L<k>/ (same names, in crops/ or at the top). Writes\nround_<n>/pairs/set_<tok>/{pairs.json, <img>.png} (one fresh critic per set, <= --max-per-set images each) and the\nhidden round_<n>/pairs/key.json.\n\nStatic plan, one critic pass, no adaptive bracket:\n  ours  : ours vs L0..L10 on framings {whole, far, K crops round-robin over the views}, each pair in both orders.\n  ladder: 6 rung pairs 2 apart, both orders            -> ladder-order accuracy (>= 5/6, paper_3d-defectbench.md req. 5)\n  far   : 4 rung pairs >= 4 apart, both orders         -> position consistency (>= 0.8, paper_judging-the-judges.md 
... [10999 more characters cut]
```

<details><summary>result: Write `game2\assetgen\judge\pairwise\make.py`</summary>

```
File created successfully at: game2\assetgen\judge\pairwise\make.py (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Edit `game2\assetgen\judge\pairwise\make.py`

```
{
 "replace_all": false,
 "file_path": "game2\\assetgen\\judge\\pairwise\\make.py",
 "old_string": "    if pd.exists():\n        for old in pd.glob(\"set_*/*\"):\n            old.unlink()",
 "new_string": "    if pd.exists():  # only reached with --force and no verdicts: an unjudged pair set is disposable\n        import shutil\n        for old in pd.glob(\"set_*\"):\n            shutil.rmtree(old)"
}
```

<details><summary>result: Edit `game2\assetgen\judge\pairwise\make.py`</summary>

```
The file game2\assetgen\judge\pairwise\make.py has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Write `game2\assetgen\judge\pairwise\score.py`

```
{
 "file_path": "game2\\assetgen\\judge\\pairwise\\score.py",
 "content": "\"\"\"J3 score (contract C23): critic verdicts + hidden key -> reliability, Bradley-Terry ladder position, report.\n\n  python -m assetgen.judge.pairwise.score hydrant --round 0            # verdict_<set>.json for every set of round 0\n  python -m assetgen.judge.pairwise.score hydrant --round 2 --merge 0,1  # pool earlier rounds (same bench hash only)\n  [--partial] score with missing verdict files (they count as errors)  [--boot 1000] [--no-report]\n\nSteps: validate every verdict (format errors count toward the error rate), un-blind, combine both orders of a pair\n(agree = win, disagree = tie 0.5; C23 J3), reliability (paper_judging-the-judges.md: position consistency Eq. 2,\npreference fairness Eq. 3, repetition stability Eq. 1; ladder-order accuracy paper_3d-defectbench.md req. 5), VOID\nper the C23 thresholds, anchored Bradley-Terry (assetgen/judge/bt.py) -> ours' ladder position S in [0, 10] with a\n1000-resample bootstrap CI, per-framing positions, free-fit cross-check, un-blinded defects of OUR images.\nWrites round_<n>/j3.json and (via assetgen/judge/report.py) report.js
... [14583 more characters cut]
```

<details><summary>result: Write `game2\assetgen\judge\pairwise\score.py`</summary>

```
File created successfully at: game2\assetgen\judge\pairwise\score.py (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Edit `game2\assetgen\judge\pairwise\score.py`

```
{
 "replace_all": false,
 "file_path": "game2\\assetgen\\judge\\pairwise\\score.py",
 "old_string": "        key, judged = p[\"key\"], p[\"judged\"]\n        bad_imgs = {e.split(\":\")[0] for e in p[\"errors\"]}\n        n_err_img += len(bad_imgs & set(key[\"images\"])) + (0 if bad_imgs & set(key[\"images\"]) else 0)\n        by_group",
 "new_string": "        key, judged = p[\"key\"], p[\"judged\"]\n        by_group"
}
```

<details><summary>result: Edit `game2\assetgen\judge\pairwise\score.py`</summary>

```
The file game2\assetgen\judge\pairwise\score.py has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Edit `game2\assetgen\judge\pairwise\score.py`

```
{
 "replace_all": false,
 "file_path": "game2\\assetgen\\judge\\pairwise\\score.py",
 "old_string": "    n_img = sum(len(p[\"key\"][\"images\"]) for p in parsed)\n    n_err_img = 0\n",
 "new_string": "    n_img = sum(len(p[\"key\"][\"images\"]) for p in parsed)\n"
}
```

<details><summary>result: Edit `game2\assetgen\judge\pairwise\score.py`</summary>

```
The file game2\assetgen\judge\pairwise\score.py has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Write `game2\assetgen\judge\report.py`

```
{
 "file_path": "game2\\assetgen\\judge\\report.py",
 "content": "\"\"\"C23 verdict: J1 (measure.json) + J3 (j3.json) + J4 status (calib/result.json) -> report.json + report.md.\n\n  python -m assetgen.judge.report hydrant --round 0      # rebuild from round_0/j3.json and the current J1 / J4 files\n\nInputs (each optional except J3 for a J3 verdict):\n  J1  assetgen/out/judge/<asset>/measure.json (lane metrics): any nested dict with \"status\": PASS|WARN|FAIL is a check.\n  J3  assetgen/out/judge/<asset>/round_<n>/j3.json (assetgen.judge.pairwise.score).\n  J4  assetgen/out/judge/calib/result.json (lane calib): \"trusted\" bool, agreement / self_agreement / kappa / tau.\n10/10 (C23 Verdict) = every J1 check PASS AND J3 valid (not VOID) AND S >= 9.5 AND bootstrap CI lower bound >= 9.\nOtherwise the score is J3's S (at most 9.9), or none when J3 is VOID / missing.\n\"\"\"\nfrom __future__ import annotations\n\nimport argparse\nimport sys\nimport time\nfrom pathlib import Path\n\nfrom .pairwise.common import OUT, read_json, write_json\n\nS_BAR, CI_BAR = 9.5, 9.0\n\n\ndef j1_checks(measure) -> list[dict]:\n    \"\"\"Flatten every {\"status\": PASS|WARN|FAIL
... [9325 more characters cut]
```

<details><summary>result: Write `game2\assetgen\judge\report.py`</summary>

```
File created successfully at: game2\assetgen\judge\report.py (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Bash

```
ls assetgen/__init__.py; : > assetgen/judge/pairwise/__init__.py; python -c "import assetgen.judge.pairwise.score, assetgen.judge.report, assetgen.judge.pairwise.make; print('ok')"
```

<details><summary>result: Bash</summary>

```
ls: cannot access 'assetgen/__init__.py': No such file or directory
ok
```

</details>

**tool call:** Write `game2\assetgen\judge\pairwise\selftest.py`

```
{
 "file_path": "game2\\assetgen\\judge\\pairwise\\selftest.py",
 "content": "\"\"\"J3 self-test on a synthetic ladder (no Blender, no critic agents).\n\n  python -m assetgen.judge.pairwise.selftest [--keep]\n\nBuilds a fake round + ladder (L0..L10, same bench hash) in a temp folder, runs `make`, then simulates critics\nfrom the hidden key (simulation only: a real critic never sees it): P(LEFT) from the quality gap with a per-image\nnoise term shared by identical repeats, a tie band, and optional position bias. Checks:\n  1. good critic: round valid, BT recovers ours' true position (|S - S_true| <= 0.8, CI covers it), the framing\n     made deliberately worse ranks lowest, the far rung pairs are consistent.\n  2. LEFT-biased critic: preference fairness < -0.2 -> VOID.\n  3. random critic: ladder order / position consistency fail -> VOID.\n  4. 10 % of answers missing -> error rate > 0.05 -> VOID.\n  5. merging rounds with different bench hashes is refused.\n  6. report: 10/10 rule (J1 all PASS + S >= 9.5 + CI lo >= 9), J1 FAIL blocks it, VOID blocks it.\n  7. set sizes <= 60, both orders + repeats in one set, never adjacent; key.json outside the set fol
... [10149 more characters cut]
```

<details><summary>result: Write `game2\assetgen\judge\pairwise\selftest.py`</summary>

```
File created successfully at: game2\assetgen\judge\pairwise\selftest.py (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Bash

```
sed -i '/if False else \[\]/d' assetgen/judge/pairwise/selftest.py && time python -m assetgen.judge.pairwise.selftest
```

<details><summary>result: Bash</summary>

```
ok  bt anchored fit recovers position  (S 6.29)
  ok  bt tie = half win  (x 0.0000)
  ok  elo c=400
  ok  sets <= 60 images  (4 sets [47, 47, 47, 47])
  ok  both orders / repeats share a set
  ok  copies never adjacent  (0 adjacent)
  ok  key.json outside set folders
  ok  plan: 6 ladder, 4 far, 12 rep, 11 x framings ours  (framings ['whole', 'far', 'crop:left_2', 'crop:back_2', 'crop:top_1', 'crop:front_0'])
  ok  good critic: round valid
  ok  good critic: S recovered  (S 5.92 CI [5.379621153446639, 6.394343781927393])
  ok  good critic: CI covers truth  ([5.379621153446639, 6.394343781927393])
  ok  good critic: weak framing found  (lowest crop:left_2, planted crop:left_2)
  ok  good critic: PC_far / PF / RS  (PC 1.00 PF 0.01 RS 0.97)
  ok  report written
  ok  biased critic: PF flags primacy, VOID  (PF -0.42; ['|preference fairness| -0.42 > 0.2', 'ladder order 1/6 < 5'])
  ok  random critic: VOID  (['position consistency on far rung pairs 0.50 < 0.8', 'repetition stability 0.61 < 0.85', 'ladder order 1/6 < 5'])
  ok  10% missing: error-rate VOID  (err 0.085)
  ok  merge with different bench hash refused
  ok  judged pair set is never rebuilt
  ok  10/10 when J1 pass + S 9.8 + lo 9.2
  ok  no 10/10 when CI lo 8.8
  ok  no 10/10 when J1 FAIL
  ok  no 10/10 when VOID
  ok  no 10/10 without J1
  ok  J1 flattening  (["albedo", "mats/paint/n"])
J3 SELFTEST: 25/25

real	0m4.202s
user	0m0.000s
sys	0m0.000s
```

</details>

**tool call:** Bash

```
grep -n "TRUE_S) <= 0.8\|<= TRUE_S <=" assetgen/judge/pairwise/selftest.py
```

<details><summary>result: Bash</summary>

```
139:        check("good critic: S recovered", abs(j3["S"] - TRUE_S) <= 0.8, f"S {j3['S']:.2f} CI {j3['ci']}")
140:        check("good critic: CI covers truth", j3["ci"][0] - 0.3 <= TRUE_S <= j3["ci"][1] + 0.3, f"{j3['ci']}")
```

</details>

**tool call:** Bash

```
python - <<'EOF'
p='assetgen/judge/pairwise/selftest.py'
s=open(p,encoding='utf-8').read()
s=s.replace('''        check("good critic: S recovered", abs(j3["S"] - TRUE_S) <= 0.8, f"S {j3['S']:.2f} CI {j3['ci']}")
        check("good critic: CI covers truth", j3["ci"][0] - 0.3 <= TRUE_S <= j3["ci"][1] + 0.3, f"{j3['ci']}")''',
'''        truth = TRUE_S - 2.5 / len(key["framings"])  # one framing planted 2.5 rungs worse
        check("good critic: S recovered", abs(j3["S"] - truth) <= 0.6, f"S {j3['S']:.2f} truth {truth:.2f}")
        check("good critic: CI covers truth", j3["ci"][0] - 0.2 <= truth <= j3["ci"][1] + 0.2,
              f"[{j3['ci'][0]:.2f}, {j3['ci'][1]:.2f}]")''')
open(p,'w',encoding='utf-8').write(s)
EOF
python -m assetgen.judge.pairwise.selftest --keep | grep -v "^  ok"
```

<details><summary>result: Bash</summary>

```
kept ~\AppData\Local\Temp\j3_selftest_e25h75u3
J3 SELFTEST: 25/25
```

</details>

**tool call:** Bash

```
cd ~/AppData/Local/Temp/j3_selftest_e25h75u3 && ls synth/round_0 synth/round_0/pairs; f=$(ls synth/round_0/pairs/set_*/*.png | head -1); echo $f; head -c 600 synth/round_0/pairs/set_*/pairs.json | head -20; sed -n 1,60p synth/round_0/report.md
```

<details><summary>result: Bash</summary>

```
synth/round_0:
bench.json
crops
far.png
far_n.png
j3.json
pairs
report.json
report.md
verdict_4e971b.json
verdict_63cb23.json
verdict_705b3d.json
verdict_b51b8d.json
whole.png
whole_n.png

synth/round_0/pairs:
key.json
set_4e971b
set_63cb23
set_705b3d
set_b51b8d
synth/round_0/pairs/set_4e971b/067da6a9.png
==> synth/round_0/pairs/set_4e971b/pairs.json <==
{
 "set": "4e971b",
 "n": 47,
 "pairs": [
  {
   "pair": "a3439bcb",
   "file": "a3439bcb.png",
   "framing": "crop"
  },
  {
   "pair": "1874a90d",
   "file": "1874a90d.png",
   "framing": "crop"
  },
  {
   "pair": "a1e9d2af",
   "file": "a1e9d2af.png",
   "framing": "crop"
  },
# Judge report: synth round 0

**Verdict: 5.9/10**  (J1 not measured; J3 S 5.92 (CI lo 5.38) below 9.5 / 9.0)

Bench hash `benchAAA`, critic prompt `['fb53dc84417e']`, built 2026-12-18 10:25:36.
Rule (C23): 10/10 = every J1 check PASS and J3 valid with S >= 9.5 and CI lower bound >= 9.

## J1 measurements

Not measured (`python -m assetgen.judge.measure <asset>`).

## J3 pairwise ladder position

S = **5.92** on the ladder L0..L10 (95% bootstrap CI 5.38 - 6.39, 200 resamples; rounds [0]; base ['synthbase']). Free-fit cross-check S = 5.57, rung-order tau 0.96.

| reliability | value | bar |
|---|---|---|
| position consistency, rung pairs >= 4 apart | 1.00 (n 4) | >= 0.8 |
| preference fairness | 0.01 | abs <= 0.2 |
| repetition stability | 0.97 (n 12) | >= 0.85 |
| ladder order, pairs 2 apart | 6/6 | >= 5/6 |
| error rate | 0.000 
... [1124 more characters cut]
```

</details>

**tool call:** Bash

```
python -c "
from assetgen.judge.pairwise.common import compose
from pathlib import Path
d=Path(r'~/AppData/Local/Temp/j3_selftest_e25h75u3/ladder/synthbase')
from PIL import Image
for k in ('L2','L9'):
  for n in ('whole','whole_n'):
    Image.open(d/k/f'{n}.png').resize((400,300)).save(d/k/f'big_{n}.png')
compose(d/'L2/big_whole.png',d/'L9/big_whole.png',d/'L2/big_whole_n.png',d/'L9/big_whole_n.png',Path(r'~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/pair.png'))
"
sed -i 's/"prompt_hash": sorted({p\["key"\].get("prompt_hash") for p in parsed}, key=str),/"prompt_hash": _one({p["key"].get("prompt_hash") for p in parsed}),/; s/"base": sorted({p\["key"\].get("base") for p in parsed}, key=str),/"base": _one({p["key"].get("base") for p in parsed}),/' assetgen/judge/pairwise/score.py
cat >> assetgen/judge/pairwise/score.py.tmp <<'EOF'
EOF
rm assetgen/judge/pairwise/score.py.tmp; grep -n "_one" assetgen/judge/pairwise/score.py
```

<details><summary>result: Bash</summary>

```
200:        "prompt_hash": _one({p["key"].get("prompt_hash") for p in parsed}),
201:        "base": _one({p["key"].get("base") for p in parsed}),
```

</details>

**tool call:** Read `~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\pair.png`

```
{
 "file_path": "~\\AppData\\Local\\Temp\\claude\\<project>\\973f622f-d712-401c-8841-0f64e7abd347\\scratchpad\\pair.png"
}
```

<details><summary>result: Read `~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\pair.png`</summary>

```
[image viewed by the agent; not embedded]
```

</details>

**tool call:** Bash

```
python - <<'EOF'
p='assetgen/judge/pairwise/score.py'
s=open(p,encoding='utf-8').read()
s=s.replace('''def _f(x, nd=2):''','''def _one(vals: set):
    """A single value, or the sorted list when merged rounds differ."""
    return next(iter(vals)) if len(vals) == 1 else sorted(vals, key=str)


def _f(x, nd=2):''',1)
open(p,'w',encoding='utf-8').write(s)
p='assetgen/judge/pairwise/common.py'
s=open(p,encoding='utf-8').read()
s=s.replace("gap, head = max(8, w // 40), max(28, w // 14)","gap, head = max(8, w // 40), max(36, w // 12)")
open(p,'w',encoding='utf-8').write(s)
EOF
python -m assetgen.judge.pairwise.selftest | tail -1
```

<details><summary>result: Bash</summary>

```
J3 SELFTEST: 25/25
```

</details>

**tool call:** Bash

```
cat > harness/gates/bench.py <<'EOF'
"""Gate 13 `bench` (contract C21): RETIRED. C23 replaced the C21 blind bench; the judge is gate 13 `judge`
(harness/gates/judge.py, `python harness/run.py --only judge`). Kept as a no-op so `--only bench` still answers."""
NUM = "13"
NAME = "bench"
DEFAULT = False


def run(h):
    return h.Gate(NUM, NAME).set("SKIP", "retired (C21 -> C23): use --only judge")
EOF
cat > harness/gates/judge.py <<'EOF'
"""Gate 13 `judge` (contract C23): latest judge report per asset, assetgen/out/judge/<asset>/round_<n>/report.json.

PASS  the asset's latest judged round is 10/10 (every J1 check PASS, J3 valid, S >= 9.5, CI lower bound >= 9)
WARN  below the bar, J3 round VOID, J1 not measured, not judged yet, a newer round rendered but not judged, or the
      round's bench hash differs from the one the report was scored on (re-score)
FAIL  a J1 check FAILs (objectively broken surface: albedo range, texel density, ...) or the report is unreadable
SKIP  no judge output yet. DEFAULT False (renders + critics are slow): only `--only judge`.
Reports come from `python -m assetgen.judge.pairwise.score <asset> --round N` (assetgen/judge/report.py).
"""
from __future__ impo
... [5193 more characters cut]
```

<details><summary>result: Bash</summary>

```
#   gate        status detail
--- ----------  ------ ------------------------------------------------------------
5   screenshot  SKIP   pass --screenshot (and --overview / --minimap / --locations) to render main.tscn
13  bench       SKIP   retired (C21 -> C23): use --only judge
13  judge       SKIP   no judge output yet (assetgen/out/judge/)

RESULT: PASS (0 failing gate(s), 0 s)
  judge selftest ok  good -> PASS (got PASS)
  judge selftest ok  low -> WARN (got WARN)
  judge selftest ok  j1fail -> FAIL (got FAIL)
  judge selftest ok  none -> WARN (got WARN)
  judge selftest ok  corrupt -> FAIL (got FAIL)
  judge selftest ok  stale -> WARN (got WARN)
  judge selftest ok  J3 synthetic: J3 SELFTEST: 25/25
ok  plugin judge         8/8 expectations met

SELFTEST: 8/8 expectations met (carve images in harness/out/selftest/)
```

</details>

**tool call:** Bash

```
ls assetgen/out/judge 2>&1; ls assetgen/out/judge/hydrant/round_0 assetgen/out/judge/ladder/* 2>&1 | head; cat swarm/journal/bench.md
```

<details><summary>result: Bash</summary>

```
ls: cannot access 'assetgen/out/judge': No such file or directory
ls: cannot access 'assetgen/out/judge/hydrant/round_0': No such file or directory
ls: cannot access 'assetgen/out/judge/ladder/*': No such file or directory
# bench (M-JD)

- STARTED 2026-12-18: C23 renderer (crop grid, ladders, swatches, bench hash, append-only rounds).
```

</details>

**tool call:** Bash

```
cat >> swarm/journal/pairwise.md <<'EOF'
- LIVE: `assetgen/judge/pairwise/CRITIC.md` (Part 1 orchestrator, Part 2 verbatim prompt; prompt hash = sha256[:12] of the Part 2 block).
- LIVE: `python -m assetgen.judge.pairwise.make <asset> --round N [--base B] [--crops 4] [--knobs]` -> `round_<n>/pairs/set_<tok>/` (<=60 images each, one fresh critic per set) + hidden `round_<n>/pairs/key.json`. Plan: ours vs L0..L10 on whole + far + 4 crops (round-robin over views), both orders; controls 6 ladder pairs (2 apart), 4 far pairs (>=4 apart), 12 rep pairs x3. Hydrant-size plan = 188 images in 4 sets. Refuses bench-hash mismatch round vs ladder; never rebuilds a judged set.
- LIVE: `python -m assetgen.judge.pairwise.score <asset> --round N [--merge 0,1]` -> `round_<n>/j3.json` + report. Verdict file: `round_<n>/verdict_<set>.json` {set, pairs: {id: {analysis, judgment [[A]]/[[B]]/[[C]], tell, left_defects[3], right_defects[3]}}}. Exit 0 valid, 1 VOID, 2 missing input.
- LIVE: `assetgen/judge/bt.py` (anchored BT: rung k = beta*k, ours = beta*S; free-fit + affine cross-check; bootstrap; Elo c=400), `assetgen/judge/report.py` (J1 measure.json + J3 + J4 calib/result.json -> report.json/md, 10/10 
... [1232 more characters cut]
```

<details><summary>result: Bash</summary>

```
(Bash completed with no output)
```

</details>

## Agent

I've built everything J3 needs, but the hydrant pair set does not exist yet: lane bench hasn't rendered `assetgen/out/judge/hydrant/round_0/` or the ladder. Once it has, run `python -m assetgen.judge.pairwise.make hydrant --round 0 --base <base>`. All checks passed, but only on synthetic images. Nothing has been tested on real renders or real critics.

- **Prompt:** `assetgen/judge/pairwise/CRITIC.md`, Part 1 orchestrator protocol plus the Part 2 critic prompt, with the old blindness rules kept.
- **`make`:** splits into sets of at most 60 images, one fresh critic per set, with the hidden `key.json` outside every set folder. A hydrant-sized round is about 188 images in 4 sets. It refuses if the round's bench hash differs from the ladder's.
- **`score`:** applies the C23 VOID thresholds, refuses to merge rounds with different bench hashes, and writes `report.json` and `report.md`.
- **Gate 13 `judge`:** off by default (`--only judge`). The old `bench` gate is now a SKIP stub.
- **Tests:** `selftest` passes 25/25. It recovers ours' position, finds the weaker framing, and voids rounds for a left-biased critic, a random critic, and 10% missing answers. The harness selftest for `judge` passes 8/8.

I created an empty `assetgen/judge/__init__.py` because it was missing (lane metrics owns it), and logged it in `swarm/journal/pairwise.md`.
