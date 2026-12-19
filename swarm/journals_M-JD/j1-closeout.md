# j1-closeout lane journal (M-JD close-out)

- STARTED 2026-12-18: every library variant passes J1 (36/57 at library DONE).
- LIVE: metrics (`assetgen/judge/metrics/thresholds.py`, `checks.py`): (1) octave bands < 4 cycles per tile or above
  the resolvable limit (map Nyquist, or detail Nyquist when j1 adds the detail) -> INFO; refs vote only on bands they
  resolve themselves; (2) `normal.total` compared over the bands our map measures (refs summed over the same bands);
  (3) < 6 refs in a category (MIN_REFS_DIST) -> every distribution check INFO "too few refs (n)", absolute checks
  decide; (4) `refs/stats/<cat>.json["proxy"]` (glass = grime overlays) caps distribution FAILs at WARN.
  selftest 39/39. j1.py's own band rule removed (now in compare).
- LIVE: new reference categories (fetch_refs.py SEL / SURFACE_CAT / VARIANT_CAT, ref_stats METRICS_CLS): cliff_rock
  (rock, rock_strata, rock_ug), diamond_plate (metal_plate), wood_siding (siding, siding_hd), fabric_quilted (fabric,
  MatSynth explicit rows), mud_wet (mud), asphalt_wet (asphalt_wet: only 2 CC0 wet-asphalt families exist -> INFO).
- conform.py: ref ranges use the same band filter + MIN 6 refs; wet-aware roughness fit for wet categories; NORMAL_EQ
  (per-octave equaliser of the stored normal toward the refs' P10-P90, cc0.process / build_surfaces via shape_normal).
- metal_plate tile 1 -> 0.5 m (registry; real lug pitch, diamond_plate refs). rock / rock_strata slope knee (s0 1):
  fitted normal_strength 0.5 -> 1.0. Wet variants fitted to wet refs (mud rough_mul derived).
- Swatches before/after: `godot/labs/material_lab/results/2026-12-18-judge/closeout_swatches.png`.
- matlib build --force, import_hook --reimport (remap inputs changed), godot --import, `python harness/run.py`: PASS
  (0 failing; WARN 3 ground, 6 carve: pre-existing, outside this lane).
- DONE 2026-12-18. J1 per library variant: 36/57 -> **57/57 without a FAIL** (53 WARN, 3 INFO, 1 NO_REF = skin, no CC0
  skin scans exist). `results/2026-12-18-judge/j1_closeout.*` + README "Close-out". GLBs not rebuilt (tile / map
  changes are shader-side). Note for asset lanes: diamond plate now reads at real scale (~3 cm lugs).
