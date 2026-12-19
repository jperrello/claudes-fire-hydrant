# hydrant-final lane journal

- STARTED 2026-12-18: J1 regression (detail_share), paint_vehicle roughness FAIL, critic round-2 defects on ours.
- LIVE: `conform._w_ref` (refs path of the shared detail-normal weight) now caps the detail relative to the scan's own
  (equalised) band energy: in every band c <= the scan's Nyquist, w^2 detail <= DETAIL_SHARE_REF (0.22) of the band,
  except that a band the scan lacks (under the refs' P10) may be lifted to P10 x DETAIL_EDGE_P10_MARGIN (1.4) (needed by
  brick / tiles / siding, whose 512-853 px/m maps don't resolve band 256). NORMAL_EQ can no longer hand a lowered band
  to the 0.6 m layer. Paint detail_normal_k 0.61 -> 0.066 (paint_clean, ns refit 1.0 -> 1.55), paint 0.57 -> 0.12,
  rust_metal -> 0.063.
- registry `paint_vehicle` rough_mul 1.25 -> 0.85 (histogram fit vs painted_metal refs; median 0.33 -> 0.22, car gloss).
- specs_props hydrant masks: chip_exposure .8 -> .3, chip_patch .8 -> .1, edge_width_m .025 -> .015, grime .6 -> .75,
  mud .55, rust .45; hardware (paint_vehicle) chip .2, exposure 0, rust .2 (no whole-nut rust noise).
- street.py hydrant: face-area weighted normals (keep sharp > 40 deg) on the whole casting, nuts shaded smooth (chamfers
  carry the turn), body SEG 36 -> 40, hose caps 20 -> 24 segs, chain links 8 -> 6 ring segs. 6388 / 6400 tris.
- Library J1 (`python -m assetgen.matlib.j1 --tag hydrant_final`): 57/57 non-FAIL (53 WARN, 3 INFO, 1 NO_REF skin).
  `godot/labs/material_lab/results/2026-12-18-judge/j1_hydrant_final.*`.
- DONE 2026-12-18. `measure hydrant` before -> after:
  overall FAIL {PASS 200, WARN 26, INFO 28, FAIL 2} -> WARN {PASS 208, WARN 17, INFO 28, FAIL 0};
  normal.detail_share paint_clean / gloss 0.96 -> 0.221, paint_vehicle 0.86 -> 0.221, rust_metal 0.93 -> 0.223;
  paint_vehicle roughness.hist_w1 0.0588 FAIL -> 0.0139 PASS, swd.roughness 0.077 WARN -> 0.020 PASS;
  normal.band_shape_128 WARN gone; wear.edge_width_mm 11.7 WARN -> 8.4 PASS.
  New WARN: paint_clean normal.band_512 7.15e-4 vs ref P10 7.25e-4 (marginal). Swatch
  `assetgen/out/judge/swatch/paint_clean/head.png` (no stucco), six-view `assetgen/out/views/props/hydrant.png`.
  build_props --only hydrant, matlib build, godot --import, `python harness/run.py`: PASS (WARN ground 5, carve 1:
  pre-existing). No bench rounds / critics run (orchestrator).
