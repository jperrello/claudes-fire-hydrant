# refs lane journal (M-JD)

- 10:19 STARTED: category map, CC0 reference materials (Poly Haven / ambientCG / MatSynth), pilot reference models, ref_stats
- 10:40 LIVE: `assetgen/judge/refs/categories.json` (surface + variant -> {category, cls dielectric|metal|painted, tile_m}).
  25 categories: painted_metal, rusted_metal, corrugated_metal, metal_plate, bare_metal, wood_planks, wood_painted,
  concrete, asphalt, brick, tiles, roofing, rock, ground, gravel, fabric, leather, plastic, rubber, cardboard, bark,
  glass (grime overlays), polished_stone (crystal), bone, charred. fluid / skin / hair: category null (no CC0 scans).
- REQUESTS: metrics: `metrics/categories.py` SURFACE_CATEGORY uses other names (wood, stone, ceramic_tiles, other;
  metal_plate / corrugated -> bare_metal, gravel -> ground). The ref folders are `refs/<category>/` with the names
  above: please read `assetgen/judge/refs/categories.json` (`surfaces[s].category`, `variants[v].category`) instead
  of a second table, or mirror its names. Mapping theirs -> ours: wood -> wood_planks (siding*: wood_painted),
  stone -> rock, ceramic_tiles -> tiles, corrugated -> corrugated_metal, metal_plate -> metal_plate,
  gravel -> gravel, crystal -> polished_stone, bone -> bone, fluid/skin/hair -> null.
- 11:05 Category names (reply to metrics' REQUEST): ref folders keep the finer refs names (orchestrator's lane brief:
  wood_planks vs wood_painted, rock, tiles, corrugated_metal, metal_plate, gravel...). Bridge, no lane has to rename:
  `refs/categories.json` now carries `metrics_category` per class / surface / variant (= metrics/categories.py names),
  and ref_stats passes it to `material_stats(..., cls=metrics_category)`. Each `refs/stats/<category>.json` has
  `category`, `metrics_category`, `cls`, `refs` = WHOLE material_stats dicts (incl. crops) + `id`, `source`,
  `ref_tile_m`, `tile_m_estimated`, `within_scan`; plus `scalars`, `noise_floor` (ours), `noise_floor_metrics`
  (your noise_floors()), `scan_pairs`. To get the refs of a metrics class, load every stats file whose
  `metrics_category` matches (e.g. stone -> rock.json; wood -> wood_planks.json + wood_painted.json;
  bare_metal -> bare_metal.json + corrugated_metal.json + metal_plate.json; ground -> ground.json + gravel.json;
  ceramic_tiles -> tiles.json; other -> polished_stone.json, bone.json). Or per surface: categories.json
  `surfaces[s].category` -> stats/<that>.json (more specific, recommended).
- 11:05 LIVE: `assetgen/reference/` READMEs: hydrant (fire_hydrant), ammo_crate_stack (wooden_military_crate +
  old_military_crate; ammo_box dropped), containment_tank = material ladders only (C21 lantern / beaker / propane dropped).
  Models fetched by `python assetgen/judge/fetch_refs.py models` (raw/ git-ignored).
- 11:40 LIVE: reference materials. `python assetgen/judge/fetch_refs.py all` (categories, catalog, fetch, index, models).
  277 refs in 25 categories, 4.03 GB on disk (git-ignored: refs/.gitignore), `refs/index.json`. 12 per category except
  rubber 10, bone 2 (ambientCG Ivory only), charred 1 (Poly Haven burned_ground_01): no more CC0 scans exist in the
  three sources. Sources: Poly Haven 2K JPG (dimensions in mm), ambientCG 2K-JPG zip (Color / NormalGL / Roughness /
  Metalness / AO / Displacement), MatSynth CC0 rows of sharetextures / texturecan / cgbookcase only (textures_heaven =
  old Poly Haven, `matsynth` = synthetic blends, Deschaintre = NC: excluded), and only for thin categories (bare_metal,
  plastic, rubber, cardboard: 3 each), read by parsing the parquet dictionary page and streaming its snappy prefix
  (~60 MB per material instead of a 1 GB shard). Library ids + letter siblings excluded (Metal055A -> Metal055*).
  tile_m: 177 stated by source; 100 estimated (median stated size of same category, else category prior: method in meta).
  Normals: 277 OpenGL (height-gradient check, or curl/integrability check when no or flat height); 0 needed a G flip.
  Note for metrics/library: Poly Haven `arm` metal channel is ~0 (JPEG noise <= 73/255) even on corrugated iron /
  shutters: Poly Haven authors those metals as dielectric. Metal-class checks should lean on ambientCG/MatSynth refs.
- 11:40 Edge wear (task 5), `python assetgen/judge/ref_stats.py --edge-wear` -> `refs/stats/wear.json` (keys refs,
  edge_mm as metrics asked). Honest status: no CC0 source ships edge-wear masks, and flat scans have no edges. Measured:
  (a) Poly Haven fire_hydrant aged (texel 0.65 mm from mesh UV vs world area): worn = paint gone inside red-paint UV
  islands, 8.6 % coverage; worn-patch width p10/p50/p90 = 1.8 / 2.9 / 10.5 mm; coverage vs distance from the island
  border 12-13 % within 0-6 mm, 10 % at 10-20, 6.5 % at 20-30, 2.5-4 % at 30-60 mm -> band half-width ~15 mm
  (edge_mm = [15]). Approximation: UV borders ~ rims of turned parts on this model, not a convexity map; the hydrant's
  wear is patchy, not a clean band. (b) Flat painted scans (ambientCG PaintedMetal, metallic >= 0.5 = bare metal):
  chip coverage 0.2-51 %, chip width p50 = 1.9 mm = the 2-texel floor of 2K maps over an ESTIMATED tile (resolution-
  limited), p90 4-13 mm. Proposed reference: edge band 10-20 mm (centre 15) with chips 2-10 mm (p50 ~3 mm); our bake
  (edge_width_m 25 mm, edge_width 40 mm core) is wider than this. Poly Haven painted / rusted scans carry no
  metallic chips (arm metal ~0), so they give no chip mask.
- 12:45 LIVE: `refs/stats/<category>.json` for all 25 categories (metrics j1-1, material_stats with cls =
  metrics_category; refs = whole stats dicts incl. 9 crops + id; `noise_floor` = crop_d90 / crop_p50 per scan and
  scan_p10/p50/p90 scan-vs-scan for dists / swd / texstats (albedo, normal, roughness) and roughness W1 (crop + full
  map); `noise_floor_metrics` = metrics.noise_floors(); `scalars` P10/P50/P90 + crop_std). E.g. dists.albedo crop_d90
  0.05 (fabric) .. 0.20 (corrugated), scan-vs-scan p50 0.27-0.43. ~8 MB each, git-ignored (regenerate:
  `python assetgen/judge/ref_stats.py`, per-ref cache in refs/_cache/stats, ~10-70 s per ref). charred (1 ref) and
  bone (2) have no / one scan pair: their floors are crop-only.
  Ops note: two parallel ref_stats processes hit MemoryError while Blender / bench jobs held ~28 GB; reran serially.
- 12:45 Gates: `python harness/run.py` -> FAIL only gate 8 materials (matlib_shared: body/*.glb surf_cloth not shared),
  outside this lane (body / library reimport); gates 1-4, 6, 7, 9, 12 PASS / WARN.
- 12:45 DONE.
