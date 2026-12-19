# Paper: BlenderGym

## User / orchestrator

You are a paper-analysis lane in the game2 swarm (repo game2). Read ONE paper completely and extract everything usable.

PAPER: game2\papers\3D papers after dec 18\Blendergym (awesome).pdf   SLUG: blendergym

How: use the Read tool on the PDF with `pages` (max 20 pages per call) until you have read EVERY page including appendices (verifier protocol, human-alignment study, position bias), tables and figure captions. Do not skim. If a page renders poorly, note it.

Write two files (only these; touch nothing else):
1. `site/docs/<SLUG>.md`: a full paper note in the exact format of `site/docs/3dcodeverse.md` (read it first for format): YAML frontmatter (slug, title, authors, venue_year, pages, tags, one_line), TL;DR, Key facts, Problem & motivation, Core contributions, Method, Experiments & results (all numbers, tables transcribed), Limitations, Key terms, Relations to other work, Practical takeaways for builders, Notable quotes, Source map. Every claim carries a page number (p. N). Quote exactly; never invent numbers.
2. `swarm/reference/m-judge/paper_<SLUG>.md`: the implementation extraction for game2, ≤ 1200 words. Context for this: game2 builds 3D game assets as Blender Python code and is rebuilding its asset-quality JUDGE. Known problems with the old judge: a vision-LLM critic compares our render with a professional CC0 reference in blind A/B, picks the reference 100% of the time (no gradient), its 0-10 absolute scores drift (the same reference image scored 6.3-7.4 across rounds, anti-correlated with ours), A/B shown in one order only, no calibration against humans, a single "most textured" detail crop, references were mismatched objects. The planned new judge: (a) deterministic per-material measurements vs professional CC0 scan materials (texel density, albedo range, roughness histogram, normal energy per frequency band, edge-wear width, texture statistics), (b) a degradation ladder built by sweeping a professional asset's knobs (normal strength, texture resolution, roughness variance, bevel width) giving anchored rungs, (c) a vision-model judge used ONLY pairwise, both orders, against ladder rungs, fit with Bradley-Terry/Elo, (d) a one-time human calibration page (~50 pairs, user's 2AFC choices, agreement ≥ ~75%). In the extraction list: exact protocols, prompts (verbatim if given), thresholds, numbers, failure modes/biases measured, what agreed with humans and how much, and a numbered list of CONCRETE requirements for game2 (each: what to build, parameter values, page citation). Also list any cited papers that would add further value (title, year, arXiv ID if stated).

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

**tool call:** Read `game2\papers\3D papers after dec 18\Blendergym (awesome).pdf`

```
{
 "file_path": "game2\\papers\\3D papers after dec 18\\Blendergym (awesome).pdf",
 "pages": "1-10"
}
```

<details><summary>result: Read `game2\papers\3D papers after dec 18\Blendergym (awesome).pdf`</summary>

```
pdftoppm is not installed. Install poppler-utils (e.g. `brew install poppler` or `apt-get install poppler-utils`) to enable PDF page rendering.
```

</details>

**tool call:** Bash

```
cd "game2/papers/3D papers after dec 18/"; python -c "import fitz;print(fitz.__doc__)" 2>&1 | head -2; python -c "import pypdf;print(pypdf.__version__)" 2>&1|head -2; which pdftotext
```

<details><summary>result: Bash</summary>

```
PyMuPDF 1.27.2: Python bindings for the MuPDF 1.27.2 library.
Python 3.13 running on win32 (64-bit).
Traceback (most recent call last):
  File "<string>", line 1, in <module>
/mingw64/bin/pdftotext
```

</details>

**tool call:** Bash

```
S="~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad"; mkdir -p "$S"; python -I -c "
import fitz,sys
d=fitz.open(sys.argv[1]); out=open(sys.argv[2],'w',encoding='utf-8')
print(d.page_count, d.metadata)
for i,p in enumerate(d): out.write(f'\n\n===== PAGE {i+1} =====\n'+p.get_text())
" "game2/papers/3D papers after dec 18/Blendergym (awesome).pdf" "$S/bg.txt"; wc -c "$S/bg.txt"
```

<details><summary>result: Bash</summary>

```
24 {'format': 'PDF 1.5', 'title': '', 'author': '', 'subject': '', 'keywords': '', 'creator': 'LaTeX with hyperref', 'producer': 'pdfTeX-1.40.25', 'creationDate': 'D:20250403010017Z', 'modDate': 'D:20250403010017Z', 'trapped': '', 'encryption': None}
72006 ~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/bg.txt
```

</details>

**tool call:** Read `~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/bg.txt`

```
{
 "file_path": "~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/bg.txt",
 "allow_large": true
}
```

<details><summary>result: Read `~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/bg.txt`</summary>

```
1	
2	
3	===== PAGE 1 =====
4	BlenderGym: Benchmarking Foundational Model Systems for Graphics Editing
5	Yunqi Gu
6	Stanford University
7	yrichard@stanford.edu
8	Ian Huang
9	Stanford University
10	ianhuang@stanford.edu
11	Jihyeon Je
12	Stanford University
13	jihyeonj@stanford.edu
14	Guandao Yang
15	Stanford University
16	guandao@stanford.edu
17	Leonidas Guibas
18	Stanford University
19	guibas@cs.stanford.edu
20	Start
21	Goal
22	Placement
23	Lighting
24	Blend Shape
25	Material
26	Geometry Nodes
27	Start
28	Goal
29	Start
30	Goal
31	Start
32	Goal
33	Start
34	Goal
35	Evaluation
36	Edit Proposal
37	Start/Goal Image Render Pairs
38	Initial Script
39	import bpy
40	lamp_on_the_cupboard.color = (.8, .7, .45)
41	lamp_on_shelf.color = (.8, .7, .45)
42	lamp_at_corner.color = (.9, .6, .7)
43	...
44	VLM System
45	Figure 1. Example task instances of BlenderGym, a 3D graphics benchmark that tasks VLMs with 3D scene reconstruction through code
46	editing. BlenderGym consists of 245 handcrafted start-goal scene pairs across five key graphics editing tasks: object placement, lighting
47	adjustment, procedural material editing, blend shape manipulation, and procedural geometry editing.
48	Abstract
49	3D graphics editing is crucial in applications like movie
50	production and game design, yet it remains a time-
51	consuming process that demands highly specialized domain
52	expertise. Automating this process is challenging because
53	graphical editing requires performing a variety of tasks,
54	each
... [75851 more characters cut]
```

</details>

## Agent

The plots (Figs. 4–8) are images, so I'll render those pages to read the values.

**tool call:** Bash

```
S="~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad"; python -I -c "
import fitz,sys
d=fitz.open(sys.argv[1])
for n in [6,7,8,9]:
    d[n-1].get_pixmap(dpi=130).save(sys.argv[2]+f'/p{n}.png')
" "game2/papers/3D papers after dec 18/Blendergym (awesome).pdf" "$S"; ls "$S"; ls game2/swarm/reference/m-judge/ 2>&1 | head
```

<details><summary>result: Bash</summary>

```
bg.txt
cb
defect.txt
genbench.txt
p6.png
p7.png
p8.png
p9.png
paper
```

</details>

**tool call:** Read `~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/p6.png`

```
{
 "file_path": "~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/p6.png"
}
```

<details><summary>result: Read `~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/p6.png`</summary>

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

**tool call:** Read `~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/p9.png`

```
{
 "file_path": "~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/p9.png"
}
```

<details><summary>result: Read `~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/p9.png`</summary>

```
[image viewed by the agent; not embedded]
```

</details>

**tool call:** Bash

```
cd game2/swarm/reference/m-judge/; ls -la; ls paper | head; ls game2/site/docs | head -50
```

<details><summary>result: Bash</summary>

```
total 4
drwxr-xr-x 1 jperr 197610 0 Dec 18 10:05 .
drwxr-xr-x 1 jperr 197610 0 Dec 18 10:05 ..
ls: cannot access 'paper': No such file or directory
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

**tool call:** Write `game2\site\docs\blendergym.md`

```
{
 "file_path": "game2\\site\\docs\\blendergym.md",
 "content": "---\nslug: blendergym\ntitle: \"BlenderGym: Benchmarking Foundational Model Systems for Graphics Editing\"\nauthors: Yunqi Gu, Ian Huang, Jihyeon Je, Guandao Yang, Leonidas Guibas (Stanford University)\nvenue_year: arXiv preprint (arXiv:2504.01786v1, cs.GR), 2 Apr 2025\npages: 24\ntags: [benchmark, blender, vlm, code-editing, procedural-materials, procedural-geometry, lighting, blend-shapes, object-placement, vlm-judge, pairwise-verifier, position-bias, human-alignment, inference-scaling, test-time-compute]\none_line: A 245-instance benchmark where a VLM system must edit a Blender Python script so its render matches a goal render, scored with fixed image/3D metrics (photometric loss, negative CLIP, Chamfer distance) instead of human or AI judges; it also measures how well pairwise VLM verifiers agree with humans (best 0.66 vs 0.79 inter-human) and shows that scaling the verifier, and shifting compute toward verification, improves results.\n---\n\n# BlenderGym: Benchmarking Foundational Model Systems for Graphics Editing\n\n> **TL;DR:** BlenderGym gives a VLM system a start Blender scene (P
... [27848 more characters cut]
```

<details><summary>result: Write `game2\site\docs\blendergym.md`</summary>

```
File created successfully at: game2\site\docs\blendergym.md (file state is current in your context — no need to Read it back)
```

</details>

## Agent

Now the extraction file (≤1200 words).

**tool call:** Write `game2\swarm\reference\m-judge\paper_blendergym.md`

```
{
 "file_path": "game2\\swarm\\reference\\m-judge\\paper_blendergym.md",
 "content": "# paper_blendergym: extraction for the M-JUDGE rebuild\n\nSource: Gu, Huang, Je, Yang, Guibas, \"BlenderGym\", arXiv:2504.01786 (2025), 24 pp. Full note: `site/docs/blendergym.md`.\n\n## What it is\n- 245 Blender start→goal edit tasks: geometry 50, lighting 40, material 40, blend shape 75, placement 40 (p. 3).\n- Scoring is deterministic against a known goal: photometric loss (PL), N-CLIP = 1 − CLIP, and Chamfer distance (CD). It deliberately removes \"human or AI involvement in evaluation\" (p. 2).\n- Inside the generation loop, the judge is a **pairwise VLM verifier**: \"which of two candidate renders is more similar to the goal render\" (p. 22).\n- The paper measures that verifier against humans.\n\n## Protocols\n- **Verifier, single pass** (pp. 5, 20, 22):\n  - The b candidates are paired \"in sequential order\", giving a knockout bracket.\n  - Both candidates are concatenated horizontally beside the goal image, and the answer is \"left\" or \"right\".\n  - Each pair is shown in **one order only**.\n  - The same model generates and verifies.\n- **ScaledSelect** (Al
... [7974 more characters cut]
```

<details><summary>result: Write `game2\swarm\reference\m-judge\paper_blendergym.md`</summary>

```
File created successfully at: game2\swarm\reference\m-judge\paper_blendergym.md (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Bash

```
wc -w game2/swarm/reference/m-judge/paper_blendergym.md
```

<details><summary>result: Bash</summary>

```
1483 game2/swarm/reference/m-judge/paper_blendergym.md
```

</details>

## Agent

The extraction is over the 1200-word limit, so I'll tighten it.

**tool call:** Write `game2\swarm\reference\m-judge\paper_blendergym.md`

```
{
 "file_path": "game2\\swarm\\reference\\m-judge\\paper_blendergym.md",
 "content": "# paper_blendergym: extraction for the M-JUDGE rebuild\n\nSource: Gu et al., \"BlenderGym\", arXiv:2504.01786 (2025), 24 pp. Full note: `site/docs/blendergym.md`.\n\n## What it is\n- 245 Blender start→goal edit tasks: geometry 50, lighting 40, material 40, blend shape 75, placement 40 (p. 3).\n- Final scoring is deterministic against a known goal: photometric loss, N-CLIP (1 − CLIP) and Chamfer distance. There is no human or AI judge (p. 2).\n- Inside the generation loop, a **pairwise VLM verifier** picks the candidate render \"visually more similar to the goal\" (p. 22).\n- The paper measures that verifier against humans.\n\n## Protocols\n- **Verifier** (pp. 5, 20, 22):\n  - Candidates are paired \"in sequential order\", giving a single-elimination bracket.\n  - Both renders are concatenated horizontally beside the goal image, and the answer is \"left\" or \"right\".\n  - Each pair is shown in **one order only**.\n  - The same model generates and verifies.\n- **ScaledSelect** (Alg. 1, p. 7): run the bracket k times over a **shuffled** candidate list, then run a bracke
... [6706 more characters cut]
```

<details><summary>result: Write `game2\swarm\reference\m-judge\paper_blendergym.md`</summary>

```
The file game2\swarm\reference\m-judge\paper_blendergym.md has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Bash

```
wc -w game2/swarm/reference/m-judge/paper_blendergym.md
```

<details><summary>result: Bash</summary>

```
1268 game2/swarm/reference/m-judge/paper_blendergym.md
```

</details>

**tool call:** Bash

```
cd game2/swarm/reference/m-judge/ && python - <<'EOF'
p='paper_blendergym.md'; s=open(p,encoding='utf-8').read()
s=s.replace("- **Human vs VLM generators** (Table 1, p. 5): humans are 3–20× better. For example, material PL is 0.629 for humans vs 3.653 for GPT-4o.\n","")
s=s.replace("7. **Self-judging bias** is named as the core risk of AI judges (p. 2), yet the system uses the same model for both roles.\n","")
s=s.replace("- AesBench (Huang et al., 2024).\n","")
s=s.replace("- Prometheus-Vision (Lee et al., ACL Findings 2024).\n","")
open(p,'w',encoding='utf-8').write(s)
EOF
wc -w paper_blendergym.md
```

<details><summary>result: Bash</summary>

```
1205 paper_blendergym.md
```

</details>

**tool call:** Bash

```
cd game2/swarm/reference/m-judge/ && python - <<'EOF'
p='paper_blendergym.md'; s=open(p,encoding='utf-8').read()
s=s.replace(" This matches the planned ladder knobs: normal strength, texture resolution, roughness variance, bevel width."," These are the planned ladder knobs.")
open(p,'w',encoding='utf-8').write(s)
EOF
wc -w paper_blendergym.md
```

<details><summary>result: Bash</summary>

```
1197 paper_blendergym.md
```

</details>

## Agent

I read every page of the paper and wrote both files. The five most important requirements for game2:

1. **Measure your own agreement first.** On the calibration page, repeat about 10 of the 50 pairs. Even humans agreed only 79% of the time on which render was closer, so the target should be about 0.85 × your self-agreement, not a flat 75%. The best AI judge reached 0.66 (p. 6).
2. **Show every pair both ways round.** One tested model always picked the second image (p. 6). A win counts only when both orders agree, and a model is dropped if it favours one side by more than 0.1.
3. **Make the judge describe the differences before choosing.** The only model that reasoned every time also agreed with humans most (p. 10).
4. **Compare every pair, never a knockout bracket.** A bracket threw away a better candidate (p. 14). Repeat each comparison at least 3 times in shuffled order and fit Bradley-Terry over all of them (p. 7).
5. **Keep only ladder steps you can tell apart** at the 0.79 agreement level. The judge is weakest on subtle, gradual changes (p. 9).

Files are in game2:
- site\docs\blendergym.md
- swarm\reference\m-judge\paper_blendergym.md
