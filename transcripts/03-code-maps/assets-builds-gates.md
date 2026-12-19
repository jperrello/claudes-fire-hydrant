# Code map: assets, builds, gates

## User / orchestrator

You are a code-analysis lane in the game2 swarm (repo game2, Windows, Git Bash). Read-only except for ONE output file: `swarm/reference/m-judge/code_assets.md` (≤ 1500 words).

Read CLAUDE.md, swarm/blackboard.md, swarm/journal/hydrant.md, crates.md, tank.md. Then map the asset pipeline:
1. How every GLB family is built: `assetgen/build_*.sh` scripts and `assetgen/src/*/build.py` (props, buildings, mines, ugprops, skeleton, body): exact commands, Blender invocation, how long a full family rebuild takes (look in swarm/archive journals for timings), outputs under godot/assets/gen/.
2. The hydrant: which file/function builds `props/hydrant` (grep), its spec (`assetgen/specs/parts/hydrant.yaml`), its current masks preset, triangle budget (run_tests.gd / check scripts), and how to rebuild + re-import just the hydrant (exact commands incl. godot --import and `python -m assetgen.matlib.import_hook`).
3. Count assets per family and how many currently pass `masks=` to bl.convert (grep), and what an all-assets wear-mask rollout would touch (files, builders; per-family lane split by file ownership so 6-10 parallel lanes never edit the same file).
4. `harness/run.py`: list all gates, what each checks, typical runtime, which ones touch assets/materials/budgets (gate 3b dressing budget, gate 8 materials, gate 9 shape, 10 views, 11 coverage), and the current state: run `python harness/run.py` (default gates) and record PASS/FAIL per gate and the failing messages (this may take several minutes; use a 10 min timeout; if Godot lock errors occur wait and retry once). Do not fix anything.
5. `godot/` project: where assets are placed in the level (so we know which ones matter most), and the gate that reads draw calls.
Reply with ≤ 100 words summary including the gate results.

## Agent

I'll start the gate run in the background first, then read the docs.

**tool call:** Bash

```
(time python harness/run.py) > "~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/gates.txt" 2>&1
```

<details><summary>result: Bash</summary>

```
Command running in background with ID: bs91fiztv. Output is being written to: ~\AppData\Local\Temp\claude\<project>\0437fdc8-2708-4e2c-9fd5-b09cb425f2cf\tasks\bs91fiztv.output. You will be notified when it completes — do not poll that file or sleep while waiting. Read the file only if the user asks for progress, or if you need a line it prints before you can go on, such as a server's ready line or port.
```

</details>

**tool call:** Bash

```
wc -l swarm/blackboard.md swarm/journal/hydrant.md swarm/journal/crates.md swarm/journal/tank.md; ls assetgen assetgen/src assetgen/build_*.sh harness harness/gates godot/assets/gen; ls swarm/reference
```

<details><summary>result: Bash</summary>

```
83 swarm/blackboard.md
   98 swarm/journal/hydrant.md
   81 swarm/journal/crates.md
   87 swarm/journal/tank.md
  349 total
assetgen/build_body.sh
assetgen/build_buildings.sh
assetgen/build_mines.sh
assetgen/build_props.sh
assetgen/build_skeleton.sh
assetgen/build_ugprops.sh

assetgen:
bench
build_body.sh
build_buildings.sh
build_mines.sh
build_props.sh
build_skeleton.sh
build_ugprops.sh
gates
matlib
out
qa
reference
render
review
specs
src

assetgen/src:
body
buildings
mines
props
skeleton
ugprops

godot/assets/gen:
body
buildings
matlib
mines
props
skeleton
ugprops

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
```

</details>

**tool call:** Bash

```
cat swarm/blackboard.md swarm/journal/hydrant.md; ls swarm/reference/m-judge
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
... [17426 more characters cut]
```

</details>

**tool call:** Bash

```
tail -30 swarm/journal/crates.md; echo ----; tail -30 swarm/journal/tank.md; echo ----; for f in assetgen/build_*.sh; do echo "== $f"; cat $f; done
```

<details><summary>result: Bash</summary>

```
- Gates: my rows PASS (assets fail only on hydrant_spec, not mine); materials, import PASS.
- Still open (not in my lane): wood scan softness (waiting on wear's hi-res painted-wood variant: I'll switch
  `SIDING` to it, but its board joints must match CRT_LINES or I need its joint table); the siding variant's macro
  variation is world-space, so one darker patch can still span crates at 20 m (a wood variant with
  macro_strength 0 would fix that); bench shadow maps show stair-stepped shadow edges at the 0.21 m crop (bench).
- SUBMIT round 2
- 2026-12-18 Round 2 verdict 5.0 (plateau). Round 3 changes:
  - Wood -> `surf_siding_hd` (1600 px/m, same joints: CRT_LINES unchanged). Boards built sharp; spec row bevel
    `CRATE_BEVEL = {"materials": ["surf_siding_hd"], "width": .005, "segments": 2, "max_tris": 5400}` (falls back
    to 1 segment: 4640 tris; ammo_crate capped at 950 -> 830). Hardware stays hard-edged.
  - Masks: chip .3 + `chip_exposure` .7 + `chip_patch` .3 on wood (hardware chip_patch 0), dust .55, mud .35,
    decal_wear .25. Stencil relief 0.35 px on every crt_* region (default 1 px read as embossed).
  - Handles vary per end: steel bail hanging, bail swung up, brackets with the bar missing, plain grip cleat.
  - Top crate re-seated square on the front middle crate (skids on its lid between the straps): no overhang.
  - Checked: no magenta in any round-3 _raw render (pixel scan).
  - The "light diagonal patch across the middle crate at 20 m" is the bench mannequin
... [13198 more characters cut]
```

</details>

**tool call:** Bash

```
for d in godot/assets/gen/*/; do echo "$d $(find $d -name '*.glb' | wc -l)"; done; find godot/assets/gen -name '*.glb' | wc -l; echo; grep -rn "masks=" assetgen/src --include=*.py | grep -v "def \|masks=None" | head -40; echo; grep -rn "masks=" assetgen/src --include=*.py | awk -F: '{print $1}' | sort | uniq -c
```

<details><summary>result: Bash</summary>

```
godot/assets/gen/body/ 5
godot/assets/gen/buildings/ 32
godot/assets/gen/matlib/ 0
godot/assets/gen/mines/ 8
godot/assets/gen/props/ 86
godot/assets/gen/skeleton/ 1
godot/assets/gen/ugprops/ 62
194

assetgen/src/props/build.py:70:                st = bl.convert(keep=tuple(sp.get("keep", ())), masks=sp.get("masks"), bevel=sp.get("bevel"))  # C22 opt-in
assetgen/src/props/specs_props.py:87:                                  masks={"preset": "painted_steel_abandoned", "chip": 0.5, "chip_scale": 0.2, "chip_exposure": 0.8,
assetgen/src/props/specs_propsb.py:52:                               masks=CRATE_MASKS, bevel=dict(CRATE_BEVEL, max_tris=1100),
assetgen/src/props/specs_propsb.py:56:                               masks=CRATE_MASKS, bevel=CRATE_BEVEL),
assetgen/src/ugprops/build.py:216:            st = bl.convert(vis, keep=KEEP, masks=getattr(b[name], "masks", None), bevel=getattr(b[name], "bevel", None))

      1 assetgen/src/props/build.py
      1 assetgen/src/props/specs_props.py
      2 assetgen/src/props/specs_propsb.py
      1 assetgen/src/ugprops/build.py
```

</details>

**tool call:** Bash

```
grep -rn "\.masks\s*=\|masks = \|\"masks\"" assetgen/src --include=*.py | head; echo; sed -n 75,100p assetgen/src/props/specs_props.py; grep -n "def build_hydrant\|def _hyd" assetgen/src/props/street.py; grep -n "hydrant" godot/tests/run_tests.gd assetgen/src/props/check_props.py assetgen/src/props/godot_check.gd | head; cat assetgen/specs/parts/hydrant.yaml | head -60
```

<details><summary>result: Bash</summary>

```
assetgen/src/props/build.py:70:                st = bl.convert(keep=tuple(sp.get("keep", ())), masks=sp.get("masks"), bevel=sp.get("bevel"))  # C22 opt-in
assetgen/src/ugprops/build.py:215:            # C22 opt-in: a builder sets `fn.masks = {...}` / `fn.bevel = {...}` on its build function
assetgen/src/ugprops/build.py:216:            st = bl.convert(vis, keep=KEEP, masks=getattr(b[name], "masks", None), bevel=getattr(b[name], "bevel", None))
assetgen/src/ugprops/lab.py:731:containment_tank.masks = {

                                  mats=["surf_crystal_glow", "surf_rock_tri"], emissive=[]),  # C20 (nature): glow = library crystal_glow
    "crystal_c":             dict(size=(None, None, 3.5), tris=600, collide=True, **C12,
                                  mats=["surf_crystal_glow", "surf_rock_tri"], emissive=[]),  # C20 (nature): glow = library crystal_glow
    # ---- street.py (v2)
    "mailbox":               dict(size=(0.2, None, 1.34), tris=400, collide=True, **C12,
                                  mats=["surf_paint_worn", "surf_wood_weathered"] + _r("mail_us", "se_mail_number"), front=()),
    "picket_fence":          dict(size=(3.0, None, 1.1), tris=600, collide=True, **C12, mats=["surf_paint_worn"],
                                  exact_x=(-1.5, 1.5), front=()),
    "hydrant":               dict(size=(None, None, 0.778), tris=6400, collide=True, **C12,  # M-HP hero prop (C21/C22)
                                  mats=["surf_paint_clean", "surf_paint_clean_gloss"
... [3947 more characters cut]
```

</details>

**tool call:** Bash

```
grep -rn "\.masks *=\|\.bevel *=" assetgen/src | head; echo; for f in assetgen/src/props/*.py assetgen/src/ugprops/*.py assetgen/src/buildings/*.py assetgen/src/mines/*.py; do n=$(grep -c "^def build_" $f); [ $n -gt 0 ] && echo "$f $n"; done; echo; sed -n 1,80p assetgen/src/props/build.py
```

<details><summary>result: Bash</summary>

```
assetgen/src/ugprops/build.py:215:            # C22 opt-in: a builder sets `fn.masks = {...}` / `fn.bevel = {...}` on its build function
assetgen/src/ugprops/lab.py:731:containment_tank.masks = {
assetgen/src/ugprops/lab.py:743:containment_tank.bevel = False   # chamfers are modelled (see _tk_fillet)

assetgen/src/props/cars2.py 5
assetgen/src/props/civil.py 5
assetgen/src/props/military.py 9
assetgen/src/props/nature.py 7
assetgen/src/props/pb_v2.py 14
assetgen/src/props/roadside.py 11
assetgen/src/props/rocks.py 4
assetgen/src/props/sitegear.py 8
assetgen/src/props/street.py 12
assetgen/src/props/vehicles.py 2
assetgen/src/props/vehicles2.py 3
assetgen/src/buildings/build.py 1
assetgen/src/mines/ugbuild.py 14
assetgen/src/mines/ugfield.py 1

"""Build every C6 prop GLB into godot/assets/gen/props/.

Usage (Git Bash, from repo root):
  "/c/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b --factory-startup \
      --python assetgen/src/props/build.py -- [--only cone,guardrail_4m] [--out DIR]
"""
import importlib
import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from lib import bl, clear_scene, export  # noqa: E402
from specs import SPECS  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "godot", "assets", "gen", "props")


# Builder modules are discovered: every module in this folder that defines BUILDERS (props + propsb lanes can add
# new modules wi
... [2394 more characters cut]
```

</details>

**tool call:** Bash

```
python - <<'EOF'
import re,glob,os
for fam in ["props","ugprops","buildings","mines"]:
    for f in sorted(glob.glob(f"assetgen/src/{fam}/*.py")):
        s=open(f,encoding="utf-8").read()
        m=re.search(r"BUILDERS\s*=\s*\{(.*?)\n\}",s,re.S)
        if m:
            keys=re.findall(r'["\'](\w+)["\']\s*:',m.group(1))
            print(fam,os.path.basename(f),len(keys))
EOF
ls assetgen/src/ugprops assetgen/src/buildings assetgen/src/mines assetgen/src/props | head -80; grep -n "SPECS\|specs_props\|specs_propsb" assetgen/src/props/specs.py | head
```

<details><summary>result: Bash</summary>

```
props cars2.py 5
props civil.py 7
props military.py 9
props nature.py 8
props pb_v2.py 14
props roadside.py 10
props rocks.py 6
props sitegear.py 8
props street.py 12
props vehicles.py 4
props vehicles2.py 3
ugprops infra.py 13
ugprops lab.py 21
ugprops mine.py 23
assetgen/src/buildings:
__pycache__
_shots
bb_houses.py
bb_parts.py
bb_render.gd
build.py
buildings.py
buildings_cr.py
buildings_q.py
gate.py
godot_check.gd
lib.py
materials.py
registry.py
render.py
render_godot.gd
specs.json
walk_check.gd

assetgen/src/mines:
__pycache__
_cache
mlib.py
ugbuild.py
ugfield.py

assetgen/src/props:
__pycache__
_propsb_shots
build.py
cars2.py
check_props.py
civil.py
godot_check.gd
lib.py
military.py
nature.py
pb_sheet.gd
pb_v2.py
pbkit.py
render_props.py
roadside.py
rocks.py
sitegear.py
specs.py
specs_props.py
specs_propsb.py
street.py
vehicles.py
vehicles2.py

assetgen/src/ugprops:
__pycache__
_shots
build.py
godot_check.gd
hook.py
infra.py
lab.py
mine.py
render_sheet.gd
sheet.py
ugkit.py
ulib.py
9:SPECS = {
72:# specs_props.py and replaces the legacy row of the same name above. Extra keys there (all optional, also usable by
76:from specs_props import PROPS as _PROPS  # noqa: E402
78:SPECS.update(_PROPS)
80:# ---- propsb lane (M-V2, C12): military, sitegear, nature, rocks + the v2 propsb props, in specs_propsb.py.
81:from specs_propsb import PROPSB as _PROPSB  # noqa: E402
83:SPECS.update(_PROPSB)
87:    """SPECS in Godot axes for godot_check.gd (x width, y up, z length):
... [139 more characters cut]
```

</details>

**tool call:** Bash

```
grep -n "bl.convert\|convert(" assetgen/src/buildings/*.py assetgen/src/mines/*.py assetgen/src/skeleton/*.py assetgen/src/body/*.py assetgen/src/ugprops/build.py | head; grep -n "def convert" -A12 assetgen/matlib/bl.py | head -30; sed -n 1,30p assetgen/src/buildings/build.py; grep -c "\"" assetgen/src/props/specs_props.py >/dev/null; python -c "
import sys;sys.path.insert(0,'assetgen/src/props')
import specs_props,specs_propsb
print('specs_props',len(specs_props.PROPS),'specs_propsb',len(specs_propsb.PROPSB))"
```

<details><summary>result: Bash</summary>

```
assetgen/src/buildings/build.py:8:bl.convert(keep=spec keep) -> bl.export. Then roles.json (C12a recolour roles) is merged for the built names and
assetgen/src/buildings/build.py:59:    stats = bl.convert([ob], keep=tuple(spec.get("keep", ())))
assetgen/src/buildings/lib.py:8:  per-corner colours are multipliers on the material hue. `bl.convert()` (run by build.py) folds all of them into
assetgen/src/buildings/lib.py:11:  "surf_brick". convert() gives those faces metre box-UVs. The per-corner colour multiplies the texture:
assetgen/src/buildings/lib.py:16:- Emissive parts keep their names (window_lit, neon_*, lamp_*): FX scripts drive them; convert() keeps them.
assetgen/src/buildings/lib.py:177:        without uv get theirs from bl.convert(). tint_mat: multiply the corner colours by that legacy
assetgen/src/buildings/registry.py:15:        keep=(),                    # extra legacy material names bl.convert() must keep (count as plain surfaces)
assetgen/src/mines/mlib.py:3:`bl.convert()` at export), library materials (`surf_*`, `kit_*`) resolved through `matlib.bl`, emissive
assetgen/src/mines/mlib.py:341:    stats = bl.convert(objects=objects, keep=keep)
assetgen/src/skeleton/build.py:101:    print(f"[build] convert {bl.convert()}")
392:def convert_object(ob, keep=(), auto=None) -> dict:
393-    me = ob.data
394-    if not me.polygons:
395-        return {}
396-    mats = [m for m in me.materials]
397-    names = [m.name if m else "" for m in mats]
398-    props = [_mat_pro
... [2276 more characters cut]
```

</details>

**tool call:** Bash

```
grep -c "register\|^@" assetgen/src/buildings/{buildings,buildings_q,buildings_cr,bb_houses}.py; grep -n "def register\|^def b(" assetgen/src/buildings/registry.py | head -3; ls swarm/archive | head -40; grep -rniE "([0-9]+(\.[0-9]+)? ?(min|minutes|s\b|sec))" swarm/archive swarm/journal 2>/dev/null | grep -iE "build|rebuild|import|full|all props|ugprops|harness|gate" | grep -iE "took|takes|runtime|in [0-9]|~[0-9]|wall" | head -40
```

<details><summary>result: Bash</summary>

```
assetgen/src/buildings/buildings.py:0
assetgen/src/buildings/buildings_q.py:0
assetgen/src/buildings/buildings_cr.py:0
assetgen/src/buildings/bb_houses.py:0
blackboard_M-4L.md
blackboard_M-CR.md
blackboard_M-PL.md
blackboard_M-RV.md
blackboard_M-SE.md
blackboard_M-SP.md
blackboard_M-TX.md
blackboard_M-V2.md
journal_M-4L
journal_M-CR
journal_M-PL
journal_M-RV
journal_M-SE
journal_M-SP
journal_M-TX
journal_M-V2
swarm/archive/blackboard_M-CR.md:180:  (`AnimatableBody3D`, cycles automatically between y 0 and −16, ~8 s travel, ~6 s dwell, gates) in a
swarm/archive/blackboard_M-PL.md:48:`PASS|WARN|FAIL <check>: ...`. A plain `python harness/run.py` must stay under ~2 min extra in total, so only cheap
swarm/archive/blackboard_M-SP.md:88:  for ~2 s and saves `harness/out/main.png`.
swarm/archive/journal_M-4L/harness.md:108:     - If the player makes < 0.5 m progress in 1 s, it tries a jump, then a 0.7 s strafe.
swarm/archive/journal_M-4L/harness.md:109:     - PASS when within 8 m (horizontal) of the hall centre with |y − floor| ≤ 1, within 15 s.
swarm/archive/journal_M-4L/harness.md:144:- `Input.action_press("move_forward")` works under `--headless` and drives the real player (mine walk reaches the hall in 5.1 s).
swarm/archive/journal_M-4L/harness.md:184:- mine_walk: reached the hall in 5.1 s, min y 0.0;
swarm/archive/journal_M-CR/dcore.md:170:   Nothing in the build is pathological: the whole headless process runs in 2.5 s. The >300 s hangs were probably
swarm/archive/journal_M-CR/
... [2830 more characters cut]
```

</details>

**tool call:** Bash

```
grep -rniE "props|ugprops|buildings|import" swarm/archive/journal_M-SE swarm/archive/journal_M-TX 2>/dev/null | grep -iE "[0-9]+ ?(min|s)\b" | grep -iE "full|all|rebuild|build_|import|took|takes|~" | head -25; ls swarm/archive/journal_M-SE
```

<details><summary>result: Bash</summary>

```
chars.md
core.md
houses.md
lab.md
military.md
mineprops.md
mines.md
nature.md
orchestrator.md
review.md
runtime.md
sites.md
street.md
vehicles.md
```

</details>

**tool call:** Bash

```
grep -rnE "[0-9]+ ?(min|minutes|s)\b|seconds" swarm/archive/journal_M-SE swarm/archive/journal_M-TX swarm/journal | grep -iE "build|import|views|render|harness" | head -25
```

<details><summary>result: Bash</summary>

```
swarm/journal/bench.md:11:    renders in round_<n>/_raw/ for yourself, never for the critic). ~10-20 s per asset.
```

</details>

**tool call:** Bash

```
S="~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/hyd"; mkdir -p "$S"; time ("/c/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b --factory-startup --python assetgen/src/props/build.py -- --only hydrant --out "$S" 2>&1 | grep "\[build\]\|Error\|Traceback"); ls -la "$S"
```

<details><summary>result: Bash</summary>

```
[build] hydrant                  tris= 6392/6400 objs=['Hydrant', 'Hydrant-convcolonly'] c12={'kit': 0, 'kept': 0, 'surf': 3399, 'panel': 3, 'auto': 0, 'masks': {'px': 1024, 'texel_mm': 1.3, 'coverage': 0.511, 'ao_dist': 0.273, 'streak_len': 0.15, 'edge_width': 0.04, 'edge_width_m': 0.025, 'edge_falloff': 1.3, 'wear_k_parts': 0, 'hard_edges': 2776, 'ground_z': 0.0, 'seconds': 33.6}} mats=['kit_cutout', 'surf_paint_clean', 'surf_paint_clean_gloss', 'surf_paint_vehicle', 'surf_rust_metal']
[build] done, failed=[]

real	0m39.497s
user	0m0.000s
sys	0m0.076s
total 2177
drwxr-xr-x 1 jperr 197610       0 Dec 18 10:08 .
drwxr-xr-x 1 jperr 197610       0 Dec 18 10:08 ..
-rw-r--r-- 1 jperr 197610  570768 Dec 18 10:08 hydrant.glb
-rw-r--r-- 1 jperr 197610     992 Dec 18 10:08 hydrant_masks.json
-rw-r--r-- 1 jperr 197610 1636048 Dec 18 10:08 hydrant_masks.png
-rw-r--r-- 1 jperr 197610     429 Dec 18 10:08 hydrant_masks.png.import
```

</details>

**tool call:** Bash

```
wc -l harness/run.py; grep -nE "^def |GATES|DEFAULT|name *=|\"(import|scenes|assets|materials|dressing|walks|perf|carve)" harness/run.py | head -80; for g in harness/gates/*.py; do echo "== $g"; grep -nE "^NAME|^DEFAULT|^NUM|^ORDER|^TITLE|^\"\"\"" -A2 $g | head -8; done
```

<details><summary>result: Bash</summary>

```
951 harness/run.py
40:DEFAULT_GODOT = r"~\Downloads\Godot_v4.6.3-stable_win64.exe\Godot_v4.6.3-stable_win64_console.exe"
41:GODOT = os.environ.get("GODOT", DEFAULT_GODOT)
76:def run_godot(args: list[str], timeout: float = 120, retries: int = 3, need_marker: str | None = None) -> tuple[int, str]:
103:def error_lines(out: str) -> tuple[list[str], list[str]]:
129:        self.num, self.name = str(num), name
141:def gate_import() -> Gate:
142:    g = Gate(1, "import")
171:    return g.set("PASS", f"import ok, {nparsed} scripts compile, main.tscn boots 120 frames headless ({boot_s:.1f} s); 0 errors, {warns} warning(s)")
176:def parse_runner(out: str) -> tuple[dict, dict]:
193:def run_runner(script: str, extra: list[str] | None = None, godot_flags: list[str] | None = None,
210:def gate_from_checks(num, name: str, checks: list[tuple[str, str, str]], extra_fail: list[str]) -> Gate:
239:def gates_scenes_assets(asset_dir: str | None = None) -> list[Gate]:
242:    g2 = gate_from_checks("2", "scenes", checks.get("scenes", []), dead)
243:    g4 = gate_from_checks("4", "assets", checks.get("assets", []), dead)
244:    a = data.get("assets")
250:def gate_materials() -> Gate:
256:    mats = checks.get("materials", [])
257:    mats.append(("import_hook", "FAIL" if missing or hook.returncode not in (0, 1) else "PASS",
260:                 ("import_hook check crashed: " + hook.stdout[-300:]) if hook.returncode not in (0, 1) else
262:    g = gate_from_checks("8", "materials", mats, 
... [6287 more characters cut]
```

</details>

**tool call:** Bash

```
cat "~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/gates.txt" | grep -vE "^\s+PASS" | head -120
```

<details><summary>result: Bash</summary>

```
[2] scenes
    FAIL ug_c10: dressing 147850 tris > 80000 (C11) | shell 65829 tris (max 80000), dressing 147850 tris (max 80000), 3 + 6 lights (max 3 + 6), 413 collision shapes (7 trimesh), UGCams 6/6, chasm fx yes, lift Cage (AnimatableBody3D) at (-7.0, -16.0, 40.0), signal yes

[3] ground
    WARN road_spawn: PlayerSpawn is 7.6 m from a road centreline (info: the spawn clearing is mud, the road climbs NE)
    WARN floor_heights: L_suburb_north 3 pts (worst +11.89 at (2, -98)) | 2514 floor samples every 2 m: 3 off by > 0.3 m, 3 by > 1 m; worst (2, -98) L_suburb_north dy +11.89
    WARN rock_walls: (100, 24) 65.0 m low, beside L_overlook_town; (-8, 20) 6.7 m low, beside Z_crater_loop; (-52, 48) 6.1 m low, beside Z_town; (-54, 50) 6.0 m low, beside L_spawn_road; (-34, 38) 6.0 m low, beside Z_town; (-36, 38) 6.0 m low, beside Z_town | 521 rock samples 5.5..7 m outside the floor edge (13 beside the overlook skipped); 32 below floor + 12 m (C5; deliberate notches allowed)
    WARN props_grounded: 1 minor: @Node3D@397(-67.1, 5.1, -61.7) floats 0.30 m
    WARN scatter_grounded: 1 minor: 3 MultiMesh(es) not checked: instance transforms unreadable headless (assign `multimesh.buffer` instead of set_instance_transform): Generated/SceneryForest_0; LocCrater/PitSlabsHeaved; LocCrater/PitSlabsFlat

[3b] budget
    FAIL ugdress_tris: underground dressing 147850 tris (C11 max 80000)

[4] assets

[6] carve
    WARN underground_containment: 1 m2 reachable > 1.5 m outside the blueprint ground (
... [2946 more characters cut]
```

</details>

**tool call:** Bash

```
grep -n "PASS" "~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/gates.txt" | sed -n '/\[3b\]/,$p' | head -0; sed -n '/\[3b\] budget/,/\[4\]/p' "~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/gates.txt"; sed -n '/\[8\] materials/,/\[9\]/p;/\[9\] shape/,/\[12\]/p' "~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/gates.txt" | cut -c1-200; sed -n 549,576p harness/run.py
```

<details><summary>result: Bash</summary>

```
[3b] budget
    FAIL ugdress_tris: underground dressing 147850 tris (C11 max 80000)
    PASS lights: 37 OmniLight3D/SpotLight3D in the whole level incl. underground (C8 max 40); by lane: { "dnorth": 5, "deast": 6, "fx": 3, "dcrater": 5, "dwest": 5, "dtown": 5, "underground": 2, "ugdress": 6 }
    PASS light_alloc: C8 allocation { "fx": 3, "dcore": 1, "dwest": 5, "dnorth": 5, "dcrater": 5, "deast": 6, "dtown": 6, "underground": 3, "ugdress": 6 }; by lane (meta 'lane' or subtree) { "dnorth": 5, "deast": 6, "fx": 3, "dcrater": 5, "dwest": 5, "dtown": 5, "underground": 2, "ugdress": 6 }
    PASS shadow_lights: 0 Omni/Spot lights with shadows (max 2)
    PASS particles: 4186 live particles in 74 emitting GPUParticles3D (max 40000)
    PASS cpu_particles: CPUParticles3D: none (C8: GPUParticles3D only)
    PASS terrain_tris: terrain 191833 tris (C5 max 300000, incl. scenery)
    PASS ug_tris: underground shell + shafts + lift 65005 tris (C10 max 80000; dressing excluded)
    PASS ug_lights: 2 Omni/Spot lights of the underground lane (C8 allocation 3)
    PASS ugdress_lights: 6 Omni/Spot lights in the underground dressing (C8 allocation 6)
    PASS triangles: meshes 675368 tris, multimesh 273314 tris; total 0.95M before culling/LOD (info)

[4] assets
[8] materials
    PASS matlib_built: 173 library materials load
    PASS matlib_textures: 131 textures VRAM-compressed with mipmaps
    PASS surfaces_body: 5 GLBs: 5 converted, 0 legacy (target 0) | body 0/5 legacy
    PASS surfaces_buil
... [3234 more characters cut]
```

</details>

**tool call:** Bash

```
grep -n "DRAW_BASELINE\s*=\|DRAW_TARGET\s*=\|DRAW_RISE_WARN\s*=" harness/run.py; ls godot/world godot/world/level; grep -rlo "assets/gen/" godot/world --include=*.gd --include=*.tscn | head -40
```

<details><summary>result: Bash</summary>

```
543:DRAW_BASELINE = 5221        # M-TX spawn view (blackboard Budgets)
544:DRAW_TARGET = 1500          # M-V2 spawn view target
545:DRAW_RISE_WARN = 0.10       # WARN when the main view rises > 10 % over the previous run
godot/world:
_shots
fx
gen_parkour_01.py
level
parkour_01.gd
parkour_01.gd.uid
parkour_01.tscn

godot/world/level:
backdrop
dressing
level.gd
level.gd.uid
level.tscn
terrain
underground
godot/world/level/dressing/asset_lib.gd
godot/world/level/dressing/loc_crater.gd
godot/world/level/dressing/loc_east.gd
godot/world/level/dressing/loc_north.gd
godot/world/level/dressing/loc_west.gd
godot/world/level/dressing/_deast/aabbs.gd
godot/world/level/dressing/_deast/hulls.gd
godot/world/level/dressing/_deast/stub_level.gd
godot/world/level/dressing/_dtown/parts.gd
godot/world/level/dressing/_dtown/stub_level.gd
godot/world/level/dressing/_dwest/aabbs.gd
godot/world/level/dressing/_dwest/glbshot.gd
godot/world/level/level.gd
godot/world/level/underground/dressing/tools/inspect_assets.gd
godot/world/level/underground/dressing/ug_dressing.gd
godot/world/level/underground/tools/gen_underground_scene.gd
godot/world/level/underground/underground.gd
godot/world/level/underground/underground.tscn
```

</details>

**tool call:** Bash

```
sed -n 1,40p godot/world/level/dressing/asset_lib.gd | cut -c1-160; ls godot/world/level/dressing; grep -n "hydrant\|containment_tank\|ammo_crate" -r godot/world --include=*.gd | cut -c1-180 | head -20
```

<details><summary>result: Bash</summary>

```
extends RefCounted
## dcore (M-V2, C9): asset loading for the level. Names are GLB basenames; they resolve across
## res://assets/gen/{buildings,props,ugprops,mines}/ (first hit wins). A v2 name whose GLB is not
## built yet falls back to a legacy stand-in (ALIASES, e.g. car_hatchback -> sedan), else to a
## placeholder box of the contract size wearing a library material (never a StandardMaterial3D).
##   Assets.has(n) / path_of(n) / is_building(n) / resolve(n) -> actual GLB name used ("" = placeholder)
##   Assets.instance(n, collide) -> Node3D      GLB (hull collision as imported; if the GLB has none and
##                                              collide, a cached convex hull of its mesh) or placeholder
##   Assets.mesh_of(n) -> Mesh                  one merged mesh (MultiMesh use), materials kept
##   Assets.shapes_of(n) -> [[Shape3D, Transform3D]]  collision shapes in asset space (batch collision)
##   Assets.local_aabb(n) -> AABB               merged mesh AABB (footprints)
##   Assets.tris_of(mesh) / surfaces_of(mesh)   stats
##   Assets.fx(n) -> Node3D | null              res://world/fx/<n>.tscn (or a full res:// path)
##   Assets.report                              name -> "glb" | "alias:<legacy>" | "placeholder"

const MatLib := preload("res://core/matlib/matlib.gd")

const DIRS := ["res://assets/gen/buildings/", "res://assets/gen/props/", "res://assets/gen/ugprops/",
	"res://assets/gen/mines/"]
const BUILDINGS_DIR := "res://assets/gen/buildings/"
const FX_DIR :=
... [4505 more characters cut]
```

</details>

**tool call:** Bash

```
python - <<'EOF'
import glob,os,re,collections
names={os.path.basename(p)[:-4]:p.split('/')[-2].split('\\')[-1] for p in glob.glob("godot/assets/gen/*/*.glb")}
src=""
for f in glob.glob("godot/world/level/**/*.gd",recursive=True):
    if "/_" in f.replace("\\","/") or "tools" in f: continue
    src+=open(f,encoding="utf-8").read()
c={n:len(re.findall(r'"%s"'%n,src)) for n in names}
fam=collections.Counter(); unused=collections.defaultdict(list)
for n,k in c.items():
    fam[names[n]]+=k
    if k==0: unused[names[n]].append(n)
print("mentions by family",dict(fam))
print("unreferenced:",{k:len(v) for k,v in unused.items()})
print(sorted(c.items(),key=lambda x:-x[1])[:25])
EOF
grep -n "containment_tank" godot/world/level/underground/dressing/ug_dressing.gd | cut -c1-160 | head
```

<details><summary>result: Bash</summary>

```
File "<stdin>", line 2
    names={os.path.basename(p)[:-4]:p.split('/')[-2].split('\')[-1] for p in glob.glob("godot/assets/gen/*/*.glb")}
                                                           ^
SyntaxError: unterminated string literal (detected at line 2); perhaps you escaped the end quote?
933:		var nm := "containment_tank_broken" if i == 3 else "containment_tank"
935:		if nm == "containment_tank_broken" and n != null:
```

</details>

**tool call:** Bash

```
cat > "~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/cnt.py" <<'EOF'
import glob,os,re,collections
names={}
for p in glob.glob("godot/assets/gen/*/*.glb"):
    p=p.replace(os.sep,"/"); names[p.split("/")[-1][:-4]]=p.split("/")[-2]
src=""
for f in glob.glob("godot/world/level/**/*.gd",recursive=True):
    f=f.replace(os.sep,"/")
    if "/_" in f or "/tools/" in f: continue
    src+=open(f,encoding="utf-8").read()
c={n:len(re.findall('"%s"'%n,src)) for n in names}
fam=collections.Counter(); unused=collections.defaultdict(list)
for n,k in c.items():
    fam[names[n]]+=k
    if k==0: unused[names[n]].append(n)
print("mentions by family",dict(fam))
print("unreferenced:",{k:len(v) for k,v in unused.items()})
print(sorted(c.items(),key=lambda x:-x[1])[:25])
EOF
python "~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/cnt.py"; sed -n 925,936p godot/world/level/underground/dressing/ug_dressing.gd | cut -c1-140
```

<details><summary>result: Bash</summary>

```
mentions by family {'body': 0, 'buildings': 98, 'ugprops': 161, 'mines': 0, 'props': 467, 'skeleton': 0}
unreferenced: {'body': 5, 'mines': 8, 'props': 6, 'skeleton': 1, 'ugprops': 1}
[('oil_drum', 45), ('cone', 19), ('debris', 18), ('sedan', 18), ('utility_pole', 16), ('ammo_crate', 15), ('sign_warning', 15), ('hazard_barrier', 13), ('suitcase', 13), ('pallet_stack', 11), ('barricade_road_closed', 10), ('cable_spool', 10), ('jersey_barrier', 10), ('street_lamp', 10), ('trash_bin', 10), ('crystal_mass', 10), ('crystal_mass_b', 10), ('ammo_crate_stack', 9), ('rubble_pile', 9), ('wagon_wrecked', 9), ('car_hatchback', 8), ('pickup_rusty', 8), ('road_flare', 8), ('sandbag_wall', 8), ('crystal_spire', 8)]
# =============================================================================== bio lab
static func _biolab(c: Ctx) -> void:
	var r := _rect("U_biolab")
	var y := c.fy
	# containment tanks along the south wall (one shattered, its fluid on the floor)
	var i := 0
	var x := r.position.x + 3.5
	while x < r.position.x + 30.0:
		var nm := "containment_tank_broken" if i == 3 else "containment_tank"
		var n := _place_wall(c, nm, Vector2(x, r.end.y), Vector2(0, -1), "Biolab")
		if nm == "containment_tank_broken" and n != null:
			_decal(c, "puddle", Vector2(x, r.end.y - 3.0), Vector2(4.0, 3.0), 0.3, {"mix": 1.0, "tint": Color(0.55, 1.0, 0.75)})
```

</details>

**tool call:** Bash

```
grep -n "^NUM\|^DEFAULT" harness/gates/*.py; sed -n 1,9p harness/gates/views.py; sed -n 1,25p assetgen/matlib/import_hook.py | cut -c1-160; grep -n "def gate_screenshot" -A6 harness/run.py | head; grep -n "masks\|wear" godot/core/matlib/matlib_import.gd | head -5
```

<details><summary>result: Bash</summary>

```
harness/gates/_example.py:2:NUM = "99"
harness/gates/_example.py:4:DEFAULT = False  # True: runs in a plain `python harness/run.py`; False: only with --only example
harness/gates/bench.py:15:NUM = "13"
harness/gates/bench.py:17:DEFAULT = False
harness/gates/body.py:22:NUM = "12"
harness/gates/body.py:24:DEFAULT = True
harness/gates/coverage.py:29:NUM = "11"
harness/gates/coverage.py:31:DEFAULT = False
harness/gates/shape.py:14:NUM = "9"
harness/gates/shape.py:16:DEFAULT = True
harness/gates/views.py:19:NUM = "10"
harness/gates/views.py:21:DEFAULT = False
"""Gate 10 `views` (contract C16): every generated GLB has a fresh review sheet and a judged score.

FAIL no_sheet  a GLB under godot/assets/gen/** (matlib/ skipped) has no assetgen/out/views/<family>/<asset>.png
FAIL stale     the sheet is older than its GLB (run `python assetgen/render/views.py --all`)
FAIL no_score  no entry in assetgen/review/scores.json (judge it: assetgen/review/RUBRIC.md)
WARN rejudge   the GLB changed after it was judged (score entry's glb_mtime older than the GLB)
Totals are recomputed with the live caps (assetgen/review/caps.py), so a new shape / budget / C12 failure lowers a
total without re-judging. Summary lists the lowest totals. DEFAULT False: only `--only views` (renders are slow).
"""
"""Point every generated GLB's import settings at the C12 import hook (res://core/matlib/matlib_import.gd).

Usage (repo root): python -m assetgen.matlib.import_hook [--check | --reimport]
Run after a new GLB's 
... [1237 more characters cut]
```

</details>

**tool call:** Bash

```
sed -n 1,30p assetgen/src/buildings/registry.py | cut -c1-150; for f in assetgen/src/buildings/{buildings,buildings_q,buildings_cr,bb_houses}.py; do echo "$f $(grep -cE '^@(registry\.)?(building|register|reg)' $f)"; done; grep -n "^@" assetgen/src/buildings/buildings_q.py | head -3; grep -n "def \|BUILDERS" assetgen/src/mines/ugbuild.py | head -20; sed -n 330,345p assetgen/src/mines/mlib.py
```

<details><summary>result: Bash</summary>

```
"""Building registry (kit, buildings lane): one table of every building GLB, collected from the building modules.

A building module (buildings_q.py, buildings_v2.py, bldgb's modules...) exports

    SPECS = {"<glb name>": dict(
        fn=builder,                 # () -> (MB, hulls [(name, pts)], anchors [(name, pos[, quat])], material overrides)
        footprint=(w, d),           # contract footprint, metres (Blender x, y); gate: +-35 %
        front=(x, y),               # Blender (x, y) of the front reference (door); front faces -Y (= Godot +Z)
        front_regions=("bldg_door",),   # atlas region prefixes that mark the front (gate: a face facing -Y near
                                        # `front` shows one of them) ...
        front_mats=(),              # ... or named (emissive) materials doing the same
        door_z=0.0,                 # floor height of the front marker
        required=set(),             # named (emissive / kept) materials the GLB must keep, e.g. {"window_lit"}
        roles={},                   # C12a recolour roles -> material on the GLB, e.g. {"brick": "surf_brick"}
        keep=(),                    # extra legacy material names bl.convert() must keep (count as plain surfaces)
        party_wall=None,            # exact +-x half width (tiling storefronts), no openings on the side walls
        ramp=None,                  # walkable ramp hull name (slope <= 40 deg)
        origin_tol=1.5,             # AABB centre vs origin tolerance (m
... [1948 more characters cut]
```

</details>

**tool call:** Bash

```
grep -c "fn=" assetgen/src/buildings/{buildings,buildings_q,buildings_cr,bb_houses,bb_parts}.py; grep -rn "BUILDINGS\s*=" assetgen/src/buildings/*.py | head -3; grep -n "masks\|png" godot/core/matlib/matlib_import.gd | head -5; ls godot/assets/gen/props | grep masks
```

<details><summary>result: Bash</summary>

```
assetgen/src/buildings/buildings.py:0
assetgen/src/buildings/buildings_q.py:14
assetgen/src/buildings/buildings_cr.py:8
assetgen/src/buildings/bb_houses.py:1
assetgen/src/buildings/bb_parts.py:0
assetgen/src/buildings/buildings_q.py:964:NEW_BUILDINGS = {n: s["fn"] for n, s in SPECS.items()}
ammo_crate_masks.json
ammo_crate_masks.png
ammo_crate_masks.png.import
ammo_crate_stack_masks.json
ammo_crate_stack_masks.png
ammo_crate_stack_masks.png.import
hydrant_masks.json
hydrant_masks.png
hydrant_masks.png.import
```

</details>

**tool call:** Bash

```
grep -rln "_masks" godot/core godot/world 2>/dev/null | head; grep -rn "_masks" godot/core/matlib/*.gd | head -4 | cut -c1-180
```

<details><summary>result: Bash</summary>

```
godot/core/matlib/kit.gdshaderinc
godot/core/matlib/matlib.gd
godot/core/matlib/wear.gdshaderinc
godot/core/matlib/matlib.gd:21:##                                          bl.convert(masks=...) (<glb>_masks.png / .json next to it); remap_scene uses it
godot/core/matlib/matlib.gd:78:		gi.set_instance_shader_parameter("inst_masks", Vector4(float(params.get("chip", 1.0)),
godot/core/matlib/matlib.gd:222:## 1. library-named materials -> the one shared .tres (C22: the asset's masked twin when `src` has <name>_masks.png)
godot/core/matlib/matlib.gd:227:	var masks := src != "" and FileAccess.file_exists(src.get_basename() + "_masks.png")
```

</details>

## Agent

Enough gathered. Writing the output file.

**tool call:** Write `game2\swarm\reference\m-judge\code_assets.md`

```
{
 "file_path": "game2\\swarm\\reference\\m-judge\\code_assets.md",
 "content": "# M-judge reference: asset pipeline + gates (code lane, 2026-12-18)\n\nTools: Blender `\"/c/Program Files/Blender Foundation/Blender 5.1/blender.exe\"`, Godot\n`~/Downloads/Godot_v4.6.3-stable_win64.exe/Godot_v4.6.3-stable_win64_console.exe`. Every script is\n`-b --factory-startup --python <script> -- <args>`.\n\n## 1. GLB families\n| family | GLBs | script | Blender entry | notes |\n|---|---|---|---|---|\n| props | 86 | `bash assetgen/build_props.sh [--only a,b] [--no-render] [--no-godot] [--no-matlib]` | `assetgen/src/props/build.py -- [--only] [--out DIR]` | matlib build -> build -> `specs.py` -> `check_props.py` (Blender gate) -> `render_props.py --eevee` -> import (5 retries) -> hook if `--check` fails -> import -> `godot_check.gd` |\n| buildings | 32 | `bash assetgen/build_buildings.sh [--module buildings_q \\| name...] [--no-render]` | `assetgen/src/buildings/build.py` + `gate.py` | then import/hook/import, `godot_check.gd`, `walk_check.gd`, Godot render to `_shots/v2` |\n| ugprops | 62 | `bash assetgen/build_ugprops.sh [--only] [--no-godot] [--render]` 
... [9566 more characters cut]
```

<details><summary>result: Write `game2\swarm\reference\m-judge\code_assets.md`</summary>

```
File created successfully at: game2\swarm\reference\m-judge\code_assets.md (file state is current in your context — no need to Read it back)
```

</details>

## Agent

I wrote the asset pipeline map to `game2\swarm\reference\m-judge\code_assets.md`. Default gates fail (2 of 10, 81 s): 2 `scenes` and 3b `budget`, one cause: underground dressing is 147,850 tris against an 80,000 limit. Biolab containment tanks (~11k tris each) are the likely main driver.

- **Other gates:** 1, 4 (375/375), 7, 8 (193 GLBs on library), 9 and 12 PASS; 3 and 6 WARN; 5 skipped (needs `--screenshot`, only gate reading draw calls).
- **Hydrant:** builder `street.py` `build_hydrant`, budget 6400 tris, currently 6392. Rebuild with `bash assetgen/build_props.sh --only hydrant --no-render`. Blender takes 39 s, 34 s of it the mask bake.
- **Masks:** 4 of 194 assets pass `masks=`. Rollout needs an infra lane first, then 8–9 file-owned lanes. Per-asset masked materials may raise draw calls.
