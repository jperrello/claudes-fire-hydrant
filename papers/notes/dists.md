---
slug: dists
title: "Image Quality Assessment: Unifying Structure and Texture Similarity"
authors: Keyan Ding, Kede Ma, Shiqi Wang (City University of Hong Kong), Eero P. Simoncelli (Flatiron Institute / NYU)
venue_year: IEEE Transactions on Pattern Analysis and Machine Intelligence (TPAMI); arXiv:2004.07728v3 (cs.CV), 16 Dec 2020
pages: 14
tags: [image-quality-assessment, full-reference-iqa, texture-similarity, perceptual-metric, vgg16, ssim, texture-resampling, geometric-invariance, texture-classification, texture-retrieval, dists]
one_line: DISTS is a full-reference image quality metric built on an aliasing-free, injective VGG16 representation that compares global channel means ("texture") and global channel correlations ("structure") at six stages. Its weights are fit to human ratings and to make two crops of the same texture score as near-identical, so it tolerates texture resampling.
---

# Image Quality Assessment: Unifying Structure and Texture Similarity (DISTS)

> **TL;DR:** Classic IQA metrics such as PSNR, SSIM and LPIPS compare images point by point. They therefore call a resampled patch of the same grass *worse* than a JPEG-damaged copy, which humans disagree with (Fig. 1, p. 2). DISTS (Deep Image Structure and Texture Similarity) works as follows:
> - It changes VGG16 in two ways: max pooling becomes Hanning-weighted ℓ2 pooling, and the raw image is added as a "zeroth" stage, which makes the mapping injective.
> - For every channel at 6 stages it computes an SSIM-like **texture term** from global means and a **structure term** from global covariance.
> - It sums the terms with learned positive weights α, β. These are fit to KADID-10k human scores and to minimize the distance between two crops of the same DTD texture (pp. 3–7).
>
> Results:
> - It is competitive on LIVE/CSIQ/TID2013, with SRCC 0.954/0.929/0.830 (p. 7).
> - It matches LPIPS on BAPPS 2AFC (0.689 vs 0.692) without training on BAPPS (p. 9).
> - It is far better on texture quality: SynTEX SRCC 0.923 and TQD SRCC 0.910, vs ≤0.820 for every other method (p. 9).
> - It is robust to small shift, rotation and dilation, with LIVE-Aug total SRCC 0.928 (p. 11).
> - √D is a proper metric (Lemma 1, p. 5).

## Key facts
- **Problem:** full-reference IQA metrics assume pixel alignment. Two samples of one texture differ "substantially in the precise arrangement of their features, while appearing nearly the same to a human observer" (p. 1).
- **Claim:** "the first full-reference IQA method that is insensitive to resampling of visual textures" (p. 1).
- **Backbone:** VGG16 pre-trained on ImageNet, with the convolution kernels fixed. Only {α, β} are learned (pp. 3, 5, 7).
- **Representation:**
  - 6 stages: raw image plus conv1_2, conv2_2, conv3_3, conv4_3 and conv5_3.
  - Channel counts are 3, 64, 128, 256, 512 and 512 (Fig. 6, p. 6), for a total of 1,475 channels.
  - The spatial means of those channels, **1,475 statistics**, are enough to synthesize a texture of similar appearance (p. 4).
- **Pooling:** weighted ℓ2 pooling $P(x)=\sqrt{g*(x\odot x)}$ with a **5×5 Hanning window**, stride 2 (pp. 3, 7).
- **Constants:** c1 = c2 = 10⁻⁶. Inputs are rescaled so that the smaller side is **256 px**. Texture patches are **256×256×3** (p. 7).
- **Training:**
  - Data: KADID-10k (81 references × 25 distortion types × 5 levels) plus DTD (5,640 images, 47 categories × 120).
  - Settings: λ = 1, Adam, batch 32, lr 1e-4 halved every 1K iterations, 5K iterations.
  - Cost: about 1 h on a GTX 2080. Zeroth-stage weights are projected onto [0.02, 1] (pp. 6–7).
- **Metric property:** $d=\sqrt{D}$ is non-negative, symmetric, satisfies the triangle inequality and has a unique minimum (p. 5).
- **No spatial quality map:** DISTS uses global statistics, so it "does not provide a spatial map of quality" (p. 6).
- **Code:** https://github.com/dingkeyan93/DISTS (p. 1).

## Problem & motivation
- MSE has been the standard for more than 50 years despite poor correlation with perception (p. 1).
- SSIM and similar metrics need alignment and are "highly sensitive to differences between images of the same texture (e.g., two different cropped regions of the same bed of pebbles)" (p. 1).
- Fig. 1 (p. 2) tests one case: a grass image (a), its JPEG version (b) and a resampled patch of the same grass (c).
  - PSNR, SSIM, FSIM, VIF, GMSD, DeepIQA, PieAPP and LPIPS all rank (b) above (c), which disagrees with human ratings.
  - DISTS ranks them correctly.
- Data-driven IQA tends to overfit because human-rated databases are "insufficiently rich to constrain the large number of model parameters" (p. 2).
- Texture features that are simple response amplitudes and variances (Gabor, LBP) classify textures well. However, they "are not well correlated with human perceptual ratings of texture similarity" (p. 2).
- Motivating application: a compression engine that "statistically synthesizes texture regions rather than trying to exactly re-create the pixels" (p. 1).

## Core contributions
1. **An aliasing-free, injective variant of VGG16.**
   - ℓ2 pooling replaces max pooling. Max pooling introduces aliasing (pp. 3, 11).
   - The input image is included as stage 0. This guarantees injectivity and therefore a unique minimum (p. 3).
2. **A texture model using channel means only.** 1,475 spatial means of VGG feature maps are a sufficient texture parametrization for synthesis. In complexity it sits between Portilla–Simoncelli (710 parameters) and Gatys (~306K) (p. 4, Fig. 4).
3. **The DISTS distance.** It combines SSIM-like texture terms (means) and structure terms (global correlation) per channel. Weights are learned jointly for human quality and for texture-resampling invariance (pp. 4–6).
4. **A proof that √DISTS is a metric** (Lemma 1, pp. 5–6).
5. **TQD**, a new texture quality database: 10 textures × 15 images, ranked by 10 subjects (p. 8).
6. **Evaluation:**
   - Quality prediction (Tables 1–2) and texture similarity (Table 3).
   - Texture classification and retrieval (Table 4) and geometric invariance (Table 5).
   - An ablation from LPIPS to DISTS (Table 6) (pp. 7–13).

## Method

### Initial transformation (pp. 2–3)
- $f:\mathbb{R}^n\to\mathbb{R}^r$ maps the reference $x$ and the distorted image $y$ to $\tilde x, \tilde y$, which aims at a perceptually more uniform space (p. 3).
- **ℓ2 pooling** (Eq. 1): $P(x)=\sqrt{g*(x\odot x)}$.
  - $g$ is a Hanning window that "approximately enforces the Nyquist criterion with a stride of 2". The cutoff must be below π/2 rad/sample.
  - It replaces every max-pool in VGG (p. 3).
- **Injectivity:** the input image is included as feature map stage 0 (p. 3).
  - Eq. 2: $f(x)=\{\tilde x^{(i)}_j;\ i=0,\dots,m;\ j=1,\dots,n_i\}$, with $m=5$ and $\tilde x^{(0)}=x$.
  - Eq. 3 is the same for $y$.
  - Stages: conv1_2, conv2_2, conv3_3, conv4_3, conv5_3.
- **Recovery demo** (Fig. 2, pp. 3–4): solve $y^\star=\arg\min_y D(x,y)$ from a JPEG start or a white-noise start.
  - GTI-CNN and GMSD fail from noise.
  - LPIPS leaves artifacts.
  - DISTS "successfully recovers the reference image from any initialization" (p. 3).

### Texture representation (pp. 3–4)
- Texture synthesis by matching channel means (Eq. 4): $y^\star=\arg\min_y\sum_{i,j}(\mu^{(i)}_{\tilde x_j}-\mu^{(i)}_{\tilde y_j})^2$, by gradient descent from a random initialization.
- Early layers capture intensity and color, and later layers capture shape and structure. Matching up to conv5_3 gives a visually similar texture (Fig. 3, pp. 4–5).

### Perceptual distance (pp. 4–5)
- Texture (luminance-like) term (Eq. 5):
  $$l(\tilde x^{(i)}_j,\tilde y^{(i)}_j)=\frac{2\mu^{(i)}_{\tilde x_j}\mu^{(i)}_{\tilde y_j}+c_1}{(\mu^{(i)}_{\tilde x_j})^2+(\mu^{(i)}_{\tilde y_j})^2+c_1}$$
- Structure term (Eq. 6):
  $$s(\tilde x^{(i)}_j,\tilde y^{(i)}_j)=\frac{2\sigma^{(i)}_{\tilde x_j\tilde y_j}+c_2}{(\sigma^{(i)}_{\tilde x_j})^2+(\sigma^{(i)}_{\tilde y_j})^2+c_2}$$
- The μ, σ² and σ_xy are **global** (whole-map) means, variances and covariance.
- The normalization "serve[s] to equalize the magnitudes of feature maps at different stages" (p. 5).
- DISTS (Eq. 7):
  $$D(x,y;\alpha,\beta)=1-\sum_{i=0}^{m}\sum_{j=1}^{n_i}\big(\alpha_{ij}\,l(\tilde x^{(i)}_j,\tilde y^{(i)}_j)+\beta_{ij}\,s(\tilde x^{(i)}_j,\tilde y^{(i)}_j)\big)$$
  with $\alpha_{ij},\beta_{ij}>0$ and $\sum_{i,j}(\alpha_{ij}+\beta_{ij})=1$ (p. 5).
- **Lemma 1** (Eq. 8): for non-negative feature maps (post-ReLU), $d(x,y)=\sqrt{D(x,y)}$ is a proper metric (p. 5).
  - Proof: write (Eq. 9) $d=\sqrt{\sum_{i,j}d_{ij}^2}$ with (Eq. 10) $d_{ij}=\sqrt{\alpha_{ij}(1-l)+\beta_{ij}(1-s)}$.
  - Brunet et al. [58] show $d_{ij}$ is a metric.
  - Eqs. 11–13 then give the triangle inequality via Cauchy–Schwarz (p. 6).

### Training (pp. 6–7)
- Quality term (Eq. 14): $E_1=|D(x,y;\alpha,\beta)-q(y)|$, where $q$ is the normalized human score (KADID-10k).
- Texture-invariance term (Eq. 15): $E_2(z)=D(z_1,z_2;\alpha,\beta)$, where $z_1, z_2$ are two patches from the same DTD texture image.
- Objective (Eq. 16): $E=\frac{1}{|Q|}\sum_{x,y\in Q}E_1+\lambda\frac{1}{|T|}\sum_{z\in T}E_2$, with λ = 1 (p. 7).
- Settings: Adam, batch 32, lr 1e-4 halved every 1K iterations, 5K iterations. Zeroth-stage weights are projected to [0.02, 1] after each step. 5×5 Hanning window. c1 = c2 = 1e-6. Smaller side rescaled to 256. Patches 256×256×3 (p. 7).
- **Learned weight balance:** "to reach a reasonable level of texture invariance, the learned $\sum_{i,j}\alpha_{ij}$ should be larger than $\sum_{i,j}\beta_{ij}$". In other words, the texture term dominates (p. 12).
- The numerical α/β values are not printed in the paper; they ship with the code.

### Evaluation protocol formulas
- Four-parameter logistic before PLCC (Eq. 17): $\hat D=(\eta_1-\eta_2)/(1+\exp(-(D-\eta_3)/|\eta_4|))+\eta_2$ (p. 7).
- BAPPS 2AFC score: $p\hat p+(1-p)(1-\hat p)$. Here $p$ is the human fraction preferring an image and $\hat p\in\{0,1\}$ is the model's choice (p. 8).
- Reciprocal rank fusion of subject rankings (Eq. 18): $r(x)=\sum_{k=1}^K\frac{1}{\gamma+r_k(x)}$. The paper does not give a value for γ (p. 9).
- mAP for retrieval (Eq. 19): $\mathrm{mAP}=\frac1Q\sum_{q=1}^Q\big(\frac1K\sum_{k=1}^K P(k)\,\mathrm{rel}(k)\big)$ (p. 9).

### Connections (pp. 6–7)
- **SSIM / MS-SSIM / CW-SSIM:** DISTS is multi-scale like MS-SSIM, and calibrates cross-scale weights on human-rated natural images.
- **Adaptive linear system framework:** DISTS is an "adaptive nonlinear system". Structure comparison catches structural distortions and texture comparison catches non-structural ones.
- **Style/content (Gatys):** Gram-plus-MSE losses are redundant and lack a unique minimum.
- **Restoration losses** (weighted ℓp on VGG features) do not reach this texture invariance.

## Experiments & results

**Table 1: standard IQA databases, trained on KADID and tested cross-dataset (p. 7)**

| Method | LIVE PLCC | LIVE SRCC | LIVE KRCC | CSIQ PLCC | CSIQ SRCC | CSIQ KRCC | TID2013 PLCC | TID2013 SRCC | TID2013 KRCC |
|---|---|---|---|---|---|---|---|---|---|
| PSNR | 0.865 | 0.873 | 0.680 | 0.819 | 0.810 | 0.601 | 0.677 | 0.687 | 0.496 |
| SSIM | 0.937 | 0.948 | 0.796 | 0.852 | 0.865 | 0.680 | 0.777 | 0.727 | 0.545 |
| MS-SSIM | 0.940 | 0.951 | 0.805 | 0.889 | 0.906 | 0.730 | 0.830 | 0.786 | 0.605 |
| VSI | 0.948 | 0.952 | 0.806 | 0.928 | 0.942 | 0.786 | 0.900 | 0.897 | 0.718 |
| MAD | 0.968 | 0.967 | 0.842 | 0.950 | 0.947 | 0.797 | 0.827 | 0.781 | 0.604 |
| VIF | 0.960 | 0.964 | 0.828 | 0.913 | 0.911 | 0.743 | 0.771 | 0.677 | 0.518 |
| FSIMc | 0.961 | 0.965 | 0.836 | 0.919 | 0.931 | 0.769 | 0.877 | 0.851 | 0.667 |
| NLPD | 0.932 | 0.937 | 0.778 | 0.923 | 0.932 | 0.769 | 0.839 | 0.800 | 0.625 |
| GMSD | 0.957 | 0.960 | 0.827 | 0.945 | 0.950 | 0.804 | 0.855 | 0.804 | 0.634 |
| DeepIQA | 0.940 | 0.947 | 0.791 | 0.901 | 0.909 | 0.732 | 0.834 | 0.831 | 0.631 |
| PieAPP | 0.908 | 0.919 | 0.750 | 0.877 | 0.892 | 0.715 | 0.859 | 0.876 | 0.683 |
| LPIPS | 0.934 | 0.932 | 0.765 | 0.896 | 0.876 | 0.689 | 0.749 | 0.670 | 0.497 |
| **DISTS** | 0.954 | 0.954 | 0.811 | 0.928 | 0.929 | 0.767 | 0.855 | 0.830 | 0.639 |

- The overall best scores come from MAD, FSIMc and GMSD. The authors warn that these three databases have been reused for years, which risks over-adaptation (p. 7).
- On TID2013, "DISTS is nearly linear in MOS" (Fig. 7, pp. 7–8).

**Table 2: BAPPS 2AFC; DISTS was not trained on BAPPS, LPIPS was (p. 9)**

| Method | Traditional | CNN-based | Synthetic all | Super-res | Video deblur | Colorization | Frame interp. | Real-world all | All |
|---|---|---|---|---|---|---|---|---|---|
| Human | 0.808 | 0.844 | 0.826 | 0.734 | 0.671 | 0.688 | 0.686 | 0.695 | 0.739 |
| PSNR | 0.573 | 0.801 | 0.687 | 0.642 | 0.590 | 0.624 | 0.543 | 0.614 | 0.633 |
| SSIM | 0.605 | 0.806 | 0.705 | 0.647 | 0.589 | 0.624 | 0.573 | 0.617 | 0.640 |
| MS-SSIM | 0.585 | 0.768 | 0.676 | 0.638 | 0.589 | 0.524 | 0.572 | 0.596 | 0.617 |
| VSI | 0.630 | 0.818 | 0.724 | 0.668 | 0.592 | 0.597 | 0.568 | 0.622 | 0.648 |
| MAD | 0.598 | 0.770 | 0.684 | 0.655 | 0.593 | 0.490 | 0.581 | 0.599 | 0.621 |
| VIF | 0.556 | 0.744 | 0.650 | 0.651 | 0.594 | 0.515 | 0.597 | 0.603 | 0.615 |
| FSIMc | 0.627 | 0.794 | 0.710 | 0.660 | 0.590 | 0.573 | 0.581 | 0.615 | 0.640 |
| NLPD | 0.550 | 0.764 | 0.657 | 0.655 | 0.584 | 0.528 | 0.552 | 0.600 | 0.615 |
| GMSD | 0.609 | 0.772 | 0.690 | 0.677 | 0.594 | 0.517 | 0.575 | 0.613 | 0.633 |
| DeepIQA | 0.703 | 0.794 | 0.748 | 0.660 | 0.582 | 0.585 | 0.598 | 0.615 | 0.650 |
| PieAPP | 0.727 | 0.770 | 0.746 | 0.684 | 0.585 | 0.594 | 0.598 | 0.627 | 0.659 |
| LPIPS | 0.760 | 0.828 | 0.794 | 0.705 | 0.605 | 0.625 | 0.630 | 0.641 | 0.692 |
| **DISTS** | 0.772 | 0.822 | 0.797 | 0.710 | 0.600 | 0.627 | 0.625 | 0.651 | 0.689 |

**Table 3: texture quality databases (p. 9)**

- **SynTEX:** 21 reference textures, 105 synthesized versions from 5 synthesis algorithms (p. 8).
- **TQD** (new, pp. 8–9):
  - 10 Pixabay textures, 15 images per set.
  - Each set has 7 synthetic distortions (AWGN, Gaussian blur, JPEG, JPEG2000, pink noise, chromatic aberration, color quantization), one random level of 3 each.
  - It also has 4 synthesis outputs: Portilla–Simoncelli, Efros–Leung, Gatys and Snelgrove.
  - It has 4 random **crops of the original** as the "high-quality" images.
  - 10 subjects ranked the images by similarity to the reference at 32 px/degree. Rankings were fused with RRF (Eq. 18).
  - Correlations are computed within each texture and then averaged.

| Method | SynTEX PLCC | SynTEX SRCC | SynTEX KRCC | TQD PLCC | TQD SRCC | TQD KRCC |
|---|---|---|---|---|---|---|
| SSIM | 0.619 | 0.620 | 0.446 | 0.330 | 0.307 | 0.185 |
| CW-SSIM | 0.532 | 0.497 | 0.335 | 0.344 | 0.325 | 0.238 |
| DeepIQA | 0.550 | 0.512 | 0.354 | 0.458 | 0.444 | 0.323 |
| PieAPP | 0.719 | 0.715 | 0.532 | 0.721 | 0.718 | 0.556 |
| LPIPS | 0.674 | 0.663 | 0.478 | 0.402 | 0.392 | 0.301 |
| STSIM | 0.650 | 0.643 | 0.469 | 0.422 | 0.408 | 0.315 |
| NPTSM | 0.505 | 0.496 | 0.361 | 0.678 | 0.679 | 0.547 |
| IGSTQA | 0.816 | 0.820 | 0.621 | 0.804 | 0.802 | 0.651 |
| **DISTS** | 0.901 | 0.923 | 0.759 | 0.903 | 0.910 | 0.785 |

- In Fig. 8 (p. 10), DISTS "gives high rankings to resampled images and low rankings to images suffering from visible distortions".

**Table 4: Brodatz texture classification (k-NN) and retrieval (mAP) (p. 11)**

- Setup: 112 textures. Each is cut into 9 non-overlapping 256×256 patches: 5 train, 2 val, 2 test. Retrieval uses 3 queries per texture to retrieve the other 6 (p. 9).

| Method | Class. CBT | Class. GBT | mAP CBT | mAP GBT |
|---|---|---|---|---|
| SSIM | 0.397 | 0.210 | 0.371 | 0.145 |
| CW-SSIM | - | 0.424 | - | 0.351 |
| DeepIQA | 0.388 | 0.308 | 0.389 | 0.293 |
| PieAPP | 0.173 | 0.115 | 0.257 | 0.153 |
| LPIPS | 0.960 | 0.861 | 0.951 | 0.839 |
| STSIM | - | 0.708 | - | 0.632 |
| NPTSM | - | 0.895 | - | 0.837 |
| IGSTQA | - | 0.862 | - | 0.798 |
| SIFT (BoW) | 0.924 | 0.928 | 0.859 | 0.865 |
| **DISTS** | 0.995 | 0.968 | 0.988 | 0.951 |

- Errors come mostly from inhomogeneous textures. GBT is lower than CBT, which indicates that "the importance of color information" (pp. 9–10).
- **ALOT** (250 surfaces, 100 viewing/illumination conditions; k-NN with k = 100 on 20%): DISTS reaches **0.926** without training.
  - That is below a hand-crafted SVM (0.959) and a CNN method (0.993).
  - The errors come from the same surface looking different under other lighting or viewpoint (p. 10).
- **Fig. 10, ALOT "soil"** (same surface, different light/view vs reference): D = 0.173, 0.255, 0.398 and 0.427 (p. 12).

**Table 5: SRCC on LIVE augmented with geometric transforms (p. 11)**

- Transforms: shift 5% horizontal, rotation 3° clockwise, dilation 1.05, and all combined. This gives (4+1)×779 pairs (p. 11).

| Method | Translation | Rotation | Dilation | Mixed | Total |
|---|---|---|---|---|---|
| PSNR | 0.159 | 0.153 | 0.152 | 0.146 | 0.195 |
| SSIM | 0.171 | 0.168 | 0.177 | 0.166 | 0.190 |
| MS-SSIM | 0.165 | 0.174 | 0.198 | 0.174 | 0.177 |
| CW-SSIM | 0.207 | 0.312 | 0.364 | 0.219 | 0.194 |
| VSI | 0.282 | 0.360 | 0.372 | 0.297 | 0.309 |
| MAD | 0.354 | 0.630 | 0.587 | 0.453 | 0.327 |
| VIF | 0.296 | 0.433 | 0.522 | 0.387 | 0.294 |
| FSIMc | 0.380 | 0.396 | 0.408 | 0.365 | 0.339 |
| NLPD | 0.062 | 0.074 | 0.083 | 0.066 | 0.112 |
| GMSD | 0.252 | 0.299 | 0.303 | 0.247 | 0.288 |
| DeepIQA | 0.822 | 0.919 | 0.918 | 0.881 | 0.859 |
| PieAPP | 0.850 | 0.903 | 0.902 | 0.879 | 0.874 |
| LPIPS | 0.811 | 0.908 | 0.893 | 0.861 | 0.779 |
| GTI-CNN | 0.864 | 0.906 | 0.904 | 0.890 | 0.875 |
| **DISTS** | 0.948 | 0.939 | 0.946 | 0.937 | 0.928 |

- The authors attribute the robustness to ℓ2 pooling, global measurements and texture-resampling training (p. 11).
- **Fig. 11 (SSIM↑ / DISTS↓, p. 12):**

| Image | SSIM | DISTS |
|---|---|---|
| Shift 5% | 0.486 | 0.057 |
| Dilate 1.05 | 0.482 | 0.063 |
| Rotate 3° | 0.493 | 0.064 |
| Cloud movement | 0.630 | 0.069 |
| Gaussian noise | 0.539 | 0.161 |
| Gaussian blur | 0.637 | 0.329 |
| JPEG | 0.705 | 0.270 |
| JPEG2000 | 0.730 | 0.284 |

**Table 6: ablation from LPIPS to DISTS, all trained on KADID (p. 13)**

| Model | LIVE PLCC/SRCC/KRCC | TID2013 | SynTEX | TQD | LIVE Aug |
|---|---|---|---|---|---|
| (a) LPIPS | .934/.936/.769 | .850/.824/.626 | .591/.589/.452 | .403/.401/.302 | .801/.793/.629 |
| (b) a + ℓ2 pooling | .937/.938/.770 | .851/.824/.626 | .594/.592/.459 | .410/.406/.305 | .807/.802/.633 |
| (c) b + input image | .935/.935/.768 | .851/.825/.627 | .582/.581/.449 | .410/.409/.303 | .795/.789/.625 |
| (d) c + local SSIM (11×11) | .950/.951/.797 | .853/.828/.631 | .738/.744/.602 | .664/.667/.559 | .798/.790/.626 |
| (e) c + global SSIM | .955/.957/.816 | .859/.835/.641 | .868/.877/.739 | .780/.795/.698 | .899/.881/.724 |
| (f) c + E2 | .934/.935/.768 | .791/.776/.608 | .780/.782/.630 | .680/.685/.588 | .830/.823/.655 |
| (g) d + E2 | .929/.931/.766 | .801/.783/.615 | .774/.778/.625 | .672/.678/.579 | .820/.816/.649 |
| (h) e + E2 = DISTS | .954/.954/.811 | .855/.830/.639 | .901/.923/.759 | .903/.910/.785 | .931/.928/.762 |

Conclusions drawn from the ablation (pp. 11–12):
- ℓ2 pooling is slightly better than max pooling.
- Adding the input image changes little, but it guarantees a unique minimum.
- **Global** SSIM-like statistics beat both Euclidean distance and **local** 11×11 SSIM, especially for texture and geometric invariance.
- Training with E2 matters for texture tasks but "slightly hurts the performance on standard IQA databases".

## Limitations
- **No local quality map**, because the statistics are global (p. 6). The authors list a local, adaptive structure/texture variant as future work (p. 12).
- **Sensitive to lighting and viewpoint.** The same surface under other illumination or view scores D up to 0.427 (Fig. 10, p. 12). ALOT accuracy is 0.926, vs 0.993 for a trained CNN (p. 10).
- **Not the top scorer on classic IQA.** MAD, FSIMc and GMSD are better on LIVE/CSIQ/TID2013 (p. 7). The E2 term slightly lowers standard IQA performance (p. 12).
- **Hard to optimize against.** DISTS is "highly non-convex (with abundant saddle points and plateaus)". Recovery from noise needs many more iterations than with SSIM. A large α is needed for texture invariance, but it slows optimization (p. 12).
- **Black box.** It is unclear which texture attributes VGG captures (p. 12).
- **Small new human dataset.** TQD has 10 subjects and 10 textures (p. 8).
- **Fixed weights.** Structure and texture are combined "linearly ... with fixed weights" instead of an adaptive choice (p. 12).

## Key terms
| Term | Definition |
|---|---|
| Full-reference IQA | Quality predicted by comparing a distorted image to a pristine reference (p. 1). |
| Texture resampling | Replacing a texture region with a different sample of the same texture, e.g. another crop (p. 2). |
| ℓ2 pooling | $\sqrt{g*(x\odot x)}$ with a Hanning blur. It is an anti-aliased replacement for max pooling (Eq. 1, p. 3). |
| Injective transform | Distinct inputs map to distinct outputs. Needed so that $D=0 \iff x=y$ (p. 3). |
| Zeroth stage | The raw RGB image, included as a feature stage (p. 3). |
| Texture term $l$ | SSIM-luminance-like comparison of global channel means (Eq. 5). |
| Structure term $s$ | SSIM-like comparison of global channel covariance, normalized by variances (Eq. 6). |
| E1 / E2 | Human-score regression loss / same-texture two-crop distance loss (Eqs. 14–15). |
| 2AFC score | Agreement of model choice with the fraction of human 2-alternative forced choices (p. 8). |
| RRF | Reciprocal rank fusion of rankings from several subjects (Eq. 18). |
| SynTEX / TQD | Texture quality databases. TQD was built for this paper (pp. 8–9). |
| LIVE Aug | LIVE with geometrically transformed references (p. 11). |

## Relations to other work
- **SSIM [3], MS-SSIM [63], CW-SSIM [25]:** DISTS borrows the SSIM functional form but applies it globally on deep features.
- **LPIPS [7]:** the closest relative, also built on VGG. DISTS adds ℓ2 pooling, the input stage, global SSIM-like terms and the E2 loss (Table 6).
- **GTI-CNN [19]:** reaches geometric invariance through augmentation and a surjective mapping, but discards structure (Fig. 2).
- **Texture models:**
  - Portilla–Simoncelli [15]: about 700 statistics of a complex wavelet pyramid.
  - Gatys [32]: about 306K Gram statistics of VGG.
  - Ustyuzhaninov [54]: random shallow CNNs.
  - Mean/variance style statistics [55]–[57].
  - DISTS uses 1,475 means.
- **Texture similarity metrics:** STSIM [29], NPTSM [69], IGSTQA [70].
- **Follow-up:** Ding et al. [80] compare IQA models as optimization objectives (arXiv:2005.01338).

## Practical takeaways for builders
- **Use global per-channel statistics, not pixel alignment**, when comparing two renders or crops of the same *material*. Pixel metrics (PSNR/SSIM/LPIPS) penalize a different but equally good crop.
- **Run a texture-invariance calibration.** Compute the distance between two crops of the *same* professional texture. That number is the noise floor; anything below it counts as "same material". This is the E2 idea used as a sanity check.
- **Use anti-aliased downsampling** (Hanning-blurred ℓ2 pooling) in any multi-scale feature pyramid. It makes the measure robust to small shifts and scale changes.
- **Include the raw image** as one stage so that colour and luminance differences are never invisible.
- **Calibrate against humans with a logistic fit** (Eq. 17) and report SRCC/KRCC. For pairwise human data, use the 2AFC agreement score.
- **Hold lighting and view fixed.** The metric is not invariant to illumination or viewpoint changes (Fig. 10).
- **Use the Fig. 11 scale anchors** at 256 px: imperceptible geometric shifts are about 0.06, visible noise about 0.16, and JPEG or blur about 0.27–0.33.

## Notable quotes
- "Relative to human observers, these measures are overly sensitive to resampling of texture regions (e.g., replacing one patch of grass with another)." (p. 1)
- "We present the first full-reference IQA method that is insensitive to resampling of visual textures." (p. 1)
- "an even more reduced set, containing only the spatial means of the feature maps (a total of 1, 475 statistics), provides an effective parametric model for visual textures." (p. 4)
- "unlike SSIM and its variants, DISTS is based on global spatial statistics, and thus does not provide a spatial map of quality." (p. 6)
- "to reach a reasonable level of texture invariance, the learned ∑αij should be larger than ∑βij, hindering optimization." (p. 12)

## Source map
| Section | PDF pages |
|---|---|
| Abstract, Introduction | 1–2 |
| Fig. 1 (grass example) | 2 |
| 1 Background | 2 |
| 2.1 Initial transformation (Eqs. 1–3), Fig. 2 | 2–4 |
| 2.2 Texture representation (Eq. 4), Figs. 3–4 | 3–5 |
| 2.3 Perceptual distance (Eqs. 5–13), Lemma 1, Figs. 5–6 | 4–6 |
| 2.4 Model training (Eqs. 14–16) | 6 |
| 2.5 Connections to other IQA methods | 6–7 |
| 3.1 Implementation details | 7 |
| 3.2 Quality prediction (Table 1, Eq. 17, Fig. 7, Table 2) | 7–9 |
| 3.3 Texture similarity (Table 3, TQD, Eq. 18, Fig. 8) | 8–10 |
| 3.4 Texture classification/retrieval (Eq. 19, Table 4, Figs. 9–10) | 9–12 |
| 3.5 Geometric invariance (Table 5, Fig. 11) | 10–12 |
| 3.6 Ablation (Table 6) | 11–13 |
| 4 Conclusions | 12–13 |
| References | 13–14 |
