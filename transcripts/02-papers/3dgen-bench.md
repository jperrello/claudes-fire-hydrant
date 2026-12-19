# Paper: 3DGen-Bench

## User / orchestrator

You are a paper-analysis lane in the game2 swarm (repo game2). Read ONE paper completely and extract everything usable.

PAPER: game2\papers\3D papers after dec 18\3D GenBench.pdf   SLUG: 3dgen-bench

How: use the Read tool on the PDF with `pages` (max 20 pages per call) until you have read EVERY page including appendices, tables and figure captions. Do not skim. If a page renders poorly, note it.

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

**tool call:** Read `game2\papers\3D papers after dec 18\3D GenBench.pdf`

```
{
 "file_path": "game2\\papers\\3D papers after dec 18\\3D GenBench.pdf",
 "pages": "1-10"
}
```

<details><summary>result: Read `game2\papers\3D papers after dec 18\3D GenBench.pdf`</summary>

```
pdftoppm is not installed. Install poppler-utils (e.g. `brew install poppler` or `apt-get install poppler-utils`) to enable PDF page rendering.
```

</details>

## Agent

Rendering is unavailable, so I'll extract the text with Python.

**tool call:** Bash

```
cd "~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad" && python -c "
import sys
try:
    import fitz
    d=fitz.open(sys.argv[1]); out=open('genbench.txt','w',encoding='utf-8')
    for i,p in enumerate(d): out.write(f'\n=== PAGE {i+1} ===\n'+p.get_text())
    print('fitz',len(d))
except ImportError:
    from pypdf import PdfReader
    r=PdfReader(sys.argv[1]); out=open('genbench.txt','w',encoding='utf-8')
    for i,p in enumerate(r.pages): out.write(f'\n=== PAGE {i+1} ===\n'+(p.extract_text() or ''))
    print('pypdf',len(r.pages))
" "game2/papers/3D papers after dec 18/3D GenBench.pdf"; wc -c genbench.txt
```

<details><summary>result: Bash</summary>

```
fitz 33
113046 genbench.txt
```

</details>

**tool call:** Read `~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\genbench.txt`

```
{
 "file_path": "~\\AppData\\Local\\Temp\\claude\\<project>\\973f622f-d712-401c-8841-0f64e7abd347\\scratchpad\\genbench.txt",
 "allow_large": true
}
```

<details><summary>result: Read `~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\genbench.txt`</summary>

```
1	
2	=== PAGE 1 ===
3	3DGen-Bench: Comprehensive Benchmark Suite for 3D
4	Generative Models
5	Yuhan Zhang1, 3∗
6	Mengchen Zhang2, 3∗
7	Tong Wu4†
8	Tengfei Wang3
9	Gordon Wetzstein4
10	Dahua Lin5
11	Ziwei Liu6†
12	1Fudan University
13	2Zhejiang University
14	3Shanghai Artificial Intelligence Laboratory
15	4Stanford University
16	5The Chinese University of Hong Kong
17	6S-Lab, Nanyang Technological University .
18	∗These authors contributed equally to this work.
19	†Corresponding author.
20	Abstract
21	3D generation is experiencing rapid advancements, while the development of 3D evaluation has not
22	kept pace. How to keep automatic evaluation equitably aligned with human perception has become a
23	well-recognized challenge. Recent advances in the field of language and image generation have explored
24	human preferences and showcased respectable fitting ability. However, the 3D domain still lacks such
25	a comprehensive preference dataset over generative models. To mitigate this absence, we develop
26	3DGen-Arena, an integrated platform in a battle manner. Then, we carefully design diverse text
27	and image prompts and leverage the arena platform to gather human preferences from both public
28	users and expert annotators, resulting in a large-scale multi-dimension human preference dataset
29	3DGen-Bench. Using this dataset, we further train a CLIP-based scoring model, 3DGen-Score, and
30	a MLLM-based automatic evaluator, 3DGen-Eval. These two models innovatively unify the quali
... [124161 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2 && ls swarm/reference/m-judge/ 2>&1 | head; ls site/docs | head -50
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

**tool call:** Write `game2\site\docs\3dgen-bench.md`

```
{
 "file_path": "game2\\site\\docs\\3dgen-bench.md",
 "content": "---\nslug: 3dgen-bench\ntitle: \"3DGen-Bench: Comprehensive Benchmark Suite for 3D Generative Models\"\nauthors: Yuhan Zhang*, Mengchen Zhang*, Tong Wu†, Tengfei Wang, Gordon Wetzstein, Dahua Lin, Ziwei Liu† (Fudan University, Zhejiang University, Shanghai AI Laboratory, Stanford University, CUHK, S-Lab NTU). *equal contribution, †corresponding\nvenue_year: arXiv preprint (arXiv:2503.21745v3, cs.CV), 27 Jul 2025\npages: 33\ntags: [3d-evaluation, human-preference, arena, elo, pairwise-comparison, reward-model, clip, mllm-judge, llava, benchmark, text-to-3d, image-to-3d, normal-maps, annotation-protocol]\none_line: A large human-preference dataset for 3D generation (68k expert pairwise votes and 56k absolute scores over 11,220 assets on five criteria), collected through an anonymous arena, used to rank 19 generators by Elo and to train a CLIP-based pairwise scorer (3DGen-Score) and a LLaVA-based explaining judge (3DGen-Eval) that agree with humans better than CLIP, aesthetic, HPS, PickScore and GPT-4V baselines.\n---\n\n# 3DGen-Bench: Comprehensive Benchmark Suite for 3D Generative Models\n
... [31551 more characters cut]
```

<details><summary>result: Write `game2\site\docs\3dgen-bench.md`</summary>

```
File created successfully at: game2\site\docs\3dgen-bench.md (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Write `game2\swarm\reference\m-judge\paper_3dgen-bench.md`

```
{
 "file_path": "game2\\swarm\\reference\\m-judge\\paper_3dgen-bench.md",
 "content": "# 3DGen-Bench (arXiv:2503.21745v3): extraction for the M-JUDGE rebuild\n\nFull note: `site/docs/3dgen-bench.md`. 33 pages read completely (text layer; figures captions only).\n\n## What it is\nHuman-preference benchmark for 3D assets. 47 paid experts, 11,220 assets, 68,400 cleaned pairwise votes and\n56,100 absolute scores on 5 criteria. Two learned judges (CLIP reward model, fine-tuned LLaVA), benchmarked against\nGPT-4V and generic image metrics by agreement with experts (pp. 7–8, 13–14).\n\n## Protocols worth copying\n- **Stimulus:** per asset, three 360° videos: normal map, textureless geometry, full RGB (p. 7). Judges take\n  4-view 2×2 grids of normals AND RGB (pp. 9–11).\n- **Pairwise vote options per dimension:** A better / B better / Tie / Both bad. Identities hidden until all five\n  dimensions are voted (p. 7).\n- **Five independent criteria** (p. 6): Geometry Plausibility, Geometry Details, Texture Quality (\"realistic\n  material representation and appropriate coloring\" + \"seamlessness across different viewing angles\"),\n  Geometry-Texture Coherence (\
... [6682 more characters cut]
```

<details><summary>result: Write `game2\swarm\reference\m-judge\paper_3dgen-bench.md`</summary>

```
File created successfully at: game2\swarm\reference\m-judge\paper_3dgen-bench.md (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Bash

```
wc -w "game2/swarm/reference/m-judge/paper_3dgen-bench.md"
```

<details><summary>result: Bash</summary>

```
1192 game2/swarm/reference/m-judge/paper_3dgen-bench.md
```

</details>

## Agent

I read all 33 pages and wrote both files. Page rendering wasn't available, so I worked from the PDF's text layer; the figures (radar charts, score distribution, UI screenshots) were read from their captions only.

- `game2\site\docs\3dgen-bench.md`
- `game2\swarm\reference\m-judge\paper_3dgen-bench.md` (1,192 words)

Top 5 requirements for game2:
1. **Pairwise verdicts only** (A, B or equal), one per criterion. Even trained humans couldn't score consistently on an absolute scale (p. 8).
2. **Show normals, clay and RGB 2×2 grids** for both sides. The judge describes each before comparing (pp. 7, 25).
3. **Never tune the judge on labels written by a vision model.** MV-LLaVA, trained that way, scored 0.457 agreement and τ −0.231 with humans (pp. 13–14).
4. **Calibrate with E[pq+(1−p)(1−q)] and Kendall τ.** GPT-4V only reached 0.67–0.76, so 0.75 is a stretch target (pp. 13–15).
5. **Add 2–3% gold pairs, swapped-order repeats and a tie-rate check**, plus a coherence check that textures don't "make up nor cover up" geometry (pp. 8, 25).
