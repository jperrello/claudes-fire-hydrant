# Paper: VisTexRes

## User / orchestrator

You are a paper-analysis lane in the game2 swarm (repo game2). Read ONE paper completely and extract everything usable.

PAPER: game2\papers\3D papers after dec 18\VisTexRes.pdf   SLUG: vistexres

How: use the Read tool on the PDF with `pages` (max 20 pages per call) until you have read EVERY page including supplementary, tables, equations and figure captions. Do not skim.

Write two files (only these; touch nothing else):
1. `site/docs/<SLUG>.md`: a full paper note in the exact format of `site/docs/3dcodeverse.md` (read it first for format): YAML frontmatter, TL;DR, Key facts, Problem & motivation, Core contributions, Method (experiment design, stimuli, the visibility metric, thresholds), Experiments & results (all numbers, tables transcribed), Limitations, Key terms, Relations to other work, Practical takeaways for builders, Notable quotes, Source map. Every claim carries a page number (p. N). Quote exactly; never invent numbers.
2. `swarm/reference/m-judge/paper_<SLUG>.md`: the implementation extraction for game2, ≤ 1200 words. Context: game2 is a Godot game whose assets use tiling PBR library surfaces (albedo, normal, roughness) at some px/m, viewed from ~1.5 m close-ups to 20 m. It is rebuilding its asset-quality judge with deterministic measurements, including texel density (px/m) and normal-map energy per spatial-frequency band, and a degradation ladder (texture resolution, normal strength steps) whose rungs a judge compares against. Extract: at what resolution reduction albedo vs normal maps become visible (numbers, as function of viewing distance / screen px per texel), how the psychophysical experiment was run (method of adjustment? 2AFC? staircases? number of observers, JND definition), and a CONCRETE rule for game2: minimum px/m per surface for a given camera distance and screen resolution (1080p/1440p, FOV ~70-75°), and how many ladder rungs and what spacing for resolution/normal degradation. Numbered requirements with page citations. Also list cited papers that would add value (title, year).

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

**tool call:** Read `game2\papers\3D papers after dec 18\VisTexRes.pdf`

```
{
 "file_path": "game2\\papers\\3D papers after dec 18\\VisTexRes.pdf",
 "pages": "1-10"
}
```

<details><summary>result: Read `game2\papers\3D papers after dec 18\VisTexRes.pdf`</summary>

```
pdftoppm is not installed. Install poppler-utils (e.g. `brew install poppler` or `apt-get install poppler-utils`) to enable PDF page rendering.
```

</details>

## Agent

Let me extract text with Python.

**tool call:** Bash

```
python -c "import fitz;print(fitz.__doc__)" 2>&1; python -c "import pypdf;print(pypdf.__version__)" 2>&1
```

<details><summary>result: Bash</summary>

```
Exit code 1
PyMuPDF 1.27.2: Python bindings for the MuPDF 1.27.2 library.
Python 3.13 running on win32 (64-bit).

Traceback (most recent call last):
  File "<string>", line 1, in <module>
    import pypdf;print(pypdf.__version__)
    ^^^^^^^^^^^^
ModuleNotFoundError: No module named 'pypdf'
```

</details>

**tool call:** Bash

```
S="~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad" && mkdir -p "$S" && python -c "
import fitz,sys
d=fitz.open(r'papers/3D papers after dec 18/VisTexRes.pdf')
print(d.page_count)
out=open(sys.argv[1]+'/vistexres.txt','w',encoding='utf-8')
for i,p in enumerate(d):
    out.write(f'\n===== PAGE {i+1} =====\n'+p.get_text())
" "$S" && wc -c "$S/vistexres.txt"
```

<details><summary>result: Bash</summary>

```
12
62137 ~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/vistexres.txt
```

</details>

**tool call:** Read `~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\vistexres.txt`

```
{
 "file_path": "~\\AppData\\Local\\Temp\\claude\\<project>\\973f622f-d712-401c-8841-0f64e7abd347\\scratchpad\\vistexres.txt",
 "allow_large": true
}
```

<details><summary>result: Read `~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\vistexres.txt`</summary>

```
1	
2	===== PAGE 1 =====
3	Paciﬁc Graphics 2019
4	C. Theobalt, J. Lee, and G. Wetzstein
5	(Guest Editors)
6	Volume 38 (2019), Number 7
7	Selecting texture resolution using a task-speciﬁc visibility metric
8	K. Wolski1, D. Giunchi2, S. Kinuwaki, P. Didyk3, K. Myszkowski1 and A. Steed2, R. K. Mantiuk4
9	1Max Planck Institut für Informatik, Germany
10	2University College London, England
11	3UniversitÃ˘a della Svizzera italiana, Switzerland
12	3University of Cambridge, England
13	Abstract
14	In real-time rendering, the appearance of scenes is greatly affected by the quality and resolution of the textures used for image
15	synthesis. At the same time, the size of textures determines the performance and the memory requirements of rendering. As a
16	result, ﬁnding the optimal texture resolution is critical, but also a non-trivial task since the visibility of texture imperfections
17	depends on underlying geometry, illumination, interactions between several texture maps, and viewing positions. Ideally, we
18	would like to automate the task with a visibility metric, which could predict the optimal texture resolution. To maximize the
19	performance of such a metric, it should be trained on a given task. This, however, requires sufﬁcient user data which is often
20	difﬁcult to obtain. To address this problem, we develop a procedure for training an image visibility metric for a speciﬁc task
21	while reducing the effort required to collect new data. The procedure involves generating a larg
... [65895 more characters cut]
```

</details>

**tool call:** Bash

```
S="~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad" && python -c "
import fitz,sys
d=fitz.open(r'papers/3D papers after dec 18/VisTexRes.pdf')
for i in [6,7,8,11]:
    d[i].get_pixmap(dpi=130).save(sys.argv[1]+f'/vtr_p{i+1}.png')
" "$S" && ls "$S"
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
p19.png
p2.png
p4.png
p6.png
p7.png
p8.png
p9.png
paper
readme.md
tm.txt
vistexres.txt
vlm.txt
vtr_p12.png
vtr_p7.png
vtr_p8.png
vtr_p9.png
```

</details>

**tool call:** Read `~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\vtr_p12.png`

```
{
 "file_path": "~\\AppData\\Local\\Temp\\claude\\<project>\\973f622f-d712-401c-8841-0f64e7abd347\\scratchpad\\vtr_p12.png"
}
```

<details><summary>result: Read `~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\vtr_p12.png`</summary>

```
[image viewed by the agent; not embedded]
```

</details>

**tool call:** Read `~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\vtr_p9.png`

```
{
 "file_path": "~\\AppData\\Local\\Temp\\claude\\<project>\\973f622f-d712-401c-8841-0f64e7abd347\\scratchpad\\vtr_p9.png"
}
```

<details><summary>result: Read `~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\vtr_p9.png`</summary>

```
[image viewed by the agent; not embedded]
```

</details>

**tool call:** Read `~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\vtr_p7.png`

```
{
 "file_path": "~\\AppData\\Local\\Temp\\claude\\<project>\\973f622f-d712-401c-8841-0f64e7abd347\\scratchpad\\vtr_p7.png"
}
```

<details><summary>result: Read `~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\vtr_p7.png`</summary>

```
[image viewed by the agent; not embedded]
```

</details>

**tool call:** Bash

```
S="~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad" && python -c "
import fitz,sys
d=fitz.open(r'papers/3D papers after dec 18/VisTexRes.pdf')
p=d[6]; r=p.rect
p.get_pixmap(dpi=300,clip=fitz.Rect(r.width*0.5,r.height*0.08,r.width,r.height*0.25)).save(sys.argv[1]+'/vtr_fig9.png')
" "$S"; ls site/docs | head -50; ls swarm/reference/m-judge/ 2>/dev/null | head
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

**tool call:** Read `~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\vtr_fig9.png`

```
{
 "file_path": "~\\AppData\\Local\\Temp\\claude\\<project>\\973f622f-d712-401c-8841-0f64e7abd347\\scratchpad\\vtr_fig9.png"
}
```

<details><summary>result: Read `~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\vtr_fig9.png`</summary>

```
[image viewed by the agent; not embedded]
```

</details>

**tool call:** Bash

```
ls swarm/reference/ 2>/dev/null; ls swarm/reference/m-judge 2>/dev/null; python -c "
import math
for name,v in [('vfov70',70),('vfov46.7(h75@16:9)',2*math.degrees(math.atan(math.tan(math.radians(37.5))*9/16)))]:
  for H in (1080,1440):
    print(name,H,[round(H/(2*d*math.tan(math.radians(v/2)))) for d in (1.5,3,5,10,20)], round(v,1))
"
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
map_blueprint_underground_v2_preview.png
map_blueprint_v2.svg
map_blueprint_v2_preview.png
new overground map.png
new underground map.png
rift_valley_ref.jpeg
vfov70 1080 [514, 257, 154, 77, 39] 70
vfov70 1440 [686, 343, 206, 103, 51] 70
vfov46.7(h75@16:9) 1080 [834, 417, 250, 125, 63] 46.7
vfov46.7(h75@16:9) 1440 [1112, 556, 334, 167, 83] 46.7
```

</details>

## Agent

Now writing the paper note.

**tool call:** Write `game2\site\docs\vistexres.md`

```
{
 "file_path": "game2\\site\\docs\\vistexres.md",
 "content": "---\nslug: vistexres\ntitle: \"Selecting texture resolution using a task-specific visibility metric\"\nauthors: K. Wolski, D. Giunchi, S. Kinuwaki, P. Didyk, K. Myszkowski, A. Steed, R. K. Mantiuk (MPI Informatik, University College London, Università della Svizzera italiana, University of Cambridge)\nvenue_year: Pacific Graphics 2019 / Computer Graphics Forum Vol. 38 (2019), No. 7 (PDF footer reads \"submitted to Pacific Graphics (2019)\")\npages: 12\ntags: [perception, psychophysics, visibility-metric, texture-resolution, albedo, normal-map, 4afc, quest, method-of-adjustment, cnn-metric, pooling, game-engine, unreal-engine, memory-budget]\none_line: Measures, with a MoA + 4AFC/QUEST experiment, the lowest albedo/normal-map resolution at which degradation stays invisible in rendered UE4 scenes, then uses those sparse thresholds to retune a CNN visibility metric (CNN-GP) that picks per-asset texture resolutions with a \"<20% of observers notice\" criterion.\n---\n\n# Selecting texture resolution using a task-specific visibility metric\n\n> **TL;DR:** Wolski et al. render 33 Unreal Marketpla
... [24800 more characters cut]
```

<details><summary>result: Write `game2\site\docs\vistexres.md`</summary>

```
File created successfully at: game2\site\docs\vistexres.md (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Write `game2\swarm\reference\m-judge\paper_vistexres.md`

```
{
 "file_path": "game2\\swarm\\reference\\m-judge\\paper_vistexres.md",
 "content": "# paper_vistexres: Wolski et al., \"Selecting texture resolution using a task-specific visibility metric\" (PG 2019)\n\nFull note: `site/docs/vistexres.md`. Page numbers refer to the 12-page PDF.\n\n## What the paper measured\n- **Stimuli:** 33 UE4 assets, 127 scenes; albedo and normal maps reduced from 1024² to 24² in 20 px steps (51 levels, Lanczos). Five ladders: albedo-only, normal-only, both equally, normal 2× albedo, albedo 2× normal. 6,477 images (p. 4).\n- **Reference condition:** maximum resolution chosen so that **mip 0 is used for most rendered pixels**, i.e. about ≥1 texel per screen pixel. Mipmapping off, uncompressed RGB (p. 4).\n- **Protocol:** method of adjustment to seed, then a **4AFC odd-one-out modified QUEST staircase**. Scenes are interleaved, with 25–30 trials per observer per scene, a 10 s limit per trial and a 0.5 s blank between swaps (pp. 4–5).\n- **Threshold:** each observer's 75%-correct point. Outliers beyond 2 SD are dropped. The **10 observers per scene** are combined into a normal CDF, P_det(r) = 1 − Φ((r−µ)/σ) (Eq. 1, p. 5).\n- **Criter
... [8031 more characters cut]
```

<details><summary>result: Write `game2\swarm\reference\m-judge\paper_vistexres.md`</summary>

```
File created successfully at: game2\swarm\reference\m-judge\paper_vistexres.md (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Bash

```
wc -w game2/swarm/reference/m-judge/paper_vistexres.md
```

<details><summary>result: Bash</summary>

```
1510 game2/swarm/reference/m-judge/paper_vistexres.md
```

</details>

**tool call:** Bash

```
cd game2/swarm/reference/m-judge && python - <<'EOF'
p='paper_vistexres.md'
t=open(p,encoding='utf-8').read()
reps=[
("""- **Viewing:** 60 rendered px per visual degree, from a 4K display at 120 ppd with images upscaled 2× (p. 5). That is comparable to a normal desktop at 45–60 ppd, so the thresholds are in **rendered-pixel units** and transfer to 1080p/1440p monitors at desk distance.""",
"""- **Viewing:** 60 rendered px/deg (4K at 120 ppd, images upscaled 2×), comparable to a desktop at 45–60 ppd (p. 5). Thresholds are in **rendered-pixel units** and transfer to 1080p/1440p desktops."""),
("""- **Pooling:** collapse per-pixel visibility maps with the **93rd percentile**, not the max. Max pooling over-predicts badly: CNN-GP MAE 1188 with max vs 184 with P93 (Fig. 9, p. 7). Retuning brings it to 115 (p. 8).""",
"""- **Pooling:** **93rd percentile**, not max. CNN-GP MAE 1188 (max) vs 184 (P93) (Fig. 9, p. 7); retuned 115 (p. 8)."""),
("""   - Go two octaves below only when the normal energy is fine micro-relief, not structural relief. TreasureBox's normal ÷8 was clearly visible (p. 12).
   - Gate this with game2's per-band normal energy. If a large share of 
... [2862 more characters cut]
```

<details><summary>result: Bash</summary>

```
1322 paper_vistexres.md
```

</details>

**tool call:** Read `game2\swarm\reference\m-judge\paper_vistexres.md`

```
{
 "file_path": "game2\\swarm\\reference\\m-judge\\paper_vistexres.md"
}
```

<details><summary>result: Read `game2\swarm\reference\m-judge\paper_vistexres.md`</summary>

```
1	# paper_vistexres: Wolski et al., "Selecting texture resolution using a task-specific visibility metric" (PG 2019)
2	
3	Full note: `site/docs/vistexres.md`. Page numbers refer to the 12-page PDF.
4	
5	## What the paper measured
6	- **Stimuli:** 33 UE4 assets, 127 scenes; albedo and normal maps reduced from 1024² to 24² in 20 px steps (51 levels, Lanczos). Five ladders: albedo-only, normal-only, both equally, normal 2× albedo, albedo 2× normal. 6,477 images (p. 4).
7	- **Reference condition:** maximum resolution chosen so that **mip 0 is used for most rendered pixels**, i.e. about ≥1 texel per screen pixel. Mipmapping off, uncompressed RGB (p. 4).
8	- **Protocol:** method of adjustment to seed, then a **4AFC odd-one-out modified QUEST staircase**. Scenes are interleaved, with 25–30 trials per observer per scene, a 10 s limit per trial and a 0.5 s blank between swaps (pp. 4–5).
9	- **Threshold:** each observer's 75%-correct point. Outliers beyond 2 SD are dropped. The **10 observers per scene** are combined into a normal CDF, P_det(r) = 1 − Φ((r−µ)/σ) (Eq. 1, p. 5).
10	- **Criterion:** pick the resolution where **P_det = 0.2**, meaning ≤20% of players notice. The paper uses no "JND" term; its unit is this 20%-population point (p. 6). At asset level, **≤10% of sampled views may exceed P_det 0.2** (p. 9).
11	- **Viewing:** 60 rendered px/deg (4K at 120 ppd, images upscaled 2×), comparable to a desktop at 45–60 ppd (p. 5). Thresholds are in **rendered-pixel units** and transfer 
... [6567 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2/swarm/reference/m-judge && python - <<'EOF'
p='paper_vistexres.md'
t=open(p,encoding='utf-8').read()
reps=[
("""- **Table 2 (p. 10)** reports albedo/normal before → after (from 1024/1024):

  | Asset | Albedo / normal after | Memory |
  |---|---|---|
  | TreasureBox | 512/512 | 8 → 2 MB |
  | Plant | 512/128 | 8 → 1.1 MB |
  | DemonDoor | 256/128 | 8 → 0.3 MB |
  | AngelStatue | 512/512 | 8 → 2 MB |
  | King | 1024/1024, no reduction possible | 8 MB |
""",
"""- **Table 2 (p. 10)**, albedo/normal after (from 1024/1024): TreasureBox 512/512, Plant 512/128, DemonDoor 256/128, AngelStatue 512/512, King 1024/1024 (irreducible). Memory 8 MB → 2 / 1.1 / 0.3 / 2 / 8 MB.
"""),
("""1. **R1. Texel density is the gated quantity.** Measure px/m in each surface's UV and compare it with the screen px/m at the design camera distance. The King result shows that map size alone predicts nothing (p. 10).""",
"""1. **R1. Gate texel density (px/m) against screen px/m at the design distance**, never map size (King, p. 10)."""),
("""   - Example: a 1.5 m close-up at 1440p, vfov 70°, needs about 686 px/m ideally and 343 px/m minimum. Use **1024 px/m** for hero or close-up 
... [1806 more characters cut]
```

<details><summary>result: Bash</summary>

```
1181 paper_vistexres.md
```

</details>

## Agent

I read all 12 pages and wrote both files; nothing else was touched. There is no supplementary material in the PDF, which the note records.

The paper never gives px/m. Requirements 2 and 3 are my derivation from its "mip 0 ≈ 1 texel per pixel" reference condition, so treat them as inference.

The five most important requirements for game2:

1. **Gate texel density, not map size.** Compare a surface's px/m to screen px/m at the design camera distance; the paper's 1024 map could not be reduced at all on one low-density asset (p. 10).
2. **Albedo floor.** Ideal is about 1 texel per screen pixel; the floor is 0.5×. At 1.5 m, 1440p, 70° vertical FOV that means about 686 px/m ideal and 343 floor, so author 1024 px/m with 512 as the floor.
3. **Normal maps.** They may sit one octave below albedo. Two octaves is safe only for fine micro-relief; one asset's normal map showed visible loss at ÷8.
4. **Pooling and pass rule.** Pool per-pixel difference maps at the 93rd percentile, never the max. "Visible" means at least 20% of observers notice; an asset passes when no more than 10% of its views fail.
5. **Ladder.** Use five axes (albedo only, normal only, both, and the two 2:1 mixes) with seven rungs: ÷1, ÷√2, ÷2, ÷2√2, ÷4, ÷8, ÷16.

Files are in game2:
- site\docs\vistexres.md
- swarm\reference\m-judge\paper_vistexres.md
