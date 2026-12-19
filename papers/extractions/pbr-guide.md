# PBR Guide + validators: extraction for the m-judge rebuild

Full note: `site/docs/pbr-guide.md`. OURS = a game2 choice, not from a source.

Sources: **SP** Substance PBR Guide Part 2; **DN** DONTNOD chart 2014; **L11** Lagarde 2011; **UV** Unity validator source; **KH** Khronos gltf-asset-auditor; **PB** physicallybased.info v2; **FI** Filament chart.

## Helpers (numpy)
```python
lin = lambda s: np.where(s<=0.04045, s/12.92, ((s+0.055)/1.055)**2.4)  # s=u8/255
Y   = lambda c: c @ [0.2126729, 0.7151522, 0.0721750]  # Rec.709, linear (UV swatch)
M3  = lambda c: c.mean(-1)                              # UV default value
V   = lambda s8: s8.max(-1)                             # KH, 8-bit sRGB
toS = lambda y: 255*np.where(y<=0.0031308, 12.92*y, 1.055*y**(1/2.4)-0.055)
metal, diel = m >= 235/255, m <= 0.1                    # m = metallic, linear
```
**Pass/fail (OURS):** FAIL when > 1% of texels are out of range (sources test every pixel; noisy scans would fail). Loosen any check that fails > 5% of CC0 references.

## Checks
| # | Check | Threshold | Source | Compute |
|---|---|---|---|---|
| A1 | Dielectric floor | ≥ 30 sRGB (0.0130 lin) | SP tolerant | `toS(Y(lin(bc[diel])))` |
| A2 | Dielectric floor, WARN | ≥ 50 sRGB (0.0319) | SP strict, DN, UV docs | same |
| A3 | Dielectric ceiling | ≤ 240 sRGB (0.871); 243 (0.896) | SP; DN/UV/KH | same |
| A4 | Default whole map | 0.012 ≤ M3(lin) ≤ 0.9, metals exempt from the floor | UV shader | `M3(lin(bc))` |
| M1 | Metal reflectance | M3(lin) ≥ 0.45; Y ≥ 180 sRGB (0.456), WARN < 186 (0.491) | UV shader; SP; DN | on `bc[metal]` |
| M2 | Metallic binariness | grey texels (0.1 < m < 0.92) ≤ 5% (OURS) | SP "usually binary", raw metal 235-255; FI; Unity | `mean(~metal & ~diel)` |
| M3 | Grey-metal coupling | on grey texels, `Y ≤ 0.45·m + Yd·(1−m)`, Yd = dielectric p99 (OURS form) | SP: lower reflectance when m < 235 | violation fraction |
| M4 | Painted/rusted = dielectric | paint/rust classes: mean m < 0.05 | SP, FI "Rust is not a conductor" | per class |
| F1 | Specular map F0 | dielectric 0.02-0.05 (40-75 sRGB), UV ≤ 0.07; gems 0.07-0.22 | SP, L11, UV | `M3(lin(spec))` |
| R1 | Roughness band | [p5−0.15, p95+0.15] of the CC0 reference for the class (OURS). No source gives per-class numbers ("highly subjective", SP) | — | `np.percentile(r,[5,50,95])` |
| R2 | Roughness not flat | std(r) ≥ 0.25·std(r_ref) (OURS) | SP "visual story" | `r.std()` |
| N1 | Normal unit length | mean `abs(‖2c−1‖ − 1)` < 0.05 (OURS) | SP: RGB = XYZ | decode |
| N2 | OpenGL +Y | corr(G−0.5, −∂h/∂v) > 0 | glTF 2.0 / Godot | needs height |
| C1 | Colour space | base colour sRGB; roughness, metallic, normal, AO, height linear | SP Part 1 | import flags (sRGB read: 0.5 → 0.216) |
| C2 | No baked AO | corr(Y(bc), AO) < 0.5 (OURS) | SP "AO… not baked" | `np.corrcoef` |
| T1 | Texel density min | ≥ 512 px/m third person; 1024 first person | Maxon presets; forums. SP/KH none | tiled: `px/metres_per_tile`; mesh: per-tri `sqrt(uvA·W·H/worldA)`, area-weighted p5 |
| T2 | Density max / spread | p95 ≤ 2× target; p95/p5 ≤ 2 (OURS) | uniform-density practice | same |
| T3 | Texture size | 512-2048, power of two | KH | header |

**Texel density units:** KH "pixelsPerMeter" is `uvArea/meshArea·W·H`, which is px²/m². Take the sqrt.

## Measured albedo
| Material | linear RGB | sRGB | Lum lin | Metal | Source |
|---|---|---|---|---|---|
| Iron | .530 .513 .494 | 192 190 187 | .515 | 1 | PB |
| Stainless steel | .669 .639 .598 | 214 209 203 | .642 | 1 | PB |
| Zinc (fresh galvanised) | .808 .844 .865 | 232 237 239 | .838 | 1 | PB |
| Aluminium | .916 .923 .924 | 245 246 246 | .922 | 1 | PB, L11 |
| Rust | .181 .057 .017 | 118 68 35 | .080 | 0 | PB |
| Red paint | .428 .037 .045 | 175 54 60 | .121 | 0 | ColorChecker #15 |
| Yellow paint | .799 .571 .014 | 231 199 31 | .579 | 0 | ColorChecker #16 |
| Olive drab paint | .089 .078 .047 | 84 79 61 | .078 | 0 | FS 595 33070 |
| Black/white acrylic | — | 56 / 227 | .03-.07 / .75-.85 | 0 | UV swatches |
| Concrete new/old | .51 | 189 / 135 | .51-.55 / .17-.30 | 0 | PB, L11 / UV |
| Asphalt fresh/worn | .043 | 58 / 97 | .042 / .12 | 0 | PB / L11 |
| Tyre / rubber | .023 | 42 / 53 | .023 / .036 | 0 | PB / FI |
| Wood | — | 135 92 60 | .131 | 0 | FI |
| Cardboard | .351 .208 .110 | 160 126 93 | .231 | 0 | PB |

**Notes on the table:**
- The paint rows are pigment patches standing in for paint. The olive drab row is a spec swatch, not a measurement.
- No measurement exists for weathered galvanised steel, raw lumber or pigmented plastic; plastic/glass are clear (F0 0.04). Use the CC0 scan for those.
- KH's 30 ≤ V ≤ 243 (max-rgb, all base-colour texels) fails raw Al/Ag: log only.
- Roughness priors are PB/FI defaults, not measured: metal 0-0.3, car paint 0, concrete 0.5, tyre 0.7, rust/brick 1.0.

## Requirements for game2
1. **Mask before measuring:** split texels by metallic into metal (m ≥ 235/255), dielectric (m ≤ 0.1) and grey. Run every albedo check per mask, never on the whole map.
2. **Dielectric albedo:**
   - FAIL A1/A3 (30-240 sRGB, Y on linear). WARN A2.
   - Rubber, tyre, asphalt, charcoal and black paint get class floors at their measured value × 0.7 (rubber ≈ 0.016 lin).
3. **Metal reflectance:** FAIL M1 at `M3(lin) < 0.45`. WARN below 186 sRGB.
4. **Metallic:** FAIL when grey texels exceed 5% (M2). `paint*`, `rust_metal` and `charred` need mean m < 0.05 (M4).
5. **Class bands (Lum lin, OURS):**
   - Paint 0.03-0.80
   - Rust 0.03-0.20
   - Concrete 0.15-0.60
   - Asphalt 0.03-0.15
   - Rubber 0.015-0.06
   - Wood 0.05-0.45
   - Cardboard 0.12-0.35
   - Steel and galvanised 0.45-0.95
   
   Our p50 must also sit within 0.1 of the CC0 reference's p50.
6. **Roughness is judged against the reference only (R1/R2).** Invent no absolute values.
7. **Decode data maps linearly** (`/255`, no sRGB curve). Assert Godot imports them as non-colour (C1).
8. **Normals:** take ambientCG `_NormalGL` and Poly Haven `nor_gl`. Run N1 on every normal map.
9. **Texel density:** `SURFACE_PX / metres_per_tile` is below 512 px/m today for rock (171), rock_strata (128), asphalt_cracked (256), asphalt/concrete/dirt/grass_dry (341). Set a per-camera target (OURS 512), run T1-T2 on GLB UVs.
10. **Texture sizes (T3):** power of two, 512-2048 px, except the declared `_hd` sets.
11. **Log KH `V`, UV `M3` and `Y` side by side;** run these gates before render metrics (DISTS, SWD) and cap the material score on any FAIL.
