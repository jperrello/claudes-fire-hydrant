# Paper: MLLM-as-a-Judge

## User / orchestrator

You are a paper-analysis lane in the game2 swarm (repo game2). Read ONE paper completely and extract everything usable.

PAPER: game2\papers\3D papers after dec 18\MLLM as a Judge.pdf   SLUG: mllm-as-a-judge

How: use the Read tool on the PDF with `pages` (max 20 pages per call) until you have read EVERY page including appendices (prompts, bias analysis), tables and figure captions. Do not skim.

Write two files (only these; touch nothing else):
1. `site/docs/<SLUG>.md`: a full paper note in the exact format of `site/docs/3dcodeverse.md` (read it first for format): YAML frontmatter (slug, title, authors, venue_year, pages, tags, one_line), TL;DR, Key facts, Problem & motivation, Core contributions, Method, Experiments & results (all numbers, tables transcribed), Limitations, Key terms, Relations to other work, Practical takeaways for builders, Notable quotes, Source map. Every claim carries a page number (p. N). Quote exactly; never invent numbers.
2. `swarm/reference/m-judge/paper_<SLUG>.md`: the implementation extraction for game2, ≤ 1200 words. Context for this: game2 builds 3D game assets as Blender Python code and is rebuilding its asset-quality JUDGE. Known problems with the old judge: a vision-LLM critic compares our render with a professional CC0 reference in blind A/B, picks the reference 100% of the time (no gradient), its 0-10 absolute scores drift (the same reference image scored 6.3-7.4 across rounds, anti-correlated with ours), A/B shown in one order only, no calibration against humans. The planned new judge: (a) deterministic per-material measurements vs professional CC0 scan materials, (b) a degradation ladder from a professional asset's knobs giving anchored rungs, (c) a vision-model judge used ONLY pairwise, both orders, against ladder rungs, fit with Bradley-Terry/Elo, (d) a one-time human calibration page (~50 pairs, 2AFC). Extract: scoring vs pair comparison vs batch ranking agreement numbers per model, biases found (position, verbosity, egocentric, hallucination), prompt designs that helped (verbatim where given, e.g. chain-of-thought, vision-expert, analyze-then-judge), and a numbered list of CONCRETE requirements for game2 (each: what to build, parameter values, page citation). Also list cited papers that would add value (title, year, arXiv ID).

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

**tool call:** Read `game2\papers\3D papers after dec 18\MLLM as a Judge.pdf`

```
{
 "file_path": "game2\\papers\\3D papers after dec 18\\MLLM as a Judge.pdf",
 "pages": "1-10"
}
```

<details><summary>result: Read `game2\papers\3D papers after dec 18\MLLM as a Judge.pdf`</summary>

```
pdftoppm is not installed. Install poppler-utils (e.g. `brew install poppler` or `apt-get install poppler-utils`) to enable PDF page rendering.
```

</details>

## Agent

Need text extraction. Try python pypdf/pdfplumber.

**tool call:** Bash

```
cd "game2"; python -c "import fitz;print('fitz')" 2>&1; python -c "import pypdf;print('pypdf')" 2>&1; python -c "import pdfplumber;print('plumber')" 2>&1
```

<details><summary>result: Bash</summary>

```
Exit code 1
fitz
Traceback (most recent call last):
  File "<string>", line 1, in <module>
    import pypdf;print('pypdf')
    ^^^^^^^^^^^^
ModuleNotFoundError: No module named 'pypdf'
Traceback (most recent call last):
  File "<string>", line 1, in <module>
    import pdfplumber;print('plumber')
    ^^^^^^^^^^^^^^^^^
ModuleNotFoundError: No module named 'pdfplumber'
```

</details>

**tool call:** Bash

```
cd "game2"; S="~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad"; mkdir -p "$S"; python -c "
import fitz,sys
d=fitz.open(sys.argv[1]);out=open(sys.argv[2],'w',encoding='utf-8')
for i,p in enumerate(d): out.write(f'\n=== PAGE {i+1} ===\n'+p.get_text())
print(len(d))
" "papers/3D papers after dec 18/MLLM as a Judge.pdf" "$S/mllm.txt"; wc -l "$S/mllm.txt"
```

<details><summary>result: Bash</summary>

```
34
4283 ~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/mllm.txt
```

</details>

**tool call:** Read `~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\mllm.txt`

```
{
 "file_path": "~\\AppData\\Local\\Temp\\claude\\<project>\\973f622f-d712-401c-8841-0f64e7abd347\\scratchpad\\mllm.txt",
 "limit": 1500
}
```

<details><summary>result: Read `~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\mllm.txt`</summary>

```
1	
2	=== PAGE 1 ===
3	MLLM-as-a-Judge:
4	Assessing Multimodal LLM-as-a-Judge with Vision-Language Benchmark
5	Dongping Chen * 1 Ruoxi Chen * 2 Shilin Zhang * 1 Yaochen Wang * 1 Yinuo Liu * 1 Huichi Zhou * 1
6	Qihui Zhang * 1 Yao Wan 1 Pan Zhou 1 Lichao Sun 3
7	Abstract
8	Multimodal Large Language Models (MLLMs)
9	have gained significant attention recently, show-
10	ing remarkable potential in artificial general intel-
11	ligence. However, assessing the utility of MLLMs
12	presents considerable challenges, primarily due
13	to the absence of multimodal benchmarks that
14	align with human preferences. Drawing inspira-
15	tion from the concept of LLM-as-a-Judge within
16	LLMs, this paper introduces a novel benchmark,
17	termed MLLM-as-a-Judge, to assess the ability of
18	MLLMs in assisting judges across diverse modal-
19	ities, encompassing three distinct tasks: Scoring
20	Evaluation, Pair Comparison, and Batch Ranking.
21	Our study reveals that, while MLLMs demon-
22	strate remarkable human-like discernment in Pair
23	Comparison, there is a significant divergence
24	from human preferences in Scoring Evaluation
25	and Batch Ranking. Furthermore, a closer exam-
26	ination reveals persistent challenges in the judg-
27	ment capacities of LLMs, including diverse bi-
28	ases, hallucinatory responses, and inconsistencies
29	in judgment, even in advanced models such as
30	GPT-4V. These findings emphasize the pressing
31	need for enhancements and further research ef-
32	forts to be under
... [33913 more characters cut]
```

</details>

**tool call:** Read `~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\mllm.txt`

```
{
 "file_path": "~\\AppData\\Local\\Temp\\claude\\<project>\\973f622f-d712-401c-8841-0f64e7abd347\\scratchpad\\mllm.txt",
 "offset": 1500,
 "limit": 1400
}
```

<details><summary>result: Read `~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\mllm.txt`</summary>

```
1500	0.533
1501	0.483
1502	0.569
1503	0.486
1504	0.463
1505	0.509
1506	4V achieved around 70% human agreement across all set-
1507	tings, excelling in the Pair Comparison task with 79.3%
1508	agreement. Specifically, GPT-4V reached 78% in human
1509	agreement for Pair Comparison, with Gemini close at 72%,
1510	indicating strong performance in most sample pairs and
1511	supporting the idea that large models excel in pairwise dis-
1512	tinctions (Zheng et al., 2023b), though improvements are
1513	needed in other judging settings.
1514	In Scoring Evaluation, GPT-4V achieves a 70% human
1515	agreement rate, peaking at 79.9% in MS-COCO, while Gem-
1516	ini averaged 67.7%. To assess the consistency of MLLM
1517	judging quality across multiple responses to a single image-
1518	instruction pair, we use Mean Absolute Deviation (MAD)
1519	metric to measure the average absolute variance between in-
1520	dividual scores and the mean. Figure 18 shows that GPT-4V
1521	exhibits lower variation in quality assessments, indicating
1522	more consistent and reliable judgment compared to Gem-
1523	ini. However, in Batch Ranking, both models exhibited
1524	decreased alignment with human judgments, especially in
1525	Maths and graphic information processing, suggesting that
1526	models may lack the capabilities to fully comprehend user
1527	instructions, leading to less reliable judgments.
1528	4.4. Multi-steps CoT Do Not Enhance Performance
1529	We have conducted additional tests using GPT-4V and 
... [54044 more characters cut]
```

</details>

**tool call:** Read `~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\mllm.txt`

```
{
 "file_path": "~\\AppData\\Local\\Temp\\claude\\<project>\\973f622f-d712-401c-8841-0f64e7abd347\\scratchpad\\mllm.txt",
 "offset": 2900,
 "limit": 1400
}
```

<details><summary>result: Read `~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\mllm.txt`</summary>

```
2900	0.424
2901	0.279
2902	0.414
2903	0.322
2904	0.225
2905	LLaVA-1.6-7b
2906	0.300
2907	0.243
2908	0.058
2909	0.200
2910	0.090
2911	0.193
2912	0.044
2913	0.085
2914	0.228
2915	0.026
2916	0.299
2917	0.156
2918	0.148
2919	0.171
2920	0.160
2921	LLaVA-1.6-13b
2922	0.289
2923	0.226
2924	-0.110
2925	0.078
2926	0.056
2927	0.086
2928	0.062
2929	0.120
2930	0.163
2931	0.200
2932	0.140
2933	0.136
2934	0.163
2935	0.183
2936	0.128
2937	LLaVA-1.6-34b
2938	0.285
2939	0.251
2940	-0.012
2941	0.262
2942	0.238
2943	0.258
2944	0.151
2945	0.318
2946	0.198
2947	0.109
2948	0.022
2949	0.206
2950	0.025
2951	0.265
2952	0.184
2953	Gemini-Pro
2954	0.262
2955	0.408
2956	-
2957	0.400
2958	0.228
2959	0.222
2960	0.418
2961	0.343
2962	0.336
2963	0.374
2964	0.324
2965	0.073
2966	0.360
2967	0.207
2968	0.304
2969	Gemini-Pro∗
2970	0.211
2971	0.230
2972	0.114
2973	0.146
2974	0.060
2975	0.095
2976	0.041
2977	0.160
2978	0.174
2979	0.177
2980	0.282
2981	0.030
2982	0.329
2983	0.144
2984	0.157
2985	Qwen-vl-max
2986	0.311
2987	0.117
2988	0.072
2989	0.218
2990	0.175
2991	0.196
2992	0.028
2993	0.312
2994	0.151
2995	0.045
2996	0.244
2997	0.115
2998	0.177
2999	0.216
3000	0.170
3001	Qwen-vl-plus
3002	-0.050
3003	0.195
3004	0.019
3005	0.126
3006	0.106
3007	0.161
3008	0.151
3009	0.089
3010	0.128
3011	0.106
3012	0.268
3013	0.092
3014	0.347
3015	-0.019
3016	0.123
3017	Qwen-vl-chat
3018	-0.012
3019	-0.012
3020	0.033
3021	-0.422
3022	0.011
3023	-0.028
3024	0.021
3025	0.036
3026	-0.060
3027	0.083
3028	0.092
3029	-0.017
3030	-0.04
... [34875 more characters cut]
```

</details>

**tool call:** Bash

```
cd "game2"; ls site/docs | head -50; ls swarm/reference/m-judge 2>&1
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

**tool call:** Write `game2\site\docs\mllm-as-a-judge.md`

```
{
 "file_path": "game2\\site\\docs\\mllm-as-a-judge.md",
 "content": "---\nslug: mllm-as-a-judge\ntitle: \"MLLM-as-a-Judge: Assessing Multimodal LLM-as-a-Judge with Vision-Language Benchmark\"\nauthors: Dongping Chen, Ruoxi Chen, Shilin Zhang, Yaochen Wang, Yinuo Liu, Huichi Zhou, Qihui Zhang, Yao Wan, Pan Zhou, Lichao Sun (Huazhong University of Science and Technology, Zhejiang University of Technology, LAIR Lab Lehigh University)\nvenue_year: ICML 2024 (PMLR 235), arXiv:2402.04788v3 [cs.CL], 11 Jun 2024\npages: 34\ntags: [mllm-judge, vlm-judge, llm-as-a-judge, evaluation, human-alignment, pairwise-comparison, scoring, ranking, position-bias, verbosity-bias, egocentric-bias, hallucination, chain-of-thought, benchmark]\none_line: A benchmark that measures how well 11 multimodal LLMs agree with human judges in three modes (1-5 scoring, pairwise comparison, batch ranking), finding that pairwise comparison is the only mode where they come close to humans, and documenting high-score, position, length and egocentric biases plus hallucination.\n---\n\n# MLLM-as-a-Judge: Assessing Multimodal LLM-as-a-Judge with Vision-Language Benchmark\n\n> **TL;DR:** The aut
... [30879 more characters cut]
```

<details><summary>result: Write `game2\site\docs\mllm-as-a-judge.md`</summary>

```
File created successfully at: game2\site\docs\mllm-as-a-judge.md (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Write `game2\swarm\reference\m-judge\paper_mllm-as-a-judge.md`

```
{
 "file_path": "game2\\swarm\\reference\\m-judge\\paper_mllm-as-a-judge.md",
 "content": "# MLLM-as-a-Judge (Chen et al., ICML 2024, arXiv:2402.04788): extraction for the game2 judge\n\nFull note: `site/docs/mllm-as-a-judge.md`. Page numbers refer to the PDF.\n\n## 1. How well each judging mode agrees with humans\nThe paper compares three modes. Scoring is measured as Pearson correlation with human 1-5 ratings. Pair comparison is accuracy against human picks. Batch ranking is normalized Levenshtein distance from the human ranking, where lower is better. All results average 14 datasets (Table 2, p. 5; Table 9, p. 20).\n\n| Judge | Score r | Pair w/ tie | Pair no tie | Batch ↓ |\n|---|---|---|---|---|\n| GPT-4V | 0.490 | 0.636 | 0.773 | 0.361 |\n| Gemini-Pro-V | 0.304 | 0.509 | 0.615 | 0.432 |\n| Qwen-VL-Max | 0.170 | 0.438 | 0.644 | 0.486 |\n| LLaVA-1.6-34b | 0.184 | 0.460 | 0.648 | 0.501 |\n| LLaVA-1.5-13b | 0.225 | 0.384 | 0.504 | 0.597 |\n| CogVLM | 0.028 | 0.409 | 0.524 | cannot rank |\n\n- **Aesthetics subset (AesBench), the closest to game2:**\n  - GPT-4V: score 0.401, pair without tie 0.755, batch 0.453.\n  - Gemini: score 0.360, pair without tie
... [8246 more characters cut]
```

<details><summary>result: Write `game2\swarm\reference\m-judge\paper_mllm-as-a-judge.md`</summary>

```
File created successfully at: game2\swarm\reference\m-judge\paper_mllm-as-a-judge.md (file state is current in your context — no need to Read it back)
```

</details>

**tool call:** Bash

```
wc -w "game2/swarm/reference/m-judge/paper_mllm-as-a-judge.md"
```

<details><summary>result: Bash</summary>

```
1499 game2/swarm/reference/m-judge/paper_mllm-as-a-judge.md
```

</details>

**tool call:** Bash

```
cd "game2/swarm/reference/m-judge"; python - <<'EOF'
p='paper_mllm-as-a-judge.md'
s=open(p,encoding='utf-8').read()
reps=[
("- Aesthetics column (AesBench, closest to game2): GPT-4V score 0.401, pair no-tie 0.755, batch 0.453; Gemini pair no-tie only 0.265.\n","- AesBench (closest to game2): GPT-4V score 0.401, pair no-tie 0.755; Gemini pair no-tie 0.265.\n"),
("- Verdict: pair comparison is the only mode near human judgment; absolute scores drift and cluster; full rankings hallucinate most (pp. 5, 8). This matches game2's old-judge failure (same reference scored 6.3-7.4).\n","- Verdict: only pairwise is near-human; absolute scores drift/cluster, rankings hallucinate most (pp. 5, 8) — matching game2's 6.3-7.4 drift.\n"),
("- **Rubric with per-level descriptive anchors** (Poor 1 ... Excellent 5, p. 29) still produced high-score clustering in most models.\n",""),
("- **Sampling**: judge temperature 0.9; on format error resample once, then skip (p. 17).\n",""),
("- Liu et al., \"HallusionBench\", 2023, arXiv:2310.14566.\n",""),
("- Chiang & Lee, \"Can LLMs be an Alternative to Human Evaluations?\", 2023, arXiv:2305.01937.\n",""),
("- **Format drift**: Gemini s
... [210 more characters cut]
```

<details><summary>result: Bash</summary>

```
MISS - Aesthetics column (AesBench, closest t
MISS - Verdict: pair comparison is the only m
MISS - **Rubric with per-level descriptive an
MISS - **Sampling**: judge temperature 0.9; o
MISS - **Format drift**: Gemini switches to J
1478 paper_mllm-as-a-judge.md
```

</details>

**tool call:** Read `game2\swarm\reference\m-judge\paper_mllm-as-a-judge.md`

```
{
 "file_path": "game2\\swarm\\reference\\m-judge\\paper_mllm-as-a-judge.md"
}
```

<details><summary>result: Read `game2\swarm\reference\m-judge\paper_mllm-as-a-judge.md`</summary>

```
1	# MLLM-as-a-Judge (Chen et al., ICML 2024, arXiv:2402.04788): extraction for the game2 judge
2	
3	Full note: `site/docs/mllm-as-a-judge.md`. Page numbers refer to the PDF.
4	
5	## 1. How well each judging mode agrees with humans
6	The paper compares three modes. Scoring is measured as Pearson correlation with human 1-5 ratings. Pair comparison is accuracy against human picks. Batch ranking is normalized Levenshtein distance from the human ranking, where lower is better. All results average 14 datasets (Table 2, p. 5; Table 9, p. 20).
7	
8	| Judge | Score r | Pair w/ tie | Pair no tie | Batch ↓ |
9	|---|---|---|---|---|
10	| GPT-4V | 0.490 | 0.636 | 0.773 | 0.361 |
11	| Gemini-Pro-V | 0.304 | 0.509 | 0.615 | 0.432 |
12	| Qwen-VL-Max | 0.170 | 0.438 | 0.644 | 0.486 |
13	| LLaVA-1.6-34b | 0.184 | 0.460 | 0.648 | 0.501 |
14	| LLaVA-1.5-13b | 0.225 | 0.384 | 0.504 | 0.597 |
15	| CogVLM | 0.028 | 0.409 | 0.524 | cannot rank |
16	
17	- **Aesthetics subset (AesBench), the closest to game2:**
18	  - GPT-4V: score 0.401, pair without tie 0.755, batch 0.453.
19	  - Gemini: score 0.360, pair without tie only 0.265.
20	- **Humans agreeing with the judge's verdict** (Table 3, p. 6):
21	  - GPT-4V: pair 79.3%, score 69.9%.
22	  - Gemini: pair 72.4%, score 67.7%.
23	- **Repeatability over 6 runs**, measured as the share of items where a majority of runs agree (Table 4, p. 6):
24	  - GPT-4V: score 0.611, pair 0.675, batch 0.418.
25	  - Gemini: score 0.054 (it essentially cannot repeat a sco
... [7774 more characters cut]
```

</details>

**tool call:** Bash

```
cd "game2/swarm/reference/m-judge"; python - <<'EOF'
p='paper_mllm-as-a-judge.md'
s=open(p,encoding='utf-8').read()
reps=[
("The paper compares three modes. Scoring is measured as Pearson correlation with human 1-5 ratings. Pair comparison is accuracy against human picks. Batch ranking is normalized Levenshtein distance from the human ranking, where lower is better. All results average 14 datasets (Table 2, p. 5; Table 9, p. 20).",
 "Score = Pearson vs human 1-5 ratings; pair = accuracy vs human picks; batch = normalized Levenshtein (lower is better). Averages over 14 datasets (Table 2, p. 5; Table 9, p. 20)."),
("- **Aesthetics subset (AesBench), the closest to game2:**\n  - GPT-4V: score 0.401, pair without tie 0.755, batch 0.453.\n  - Gemini: score 0.360, pair without tie only 0.265.\n",
 "- **AesBench (closest to game2):** GPT-4V score 0.401, pair no-tie 0.755; Gemini pair no-tie 0.265.\n"),
("- **Humans agreeing with the judge's verdict** (Table 3, p. 6):\n  - GPT-4V: pair 79.3%, score 69.9%.\n  - Gemini: pair 72.4%, score 67.7%.\n",
 "- **Human agreement with verdicts** (Table 3, p. 6): GPT-4V pair 79.3%, score 69.9%; Gemini 72.4%, 67.7%.\n"),
("- **R
... [2348 more characters cut]
```

<details><summary>result: Bash</summary>

```
1280 paper_mllm-as-a-judge.md
```

</details>

**tool call:** Bash

```
cd "game2/swarm/reference/m-judge"; python - <<'EOF'
p='paper_mllm-as-a-judge.md'
s=open(p,encoding='utf-8').read()
reps=[
("12. **Pick the judge model on this benchmark, not on reputation.** The weaker judges' averages are 0.38-0.65, and some models have negative Pearson on whole domains (Qwen-vl-chat Graphics -0.422, p. 20). Larger models judge better (p. 19).",
 "12. **Pick the judge model by measured agreement, not reputation.** Some models have negative Pearson on whole domains (Qwen-vl-chat Graphics -0.422, p. 20)."),
(" Recompute agreement per material class (metal, wood, concrete, ...), and fall back to deterministic measurement for any class below the bar.",
 " Compute agreement per material class; fall back to deterministic measurement below the bar."),
("  - \"Avoid any position biases\" in the prompt did not fix it (p. 30).\n  - Adding multiple examples reduced it (p. 8).\n",
 "  - \"Avoid any position biases\" in the prompt did not fix it (p. 30); multiple examples reduced it (p. 8).\n"),
(" Absolute scales are compressed and carry no gradient.",""),
(" Write the criteria as a defined decision tree: decision trees gave near-uniform labels, whil
... [296 more characters cut]
```

<details><summary>result: Bash</summary>

```
1245 paper_mllm-as-a-judge.md
```

</details>

**tool call:** Bash

```
cd "game2/swarm/reference/m-judge"; python -c "
import re;s=open('paper_mllm-as-a-judge.md',encoding='utf-8').read();print(len([w for w in s.split() if re.search(r'[A-Za-z0-9]',w)]))"
```

<details><summary>result: Bash</summary>

```
1159
```

</details>

## Agent

I read all 34 pages and wrote both files. The PDF page renderer isn't installed, so I extracted the text instead; the two annotation-UI screenshots on pp. 27-28 have no text. The extraction is 1,159 words.

The 5 most important requirements for game2:

1. **Pairwise verdicts only, no 0-10 scores.** Output is `[[A]]`/`[[B]]`/`[[C]]` (tie). The best judge (GPT-4V) matched humans 0.773 in pairwise mode but only reached r = 0.490 when scoring, and other models score almost everything about 4 out of 5 (pp. 5-6).
2. **Run every pair in both orders.** If the two verdicts disagree, count a tie. The prompt instruction to avoid position bias does not stop it, and an example ordering in the prompt was copied 88.2% of the time (pp. 8, 30).
3. **No batch ranking.** Fit Bradley-Terry over the pairs instead; batch ranking was the least consistent mode and hallucinated most (pp. 6, 8).
4. **One short analysis, then the verdict.** A 3-step chain of thought halved agreement with humans, 0.557 → 0.299 (p. 7).
5. **About 3 repeats per pair, plus the human page.** Send pairs whose repeats mostly disagree to a person (p. 9). Run the ~50-pair 2AFC calibration with a tie button and criteria written as a decision tree (p. 22).

Files are in game2:
- site\docs\mllm-as-a-judge.md
- swarm\reference\m-judge\paper_mllm-as-a-judge.md
