# MatSynth: what the game2 judge should take from it

Source: Vecchio & Deschaintre, CVPR 2024 (arXiv:2401.06056v3). Full note: `site/docs/matsynth.md`. "Measured" = from the HF parquet metadata, indexed 2026-12-18 by range reads (~30 MB, no images).

## What it is
- The paper describes 4,069 tileable 4K PBR materials (p. 2). Each has basecolor, diffuse, normal (OpenGL), 16-bit height, roughness, metallic and specular, plus opacity where it is useful (p. 3).
- The HF release `gvecchio/MatSynth` holds 5,789 rows (train 5,700, test 89), about 440 GB:
  - 2,129 rows are Deschaintre materials under CC BY-NC-ND 2.0. **Exclude them** (`metadata.source == "deschaintre_2020"`).
  - That leaves 3,660 CC0/CC-BY materials (measured).

## Fetching a per-category subset
**Layout:**
- Files are `data/train-{00000..00430}-of-00431.parquet` and `data/test-{00000..00007}-of-00008.parquet`, 0.46–1.64 GB each.
- Each file holds ~13–14 materials in **one row group**. Shards are **not** sorted by category.

**Columns:**
- `name` (str) and `category` (ClassLabel 0–12): ceramic, concrete, fabric, ground, leather, marble, metal, misc, plaster, plastic, stone, terracotta, wood.
- `metadata` struct with fields `license`, `source`, `link`, `method`, `stationary`, `tags`, `physical_size`, `height_factor`, `height_mean`, `maps`.
- PNG image columns: basecolor, normal, roughness, metallic, height, displacement, diffuse, specular, opacity, blend_mask.

Average compressed MB per material (measured): basecolor 16.3, normal 17.7, height 13.6, roughness 5.2, displacement 4.7, metallic 0.2.

**Steps (plain Python: `requests` + `pyarrow`; `huggingface_hub` is not needed):**
1. List the shards: `GET https://huggingface.co/api/datasets/gvecchio/MatSynth/tree/main/data?recursive=true`, which returns path and size for each.
2. For each shard URL `https://huggingface.co/datasets/gvecchio/MatSynth/resolve/main/<path>`:
   - Open it with `pq.ParquetFile` over a seekable HTTP Range file object, then read `columns=["name","category","metadata"]`. Those chunks are a few kB at the start of the row group.
   - Result: an index of name, category, source, license, link, physical_size, shard.
   - Rate limit: 3,000 anonymous `resolve` calls per 5 min (measured header). Use ≤2 workers with a 429 backoff, or send a token.
3. Pick reference names per surface (table below). Then fetch only the needed column chunks of those shards: `pf.read(columns=["name","basecolor","normal","roughness","metallic","height"])`, filtered to the wanted rows.
   - Column chunks cover the whole shard, so ~14 materials' worth (~0.8 GB for 5 maps) comes down. Cache under the git-ignored `assetgen/matlib/_cache/matsynth/`.
4. **Cheaper alternative for `acg_*` and `th_*` rows:** download the same material straight from the source, which is what `cc0.py` already does.
   - ambientCG: `https://ambientcg.com/get?file=<AssetId>_1K-JPG.zip`, with the id taken from `metadata.link` (`view?id=<AssetId>`). PolyHaven: `api.polyhaven.com/files/<slug>`.
   - That is a few MB per material. MatSynth then supplies only the curated labels and QC (pp. 3–4).
5. `datasets.load_dataset(..., streaming=True).filter(...)` also works, but it streams every shard ("Streaming can be slow", card).

## Physical scale (critical)
- **Mostly unknown.** The paper gives physical size, as "the length of the edge in centimeters", for only 358 of 4,069 materials (p. 3).
- **Measured in the HF release:**
  - `physical_size` is set on **300** rows, all from ambientCG. Values range 25–1,300 cm, median 140.
  - It equals the ambientCG API `dimensionX`, from `https://ambientcg.com/api/v2/full_json?id=<Id>&include=dimensionsData` (cm; 0 = unknown).
  - PolyHaven rows (`source=textures_heaven`, 285) lack it, but `https://api.polyhaven.com/info/<slug>` → `dimensions` [w, h] in **mm** covers all 285.
  - Together **587 of 3,660** are scaled. Per category (total/scaled): stone 424/145, wood 560/129, terracotta 272/91, concrete 253/69, misc 257/42, plaster 144/22, ceramic 431/21, leather 144/21, metal 349/19, fabric 390/15, plastic 153/6, marble 136/4, ground 147/3.
- 30 ambientCG materials have non-square dimensions (e.g. Concrete034 is 110×55 cm). Use X for U and Y for V.
- Scale-free materials serve only scale-free statistics: albedo range, roughness histogram, band-energy *ratios*.

## MatSynth category to game2 surface
Counts are measured name matches / those with known size. ⚠ = our own source is **inside MatSynth**; exclude it: `acg_painted_metal_012`, `acg_planks_037_a`, `acg_corrugated_steel_005`, `acg_diamond_plate_008_c`, `acg_asphalt_026_a`, `acg_tiles_040`, `acg_plastic_004`, `acg_leather_033_a`, `acg_fabric_048`, `acg_cardboard_003`.

| game2 surface → `surf_*` variants | MatSynth category + name filter | Candidates / scaled |
|---|---|---|
| painted_metal, paint⚠, paint_clean(_hd)⚠ → painted_metal, paint_worn, paint_vehicle, paint_clean* | metal, `painted_metal\|paint` | 22 / 1 |
| rust_metal → rust_metal, corrugated_rusty | metal, `rust` | 21 / 8 |
| corrugated⚠ | metal, `corrugat` | 15 / 1 |
| metal_plate⚠ | metal, `metal_plates\|diamond_plate\|tread` | 41 / 6 |
| steel → steel, steel_dirty | metal, `metal_0\|brushed\|steel` | 191 / ~4 |
| wood_planks⚠, siding(_hd) → wood_planks, wood_weathered, timber, siding | wood, `plank\|wood_floor\|siding` | 147 / 62 |
| bark → bark, bark_dead | wood, `bark` | 31 / 8 |
| concrete → concrete, concrete_stained | concrete, `concrete` | 170 / 39 |
| asphalt, asphalt_cracked⚠ → asphalt*, asphalt_ash | concrete, `asphalt` | 54 / 14 |
| brick → brick, brick_sooty | terracotta, `brick` | 214 / 86 |
| tiles, lab_tiles⚠ → tiles*, lab_floor | ceramic, `tiles` | 303 / ~21 |
| rock, rock_strata → rock, rock_ug | stone, `rock` | 17 / 16 |
| dirt, gravel, grass_dry → dirt, mud, gravel, lawn_dead | ground (+ stone for grass) | 106–149 / 3–6 |
| plastic⚠ → plastic, plastic_worn | plastic | 129 / **0** |
| rubber → rubber | plastic, `rubber` | **2** / 1 |
| leather⚠ | leather | 144 / 21 |
| fabric⚠, canvas → fabric, cloth, canvas_* | fabric | 331 / 15 |
| cardboard⚠ | misc, `cardboard` | 8 / 0 |
| glass_dirty | misc, `facade` (building glazing only) | 36 / 8 |
| crystal, bone, skin, hair, fluid, charred, shingles | none usable | 0 |

**Gaps:** no scaled reference for plastic, rubber, glass, cardboard or painted metal. Use ambientCG/PolyHaven with `dimensionX > 0` instead.

## Requirements for game2
1. Keep only `license in {"CC0","CC-BY"}` and `source != "deschaintre_2020"` (p. 3 licences; measured licence values).
2. Build the reference index from metadata columns only. Commit the index, never the images.
3. Never use a surface's own source asset as its reference. Check the ⚠ list by `metadata.link` id.
4. Compute texel density and per-band normal energy in cycles/metre **only** on references with a known scale: `physical_size`, or the ambientCG `dimensionX/Y` (cm), or PolyHaven `dimensions` (mm ÷ 10) (p. 3: "length of the edge in centimeters"). Statistics on scale-less references must be ratios.
5. Require ≥5 scaled references per surface. Where fewer exist (plastic, rubber, painted_metal, corrugated, cardboard, ground), mark the metric "no reference" rather than borrow another category.
6. Treat normals as OpenGL (Y up) (p. 3). Before comparing, verify both sides by differentiating height into a normal and counting y-sign disagreement. Flag above 30% (pp. 3–4).
7. Height-to-normal consistency check: fit a single scale k so that ∇(k·height) best matches the normal map, as MatSynth does to derive `height_factor` (p. 4). Compare our fitted k against the reference distribution, and report residual angular error.
8. Compute global statistics only on stationary materials. Use `metadata.stationary`, or the paper's test: 8 random crops, CLIP cross-similarity, non-stationary if more than 12.5% of pairs fall below 0.9 (p. 5). A pixel-statistic substitute is fine if applied to both sides.
9. Encode the paper's rejection list as deterministic checks on our maps (p. 3):
   - Blur: high-band energy too low for the texel density.
   - Baked shadows or highlights in basecolor: albedo correlates with height or AO.
   - Unrealistic reflectance: albedo outside the reference category's range, or metallic not near 0/1.
10. Compare at matched resolution. MatSynth is 4K (p. 2) and ours is 1024 (2560 for HD). Resample the reference to our px/m before measuring, never the reverse.
11. Remember that 2,502 of the 3,660 rows are procedural and only 461 are photogrammetry/scan (measured; p. 5 gives 2,689 / 651). If the bar is "scan", filter on `metadata.method in {"photogrammetry","scan"}` and report n.
12. Log `name`, `shard`, `version_date` and the link of each reference, so every score is reproducible (p. 3).
