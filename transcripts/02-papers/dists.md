# Paper: DISTS (image quality assessment)

## User / orchestrator

You are a paper-analysis lane in the game2 swarm (repo game2). Read ONE paper completely and extract everything usable.

PAPER: game2\papers\3D papers after dec 18\Image Quality Assessment.pdf   SLUG: choose a short kebab-case slug from the paper's real title (it is probably DISTS, "Image Quality Assessment: Unifying Structure and Texture Similarity", Ding et al. 2020; verify from page 1).

How: use the Read tool on the PDF with `pages` (max 20 pages per call) until you have read EVERY page including appendices, tables, equations and figure captions. Do not skim.

Write two files (only these; touch nothing else):
1. `site/docs/<SLUG>.md`: a full paper note in the exact format of `site/docs/3dcodeverse.md` (read it first for format): YAML frontmatter (slug, title, authors, venue_year, pages, tags, one_line), TL;DR, Key facts, Problem & motivation, Core contributions, Method (all equations), Experiments & results (all numbers, tables transcribed), Limitations, Key terms, Relations to other work, Practical takeaways for builders, Notable quotes, Source map. Every claim carries a page number (p. N). Quote exactly; never invent numbers.
2. `swarm/reference/m-judge/paper_<SLUG>.md`: the implementation extraction for game2, ≤ 1200 words. Context for this: game2 builds 3D game assets as Blender Python code and is rebuilding its asset-quality JUDGE. Known problems with the old judge: a vision-LLM critic compares our render with a professional CC0 reference in blind A/B, picks the reference 100% of the time (no gradient), its 0-10 absolute scores drift, A/B shown in one order only, no calibration against humans, a single "most textured" detail crop, references were mismatched objects. The planned new judge: (a) deterministic per-material measurements vs professional CC0 scan materials (texel density, albedo range, roughness histogram, normal energy per frequency band, edge-wear width, texture statistics), (b) a degradation ladder built by sweeping a professional asset's knobs (normal strength, texture resolution, roughness variance, bevel width), (c) a vision-model judge used ONLY pairwise, both orders, against ladder rungs, fit with Bradley-Terry/Elo, (d) a one-time human calibration page. The machine has Python with numpy 2.4, scipy 1.17, pillow 12 and NO torch (it could be pip-installed). Extract: the exact metric formulas, whether it tolerates comparing two DIFFERENT crops of the same material (texture resampling), how it could be implemented (with torch+VGG weights, or an approximation without torch: say what is lost), its correlation with humans per dataset, and a numbered list of CONCRETE requirements for game2 (each: what to build, parameter values, page citation). Also list cited papers that would add value (title, year, arXiv ID).

Reply when done with ≤ 120 words: the paper's real title, the slug used, and the 5 most important requirements.

**tool call:** Read `game2\site\docs\3dcodeverse.md`

```
{
 "file_path": "game2\\site\\docs\\3dcodeverse.md"
}
```

<details><summary>result: Read `game2\site\docs\3dcodeverse.md`</summary>

```
1	---
2	slug: 3dcodeverse
3	title: "3DCodeVerse: Exploring 3D Worlds as Code"
4	authors: Yipeng Gao, Ziyao Zeng, Jinfa Huang, Yijiang Li, Haolin Xiong, Wang Qin, Xinlei Yu, Youheng Yao, Jie Zhang, Kun-Yu Lin, Rong Liu, Yinyuan Zhao, Yajie Zhao, Meiqi Guo, Jiebo Luo, Lei Shu, Yunhao Ge, Xinyu Hu, Laurent Itti (USC, Yale, U. Rochester, UCSD, Columbia, NTU, UCSC, Google DeepMind, Philo Labs)
5	venue_year: arXiv preprint (arXiv:2610.22341v1, cs.CV), 15 Oct 2026
6	pages: 34
7	tags: [3d-generation, code-generation, coding-agents, procedural-modeling, blender, threejs, cadquery, urdf, glsl, articulated-objects, vlm-judge, dataset, fine-tuning, dpo, harness-engineering]
8	one_line: An open ecosystem for generating 3D content as executable code, made of a 2M-row multi-language 3D code dataset (3DCodeVerse-2M), a multi-agent DAG harness that verifies and repairs programs using execution checks, spatial measurements and a VLM judge, and fine-tuned open models.
9	---
10	
11	# 3DCodeVerse: Exploring 3D Worlds as Code
12	
13	> **TL;DR:** 3DCodeVerse treats 3D content (static objects, articulated objects, scenes, shader graphics) as standalone executable programs in seven runtimes (Blender Python, CadQuery, Three.js, URDF+Blender, GLSL, moderngl/OpenGL). It provides (1) 3DCodeVerse-2M: 269,597 unique curated programs expanded into 2,028,286 training rows, (2) the 3DCodeVerse Harness: a planner → DAG of coding sub-agents → build/measure/render/VLM-judge → targeted-fix loop that needs no huma
... [41864 more characters cut]
```

</details>

**tool call:** Read `game2\papers\3D papers after dec 18\Image Quality Assessment.pdf`

```
{
 "file_path": "game2\\papers\\3D papers after dec 18\\Image Quality Assessment.pdf",
 "pages": "1-10"
}
```

<details><summary>result: Read `game2\papers\3D papers after dec 18\Image Quality Assessment.pdf`</summary>

```
pdftoppm is not installed. Install poppler-utils (e.g. `brew install poppler` or `apt-get install poppler-utils`) to enable PDF page rendering.
```

</details>

**tool call:** Bash

```
cd game2; python -c "import fitz; print('fitz')" 2>&1; python -c "import pypdf; print('pypdf')" 2>&1; python -c "import pdfplumber; print('plumber')" 2>&1
```

<details><summary>result: Bash</summary>

```
Exit code 1
fitz
Traceback (most recent call last):
  File "<string>", line 1, in <module>
    import pypdf; print('pypdf')
    ^^^^^^^^^^^^
ModuleNotFoundError: No module named 'pypdf'
Traceback (most recent call last):
  File "<string>", line 1, in <module>
    import pdfplumber; print('plumber')
    ^^^^^^^^^^^^^^^^^
ModuleNotFoundError: No module named 'pdfplumber'
```

</details>

**tool call:** Bash

```
cd game2; S="~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad"; mkdir -p "$S"; python -c "
import fitz,sys
d=fitz.open(r'papers/3D papers after dec 18/Image Quality Assessment.pdf')
print(d.page_count)
with open(sys.argv[1],'w',encoding='utf-8') as f:
  for i,p in enumerate(d):
    f.write(f'\n===== PAGE {i+1} =====\n'+p.get_text())
" "$S/dists.txt"; wc -c "$S/dists.txt"
```

<details><summary>result: Bash</summary>

```
14
75562 ~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/dists.txt
```

</details>

**tool call:** Read `~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\dists.txt`

```
{
 "file_path": "~\\AppData\\Local\\Temp\\claude\\<project>\\973f622f-d712-401c-8841-0f64e7abd347\\scratchpad\\dists.txt",
 "allow_large": true
}
```

<details><summary>result: Read `~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\dists.txt`</summary>

```
1	
2	===== PAGE 1 =====
3	IEEE TRANSACTIONS ON PATTERN ANALYSIS AND MACHINE INTELLIGENCE
4	1
5	Image Quality Assessment: Unifying Structure
6	and Texture Similarity
7	Keyan Ding, Kede Ma, Member, IEEE, Shiqi Wang, Member, IEEE, and Eero P. Simoncelli, Fellow, IEEE
8	Abstract—Objective measures of image quality generally operate by comparing pixels of a “degraded” image to those of the original.
9	Relative to human observers, these measures are overly sensitive to resampling of texture regions (e.g., replacing one patch of grass
10	with another). Here, we develop the ﬁrst full-reference image quality model with explicit tolerance to texture resampling. Using a
11	convolutional neural network, we construct an injective and differentiable function that transforms images to multi-scale overcomplete
12	representations. We demonstrate empirically that the spatial averages of the feature maps in this representation capture texture
13	appearance, in that they provide a set of sufﬁcient statistical constraints to synthesize a wide variety of texture patterns. We then
14	describe an image quality method that combines correlations of these spatial averages (“texture similarity”) with correlations of the
15	feature maps (“structure similarity”). The parameters of the proposed measure are jointly optimized to match human ratings of image
16	quality, while minimizing the reported distances between subimages cropped from the same texture images. Experiments show that
17	the optimized method
... [80756 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; ls swarm/reference/m-judge 2>&1 | head; ls site/docs | head -50
```

<details><summary>result: Bash</summary>

```
3d-gaussian-splatting.md
3d-generative-ai-overview.md
3dcodeverse.md
code-generation.md
dramatic-arc-as-a-conceptual-model-for-understanding-the-strategic-ordering-of-game-play-events.md
emotional-trajectory.md
modeling-3d-shapes-rl.md
perf.md
repomind.md
```

</details>

**tool call:** Write `game2\site\docs\dists.md`

```
{
 "file_path": "game2\\site\\docs\\dists.md",
 "content": "---\nslug: dists\ntitle: \"Image Quality Assessment: Unifying Structure and Texture Similarity\"\nauthors: Keyan Ding, Kede Ma, Shiqi Wang (City University of Hong Kong), Eero P. Simoncelli (Flatiron Institute / NYU)\nvenue_year: IEEE Transactions on Pattern Analysis and Machine Intelligence (TPAMI); arXiv:2004.07728v3 (cs.CV), 16 Dec 2020\npages: 14\ntags: [image-quality-assessment, full-reference-iqa, texture-similarity, perceptual-metric, vgg16, ssim, texture-resampling, geometric-invariance, texture-classification, texture-retrieval, dists]\none_line: DISTS is a full-reference image quality metric built on an aliasing-free, injective VGG16 representation that compares global channel means (\"texture\") and global channel correlations (\"structure\") at six stages. Its weights are fit to human ratings and to make two crops of the same texture score as near-identical, so it tolerates texture resampling.\n---\n\n# Image Quality Assessment: Unifying Structure and Texture Similarity (DISTS)\n\n> **TL;DR:** Classic IQA metrics such as PSNR, SSIM and LPIPS compare images point by point. They there
... [24690 more characters cut]
```

<details><summary>result: Write `game2\site\docs\dists.md`</summary>

```
File created successfully at: game2\site\docs\dists.md (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Write `game2\swarm\reference\m-judge\paper_dists.md`

```
{
 "file_path": "game2\\swarm\\reference\\m-judge\\paper_dists.md",
 "content": "# DISTS: what the game2 judge should take from it\n\nSource: Ding, Ma, Wang, Simoncelli, \"Image Quality Assessment: Unifying Structure and Texture Similarity\", TPAMI / arXiv:2004.07728v3 (2020). Full note: `site/docs/dists.md`. Code: github.com/dingkeyan93/DISTS.\n\n## Exact formulas\n- **Features.** Use VGG16 (ImageNet, frozen) at 6 stages: the raw RGB image, then conv1_2, conv2_2, conv3_3, conv4_3, conv5_3. The stages have 3/64/128/256/512/512 channels, 1,475 in total (p. 3; Fig. 6, p. 6).\n- **Pooling.** Replace every max-pool with ℓ2 pooling $P(x)=\\sqrt{g*(x\\odot x)}$, where g is a 5×5 Hanning window with stride 2 (Eq. 1, p. 3; p. 7).\n- **Per-channel terms.** μ, σ² and σ_xy are taken over the **whole** feature map, with c1 = c2 = 1e-6 (p. 7):\n  - Texture: $l=\\frac{2\\mu_x\\mu_y+c_1}{\\mu_x^2+\\mu_y^2+c_1}$ (Eq. 5, p. 4).\n  - Structure: $s=\\frac{2\\sigma_{xy}+c_2}{\\sigma_x^2+\\sigma_y^2+c_2}$ (Eq. 6, p. 4).\n- **Distance.** $D=1-\\sum_{i,j}(\\alpha_{ij}l_{ij}+\\beta_{ij}s_{ij})$, with α, β > 0 summing to 1 (Eq. 7, p. 5). $\\sqrt{D}$ is a true metric (Lemma 1, p
... [7781 more characters cut]
```

<details><summary>result: Write `game2\swarm\reference\m-judge\paper_dists.md`</summary>

```
File created successfully at: game2\swarm\reference\m-judge\paper_dists.md (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Bash

```
wc -w game2/swarm/reference/m-judge/paper_dists.md
```

<details><summary>result: Bash</summary>

```
1477 game2/swarm/reference/m-judge/paper_dists.md
```

</details>

**tool call:** Bash

```
cd game2/swarm/reference/m-judge && python - <<'EOF'
p='paper_dists.md'
s=open(p,encoding='utf-8').read()
reps=[
("""- **Exact (torch).** `pip install torch torchvision DISTS_pytorch` (or clone the repo; it ships the learned α/β, which the paper does not print). ~0.5 GB VGG16 weights, CPU ≈1 s per 256² pair.""","""- **Exact (torch).** `pip install torch torchvision DISTS_pytorch`; repo ships learned α/β (not printed in paper)."""),
("""- **Numpy port with real weights (no torch at runtime).** Convert VGG16 conv weights + DISTS α/β once to `.npz` (on any machine with torch); run 13 convs via im2col matmul in numpy, ReLU, Hanning ℓ2 pool via `scipy.signal.convolve2d` stride 2. Exact DISTS output, no runtime dependency, but you must ship the weight file. ~15 GFLOP/image at 256², seconds in numpy.""","""- **Numpy port, real weights.** Export VGG16 conv weights + α/β once to `.npz`; im2col matmul convs, ReLU, Hanning ℓ2 pool (scipy). Exact output, no torch at runtime; seconds per 256² image."""),
("""- **Shallow approximation (no VGG at all).** Fixed filter bank (RGB + Gaussian pyramid with Hanning pooling + rectified oriented derivative/Gabor responses at 4–5 s
... [2108 more characters cut]
```

<details><summary>result: Bash</summary>

```
<stdin>:8: SyntaxWarning: invalid escape sequence '\s'
<stdin>:8: SyntaxWarning: invalid escape sequence '\s'
Traceback (most recent call last):
  File "<stdin>", line 16, in <module>
AssertionError: - **Exact (torch).** `pip install torch torchvision DISTS_py
1477 paper_dists.md
```

</details>

**tool call:** Read `game2\swarm\reference\m-judge\paper_dists.md`

```
{
 "file_path": "game2\\swarm\\reference\\m-judge\\paper_dists.md"
}
```

<details><summary>result: Read `game2\swarm\reference\m-judge\paper_dists.md`</summary>

```
1	# DISTS: what the game2 judge should take from it
2	
3	Source: Ding, Ma, Wang, Simoncelli, "Image Quality Assessment: Unifying Structure and Texture Similarity", TPAMI / arXiv:2004.07728v3 (2020). Full note: `site/docs/dists.md`. Code: github.com/dingkeyan93/DISTS.
4	
5	## Exact formulas
6	- **Features.** Use VGG16 (ImageNet, frozen) at 6 stages: the raw RGB image, then conv1_2, conv2_2, conv3_3, conv4_3, conv5_3. The stages have 3/64/128/256/512/512 channels, 1,475 in total (p. 3; Fig. 6, p. 6).
7	- **Pooling.** Replace every max-pool with ℓ2 pooling $P(x)=\sqrt{g*(x\odot x)}$, where g is a 5×5 Hanning window with stride 2 (Eq. 1, p. 3; p. 7).
8	- **Per-channel terms.** μ, σ² and σ_xy are taken over the **whole** feature map, with c1 = c2 = 1e-6 (p. 7):
9	  - Texture: $l=\frac{2\mu_x\mu_y+c_1}{\mu_x^2+\mu_y^2+c_1}$ (Eq. 5, p. 4).
10	  - Structure: $s=\frac{2\sigma_{xy}+c_2}{\sigma_x^2+\sigma_y^2+c_2}$ (Eq. 6, p. 4).
11	- **Distance.** $D=1-\sum_{i,j}(\alpha_{ij}l_{ij}+\beta_{ij}s_{ij})$, with α, β > 0 summing to 1 (Eq. 7, p. 5). $\sqrt{D}$ is a true metric (Lemma 1, p. 5).
12	- **Training.** Minimize $|D-q|$ on KADID-10k plus λ = 1 × $D(z_1,z_2)$ for two 256² crops of one DTD texture (Eqs. 14–16, pp. 6–7). The learned weights satisfy Σα > Σβ, so the texture term dominates (p. 12).
13	- **Input size.** Rescale so the smaller side is 256 px (p. 7).
14	
15	## Does it tolerate two different crops of the same material?
16	**Yes. This is the paper's main claim** (pp. 1, 9). Thre
... [7494 more characters cut]
```

</details>

**tool call:** Edit `game2\swarm\reference\m-judge\paper_dists.md`

```
{
 "replace_all": false,
 "file_path": "game2\\swarm\\reference\\m-judge\\paper_dists.md",
 "old_string": "1. **Exact, with torch.** Run `pip install torch torchvision DISTS_pytorch`, or clone the repo. It ships the learned α/β (the paper does not print them). It needs about 0.5 GB of VGG16 weights and runs on CPU in about 1 s per 256² pair.\n2. **Numpy port with real weights, no torch at runtime.**\n   - Convert the VGG16 conv weights and DISTS α/β once to `.npz` (on any machine that has torch).\n   - Run the 13 convs with an im2col matmul in numpy; ReLU, Hanning ℓ2 pooling with `scipy.signal.convolve2d`, stride 2.\n   - Result: exact DISTS output and no runtime dependency, but you must keep the weight file. Cost is about 15 GFLOP per image at 256², a few seconds in numpy.\n3. **Shallow approximation (no VGG at all).**\n   - Use a fixed filter bank: RGB, plus a Gaussian pyramid with Hanning pooling, plus rectified oriented derivative/Gabor responses at 4–5 scales and 4 orientations.\n   - Compute the same l and s per channel, with equal weights or weights fit to game2's own ladder.\n   - What is lost:\n     - The learned human calibration.\n     - The 
... [1215 more characters cut]
```

<details><summary>result: Edit `game2\swarm\reference\m-judge\paper_dists.md`</summary>

```
The file game2\swarm\reference\m-judge\paper_dists.md has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Edit `game2\swarm\reference\m-judge\paper_dists.md`

```
{
 "replace_all": false,
 "file_path": "game2\\swarm\\reference\\m-judge\\paper_dists.md",
 "old_string": "arXiv IDs marked * are not given in the paper; they are from memory and need checking.\n- Zhang et al., *The Unreasonable Effectiveness of Deep Features as a Perceptual Metric* (LPIPS, BAPPS), 2018. arXiv 1801.03924*\n- Ding et al., *Comparison of Image Quality Models for Optimization of Image Processing Systems*, 2020. arXiv 2005.01338 (given in the paper, p. 14)\n- Gatys, Ecker, Bethge, *Texture Synthesis Using Convolutional Neural Networks*, 2015. arXiv 1505.07376*\n- Portilla & Simoncelli, *A Parametric Texture Model Based on Joint Statistics of Complex Wavelet Coefficients*, IJCV 2000 (no arXiv). This is the torch-free texture-statistics route.\n- Zujovic, Pappas, Neuhoff, *Structural Texture Similarity Metrics* (STSIM), TIP 2013 (no arXiv)\n- Prashnani et al., *PieAPP: Perceptual Image-Error Assessment through Pairwise Preference*, 2018. arXiv 1806.02067*. Pairwise-preference training is relevant to (c).\n- Ma et al., *Group Maximum Differentiation Competition* (gMAD), TPAMI 2019. This method picks the most informative pairs for human tests, 
... [1093 more characters cut]
```

<details><summary>result: Edit `game2\swarm\reference\m-judge\paper_dists.md`</summary>

```
The file game2\swarm\reference\m-judge\paper_dists.md has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Edit `game2\swarm\reference\m-judge\paper_dists.md`

```
{
 "replace_all": false,
 "file_path": "game2\\swarm\\reference\\m-judge\\paper_dists.md",
 "old_string": "5. **Score ladder rungs with D, and use the top rung as a crop.**\n   - Rung 0 is \"another crop of the reference\", following TQD, where crops are the high-quality class (p. 8).\n   - Check that D rises monotonically along each knob sweep (normal strength, resolution, roughness variance, bevel), with Spearman ≥ 0.9 per sweep.\n   - A knob that does not move D is invisible to this metric and needs a dedicated measurement instead.\n6. **Use the Fig. 11 anchors at 256 px** as a sanity check (p. 12): a geometric shift of 5% scores about 0.06, Gaussian noise 0.161, JPEG 0.270, JPEG2000 0.284, blur 0.329. Applying these distortions to a reference crop should reproduce those values within about ±0.03. That serves as a unit test of the port.",
 "new_string": "5. **Score ladder rungs with D.** Rung 0 is another crop of the reference, as in TQD (p. 8). Require that D rises along each knob sweep (normal strength, resolution, roughness variance, bevel) with Spearman ≥ 0.9. A knob that does not move D needs its own measurement.\n6. **Unit-test the port against
... [185 more characters cut]
```

<details><summary>result: Edit `game2\swarm\reference\m-judge\paper_dists.md`</summary>

```
The file game2\swarm\reference\m-judge\paper_dists.md has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Bash

```
wc -w game2/swarm/reference/m-judge/paper_dists.md
```

<details><summary>result: Bash</summary>

```
1229 game2/swarm/reference/m-judge/paper_dists.md
```

</details>

**tool call:** Edit `game2\swarm\reference\m-judge\paper_dists.md`

```
{
 "replace_all": false,
 "file_path": "game2\\swarm\\reference\\m-judge\\paper_dists.md",
 "old_string": "8. **Score the human calibration page with 2AFC agreement** $p\\hat p+(1-p)(1-\\hat p)$ (p. 8), and use it to validate both DISTS and the VLM judge. If several humans rank, fuse their ranks with RRF $\\sum 1/(\\gamma+r_k)$ (Eq. 18, p. 9); γ = 60 is the usual RRF default from [74], not this paper.",
 "new_string": "8. **Score the human calibration page with 2AFC agreement** $p\\hat p+(1-p)(1-\\hat p)$ (p. 8) for both DISTS and the VLM judge. Fuse rankings from several people with RRF (Eq. 18, p. 9). The paper gives no value for γ."
}
```

<details><summary>result: Edit `game2\swarm\reference\m-judge\paper_dists.md`</summary>

```
The file game2\swarm\reference\m-judge\paper_dists.md has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Edit `game2\swarm\reference\m-judge\paper_dists.md`

```
{
 "replace_all": false,
 "file_path": "game2\\swarm\\reference\\m-judge\\paper_dists.md",
 "old_string": "DISTS is best on texture-similarity tasks and good but not best on classic distortions.\n",
 "new_string": ""
}
```

<details><summary>result: Edit `game2\swarm\reference\m-judge\paper_dists.md`</summary>

```
The file game2\swarm\reference\m-judge\paper_dists.md has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Bash

```
wc -w game2/swarm/reference/m-judge/paper_dists.md
```

<details><summary>result: Bash</summary>

```
1201 game2/swarm/reference/m-judge/paper_dists.md
```

</details>

**tool call:** Edit `game2\swarm\reference\m-judge\paper_dists.md`

```
{
 "replace_all": false,
 "file_path": "game2\\swarm\\reference\\m-judge\\paper_dists.md",
 "old_string": " Full note: `site/docs/dists.md`. Code: github.com/dingkeyan93/DISTS.",
 "new_string": " Full note: `site/docs/dists.md`."
}
```

<details><summary>result: Edit `game2\swarm\reference\m-judge\paper_dists.md`</summary>

```
The file game2\swarm\reference\m-judge\paper_dists.md has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

## Agent

I read all 14 pages of the paper. The Read tool couldn't render the PDF here (pdftoppm isn't installed), so I extracted the full text with PyMuPDF; I couldn't see the figures, only their captions and printed numbers.

**Title:** "Image Quality Assessment: Unifying Structure and Texture Similarity" (DISTS), Ding, Ma, Wang, Simoncelli, IEEE TPAMI 2020, arXiv:2004.07728.
**Slug:** `dists`

**Top 5 requirements:**
1. **Numpy port:** build DISTS in numpy using the released VGG16 and α/β weights (one-time `.npz` export), with a 5×5 Hanning ℓ2 pool, c1 = c2 = 1e-6 and a 256 px short side (pp. 3, 7).
2. **Noise floor:** measure one per reference material from ≥9 crops of the scan (pp. 6, 9).
3. **Same bench:** render ours and the reference with identical lighting and camera; light or view changes alone move the score 0.17–0.43 (p. 12).
4. **Ladder:** rung 0 is another crop of the reference (p. 8), and the score must rise along every knob sweep.
5. **Calibration:** fit a 4-parameter logistic (p. 7) and use 2AFC agreement (p. 8) on the human page.

Files are in game2:
- site\docs\dists.md
- swarm\reference\m-judge\paper_dists.md
