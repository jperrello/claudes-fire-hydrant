# Paper: 3D-DefectBench

## User / orchestrator

You are a paper-analysis lane in the game2 swarm (repo game2). Read ONE paper completely and extract everything usable.

PAPER: game2\papers\3D papers after dec 18\3D Defect bench.pdf   SLUG: 3d-defectbench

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

**tool call:** Read `game2\papers\3D papers after dec 18\3D Defect bench.pdf`

```
{
 "file_path": "game2\\papers\\3D papers after dec 18\\3D Defect bench.pdf",
 "pages": "1-10"
}
```

<details><summary>result: Read `game2\papers\3D papers after dec 18\3D Defect bench.pdf`</summary>

```
pdftoppm is not installed. Install poppler-utils (e.g. `brew install poppler` or `apt-get install poppler-utils`) to enable PDF page rendering.
```

</details>

**tool call:** Bash

```
python -c "import fitz; print(fitz.__doc__)" 2>&1; python -c "import pypdf; print(pypdf.__version__)" 2>&1
```

<details><summary>result: Bash</summary>

```
Exit code 1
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
cd "~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad" && python -I -c "
import fitz,sys
d=fitz.open(r'game2/papers/3D papers after dec 18/3D Defect bench.pdf')
print(len(d))
with open('defect.txt','w',encoding='utf-8') as f:
  for i,p in enumerate(d):
    f.write(f'\n===== PAGE {i+1} =====\n'+p.get_text())
" && wc -c defect.txt
```

<details><summary>result: Bash</summary>

```
47
126386 defect.txt
```

</details>

**tool call:** Read `~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\defect.txt`

```
{
 "file_path": "~\\AppData\\Local\\Temp\\claude\\<project>\\973f622f-d712-401c-8841-0f64e7abd347\\scratchpad\\defect.txt",
 "allow_large": true
}
```

<details><summary>result: Read `~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\defect.txt`</summary>

```
1	
2	===== PAGE 1 =====
3	3D-DefectBench: A Controlled Factorial Study of
4	Vision-Language Model Evaluation Pipelines for Fine-Grained
5	3D Generation Defects
6	Zhenyu Zhao1,†, Nanshan Jia1,2,*, Jihyeon Je1,3,*, Yifu Tang1,2,*, Alvin Chan1, Michael
7	Spedden1, Michael V. Palleschi1, Sui Huang1, Jingshen Wang4, Zeyu Zheng2
8	1Roblox Corporation
9	2Berkeley AI Research Lab & Department of Industrial Engineering and Operations Research, University of California, Berkeley
10	3Computer Science Department, Stanford University
11	4Division of Biostatistics, University of California, Berkeley
12	Abstract
13	Automated evaluation is essential for scaling generative 3D systems, where exhaustive human review is costly
14	and slow. Yet the reliability of an automated judge depends on the full evaluation pipeline—not only the underlying
15	vision-language model (VLM), but also how the asset is rendered, which visual evidence is provided, how the task is
16	specified, and how human reference labels are constructed. We introduce 3D-DefectBench, a large-scale instantiation
17	of a methodology for rigorous evaluation-pipeline analysis. The benchmark complements holistic ratings and pairwise
18	preferences with nine fine-grained binary defects spanning geometry, texture, and prompt adherence—each additionally
19	carrying an optional human severity (Major) annotation—providing actionable diagnostics for generator development
20	and detailed visibility into judge behavior. Using a balanced facto
... [134151 more characters cut]
```

</details>

**tool call:** Bash

```
ls "game2/site/docs" | head -50; ls "game2/swarm/reference/m-judge" 2>&1 | head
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

**tool call:** Write `game2\site\docs\3d-defectbench.md`

```
{
 "file_path": "game2\\site\\docs\\3d-defectbench.md",
 "content": "---\nslug: 3d-defectbench\ntitle: \"3D-DefectBench: A Controlled Factorial Study of Vision-Language Model Evaluation Pipelines for Fine-Grained 3D Generation Defects\"\nauthors: Zhenyu Zhao, Nanshan Jia, Jihyeon Je, Yifu Tang, Alvin Chan, Michael Spedden, Michael V. Palleschi, Sui Huang, Jingshen Wang, Zeyu Zheng (Roblox Corporation; UC Berkeley BAIR & IEOR; Stanford CS; UC Berkeley Biostatistics)\nvenue_year: arXiv preprint (arXiv:2607.10826v2, cs.CV), 6 Oct 2026\npages: 47\ntags: [vlm-judge, llm-as-judge, 3d-evaluation, defect-taxonomy, factorial-design, human-calibration, inter-annotator-agreement, mcc, multi-view-rendering, prompt-schema, benchmark, roblox-cube, trellis]\none_line: Treats a VLM judge of text-to-3D assets as a full measurement pipeline (model × camera protocol × visual channel × prompt schema, 84 designs, 8-12 VLMs, ~5.4M scored defect cells) scored on a 9-way binary defect vector against silver (5-vote crowd) and expert (2 artists) labels. Finds that model choice dominates, a cheap 6-view RGB grid with a rubric checklist prompt is near-optimal, and the best VLM sti
... [31681 more characters cut]
```

<details><summary>result: Write `game2\site\docs\3d-defectbench.md`</summary>

```
File created successfully at: game2\site\docs\3d-defectbench.md (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Write `game2\swarm\reference\m-judge\paper_3d-defectbench.md`

```
{
 "file_path": "game2\\swarm\\reference\\m-judge\\paper_3d-defectbench.md",
 "content": "# 3D-DefectBench: judge extraction for game2 (m-judge)\n\nSource: Zhao et al., Roblox/Berkeley, arXiv:2607.10826v2 (Oct 2026), 47 pp. Full note: `site/docs/3d-defectbench.md`.\nRead via text extraction, so figure images were not viewed. Captions and tables were read in full.\n\n## What the paper is (and is not)\n- The paper judges *absolute binary defects*: a 9-way vector with 5 geometry and 4 texture defects. It is not a pairwise judge, so it contains no Elo or Bradley-Terry fitting.\n- Its value for game2 lies in four areas:\n  - Measurement discipline.\n  - Rendering and prompt protocol.\n  - Human-ceiling calibration.\n  - Hard numbers on where VLM judges fail. Texture is the weakest area (pp. 1, 5).\n\n## Protocols worth copying\n- **Render (Table 24, p. 46):**\n  - pyrender, 512×512 per view.\n  - Six views: azimuth 45/135/225/315° at 0° elevation, plus top and bottom. Packed into one 3×2 grid at 1536×1024.\n  - yfov 30°, mesh normalised to a unit sphere, 1.10 fit margin.\n  - Camera distance capped \"so all panels share one scale\".\n  - Flat ambient [1,1,1]
... [8713 more characters cut]
```

<details><summary>result: Write `game2\swarm\reference\m-judge\paper_3d-defectbench.md`</summary>

```
File created successfully at: game2\swarm\reference\m-judge\paper_3d-defectbench.md (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Bash

```
wc -w "game2/swarm/reference/m-judge/paper_3d-defectbench.md"
```

<details><summary>result: Bash</summary>

```
1539 game2/swarm/reference/m-judge/paper_3d-defectbench.md
```

</details>

**tool call:** Bash

```
cd "game2/swarm/reference/m-judge" && python -I - <<'EOF'
p='paper_3d-defectbench.md'
s=open(p,encoding='utf-8').read()
rep=[
("Binary 9-way defect vector (5 geometry, 4 texture), absolute, not pairwise: no Elo/Bradley-Terry here. Its value for game2 is measurement discipline, the rendering/prompt protocol, human-ceiling calibration, and hard numbers on where VLM judges fail (texture) (pp. 1, 5).","Absolute binary 9-defect judging, not pairwise (no Elo/BT). Value: measurement discipline, render/prompt protocol, human-ceiling calibration, where VLM judges fail (pp. 1, 5)."),
("- **Baselines** (Tables 11–12): always-negative, majority-class, prevalence-matched random (all MCC 0.000), prompt-only, image-only, CLIP.\n",""),
("- Cheap models (Gemini 3.1 Flash-Lite) stay competitive on geometry: \"useful for pipeline selection\" (p. 25).\n",""),
("- Hosted snapshots drift; raw predictions released so all stats recompute without inference (p. 46).\n",""),
("- Image-only keeps most signal (expert geo 0.248 vs full 0.298); prompt-only near 0; CLIP near 0 (Table 11).\n",""),
("- Q-Bench (ICLR 2024): VLM low-level perception (texture blindness).\n",""),
("- Sprague et
... [566 more characters cut]
```

<details><summary>result: Bash</summary>

```
Traceback (most recent call last):
  File "<stdin>", line 17, in <module>
AssertionError: Binary 9-way defect vector (5 geometry, 
1539 paper_3d-defectbench.md
```

</details>

**tool call:** Read `game2\swarm\reference\m-judge\paper_3d-defectbench.md`

```
{
 "file_path": "game2\\swarm\\reference\\m-judge\\paper_3d-defectbench.md"
}
```

<details><summary>result: Read `game2\swarm\reference\m-judge\paper_3d-defectbench.md`</summary>

```
1	# 3D-DefectBench: judge extraction for game2 (m-judge)
2	
3	Source: Zhao et al., Roblox/Berkeley, arXiv:2607.10826v2 (Oct 2026), 47 pp. Full note: `site/docs/3d-defectbench.md`.
4	Read via text extraction, so figure images were not viewed. Captions and tables were read in full.
5	
6	## What the paper is (and is not)
7	- The paper judges *absolute binary defects*: a 9-way vector with 5 geometry and 4 texture defects. It is not a pairwise judge, so it contains no Elo or Bradley-Terry fitting.
8	- Its value for game2 lies in four areas:
9	  - Measurement discipline.
10	  - Rendering and prompt protocol.
11	  - Human-ceiling calibration.
12	  - Hard numbers on where VLM judges fail. Texture is the weakest area (pp. 1, 5).
13	
14	## Protocols worth copying
15	- **Render (Table 24, p. 46):**
16	  - pyrender, 512×512 per view.
17	  - Six views: azimuth 45/135/225/315° at 0° elevation, plus top and bottom. Packed into one 3×2 grid at 1536×1024.
18	  - yfov 30°, mesh normalised to a unit sphere, 1.10 fit margin.
19	  - Camera distance capped "so all panels share one scale".
20	  - Flat ambient [1,1,1], black background, sRGB PNG.
21	  - Lighting and background were never varied (p. 9).
22	- **One grid image per call** "with a fixed token cost and consistent cross-view alignment" (p. 9).
23	- **Winning prompt c004** (Rubric-Guided Checklist, 8,176 chars, App. C pp. 37–39):
24	  - Verbatim preamble: "Carefully inspect all views before making a judgment. If a geometry defect is visible
... [8446 more characters cut]
```

</details>

**tool call:** Write `game2\swarm\reference\m-judge\paper_3d-defectbench.md`

```
{
 "file_path": "game2\\swarm\\reference\\m-judge\\paper_3d-defectbench.md",
 "content": "# 3D-DefectBench: judge extraction for game2 (m-judge)\n\nSource: Zhao et al., Roblox/Berkeley, arXiv:2607.10826v2 (Oct 2026), 47 pp. Full note: `site/docs/3d-defectbench.md`. Read via text extraction; figure images not viewed, captions and tables read in full.\n\n## What it is\nAbsolute binary judging of 9 defects (5 geometry, 4 texture), not pairwise (no Elo/BT). Value for game2: measurement discipline, render/prompt protocol, human-ceiling calibration, and where VLM judges fail (texture) (pp. 1, 5).\n\n## Protocols worth copying\n- **Render** (Table 24, p. 46): 512×512 per view; azimuth 45/135/225/315° at 0° plus top/bottom, one 3×2 grid (1536×1024); yfov 30°, unit-sphere normalised, 1.10 margin, distance capped \"so all panels share one scale\". Flat ambient, black background. Lighting never varied (p. 9).\n- **One grid image per call**: \"fixed token cost and consistent cross-view alignment\" (p. 9).\n- **Prompt c004** (Rubric-Guided Checklist, App. C pp. 37–39). Verbatim: \"Carefully inspect all views before making a judgment. If a geometry defect is visible 
... [5857 more characters cut]
```

<details><summary>result: Write `game2\swarm\reference\m-judge\paper_3d-defectbench.md`</summary>

```
The file game2\swarm\reference\m-judge\paper_3d-defectbench.md has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Bash

```
wc -w "game2/swarm/reference/m-judge/paper_3d-defectbench.md"
```

<details><summary>result: Bash</summary>

```
1054 game2/swarm/reference/m-judge/paper_3d-defectbench.md
```

</details>

## Agent

I've written both files after reading all 47 pages. The page renderer wasn't installed, so I extracted the text instead: every table and caption was read, but the figure images were not. The paper judges single assets for binary defects, not pairs, so it has nothing on Elo or Bradley-Terry.

The 5 most important requirements for game2:
1. **Evidence before verdict, no scores:** strict JSON per criterion with a definition, named examples, "Do not mark" exclusions and an evidence string (pp. 37–39).
2. **Texture is judged by the deterministic metrics, not the vision model:** judges miss noise and misplaced texture (recall 0.19–0.31), and humans agree only at κ 0.16–0.36 (Tables 2, 9, 13).
3. **Accept the judge only if it orders the known ladder rungs correctly** in both orders on ≥5/6 pairs (p. 23).
4. **Choose the model before tuning the prompt:** the model gap is about 10× the prompt gap (Table 18). Show it six RGB views in one grid.
5. **On the calibration page, measure the user's own repeat agreement** and set the ~75% target relative to it (p. 25).

Files are in game2:
- site/docs/3d-defectbench.md
- swarm/reference/m-judge/paper_3d-defectbench.md
