# DISTS: what the game2 judge should take from it

Source: Ding, Ma, Wang, Simoncelli, "Image Quality Assessment: Unifying Structure and Texture Similarity", TPAMI / arXiv:2004.07728v3 (2020). Full note: `site/docs/dists.md`.

## Exact formulas
- **Features.** Use VGG16 (ImageNet, frozen) at 6 stages: the raw RGB image, then conv1_2, conv2_2, conv3_3, conv4_3, conv5_3. The stages have 3/64/128/256/512/512 channels, 1,475 in total (p. 3; Fig. 6, p. 6).
- **Pooling.** Replace every max-pool with ℓ2 pooling $P(x)=\sqrt{g*(x\odot x)}$, where g is a 5×5 Hanning window with stride 2 (Eq. 1, p. 3; p. 7).
- **Per-channel terms.** μ, σ² and σ_xy are taken over the **whole** feature map, with c1 = c2 = 1e-6 (p. 7):
  - Texture: $l=\frac{2\mu_x\mu_y+c_1}{\mu_x^2+\mu_y^2+c_1}$ (Eq. 5, p. 4).
  - Structure: $s=\frac{2\sigma_{xy}+c_2}{\sigma_x^2+\sigma_y^2+c_2}$ (Eq. 6, p. 4).
- **Distance.** $D=1-\sum_{i,j}(\alpha_{ij}l_{ij}+\beta_{ij}s_{ij})$, with α, β > 0 summing to 1 (Eq. 7, p. 5). $\sqrt{D}$ is a true metric (Lemma 1, p. 5).
- **Training.** Minimize $|D-q|$ on KADID-10k plus λ = 1 × $D(z_1,z_2)$ for two 256² crops of one DTD texture (Eqs. 14–16, pp. 6–7). The learned weights satisfy Σα > Σβ, so the texture term dominates (p. 12).
- **Input size.** Rescale so the smaller side is 256 px (p. 7).

## Does it tolerate two different crops of the same material?
**Yes. This is the paper's main claim** (pp. 1, 9). Three things make it work:
- The texture term compares global channel means, so it is alignment-free by construction.
- The weights were trained to give two crops of one texture a small distance (E2, Eq. 15).
- On TQD, random crops of the original are the "high-quality" class, and DISTS ranks them at the top (Fig. 8, p. 10).

**Caveat.** The structure term s uses covariance between *co-located* features. For unaligned crops it falls toward 0 and adds a constant penalty. So D between two crops is small but **not zero**, and it must be measured as a noise floor.

**Lighting and viewpoint are not tolerated.** One soil surface photographed under different light or view scores D = 0.173–0.427 (Fig. 10, p. 12).

## Correlation with humans
| Dataset | DISTS | Best other | Page |
|---|---|---|---|
| LIVE SRCC | 0.954 | MAD 0.967 | p. 7 |
| CSIQ SRCC | 0.929 | GMSD 0.950 | p. 7 |
| TID2013 SRCC | 0.830 | VSI 0.897 | p. 7 |
| BAPPS 2AFC (all) | 0.689 | LPIPS 0.692 (human ceiling 0.739) | p. 9 |
| SynTEX SRCC | **0.923** | IGSTQA 0.820 | p. 9 |
| TQD SRCC | **0.910** | IGSTQA 0.802 | p. 9 |
| LIVE-Aug SRCC (total) | **0.928** | GTI-CNN 0.875 | p. 11 |
| Brodatz retrieval mAP (CBT) | 0.988 | LPIPS 0.951 | p. 11 |


## Implementation options
1. **Exact, with torch:** `pip install torch torchvision DISTS_pytorch`. The package ships the learned α/β, which the paper does not print.
2. **Numpy port with real weights (recommended):** export the VGG16 conv weights and α/β once to `.npz`. Run the convs as im2col matmuls with ReLU and Hanning ℓ2 pooling (scipy). Output is exact, torch is not needed at runtime, and each 256² image takes seconds.
3. **Shallow approximation without VGG:** RGB plus a Hanning-pooled pyramid of rectified oriented filters, using the same l/s terms.
   - **Lost:** the learned human calibration, the deep "shape and structure" statistics (early layers carry only intensity and colour, Fig. 3, pp. 4–5), and every correlation above.
   - Texture-similarity models of this kind score 0.408–0.679 TQD SRCC (p. 9). Use it only as a fallback.

## Concrete requirements for game2
1. **Build `assetgen/qa/dists.py` as option 2.** It computes D (Eq. 7) on 256-px-short-side crops, with a 5×5 Hanning ℓ2 pool, c1 = c2 = 1e-6, and the released α/β. Store the weights as one `.npz` and pin its SHA256 (pp. 3, 7).
2. **Report l-only and s-only sub-scores per stage**, not just D. When comparing different crops, judge mainly on the texture part $1-\sum\alpha l$, because s needs alignment (Eqs. 5–6; p. 12).
3. **Measure a noise floor per reference material.** Take ≥9 non-overlapping 256² crops of the CC0 scan, as in the Brodatz protocol (p. 9). The median pairwise D is the floor $D_0$ and the 90th percentile is $D_{90}$. Our material "matches" when its median D to the reference crops is ≤ $D_{90}$ (E2 idea, Eq. 15).
4. **Render under the same conditions.** Our material and the reference must use the identical bench: same HDRI/light, camera, exposure, UV scale and texel density. Lighting/view changes alone move D by 0.17–0.43 (Fig. 10, p. 12), which swamps quality differences.
5. **Score ladder rungs with D.** Rung 0 is another crop of the reference, as in TQD (p. 8). Require that D rises along each knob sweep (normal strength, resolution, roughness variance, bevel) with Spearman ≥ 0.9. A knob that does not move D needs its own measurement.
6. **Unit-test the port against the Fig. 11 anchors** (p. 12): 5% shift ≈ 0.06, noise 0.161, JPEG 0.270, JPEG2000 0.284, blur 0.329. These values are from one image, so expect only the same ordering and magnitude.
7. **Map D to the 0–10 or ladder scale with a fitted 4-parameter logistic** (Eq. 17, p. 7), never by hand. Fit it on the human calibration page data.
8. **Score the human calibration page with 2AFC agreement** $p\hat p+(1-p)(1-\hat p)$ (p. 8) for both DISTS and the VLM judge. Fuse rankings from several people with RRF (Eq. 18, p. 9). The paper gives no value for γ.
9. **Pick detail crops by grid, not by "most textured".** DISTS statistics are global over a crop, and inhomogeneous textures caused its errors (pp. 9–10). Use a 3×3 grid of crops per material and report the median. Flag a material whose crop-to-crop D spread exceeds the reference's spread.
10. **Use DISTS as a deterministic, order-free signal.** It is symmetric (Lemma 1, p. 5), so it needs no A/B order swap. Use it as a tie-break or prior for the Bradley-Terry fit, not as a replacement for the pairwise VLM.
11. **Do not use LPIPS/SSIM/PSNR for cross-crop comparison.** They prefer a JPEG copy over a valid resample (Fig. 1, p. 2), and their TQD SRCC is 0.307–0.392 (p. 9).
12. **Optionally retrain α/β on game2 data.** This is cheap: 5K iterations, about 1 h on GPU (p. 7). Use E1 = the human or ladder rank, and E2 = crop pairs from our CC0 scan library. Keep the zeroth-stage weights ≥ 0.02 (p. 7).

## Cited papers worth reading
IDs marked * are not given in the paper and need checking.
- *Comparison of Image Quality Models for Optimization of Image Processing Systems* (Ding et al.), 2020: arXiv 2005.01338
- LPIPS/BAPPS, *The Unreasonable Effectiveness of Deep Features as a Perceptual Metric*, 2018: arXiv 1801.03924*
- PieAPP, *Perceptual Image-Error Assessment through Pairwise Preference*, 2018: arXiv 1806.02067*. Relevant to the pairwise judge (c).
- Gatys et al., *Texture Synthesis Using CNNs*, 2015: arXiv 1505.07376*
- Portilla & Simoncelli, *Parametric Texture Model…*, IJCV 2000 (no arXiv): the torch-free texture-statistics route.
- gMAD, *Group Maximum Differentiation Competition*, TPAMI 2019: picks the most informative pairs for the human page.
