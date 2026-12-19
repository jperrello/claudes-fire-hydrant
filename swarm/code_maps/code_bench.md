# C23 code survey: the C21 bench and what the new judge can reuse

Code-analysis lane, 2026-12-18. `file:line`, repo-relative.

## 1. Blender headless
- Exe: `$BLENDER` or `C:\Program Files\Blender Foundation\Blender 5.1\blender.exe` (bench/render.py:436, render/views.py:30). Installed: **5.1.2**. Startup 2 s.
- Bench call (render.py:468): `[blender, "-b", "--factory-startup", "--python-exit-code", "1", "--python", <abs render.py>, "--", "--job", <job.json>]`, cwd=ROOT, stdout+stderr to `%TEMP%/bench_<asset>_*/blender.log`.
- One file, two roles: `import bpy` ok → `_blender_main` else `_driver` (525-540).
- views.py:145: parallel `blender -b --factory-startup --python render_views.py -- --list jobs.txt --res 384`.
- Blender Python: numpy, no PIL. System Python 3.13: numpy, PIL, **scipy**; no cv2 / skimage / anthropic SDK.

## 2. How render.py builds the scene (`_blender_main`, render.py:49-388)
- Engine `BLENDER_EEVEE`, `taa_render_samples`=64 (`--samples`), res 1024² (`--res`) (62-69). `use_raytracing` / shadow ray 2 / step 6 set via `hasattr` (65-68).
- View: AgX, look None, exposure 0, gamma 1 (80-83). Stamps off (73-79). 8-bit PNG (72).
- World grey 0.42 (84-89). SUN key: energy 3, angle 3°, `shadow_maximum_resolution` 0.0001, filter 1.5, pool 1024, direction (-0.85,-0.55,0.35) = 19° raking from front-left (90-100). Ground: 800 m plane, grey 0.2, rough 0.95 (101-109). Emission-pass bloom `rv.emission_glow` (110). Mannequin, never casts shadows (111-115). Camera clip 0.02-3000 (116-120).
- Loading: ours = `rv.import_glb` + `rv.prepare_materials(meshes, path)` → library preview + C22 wear (145-149). Reference = plain `bpy.ops.import_scene.gltf`, own glTF PBR, objects filtered by `keep` regex, `use_raytrace_refraction`=True (151-160).
- `place` (167-181) grounds + centres; `park` ±5000 m X (183-185).
- Framings (per set, per side; 352-375):
  - `whole`: `fit_whole` (192-221), 3/4 az 35 el 24, 50 mm, 90 % fill.
  - `detail`: crop = 0.5 m, or 0.8 × the smaller object's max extent if < 0.625 m (348-351). Centre = refs.json `focus` (362-365) else **`pick_detail` (238-292)**: luminance gradient of `whole.png`, 128×128 object mask from 16 384 ray casts, gradient clipped at the object's 75th percentile, mask eroded 1 cell, box-sum window of crop width, best window with coverage ≥ 0.9/0.75/0.5/0. `shoot_detail` (294-309): camera half-way between 3/4 and surface normal, falls back to normal, then d34, if occluded.
  - `far`: 20 m horizontal, eye 1.7 m, vertical FOV 62°, figure 0.6 m to the side (311-328). A 0.8 m hydrant is ~35 px tall.
- Driver (407-522): next free round (442-447), `--round N` rmtree (448), unseeded random tokens / A-B sides (457, 480-491), PIL re-save strips metadata (488), writes `blind/set_<tok>/pairs.json`, `key.json`, `meta.json` (glb_sha1[:12], res, samples, setup; 497-514). No GLB copy.
- `_load_render_views` (391-403) exec's render_views.py source with the trailing `main()` stripped (render_views.py:1150 has no `__main__` guard).

## 3. Review renderer vs bench: shared code
render_views.py (Blender only) exports what bench uses: `import_glb` (904), `prepare_materials` (918), `gather_points` (945), `emission_glow` (844), `mannequin` (873); internally `library_material` (707) → `build_material` (239) with cache `_CACHE` keyed by material name (+ mask png) (743).
- Preview = Godot shader port: kit atlas (255-322), surf scans (366-435), glass (329-361, BLENDED), fluid (437-508), **C22 `_wear` (566-704)**: `<glb>_masks.png/.json` (`wear_info` 519) on UV2 `UVMasks` (927-928), height in vertex-colour alpha (581); grime, rust, chips, dust, mud, mask AO. Masked `uv` surfaces go triplanar (740).
- Deviations: metallic × 0.6 (427), fixed `DETAIL_K` (236), no hex tiling.
- Review `studio()` (772-838) is NOT shared (16 samples, Standard view, sun + fill, checker, ortho).

## 4. score.py and data formats
- `validate` (score.py:28-46): every pair, six criteria 0-10, ≥ 3 defects/side. `score_set` (49-69): un-blinds with key, pass = ours-or-cant_tell in ≥ 2 framings AND every criterion mean ≥ ref − 1. `score_round` (72-117): merges `verdict_<tok>[__c<k>].json` (k critics per set, all must pass), writes `verdict.json`, appends/replaces `history.json` entry `{round, score (10 or min(mean, 9.9)), passed, ours_mean, glb_sha1, rendered, sets}`. **No bench-version check** anywhere.
- `key.json`: `{asset, round, sets: {tok: {ref_id, pairs: {pid: {framing, ours: A|B, ref}}}}}`. `pairs.json`: `{set, pairs: [{pair, framing, A, B}]}`. Verdict: CRITIC.md:80-95 (pick, confidence, tell, per-side scores + defects).
- refs.json: `glb`, `focus`, `refs[] {id, keep, yaw_deg, real_size_m, focus}`. fetch_refs.py: Poly Haven API → `assetgen/reference/<asset>/raw/<id>/` (git-ignored, currently deleted).
- Gate 13 (gates/bench.py): last history entry; PASS at 10/10 + same GLB sha, else WARN.

## 5. Reuse vs rewrite for C23
| piece | verdict |
|---|---|
| Driver/Blender split, job JSON, subprocess call | reuse as is |
| Studio setup 62-120, `place`, `park`, `fit_whole`, `cam_ray`, `ray`, `shoot_detail`, `shoot_far` | reuse; lift into a module shared by bench, ladder and crops |
| `load_ours` / `load_ref` | reuse; ladder adds a node-editing loader |
| (a) per-material measurements | new. Our library maps are ambientCG scans downsampled to 1K (`assetgen/matlib/cc0.py:58-61`, `HIRES` 2560 only for siding_hd / paint_clean_hd); originals cached in `assetgen/matlib/_cache/*.zip` (59 zips). px/m = 1024 / `tile_m` (matlib.json `surfaces`, e.g. paint 2.0 m → 512 px/m). Measure albedo/roughness/normal stats in plain Python + numpy/PIL, no Blender |
| (b) degradation ladder | new Blender code: Normal Map `Strength`; image downscale (`image.scale`, or pre-downsampled files); roughness lerp toward its mean (Map Range / Mix); bevel = Bevel **modifier** + weighted normal (the Bevel shader node is Cycles-only) |
| (c) pairwise judge + Bradley-Terry | rewrite score.py; keep its validate / history-append pattern and OUT layout. BT via scipy `optimize` or a 20-line MM loop. Judges are spawned agents (CRITIC.md Part 1); no SDK installed |
| (d) human 2AFC page | new (HTML page reading the pair manifest) |
| (e) crop grids | replace `pick_detail` with a tiler: reuse its 128² ray mask (253-256) and window coverage (273-276) to emit every window with coverage ≥ ~0.5, from several azimuths; each tile rendered via `shoot_detail` |
| (f) GLB copy + bench hash | new in driver: copy GLB + `_masks.png/.json` into the round; hash render.py, render_views.py, matlib.json, `matlib/tex/*`, refs.json, ref files, Blender version, res/samples |
| gate 13 | supersede with gate 14 `judge` |

## 6. Timing
swarm/journal/bench.md:11: **~10-20 s per asset** (per set: 6 renders + 16 k ray casts, 64 samples, 1024²). Crop grids × ladder rungs multiply this to minutes: one Blender process per job, not per image.

## 7. Adding gate `harness/gates/judge.py` (C14)
Loader: harness/run.py:838-856 imports every `gates/*.py` not starting with `_`; an import error becomes a FAIL gate. Runs when `(DEFAULT and not --only) or NAME in --only` (918-920). `--selftest` calls `selftest(h)` → `(met, total)` (823-830; `--selftest --only judge` runs just it). `h` is run.py: `h.Gate`, `h.ROOT`, `h.OUT`, `h.run_godot`, `h.GODOT`. Statuses PASS/WARN/FAIL/SKIP. Numbers 9-13 taken. Plugins aren't packages: load helpers via `spec_from_file_location` (views.py:119-123).

```python
"""Gate 14 `judge` (contract C23): latest pairwise/BT judge result per pilot asset."""
from __future__ import annotations
import importlib.util, json
from pathlib import Path

NUM = "14"
NAME = "judge"
DEFAULT = False  # renders + judging are slow: only `--only judge`


def _load(h, rel, name):
    spec = importlib.util.spec_from_file_location(name, Path(h.ROOT) / rel)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def check(root: Path, out: Path, bench_hash: str) -> list[tuple[str, str, str]]:
    res = []
    for hp in sorted(out.glob("*/history.json")):
        e = json.loads(hp.read_text(encoding="utf-8"))[-1]
        if e.get("bench_version") != bench_hash:
            res.append(("WARN", hp.parent.name, "judged on an older bench version"))
        else:
            res.append(("PASS" if e["passed"] else "WARN", hp.parent.name, f"BT {e['score']}"))
    return res


def run(h):
    g = h.Gate(NUM, NAME)
    root = Path(h.ROOT); out = root / "assetgen" / "out" / "judge"
    if not out.exists():
        return g.set("SKIP", "no judge rounds yet")
    ver = _load(h, "assetgen/bench/version.py", "judge_version").bench_hash()
    res = check(root, out, ver)
    g.details += [f"{s} {a}: {m}" for s, a, m in res]
    return g.set("WARN" if any(s == "WARN" for s, _, _ in res) else "PASS",
                 "; ".join(f"{a} {m}" for _, a, m in res))

# + selftest(h) -> (met, total) on fixture histories, as gates/bench.py:70-95
```

## 8. Risks and gotchas
1. **`--round N` deletes the round folder** (render.py:448), verdicts included. C23 rounds must be append-only.
2. **Bench unversioned**: matlib, render_views.py, Blender can change under an equal `glb_sha1` (hydrant r1 first rendered without wear: hydrant.md:4-8).
3. **Eevee "raytracing" is screen-space**: `ray_tracing_method`=SCREEN by default (verified on 5.1.2); offscreen surfaces never reflect/refract. `use_gtao` no longer exists in 5.1, so the `hasattr` guard silently skips it (render.py:65-68); the guard hides any renamed attribute.
4. **Alpha glass**: ours BLENDED alpha (render_views.py:360), ref glTF transmission + refraction (render.py:157-158); chemistry_set glass rendered black. Exclude glass from (a).
5. **Tone mapping mismatch**: bench AgX, review sheets Standard (render_views.py:786), material labs Filmic, game AgX (godot/world/fx/atmosphere.gd:127). Deterministic measurements should read linear values (EXR / 16-bit), not 8-bit AgX PNGs.
6. Preview metal × 0.6, no sky reflections; refs keep full metalness.
7. **Material cache by name** (`_CACHE`, render_views.py:743, fake users): a ladder that edits textures in-process must clear `_CACHE` / use new names, or it renders stale materials. `bpy.data.images.load(check_existing=True)` also reuses edited images.
8. **Bevel node is Cycles-only**: the bevel rung needs a geometry modifier; on scanned high-poly refs (43 k tris hydrant) it is slow and can self-intersect.
9. Unseeded randomness (render.py:457, 481-484): rounds not reproducible; log a seed.
10. **Windows paths**: `str(glb).startswith(ROOT)` (render.py:498) breaks on drive-letter case; render_views.py opens JSON without `encoding=` (63, 524) → cp1252.
11. Reference downloads are gone: 4k re-fetch needs network.
12. Crops shrink for small objects (348-351): 0.21 m for crates.
13. `pick_detail` cherry-picks decals / edges: what C23(e) replaces.
14. Far framing: object ~35 px tall. Unknown `--only` names silently run nothing.
