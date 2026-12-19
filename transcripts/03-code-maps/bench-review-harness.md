# Code map: bench, review, harness

## User / orchestrator

You are a code-analysis lane in the game2 swarm (repo game2, Windows, Git Bash available; Blender and Godot 4.6.3 installed). Read-only except for ONE output file: `swarm/reference/m-judge/code_bench.md` (≤ 1500 words).

Read CLAUDE.md and swarm/blackboard.md first. Then read fully: `assetgen/bench/` (render.py, score.py, fetch_refs.py, refs.json, CRITIC.md), `assetgen/review/` (RUBRIC.md, caps.py, judge/, judge_lines.py), `assetgen/render/` (render_views.py, views.py and helpers: how the Blender preview of the Godot shaders works, incl. C22 wear layers), `harness/run.py` and `harness/gates/*.py` (the gate plugin system, contract C14: how a plugin gate is declared, DEFAULT on/off, how --only works), and `assetgen/out/bench/hydrant/round_4/meta.json` + `key.json` + one verdict file.

We are replacing the C21 blind bench with a new judge (contract C23): (a) deterministic per-material measurements vs professional CC0 scan materials, (b) a degradation ladder of a professional asset (knobs: normal strength, texture resolution, roughness variance, bevel), (c) a pairwise-only, both-orders vision-model judge against ladder rungs with Bradley-Terry fitting, (d) a human 2AFC calibration page, (e) full-coverage crop grids instead of a single "most textured" crop, (f) per-round GLB copy + bench version hash; score.py refuses to compare rounds rendered by different bench versions.

Document precisely, with file:line references: how to invoke Blender headless (exact exe path and args as the code does it), how render.py builds the scene (lights, camera framings, resolution, samples, how ours vs reference materials load, where 'focus' / most-textured crop is chosen), what score.py computes and its data formats, what can be reused vs must be rewritten for (a)-(f), how long one bench render takes (look for timing in journals swarm/journal/bench.md), how the review renderer and bench share code, and how to add a new gate plugin (`harness/gates/judge.py`) with an example skeleton based on `_example.py`. List every risk/gotcha you see (Windows paths, Blender version, Eevee raytracing, AgX, alpha glass). Reply with ≤ 100 words summary.

**tool call:** Bash

```
ls assetgen/bench assetgen/review assetgen/review/judge assetgen/render harness harness/gates assetgen/out/bench/hydrant/round_4 swarm/reference 2>&1; wc -l assetgen/bench/* assetgen/review/*.py assetgen/review/judge/* assetgen/render/*.py harness/run.py harness/gates/*.py swarm/blackboard.md swarm/journal/bench.md 2>/dev/null
```

<details><summary>result: Bash</summary>

```
Exit code 1
assetgen/bench:
CRITIC.md
__pycache__
fetch_refs.py
refs.json
render.py
score.py

assetgen/out/bench/hydrant/round_4:
key.json
meta.json
verdict.json
verdict_c8e353__c1.json
verdict_c8e353__c2.json
verdict_c8e353__c3.json

assetgen/render:
__pycache__
compare.py
render_views.py
views.py

assetgen/review:
REPORT.md
REPORT_MSE.md
RUBRIC.md
__pycache__
before_mse
caps.py
judge
judge_lines.py
scores.json

assetgen/review/judge:
mse.json
mse.txt

harness:
__pycache__
carve.py
coverage
fixtures.py
gates
out
run.py

harness/gates:
__pycache__
_example.py
bench.py
body.py
coverage.py
shape.py
views.py

swarm/reference:
blueprint_preview.png
four_locations_ref.jpeg
loc1_crater.jpeg
loc2_checkpoint.jpeg
loc3_town.jpeg
loc4_mines.jpeg
m-judge
map_blueprint.svg
map_blueprint_underground.svg
map_blueprint_underground_v2.svg
map_blueprint_underground_v2_preview.png
map_blueprint_v2.svg
map_blueprint_v2_preview.png
new overground map.png
new underground map.png
rift_valley_ref.jpeg
    104 assetgen/bench/CRITIC.md
      0 assetgen/bench/__pycache__
     83 assetgen/bench/fetch_refs.py
     37 assetgen/bench/refs.json
    540 assetgen/bench/render.py
    153 assetgen/bench/score.py
    388 assetgen/review/caps.py
     14 assetgen/review/judge_lines.py
   3290 assetgen/review/judge/mse.json
    195 assetgen/review/judge/mse.txt
    148 assetgen/render/compare.py
   1150 assetgen/render/render_views.py
    193 assetgen/render/views.py
    951 harness/run.py
     15 harness/gates/_e
... [239 more characters cut]
```

</details>

**tool call:** Bash

```
cat swarm/blackboard.md swarm/journal/bench.md; ls swarm/reference/m-judge
```

<details><summary>result: Bash</summary>

```
# Blackboard: Milestone "Hero Pass" (M-HP), pilot

Single source of truth. Only the orchestrator edits it; agents append to `swarm/journal/<lane>.md`. Previous: M-SE
(`swarm/archive/blackboard_M-SE.md`, C20 surface everywhere). **All earlier contracts stay in force** (C12, C15, C16,
C20, budgets, Godot rules).

## Goal (user, 2026-12-17)
M-SE made every asset textured but not good: "you would need like five more iterations to make them look good."
The user wants **10/10, every time**, and rejected touching all 193 assets at once. So: a **pilot on 3 assets
only**: `props/hydrant`, `props/ammo_crate_stack`, `ugprops/containment_tank`. Nothing else is rebuilt until the
pilot reaches the bar.

Why the old judge was lenient (do NOT repeat): the builder judged its own work; sheet headers listed material names;
the rubric's "texture" scored rule compliance (uses library surfaces = 8); every note was relative to the flat
before; 384 px panels hid flaws.

## Contract C21: the blind bar (what 10/10 means)
From the survey paper (papers/, notes in `site/docs/3d-generative-ai-overview.md`): there is no trusted automatic
quality metric; the field uses blind preference tests. Ours:
- **Reference**: for each pilot asset, 1–3 professional CC0 models of the same kind of object (Poly Haven,
  https://polyhaven.com/models, CC0; or ambientCG / other CC0 only), downloaded by lane bench to
  `assetgen/reference/<asset>/` (raw downloads git-ignored; record id + licence in a README). Pick ones close 
... [9369 more characters cut]
```

</details>

**tool call:** Bash

```
cat -n assetgen/bench/render.py
```

<details><summary>result: Bash</summary>

```
1	"""C21 render bench: our GLB vs professional CC0 references under ONE identical studio, as blind A/B pairs.
     2	
     3	  python assetgen/bench/render.py hydrant                 # next round (round_0, round_1, ...) of one pilot asset
     4	  python assetgen/bench/render.py --all                   # every pilot asset in assetgen/bench/refs.json
     5	  python assetgen/bench/render.py hydrant --round 3       # (re)render a given round number
     6	  options: --glb <path> (render this GLB as "ours" instead of the refs.json one), --samples N (Eevee, default 64),
     7	           --res PX (default 1024), --keep-raw (keep the un-blinded renders in round_<n>/_raw/)
     8	
     9	Same file is the Blender side (run by the driver: blender -b --factory-startup --python render.py -- --job <json>).
    10	
    11	Setup (identical for ours and the reference, every framing):
    12	  Eevee (raytracing on), AgX view transform, look None, exposure 0; neutral grey world (even studio light) + ONE
    13	  low raking key sun from front-left (shows relief) and nothing else; plain grey ground at z = 0 (contact shadow);
    14	  no text, no checker, no material names; PNG metadata stripped on the blind copies.
    15	  Ours is shaded by the library preview path of assetgen/render/render_views.py (imported, not forked: lane wear's
    16	  C22 mask layers show up here as soon as they land there). The reference keeps its own glTF PBR textures.
    17	  Both are grounded (min
... [28285 more characters cut]
```

</details>

**tool call:** Bash

```
cat -n assetgen/bench/score.py assetgen/bench/fetch_refs.py assetgen/bench/refs.json
```

<details><summary>result: Bash</summary>

```
1	"""C21 score: blind critic verdicts + the hidden key -> the 10/10 bar, appended to history.json.
     2	
     3	  python assetgen/bench/score.py hydrant --round 0        # merge round_0/verdict_<set>.json -> verdict.json, score
     4	  python assetgen/bench/score.py hydrant --round 0 --verdict some/file.json [...]   # extra verdict files to merge
     5	  python assetgen/bench/score.py hydrant --show            # print history
     6	
     7	Rule (swarm/blackboard.md C21), per set = ours vs one reference judged by one fresh critic:
     8	  pass = (critic picked ours or "cant_tell" in >= 2 of the 3 framings)
     9	         AND (for every criterion: mean of ours over the framings >= mean of the reference - 1)
    10	  asset score = 10 if every set passes, else the mean of all of ours' criterion scores (at most 9.9).
    11	Prints OUR defects (un-blinded) for the builder. Exit 0 when scored, 2 when verdicts are missing / invalid.
    12	"""
    13	from __future__ import annotations
    14	
    15	import argparse
    16	import json
    17	import statistics
    18	import sys
    19	import time
    20	from pathlib import Path
    21	
    22	ROOT = Path(__file__).resolve().parents[2]
    23	OUT = ROOT / "assetgen" / "out" / "bench"
    24	CRITERIA = ("texture_detail", "wear", "material_read", "edges_light", "silhouette", "believability")
    25	PICKS = ("A", "B", "cant_tell")
    26	
    27	
    28	def validate(set_verdict: dict, set_key: dict) -> lis
... [13981 more characters cut]
```

</details>

**tool call:** Bash

```
cat -n assetgen/bench/CRITIC.md; cd assetgen/out/bench/hydrant/round_4 && cat meta.json key.json verdict_c8e353__c1.json | head -150; ls -R .. | head -40
```

<details><summary>result: Bash</summary>

```
1	# C21 blind critic protocol
     2	
     3	Two parts. **Part 1 is for the orchestrator** (how to run a round). **Part 2 is the exact prompt** a fresh critic
     4	agent gets, with `{SET_DIR}` and `{VERDICT_PATH}` filled in. Never give the critic Part 1, `key.json`, `meta.json`,
     5	`refs.json`, the builder's journal, asset names or any earlier verdict.
     6	
     7	## Part 1: orchestrator
     8	
     9	1. Builder renders a round: `python assetgen/bench/render.py <asset>` (next round) → prints the round folder.
    10	2. For EACH `assetgen/out/bench/<asset>/round_<n>/blind/set_<tok>/` spawn **one fresh critic agent** (never the
    11	   builder, never a critic that saw another set or an earlier round: a repeated image would give ours away, and
    12	   memory of earlier rounds is a bias). Give it Part 2 verbatim, with
    13	   `{SET_DIR}` = absolute path of that set folder and
    14	   `{VERDICT_PATH}` = `assetgen/out/bench/<asset>/round_<n>/verdict_<tok>.json` (absolute).
    15	3. When every set has a verdict: `python assetgen/bench/score.py <asset> --round <n>`. It validates the verdicts,
    16	   merges them into `round_<n>/verdict.json`, computes the C21 score, appends `history.json` and prints the
    17	   un-blinded defect list of OUR images for the builder. Hand the builder that list, not the critic's raw text
    18	   about the reference.
    19	4. Rules: no re-rolling a critic to get a better verdict (every verdict counts; a broken / incomplete verdic
... [14366 more characters cut]
```

</details>

**tool call:** Bash

```
cat -n assetgen/render/render_views.py | sed -n 1,420p
```

<details><summary>result: Bash</summary>

```
1	"""Blender side of the C16 review views: render GLBs into six panels each, with the material-library textures.
     2	
     3	Batch mode (used by assetgen/render/views.py, which picks the stale GLBs, runs several of these in parallel and
     4	composes the contact sheets):
     5	  blender -b --factory-startup --python assetgen/render/render_views.py -- --list <jobs.txt> [--res 384]
     6	      jobs.txt: one "<abs glb path>\t<abs panel dir>" per line. Per GLB writes <panel dir>/<view>.png for the views
     7	      front, back, left, right, three_quarter, top, plus <panel dir>/stats.json (tris, Godot-axis size, materials).
     8	Legacy skeleton mode (assetgen/build_skeleton.sh):
     9	  blender -b --factory-startup --python assetgen/render/render_views.py -- [glb] [--prefix r1_]
    10	
    11	Looks: Eevee, neutral grey sky + one sun + fill (even studio light, the C20 test bench), a light 1 m checker ground,
    12	a blue 1.8 m mannequin beside the asset (screen-left in every view; hidden in the 3/4 close-up of assets under 1 m).
    13	Library materials (contracts C12 / C20) are rebuilt from godot/assets/gen/matlib/matlib.json as preview materials
    14	that follow the Godot shaders in godot/core/matlib/ (see build_material):
    15	  kit_atlas / kit_cutout   atlas albedo x sRGB vertex colour x object-space grime (cutout: alpha)
    16	  surf_<v>[_world|_tri]    scanned albedo + ORM + NORMAL map (mesh-UV tangent space, world XY, or triplanar), detail
    17	          
... [23563 more characters cut]
```

</details>

**tool call:** Bash

```
grep -n "^def \|^[A-Z_]* = \|^class \|metal\w* \* 0.6\|DETAIL_K\|bevel\|use_raytrac\|AgX\|BLENDED\|DITHERED\|samples\|resolution" assetgen/render/render_views.py | sed -n 1,200p
```

<details><summary>result: Bash</summary>

```
23:Not shown: hex tiling (plain tiling here), distance fade of the detail map (fixed DETAIL_K share), sky reflections
37:HERE = os.path.dirname(os.path.abspath(__file__))
38:ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
39:OUT = os.path.join(ROOT, "assetgen", "out")
40:GEN = os.path.join(ROOT, "godot", "assets", "gen", "matlib")
41:TEX = os.path.join(GEN, "tex")
42:VIEWS = ("front", "back", "left", "right", "three_quarter", "top")
43:FIG_H = 1.8
44:SUFFIX = re.compile(r"\.\d{3}$")
47:def argv():
52:def srgb_to_lin(c):
56:def hex_lin(h):
63:MAN = json.load(open(os.path.join(GEN, "matlib.json")))
64:_CACHE = {}
67:class _NT:
155:def _vcol(t, linear=False):
167:def _unpack(t, col):
172:def _proj_sample(t, s, coord, tile, detail_k, detail_normal=0.2):
195:def _uv_normal(t, b, tn, ns):
204:def _tri(t, s, geo, P, tile, dk, ns, want_normal=True):
235:# review panels sit at mid distance, and at panel resolution a 0.6 m detail tile is a few pixels anyway.
236:DETAIL_K = 0.6
239:def build_material(key, kind, info):
321:            m.surface_render_method = "DITHERED"
360:        m.surface_render_method = "BLENDED"
366:    dk = p.get("detail_strength", 0.6) * DETAIL_K
437:def _fluid(m, t, b, tc, geo, P, s, mapping, tile, info, p):
438:    """surface_fluid.gdshaderinc (fluid_glow, glowing tank liquid) frozen at TIME = 0: two ORM samples (flocs, cloud,
507:    m.surface_render_method = "BLENDED"
512:MASK_UV = "UVMasks"
513:WEAR_DEFAULTS = {"mask_ao": 0.0, "chip": 0.0, "chip_color
... [958 more characters cut]
```

</details>

**tool call:** Bash

```
sed -n 420,436p assetgen/render/render_views.py; sed -n 505,1150p assetgen/render/render_views.py | cat -n | awk '{ $1 = $1 + 504; print }'
```

<details><summary>result: Bash</summary>

```
<persisted-output>
Output too large (30.5KB). Full output saved to: ~\.claude\projects\<project>\973f622f-d712-401c-8841-0f64e7abd347\tool-results\berasandz.txt

Preview (first 2KB):
        alb, rough, metal, aof = _wear(t, alb, rough, metal, o[0], info["wear"], info["name"])
        ao = t.math("MULTIPLY", ao, aof)
    # Godot applies the ORM occlusion to ambient light (AO_LIGHT_AFFECT 0.3); the studio is ambient-heavy
    alb = t.mix(alb, t.grey(t.mixf(1.0, ao, 0.5)), 1.0, "MULTIPLY")
    t._in(b.inputs["Base Color"], alb)
    t._in(b.inputs["Roughness"], t.math("MAXIMUM", t.math("MINIMUM", rough, 1.0), 0.04))
    # only a share of the metalness: there are no reflections to show in a grey studio
    t._in(b.inputs["Metallic"], t.math("MULTIPLY", metal, 0.6, clamp=True))
    em = p.get("emission", 0.0)
    if em > 0:  # EMISSION = vcol * emission * mix(1, clamp(base_lum * 2 - 0.2, 0, 2), emission_mask)
        lm = t.math("MINIMUM", t.math("MAXIMUM", t.math("SUBTRACT", t.math("MULTIPLY", base_lum, 2.0), 0.2), 0.0), 2.0)
        t._in(b.inputs["Emission Color"], t.mix(vcol, t.grey(t.mixf(1.0, lm, p.get("emission_mask", 0.8))), 1.0,
                                                "MULTIPLY"))
        b.inputs["Emission Strength"].default_value = em
    return m


505 clamp=True), 0.03))
506 b.inputs["Metallic"].default_value = 0.0
507 m.surface_render_method = "BLENDED"
508 return m
509
510
511 # ----------------------------------------------
... [682 more characters cut]
```

</details>

**tool call:** Read `~\.claude\projects\<project>\973f622f-d712-401c-8841-0f64e7abd347\tool-results\berasandz.txt`

```
{
 "file_path": "~\\.claude\\projects\\<project>\\973f622f-d712-401c-8841-0f64e7abd347\\tool-results\\berasandz.txt"
}
```

<details><summary>result: Read `~\.claude\projects\<project>\973f622f-d712-401c-8841-0f64e7abd347\tool-results\berasandz.txt`</summary>

```
1	        alb, rough, metal, aof = _wear(t, alb, rough, metal, o[0], info["wear"], info["name"])
2	        ao = t.math("MULTIPLY", ao, aof)
3	    # Godot applies the ORM occlusion to ambient light (AO_LIGHT_AFFECT 0.3); the studio is ambient-heavy
4	    alb = t.mix(alb, t.grey(t.mixf(1.0, ao, 0.5)), 1.0, "MULTIPLY")
5	    t._in(b.inputs["Base Color"], alb)
6	    t._in(b.inputs["Roughness"], t.math("MAXIMUM", t.math("MINIMUM", rough, 1.0), 0.04))
7	    # only a share of the metalness: there are no reflections to show in a grey studio
8	    t._in(b.inputs["Metallic"], t.math("MULTIPLY", metal, 0.6, clamp=True))
9	    em = p.get("emission", 0.0)
10	    if em > 0:  # EMISSION = vcol * emission * mix(1, clamp(base_lum * 2 - 0.2, 0, 2), emission_mask)
11	        lm = t.math("MINIMUM", t.math("MAXIMUM", t.math("SUBTRACT", t.math("MULTIPLY", base_lum, 2.0), 0.2), 0.0), 2.0)
12	        t._in(b.inputs["Emission Color"], t.mix(vcol, t.grey(t.mixf(1.0, lm, p.get("emission_mask", 0.8))), 1.0,
13	                                                "MULTIPLY"))
14	        b.inputs["Emission Strength"].default_value = em
15	    return m
16	
17	
18	505 clamp=True), 0.03))
19	506 b.inputs["Metallic"].default_value = 0.0
20	507 m.surface_render_method = "BLENDED"
21	508 return m
22	509
23	510
24	511 # ----------------------------------------------------------------------------- C22 wear layers (lane wear)
25	512 MASK_UV = "UVMasks"
26	513 WEAR_DEFAULTS = {"mask_ao": 0.0, "chip": 0.0, "chip_color": 
... [32264 more characters cut]
```

</details>

**tool call:** Bash

```
cat -n assetgen/render/views.py; sed -n 1,40p assetgen/render/compare.py
```

<details><summary>result: Bash</summary>

```
1	"""C16 review views: every generated GLB -> one contact sheet assetgen/out/views/<family>/<asset>.png.
     2	
     3	  python assetgen/render/views.py --all                 # stale GLBs only (GLB newer than its sheet, or no sheet)
     4	  python assetgen/render/views.py --all --force         # everything
     5	  python assetgen/render/views.py godot/assets/gen/props/cone.glb [more.glb ...]
     6	  options: --jobs N (parallel Blender processes, default 3)  --res PX (panel size, default 384)  --dry (list only)
     7	
     8	Sheet: a header (family/asset, Godot size x/y/z in m, tris, materials) over a 3 x 2 grid of panels
     9	front, back, left / right, three_quarter, top. A blue 1.8 m mannequin stands screen-left in every panel (left out
    10	of the 3/4 close-up of assets under 1 m). Library textures (C12) are shown: see render_views.py.
    11	Also writes <asset>.json next to the sheet (stats from Blender: tris, size, materials) and
    12	assetgen/out/views/index.json (every sheet's stats). Assets live in godot/assets/gen/<family>/**.glb (matlib/ skipped);
    13	the asset id is "<family>/<path under the family without .glb>" (nested dirs joined with "__").
    14	"""
    15	from __future__ import annotations
    16	
    17	import argparse
    18	import json
    19	import os
    20	import shutil
    21	import subprocess
    22	import sys
    23	import tempfile
    24	import time
    25	from pathlib import Path
    26	
    27	ROOT = Path(__file__).resolve().parents[
... [9648 more characters cut]
```

</details>

**tool call:** Bash

```
cat -n harness/gates/_example.py harness/gates/bench.py harness/gates/views.py
```

<details><summary>result: Bash</summary>

```
1	"""Template for a plugin gate (contract C14). Copy to harness/gates/<name>.py; files starting with _ are ignored."""
     2	NUM = "99"
     3	NAME = "example"
     4	DEFAULT = False  # True: runs in a plain `python harness/run.py`; False: only with --only example
     5	
     6	
     7	def run(h):
     8	    g = h.Gate(NUM, NAME)
     9	    g.details.append("PASS something: what was measured")
    10	    return g.set("PASS", "one-line summary")
    11	
    12	
    13	def selftest(h):
    14	    """Run the gate on a known-bad fixture and check it FAILs. Return (expectations met, total)."""
    15	    return 0, 0
    16	"""Gate 13 `bench` (contract C21): latest blind-bench score per pilot asset, from assetgen/out/bench/<asset>/history.json.
    17	
    18	PASS  every pilot asset's latest scored round is 10/10 and was rendered from the current GLB
    19	WARN  below 10, not judged yet, or the GLB changed since the scored render (re-render + re-judge)
    20	Never FAILs: the bench is a target, not a build break. DEFAULT False: only `--only bench`.
    21	Pilot assets and their GLBs: assetgen/bench/refs.json.
    22	"""
    23	from __future__ import annotations
    24	
    25	import hashlib
    26	import json
    27	import shutil
    28	from pathlib import Path
    29	
    30	NUM = "13"
    31	NAME = "bench"
    32	DEFAULT = False
    33	
    34	
    35	def check(root: Path, refs: dict, out: Path) -> list[tuple[str, str, str]]:
    36	    """[(status, asset, message)]"""
    37	
... [10364 more characters cut]
```

</details>

## Agent

Now harness/run.py plugin loader.

**tool call:** Bash

```
grep -n "gates\|plugin\|DEFAULT\|--only\|only\b\|selftest\|class Gate\|def set\|NUM\|ROOT =\|BLENDER\|GODOT\|argparse\|add_argument\|sys.exit\|exit" harness/run.py | head -120
```

<details><summary>result: Bash</summary>

```
5:    python harness/run.py                       # gates 1-4, 3b, 6 carve, 7 walks, 8 materials; screenshot SKIPped
13:    python harness/run.py --only carve,walks    # subset: import, scenes, ground, budget, assets, carve, walks, materials
14:    python harness/run.py --only walks --route d_stairs_lift   # one walk route (or lift_one_way)
15:    python harness/run.py --selftest            # run gates on godot/tests/_fixtures, verify every FAIL path fires
16:    python harness/run.py -v / -q               # raw Godot output / table only
19:Plugin gates (contract C14): every harness/gates/<name>.py is one more gate, run by default or only via --only.
20:Every gate SKIPs cleanly while the piece it checks is missing. Exit code 0 only if no gate FAILs.
21:Godot binary: $GODOT or the default path below.
25:import argparse
36:ROOT = Path(__file__).resolve().parent.parent
40:DEFAULT_GODOT = r"~\Downloads\Godot_v4.6.3-stable_win64.exe\Godot_v4.6.3-stable_win64_console.exe"
41:GODOT = os.environ.get("GODOT", DEFAULT_GODOT)
60:    # 120-frame headless boot. WARNING lines (e.g. "ObjectDB instances leaked at exit", main.gd's
78:    cmd = [GODOT] + args
90:            return -127, f"[harness] Godot binary not found: {GODOT}"
127:class Gate:
134:    def set(self, status: str, summary: str) -> "Gate":
146:    # --import only compiles scripts that scenes reference; parse every .gd explicitly too.
174:# ------------------------------------------------------------------ runners f
... [4940 more characters cut]
```

</details>

**tool call:** Bash

```
sed -n 1,60p harness/run.py; sed -n 120,145p harness/run.py; sed -n 836,951p harness/run.py; ls harness/gates; grep -n "^NUM\|^NAME\|^DEFAULT" harness/gates/*.py
```

<details><summary>result: Bash</summary>

```
#!/usr/bin/env python3
"""game2 harness (contract C4, layout L4 "Recarve"). Stdlib + numpy + PIL (carve analysis, images).

Usage (from repo root, Git Bash):
    python harness/run.py                       # gates 1-4, 3b, 6 carve, 7 walks, 8 materials; screenshot SKIPped
    python harness/run.py --screenshot          # + gate 5: windowed render of main.tscn -> harness/out/main.png
                                                #   (draw calls vs the M-TX baseline 5221 + the previous run)
    python harness/run.py --overview            # + OverviewCam -> overview.png (implies --screenshot)
    python harness/run.py --minimap             # + MinimapCam -> minimap.png + minimap_vs_blueprint.png (implies --screenshot)
    python harness/run.py --locations           # + loc_<place>.png for every LocationCams/Cam_* and ug_<place>.png for
                                                #   every Underground/UGCams/Cam_* (implies --screenshot)
    python harness/run.py --screenshot --hold-forward   # hold move_forward (running pose) -> main_run.png
    python harness/run.py --only carve,walks    # subset: import, scenes, ground, budget, assets, carve, walks, materials
    python harness/run.py --only walks --route d_stairs_lift   # one walk route (or lift_one_way)
    python harness/run.py --selftest            # run gates on godot/tests/_fixtures, verify every FAIL path fires
    python harness/run.py -v / -q               # raw Godot output / table only

Gates: 1 import, 2 scene
... [9213 more characters cut]
```

</details>

**tool call:** Bash

```
cat -n assetgen/review/RUBRIC.md | head -150; cat -n assetgen/review/judge_lines.py; head -30 assetgen/review/judge/mse.txt; head -c 1200 assetgen/review/judge/mse.json
```

<details><summary>result: Bash</summary>

```
1	# Asset review rubric (contracts C16, C20)
     2	
     3	The judge is an agent looking at the contact sheet `assetgen/out/views/<family>/<asset>.png` (front, back, left,
     4	right, three-quarter, top; blue mannequin = 1.8 m; Eevee, neutral grey studio, library textures as Godot shades
     5	them). It writes raw scores only. Everything measurable is a **cap** computed in code (`caps.py`), so a nice render
     6	cannot hide a budget or C12 violation, and a judge cannot forgive one.
     7	
     8	## Criteria (each 0-10) and weights (sum 10, so the total is 0-100)
     9	
    10	| criterion | weight | 9-10 | 6-8 | 3-5 | 0-2 |
    11	|---|---|---|---|---|---|
    12	| **silhouette** (reads at 20 m) | 2.0 | identifiable from its outline alone, from any side | recognisable, a bit generic | a box / blob that needs texture or context | unreadable |
    13	| **proportions** (vs the real object) | 1.5 | matches reference proportions | one part a little off | clearly wrong part sizes (cab, wheels, door) | wrong object |
    14	| **consistency** (multi-view) | 2.0 | every view coherent, backs modelled, nothing floats or pokes through | a blank back or a small gap | holes, missing faces, interpenetration, parts vanishing edge-on | broken |
    15	| **texture** (C12 + C20) | 2.0 | every visible face on a physically right `surf_*` scan (paint, plastic, rubber, steel, fabric, wood...) whose grain / bumps read, colour as tint, atlas detail (labels, stripes, stencils) whe
... [13840 more characters cut]
```

</details>

**tool call:** Bash

```
sed -n 1,60p assetgen/review/caps.py; grep -n "^def \|^[A-Z_]* = " assetgen/review/caps.py
```

<details><summary>result: Bash</summary>

```
"""Code-computed caps and totals for the C16 review (see RUBRIC.md). System Python, repo root.

  python assetgen/review/caps.py                 # print every asset's caps (no judge needed)
  python assetgen/review/caps.py --apply         # merge assetgen/review/judge/*.json (the judge's raw scores)
                                                 # into assetgen/review/scores.json with caps + totals
  python assetgen/review/caps.py --asset props/cone

The judge (an agent looking at the sheets) writes only raw criterion scores + issues + fixes. Everything that can be
measured is a cap computed here, so a pretty render can't hide a budget or C12 violation:
  render     no sheet / render error                          -> total 0
  c12_plain  > 6 plain (non-FX) material surfaces (C20.5, gate 8 FAIL) -> cap 40
  c12_legacy a plain material outside the library               -> cap 60
  c20_flat   flat-colour kit_atlas GRID faces (not atlas regions) as a share of the asset's visible opaque area,
             measured like gate 8's c20_flat (godot/tests/check_materials.gd `_flat_area`: downward faces and
             transparent / glass surfaces excluded). Over C20_FLAT_MAX (gate 8 FAIL level, 0.5 %) -> cap 85;
             > 5 % -> 75; > 15 % -> 65; > 35 % -> 55; > 60 % -> 45. Supersedes M-V2's c12_flat 4 m2 rule.
  tris       over the asset's contract tri budget               -> cap 60 (> 1.5x: cap 40)
  size       an extent off the contract size by > 30 % (gate 4 FAIL level) -> c
... [3087 more characters cut]
```

</details>

**tool call:** Bash

```
ls swarm/journal/; grep -rn -i "s per\|seconds\| s)\|min)\|took\|minutes\|timing\| ~[0-9]* s" swarm/journal/*.md | grep -i -E "bench|render|blender|round" | head -40
```

<details><summary>result: Bash</summary>

```
bench.md
crates.md
docs.md
hydrant.md
tank.md
wear.md
swarm/journal/bench.md:11:    renders in round_<n>/_raw/ for yourself, never for the critic). ~10-20 s per asset.
swarm/journal/wear.md:123:- Note: thin round parts (pipes / bars with radius < ~edge_width_m) read as edge all over; zero their chips per
```

</details>

**tool call:** Bash

```
grep -n -i -E "bench|glass|alpha|agx|raytrac|blender 5|version|render" swarm/journal/hydrant.md swarm/journal/crates.md swarm/journal/tank.md swarm/journal/wear.md swarm/journal/docs.md | head -80
```

<details><summary>result: Bash</summary>

```
swarm/journal/hydrant.md:3:- 2026-12-17 STARTED: lane hydrant (M-HP pilot): props/hydrant to 10/10 on the C21 blind bench. Builder `assetgen/src/props/street.py` build_hydrant, spec row `specs_props.py` hydrant, part spec `assetgen/specs/parts/hydrant.yaml` (new, C15).
swarm/journal/hydrant.md:4:- 2026-12-17 REQUESTS: bench (BLOCKER for every masked asset): `assetgen/bench/render.py` line ~140 `load_ours` calls
swarm/journal/hydrant.md:5:  `rv.prepare_materials(meshes)` without the GLB path, so `wear_info()` is never read and bench renders of ours show
swarm/journal/hydrant.md:8:  path the wear layers render (mud band, chips, grime). Until fixed, an official round of ours is judged without wear.
swarm/journal/hydrant.md:27:- 2026-12-17 SUBMIT round 1 (`assetgen/out/bench/hydrant/round_1/`). CAVEAT: rendered with the unfixed bench, so ours
swarm/journal/hydrant.md:28:  shows NO wear layers (see REQUESTS: bench above). After the one-line bench fix, re-render with
swarm/journal/hydrant.md:29:  `python assetgen/bench/render.py hydrant --round 1` before the critic sees it.
swarm/journal/hydrant.md:44:    rims, grime at the letter feet, noisy alpha (decal_wear erodes it further).
swarm/journal/hydrant.md:53:- 2026-12-18 SUBMIT round 2 (`assetgen/out/bench/hydrant/round_2/`, rendered with the fixed bench: wear layers on).
swarm/journal/hydrant.md:76:- 2026-12-18 SUBMIT round 3 (`assetgen/out/bench/hydrant/round_3/`).
swarm/journal/hydrant.md:85:    the painted highlight / shadow rem
... [6140 more characters cut]
```

</details>

**tool call:** Bash

```
ls "/c/Program Files/Blender Foundation/"; "/c/Program Files/Blender Foundation/Blender 5.1/blender.exe" --version 2>&1 | head -3; echo "BLENDER=$BLENDER"; cd game2 && ls assetgen/reference/* 2>&1 | head; grep -n "reference\|bench" .gitignore; ls godot/assets/gen/matlib/tex | head -5; ls godot/assets/gen/matlib/tex | wc -l
```

<details><summary>result: Bash</summary>

```
Blender 5.1
Blender 5.1.2
	build date: 2026-05-19
	build time: 01:37:34
BLENDER=
assetgen/reference/ammo_crate_stack:
README.md

assetgen/reference/containment_tank:
README.md

assetgen/reference/hydrant:
README.md
17:# C21 bench: downloaded CC0 reference models (README.md per asset is tracked)
18:assetgen/reference/*/raw/
asphalt_albedo.jpg
asphalt_albedo.jpg.import
asphalt_cracked_albedo.jpg
asphalt_cracked_albedo.jpg.import
asphalt_cracked_normal.jpg
262
```

</details>

**tool call:** Bash

```
sed -n 1,40p assetgen/matlib/cc0.py; grep -n "^def \|^[A-Z_]* = " assetgen/matlib/cc0.py | head -30; python -c "
from PIL import Image;import glob,os
for f in sorted(glob.glob('godot/assets/gen/matlib/tex/*_albedo.jpg'))[:8]: print(os.path.basename(f), Image.open(f).size)"; python -c "import json;m=json.load(open('godot/assets/gen/matlib/matlib.json'));print(list(m.keys()));s=m['surfaces'];k=list(s)[0];print(k,s[k])"
```

<details><summary>result: Bash</summary>

```
"""Scanned CC0 texture sets (ambientCG, https://ambientcg.com, licence CC0 1.0: no attribution required).

Pinned asset ids -> processed maps in godot/assets/gen/matlib/tex/:
  <surface>_albedo.jpg (sRGB colour), <surface>_normal.jpg (OpenGL), <surface>_orm.jpg (R AO, G roughness, B metal)
Downloads are cached in assetgen/matlib/_cache/ (git-ignored); only processed maps are committed.
Usage (repo root): python -m assetgen.matlib.cc0 [--force]
"""
from __future__ import annotations

import io
import os
import subprocess
import sys
import zipfile

import numpy as np
from PIL import Image

from .registry import GEN_DIR, HERE

# surface name -> ambientCG asset id (chosen 2026-12-16 from a preview sheet; see godot/labs/material_lab)
SETS = {
    "rock": "Rock035",            # dark wet basalt: canyon walls
    "rock_strata": "Rock030",     # layered grey rock: strata bands, ledges
    "asphalt": "Asphalt031",
    "dirt": "Ground110",          # dark rubble dirt
    "gravel": "Gravel043",
    "concrete": "Concrete034",
    "brick": "Bricks097",         # old dirty red brick
    "corrugated": "CorrugatedSteel005",
    "painted_metal": "Metal064",  # chipped paint over rust
    "rust_metal": "Rust009",
    "metal_plate": "DiamondPlate008C",
    "wood_planks": "Planks037A",
    # M-V2 (C13), chosen 2026-12-16 from preview sheets (godot/labs/material_lab/results/2026-12-16-v2/)
    "siding": "WoodSiding009",        # painted (cream) wood lap siding: light base, recolour with tint / va
... [1663 more characters cut]
```

</details>

**tool call:** Bash

```
ls assetgen/matlib/_cache 2>&1 | head -5; ls assetgen/matlib/_cache 2>/dev/null | wc -l; grep -n "out" .gitignore; ls godot/assets/gen/props/hydrant* ; python -c "
import json;m=json.load(open('godot/assets/gen/matlib/matlib.json'))
for k,v in m['surfaces'].items(): print(k, v.get('tile_m'), end='; ')
"; cat assetgen/reference/hydrant/README.md | head -20
```

<details><summary>result: Bash</summary>

```
Asphalt026A_1K-JPG.zip
Asphalt026B_1K-JPG.zip
Asphalt031_1K-JPG.zip
Bark002_1K-JPG.zip
Bark007_1K-JPG.zip
59
4:harness/out/
5:assetgen/out/
14:# shape QA scratch (blockout / detail GLBs, tuner JSON, gate cache)
15:assetgen/qa/out/
godot/assets/gen/props/hydrant.glb
godot/assets/gen/props/hydrant.glb.import
godot/assets/gen/props/hydrant_masks.json
godot/assets/gen/props/hydrant_masks.png
godot/assets/gen/props/hydrant_masks.png.import
rock 6.0; rock_strata 8.0; asphalt 3.0; dirt 3.0; gravel 2.0; concrete 3.0; brick 2.0; corrugated 2.0; painted_metal 2.0; rust_metal 2.0; metal_plate 1.0; wood_planks 2.0; canvas 1.0; tiles 1.2; siding 1.6; shingles 2.0; grass_dry 3.0; asphalt_cracked 4.0; lab_tiles 2.4; paint 2.0; plastic 1.5; rubber 1.0; steel 1.5; leather 0.8; fabric 0.9; crystal 2.0; bone 0.6; glass 2.0; fluid 1.2; skin 0.5; hair 0.4; bark 1.5; bark_bleached 1.5; charred 1.2; cardboard 1.0; paint_clean_hd 1.6; siding_hd 1.6; paint_clean 2.0; # Reference: hydrant (pilot asset `props/hydrant`)

Professional CC0 model for the C21 blind bench. Raw files: `raw/` (git-ignored), fetched by
`python assetgen/bench/fetch_refs.py hydrant`. Licence verified on the asset page (badge "CC0 License") and on
https://polyhaven.com/license ("Our assets are all licensed as CC0") on 2026-12-17.

| id | source | author | licence | glTF res | used as |
|---|---|---|---|---|---|
| `fire_hydrant` | https://polyhaven.com/a/fire_hydrant | Gonçalo Felício | CC0 1.0 | 4k | worn variant only (`*_aged` ob
... [255 more characters cut]
```

</details>

**tool call:** Bash

```
cd "~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad" && cat > apicheck.py <<'EOF'
import bpy, time
sc=bpy.context.scene; sc.render.engine="BLENDER_EEVEE"; ee=sc.eevee
for a in ("use_raytracing","use_gtao","shadow_ray_count","shadow_step_count","taa_render_samples","shadow_pool_size","ray_tracing_method","use_shadows"):
    print("EEVEE", a, hasattr(ee,a), getattr(ee,a,None))
l=bpy.data.lights.new("k","SUN"); print("LIGHT shadow_maximum_resolution", hasattr(l,"shadow_maximum_resolution"), "shadow_filter_radius", hasattr(l,"shadow_filter_radius"))
m=bpy.data.materials.new("m"); print("MAT use_raytrace_refraction", hasattr(m,"use_raytrace_refraction"), "surface_render_method", getattr(m,"surface_render_method",None))
print("VIEW transforms", [i.identifier for i in sc.view_settings.bl_rna.properties['view_transform'].enum_items][:12])
print("compositing_node_group", hasattr(sc,"compositing_node_group"))
print("bevel node in eevee? ShaderNodeBevel exists", hasattr(bpy.types,"ShaderNodeBevel"))
print("RT opts", [p for p in dir(ee) if 'ray' in p or 'fast_gi' in p][:30])
EOF
time "/c/Program Files/Blender Foundation/Bl
... [134 more characters cut]
```

<details><summary>result: Bash</summary>

```
EEVEE use_raytracing True False
EEVEE use_gtao False None
EEVEE shadow_ray_count True 1
EEVEE shadow_step_count True 6
EEVEE taa_render_samples True 64
EEVEE shadow_pool_size True 512
EEVEE ray_tracing_method True SCREEN
EEVEE use_shadows True True
LIGHT shadow_maximum_resolution True shadow_filter_radius True
MAT use_raytrace_refraction True surface_render_method DITHERED
VIEW transforms ['NONE']
compositing_node_group True
bevel node in eevee? ShaderNodeBevel exists True
RT opts ['fast_gi_bias', 'fast_gi_distance', 'fast_gi_method', 'fast_gi_quality', 'fast_gi_ray_count', 'fast_gi_resolution', 'fast_gi_step_count', 'fast_gi_thickness_far', 'fast_gi_thickness_near', 'ray_tracing_method', 'ray_tracing_options', 'shadow_ray_count', 'use_fast_gi', 'use_raytracing', 'volumetric_ray_depth']

real	0m2.010s
user	0m0.060s
sys	0m0.000s
```

</details>

**tool call:** Bash

```
grep -rn "tonemap_mode\|tonemap_exposure\|tonemap_white" godot --include=*.tres --include=*.tscn --include=*.gd | head -8; grep -n "parity\|AgX\|Standard\|tonemap" swarm/journal/wear.md | head
```

<details><summary>result: Bash</summary>

```
godot/actors/player/test_player.tscn:30:tonemap_mode = 2
godot/labs/body_lab/body_lab.gd:130:	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
godot/labs/material_lab/fx_lab.gd:48:	e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
godot/labs/material_lab/se_surfaces.gd:90:	e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
godot/labs/material_lab/wear_lab.gd:37:	e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
godot/tests/coverage.gd:417:	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
godot/tests/coverage.gd:418:	env.tonemap_exposure = 1.0
godot/tests/coverage.gd:444:	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
3:- 2026-12-17 STARTED: lane wear (C22): mask bake, bevels + weighted normals, masked shader layers (all mappings), Blender preview parity, material lab proof.
56:  through `render_asset` get it automatically. Parity: `godot/labs/material_lab/results/2026-12-17-wear/parity_godot_vs_blender.png`.
```

</details>

**tool call:** Bash

```
grep -rln "WorldEnvironment\|Environment" godot/world --include=*.tscn --include=*.tres 2>/dev/null | head -3; grep -rn "tonemap" godot/world godot/core 2>/dev/null | head -5; cat assetgen/out/bench/hydrant/history.json | python -c "import json,sys;[print(e['round'],e['score'],e.get('glb_sha1'),e.get('rendered')) for e in json.load(sys.stdin)]"
```

<details><summary>result: Bash</summary>

```
godot/world/parkour_01.tscn
godot/world/fx/atmosphere.gd:127:	e.tonemap_mode = Environment.TONE_MAPPER_AGX
godot/world/fx/atmosphere.gd:128:	e.tonemap_exposure = 1.0
godot/world/gen_parkour_01.py:186:    w('tonemap_mode = 2')
godot/world/gen_parkour_01.py:187:    w('tonemap_white = 6.0')
godot/world/level/backdrop/bake_backdrop.gd:8:## The level's storm environment is used with lightning off, flash 0, tonemap LINEAR, no glow / SSAO /
0 3.42 11830b1cecbd 2026-12-17 21:45:40
1 5.33 47f12f5a7972 2026-12-18 00:49:42
2 5.0 626c81d9a7f9 2026-12-18 00:56:02
3 5.4 dc74be0e469d 2026-12-18 01:07:31
4 6.4 5a4c91fed242 2026-12-18 01:16:08
```

</details>

**tool call:** Bash

```
python -c "import sys;print(sys.version)"; python -c "import numpy,PIL;print(numpy.__version__,PIL.__version__)"; python -c "import scipy;print('scipy',scipy.__version__)" 2>&1|tail -1; python -c "import skimage;print('skimage',skimage.__version__)" 2>&1|tail -1; python -c "import cv2;print('cv2',cv2.__version__)" 2>&1|tail -1; python -c "import anthropic;print('anthropic',anthropic.__version__)" 2>&1|tail -1; "/c/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b --factory-startup --python-expr "import sys,numpy;print('BPY',sys.version,numpy.__version__)" 2>&1 | grep BPY
```

<details><summary>result: Bash</summary>

```
3.13.15 (tags/v3.13.15:4061bc4, Aug  5 2026, 13:05:39) [MSC v.1944 64 bit (AMD64)]
2.4.3 12.1.1
scipy 1.17.1
ModuleNotFoundError: No module named 'skimage'
ModuleNotFoundError: No module named 'cv2'
ModuleNotFoundError: No module named 'anthropic'
BPY 3.13.9 (main, Jan 16 2026, 12:29:45) [MSC v.1944 64 bit (AMD64)] 2.3.4
```

</details>

**tool call:** Write `game2\swarm\reference\m-judge\code_bench.md`

```
{
 "file_path": "game2\\swarm\\reference\\m-judge\\code_bench.md",
 "content": "# C23 code survey: the C21 bench and what the new judge can reuse\n\nLane: code-analysis (read-only). 2026-12-18. Paths are repo-relative; `file:line`.\n\n## 1. Blender headless\n- Exe: `$BLENDER` or `C:\\Program Files\\Blender Foundation\\Blender 5.1\\blender.exe` (bench/render.py:436, render/views.py:30). Installed: **5.1.2**. Startup ~2 s.\n- Bench call (render.py:468): `[blender, \"-b\", \"--factory-startup\", \"--python-exit-code\", \"1\", \"--python\", <abs render.py>, \"--\", \"--job\", <job.json>]`, cwd=ROOT, stdout+stderr to `%TEMP%/bench_<asset>_*/blender.log` (kept only on failure).\n- Same file, two roles: `__main__` tries `import bpy` → `_blender_main(job)` (render.py:525-540), else `_driver()`.\n- views.py:145: N parallel `blender -b --factory-startup --python render_views.py -- --list jobs.txt --res 384` (no `--python-exit-code`: errors only show as missing panels).\n- Blender Python 3.13.9 + numpy 2.3.4 (no PIL). System Python 3.13.15: numpy, PIL, **scipy 1.17.1**; no skimage / cv2 / anthropic SDK.\n\n## 2. How render.py builds the scene (`_blender_main`, ren
... [12179 more characters cut]
```

<details><summary>result: Write `game2\swarm\reference\m-judge\code_bench.md`</summary>

```
File created successfully at: game2\swarm\reference\m-judge\code_bench.md (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Bash

```
wc -w game2/swarm/reference/m-judge/code_bench.md
```

<details><summary>result: Bash</summary>

```
1812 game2/swarm/reference/m-judge/code_bench.md
```

</details>

**tool call:** Bash

```
cd game2/swarm/reference/m-judge && python - <<'EOF'
p='code_bench.md'; s=open(p,encoding='utf-8').read()
rep=[
("""- Preview = Godot shader port: kit atlas + relief (255-322), surf scans uv/world/triplanar (366-435), glass (329-361, BLENDED, alpha), fluid (437-508), **C22 `_wear` (566-704)**: masks from `<glb>_masks.png/.json` (`wear_info` 519) on UV2 renamed `UVMasks` (927-928), height in vertex-colour alpha (581), triplanar `wear_noise.png`; layers sun-fade, grime, rust bloom + streaks, chips (primer / bare / rim, exposure, patch), dust, mud, mask AO. Masked `uv` surfaces become triplanar (740).""",
"""- Preview = Godot shader port: kit atlas (255-322), surf scans (366-435), glass (329-361, BLENDED), fluid (437-508), **C22 `_wear` (566-704)**: `<glb>_masks.png/.json` (`wear_info` 519) on UV2 `UVMasks` (927-928), height in vertex-colour alpha (581); grime, rust, chips, dust, mud, mask AO. Masked `uv` surfaces go triplanar (740)."""),
("""- Driver (407-522): next free round (442-447), **`--round N` rmtree's the round folder incl. verdicts** (448-449), random set tokens / pair ids / A-B side (`secrets`, `random`, unseeded, 457, 480-491), re-saves PNGs via P
... [2814 more characters cut]
```

<details><summary>result: Bash</summary>

```
1673 code_bench.md
```

</details>

**tool call:** Bash

```
cd game2/swarm/reference/m-judge && python - <<'EOF'
p='code_bench.md'; s=open(p,encoding='utf-8').read()
rep=[
("""- 3/4 direction `d34` az 35°, el 24° (43, 122).
""",""),
("""- `place` (167-181): yaw, optional `real_size_m` scale, ground min z=0, centre XY. Swapping = `park` ±5000 m in X (183-185).""",
"""- `place` (167-181) grounds + centres; `park` ±5000 m X (183-185)."""),
("""  - `whole`: `fit_whole` (192-221) 50 mm, binary search for 90 % fill, 3 re-centring passes.""","""  - `whole`: `fit_whole` (192-221), 3/4 az 35 el 24, 50 mm, 90 % fill."""),
("""- Blender Python 3.13.9 + numpy 2.3.4 (no PIL). System Python 3.13.15: numpy, PIL, **scipy 1.17.1**; no skimage / cv2 / anthropic SDK.""",
"""- Blender Python: numpy, no PIL. System Python 3.13: numpy, PIL, **scipy**; no cv2 / skimage / anthropic SDK."""),
("""- Same file, two roles: `__main__` tries `import bpy` → `_blender_main(job)` (render.py:525-540), else `_driver()`.""",
"""- One file, two roles: `import bpy` ok → `_blender_main` else `_driver` (525-540)."""),
("""10. **Windows paths**: `str(glb).startswith(ROOT)` (render.py:498) fails on a drive-letter case mismatch, so the absolute path lands in
... [595 more characters cut]
```

<details><summary>result: Bash</summary>

```
1625 code_bench.md
```

</details>

**tool call:** Bash

```
cd game2/swarm/reference/m-judge && python - <<'EOF'
p='code_bench.md'; s=open(p,encoding='utf-8').read()
rep=[
("""- refs.json: per asset `glb`, `focus`, `refs[] {id, source, res, keep, yaw_deg, real_size_m, focus, why}`. fetch_refs.py: Poly Haven API `files/<id>` → glTF + includes, md5-checked, into `assetgen/reference/<asset>/raw/<id>/` (git-ignored, **currently deleted by cleanup: first run re-downloads 4k sets**).""",
"""- refs.json: `glb`, `focus`, `refs[] {id, keep, yaw_deg, real_size_m, focus}`. fetch_refs.py: Poly Haven API → `assetgen/reference/<asset>/raw/<id>/` (git-ignored, currently deleted)."""),
("""- Gate 13 bench (harness/gates/bench.py): reads last history entry, PASS only at 10/10 with matching GLB sha, else WARN, never FAIL.""",
"""- Gate 13 (gates/bench.py): last history entry; PASS at 10/10 + same GLB sha, else WARN."""),
("""| `load_ours` / `load_ref` | reuse; ladder needs a third loader that edits the ref's node trees |""","""| `load_ours` / `load_ref` | reuse; ladder adds a node-editing loader |"""),
("""- Deliberate deviations: metallic × 0.6 (427), detail map fixed `DETAIL_K`=0.6 (236), no hex tiling, AO baked into albedo (423)."
... [730 more characters cut]
```

<details><summary>result: Bash</summary>

```
1558 code_bench.md
```

</details>

**tool call:** Bash

```
cd game2/swarm/reference/m-judge && python - <<'EOF'
p='code_bench.md'; s=open(p,encoding='utf-8').read()
rep=[
("""- `CRITERIA` six 0-10 criteria, `PICKS` A/B/cant_tell (score.py:24-25). `validate` (28-46): every pair, scores 0-10, ≥ 3 defects per side.""",
"""- `validate` (score.py:28-46): every pair, six criteria 0-10, ≥ 3 defects/side."""),
("""Lane: code-analysis (read-only). 2026-12-18. Paths are repo-relative; `file:line`.
""","""Code-analysis lane, 2026-12-18. `file:line`, repo-relative.
"""),
("""- World grey 0.42, strength 1 (84-89). One SUN key""","""- World grey 0.42 (84-89). SUN key"""),
("""13. `pick_detail` biases toward high-gradient areas (decals, edges): the exact "most textured" cherry-pick C23(e) replaces.""","""13. `pick_detail` cherry-picks decals / edges: what C23(e) replaces."""),
]
for a,b in rep:
    assert a in s, a[:50]; s=s.replace(a,b)
open(p,'w',encoding='utf-8').write(s)
EOF
wc -w code_bench.md; python -c "
import re;s=open('code_bench.md',encoding='utf-8').read();print(len(re.findall(r'[A-Za-z0-9]+',re.sub(r'\`\`\`.*?\`\`\`','',s,flags=re.S))))"
```

<details><summary>result: Bash</summary>

```
1538 code_bench.md
1609
```

</details>

**tool call:** Bash

```
cd game2/swarm/reference/m-judge && python - <<'EOF'
p='code_bench.md'; s=open(p,encoding='utf-8').read()
rep=[
("""Gate statuses PASS/WARN/FAIL/SKIP; `details` lines printed unless `-q`. Taken numbers: 9-13. Plugins are loaded as `gate_<stem>`, not packages: load other files with `importlib.util.spec_from_file_location` (views.py:119-123).""",
"""Statuses PASS/WARN/FAIL/SKIP. Numbers 9-13 taken. Plugins aren't packages: load helpers via `spec_from_file_location` (views.py:119-123)."""),
("""15. """,""""""),
("""4. **Alpha glass**: our glass is BLENDED alpha (render_views.py:360), the reference uses glTF transmission + raytraced refraction (render.py:157-158); chemistry_set glass rendered opaque black (blackboard 2026-12-18). Not comparable pixels: exclude glass from (a) and the crop energy.""",
"""4. **Alpha glass**: ours BLENDED alpha (render_views.py:360), ref glTF transmission + refraction (render.py:157-158); chemistry_set glass rendered black. Exclude glass from (a)."""),
]
for a,b in rep:
    assert a in s, a[:50]; s=s.replace(a,b)
open(p,'w',encoding='utf-8').write(s)
EOF
wc -w code_bench.md
```

<details><summary>result: Bash</summary>

```
Traceback (most recent call last):
  File "<stdin>", line 10, in <module>
AssertionError: 15. 
1538 code_bench.md
```

</details>

**tool call:** Bash

```
cd game2/swarm/reference/m-judge && python - <<'EOF'
p='code_bench.md'; s=open(p,encoding='utf-8').read()
rep=[
("""Gate statuses PASS/WARN/FAIL/SKIP; `details` lines printed unless `-q`. Taken numbers: 9-13. Plugins are loaded as `gate_<stem>`, not packages: load other files with `importlib.util.spec_from_file_location` (views.py:119-123).""",
"""Statuses PASS/WARN/FAIL/SKIP. Numbers 9-13 taken. Plugins aren't packages: load helpers via `spec_from_file_location` (views.py:119-123)."""),
("""4. **Alpha glass**: our glass is BLENDED alpha (render_views.py:360), the reference uses glTF transmission + raytraced refraction (render.py:157-158); chemistry_set glass rendered opaque black (blackboard 2026-12-18). Not comparable pixels: exclude glass from (a) and the crop energy.""",
"""4. **Alpha glass**: ours BLENDED alpha (render_views.py:360), ref glTF transmission + refraction (render.py:157-158); chemistry_set glass rendered black. Exclude glass from (a)."""),
]
for a,b in rep:
    assert a in s, a[:50]; s=s.replace(a,b)
open(p,'w',encoding='utf-8').write(s)
EOF
wc -w code_bench.md
```

<details><summary>result: Bash</summary>

```
1512 code_bench.md
[This command modified 1 file you've previously read: swarm\reference\m-judge\code_bench.md. Call Read before editing.]
```

</details>

**tool call:** Bash

```
cd game2/swarm/reference/m-judge && python - <<'EOF'
p='code_bench.md'; s=open(p,encoding='utf-8').read()
a="""2. **Bench is not versioned**: matlib textures, render_views.py, Blender version can change between rounds while `glb_sha1` stays equal. Hydrant r1 was judged once without wear layers (journal hydrant.md:4-8, blackboard 2026-12-17)."""
b="""2. **Bench unversioned**: matlib, render_views.py, Blender can change under an equal `glb_sha1` (hydrant r1 first rendered without wear: hydrant.md:4-8)."""
assert a in s; s=s.replace(a,b); open(p,'w',encoding='utf-8').write(s)
EOF
wc -w code_bench.md
```

<details><summary>result: Bash</summary>

```
1501 code_bench.md
```

</details>

**tool call:** Bash

```
cd game2/swarm/reference/m-judge && sed -i 's/Startup ~2 s\./Startup 2 s./; s/ (kept only on failure)//' code_bench.md && wc -w code_bench.md
```

<details><summary>result: Bash</summary>

```
1497 code_bench.md
```

</details>

## Agent

I wrote `game2\swarm\reference\m-judge\code_bench.md` (1,497 words). It covers how render.py and score.py work today, what C23 (a)–(f) can reuse or must rewrite, a gate 14 `judge.py` skeleton, and 14 risks. I checked the Blender 5.1.2 attribute names by running a headless script.

- **Blender call:** `blender.exe -b --factory-startup --python-exit-code 1 --python render.py -- --job job.json` (render.py:468). The exe is `$BLENDER` or `C:\Program Files\Blender Foundation\Blender 5.1\blender.exe`.
- **Timing:** about 10–20 s per asset (bench journal).
- **Main risks:**
  - `--round N` deletes old verdicts.
  - Nothing records the bench version.
  - Eevee's raytracing is screen-space only.
  - Glass renders differently in ours and the references.
  - AgX/Standard/Filmic differ between bench, review and labs.
  - The 4k reference downloads were deleted and must be re-fetched.
