# Paper: GPTEval3D

## User / orchestrator

You are a paper-analysis lane in the game2 swarm (repo game2). Read ONE paper completely and extract everything usable.

PAPER: game2\papers\3D papers after dec 18\GPTEval3D.pdf   SLUG: gpteval3d

How: use the Read tool on the PDF with `pages` (max 20 pages per call) until you have read EVERY page including appendices (prompts, ensemble perturbations, Elo fitting), tables and figure captions. Do not skim. If a page renders poorly, note it.

Write two files (only these; touch nothing else):
1. `site/docs/<SLUG>.md`: a full paper note in the exact format of `site/docs/3dcodeverse.md` (read it first for format): YAML frontmatter (slug, title, authors, venue_year, pages, tags, one_line), TL;DR, Key facts, Problem & motivation, Core contributions, Method, Experiments & results (all numbers, tables transcribed), Limitations, Key terms, Relations to other work, Practical takeaways for builders, Notable quotes, Source map. Every claim carries a page number (p. N). Quote exactly; never invent numbers.
2. `swarm/reference/m-judge/paper_<SLUG>.md`: the implementation extraction for game2, ≤ 1200 words. Context for this: game2 builds 3D game assets as Blender Python code and is rebuilding its asset-quality JUDGE. Known problems with the old judge: a vision-LLM critic compares our render with a professional CC0 reference in blind A/B, picks the reference 100% of the time (no gradient), its 0-10 absolute scores drift (the same reference image scored 6.3-7.4 across rounds, anti-correlated with ours), A/B shown in one order only, no calibration against humans, a single "most textured" detail crop, references were mismatched objects. The planned new judge: (a) deterministic per-material measurements vs professional CC0 scan materials (texel density, albedo range, roughness histogram, normal energy per frequency band, edge-wear width, texture statistics), (b) a degradation ladder built by sweeping a professional asset's knobs (normal strength, texture resolution, roughness variance, bevel width) giving anchored rungs, (c) a vision-model judge used ONLY pairwise, both orders, against ladder rungs, fit with Bradley-Terry/Elo, (d) a one-time human calibration page (~50 pairs, user's 2AFC choices, agreement ≥ ~75%). In the extraction list: exact protocols, prompts (verbatim if given), thresholds, numbers, failure modes/biases measured, what agreed with humans and how much, the exact Elo/MLE fitting math, and a numbered list of CONCRETE requirements for game2 (each: what to build, parameter values, page citation). Also list any cited papers that would add further value (title, year, arXiv ID if stated).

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

**tool call:** Read `game2\papers\3D papers after dec 18\GPTEval3D.pdf`

```
{
 "file_path": "game2\\papers\\3D papers after dec 18\\GPTEval3D.pdf",
 "pages": "1-10"
}
```

<details><summary>result: Read `game2\papers\3D papers after dec 18\GPTEval3D.pdf`</summary>

```
pdftoppm is not installed. Install poppler-utils (e.g. `brew install poppler` or `apt-get install poppler-utils`) to enable PDF page rendering.
```

</details>

**tool call:** Bash

```
cd game2; python -c "import fitz;print('fitz')" 2>&1; python -c "import pypdf;print('pypdf')" 2>&1; which pdftotext
```

<details><summary>result: Bash</summary>

```
fitz
Traceback (most recent call last):
  File "<string>", line 1, in <module>
    import pypdf;print('pypdf')
    ^^^^^^^^^^^^
ModuleNotFoundError: No module named 'pypdf'
/mingw64/bin/pdftotext
```

</details>

**tool call:** Bash

```
S="~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad"; mkdir -p "$S"; python -c "
import fitz,sys
d=fitz.open(r'game2/papers/3D papers after dec 18/GPTEval3D.pdf')
print(d.page_count)
with open(sys.argv[1],'w',encoding='utf-8') as f:
  for i,p in enumerate(d):
    f.write(f'\n\n===== PAGE {i+1} =====\n'+p.get_text())
" "$S/gpteval3d.txt"; wc -c "$S/gpteval3d.txt"
```

<details><summary>result: Bash</summary>

```
23
111980 ~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/gpteval3d.txt
```

</details>

**tool call:** Read `~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/gpteval3d.txt`

```
{
 "file_path": "~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/gpteval3d.txt",
 "allow_large": true
}
```

<details><summary>result: Read `~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/gpteval3d.txt`</summary>

```
1	
2	
3	===== PAGE 1 =====
4	GPT-4V(ision) is a Human-Aligned Evaluator for Text-to-3D Generation
5	Tong Wu1,5*
6	Guandao Yang2*
7	Zhibing Li1,5*
8	Kai Zhang 3
9	Ziwei Liu 4
10	Leonidas Guibas 2
11	Dahua Lin 1,5
12	Gordon Wetzstein 2
13	1 The Chinese University of Hong Kong
14	2 Stanford University
15	3 Adobe Research
16	4 S-Lab, Nanyang Technological University
17	5 Shanghai Artificial Intelligence Laboratory
18	v.s.
19	v.s.
20	v.s.
21	“A guitar resting against an old oak tree.”
22	“A teddy bear with a red bow.”
23	CLIP: Left                   : Right      Human: Right
24	PickScore: Left              : Right    Human: Right
25	Aesthetic: Left              : Right    Human: Right
26	Text-Asset Alignment
27	Texture Details
28	Geometry Details
29	Texture-Geometry 
30	Coherency
31	3D Plausibility
32	“A hollow and asymmetrical teapot, crafted to look like a 
33	slumbering dragon, with a scaly and rough texture.”
34	···
35	PROMPTS
36	Text-Asset Alignment
37	Texture Details
38	Geometry Details
39	Texture-Geometry Coherency
40	3D Plausibility
41	Figure 1. We present a versatile and human-aligned evaluation metric for text-to-3D generative methods. To this end, we design a prompt
42	generator that can produce a set of input prompts targeting an evaluator’s demands. Moreover, we leverage GPT-4V to compare two 3D
43	shapes according to different evaluation criteria. Our method provides a scalable and holistic way to evaluate text-to-3D models.
44	Abstract
45	Despite recent advances in 
... [118699 more characters cut]
```

</details>

**tool call:** Bash

```
S="~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad"; python -c "
import fitz,sys
d=fitz.open(r'game2/papers/3D papers after dec 18/GPTEval3D.pdf')
for n in [4,8,19]:
  d[n-1].get_pixmap(dpi=130).save(sys.argv[1]+f'/gpteval3d_p{n}.png')
" "$S"; ls "$S"
```

<details><summary>result: Bash</summary>

```
bg.txt
cb
defect.txt
genbench.txt
gpteval3d.txt
gpteval3d_p19.png
gpteval3d_p4.png
gpteval3d_p8.png
p6.png
p7.png
p8.png
p9.png
paper
```

</details>

**tool call:** Read `~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/gpteval3d_p19.png`

```
{
 "file_path": "~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/gpteval3d_p19.png"
}
```

<details><summary>result: Read `~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/gpteval3d_p19.png`</summary>

```
[image viewed by the agent; not embedded]
```

</details>

**tool call:** Read `~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/gpteval3d_p8.png`

```
{
 "file_path": "~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/gpteval3d_p8.png"
}
```

<details><summary>result: Read `~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/gpteval3d_p8.png`</summary>

```
[image viewed by the agent; not embedded]
```

</details>

**tool call:** Bash

```
cd game2; ls swarm/reference/m-judge/ 2>&1 | head; ls site/docs | head -50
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

**tool call:** Write `game2\site\docs\gpteval3d.md`

```
{
 "file_path": "game2\\site\\docs\\gpteval3d.md",
 "content": "---\nslug: gpteval3d\ntitle: \"GPT-4V(ision) is a Human-Aligned Evaluator for Text-to-3D Generation\"\nauthors: Tong Wu*, Guandao Yang*, Zhibing Li*, Kai Zhang, Ziwei Liu, Leonidas Guibas, Dahua Lin, Gordon Wetzstein (CUHK, Stanford, Adobe Research, S-Lab NTU, Shanghai AI Lab; * equal contribution)\nvenue_year: arXiv preprint (arXiv:2401.04092v2, cs.CV), 9 Jan 2024\npages: 23\ntags: [3d-evaluation, vlm-judge, gpt-4v, pairwise-comparison, elo, bradley-terry, human-alignment, ensembling, prompt-generation, text-to-3d, normal-maps, position-bias]\none_line: Uses GPT-4V as a pairwise judge of two 3D assets (multi-view RGB + normal renders side by side), ensembles answers over perturbed inputs, and fits Elo ratings by maximum likelihood; the resulting rankings agree with 20 expert annotators better than CLIP, Aesthetic score or PickScore on average.\n---\n\n# GPT-4V(ision) is a Human-Aligned Evaluator for Text-to-3D Generation\n\n> **TL;DR:** The paper builds an \"exam\" for text-to-3D models in two parts. (1) A GPT-4V \"meta-prompt\" prompt generator produces evaluation prompts with controllabl
... [29731 more characters cut]
```

<details><summary>result: Write `game2\site\docs\gpteval3d.md`</summary>

```
File created successfully at: game2\site\docs\gpteval3d.md (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Bash

```
mkdir -p "game2/swarm/reference/m-judge"
```

<details><summary>result: Bash</summary>

```
(Bash completed with no output)
```

</details>

**tool call:** Write `game2\swarm\reference\m-judge\paper_gpteval3d.md`

```
{
 "file_path": "game2\\swarm\\reference\\m-judge\\paper_gpteval3d.md",
 "content": "# GPTEval3D: implementation extraction for the game2 judge (M-JUDGE)\n\nPaper: Wu, Yang, Li et al., \"GPT-4V(ision) is a Human-Aligned Evaluator for Text-to-3D Generation\", arXiv:2401.04092v2 (2024). Full note: `site/docs/gpteval3d.md`. Code: github.com/3DTopia/GPTEval3D.\n\n## What it does\nA vision LLM is used **only pairwise**. It sees two assets side by side (left = object 1, right = object 2) as multi-view RGB and world-space normal renders. It writes a short analysis for each criterion, then answers 1 = Left, 2 = Right, or 3 = Cannot decide (p. 5, p. 15). The answers are ensembled over perturbed but equivalent inputs and treated as a **choice probability**, not a single vote (p. 5). Elo ratings are then fit to the win counts by MLE (p. 6, p. 16). This avoids exactly our failure: absolute scores drift, but pairwise probabilities fit into a rating model do not.\n\n## Exact protocol\n- **Views:** 1, 4 (2×2) or 9 (3×3) renders per asset, with cameras evenly spaced around the object. A normal map is rendered for each view in the same layout as the RGB. The two assets'
... [9085 more characters cut]
```

<details><summary>result: Write `game2\swarm\reference\m-judge\paper_gpteval3d.md`</summary>

```
File created successfully at: game2\swarm\reference\m-judge\paper_gpteval3d.md (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Bash

```
wc -w "game2/swarm/reference/m-judge/paper_gpteval3d.md"
```

<details><summary>result: Bash</summary>

```
1599 game2/swarm/reference/m-judge/paper_gpteval3d.md
```

</details>

**tool call:** Write `game2\swarm\reference\m-judge\paper_gpteval3d.md`

```
{
 "file_path": "game2\\swarm\\reference\\m-judge\\paper_gpteval3d.md",
 "content": "# GPTEval3D: implementation extraction for the game2 judge (M-JUDGE)\n\nPaper: Wu, Yang, Li et al., \"GPT-4V(ision) is a Human-Aligned Evaluator for Text-to-3D Generation\", arXiv:2401.04092v2 (2024). Full note: `site/docs/gpteval3d.md`. Code: github.com/3DTopia/GPTEval3D.\n\n## What it does\n- **Pairwise only.** A vision LLM sees two assets side by side (left = object 1, right = object 2) as multi-view RGB and world-space normal renders.\n- **Output.** For each criterion it writes a short analysis, then answers 1 = Left, 2 = Right or 3 = Cannot decide (p. 5, p. 15).\n- **Probabilities, not votes.** Answers are ensembled over perturbed but equivalent inputs and read as a choice probability (p. 5).\n- **Ratings.** An Elo model is fit to the win counts by maximum-likelihood estimation (MLE) (p. 6, p. 16).\n- **Why this matters for us.** It avoids absolute-score drift, which is our failure mode.\n\n## Protocol\n- **Renders.** Each asset gets 1, 4 (2×2) or 9 (3×3) renders from evenly spaced cameras. Each view also gets a normal map in the same layout. The two assets are con
... [7983 more characters cut]
```

<details><summary>result: Write `game2\swarm\reference\m-judge\paper_gpteval3d.md`</summary>

```
The file game2\swarm\reference\m-judge\paper_gpteval3d.md has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Bash

```
sed 's/\$[^$]*\$/X/g' "game2/swarm/reference/m-judge/paper_gpteval3d.md" | wc -w
```

<details><summary>result: Bash</summary>

```
1471
```

</details>

**tool call:** Bash

```
cd game2/swarm/reference/m-judge; python - <<'EOF'
p='paper_gpteval3d.md'
s=open(p,encoding='utf-8').read()
a=s.index('## Failure modes'); b=s.index('## CONCRETE')
s=s[:a]+"## Failure modes\nPosition bias and hallucination (p. 9). Miscounting \"the number of balloons\" (p. 19). Over-weighting low-level noise and \"intricate texture\" while missing global defects such as multiple faces (p. 19, Fig. S5). Gameable by adversarial patterns. Quadratic comparison cost (p. 9).\n\n"+s[b:]
a=s.index('## What it does'); b=s.index('## Protocol')
s=s[:a]+"## What it does\nA vision LLM judges two assets side by side as multi-view RGB and world-space normal renders, one asset left and one right. For each criterion it writes an analysis, then answers Left, Right or Cannot decide (pp. 5, 15). Answers to perturbed but equivalent inputs are ensembled into a choice probability (p. 5). Elo ratings are then fit to the win counts by maximum likelihood (pp. 6, 16).\n\n"+s[b:]
s=s.replace("""- **Instruction tips that helped** (p. 5):
  - Say the images are views of one 3D object.
  - Say which image features to use for each criterion.
  - Ask for reasoning before the answer.
""",""
... [788 more characters cut]
```

<details><summary>result: Bash</summary>

```
1397
```

</details>

**tool call:** Read `game2\swarm\reference\m-judge\paper_gpteval3d.md`

```
{
 "file_path": "game2\\swarm\\reference\\m-judge\\paper_gpteval3d.md",
 "offset": 30,
 "limit": 60
}
```

<details><summary>result: Read `game2\swarm\reference\m-judge\paper_gpteval3d.md`</summary>

```
30	- **Optimizer.** Initialize every $\sigma_i=1000$. Adam, learning rate 0.1, 10,000 iterations.
31	- **Anchor.** One model is pinned at 1000.
32	- **Ties.** A tie adds one win to both sides (the GLIDE rule).
33	
34	## Human alignment
35	- **Annotators.** 20 graphics grad students, 234 comparisons, 3 experts per criterion, using scrubbable 360° videos. Experts reached κ > 0.53, while about 53 trained lay users reached about 0.3 (p. 17).
36	- **Kendall τ vs the expert Elo ranking** (Table 1, p. 6), with the best baseline in brackets:
37	
38	| Criterion | GPTEval3D τ | Best baseline τ |
39	|---|---|---|
40	| Alignment | 0.821 | — |
41	| Plausibility | 0.641 | 0.484 |
42	| T-G coherency | 0.564 | CLIP-E 0.581 (higher) |
43	| Texture | 0.821 | — |
44	| Geometry | 0.795 | — |
45	| Average | 0.710 | Aesthetic 0.671 |
46	
47	- **Per-comparison agreement** $\frac1N\sum p_iq_i+(1-p_i)(1-q_i)$ (Table 2, p. 8):
48	
49	| Criterion | GPTEval3D | Aesthetic predictor |
50	|---|---|---|
51	| Alignment | 0.810 | — |
52	| Plausibility | 0.826 | — |
53	| T-G coherency | 0.729 | 0.753 (higher) |
54	| Texture | 0.843 | — |
55	| Geometry | 0.735 | 0.780 (higher) |
56	| Average | 0.789 | 0.769 |
57	
58	## Ablation (Table R1, p. 18; L1 = (2/N)Σ|p−q|, lower is better)
59	**Texture.**
60	
61	| Setting | L1 |
62	|---|---|
63	| Pure RGB | 0.354 |
64	| 1 view | 0.423 |
65	| One criterion per call | 0.433 |
66	| Baseline (RGB + normal, 2×2, joint) | 0.444 |
67	| 3×3 | 0.503 |
68	
69	**Geometry.**
70	
71	
... [1361 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2/swarm/reference/m-judge; python - <<'EOF'
p='paper_gpteval3d.md'
s=open(p,encoding='utf-8').read()
a=s.index('- **Kendall τ vs the expert'); b=s.index('## Failure modes')
new='''- **Kendall τ vs expert Elo ranking** (Table 1, p. 6): alignment 0.821, plausibility 0.641 (next best 0.484), T-G coherency 0.564 (CLIP-E better at 0.581), texture 0.821, geometry 0.795, **average 0.710** (Aesthetic 0.671).
- **Per-comparison agreement** $\\frac1N\\sum p_iq_i+(1-p_i)(1-q_i)$ (Table 2, p. 8): 0.810 / 0.826 / 0.729 / 0.843 / 0.735 in the same order, **average 0.789**. The Aesthetic predictor averages 0.769 and does better on T-G (0.753) and geometry (0.780).

## Ablation (Table R1, p. 18; L1 = (2/N)Σ|p−q|, lower is better)
- **Texture:** pure RGB 0.354, 1 view 0.423, one criterion per call 0.433, baseline (RGB + normal, 2×2, joint) 0.444, 3×3 0.503.
- **Geometry:** 1 view 0.438, watermark 0.492, baseline 0.510, pure normal 0.579.
- **Alignment:** one criterion per call is best at 0.451.
- **Left/right swap:** worse than baseline on every criterion, e.g. texture 0.522 vs 0.444 and geometry 0.651 vs 0.510. The paper names "bias toward certain image positions" (
... [178 more characters cut]
```

<details><summary>result: Bash</summary>

```
<stdin>:5: SyntaxWarning: invalid escape sequence '\s'
1284
```

</details>

**tool call:** Bash

```
cd game2/swarm/reference/m-judge; python - <<'EOF'
p='paper_gpteval3d.md'
s=open(p,encoding='utf-8').read()
a=s.index('## Cited papers worth reading')
s=s[:a]+'''## Cited papers worth reading
- Zheng et al., "Judging LLM-as-a-judge with MT-Bench and Chatbot Arena", 2023, arXiv:2306.05685 (position bias, Arena BT).
- Zhang et al., "GPT-4V(ision) as a Generalist Evaluator for Vision-Language Tasks", 2023, arXiv:2311.01361.
- Yang et al., "The Dawn of LMMs", 2023, arXiv:2309.17421 (ensembling, visual markers).
- Nichol et al., "GLIDE", 2021, arXiv:2112.10741 (Elo and tie rule).
- Kirstain et al., "Pick-a-Pic", 2023, arXiv:2305.01569; He et al., "T3Bench", 2023, arXiv:2310.02977.
'''
s=s.replace('''3. **Ensemble of 4-5 or more perturbations per pair.** Use:
   - both orders,
   - × {one close-up view, 2×2 turntable},
   - × {RGB, RGB + normal},
   - with a "LEFT"/"RIGHT" label burned into each panel.
   Aim for about 8 samples, where Fig. S4a flattens (pp. 16, 18-19).''','''3. **Ensemble of 4-5 or more perturbations per pair:** both orders × {close-up, 2×2 turntable} × {RGB, RGB + normal}, with "LEFT"/"RIGHT" burned into each panel. About 8 samples, where Fig. 
... [155 more characters cut]
```

<details><summary>result: Bash</summary>

```
1256
79
```

</details>

**tool call:** Read `game2\swarm\reference\m-judge\paper_gpteval3d.md`

```
{
 "file_path": "game2\\swarm\\reference\\m-judge\\paper_gpteval3d.md",
 "offset": 50
}
```

<details><summary>result: Read `game2\swarm\reference\m-judge\paper_gpteval3d.md`</summary>

```
50	1. **Pairwise only.** Remove all 0-10 scores. For each criterion the judge writes an analysis, then answers Left, Right or Cannot decide. Discourage ties with the verbatim "USE THE THIRD OPTION SPARSELY" (p. 15).
51	2. **Both orders, every pair.** Run A|B and B|A, then combine them into $p$(ours wins). Log the order-disagreement rate as a judge-health metric, because swapping sides measurably changes answers (Table R1, p. 18; p. 9).
52	3. **Ensemble of 4-5 or more perturbations per pair:** both orders × {close-up, 2×2 turntable} × {RGB, RGB + normal}, with "LEFT"/"RIGHT" burned into each panel. About 8 samples, where Fig. S4a flattens (pp. 16, 18-19).
53	4. **Match the crop to the criterion.** This replaces our single "most textured" crop with fixed camera presets (Table R1, p. 18).
54	   - **Material/texture:** a one-view close-up in RGB only. Pure RGB gave the best texture score, 0.354.
55	   - **Bevel, edge wear, geometry:** add a world-space normal render in the same layout. Never send normals alone.
56	   - **Plausibility:** a 2×2 or 3×3 turntable.
57	5. **One criterion per call** for texture detail, texture-geometry coherency (where the wear sits), and geometry detail (p. 18).
58	6. **Port the Fig. S3 wording for criteria 3-5.** Keep "meaningless noise is not considered as high-frequency details" and "overly abstract and stylized textures are not desired". Add game2 rules such as tiling repetition and texel density (p. 15).
59	7. **Fit Bradley-Terry/Elo** with c = 40
... [2214 more characters cut]
```

</details>

**tool call:** Bash

```
cd game2/swarm/reference/m-judge; python - <<'EOF'
p='paper_gpteval3d.md'
s=open(p,encoding='utf-8').read()
s=s.replace('''4. **Match the crop to the criterion.** This replaces our single "most textured" crop with fixed camera presets (Table R1, p. 18).
   - **Material/texture:** a one-view close-up in RGB only. Pure RGB gave the best texture score, 0.354.
   - **Bevel, edge wear, geometry:** add a world-space normal render in the same layout. Never send normals alone.
   - **Plausibility:** a 2×2 or 3×3 turntable.''','''4. **Match the crop to the criterion,** replacing our single "most textured" crop with fixed camera presets: texture = one-view RGB close-up (pure RGB scored best, 0.354); bevel/wear/geometry = add same-layout world-space normals, never normals alone; plausibility = 2×2 or 3×3 turntable (Table R1, p. 18).''')
s=s.replace('''   - Pin the **untouched CC0 professional asset (ladder rung 0) at 1000**.
   - Our asset then lands between two rungs, which gives a gradient even when it loses to rung 0 (p. 6, p. 16).''','''   Pin the **untouched CC0 asset (ladder rung 0) at 1000**; ours lands between rungs, giving a gradient even when it loses to run
... [111 more characters cut]
```

<details><summary>result: Bash</summary>

```
1231
```

</details>

**tool call:** Bash

```
cd game2/swarm/reference/m-judge; python - <<'EOF'
p='paper_gpteval3d.md'
s=open(p,encoding='utf-8').read()
a=s.index('## Failure modes'); b=s.index('## CONCRETE')
s=s[:a]+'## Failure modes\nPosition bias, hallucination, gameability, quadratic cost (p. 9); miscounting; over-rewarding low-level noise and "intricate texture" while missing global defects (p. 19, Fig. S5).\n\n'+s[b:]
open(p,'w',encoding='utf-8').write(s)
EOF
sed 's/\$[^$]*\$/X/g' paper_gpteval3d.md | wc -w
```

<details><summary>result: Bash</summary>

```
1214
```

</details>

**tool call:** Bash

```
cd game2/swarm/reference/m-judge; python - <<'EOF'
p='paper_gpteval3d.md'
s=open(p,encoding='utf-8').read()
s=s.replace(' Code: github.com/3DTopia/GPTEval3D.','')
s=s.replace('- Kirstain et al., "Pick-a-Pic", 2023, arXiv:2305.01569; He et al., "T3Bench", 2023, arXiv:2310.02977.\n','- "Pick-a-Pic" 2023 arXiv:2305.01569; "T3Bench" 2023 arXiv:2310.02977.\n')
s=s.replace(', because swapping sides measurably changes answers (Table R1, p. 18; p. 9)',' (Table R1, p. 18; p. 9)')
open(p,'w',encoding='utf-8').write(s)
EOF
sed 's/\$[^$]*\$/X/g' paper_gpteval3d.md | wc -w; git -C game2 status --short site/docs/gpteval3d.md swarm/reference/m-judge
```

<details><summary>result: Bash</summary>

```
1200
?? site/docs/gpteval3d.md
?? swarm/reference/m-judge/
```

</details>

## Agent

I read all 23 pages and wrote both files. The PDF had to go through text extraction plus page images, so the Fig. S4 values were read off the plot and are approximate. The extraction is 1,200 words if you don't count the formulas; it's over the limit if you do.

Top 5 requirements for game2:
1. **Pairwise only, both orders.** Run A|B and B|A every time and log how often the two orders disagree. Swapping sides made agreement with humans worse on every criterion (Table R1, p. 18).
2. **Ensemble 4–5 or more perturbed calls into a probability.** Vary the crop and use RGB vs RGB+normal, with LEFT/RIGHT labels drawn on the image. Agreement stops improving at about 8 samples (Fig. S4, pp. 18–19).
3. **Pick the crop for the criterion.** Use a one-view RGB close-up for texture (0.354, the best texture score) and add world-space normals for bevels and wear. Never send normals alone (p. 18).
4. **Fit Elo/Bradley-Terry.** Use c=400, Adam with lr 0.1 for 10k iterations, and count a tie as a win for both. Pin ladder rung 0 at 1000 (pp. 6, 16).
5. **Human calibration targets.** Pass at agreement of at least 0.75 (the paper got 0.789) and Kendall τ of at least 0.7 (the paper got 0.710) (pp. 6, 8).

Files are in game2:
- site\docs\gpteval3d.md
- swarm\reference\m-judge\paper_gpteval3d.md
