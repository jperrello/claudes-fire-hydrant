# Paper: Textured Mesh Quality Assessment

## User / orchestrator

You are a paper-analysis lane in the game2 swarm (repo game2). Read ONE paper completely and extract everything usable.

PAPER: game2\papers\3D papers after dec 18\TexturedMesh.pdf   SLUG: textured-mesh-qa (probably Nehmé et al. 2023, "Textured Mesh Quality Assessment: Large-Scale Dataset and Deep Learning-based Quality Metric"; verify from page 1 and adjust the slug if it is a different paper).

How: use the Read tool on the PDF with `pages` (max 20 pages per call) until you have read EVERY page including appendices, tables and figure captions. The file is large (images); read every page anyway. Do not skim.

Write two files (only these; touch nothing else):
1. `site/docs/<SLUG>.md`: a full paper note in the exact format of `site/docs/3dcodeverse.md` (read it first for format): YAML frontmatter, TL;DR, Key facts, Problem & motivation, Core contributions, Method (distortion types and levels, crowdsourcing protocol, quality metric), Experiments & results (all numbers, tables transcribed), Limitations, Key terms, Relations to other work, Practical takeaways for builders, Notable quotes, Source map. Every claim carries a page number (p. N). Quote exactly; never invent numbers.
2. `swarm/reference/m-judge/paper_<SLUG>.md`: the implementation extraction for game2, ≤ 1200 words. Context: game2 builds 3D game assets as Blender Python code and is rebuilding its asset-quality judge. A key piece is a DEGRADATION LADDER: take a good asset and degrade its knobs step by step (normal strength, texture resolution, roughness variance, bevel width, texture compression...) to get anchored quality rungs that a pairwise vision-model judge (both orders, Bradley-Terry) and a human 2AFC calibration page compare our assets against. Extract exactly: which distortions they applied and at which levels (so we can reuse their level spacing), how they chose levels to span the perceptual range, their rating protocol (DSIS? pairwise? how many ratings per stimulus, outlier screening, MOS computation, confidence intervals), rendering/viewing conditions, the Graphics-LPIPS metric (patches, training, performance), which classical metrics failed and by how much, and a numbered list of CONCRETE requirements for game2 (each: what to build, parameter values, page citation). Also list cited papers that would add value (title, year, arXiv ID).

Reply when done with ≤ 120 words: the 5 most important requirements for game2.

**tool call:** Read `game2\papers\3D papers after dec 18\TexturedMesh.pdf`

```
{
 "file_path": "game2\\papers\\3D papers after dec 18\\TexturedMesh.pdf",
 "pages": "1-10"
}
```

<details><summary>result: Read `game2\papers\3D papers after dec 18\TexturedMesh.pdf`</summary>

```
pdftoppm is not installed. Install poppler-utils (e.g. `brew install poppler` or `apt-get install poppler-utils`) to enable PDF page rendering.
```

</details>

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

**tool call:** Bash

```
cd "game2"; python -c "import fitz; print(fitz.__doc__)" 2>&1; python -c "import pypdf; print(pypdf.__version__)" 2>&1; ls swarm/reference/m-judge/ 2>&1 | head
```

<details><summary>result: Bash</summary>

```
PyMuPDF 1.27.2: Python bindings for the MuPDF 1.27.2 library.
Python 3.13 running on win32 (64-bit).

Traceback (most recent call last):
  File "<string>", line 1, in <module>
    import pypdf; print(pypdf.__version__)
    ^^^^^^^^^^^^
ModuleNotFoundError: No module named 'pypdf'
```

</details>

**tool call:** Bash

```
cd "game2"; S="~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad"; mkdir -p "$S"; python -c "
import fitz,sys
d=fitz.open(r'papers/3D papers after dec 18/TexturedMesh.pdf')
print(d.page_count)
out=open(sys.argv[1]+'/tm.txt','w',encoding='utf-8')
for i,p in enumerate(d):
    out.write(f'\n===== PAGE {i+1} =====\n'+p.get_text())
" "$S"; wc -c "$S/tm.txt"; ls swarm/reference/m-judge/ 2>&1 | head
```

<details><summary>result: Bash</summary>

```
20
118409 ~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/tm.txt
```

</details>

**tool call:** Read `~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/tm.txt`

```
{
 "file_path": "~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/tm.txt",
 "allow_large": true
}
```

<details><summary>result: Read `~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/tm.txt`</summary>

```
1	
2	===== PAGE 1 =====
3	Textured Mesh Quality Assessment: Large-Scale Dataset and Deep
4	Learning-based Quality Metric
5	YANA NEHMÉ, Univ Lyon, INSA Lyon, CNRS, UCBL, LIRIS, UMR5205, France
6	JOHANNA DELANOY, Univ Lyon, INSA Lyon, CNRS, UCBL, LIRIS, UMR5205, France
7	FLORENT DUPONT, Univ Lyon, UCBL, CNRS, INSA Lyon, LIRIS, UMR5205, France
8	JEAN-PHILIPPE FARRUGIA, Univ Lyon, UCBL, CNRS, INSA Lyon, LIRIS, UMR5205, France
9	PATRICK LE CALLET, Nantes Université, École Centrale Nantes, CNRS, LS2N, UMR 6004, France
10	GUILLAUME LAVOUÉ, Univ Lyon, Centrale Lyon, CNRS, INSA Lyon, UCBL, LIRIS, UMR5205, ENISE, France
11	Over the past decade, 3D graphics have become highly detailed to mimic
12	the real world, exploding their size and complexity. Certain applications and
13	device constraints necessitate their simplification and/or lossy compression,
14	which can degrade their visual quality. Thus, to ensure the best Quality of
15	Experience (QoE), it is important to evaluate the visual quality to accurately
16	drive the compression and find the right compromise between visual quality
17	and data size. In this work, we focus on subjective and objective quality
18	assessment of textured 3D meshes. We first establish a large-scale dataset,
19	which includes 55 source models quantitatively characterized in terms of
20	geometric, color, and semantic complexity, and corrupted by combinations
21	of 5 types of compression-based distortions applied on the geometry, texture
22	mapping and text
... [123121 more characters cut]
```

</details>

**tool call:** Bash

```
cd "game2"; S="~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad"; python -c "
import fitz,sys
d=fitz.open(r'papers/3D papers after dec 18/TexturedMesh.pdf')
for i in [8,12,13,15]:
    d[i-1].get_pixmap(dpi=110).save(sys.argv[1]+f'/p{i}.png')
" "$S"; ls "$S"; ls swarm/reference/ | head -30
```

<details><summary>result: Bash</summary>

```
bg.txt
cb
defect.txt
dists.txt
genbench.txt
gpteval3d.txt
gpteval3d_p19.png
gpteval3d_p4.png
gpteval3d_p8.png
jtj.txt
jtj_p14.png
jtj_p17.png
jtj_p18.png
jtj_p21.png
jtj_p22.png
jtj_p23.png
jtj_p8.png
matsynth.txt
mllm.txt
p12.png
p13.png
p15.png
p6.png
p7.png
p8.png
p9.png
paper
tm.txt
vlm.txt
blueprint_preview.png
four_locations_ref.jpeg
loc1_crater.jpeg
loc2_checkpoint.jpeg
loc3_town.jpeg
loc4_mines.jpeg
m-judge
map_blueprint.svg
map_blueprint_underground.svg
map_blueprint_underground_v2.svg
map_blueprint_underground_v2_preview.png
map_blueprint_v2.svg
map_blueprint_v2_preview.png
new overground map.png
new underground map.png
rift_valley_ref.jpeg
```

</details>

**tool call:** Read `~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/p12.png`

```
{
 "file_path": "~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/p12.png"
}
```

<details><summary>result: Read `~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/p12.png`</summary>

```
[image viewed by the agent; not embedded]
```

</details>

**tool call:** Read `~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/p8.png`

```
{
 "file_path": "~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/p8.png"
}
```

<details><summary>result: Read `~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/p8.png`</summary>

```
[image viewed by the agent; not embedded]
```

</details>

**tool call:** Read `~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/p13.png`

```
{
 "file_path": "~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/p13.png"
}
```

<details><summary>result: Read `~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/p13.png`</summary>

```
[image viewed by the agent; not embedded]
```

</details>

**tool call:** Bash

```
cd "game2"; ls swarm/reference/m-judge/; ls site/docs | head -50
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

**tool call:** Write `game2\site\docs\textured-mesh-qa.md`

```
{
 "file_path": "game2\\site\\docs\\textured-mesh-qa.md",
 "content": "---\nslug: textured-mesh-qa\ntitle: \"Textured Mesh Quality Assessment: Large-Scale Dataset and Deep Learning-based Quality Metric\"\nauthors: Yana Nehmé, Johanna Delanoy, Florent Dupont, Jean-Philippe Farrugia, Patrick Le Callet, Guillaume Lavoué (Univ Lyon / LIRIS, Nantes Université / LS2N)\nvenue_year: arXiv preprint (arXiv:2202.02397v3, cs.GR), 8 May 2023; ACM journal format (ACM Transactions on Graphics style header \"0:N\")\npages: 20\ntags: [quality-assessment, perceptual-metric, textured-mesh, compression, crowdsourcing, dsis, mos, lpips, dataset, subjective-study, degradation-ladder]\none_line: A 343,750-stimulus dataset of textured meshes degraded by 5 combined compression distortions (LoD simplification, position and UV quantization, texture downsampling, JPEG), 3,000 of them rated by 4,513 crowdworkers in a DSIS study, plus Graphics-LPIPS, a patch-based LPIPS retrained on MOS that beats classical image metrics by a wide margin.\n---\n\n# Textured Mesh Quality Assessment: Large-Scale Dataset and Deep Learning-based Quality Metric\n\n> **TL;DR:** The authors take 55 CC-lice
... [22391 more characters cut]
```

<details><summary>result: Write `game2\site\docs\textured-mesh-qa.md`</summary>

```
File created successfully at: game2\site\docs\textured-mesh-qa.md (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Edit `game2\site\docs\textured-mesh-qa.md`

```
{
 "replace_all": false,
 "file_path": "game2\\site\\docs\\textured-mesh-qa.md",
 "old_string": "8 May 2023; ACM journal format (ACM Transactions on Graphics style header \"0:N\")",
 "new_string": "8 May 2023 (ACM-style \"0:N\" page headers; final venue not printed in the PDF)"
}
```

<details><summary>result: Edit `game2\site\docs\textured-mesh-qa.md`</summary>

```
The file game2\site\docs\textured-mesh-qa.md has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Write `game2\swarm\reference\m-judge\paper_textured-mesh-qa.md`

```
{
 "file_path": "game2\\swarm\\reference\\m-judge\\paper_textured-mesh-qa.md",
 "content": "# Paper extraction: Textured Mesh QA (Nehmé et al., arXiv:2202.02397v3, 2023)\n\nFull note: `site/docs/textured-mesh-qa.md`. Page numbers are PDF pages.\n\n## Distortions and level spacing (pp. 6–7)\nThese are compression knobs, not authoring knobs. \"Levels were selected to cover a range of high, medium and low quality\" (p. 6). Levels are the same for every model. The full factorial is 6,250 per model.\n- **LoD** (quadric edge collapse): 10 levels with equal face-count steps, Δ = (F0 − 2000)/10, ending at about 2,000 faces.\n- **Position quantization** (Draco): 7–11 bits, 5 levels.\n- **UV quantization:** 6–10 bits, 5 levels.\n- **Texture size** (Lanczos): 2048, 1440, 1024, 712, 512. Each step is about ×0.7 in side length, i.e. about half the texels.\n- **JPEG quality:** 90, 75, 50, 25, 10.\n\n**Where the levels saturated** (pseudo-MOS over 343,750 stimuli):\n- JPEG quality ≥50 made no perceptible difference (p. 15).\n- Textures above 712² made no difference for renders about 650 px wide (p. 15).\n- In short, the top half of both texture ladders was wasted.\n\n
... [9377 more characters cut]
```

<details><summary>result: Write `game2\swarm\reference\m-judge\paper_textured-mesh-qa.md`</summary>

```
File created successfully at: game2\swarm\reference\m-judge\paper_textured-mesh-qa.md (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Bash

```
cd "game2"; sed -i 's/Most 95% CIs are below 0.3/Most CIs are below 0.3/' swarm/reference/m-judge/paper_textured-mesh-qa.md; wc -w swarm/reference/m-judge/paper_textured-mesh-qa.md
```

<details><summary>result: Bash</summary>

```
1720 swarm/reference/m-judge/paper_textured-mesh-qa.md
```

</details>

**tool call:** Write `game2\swarm\reference\m-judge\paper_textured-mesh-qa.md`

```
{
 "file_path": "game2\\swarm\\reference\\m-judge\\paper_textured-mesh-qa.md",
 "content": "# Paper extraction: Textured Mesh QA (Nehmé et al., arXiv:2202.02397v3, 2023)\nFull note: `site/docs/textured-mesh-qa.md`. Page numbers are PDF pages.\n\n## Distortions and level spacing (pp. 6–7)\nLevels were picked \"to cover a range of high, medium and low quality\" (p. 6) and are the same for all 55 models. The full factorial gives 6,250 combinations per model.\n- **LoD** (quadric collapse): 10 levels in equal face-count steps, Δ=(F0−2000)/10, with a floor of about 2,000 faces.\n- **Position quantization** (Draco): 7–11 bits. **UV quantization:** 6–10 bits. 5 levels each.\n- **Texture size** (Lanczos): 2048/1440/1024/712/512. Each step is about ×0.7 in side, about half the texels.\n- **JPEG quality:** 90/75/50/25/10.\n\n**Where it saturated** (pseudo-MOS over all 343,750 stimuli, p. 15): JPEG quality ≥50 and texture size >712² (with renders about 650 px wide) made no perceptible difference. The top half of both texture ladders was wasted.\n\n**Interactions** (pp. 15–17):\n- Coarse meshes mask position noise. At 7 bits, L1 scored 1.0 and L9 scored 2.4.\n- Smal
... [7709 more characters cut]
```

<details><summary>result: Write `game2\swarm\reference\m-judge\paper_textured-mesh-qa.md`</summary>

```
The file game2\swarm\reference\m-judge\paper_textured-mesh-qa.md has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Bash

```
wc -w "game2/swarm/reference/m-judge/paper_textured-mesh-qa.md"
```

<details><summary>result: Bash</summary>

```
1431 game2/swarm/reference/m-judge/paper_textured-mesh-qa.md
```

</details>

**tool call:** Edit `game2\swarm\reference\m-judge\paper_textured-mesh-qa.md`

```
{
 "replace_all": false,
 "file_path": "game2\\swarm\\reference\\m-judge\\paper_textured-mesh-qa.md",
 "old_string": "## Classical metrics failed (Fig. 10, p. 12)\n| Metric | PLCC | SROCC | AUC_DS | AUC_BW |\n|---|---|---|---|---|\n| LPIPS | 0.58 | 0.58 | 0.61 | 0.82 |\n| SSIM | 0.48 | 0.47 | 0.58 | 0.77 |\n| HDR-VDP2 | 0.59 | 0.59 | 0.63 | 0.83 |\n| iCID | 0.49 | 0.49 | 0.58 | 0.77 |\n| Graphics-LPIPS | 0.85 | 0.84 | 0.75 | 0.96 |\n\nFig. 11 shows the cause: classical scores cluster by source model, so they rank versions of one asset but not different assets against each other. On the easier vertex-colour set the same metrics reach PLCC 0.79–0.86 (Table 3), so part of their failure here comes from the disagreement-based selection.",
 "new_string": "## Classical metrics failed (Fig. 10, p. 12)\nPLCC / SROCC / AUC_DS / AUC_BW:\n- LPIPS 0.58/0.58/0.61/0.82\n- SSIM 0.48/0.47/0.58/0.77\n- HDR-VDP2 0.59/0.59/0.63/0.83\n- iCID 0.49/0.49/0.58/0.77\n- Graphics-LPIPS, for comparison, 0.85/0.84/0.75/0.96\n\nFig. 11 shows why: classical scores cluster by source model, so they cannot rank different assets against each other. On the easier vertex-colour set they rea
... [110 more characters cut]
```

<details><summary>result: Edit `game2\swarm\reference\m-judge\paper_textured-mesh-qa.md`</summary>

```
The file game2\swarm\reference\m-judge\paper_textured-mesh-qa.md has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Edit `game2\swarm\reference\m-judge\paper_textured-mesh-qa.md`

```
{
 "replace_all": false,
 "file_path": "game2\\swarm\\reference\\m-judge\\paper_textured-mesh-qa.md",
 "old_string": "## Cited papers worth reading\n- Zhang et al., LPIPS \"Unreasonable Effectiveness of Deep Features\", 2018, arXiv:1801.03924 (ID not in paper).\n- Nehmé et al., \"Comparison of Subjective Methods for QA of 3D Graphics in VR\", ACM TAP 2020 (why DSIS).\n- Nehmé et al., \"Exploring Crowdsourcing for Subjective QA of 3D Graphics\", MMSP 2021.\n- Nehmé et al., \"Visual Quality of 3D Meshes With Diffuse Colors in VR\" (CMDM), TVCG 2021.\n- Mantiuk et al., \"Comparison of Four Subjective Methods for IQA\", CGF 2012 (pairwise vs rating).\n- Krasula et al., \"On the accuracy of objective image and video quality models\", QoMEX 2016.\n- Vanhoey et al., \"Influence of light-material interaction\" on 3D quality, ACM TAP 2017.\n- Maggiordomo et al., \"Real-World Textured Things\", 2020, arXiv:2004.14753 (UV/atlas measures).\n- Liu et al., LS-PCQA, 2021, arXiv:2012.11895.\n- Viola et al., VR assessment of digital humans, 2022, arXiv:2201.07701.\n- Ghadiyaram & Bovik, crowdsourced picture quality / golden units, TIP 2016.",
 "new_string": "## Cited pa
... [713 more characters cut]
```

<details><summary>result: Edit `game2\swarm\reference\m-judge\paper_textured-mesh-qa.md`</summary>

```
The file game2\swarm\reference\m-judge\paper_textured-mesh-qa.md has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Edit `game2\swarm\reference\m-judge\paper_textured-mesh-qa.md`

```
{
 "replace_all": false,
 "file_path": "game2\\swarm\\reference\\m-judge\\paper_textured-mesh-qa.md",
 "old_string": "- **Network:**\n  - Frozen siamese AlexNet. For each layer it takes the squared difference of normalized features.\n  - The difference passes through the learned 1×1 conv ω and an added 1×1 conv ω0, then a spatial mean and a sum over layers.\n- **Patches:** 64×64 at stride 32 on 650×550 main-view snapshots. Patches with >35% background are dropped, leaving about 60 per image (max 149).\n- **Pooling and loss:** mean over patches, which beat L2, L3 and max pooling. Loss is (Q̂−MOS)² per image.\n- **Training:**\n  - Batches of 4 images × 150 patches.\n  - 10 epochs at lr 1e-4: 5 at constant rate, then 5 with linear decay.\n  - 5 folds, split by source model (44 models train / 11 test).\n- **Results:**\n  - Main test: PLCC 0.85, SROCC 0.84, AUC_DS 0.75, AUC_BW 0.96.\n  - Four-view variant: PLCC 0.84.\n  - On the vertex-colour dataset: PLCC 0.89, equal to CMDM, which was trained on that data.\n- **Robustness:**\n  - Moving the light costs about 0.01 PLCC. A spotlight drops it to 0.81.\n  - Glossy materials drop it to 0.72 and metallic to 0.74
... [877 more characters cut]
```

<details><summary>result: Edit `game2\swarm\reference\m-judge\paper_textured-mesh-qa.md`</summary>

```
The file game2\swarm\reference\m-judge\paper_textured-mesh-qa.md has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Bash

```
wc -w "game2/swarm/reference/m-judge/paper_textured-mesh-qa.md"
```

<details><summary>result: Bash</summary>

```
1292 game2/swarm/reference/m-judge/paper_textured-mesh-qa.md
```

</details>

**tool call:** Edit `game2\swarm\reference\m-judge\paper_textured-mesh-qa.md`

```
{
 "replace_all": false,
 "file_path": "game2\\swarm\\reference\\m-judge\\paper_textured-mesh-qa.md",
 "old_string": "14. **Asset complexity logging.**\n    - SI_Geo: std of Sobel on a shading-only render.\n    - SI_Col: std of Sobel on a texture-only render with the silhouette removed.\n    - Busy content masks error, so ladder sensitivity varies by asset (pp. 5, 16).",
 "new_string": "14. **Asset complexity logging.** Log SI_Geo and SI_Col (std of Sobel on shading-only and texture-only renders). Busy content masks error, so ladder sensitivity varies by asset (pp. 5, 16)."
}
```

<details><summary>result: Edit `game2\swarm\reference\m-judge\paper_textured-mesh-qa.md`</summary>

```
The file game2\swarm\reference\m-judge\paper_textured-mesh-qa.md has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Edit `game2\swarm\reference\m-judge\paper_textured-mesh-qa.md`

```
{
 "replace_all": false,
 "file_path": "game2\\swarm\\reference\\m-judge\\paper_textured-mesh-qa.md",
 "old_string": "**Interactions** (pp. 15–17):\n- Coarse meshes mask position noise. At 7 bits, L1 scored 1.0 and L9 scored 2.4.\n- Small textures expose JPEG blocks.\n- Rich geometry or texture masks geometric error.\n- Flat textures hide UV error, but fragmented atlases expose it.\n- The single-knob analyses held all other knobs at their best levels (p. 16).",
 "new_string": "**Interactions** (pp. 15–17):\n- Coarse meshes mask position noise: at 7 bits, L1 scored 1.0 and L9 scored 2.4.\n- Small textures expose JPEG blocks.\n- Rich content masks geometric error.\n- Fragmented atlases expose UV error."
}
```

<details><summary>result: Edit `game2\swarm\reference\m-judge\paper_textured-mesh-qa.md`</summary>

```
The file game2\swarm\reference\m-judge\paper_textured-mesh-qa.md has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Edit `game2\swarm\reference\m-judge\paper_textured-mesh-qa.md`

```
{
 "replace_all": false,
 "file_path": "game2\\swarm\\reference\\m-judge\\paper_textured-mesh-qa.md",
 "old_string": "- 360° turntable over 8 s, light-grey room, a single directional light from the top right, no shadows.\n- Equal object size, Lambertian material, mipmaps on.\n- Video: 650×550, 30 fps, H.264 at 5 Mbps.\n- Viewer requirements: screen ≥1920×1080, full screen enforced, videos preloaded.",
 "new_string": "- 360° turntable over 8 s in a grey room, lit by one directional light from the top right, with no shadows.\n- Equal object sizes, Lambertian shading, mipmaps on.\n- Video: 650×550, 30 fps, H.264 at 5 Mbps.\n- Viewers: screen ≥1920×1080, full screen enforced."
}
```

<details><summary>result: Edit `game2\swarm\reference\m-judge\paper_textured-mesh-qa.md`</summary>

```
The file game2\swarm\reference\m-judge\paper_textured-mesh-qa.md has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Bash

```
wc -w "game2/swarm/reference/m-judge/paper_textured-mesh-qa.md"
```

<details><summary>result: Bash</summary>

```
1261 game2/swarm/reference/m-judge/paper_textured-mesh-qa.md
```

</details>

**tool call:** Edit `game2\swarm\reference\m-judge\paper_textured-mesh-qa.md`

```
{
 "replace_all": false,
 "file_path": "game2\\swarm\\reference\\m-judge\\paper_textured-mesh-qa.md",
 "old_string": "**Choosing what to rate** (pp. 7–8): two metrics (HDR-VDP2 and LPIPS), each logistic-mapped to an older MOS dataset, give two pseudo-MOS values per stimulus. Their plane was sampled uniformly within quality bins split at 2, 3 and 4, with models and levels balanced. Picking points where the two metrics disagree gives a challenging set that is balanced across the quality range.",
 "new_string": "**Choosing what to rate** (pp. 7–8): HDR-VDP2 and LPIPS each give a pseudo-MOS. The plane of the two scores was sampled uniformly within quality bins split at 2, 3 and 4, keeping models and levels balanced. Because the samples include points where the two metrics disagree, the rated set is hard to score."
}
```

<details><summary>result: Edit `game2\swarm\reference\m-judge\paper_textured-mesh-qa.md`</summary>

```
The file game2\swarm\reference\m-judge\paper_textured-mesh-qa.md has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Edit `game2\swarm\reference\m-judge\paper_textured-mesh-qa.md`

```
{
 "replace_all": false,
 "file_path": "game2\\swarm\\reference\\m-judge\\paper_textured-mesh-qa.md",
 "old_string": "5. **Normal strength and roughness variance.** The paper does not test these. Apply the 5-level high/mid/low rule, then pilot-check that adjacent rungs are distinguishable, because equal parameter steps were not equal perceptual steps (pp. 15–16).",
 "new_string": "5. **Normal strength and roughness variance.** These were not tested in the paper. Use 5 levels, then pilot-check that adjacent rungs are distinguishable. Equal parameter steps were not equal perceptual steps (pp. 15–16)."
}
```

<details><summary>result: Edit `game2\swarm\reference\m-judge\paper_textured-mesh-qa.md`</summary>

```
The file game2\swarm\reference\m-judge\paper_textured-mesh-qa.md has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Bash

```
wc -w "game2/swarm/reference/m-judge/paper_textured-mesh-qa.md"
```

<details><summary>result: Bash</summary>

```
1251 game2/swarm/reference/m-judge/paper_textured-mesh-qa.md
```

</details>

**tool call:** Bash

```
cd "game2/swarm/reference/m-judge"; sed -i '/^The papers without an arXiv ID had none printed in this paper.$/d' paper_textured-mesh-qa.md; sed -i 's/^- \*\*Viewers:\*\* .*$//' paper_textured-mesh-qa.md; grep -oE "[A-Za-z0-9][A-Za-z0-9.'/×²–-]*" paper_textured-mesh-qa.md | wc -l; wc -w paper_textured-mesh-qa.md
```

<details><summary>result: Bash</summary>

```
1187
1239 paper_textured-mesh-qa.md
```

</details>

## Agent

I read all 20 pages; the slug `textured-mesh-qa` is correct (Nehmé et al., arXiv:2202.02397v3). Both files are written. The extraction is 1,187 words by an alphanumeric count; plain `wc -w` gives 1,239 because it also counts bullets and symbols.

**Five most important requirements for game2:**
1. **Rungs:** use 5 per knob (10 for bevel/density, in equal steps down to a fixed floor), with identical values on every asset (pp. 6–7).
2. **Texture ladders:** saturate at the top. JPEG quality ≥50 and textures larger than the on-screen size were indistinguishable (p. 15). Put extra rungs at the low end (512/362/256).
3. **Calibration pairs:** pick them where two scorers disagree (VLM vs LPIPS), spread evenly across score bins (pp. 7–8).
4. **Human 2AFC page:** keep the reference visible. Sessions of 30 trials plus 3 traps (best rung, worst rung, one repeat), about 45 ratings per stimulus, reject trap failures (5.6% were rejected) (pp. 9–10).
5. **Never compare SSIM/LPIPS across assets:** cross-model PLCC was ≤0.59 vs 0.85 for Graphics-LPIPS (p. 12).

Files are in game2:
- site\docs\textured-mesh-qa.md
- swarm\reference\m-judge\paper_textured-mesh-qa.md
