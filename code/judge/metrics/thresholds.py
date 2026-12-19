"""C23 J1 thresholds: the ONE table every check reads. Change numbers here only, with a citation.

Citations: `paper_x.md` = swarm/reference/m-judge/paper_x.md (page numbers inside refer to the source PDF).
OURS = a game2 choice that no source gives; keep it labelled.
"""

# ---- albedo validity (paper_pbr-guide.md, checks A1-A4, M1-M4) ---------------------------------------
METAL_MIN = 235 / 255          # metallic >= 235/255 = metal texel (pbr-guide: SP "raw metal 235-255")
DIELECTRIC_MAX = 0.1           # metallic <= 0.1 = dielectric texel (pbr-guide helpers)
ALBEDO_FAIL_LO = 30            # sRGB of dielectric luminance, FAIL below (pbr-guide A1, SP tolerant)
ALBEDO_WARN_LO = 50            # WARN below (pbr-guide A2, SP strict / DONTNOD / Unity)
ALBEDO_FAIL_HI = 240           # FAIL above (pbr-guide A3, SP)
ALBEDO_OUT_FRAC = 0.01         # FAIL only when > 1 % of texels are out of range (pbr-guide "Pass/fail (OURS)")
METAL_MEAN_LIN_MIN = 0.45      # metal texels mean linear M3 >= 0.45 (pbr-guide M1, Unity validator)
METAL_Y_WARN_SRGB = 186        # WARN below 186 sRGB luminance (pbr-guide M1, DONTNOD)
GREY_METAL_MAX = 0.05          # grey metallic texels (0.1 < m < 0.92) <= 5 % (pbr-guide M2, OURS number)
GREY_LO, GREY_HI = 0.1, 0.92
DIELECTRIC_CLASS_METAL_MAX = 0.05   # painted / rusted classes: mean metallic < 0.05 (pbr-guide M4; SP, Filament)
DIELECTRIC_CLASSES = ("painted_metal", "rusted_metal", "plastic", "rubber", "wood", "concrete", "fabric",
                      "leather", "asphalt", "ground", "stone", "brick", "roofing", "cardboard", "ceramic_tiles")
# Class floors below the 30 sRGB rule: measured value x 0.7 (pbr-guide requirement 2).
CLASS_FLOOR_LIN = {"rubber": 0.016, "asphalt": 0.03, "charred": 0.01}
# Class luminance bands, linear Y (pbr-guide requirement 5, OURS from PB / ColorChecker rows); p50 must sit in the band.
CLASS_LUM_BAND = {
    "painted_metal": (0.03, 0.80), "rusted_metal": (0.03, 0.20), "concrete": (0.15, 0.60),
    "asphalt": (0.03, 0.15), "rubber": (0.015, 0.06), "wood": (0.05, 0.45), "cardboard": (0.12, 0.35),
    "bare_metal": (0.45, 0.95),
}
REF_P50_LUM_TOL = 0.1          # our p50 within 0.1 (linear) of the reference p50 (pbr-guide requirement 5)

# ---- texel density (paper_vistexres.md R2-R4; C23) ---------------------------------------------------
DENSITY_FLOOR = 512            # albedo px/m FAIL below (C23; vistexres R3: floor ~0.5 s(1.5 m, 1440p) = 343 -> 512 OURS)
DENSITY_HERO = 1024            # hero close-up WARN below (C23; vistexres R3 ideal 686 at 1.5 m, 1440p, 70 deg)
NORMAL_DENSITY_RATIO = 0.5     # normal may sit one octave lower (vistexres R4, Table 2 p. 10)
DENSITY_P95_P5_MAX = 2.0       # spread across an asset p95/p5 <= 2 WARN (pbr-guide T2, OURS)
JUDGE_PX_PER_M = 1024          # crops for DISTS / SWD / texture statistics are resampled to this density (OURS =
                               # DENSITY_HERO), so maps of any tile size / resolution compare at one physical scale
CROP_PX = 256                  # DISTS input: 256 px short side (paper_dists.md "Input size", p. 7)
CROP_GRID = 3                  # 3 x 3 = 9 crops: noise floor needs >= 9 crops (paper_dists.md req. 3, 9)

# ---- normal energy per octave band (C23; Portilla & Simoncelli IJCV 2000 via paper_dists.md) ----------
BAND_CENTRES = [2.0 ** k for k in range(0, 12)]   # 1 .. 2048 cycles/m, one octave apart
BAND_MIN_ENERGY = 1e-7         # slope variance below this = "empty band" (OURS)
BAND_SHAPE_RATIO = 4.0         # reference-free WARN: band > 4x the log-linear fit of its neighbours = stacked
                               # layer (the "stucco" defect, code_matlib.md section 3). OURS.

# ---- roughness (C23; paper_pbr-guide.md R1 / R2) -------------------------------------------------------
ROUGH_BINS = 32                # histogram bins over perceptual-linear roughness [0, 1]
ROUGH_W_FLOOR_K = 1.5          # Wasserstein to category <= noise floor x 1.5 (C23)
ROUGH_STD_MIN_FRAC = 0.25      # std(r) >= 0.25 std(r_ref) (pbr-guide R2, OURS)

# ---- distance checks normalised by the noise floor (paper_dists.md req. 3) ----------------------------
# value = median distance (our crops vs the nearest reference's crops); floor = P90 of crop-vs-crop distances inside
# one reference scan (D90). PASS <= floor x DIST_PASS_K, WARN <= floor x DIST_WARN_K, else FAIL (OURS multipliers;
# C23 gives 1.5 for roughness).
DIST_PASS_K = 1.5
DIST_WARN_K = 3.0

# ---- scalar checks against reference P10-P90 (C23) ------------------------------------------------------
# PASS inside [P10, P90]; WARN outside by <= noise floor; FAIL outside by more than the floor.
# noise floor of a scalar = median over refs of the crop-to-crop std of that scalar (OURS).
MIN_REFS = 1                   # with fewer reference stats the check reports NO_REF
# Distribution checks (scalar P10-P90, distances, ref p50, roughness not_flat) need a distribution: with fewer than
# MIN_REFS_DIST reference scans in a category (bone, charred: no more CC0 scans exist) they report INFO "too few refs
# (n)" and J1 for that category rests on the absolute checks (PBR validity, density, unit normals, band shape).
# OURS (j1-closeout): 6 = the smallest n whose P10 / P90 are not simply the min / max of the sample.
MIN_REFS_DIST = 6

# ---- measurable octave bands (j1-closeout, adopted from the library lane's REQUEST, swarm/journal/library.md) ------
# A band centred at c cycles/m measures a map only when the map holds >= BAND_MIN_CYCLES_PER_TILE cycles of it
# (c >= 4 / tile_m: the lowest 2-6 FFT bins measure tile / capture size, the refs' noise floor there is 0 dex) and
# c <= the resolvable limit (map Nyquist, or the shared detail normal's Nyquist when the caller adds it: the
# density check owns resolution). Outside that range a band check reports INFO, not PASS / WARN / FAIL. The same
# rule filters the REFERENCE pool: a reference scan only votes on bands it resolves itself.
BAND_MIN_CYCLES_PER_TILE = 4.0

# ---- sliced Wasserstein (paper_vlmaterial.md req. 2b: 5x5 patches, scales 1, 1/2, 1/4, seed 0; it suggests 64 projections)
SWD_PATCH = 5
SWD_SCALES = (1, 2, 4)
SWD_PROJ = 32                  # OURS: 32 x 16 quantiles keeps stats JSON ~0.5 MB per material
SWD_QUANTILES = 16
SWD_SEED = 0

# ---- DISTS (paper_dists.md: c1 = c2 = 1e-6, 5x5 Hanning l2 pool, VGG16 6 stages, 256 px short side) -----
DISTS_C = 1e-6

# ---- edge wear (C22 / C23) -------------------------------------------------------------------------------
WEAR_EDGE_THRESH = 0.5         # convex-edge channel core
WEAR_EDGE_EXTENT = 0.1         # convex-edge channel full extent

# ---- monotonicity (paper_dists.md req. 5: Spearman >= 0.9 along each knob sweep) ---------------------------
SPEARMAN_MIN = 0.9

# ---- status precedence ----------------------------------------------------------------------------------
STATUS_ORDER = {"PASS": 0, "NO_REF": 1, "INFO": 1, "WARN": 2, "FAIL": 3}
