# Paper: Judging the Judges

## User / orchestrator

You are a paper-analysis lane in the game2 swarm (repo game2). Read ONE paper completely and extract everything usable.

PAPER: game2\papers\3D papers after dec 18\Judging the judges.pdf   SLUG: judging-the-judges

How: use the Read tool on the PDF with `pages` (max 20 pages per call) until you have read EVERY page including appendices, tables, metric definitions and figure captions. Do not skim.

Write two files (only these; touch nothing else):
1. `site/docs/<SLUG>.md`: a full paper note in the exact format of `site/docs/3dcodeverse.md` (read it first for format): YAML frontmatter (slug, title, authors, venue_year, pages, tags, one_line), TL;DR, Key facts, Problem & motivation, Core contributions, Method (all metric definitions/equations), Experiments & results (all numbers, tables transcribed), Limitations, Key terms, Relations to other work, Practical takeaways for builders, Notable quotes, Source map. Every claim carries a page number (p. N). Quote exactly; never invent numbers.
2. `swarm/reference/m-judge/paper_<SLUG>.md`: the implementation extraction for game2, ≤ 1200 words. Context for this: game2 builds 3D game assets as Blender Python code and is rebuilding its asset-quality JUDGE. Known problems with the old judge: a vision-LLM critic compares our render with a professional CC0 reference in blind A/B, picks the reference 100% of the time (no gradient), its 0-10 absolute scores drift (the same reference image scored 6.3-7.4 across rounds, anti-correlated with ours), A/B shown in one order only, no calibration against humans, a single "most textured" detail crop. The planned new judge: (a) deterministic per-material measurements vs professional CC0 scan materials, (b) a degradation ladder built by sweeping a professional asset's knobs (normal strength, texture resolution, roughness variance, bevel width) giving anchored rungs, (c) a vision-model judge used ONLY pairwise, both orders, against ladder rungs, fit with Bradley-Terry/Elo, (d) a one-time human calibration page (~50 pairs, 2AFC). Extract: exact definitions of repetition stability, position consistency, preference fairness (formulas), how quality gap relates to position bias, what reduces bias, numbers per judge, and a numbered list of CONCRETE requirements for game2 (each: what to compute/log, thresholds, page citation) — e.g. which metrics our bench must log per round and what values mean "judge unusable". Also list cited papers that would add value (title, year, arXiv ID).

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

**tool call:** Read `game2\papers\3D papers after dec 18\Judging the judges.pdf`

```
{
 "file_path": "game2\\papers\\3D papers after dec 18\\Judging the judges.pdf",
 "pages": "1-10"
}
```

<details><summary>result: Read `game2\papers\3D papers after dec 18\Judging the judges.pdf`</summary>

```
pdftoppm is not installed. Install poppler-utils (e.g. `brew install poppler` or `apt-get install poppler-utils`) to enable PDF page rendering.
```

</details>

**tool call:** Bash

```
cd "~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad" && python -c "
import sys
try:
    import fitz
    d=fitz.open(sys.argv[1]); print('fitz',len(d))
    open('jtj.txt','w',encoding='utf-8').write('\n'.join(f'=== PAGE {i+1} ===\n'+p.get_text() for i,p in enumerate(d)))
except ImportError:
    import pypdf
    r=pypdf.PdfReader(sys.argv[1]); print('pypdf',len(r.pages))
    open('jtj.txt','w',encoding='utf-8').write('\n'.join(f'=== PAGE {i+1} ===\n'+(p.extract_text() or '') for i,p in enumerate(r.pages)))
" "game2/papers/3D papers after dec 18/Judging the judges.pdf"; wc -c jtj.txt
```

<details><summary>result: Bash</summary>

```
fitz 23
78920 jtj.txt
```

</details>

**tool call:** Read `~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\jtj.txt`

```
{
 "file_path": "~\\AppData\\Local\\Temp\\claude\\<project>\\973f622f-d712-401c-8841-0f64e7abd347\\scratchpad\\jtj.txt",
 "allow_large": true
}
```

<details><summary>result: Read `~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\jtj.txt`</summary>

```
1	=== PAGE 1 ===
2	Judging the Judges: A Systematic Study of Position Bias in
3	LLM-as-a-Judge
4	Lin Shi, Chiyu Ma, Wenhua Liang, Xingjian Diao, Weicheng Ma, Soroush Vosoughi
5	Dartmouth College
6	lin.shi.26@dartmouth.edu
7	Abstract
8	LLM-as-a-Judge has emerged as a promising
9	alternative to human evaluators across various
10	tasks, yet inherent biases—particularly position
11	bias, the tendency to favor solutions based on
12	their position within the prompt—compromise
13	its reliability. This exploratory study evaluates
14	position bias in LLM judges across pairwise
15	and list-wise comparison settings, introducing
16	three metrics: repetition stability, position con-
17	sistency, and preference fairness. Our experi-
18	ments, involving 15 LLM judges across MT-
19	Bench and DevBench with 22 tasks and approx-
20	imately 40 solution-generating models, result
21	in over 150,000 evaluation instances. We iden-
22	tify Judge-Level, Candidate-Level, and Task-
23	Level factors contributing to bias. The findings
24	confirm that position bias is not due to random
25	chance and varies significantly across judges
26	and tasks. While position bias is weakly influ-
27	enced by the length of prompt components, it is
28	strongly affected by the quality gap between so-
29	lutions. Our agreement and disagreement anal-
30	ysis among judges further provides insights into
31	the distribution of judging difficulty across the
32	dataset, and highlights the potential for dataset
33	modifications.

... [84727 more characters cut]
```

</details>

**tool call:** Bash

```
cd "~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad" && python -c "
import fitz,sys
d=fitz.open(sys.argv[1])
for i in [8,14,17,18,21,22,23]:
    d[i-1].get_pixmap(dpi=110).save(f'jtj_p{i}.png')
" "game2/papers/3D papers after dec 18/Judging the judges.pdf"; ls jtj_p*
```

<details><summary>result: Bash</summary>

```
jtj_p14.png
jtj_p17.png
jtj_p18.png
jtj_p21.png
jtj_p22.png
jtj_p23.png
jtj_p8.png
```

</details>

**tool call:** Read `~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\jtj_p21.png`

```
{
 "file_path": "~\\AppData\\Local\\Temp\\claude\\<project>\\973f622f-d712-401c-8841-0f64e7abd347\\scratchpad\\jtj_p21.png"
}
```

<details><summary>result: Read `~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\jtj_p21.png`</summary>

```
[image viewed by the agent; not embedded]
```

</details>

**tool call:** Read `~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\jtj_p22.png`

```
{
 "file_path": "~\\AppData\\Local\\Temp\\claude\\<project>\\973f622f-d712-401c-8841-0f64e7abd347\\scratchpad\\jtj_p22.png"
}
```

<details><summary>result: Read `~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\jtj_p22.png`</summary>

```
[image viewed by the agent; not embedded]
```

</details>

**tool call:** Read `~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\jtj_p23.png`

```
{
 "file_path": "~\\AppData\\Local\\Temp\\claude\\<project>\\973f622f-d712-401c-8841-0f64e7abd347\\scratchpad\\jtj_p23.png"
}
```

<details><summary>result: Read `~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\jtj_p23.png`</summary>

```
[image viewed by the agent; not embedded]
```

</details>

**tool call:** Read `~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\jtj_p8.png`

```
{
 "file_path": "~\\AppData\\Local\\Temp\\claude\\<project>\\973f622f-d712-401c-8841-0f64e7abd347\\scratchpad\\jtj_p8.png"
}
```

<details><summary>result: Read `~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\jtj_p8.png`</summary>

```
[image viewed by the agent; not embedded]
```

</details>

**tool call:** Read `~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\jtj_p14.png`

```
{
 "file_path": "~\\AppData\\Local\\Temp\\claude\\<project>\\973f622f-d712-401c-8841-0f64e7abd347\\scratchpad\\jtj_p14.png"
}
```

<details><summary>result: Read `~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\jtj_p14.png`</summary>

```
[image viewed by the agent; not embedded]
```

</details>

**tool call:** Bash

```
ls "game2/swarm/reference/m-judge/" 2>&1 | head; ls "game2/site/docs/" | head -50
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

**tool call:** Write `game2\site\docs\judging-the-judges.md`

```
{
 "file_path": "game2\\site\\docs\\judging-the-judges.md",
 "content": "---\nslug: judging-the-judges\ntitle: \"Judging the Judges: A Systematic Study of Position Bias in LLM-as-a-Judge\"\nauthors: Lin Shi, Chiyu Ma, Wenhua Liang, Xingjian Diao, Weicheng Ma, Soroush Vosoughi (Dartmouth College)\nvenue_year: arXiv preprint (arXiv:2406.07791v9, cs.CL), 11 Nov 2025\npages: 23\ntags: [llm-as-a-judge, position-bias, pairwise-comparison, listwise-comparison, evaluation-metrics, judge-reliability, repetition-stability, preference-fairness, inter-judge-agreement, benchmark-design]\none_line: A 15-judge, 150k-instance study of position bias in pairwise and list-wise LLM judging. It adds three metrics (repetition stability, position consistency, preference fairness) and shows the bias is systematic, depends on judge and task, and grows sharply as the quality gap between candidates shrinks.\n---\n\n# Judging the Judges: A Systematic Study of Position Bias in LLM-as-a-Judge\n\n> **TL;DR:** The authors test position bias in 15 LLM judges (GPT, Claude, Gemini, Llama), plus 7 more open models in the appendix. The tests run on MTBench and DevBench (22 tasks, about 40 
... [22973 more characters cut]
```

<details><summary>result: Write `game2\site\docs\judging-the-judges.md`</summary>

```
File created successfully at: game2\site\docs\judging-the-judges.md (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Write `game2\swarm\reference\m-judge\paper_judging-the-judges.md`

```
{
 "file_path": "game2\\swarm\\reference\\m-judge\\paper_judging-the-judges.md",
 "content": "# Judging the Judges (Shi et al., arXiv:2406.07791v9): extraction for the M-JUDGE rebuild\n\nFull note: `site/docs/judging-the-judges.md`. This paper studies text judges only, but its metrics carry over unchanged to vision pairwise A/B.\n\n## Metric definitions (copy these)\n- **Repetition Stability (RS)**: send the identical query n_j times and keep the share taken by the modal answer, then average over queries (Eq. 1, p. 3).\n  - `RS = mean_j( max_k count_jk / n_j )`.\n  - Chance level is about 1/|options|. A value of 1.0 means the judge is perfectly stable.\n  - The paper's protocol is 3 trials at temperature 1 (p. 5).\n- **Position Consistency (PC)**: the share of permutation series that pick the same winner (Eq. 2, p. 3).\n  - Pairwise, consistent pairs (original, swapped) are (A,B), (B,A) and (C,C).\n  - Primacy pairs are (A,A), (A,C) and (C,A). Recency pairs are (B,B), (B,C) and (C,B) (Fig. 1b, p. 2).\n- **Preference Fairness (PF)** (Eq. 3, p. 4):\n  - `PF_raw = rcn*irr - pcn*ipr`.\n    - pcn and rcn are primacy/recency pair counts divided by all pairs.\
... [7843 more characters cut]
```

<details><summary>result: Write `game2\swarm\reference\m-judge\paper_judging-the-judges.md`</summary>

```
File created successfully at: game2\swarm\reference\m-judge\paper_judging-the-judges.md (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Bash

```
wc -w "game2/swarm/reference/m-judge/paper_judging-the-judges.md"
```

<details><summary>result: Bash</summary>

```
1514 game2/swarm/reference/m-judge/paper_judging-the-judges.md
```

</details>

**tool call:** Bash

```
cd "game2/swarm/reference/m-judge/" && python - <<'EOF'
p='paper_judging-the-judges.md'
s=open(p,encoding='utf-8').read()
rep=[
("Full note: `site/docs/judging-the-judges.md`. Text judges only, but the metrics transfer unchanged to vision pairwise A/B.","Full note: `site/docs/judging-the-judges.md`."),
(" Paper protocol: 3 trials, temperature 1 (p. 5).",""),
(" ±1 = PC 0 and all one side. PC = 1 ⇒ PF = 0. List-wise: slot 1 = primacy, any other = recency.",""),
("\n- PF also improves with δq but weaker and judge-dependent (GPT stays ≈0 throughout) (pp. 7, 16). Length: very weak (p. 7).",""),
("- **What reduces bias** (paper): a more capable judge (best PC 0.82–0.89 pairwise, Table 2); larger quality gap; pairwise over list-wise (list-wise PC drops 0.07–0.36, Table 2); majority vote over cross-family judges (>95% of instances, p. 15); inconsistency-as-tie instead of discarding (pp. 5, 13). **Not** effective: prompting \"avoid position bias\" (all templates already had it, pp. 21–23).",
 "- **Reduces bias:** stronger judge; larger quality gap; pairwise over list-wise (list-wise PC −0.07…−0.36, Table 2); cross-family majority vote (p. 15). Prompting \"avoid pos
... [200 more characters cut]
```

<details><summary>result: Bash</summary>

```
Traceback (most recent call last):
  File "<stdin>", line 12, in <module>
AssertionError: Full note: `site/docs/judging-the-judges
1514 paper_judging-the-judges.md
```

</details>

**tool call:** Write `game2\swarm\reference\m-judge\paper_judging-the-judges.md`

```
{
 "file_path": "game2\\swarm\\reference\\m-judge\\paper_judging-the-judges.md",
 "content": "# Judging the Judges (Shi et al., arXiv:2406.07791v9): extraction for the M-JUDGE rebuild\n\nFull note: `site/docs/judging-the-judges.md`. The paper tests text judges only, but its metrics apply unchanged to vision pairwise A/B.\n\n## Metric definitions\n- **Repetition Stability (RS)** (Eq. 1, p. 3; the paper writes it as \"RC\"):\n  - Formula: `RS = mean_j( max_k count_jk / n_j )`, the share of the modal answer over identical re-queries.\n  - Range: chance level is about 1/|options|; 1.0 means fully stable.\n  - Paper protocol: 3 trials at temperature 1 (p. 5).\n- **Position Consistency (PC)** (Eq. 2, p. 3): the share of order-permuted series that pick the same winner.\n  - Pairs are (original, swapped). Consistent pairs are (A,B), (B,A) and (C,C).\n  - Primacy pairs are (A,A), (A,C) and (C,A). Recency pairs are (B,B), (B,C) and (C,B) (Fig. 1b, p. 2).\n- **Preference Fairness (PF)** (Eq. 3, p. 4):\n  - Raw score: `PF_raw = rcn*irr − pcn*ipr`.\n    - pcn and rcn are the primacy and recency pair counts, divided by all pairs.\n    - ipr and irr are the primacy an
... [6731 more characters cut]
```

<details><summary>result: Write `game2\swarm\reference\m-judge\paper_judging-the-judges.md`</summary>

```
The file game2\swarm\reference\m-judge\paper_judging-the-judges.md has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Bash

```
wc -w "game2/swarm/reference/m-judge/paper_judging-the-judges.md"
```

<details><summary>result: Bash</summary>

```
1335 game2/swarm/reference/m-judge/paper_judging-the-judges.md
```

</details>

**tool call:** Bash

```
cd "game2/swarm/reference/m-judge/" && python - <<'EOF'
p='paper_judging-the-judges.md'
s=open(p,encoding='utf-8').read()
cut=["| Gemini-1.5-pro | .97/.87 | .62/.84 | .23/.03 |\n",
"| Claude-3-Haiku | .89/.90 | .57/.23 | .18/.75 |\n",
"- Li et al., *Split and Merge: Aligning Position Biases*, 2023, arXiv:2310.01432.\n",
"- Liusie et al., *LLM Comparative Assessment*, 2024, arXiv:2307.07889.\n",
"    - The paper itself relies on benchmarks with prior human validation (p. 5; App. F, p. 19).\n",
"- Prompt length has only a very weak effect (p. 7).\n",
"- **List-wise PC:** Claude-3.5-Sonnet 0.67, GPT-4o 0.68, Gemini-1.5-pro 0.55.\n",
" The paper tests text judges only, but its metrics apply unchanged to vision pairwise A/B.",
]
for c in cut:
    assert c in s, c
    s=s.replace(c,"")
open(p,'w',encoding='utf-8').write(s)
EOF
wc -w paper_judging-the-judges.md; grep -oE "[A-Za-z0-9]+" paper_judging-the-judges.md | wc -l
```

<details><summary>result: Bash</summary>

```
1244 paper_judging-the-judges.md
1276
```

</details>

**tool call:** Bash

```
cd "game2/swarm/reference/m-judge/" && python - <<'EOF'
p='paper_judging-the-judges.md'
s=open(p,encoding='utf-8').read()
cut=["- **Does not help:** telling the judge \"avoid position bias\". Every template in the paper already said it (pp. 21–23).\n",
"  - Counting an inconsistent pair as a tie instead of discarding it (pp. 5, 13).\n",
"  - Paper protocol: 3 trials at temperature 1 (p. 5).\n",
"    - Log the per-pair disagreement count and inter-judge agreement (p. 14).\n",
"- Zheng et al., *Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena*, 2023, arXiv:2306.05685 (PC metric, tie convention, Arena Elo/BT).\n"]
for c in cut:
    assert c in s, c
    s=s.replace(c,"")
s=s.replace("## Cited papers worth reading\n","## Cited papers worth reading\n- Zheng et al., *Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena*, 2023, arXiv:2306.05685.\n")
open(p,'w',encoding='utf-8').write(s)
EOF
wc -w paper_judging-the-judges.md
```

<details><summary>result: Bash</summary>

```
1182 paper_judging-the-judges.md
```

</details>

## Agent

I read all 23 pages and wrote both files. Pages 21–23 are images, so I rendered them to read the judge prompts. Top 5 requirements for game2:

1. **Judge every pair in both orders.** Log the raw choice pair; if the orders disagree, score it as a 0.5 tie and never drop it (pp. 3, 5, 13).
2. **Check repeatability every round.** Re-ask about 12 fixed pairs 3 times. Below 0.85 agreement, or above a 0.05 error rate (my threshold, not the paper's), the round is void (pp. 5–7).
3. **Log position consistency by quality gap and material.** On far-apart ladder rungs, below 0.8 means the judge is unusable for that material (Table 2, Fig. 2e).
4. **Log preference fairness every round.** Flag a lean toward one slot above 0.2; high consistency does not guarantee fairness (pp. 4, 6).
5. **Use the ladder to find where the judge stops telling rungs apart.** Win rates of 0.4–0.6 mark that zone, where position bias is worst. Report each asset as a position between rungs, not a win rate against the reference (p. 7).

Files are in `game2`:
- `site\docs\judging-the-judges.md`
- `swarm\reference\m-judge\paper_judging-the-judges.md`
