# Paper: VLMaterial

## User / orchestrator

You are a paper-analysis lane in the game2 swarm (repo game2). Read ONE paper completely and extract everything usable.

PAPER: game2\papers\3D papers after dec 18\VL Material.pdf   SLUG: vlmaterial

How: use the Read tool on the PDF with `pages` (max 20 pages per call) until you have read EVERY page including appendices, tables and figure captions. It is large; read every page anyway. Do not skim.

Write two files (only these; touch nothing else):
1. `site/docs/<SLUG>.md`: a full paper note in the exact format of `site/docs/3dcodeverse.md` (read it first for format): YAML frontmatter, TL;DR, Key facts, Problem & motivation, Core contributions, Method (Blender procedural material programs, dataset, augmentation, MCMC refinement), Experiments & results (all numbers, metrics: style loss, SWD, CLIP, user study), Limitations, Key terms, Relations to other work, Practical takeaways for builders, Notable quotes, Source map. Every claim carries a page number (p. N). Quote exactly; never invent numbers.
2. `swarm/reference/m-judge/paper_<SLUG>.md`: the implementation extraction for game2, ≤ 1200 words. Context: game2 builds assets as Blender Python code with a shared material library (`assetgen/matlib/`: tiling CC0 scans + procedural texgen in numpy + baked wear masks driving chips/grime/rust in Godot shaders). It is rebuilding its asset-quality judge around deterministic measurements of our material renders vs professional CC0 scan materials, and wants a measurable "distance to reference material" that drives fixes. Extract: exact metric definitions (VGG Gram style loss layers/weights, sliced Wasserstein distance details: number of projections, feature layers), how they render materials for comparison (plane, lighting, resolution), their parameter-refinement loop (could we tune our procedural texgen/shader params to minimize distance to a reference scan?), the 2AFC user study protocol, and a numbered list of CONCRETE requirements for game2 (each: what to build, parameter values, page citation). Note that the machine has numpy/scipy/pillow but no torch (installable). Also list cited papers that would add value (title, year, arXiv ID).

Reply when done with ≤ 120 words: the 5 most important requirements for game2.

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

**tool call:** Read `game2\papers\3D papers after dec 18\VL Material.pdf`

```
{
 "file_path": "game2\\papers\\3D papers after dec 18\\VL Material.pdf",
 "pages": "1-20"
}
```

<details><summary>result: Read `game2\papers\3D papers after dec 18\VL Material.pdf`</summary>

```
pdftoppm is not installed. Install poppler-utils (e.g. `brew install poppler` or `apt-get install poppler-utils`) to enable PDF page rendering.
```

</details>

**tool call:** Bash

```
cd game2; python -c "import fitz;print('fitz')" 2>&1; python -c "import pypdf;print('pypdf')" 2>&1; python -c "import pdfplumber;print('pl')" 2>&1; ls swarm/reference/m-judge/ | head
```

<details><summary>result: Bash</summary>

```
fitz
Traceback (most recent call last):
  File "<string>", line 1, in <module>
    import pypdf;print('pypdf')
    ^^^^^^^^^^^^
ModuleNotFoundError: No module named 'pypdf'
Traceback (most recent call last):
  File "<string>", line 1, in <module>
    import pdfplumber;print('pl')
    ^^^^^^^^^^^^^^^^^
ModuleNotFoundError: No module named 'pdfplumber'
```

</details>

**tool call:** Bash

```
cd game2; S=~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad; mkdir -p $S; python -c "
import fitz,sys
d=fitz.open(r'papers/3D papers after dec 18/VL Material.pdf')
print(d.page_count)
with open(r'$S/vlm.txt','w',encoding='utf-8') as f:
  for i,p in enumerate(d):
    f.write(f'\n=== PAGE {i+1} ===\n'+p.get_text())
"; wc -c $S/vlm.txt; ls swarm/reference/m-judge/
```

<details><summary>result: Bash</summary>

```
Traceback (most recent call last):
  File "<string>", line 5, in <module>
    with open(r'~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/vlm.txt','w',encoding='utf-8') as f:
         ~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
FileNotFoundError: [Errno 2] No such file or directory: '~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/vlm.txt'
21
wc: ~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/vlm.txt: No such file or directory
```

</details>

**tool call:** Bash

```
cd game2; python -c "
import fitz,sys
d=fitz.open(r'papers/3D papers after dec 18/VL Material.pdf')
with open(r'~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/vlm.txt','w',encoding='utf-8') as f:
  for i,p in enumerate(d):
    f.write(f'\n=== PAGE {i+1} ===\n'+p.get_text())
"; wc -l ~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/vlm.txt; ls swarm/reference/m-judge/
```

<details><summary>result: Bash</summary>

```
1321 ~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/vlm.txt
```

</details>

**tool call:** Read `~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/vlm.txt`

```
{
 "file_path": "~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/vlm.txt"
}
```

<details><summary>result: Read `~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/vlm.txt`</summary>

```
1	
2	=== PAGE 1 ===
3	Published as a conference paper at ICLR 2025
4	VLMATERIAL:
5	PROCEDURAL MATERIAL GENERA-
6	TION WITH LARGE VISION-LANGUAGE MODELS
7	Beichen Li1, Rundi Wu2, Armando Solar-Lezama1, Changxi Zheng2, Liang Shi1,
8	Bernd Bickel3,4, Wojciech Matusik1
9	1MIT CSAIL, 2Columbia University, 3ETH Z¨urich, 4Google Research
10	ABSTRACT
11	Procedural materials, represented as functional node graphs, are ubiquitous in
12	computer graphics for photorealistic material appearance design.
13	They allow
14	users to perform intuitive and precise editing to achieve desired visual appear-
15	ances. However, creating a procedural material given an input image requires
16	professional knowledge and significant effort. In this work, we leverage the abil-
17	ity to convert procedural materials into standard Python programs and fine-tune a
18	large pre-trained vision-language model (VLM) to generate such programs from
19	input images. To enable effective fine-tuning, we also contribute an open-source
20	procedural material dataset and propose to perform program-level augmentation
21	by prompting another pre-trained large language model (LLM). Through exten-
22	sive evaluation, we show that our method outperforms previous methods on both
23	synthetic and real-world examples.
24	1
25	INTRODUCTION
26	High-quality materials are essential to creating digital 3D assets in computer graphics applications
27	such as video games, movies and AR/VR. Image-based materials use several texture maps
... [60751 more characters cut]
```

</details>

**tool call:** Read `~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/vlm.txt`

```
{
 "file_path": "~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/vlm.txt",
 "offset": 1115
}
```

<details><summary>result: Read `~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/vlm.txt`</summary>

```
1115	—
1116	Nearest Neighbor
1117	0.026
1118	2.123
1119	0.778
1120	—
1121	Ours
1122	0.025
1123	1.978
1124	0.833
1125	0.926
1126	Substance
1127	GPT-4o-mini
1128	0.042
1129	3.799
1130	0.678
1131	0.234
1132	Cond. MatFormer
1133	0.040
1134	2.281
1135	0.742
1136	—
1137	BlenderAlchemy
1138	0.029
1139	2.727
1140	0.690
1141	—
1142	Nearest Neighbor
1143	0.027
1144	2.546
1145	0.720
1146	—
1147	Ours
1148	0.031
1149	2.431
1150	0.750
1151	0.926
1152	Real
1153	images
1154	GPT-4o-mini
1155	0.040
1156	4.369
1157	0.636
1158	0.241
1159	Cond. MatFormer
1160	0.037
1161	2.869
1162	0.690
1163	—
1164	BlenderAlchemy
1165	0.025
1166	2.682
1167	0.700
1168	—
1169	Nearest Neighbor
1170	0.021
1171	2.487
1172	0.700
1173	—
1174	Ours
1175	0.030
1176	2.566
1177	0.716
1178	0.880
1179	Table 4: The inference time consumption of our method and other baselines.
1180	Method
1181	Avg. time (s)
1182	#Samples
1183	Avg. time
1184	per sample (s)
1185	GPT-4o-mini
1186	7.5
1187	20
1188	0.38
1189	Cond. MatFormer
1190	4.1
1191	20
1192	0.21
1193	BlenderAlchemy
1194	252.4
1195	32
1196	7.89
1197	Ours
1198	47.9
1199	20
1200	2.40
1201	0
1202	1000
1203	2000
1204	Program length (tokens)
1205	0.00
1206	0.01
1207	0.02
1208	0.03
1209	0.04
1210	0.05
1211	0.06
1212	Style loss (lower is better)
1213	0.0
1214	0.2
1215	0.4
1216	0.6
1217	0.8
1218	1.0
1219	Program correctness
1220	0
1221	10
1222	20
1223	30
1224	Number of nodes
1225	0.00
1226	0.01
1227	0.02
1228	0.03
1229	0.04
1230	0.05
1231	0.06
1232	Style loss (lower is better)
1233	0.0
1
... [4512 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2; python -c "
import fitz
d=fitz.open(r'papers/3D papers after dec 18/VL Material.pdf')
for i in [1,3,6,18]:
  d[i].get_pixmap(dpi=90).save(rf'~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/p{i+1}.png')
"; ls swarm/reference/ | head; ls site/docs | head -50
```

<details><summary>result: Bash</summary>

```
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

**tool call:** Read `~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/p4.png`

```
{
 "file_path": "~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/p4.png"
}
```

<details><summary>result: Read `~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/p4.png`</summary>

```
[image viewed by the agent; not embedded]
```

</details>

**tool call:** Read `~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/p7.png`

```
{
 "file_path": "~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/p7.png"
}
```

<details><summary>result: Read `~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/p7.png`</summary>

```
[image viewed by the agent; not embedded]
```

</details>

**tool call:** Write `game2\site\docs\vlmaterial.md`

```
{
 "file_path": "game2\\site\\docs\\vlmaterial.md",
 "content": "---\nslug: vlmaterial\ntitle: \"VLMaterial: Procedural Material Generation with Large Vision-Language Models\"\nauthors: Beichen Li, Rundi Wu, Armando Solar-Lezama, Changxi Zheng, Liang Shi, Bernd Bickel, Wojciech Matusik (MIT CSAIL, Columbia University, ETH Zürich, Google Research)\nvenue_year: ICLR 2025 (arXiv:2501.18623v2, cs.CV, 18 Feb 2025)\npages: 21\ntags: [procedural-materials, inverse-material-modeling, blender, shader-node-graph, vlm, llava, fine-tuning, data-augmentation, mcmc, style-loss, sliced-wasserstein, clip, user-study, 2afc]\none_line: Fine-tunes LLaVA-NeXT (LLaMA 3 8B) to write Blender Python programs that build a procedural shader node graph matching a single input image, trained on an open 550K-material dataset grown from 1,640 artist materials by LLM \"crossover\" plus parameter perturbation, with gradient-free MCMC parameter refinement against a VGG Gram style loss.\n---\n\n# VLMaterial: Procedural Material Generation with Large Vision-Language Models\n\n> **TL;DR:** Blender procedural materials can be transpiled into ordinary Python (`bpy`) programs, so the authors
... [24951 more characters cut]
```

<details><summary>result: Write `game2\site\docs\vlmaterial.md`</summary>

```
File created successfully at: game2\site\docs\vlmaterial.md (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Edit `game2\site\docs\vlmaterial.md`

```
{
 "replace_all": false,
 "file_path": "game2\\site\\docs\\vlmaterial.md",
 "old_string": "- \"we heuristically measure the complexity of a material using the compressed JPEG file size of its rendered image.\" (p. 4, as \"We heuristically measure…\")",
 "new_string": "- \"We heuristically measure the complexity of a material using the compressed JPEG file size of its rendered image.\" (p. 4)"
}
```

<details><summary>result: Edit `game2\site\docs\vlmaterial.md`</summary>

```
The file game2\site\docs\vlmaterial.md has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Bash

```
cd game2; ls assetgen/matlib/ godot/labs/material_lab/ 2>/dev/null | head -40; grep -n "^def " assetgen/matlib/texgen.py | head -30
```

<details><summary>result: Bash</summary>

```
assetgen/matlib/:
__init__.py
__pycache__
_cache
bl.py
build.py
cc0.py
decals
import_hook.py
registry.py
texgen.py

godot/labs/material_lab/:
README.md
fx_lab.gd
fx_lab.gd.uid
gen_textures.py
layer_lab.gdshader
layer_lab.gdshader.uid
material_lab.gd
material_lab.gd.uid
props_showcase.gd
props_showcase.gd.uid
results
sample_include_test.gd
sample_include_test.gd.uid
se_surfaces.gd
se_surfaces.gd.uid
tex
v2_surfaces.gd
v2_surfaces.gd.uid
wear
wear_assets.py
wear_lab.gd
wear_lab.gd.uid
19:def hex_rgb(h: str) -> np.ndarray:
24:def to_u8(a: np.ndarray) -> np.ndarray:
28:def save_png(path: str, a: np.ndarray) -> None:
34:def value_noise(size: int, freq: int, rng: np.random.Generator) -> np.ndarray:
49:def fbm(size: int, base: int, octaves: int, rng: np.random.Generator, gain: float = 0.5) -> np.ndarray:
59:def stretch(a: np.ndarray) -> np.ndarray:
64:def voronoi(size: int, cells: int, rng: np.random.Generator, jitter: float = 0.9):
85:def normal_from_height(h: np.ndarray, strength: float) -> np.ndarray:
94:def cavity_ao(h: np.ndarray, radius: int = 4, strength: float = 1.5) -> np.ndarray:
106:def colorize(t: np.ndarray, stops) -> np.ndarray:
113:def orm(ao, rough, metal) -> np.ndarray:
121:def surf_asphalt(size, rng):
133:def surf_dirt(size, rng):
144:def surf_gravel(size, rng):
154:def surf_concrete(size, rng):
167:def surf_brick(size, rng, rows=24, cols=8, mortar=0.12):
186:def surf_corrugated(size, rng, ribs=26):
199:def surf_wood_planks(size, rng, planks=12):
214:def surf_metal
... [434 more characters cut]
```

</details>

**tool call:** Write `game2\swarm\reference\m-judge\paper_vlmaterial.md`

```
{
 "file_path": "game2\\swarm\\reference\\m-judge\\paper_vlmaterial.md",
 "content": "# VLMaterial (Li et al., ICLR 2025, arXiv:2501.18623): extraction for the m-judge rebuild\n\nFull note: `site/docs/vlmaterial.md`. Page numbers are PDF pages. \"PAPER\" = stated in the paper; \"OURS\" = a game2 choice the paper does not specify.\n\n## What the paper actually measures\n- **Style loss (PAPER, p. 7):** \"L1 difference of Gram matrices of VGG features (Gatys et al., 2015) plus the L1 difference of 16 × 16 downsampled images (weighted by 0.1)\", following Hu et al. 2023.\n  - Not specified: VGG variant, layers, per-layer weights, Gram normalisation, image size. Gatys 2015 used VGG-19 relu1_1, relu2_1, relu3_1, relu4_1, relu5_1 with equal weights (OURS: adopt that, Gram normalised by C·H·W, mean L1 over entries, mean over layers).\n  - Its 0.1 × L1(16×16 thumbnails) term is a cheap **colour / low-frequency layout** term. It needs only numpy/Pillow.\n  - Reported scale: 0.015–0.044 (Tables 1–3, pp. 6, 8, 20).\n- **SWD (PAPER, p. 7):** sliced Wasserstein distance (Bonneel 2015), \"demonstrated for neural texture synthesis (Heitz et al., 2021)\". The number of 
... [8102 more characters cut]
```

<details><summary>result: Write `game2\swarm\reference\m-judge\paper_vlmaterial.md`</summary>

```
File created successfully at: game2\swarm\reference\m-judge\paper_vlmaterial.md (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Bash

```
wc -w game2/swarm/reference/m-judge/paper_vlmaterial.md
```

<details><summary>result: Bash</summary>

```
1404 game2/swarm/reference/m-judge/paper_vlmaterial.md
```

</details>

**tool call:** Bash

```
cd game2/swarm/reference/m-judge && python - <<'EOF'
p='paper_vlmaterial.md'
s=open(p,encoding='utf-8').read()
rep=[
("- Bonneel et al., \"Sliced and Radon Wasserstein Barycenters of Measures\", JMIV 2015.\n",""),
("- Raistrick et al., \"Infinigen\", CVPR 2023 (source of 60 base Blender materials).\n",""),
("- Guerrero et al., \"MatFormer\", 2022, arXiv:2207.01044.\n",""),
("- Huang, Yang, Guibas, \"BlenderAlchemy\", 2024, arXiv:2404.17672 (VLM edit loop baseline).\n",""),
("Result: style loss −21% to −28%, SWD −3.5% to −4.5% (Table 2). This is exactly applicable to `assetgen/matlib/texgen.py` `surf_*(size, rng, **params)`, since the numpy texgen is fast enough for 200 renders per material. Shader params (wear/chip/grime thresholds) need Godot renders, so the loop is slower but has the same algorithm.",
 "Result: style −21–28%, SWD −3.5–4.5% (Table 2). Maps directly onto `texgen.py` `surf_*(size, rng, **params)` (numpy is fast enough for 200 evals); shader wear params need Godot renders, same algorithm, slower."),
("- **Warning (PAPER, p. 8):** nearest-neighbour retrieval \"obtains competitive quantitative scores … However, most retrieved materials are visu
... [1260 more characters cut]
```

<details><summary>result: Bash</summary>

```
1258 paper_vlmaterial.md
```

</details>

**tool call:** Bash

```
cd game2/swarm/reference/m-judge && python - <<'EOF'
p='paper_vlmaterial.md'
s=open(p,encoding='utf-8').read()
rep=[
("  - Not specified: VGG variant, layers, per-layer weights, Gram normalisation, image size. Gatys 2015 used VGG-19 relu1_1, relu2_1, relu3_1, relu4_1, relu5_1 with equal weights (OURS: adopt that, Gram normalised by C·H·W, mean L1 over entries, mean over layers).",
 "  - Unspecified: VGG variant/layers/weights. OURS: Gatys VGG-19 relu1_1…relu5_1, equal weights, Gram/(C·H·W), mean L1."),
("  - OURS: Heitz-style. Per VGG layer, project the H·W feature vectors onto random unit directions, sort both projected sets, take the mean squared difference, and average over projections and layers. Use as many projections as channels per layer, fixed seed.",
 "  - OURS: Heitz-style per VGG layer: random unit projections (count = channels, fixed seed), sort both sets, mean squared difference."),
("- Shi et al., \"MATch: Differentiable Material Graphs for Procedural Material Capture\", TOG 2020 (Gram loss post-opt; real test photos; ID not given).\n",
 "- Shi et al., \"MATch\", TOG 2020 (Gram-loss post-opt; ID not given).\n"),
]
for a,b in rep:
    assert a
... [102 more characters cut]
```

<details><summary>result: Bash</summary>

```
1202 paper_vlmaterial.md
```

</details>

**tool call:** Bash

```
cd game2/swarm/reference/m-judge && python - <<'EOF'
p='paper_vlmaterial.md'
s=open(p,encoding='utf-8').read()
a="  - Its 0.1"
s=s.replace("- Code and dataset: https://github.com/mit-gfx/VLMaterial (check its repo for the exact style-loss/SWD implementation, which the paper omits).","- Code/data: https://github.com/mit-gfx/VLMaterial (check for exact metric code).")
open(p,'w',encoding='utf-8').write(s)
EOF
wc -w paper_vlmaterial.md
```

<details><summary>result: Bash</summary>

```
1193 paper_vlmaterial.md
```

</details>

## Agent

I read all 21 pages and wrote both files; nothing else was touched. The paper never says which VGG layers it uses, how many SWD projections, or the render resolution, light power or engine. Every value I give for those is our own choice and is labelled "OURS" in the extraction.

Top 5 requirements for game2:
1. **Bench renderer:** a deterministic Blender renderer for our materials and the CC0 scans. Flat 1 m plane, head-on camera, a point light at the camera (pp. 3, 7). I added a 60° raking-light frame and 512² output.
2. **Distance metric (numpy only, no torch):** 0.1 × L1 between 16×16 thumbnails (exact, p. 7), plus patch-SWD and a filter-bank stand-in for the VGG Gram term. Later, install torch and switch to the exact VGG-19 Gram style loss and SWD.
3. **MCMC tuner over the texgen `surf_*` parameters:** 200 iterations, perturb 10% of parameters per step by ±20% (minimum step ±0.05, colours in HSV), accept a worse result with probability 0.05, keep the best (pp. 6, 16). In the paper this cut style loss by 21–28%.
4. **Multi-metric gate:** pass only on style AND SWD AND a semantic check. Tuning for style loss lowered the CLIP score on 2 of 3 test sets (Table 2, p. 8).
5. **Blind 2AFC calibration:** shuffled A/B pairs plus the paper's 1–10 usability scale with its anchors (p. 21).

Files are in game2:
- site\docs\vlmaterial.md
- swarm\reference\m-judge\paper_vlmaterial.md (1,193 words)
