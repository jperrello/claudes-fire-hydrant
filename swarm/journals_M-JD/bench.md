# bench (M-JD)

- STARTED 2026-12-18: C23 renderer (crop grid, ladders, swatches, bench hash, append-only rounds).
- LIVE: renderer `python assetgen/bench/render.py <asset> --round N | --ref <gltf> --name <id> | --ladder | --swatch <surf|dir>`
  (layout in the render.py docstring; settings + `bench_hash()` in `assetgen/bench/version.py`; Blender side
  `assetgen/bench/bl_bench.py`). Rounds append-only (refuse existing, `--force-new` = next number), GLB copied to
  `glb/<sha1>.glb` (+ masks) and rendered FROM that copy. Crops: orthographic, fixed 0.25 m (< 1.5 m objects;
  `version.crop_width`), 512 px = 0.49 mm/px, grid stride 0.5 x width (overlapping, so no object straddles every
  cell), 6 views (front/back/left/right/top34/low34), kept if > 40 % coverage; `crops.json` per folder lists view, i,
  row, col, centre, m_per_px, cover. Every crop + whole has `_n.png` (world shading normal incl. normal maps, 0.5+0.5n,
  Raw) and `_mask.png`. Decisions: Eevee raytracing OFF (screen-space tracing differs per framing/asset), AgX for all
  RGB, key sun 65 deg off each camera axis from upper-left (same raking light on every side), refs get ours' preview
  rules (metal x 0.6, transmission -> alpha glass, imported lights removed). Self-check `python assetgen/bench/check.py`
  PASS: 209 PNGs, 155 bit-identical, worst mean diff 0.0001/255, bench_hash stable, existing round refused.
- Old C21 bench: `assetgen/bench/legacy_c21/` (CRITIC.md, score.py, render.py: paths patched, still runs). out/bench kept.
- LIVE (final bench_hash 083cc965...): stall watchdog (a Blender with a silent log for 600 s, `BENCH_STALL_S`, is killed)
  + finished ladder configs kept on failure (rerun = resume). Reason: on a GPU shared with about 15 other lanes' Blenders, 4 of my
  jobs hung mid-render for 45 min. Blender 5.1.2 also crashes in GPU teardown at exit (GLVaoCache::remove) after
  all files are written, so bl_bench calls os._exit(0) once its job is done.
- DONE 2026-12-18. Outputs (all at bench_hash 083cc965):
  - ours: `assetgen/out/judge/hydrant/round_1/` (68 crops, 0.25 m, 0.49 mm/px): 51 s
  - reference: `assetgen/out/judge/fire_hydrant/round_2/` (57 crops; Poly Haven 4k, `_aged$` objects): 23 s
  - J2 ladder: `assetgen/out/judge/ladder/fire_hydrant/` L0..L10 + knob_{albedo,normal,rough,edge}_* (29 rendered
    + 4 copies of L10): 286 s with 3 workers (13-26 s per config per worker)
  - swatches with ladders (25 configs each): `swatch/paint_clean/` 21 s, `swatch/PaintedMetal009/` (refs lane, tile
    1.94 m estimated) 25 s
  - `check.py` PASS at the final hash: 151/209 bit-identical, worst mean diff 0.0001/255 (max 6/255 on one pixel), 2 x 41 s
  - Earlier rounds (`hydrant/round_0`, `fire_hydrant/round_0..1`) and the folders moved aside with `@<hash>` are
    pre-freeze bench hashes: kept (never deleted), but don't pair them with the ladder.
  Notes for pairwise: pair images only when `bench.json` / `ladder.json` bench_hash values are equal. Crops are not
  aligned between different objects (each grid comes from its own bounding box). Match by view + physical size, and use
  `crops.json` (row, col, centre_m, cover). The ladder's rungs share one grid. The wear knob only applies to our masked GLBs. At wear 0
  the masks are flattened to their mean, so chips disappear (smoothstep thresholds).
- LIVE: ladder v2 (bench_hash 603724a2; settings.ladder_version 2). Reason: J3 round VOID because v1's L0 (albedo /16,
  normal 0, flat rough, edge 0) looked like L10 when seen whole or far. v2 adds:
  - an albedo `detail` knob: every albedo image lerped toward its 1/64 low-pass, so 0 = the local mean colour.
  - albedo divisors 64, 32, 16, 8, 5.657, 4, 2.828, 2, 1.414, 1.189, 1.
  - rung L<k> = every knob at t_k = settings.rung_t: albedo divisor 64^(1-t), detail/normal/rough/edge/wear = t.
    L0 = placeholder.
  - t_k fitted (`python assetgen/bench/ladder_spacing.py <ladder> --noise <L10 re-render> --fit`) so DISTS(L_k, L10)
    falls evenly. Starting from linear t, L0-L2 were nearly equal (0.242/0.239/0.231). One fit converged (re-fit
    moves t by < 0.005).
  DISTS spacing table (VGG16 DISTS, median of whole + 24 crops, ladder/fire_hydrant, spacing.json):
    rung  t      D(Lk,L10)  D(Lk,Lk+1)  D(Lk,Lk+2)
    L0   0.000  0.2420     0.0490      0.0707
    L1   0.299  0.2183     0.0206      0.0569
    L2   0.375  0.1938     0.0285      0.0689
    L3   0.454  0.1711     0.0313      0.0648
    L4   0.530  0.1456     0.0253      0.0517
    L5   0.599  0.1200     0.0195      0.0449
    L6   0.660  0.0966     0.0164      0.0395
    L7   0.723  0.0720     0.0144      0.0369
    L8   0.788  0.0467     0.0141      0.0467
    L9   0.872  0.0235     0.0235      -
  - Re-render noise D(L10, L10') = 0.00000 (deterministic renders). Min two-apart = 0.037.
  - Metrics validator (`python -m assetgen.judge.metrics.validate ladder/fire_hydrant`): dists.rgb, dists_texture.rgb,
    swd.rgb and texstats.rgb are monotone (rho -1.00) on albedo, detail, normal, rough, edge and combined. 44/58 gates
    are VALID. Erratic: a few lum.band_* metrics (metrics lane).
  Same bench_hash outputs:
  - `ladder/fire_hydrant/`: 37 configs + 5 copies, 278 s with 3 workers.
  - `hydrant/round_2` (ours, NEW round): 45 s.
  - `fire_hydrant/round_3`: 21 s.
  - swatches `paint_clean`, `PaintedMetal009`: 33 configs each, 25 s and 29 s.
  - `check.py` PASS (152/209 bit-identical, worst mean diff 0.0001/255).
  The old v1 ladder was moved to `ladder/fire_hydrant@083cc965_*` (kept). The crop grid is unchanged (0.25 m, same views and stride).
