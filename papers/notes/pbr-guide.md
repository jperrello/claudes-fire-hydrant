---
slug: pbr-guide
title: "The PBR Guide (Parts 1 and 2) and the PBR validator rules that grew from it"
authors: Wes McDermott (Allegorithmic / Adobe, The PBR Guide); Sébastien Lagarde (DONTNOD 2011-2014, later Unity); Unity Technologies (Material Validator); Khronos Group (glTF Asset Auditor, formerly 3DC-Validator); Anton Palmqvist (Physically Based database); Google (Filament material chart)
venue_year: Online guides and tool source. PBR Guide 2015-2018, re-hosted by Adobe; DONTNOD chart 14 Apr 2014; "Feeding a physical based lighting mode" 17 Aug 2011; Unity validator 2017-2019 source; Khronos auditor schema v1.0.6; physicallybased.info API v2 (updated 2026-11-03), all read 2026-12-18
sources:
  - https://www.adobe.com/learn/substance-3d-designer/web/the-pbr-guide-part-1
  - https://www.adobe.com/learn/substance-3d-designer/web/the-pbr-guide-part-2
  - https://seblagarde.wordpress.com/2014/04/14/dontnod-physically-based-rendering-chart-for-unreal-engine-4/
  - https://seblagarde.wordpress.com/2011/08/17/feeding-a-physical-based-lighting-mode/
  - https://docs.unity.com/en-us/engine/current/manual/materials-and-shaders/materials/troubleshooting/material-validator (redirect target of docs.unity3d.com/Manual/MaterialValidator.html)
  - https://docs.unity3d.com/2019.4/Documentation/Manual/MaterialValidator.html
  - https://github.com/Unity-Technologies/UnityCsReference/blob/2019.4/Editor/Mono/SceneView/SceneView.cs (CreateAlbedoSwatchData)
  - https://github.com/TwoTailsGames/Unity-Built-in-Shaders/blob/master/CGIncludes/UnityMetaPass.cginc (validator shader constants)
  - https://docs.unity3d.com/es/2019.4/Manual/BestPracticeMakingBelievableVisuals5.html
  - https://github.com/KhronosGroup/gltf-asset-auditor (github.com/KhronosGroup/3DC-Validator redirects here) — src/Schema.ts, src/Image.ts, src/Model.ts, src/Primitive.ts, src/Auditor.ts, README.md
  - https://api.physicallybased.info/v2/materials (CC0 JSON behind physicallybased.info)
  - https://developers.google.com/static/sceneform/develop/standard_properties.pdf (Filament "Crafting physically-based materials" chart)
  - https://en.wikipedia.org/wiki/ColorChecker (X-Rite manufacturer sRGB values)
  - https://help.maxon.net/c4d/en-us/Content/html/Texel_Density.html (texel density presets)
tags: [pbr, metal-roughness, albedo, base-color, f0, fresnel, metallic, roughness, normal-map, texel-density, validation, material-validator, gltf, measured-albedo]
one_line: The working rules of metal/roughness PBR texturing (albedo ranges, F0, binary metallic, linear vs sRGB maps, texel density), with the exact thresholds that Substance, Unity and Khronos validators enforce and a table of measured real-world albedos.
---

# The PBR Guide and PBR validator rules

> **TL;DR:** In metal/roughness PBR, a texel is either a dielectric (F0 hard-coded to 4% linear, base colour = diffuse albedo) or a raw metal (base colour = specular reflectance, 70-100%, no diffuse). Base colour for dielectrics must stay in **50-240 sRGB (strict) / 30-240 sRGB (tolerant)** (Substance), **50-243 sRGB** (DONTNOD/Unity), **30-243 HSV-value** (Khronos). Metal reflectance must be **180-255 sRGB** (Substance) / **186-255 sRGB** (DONTNOD/Unity) / **≥ 0.45 linear** (Unity shader). Metallic is **binary** (raw metal 235-255 sRGB); greys only for thin dielectric layers (dirt, oxidation), and then the base colour reflectance must drop too. Painted, rusted and oxidised metal is a **dielectric** (metallic = 0). Base colour, diffuse, specular and emissive are sRGB; roughness, metallic, AO, normal and height are linear. The PBR Guide gives **no numeric texel density**; industry presets are 512 px/m (third person) and 1024 px/m (first person).

## Key facts
- **Dielectric F0:** 0.02-0.05 linear (2-5%), i.e. 40-75 sRGB; use **0.04** when no IOR is known (PBR Guide Part 1 "F0"; Part 2 "Specular Creation Guidelines").
- **Liquids:** 0.02-0.04 linear. **Gemstones:** 0.05-0.17 linear (Part 2 "Specular"; Lagarde 2011 "Specular color").
- **Metal F0:** 0.5-1.0 linear (Part 1 "F0"); polished metal reflects **70-100%** (Part 1 "Metals").
- **Metal/roughness `specularLevel`:** maps the 0.0-0.08 range to 0-1, so **0.5 = 4%** (Part 2 "Dielectric F0"; Filament chart: "The default is 0.5, or 4% reflectance").
- **Base colour, dielectric:** not below **30 sRGB (tolerant) / 50 sRGB (strict)**, not above **240 sRGB** (Part 2 "Base Color Creation Guidelines").
- **Base colour, raw metal:** **180-255 sRGB** = 70-100% specular (same section).
- **Metallic:** 0 = dielectric, 1 = metal, "usually binary". Raw metal sits at **235-255 sRGB** in the metal map. Below 235, lower the base colour reflectance (Part 2 "Metallic Creation Guidelines", "Raw Metal").
- **DONTNOD chart (2014):** dielectric base colour in **50-243 sRGB**, metal **186-255 sRGB** ("BaseColor" section).
- **Unity Material Validator:**
  - Manual: **50-243 sRGB** non-metal, **186-255 sRGB** metal. Metal-specular mode: non-metal **40-75 sRGB**, metal **155-255 sRGB**.
  - Shader constants: albedo **0.012-0.9 linear**, dielectric F0 **0.02-0.07**, gems **0.07-0.22**, conductor **0.45-1.0** linear.
- **Khronos glTF Asset Auditor recommended schema:**
  - `pbrColorRange` **30-243** (HSV value = max(R,G,B), 8-bit, base-colour images only).
  - Texture size **512-2048**, power of two **true**.
  - Texel density `pixelsPerMeter` **off (-1)** by default.
  - Max **5** materials, **100,000** triangles, **5,120 KB** file size.
- **Filament chart:** non-metal base colour luminosity **10-240**, metal **170-255** (sRGB).

## Problem & motivation
- Before PBR, artists painted lighting, specular and occlusion into diffuse maps tuned for one light setup. PBR separates *material* data from *lighting*. The same asset then looks right under every light (Part 1 "The theory of PBR"; Part 2 "What is PBR?").
- A physically based shader enforces energy conservation and Fresnel. The texture values still have to be plausible, which the shader cannot enforce:
  - **Too-dark albedo** makes specular look too strong. Lagarde 2011: "values that are too dark make specular look too strong".
  - **Too-bright albedo** leaves lighting no headroom. Khronos README: "For the rendering engine to be able to add or subtract light from the texture, additional headroom should be available."
  - **Grey metallic** produces physically impossible half-metals.
- Hence chart-based authoring rules (Substance, DONTNOD, Filament), plus validators that check them per pixel (Substance PBR Validate, Unity Material Validator, Khronos Asset Auditor).

## Core contributions
1. **PBR Guide Part 1 (theory):** light rays, absorption/scattering, diffuse vs specular, microfacets, energy conservation, Fresnel/F0, metals vs non-metals, linear-space rendering.
2. **PBR Guide Part 2 (practice):** map-by-map creation guidelines for both workflows (metal/roughness, specular/glossiness), maps common to both (AO, height, normal), the edge-fringe artifact and resolution, and Substance validation tools.
3. **DONTNOD chart (Lagarde 2014):** a UE4 calibration chart giving base-colour gradients and ranges, roughness remapping and porosity.
4. **Lagarde 2011:** measured diffuse albedos and F0 tables for dielectrics and metals.
5. **Validators:** encode the ranges as per-pixel or per-file checks (Unity, Khronos, Substance).
6. **Physically Based database:** 122 materials with linear sRGB colour, metalness, IOR and sources (CC0).

## Method

### Theory (Part 1)
- **Light and IOR** ("Diffuse and Specular Reflection"): water IOR 1.33, plate glass 1.52. Rougher surfaces give larger, dimmer highlights with the same total reflected energy.
- **Microfacets** ("Microfacet Theory"): roughness, smoothness, glossiness and micro-surface all name the same property.
- **Energy conservation:** reflected light can never exceed incoming light. The shader enforces it, so with metal/roughness the artist cannot break it through F0.
- **Fresnel:** reflectance rises toward grazing angles, reaching nearly 100% at 90° on smooth surfaces. Rough surfaces never reach 100%.
- **F0:**
  - Dielectrics 0.02-0.05 linear. Gemstones are higher. Most non-metals are ≤ 4%.
  - "Non-Metals" gives 0.017-0.067 linear = 40-75 sRGB.
  - Conductors 0.5-1.0 linear.
- **Metals:** reflect 70-100%. They have no diffuse; their colour is tinted specular (gold absorbs blue). Rusted, painted or dirty metal is a dielectric, black in the metallic map ("Conductors and Insulators").
- **Linear space** ("Linear Space Rendering"):
  - Monitor gamma is 2.2.
  - Gamma-encoded (sRGB) maps: **base colour, diffuse, specular, emissive**.
  - Linear (non-colour) maps: **roughness, AO, normal, metallic, height**.
  - .png/.jpg/.tga/.tif are usually sRGB. .exr is linear.

### Metal/Roughness maps (Part 2)
**Base Color (RGB, sRGB), "Creation Guidelines":**
- Albedo for non-metals, reflectance for metals.
- No lighting, "with the exception of micro-occlusion", which must still respect the ranges.
- Dark dielectric ≥ 30 sRGB (tolerant) or ≥ 50 sRGB (strict). Bright ≤ 240 sRGB.
- Raw metal reflectance 70-100% specular → 180-255 sRGB.
- Contrast lower than a traditional diffuse map.

**Dielectric F0:** 0.04 linear, hard-coded. An optional `specularLevel` override maps 0.0-0.08 to 0-1 (0.5 = 4%).

**Metallic (grey, linear), "Creation Guidelines" / "Raw Metal" / "Corroded or dielectric layer":**
- 0 = non-metal, 1 = metal. The map is mostly binary.
- Raw metal = 235-255 sRGB in the metal map. If metal-map values are below 235 sRGB, lower the base colour reflectance there.
- Grey values mean a **blended state**: a thin dielectric layer (dirt, dust, partial oxidation) over metal. Lower metallic and lower base colour reflectance together, scaled by the layer's opacity. The guide gives no fixed numeric rule for this.
- Oxidised, rusted or painted metal = dielectric (metal map black).

**Roughness (grey, linear):** 0 = smooth, 1 = rough. "Roughness is a highly subjective area"; "tell a visual story about the surface". The guide gives no per-material numbers.

**Resolution and Texel Density:**
- Metal/roughness produces a **white fringe** where metal meets dielectric. Texture interpolation blends a bright metal base colour with metallic ≈ 0.5.
- Specular/glossiness produces a **black fringe** (raw metal diffuse = 0).
- Visibility depends on "document resolution and texel density". Example figures use 2048 px for both sets.
- The guide gives **no numeric texel density target**.

### Specular/Glossiness maps (Part 2)
- **Diffuse (sRGB):** same 30/50-240 sRGB range for dielectrics. Raw metal diffuse = 0 (black), exempt from the range.
- **Specular (sRGB):**
  - Dielectric F0 0.02-0.05 linear (40-75 sRGB); use 0.04 if no IOR is known.
  - Gemstones 0.05-0.17. Liquids 0.02-0.04.
  - Raw metal 70-100% → 180-255 sRGB.
- **Glossiness (linear):** inverse of roughness. 1 = smooth.
- **Risk:** energy conservation can be broken (white diffuse + white specular).

### Maps common to both workflows (Part 2)
- **Ambient Occlusion:** affects diffuse only, never specular. Supply it as its own channel; **do not bake AO into base colour** or other maps.
- **Height:** for real-time shaders, blur or reduce high frequencies so height carries the overall form and the normal map carries fine detail.
- **Normal:** RGB map storing tangent-space X, Y, Z of the surface normal. The guide gives no handedness rule.
  - The engine convention decides it. glTF 2.0 and Godot use **+Y up (OpenGL)**. Substance/Unreal default to DirectX (−Y). Converting means flipping G (`G' = 1 − G`).
  - CC0 scan sets ship both: ambientCG `_NormalGL` / `_NormalDX`, Poly Haven `nor_gl` / `nor_dx`.
  - (The convention note is external to the PBR Guide.)

### Substance PBR utilities (Part 2 "Substance PBR Utilities")
- **PBR Metal/Roughness Validate:** red-yellow-green heat map. It flags metal-masked texels whose base colour is < 235 sRGB-equivalent reflectance and dielectric texels outside the brightness range.
- **PBR Safe Color:** clamps dielectric colours into range.
- **Dielectric F0 / Metal Reflectance nodes:** preset measured values.

### DONTNOD chart for UE4 (Lagarde 2014)
- **BaseColor (sRGB 0-255):** non-metal diffuse "must be in the range of the first gradient **50-243**". Metal reflectance **186-255**.
- **Constants vs textures:** UE4 material constants are entered in **linear** 0-1, textures in sRGB.
- **Metallic:** "simple monochrome linear parameter".
- **Roughness:** the chart is perceptual 0-1. Disney roughness = sqrt(stored), GGX α = Disney roughness² (UE4 α = roughness²).
- **Porosity:** 0-1 → 0-70% open porosity (clay ≈ 50-70%). Not used in the BRDF.
- **Reflectance:** no chart; keep the default (0.5) and use a cavity map. UE4 maps Specular 0-1 → F0 0-0.08.

### Lagarde 2011, "Feeding a physical based lighting mode"
- **Rules:**
  - All values are linear. "No value under 0.02" for dielectric F0.
  - Metals > 0.5. Pure-metal diffuse = black. Diffuse should be "rather bright".
  - sRGB middle grey is 187, not 128.
- **Storage:** diffuse/specular in sRGB DXT1. Gloss in linear DXT5 alpha.
- **Specular power** 2-2048, with a perceptually linear gloss encoding. Let normal-map variance at each mip raise roughness (specular anti-aliasing).
- **Diffuse albedo table (linear):**

| Material | Albedo (linear) | ≈ sRGB |
|---|---|---|
| Charcoal | 0.04 | 56 |
| Fresh asphalt | 0.04 | 56 |
| Worn asphalt | 0.12 | 97 |
| Bare soil | 0.17 | 115 |
| Green grass | 0.25 | 137 |
| Desert sand | 0.40 | 170 |
| New concrete | 0.55 | 196 |
| Ocean ice | 0.5-0.7 | 188-218 |
| Fresh snow | 0.80-0.90 | 231-243 |

- **Dielectric F0 (linear):**
  - Water 0.020, ice 0.018, alcohol 0.020, milk 0.022, skin 0.028.
  - Glass 0.04, quartz 0.046, ruby 0.077, crystal 0.111, diamond 0.172.
- **Metal F0 (linear RGB):**

| Metal | R | G | B |
|---|---|---|---|
| Silver | 0.972 | 0.960 | 0.915 |
| Aluminium | 0.913 | 0.921 | 0.925 |
| Gold | 1.000 | 0.766 | 0.336 |
| Copper | 0.955 | 0.637 | 0.538 |
| Chromium | 0.550 | 0.556 | 0.554 |
| Nickel | 0.660 | 0.609 | 0.526 |
| Titanium | 0.542 | 0.497 | 0.449 |
| Cobalt | 0.662 | 0.655 | 0.634 |
| Platinum | 0.672 | 0.637 | 0.585 |

### Unity Material Validator (docs + source)
- **Modes:**
  - *Validate Albedo*: red = too dark, blue = too bright, yellow = not a pure metal.
  - *Validate Metal Specular*: legend reversed.
  - Works only in Linear colour space and the built-in pipeline.
- **Default luminance** (SceneView.cs `CreateAlbedoSwatchData`; UnityMetaPass.cginc):
  - `albedoMin = 0.012`, `albedoMax = 0.9` (linear).
  - The test value in default mode is the **mean of the linear RGB channels**, `dot(c, 1/3)`. The comment says blue was otherwise flagged too dark.
  - Metals are exempt from the low bound.
  - Metal = mean specular ≥ `conductorMin = 0.45`.
- **Swatch mode** uses Rec.709 luminance on linear RGB, `0.2126729 R + 0.7151522 G + 0.0721750 B`. It adds hue tolerance 0.1 and saturation tolerance 0.2 (sliders 0-0.5), compared in HSV against the swatch colour.
- **F0 bounds (linear):** dielectric 0.02-0.07, gems 0.07-0.22, conductor 0.45-1.00.
- **Docs ranges:** albedo 50-243 sRGB non-metal, 186-255 sRGB metal. Specular mode 40-75 (non-metal), 155-255 (metal).
- **Pure metal:** specular > 155 sRGB counts as metal. If its albedo is non-zero, it is flagged yellow when *Check Pure Metals* is on (default off).
- **Built-in swatches** (sRGB colour from BabelColor ColorChecker data; luminance range linear):

| Swatch | sRGB | Lum min-max (linear) |
|---|---|---|
| Black Acrylic Paint | 56,56,56 | 0.03-0.07 |
| Dark Soil | 85,61,49 | 0.05-0.14 |
| Worn Asphalt | 91,91,91 | 0.10-0.15 |
| Dry Clay Soil | 137,120,102 | 0.15-0.35 |
| Green Grass | 123,131,74 | 0.16-0.26 |
| Old Concrete | 135,136,131 | 0.17-0.30 |
| Red Clay Tile | 197,125,100 | 0.23-0.33 |
| Dry Sand | 177,167,132 | 0.20-0.45 |
| New Concrete | 185,182,175 | 0.32-0.55 |
| White Acrylic Paint | 227,227,227 | 0.75-0.85 |
| Fresh Snow | 243,243,243 | 0.85-0.95 |
| Blue Sky | 93,123,157 | max-channel(linear) ± 0.05 |
| Foliage | 91,108,65 | max-channel(linear) ± 0.05 |

- **"Making believable visuals" (Unity 2019.4):**
  - Non-metal painted surfaces: albedo < 0.2 is too dark, > 0.8 too bright. The colour space is not stated.
  - Avoid metallic between 0 and 1 except for blended dust or dirt. Rust is not metal.
  - An 18% grey card = sRGB 124.

### Khronos glTF Asset Auditor (ex 3DC-Validator)
- **Recommended schema** (`Schema.getRecommended()`, v1.0.6):

| Check | Default |
|---|---|
| fileSizeInKb | 1-5120 |
| materials max | 5 |
| triangles max | 100,000 |
| product dimensions | 3% tolerance |
| texture width/height | 512-2048 |
| power of two | true |
| square | false |
| pbrColorRange | 30-243 |
| pixelsPerMeter | -1 / -1 (off) |
| UVs not inverted | true |
| UV overlap | false |
| UV 0-1 | false |
| gutter width | off; set per resolution 256-4096 |

- **How pbrColorRange is measured** (Image.ts, Model.ts):
  - HSV value `max(r,g,b)` on 8-bit sRGB canvas pixels.
  - Min and max over **all base-colour images** of the file, metal texels included.
  - Implementation quirk: the loop steps `i += 4` and reads `data[4*i]`, so only every 4th pixel is sampled.
- **How texel density is measured** (Primitive.ts, Auditor.ts):
  - Per triangle `uvArea / meshArea`. The min and max over the file are multiplied by `width × height` of the largest (or smallest) texture.
  - This is an **area** ratio (px²/m²) despite the name "pixels per meter". Take sqrt for linear px/m.
  - The code comments that it should be per material ("V2").
- **Gutter:** the width is a pixel count at a base resolution and defines a grid (e.g. 8 px @1024 → 1 px buffer at 128 px).

### Texel density practice (external)
- The PBR Guide has no number.
- **Maxon Cinema 4D presets:** 10.24 px/cm (1024 px/m) first person, 5.12 px/cm (512 px/m) third person, ≤ 2.56 px/cm top-down.
- **Practitioner posts:** 512 px/m third person, 512-1024 (third person, 60 fps) and 1024-2048 (first person, close surfaces).
- The usual practice is to keep density **uniform** across an asset and its neighbours, so pixel size never jumps between adjacent objects.

## Results: measured albedo for real materials
From the Physically Based API v2 (linear sRGB colour, CC0; sources per entry are spectrophotometer, refractiveindex.info, Spectral Materials Database or Lagarde 2011). "Lum" is Rec.709 luminance on linear values. sRGB is computed.

| Material | linear RGB | sRGB | Lum lin / sRGB | metal | rough (DB default) |
|---|---|---|---|---|---|
| Iron | .530 .513 .494 | 192 190 187 | .515 / 190 | 1 | 0 |
| Stainless steel | .669 .639 .598 | 214 209 203 | .642 / 210 | 1 | 0 |
| Aluminium | .916 .923 .924 | 245 246 246 | .922 / 246 | 1 | 0 |
| Zinc (galvanising) | .808 .844 .865 | 232 237 239 | .838 / 236 | 1 | 0 |
| Chromium | .654 .685 .701 | 211 216 218 | .680 / 215 | 1 | 0 |
| Copper | .932 .623 .522 | 247 207 191 | .681 / 215 | 1 | 0 |
| Cast iron | .027 .026 .026 | 46 45 45 | .026 / 45 | 1 (as listed) | 0.3 |
| Rust | .181 .057 .017 | 118 68 35 | .080 / 80 | 0 | 1.0 |
| Car paint (black base) | .10 .10 .10 | 89 | .100 / 89 | 0 | 0 |
| Concrete | .51 .51 .51 | 189 | .510 / 189 | 0 | 0.5 |
| Asphalt (fresh) | .043 .041 .040 | 58 57 56 | .042 / 58 | 0 | 0.5 |
| Brick | .262 .095 .061 | 140 87 70 | .128 / 100 | 0 | 1.0 |
| Tire (rubber) | .023 .023 .023 | 42 | .023 / 42 | 0 | 0.7 |
| Cardboard | .351 .208 .110 | 160 126 93 | .231 / 132 | 0 | 0.5 |
| Charcoal | .020 | 39 | .020 / 39 | 0 | 1.0 |
| Sand | .440 .386 .231 | 177 167 132 | .386 / 167 | 0 | 1.0 |
| Grass | .105 .133 .041 | 91 102 57 | .120 / 97 | 0 | 0.5 |
| Snow | .85 | 237 | .850 / 237 | 0 | 0.5 |
| Plastic (PP/PVC/PC/PET…) | 1 1 1 (clear resin) | 255 | — | 0 | 0 |
| Glass (soda-lime) | .984 .995 .995 | 253 254 254 | .993 (transmission) | 0 | 0 |
| Toner (black) | .05 | 63 | .050 / 63 | 0 | 0.5 |
| Gray card | .18 | 118 | .180 / 118 | 0 | 0.9 |

**Other measured or chart sources:**
- **Filament chart (sRGB):**
  - Metals: silver 250,249,245; aluminium 244,245,245; platinum 214,209,200; iron 192,189,186; titanium 206,200,194; copper 251,216,184; gold 255,220,157; brass 244,228,173.
  - Non-metals: coal 50,50,50; **rubber 53,53,53**; mud 85,61,49; **wood 135,92,60**; vegetation 123,130,78; brick 148,125,117; sand 177,168,132; concrete 192,191,187.
  - Reflectance: water 2%, glass 3.5%, default 4%, ruby 8%, diamond 16%.
- **Paint proxies, ColorChecker manufacturer sRGB** (pigment patches, matte):
  - Red #AF363C (175,54,60), Yellow #E7C71F (231,199,31), Orange #D67E2C, Foliage #576C43.
  - White 243, Neutral 8 = 200, Neutral 5 = 122, Black 52.
- **Olive drab camouflage paint FS 595 33070:** #544F3D (84,79,61) (Wikipedia "Olive drab"; a spec swatch, not a spectrophotometer reading).
- **Raw-metal F0** is in Lagarde 2011 (table above). The physicallybased values for Fe/Al/Cr/Ni agree within ~0.1, except chromium (0.55 vs 0.68).

**Gaps:** no source gives a spectrophotometer albedo for weathered galvanised steel, olive military paint or raw lumber. Use reference scans for these.

## Limitations & future work
- **Ranges are guidelines, not physics.** Charcoal (0.02 linear, 39 sRGB), tyres (42 sRGB) and fresh asphalt (58) are *real* and fall below the 50 sRGB strict floor. Snow and white paint sit at the 240-243 ceiling. Hence "tolerant" 30 and per-material swatches.
- **The validators disagree on the luminance formula:**
  - Unity default: mean of linear RGB.
  - Unity swatch: Rec.709 luminance (linear).
  - Khronos: max(R,G,B) of 8-bit sRGB.
  - Substance: unspecified "brightness".
  - A saturated red (175,54,60) has Rec.709 luminance ≈ 0.12 linear but HSV value 175. It passes Khronos and fails nothing in Unity default.
- **Khronos applies 30-243 to the whole base colour, metals included.** Silver/aluminium base colour (≥ 244) fails its max.
- **Roughness has no numeric rules** in any of the guides, only endpoints and "be creative". Physically Based database roughness values are illustrative defaults (0, 0.5, 0.9, 1.0), not measurements.
- **No source gives a texel density number.** Industry presets come from tool docs and forums.
- **The DONTNOD chart and the Unity Standard Shader chart are images**, so their per-material swatches are not in text. The values above come from Lagarde 2011 and the Unity source.

## Key terms (glossary)
| Term | Definition |
|---|---|
| Albedo / base colour | Fraction of light diffusely reflected (dielectric). In metal/roughness, base colour also holds metal F0. |
| F0 | Fresnel reflectance at normal incidence. Dielectrics 0.02-0.05 linear, metals 0.5-1.0. |
| Dielectric / insulator | Non-metal. Diffuse + weak, uncoloured specular. |
| Conductor | Metal. No diffuse, tinted specular 70-100%. |
| Metallic map | Linear mask, 0 = dielectric, 1 = raw metal. Binary except thin dielectric layers. |
| Roughness / glossiness | Microsurface irregularity, 0 = smooth (roughness). Glossiness = 1 − roughness. |
| Strict / tolerant range | 50-240 vs 30-240 sRGB for dielectric base colour (Substance). |
| PBR-safe colour | Base colour inside the dielectric range. Substance's PBR Safe Color node clamps it. |
| Micro-occlusion | Small cavity darkening allowed in base colour. Must stay within range. |
| White/black fringe | Interpolation artifact at metal/dielectric borders in metal-rough / spec-gloss. |
| Texel density | Texture pixels per world metre (px/m). Linear measure = sqrt(px² / m²). |
| sRGB vs linear map | Colour maps are gamma-encoded. Data maps (roughness, metallic, normal, AO, height) are not. |

## Relations to other work
- Builds on Disney's principled BRDF (Burley 2012) and Karis's UE4 "Real Shading" (2013), the source of the metallic/roughness parameterisation and the 0.04 default.
- Lagarde & de Rousiers "Moving Frostbite to PBR" (2014) holds the same ranges and grew from the DONTNOD work.
- glTF 2.0 `pbrMetallicRoughness` packs roughness = G and metallic = B, linear, with a base colour in sRGB. Godot's StandardMaterial3D follows the same model (ORM: R = AO, G = roughness, B = metallic). Godot uses OpenGL-style normal maps.
- **Other game2 notes:**
  - `vlmaterial.md` and `textured-mesh-qa.md` compare renders.
  - This note supplies the texture-space plausibility gates that should run before any render metric.

## Practical takeaways for builders
- **Dielectric base colour:**
  - Gate on **30-240 sRGB** (tolerant) and report 50-240 (strict) as a warning.
  - Allow per-class exceptions for materials measured below 50: rubber/tyre ≈ 42-53, charcoal 39, fresh asphalt 58, black paint 56.
- **Metal base colour:** gate on **≥ 180 sRGB** (Substance) or **≥ 186** (DONTNOD/Unity), wherever metallic ≥ 0.92 (235/255).
- **Metallic grey zone:** keep metallic **0 or 1**. Grey only under dirt or dust, and then base reflectance drops proportionally.
- **Treat as dielectric:** painted, rusted and galvanised-weathered metal. Metallic = 0, F0 4%.
- **Lighting:** never bake lighting or AO into base colour. Ship AO as its own channel.
- **Colour spaces:** import base colour as sRGB and roughness/metallic/normal/AO/height as linear (non-colour). A data map decoded as sRGB shifts roughness 0.5 → 0.21.
- **Normal maps:** use the OpenGL (+Y) variant for Godot/glTF. Flip G on DirectX maps.
- **Texel density:** pick one per camera (512 px/m third person, 1024 px/m first person) and hold assets within ~0.5-2× of it.
- **Texture sizes:** 512-2048 px, power of two.
- **Edge fringe:** fight it with higher resolution or texel density at metal/paint borders, or by keeping metal islands separate in UV space.
- **Specular anti-aliasing:** raise roughness in lower mips from normal-map variance (Lagarde 2011; Toksvig).

## Common mistakes (compiled from Part 2 sections, Unity "Making believable visuals", Lagarde 2011)
1. Lighting, shadows or AO painted into base colour.
2. Dielectric base colour darker than 30/50 sRGB or brighter than 240/243 sRGB.
3. Raw metal base colour too dark (< 180 sRGB), e.g. "dark steel" painted as grey 100 with metallic 1.
4. Painted, rusted or oxidised metal marked metallic.
5. Grey metallic used as a "semi-shiny" slider, without lowering base reflectance.
6. Data maps (roughness, metallic, normal) imported as sRGB, or colour maps imported as linear.
7. Wrong normal-map handedness (DirectX map in an OpenGL engine). Bumps read as dents.
8. Spec/gloss only: specular outside 40-75 sRGB for dielectrics, or white diffuse + white specular (breaks energy conservation).
9. Base colour contrast as high as an old-style diffuse map.
10. Low resolution or texel density at metal/dielectric borders, making the white fringe visible.
11. Height map with high-frequency detail meant for the normal map.

## Notable quotes
- "Base color should be devoid of lighting information with the exception of micro-occlusion." (Part 2, Base Color)
- "Dark values should not be lower than 30 sRGB (tolerant range) to 50 sRGB (strict range)." (Part 2, Base Color)
- "If metal map has values lower than 235 sRGB, then the reflectance value needs to be lowered in the base color map." (Part 2, Metallic)
- "Metal that is oxidized needs to be treated as dielectric." (Part 2, Corroded or dielectric layer)
- "Roughness is a highly subjective area." (Part 2, Roughness)
- "The document resolution and texel density have a direct impact on the visibility of edge artifacts." (Part 2, Resolution and Texel Density)
- "AO only affects the diffuse contribution and should not occlude the specular contribution." (Part 2, Ambient Occlusion)
- "Try to avoid using a metal value between 0 and 1 when creating plausible materials." (Unity, Making believable visuals)
- "Pure, unweathered surfaces are rare and will be either 0.0 or 1.0. Rust is not a conductor." (Filament chart)

## Source map
| Topic | Source / section heading |
|---|---|
| Light, IOR, microfacets, energy conservation | PBR Guide Part 1: "Light Rays" … "Energy Conservation" |
| F0 ranges, metals vs non-metals | Part 1: "Fresnel Effect", "F0", "Conductors and Insulators", "Metals", "Non-Metals" |
| sRGB vs linear map list | Part 1: "Linear Space Rendering" |
| Base colour ranges | Part 2: "Base Color (RGB – sRGB) / Creation Guidelines" |
| 0.04 and specularLevel | Part 2: "Dielectric F0" |
| Metallic binary, 235 sRGB | Part 2: "Metallic", "Raw Metal", "Corroded or dielectric layer" |
| Roughness | Part 2: "Roughness (Grayscale - Linear)" |
| Fringe artifacts, resolution | Part 2: "Resolution and Texel Density" (both workflows) |
| Spec/gloss values | Part 2: "Diffuse", "Specular", "Glossiness" |
| AO, height, normal | Part 2: "Maps Common To Both Workflows" |
| Validators | Part 2: "Substance PBR Utilities"; Appendix "Charts" |
| 50-243 / 186-255, roughness remap, porosity | DONTNOD chart post: "BaseColor", "Metallic", "Roughness", "Porosity", "Reflectance" |
| Albedo and F0 tables | Lagarde 2011: "Diffuse color", "Specular color", "Normal and gloss" |
| Validator constants, swatches | UnityMetaPass.cginc; SceneView.cs (2019.4) `CreateAlbedoSwatchData` |
| Asset auditor defaults and formulas | gltf-asset-auditor `src/Schema.ts` `getRecommended()`, `Image.ts`, `Model.ts`, `Primitive.ts`, `Auditor.ts` |
| Measured albedo | api.physicallybased.info/v2/materials; Filament chart; ColorChecker |
