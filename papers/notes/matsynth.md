---
slug: matsynth
title: "MatSynth: A Modern PBR Materials Dataset"
authors: Giuseppe Vecchio (University of Catania), Valentin Deschaintre (Adobe Research)
venue_year: CVPR 2024 (arXiv:2401.06056v3, cs.CV, 28 May 2024)
pages: 10
tags: [materials, pbr, svbrdf, dataset, cc0, tileable, texture-statistics, material-acquisition, material-generation, diffusion, physical-scale, normal-maps, height-maps]
one_line: A dataset of 4,069 unique tileable 4K PBR materials, gathered from CC0/CC-BY libraries (AmbientCG, CGBookCase, PolyHaven, ShareTextures, TextureCan, Julio Sillet). Each material has 7 maps (+ opacity), metadata (category, tags, method, licence, physical size when known) and 3.4M augmented renderings. It improves SVBRDF capture and generation when added to training.
---

# MatSynth: A Modern PBR Materials Dataset

> **TL;DR:** MatSynth collects 6,000+ permissively licensed online materials, keeps only tileable 4K ones, and filters them by eye and with CLIP. The result is 3,736 unique materials plus 332 height-based blends, 4,069 in total (pp. 2–3). Every material carries the same maps:
> - Basecolor, Diffuse, Normal (OpenGL, Y up), 16-bit Height, Roughness, Metallic and Specular.
> - Opacity where it is useful.
>
> Metadata covers the source, licence, category (13 classes plus blends), tags, creation method and stationarity. Physical size, as the edge length in cm, is given for **only 358** materials (p. 3). The materials are augmented into 683,592 crops and 3,417,960 renders (p. 2). Retraining SVBRDF estimators on MatSynth lowers every error. For example, SurfaceNet roughness RMSE falls from 0.221 to 0.162 and render LPIPS from 0.395 to 0.281. MatFuse generation FID drops from 239.9 to 89.84 when fully retrained (pp. 6–8).

## Key facts
- **Size:** 4,069 unique tileable 4K PBR materials. These are 3,736 curated materials plus 332 blends (p. 3; total stated on pp. 1–2).
- **Augmentation:** 683,592 augmented crops and 3,417,960 renderings at 1K (p. 2, p. 4).
- **Maps (p. 2, p. 3):**
  - Base color, Diffuse, Normal, Height, Roughness, Metallic and Specular, plus opacity for "surfaces with holes".
  - The set is compatible with both the Diffuse/Specular and the Base Color/Metallic workflows.
  - Normal maps follow the OpenGL convention (Y-axis up).
  - Height is 16-bit single channel.
- **Sources (p. 5):** AmbientCG 1,425, CGBookCase 278, PolyHaven 387, ShareTextures 647, TextureCan 571, Julio Sillet 224. On top of these come 332 blends and 205 AmbientCG variations.
- **Licences (p. 3):**
  - CC0: AmbientCG, CGBookCase, PolyHaven, ShareTextures, TextureCan.
  - CC-BY: Julio Sillet.
- **Creation methods (p. 5):** manual approximation 299, photogrammetry/acquisition 651, procedural 2,689, blends 332, unknown 98.
- **Stationarity (p. 5):** 3,061 stationary and 1,008 non-stationary materials.
- **Sparse metadata (p. 3):** author for 387 materials, text description for 572, and **physical size (edge length in cm) for 358**.
- **Tags (p. 5):** 21,737 tags drawn from 1,239 unique tags. Materials have 0–20 tags each (mean 5.74, SD 4.35, median 5), and 371 materials have none.
- **Test set (p. 5):** 5 hand-picked materials per category (65 in all), merged with the 24 materials of Deschaintre et al.'s test set. The total is 89.
- **Compatibility pack (p. 5):** Deschaintre et al.'s 1,628 materials reprocessed into base colour and metallic, giving 8,140 crops and 40,700 renderings. The paper's summary puts the combined total at "~6,000 materials" (p. 2).
- **Distribution:** project page https://www.gvecchio.com/matsynth (p. 1). The Hugging Face dataset `gvecchio/MatSynth` is documented below under Practical takeaways.

## Problem & motivation
- Since 2018, most learning-based material acquisition and generation work has relied on one of two data sources (p. 1):
  - A single public dataset: Deschaintre et al. 2018, with 1,628 materials under a research-only licence.
  - Private company libraries such as Adobe Substance 3D Assets, which has 11,000+ procedural assets.
- The public dataset comes from random variations of only 155 Substance Share procedural materials in 9 categories (p. 2):
  - paint 6, plastic 5, leather 13, metal 35, wood 23, fabric 6, stone 25, ceramic tiles 29, ground 13.
- Other datasets are tiny (p. 2):
  - 100 and 62 measured BRDFs.
  - 170 SVBRDFs licensed from VRay.
  - 211 materials from online libraries.
- Adobe's library is "difficult to license for Machine Learning" (p. 2), and a concurrent dataset, Text2Mat, was never released (pp. 2–3).
- Larger, higher-resolution and more diverse public data is needed for acquisition, generation and synthetic-scene data. The paper cites retrieval, segmentation, material similarity and indoor-scene datasets as examples (pp. 1, 3).

## Core contributions
1. **4,069 unique 4K tileable PBR materials with permissive licences** (p. 2). They are deduplicated against each other and against Deschaintre et al. (p. 3).
2. **One unified parameterisation** with 7 maps plus optional opacity (p. 2). Normal maps are OpenGL-oriented and checked automatically. A displacement scale is fitted to each material (pp. 3–4).
3. **Augmentation** (p. 4):
   - 332 height-based blends of semantically compatible materials.
   - 168 crops per material from 8 rotations × 21 multi-scale crops.
   - 5 environment lightings, giving 840 renders per material.
4. **Metadata:** origin, link, licence, author, tags, creation method, stationarity, timestamp, description, and physical size in cm (p. 3).
5. **Benchmarks** showing better SVBRDF estimation (Deschaintre 2018, SurfaceNet) and more diverse generation (MatFuse) when trained on MatSynth (pp. 5–8).

## Method

### Collection (p. 3)
- More than 6,000 materials were gathered from CC0/CC-BY sources.
- Only **tileable, 4K** materials were kept, and "blurry or low-quality materials" were discarded by visual inspection. This left 3,736 unique materials.
- Adding the blends gives 4,069 materials.
- They are deduplicated against the existing Deschaintre et al. dataset.

### Processing and quality control (pp. 3–4)
- **Visual inspection** looks for "evident defects in the maps (e.g.: blurred maps, baked in shadows or highlights, unrealistic reflectance properties)" (p. 3).
- **CLIP quality screen:** follows CLIP-IQA [47] with contrastive prompt pairs:
  - quality (high-quality/low-quality)
  - sharpness (sharp/blurry)
  - noisiness (clean/noisy)
  - realism (natural/synthetic)
- **Dedup:** CLIP embeddings are cross-compared, and values "close to 1" are flagged. Each candidate is then reviewed by hand before removal (p. 3).
- **Normal-map Y convention:**
  - The height map is differentiated into a normal map, and the authors count vectors with a discordant y component.
  - If the discordant count is above **30%**, the map is checked manually and its Y is inverted when needed.
  - A final visual check of the renders follows (pp. 3–4).
- **Displacement scale:**
  - A displacement factor is optimised so that normals derived from the scaled height match the ground-truth normal map.
  - Both the scaled and the original height are shipped, with the scale factor and mid-value. These are "compatible with the Blender 'Displacement' node" (p. 4).

### Categories (Fig. 5, p. 6)
The PDF gives category counts only as a bar chart, and its labels are extracted in reverse order. The MatSynth values listed below sum to exactly 4,069 when read in alphabetical label order. The Deschaintre values sum to 1,628. In the HF release, blends are filed under their base category, which leaves 13 class labels.

| Category | MatSynth | Deschaintre et al. |
|---|---|---|
| Blends | 332 | 0 |
| Ceramic | 431 | 320 |
| Concrete | 226 | 0 |
| Fabric | 390 | 63 |
| Ground | 414 | 109 |
| Leather | 144 | 121 |
| Marble | 136 | 0 |
| Metal | 349 | 333 |
| Misc | 257 | 0 |
| Plaster | 144 | 74 |
| Plastic | 153 | 57 |
| Stone | 308 | 292 |
| Terracotta | 225 | 0 (label not printed; inferred) |
| Wood | 560 | 259 |

The figure is "reducing the inequalities in the category distributions of the previous dataset, in particular for Fabric of Ground categories" (Fig. 5 caption, p. 6).

### Stationarity test (p. 5)
- Take 8 random crops of the basecolor and height maps and compute the CLIP cross-similarity matrix.
- If more than **12.5%** of the cross-similarities fall below **0.9**, the material is classed as non-stationary.

### Augmentation (p. 4)
- **Blending:**
  - Pairs of compatible base and top layers are chosen. A threshold is sampled between the base height min and max, and the top layer's height mean is shifted to that threshold.
  - For each pixel the layer with the higher height wins. The mask is then blurred with a **9-pixel Gaussian**.
  - Each map is combined as $M = M_{base}\times mask + M_{top}\times(1-mask)$, and the mask is shipped with the material.
  - 332 blends were made (e.g. "snow over ground", p. 3). The list of class pairs is in the supplemental, which is not part of this PDF.
- **Rotations and crops:**
  - 8 rotations: 0°, 45°, …, 315°. For angles that are not multiples of 90°, the material is first tiled, then rotated, then centre-cropped at 4K.
  - Each rotation gives 16 crops at 1K, 4 at 2K and 1 at 4K, for 21 crops. All crops are resized to 1024².
  - This makes 168 crops per material.
- **Lighting:** 5 environment maps (2 outdoor, 2 indoor, 1 studio), each with a random rotation. That gives 840 renders per material.
- **Rendering:** two passes, added together. This keeps the renders pixel-aligned with the maps while preserving highlights (pp. 4–5).
  - Diffuse pass: orthographic camera with real displacement, so it includes cast shadows.
  - Specular pass: perspective camera with displacement disabled.

### Compatibility with Deschaintre et al. (p. 5)
- Base color and metallic are extracted from that dataset's diffuse and specular maps.
- Its materials are 2048² and not tileable, so each gets 5 crops and no rotations.
- The result is 8,140 crops and 40,700 renders.

## Experiments & results

### Setup (pp. 5–6)
- All training runs on a single RTX 4090.
- **Deschaintre 2018** and **SurfaceNet** are trained on flash-lit renders: 400k steps, batch 8, lr 2e-5.
  - Deschaintre takes 72 h.
  - SurfaceNet takes 96 h, with the adversarial discriminator added after 100k steps.
- **MatFuse fine-tune:** 150k iterations, batch 20, lr 1e-5, warm-up over 10k steps.
- **MatFuse from scratch:**
  - Autoencoder: 1M iterations, batch 4, lr 1e-4, discriminator added after 300k steps.
  - Diffusion: 500k iterations, batch 16, AdamW, lr 1e-4.
  - Sampling uses DDIM with 50 steps.
- **Test set:** 89 materials (p. 5).

### Table 1: RMSE↓, with cosine error for normals (p. 6)
| Map | Deschaintre [5] | Deschaintre (MatSynth) | SurfaceNet [43] | SurfaceNet (MatSynth) |
|---|---|---|---|---|
| Renderings | 0.172 | 0.160 | 0.161 | 0.135 |
| Diffuse | 0.100 | 0.093 | 0.119 | 0.094 |
| Normal (cos dist) | 0.576 | 0.573 | 0.600 | 0.544 |
| Roughness | 0.322 | 0.215 | 0.221 | 0.162 |
| Specular | 0.119 | 0.080 | 0.086 | 0.057 |

### Table 2: renderings, perceptual (p. 7)
| Metric | Deschaintre [5] | Deschaintre (MatSynth) | SurfaceNet [43] | SurfaceNet (MatSynth) |
|---|---|---|---|---|
| SSIM↑ | 0.532 | 0.560 | 0.494 | 0.613 |
| LPIPS↓ | 0.560 | 0.294 | 0.395 | 0.281 |

### Generation (MatFuse, p. 8)
- **FID:** 239.9 originally, 210.3 after fine-tuning, and 89.84 when trained from scratch. FID is computed on renders against Deschaintre-only ground truth using 1,000 samples.
  - The authors attribute the large gain from scratch training to the retrained autoencoder.
- **Table 3:** class distribution of generated samples, classified zero-shot with CLIP, shown as original / fine-tuned / full training:

| Class | Original | Fine-tuned | Full training |
|---|---|---|---|
| Wood | 36.1% | 25.72% | 7.5% |
| Ceramic | 1.1% | 12.51% | 8.5% |
| Stone | 21.5% | 14.8% | 7.3% |
| Metal | 3.45% | 8.4% | 6.4% |
| Fabric | 0.33% | 7.34% | 7.8% |
| Ground | 1.8% | 16.2% | 6.4% |
| Others | 35.72% | 15.03% | 56.1% |

- **Qualitative results:** Figs. 6–8 show better capture on synthetic and real phone photos, especially for SurfaceNet normals and roughness, and more diverse generation.

## Limitations
- **Physical size is mostly missing:** it is known for only 358 of 4,069 materials (p. 3). Most materials therefore have no metric scale.
- **Mostly procedural, not scanned:** procedural 2,689, photogrammetry only 651, approximation 299 (p. 5). Statistics from "scan" references are therefore mostly statistics of procedural or approximated maps.
- **Coarse categories:** 13 classes (+ blends). "Metal" mixes painted, rusted, brushed and sci-fi panels. There is no glass, rubber or paint class; these fall into Misc/Plastic/Metal (Fig. 5, p. 6).
- **Quality filtering is partly subjective:** visual inspection and CLIP prompts (p. 3). No numeric acceptance thresholds are reported for the CLIP-IQA screen.
- **Renders only:** "There still exists a gap between real materials photographs and rendered synthetic materials" (p. 8).
- **Missing supplementary:** the supplemental material (blend pairs, environment maps, augmentation ablation, base-colour/metallic SurfaceNet baseline) is referenced but not included in this 10-page PDF (pp. 4, 5, 6).
- **Procedural graphs are out of scope** (p. 3).
- **Licence caveat for the HF release:** the Deschaintre-derived rows are non-CC0. In the HF metadata these rows carry `CC BY-NC-ND 2.0` and the source `deschaintre_2020`. The paper only says they are given "with clear annotation of origin" (p. 5).

## Key terms
| Term | Meaning |
|---|---|
| PBR / SVBRDF | Spatially-varying reflectance described by per-pixel maps (albedo, normal, roughness, metallic/specular) |
| Basecolor/Metallic vs Diffuse/Specular | The two PBR workflows. MatSynth ships the maps for both (p. 2) |
| Height / displacement | 16-bit height. The release ships both a scaled version (the "displacement" column) and the original (p. 4) |
| Stationary | The material's appearance statistics are uniform across the tile. Tested with CLIP cross-similarity of 8 crops (p. 5) |
| Blend | Two compatible materials combined with a height-derived mask (p. 4) |
| Physical size | Edge length of the tile in cm, when known (p. 3) |
| CLIP-IQA | Quality scoring by CLIP similarity to contrastive prompt pairs [47] (p. 3) |

## Relations to other work
- **Deschaintre et al. 2018 [5]:** the previous standard dataset, with 1,628 materials. MatSynth is disjoint from it and about 2.5× larger (p. 3). The two can be combined to roughly 6,000 materials (p. 2).
- **Adobe Substance 3D Assets [1]:** used by MaterIA, ControlMat and TileGen. It is private, and MatSynth is meant to narrow that gap (p. 2).
- **SurfaceNet [43], MatFuse [45], ControlMat [44]:** all by the same first author. MatSynth's rendering follows ControlMat's training data (p. 4).
- **CLIP-IQA [47]:** used for quality screening.
- **Text2Mat [19]:** concurrent and unreleased.
- **Procedural material generation** (MatFormer [15], Hu et al. [21]): needs node graphs, so it is out of scope.
- In this wiki, see `vlmaterial.md` (procedural material generation) and `dists.md` (texture similarity metric).

## Practical takeaways for builders
- **Getting the data.** The HF dataset is `gvecchio/MatSynth`, about 433 GB in 431 train and 8 test parquet shards (`data/train-000NN-of-00431.parquet`).
  - The shards are not organised by category, so a category filter needs the `category` / `metadata.category` field.
  - Each shard holds ~14 materials in one row group. The metadata columns take a few kB per shard, so you can build a category index with HTTP range reads.
  - Image columns are full-resolution PNG bytes.
  - Streaming and filtering work through `datasets.load_dataset(..., streaming=True)`.
- **Physical scale.** Trust `metadata.physical_size` (cm per tile edge) only where it is set. It is NaN for all but 300 rows. For CC0 sources, the original library often has it:
  - Poly Haven API `dimensions`, in mm.
  - ambientCG API `dimensionX/Y`, in cm, where 0 means unknown.
- **Normal maps.** Convert everything to OpenGL. Verify the Y convention by differentiating the height map and checking the sign agreement of the y component; flag at more than 30% discordant (pp. 3–4).
- **Displacement strength.** Fit it by matching height-derived normals to the normal map (p. 4). This gives a per-material height-to-normal consistency check.
- **Stationarity.** Use the 8-crop cross-similarity test (12.5% of pairs below 0.9) to decide whether a texture can be compared by global statistics (p. 5).
- **Screening.** Look for blurred maps, baked shadows or highlights, and unrealistic reflectance (p. 3). These defects are also worth checking in our own textures.

### HF release vs paper (measured 2026-12-18 from the parquet metadata columns, not from the paper)
- **Schema** (`README.md` `dataset_info`):
  - `name`, plus `category` as a ClassLabel. Labels 0–12: ceramic, concrete, fabric, ground, leather, marble, metal, misc, plaster, plastic, stone, terracotta, wood.
  - `metadata` struct: authors, category, description, height_factor, height_mean, license, link, maps, method, name, physical_size (float32), source, stationary, tags, version_date.
  - 10 image columns: basecolor, diffuse, displacement, height, metallic, normal, opacity, roughness, specular, blend_mask.
- **Splits:** train 5,700 and test 89, for 5,789 rows. Download size is 440,284,274,332 bytes.
- **Rows by source:**

| Source | Rows |
|---|---|
| deschaintre_2020 (CC BY-NC-ND 2.0) | 2,129 |
| ambientcg | 1,221 |
| sharetextures | 622 |
| matsynth (blends + variants) | 539 |
| texturecan | 519 |
| textures_heaven (= PolyHaven links) | 285 |
| cgbookcase | 268 |
| julio_sillet (CC-BY) | 206 |

- **Material counts:** without Deschaintre there are **3,660** materials (65 in test), not the 4,069 the paper states.
- **Blends:** they carry their base category (e.g. `ms_concrete_042_d__moss_003` is Concrete).
- **`physical_size`:** set on **300** rows, every one of them `ambientcg`, ranging 25–1,300 cm (median 140). It matches the ambientCG API's `dimensionX`.
  - PolyHaven rows have no `physical_size`, but the PolyHaven API's `dimensions` (mm) covers all 285 of them.
  - Combining both sources gives **587/3,660** materials with a known scale.
- **Average compressed bytes per material:**

| Map | MB |
|---|---|
| basecolor | 16.3 |
| diffuse | 15.7 |
| normal | 17.7 |
| height | 13.6 |
| displacement | 4.7 |
| roughness | 5.2 |
| specular | 1.4 |
| metallic | 0.2 |

## Notable quotes
- "Our dataset contains 4, 069 high-quality, 4K, tileable materials with permissive licences." (Fig. 1, p. 1)
- "For a subset of materials, when the information is available, we also provide the author name (387), text description (572) and a physical size, presented as the length of the edge in centimeters (358)." (p. 3)
- "looking for evident defects in the maps (e.g.: blurred maps, baked in shadows or highlights, unrealistic reflectance properties)" (p. 3)
- "We adopt the OpenGL standard for the Normal map (Y-axis pointing upward). The Height map is given in a 16-bit single channel format for higher precision." (p. 3)
- "While there still exists a gap between real materials photographs and rendered synthetic materials, having access to a large, high-quality, database of materials is crucial" (p. 8)

## Source map
| Section | PDF pages |
|---|---|
| Abstract, Fig. 1, Introduction | 1–2 |
| 2 Related work (existing datasets, acquisition, generation, data generation) | 2–3 |
| 3.1 Collection, 3.2 Annotations, 3.3 Processing | 3–4 |
| 3.4 Augmentation (blending Fig. 2, crops, lighting Fig. 3, rendering Fig. 4) | 4–5 |
| 3.5 Compatibility, 3.6 Statistics | 5 |
| 4.1–4.3 Test set, methodology, training | 5–6 |
| Fig. 5 categories, Table 1 | 6 |
| Table 2, Figs. 6–7 | 7 |
| 4.4–4.5 Results, Table 3, Fig. 8, 5 Conclusion | 8 |
| References | 9–10 |
