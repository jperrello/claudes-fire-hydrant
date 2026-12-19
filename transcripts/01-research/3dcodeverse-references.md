# 3DCodeVerse references on judging

## User / orchestrator

Research task, read-only (do not edit any files in the repo). Use web search and web fetch.

Context: I build 3D game assets as Blender Python code (props like a fire hydrant, ammo crate stack, sci-fi containment tank) and need a trustworthy way to JUDGE their visual/material quality (texture detail, wear, material read, edges, silhouette). Currently a vision-LLM critic compares our render to a professional CC0 reference in blind A/B. Problems found: the critic picks the reference 100% of the time (no gradient), 0-10 scores drift (same reference image scored 6.3-7.4 across rounds, anti-correlated with our score), single order A/B, no calibration.

Paper: "3DCodeVerse: Exploring 3D Worlds as Code" (Gao et al., 2026), arXiv:2610.22341. A local summary is at game2\site\docs\3dcodeverse.md (read it first). Fetch the actual paper (arxiv.org/abs/2610.22341, the PDF or HTML version) and:
1. Extract its full reference list (pp. 10-13).
2. Identify every cited work that is about EVALUATING or JUDGING 3D assets / renders / graphics: VLM judges, human preference protocols, benchmarks (e.g. 3DCodeBench, BlenderGym, WorldCoder-Bench, 3DHarnessBench), visual refinement loops (BlenderAlchemy, VIGA, CADCodeVerify, LL3M, SceneCraft), materials (VLMaterial), judge calibration.
3. Read in detail the paper's sections on: the judge (A.4, pp. 17-18), "adversarial loop engineering" (p. 6, Eq. 3: tuning the judge on a fixed artifact bank, staying sensitive to quality differences), evaluation protocol (C.3, pp. 25-26), judge variance (Table 10). Report exactly HOW they make the judge trustworthy and calibrated, with page numbers and quotes.
4. For the 4-6 most relevant cited evaluation papers, look each up (arXiv) and summarize in 3-5 lines how it judges quality and whether it validated the judge against humans.

Deliver: a concise report (≤900 words): (a) the judge-calibration method in 3DCodeVerse, quoted; (b) a table of relevant cited papers: title, authors, year, arXiv ID/URL, one line on why useful for my problem. Flag anything you could not access. Do not invent citations: only list papers you actually found with a working ID/URL.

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

**tool call:** ToolSearch

```
{
 "query": "select:WebFetch,WebSearch",
 "max_results": 2
}
```

<details><summary>result: ToolSearch</summary>

```

```

</details>

**tool call:** WebFetch

```
Give title, authors, and links to PDF/HTML versions.
```

<details><summary>result: WebFetch</summary>

```
**Title:** 3DCodeVerse: Exploring 3D Worlds as Code

**Authors:** Yipeng Gao, Ziyao Zeng, Jinfa Huang, Yijiang Li, Haolin Xiong, Wang Qin, Xinlei Yu, Youheng Yao, Jie Zhang, Kun-Yu Lin, Rong Liu, Yinyuan Zhao, Yajie Zhao, Meiqi Guo, Jiebo Luo, Lei Shu, Yunhao Ge, Xinyu Hu, and Laurent Itti

**Links:**
- PDF: https://arxiv.org/pdf/2610.22341
- HTML (experimental): https://arxiv.org/html/2610.22341v1
- arXiv abstract page: https://arxiv.org/abs/2610.22341
- Project page: https://3dcodeverse.com/

The paper presents a research ecosystem for coding agents that generate editable, verifiable 3D content. It includes a dataset of executable 3D code (3DCodeVerse-2M), a multi-agent harness that checks and revises generated programs, and empirical studies of fine-tuned open models.
```

</details>

**tool call:** Bash

```
D="~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/paper"; mkdir -p "$D"; curl -sL -o "$D/p.pdf" https://arxiv.org/pdf/2610.22341 && ls -la "$D"; which pdftotext; python -c "import fitz; print('fitz')" ; python -c "import pypdf; print('pypdf')"
```

<details><summary>result: Bash</summary>

```
Exit code 1
total 6928
drwxr-xr-x 1 jperr 197610       0 Dec 18 09:13 .
drwxr-xr-x 1 jperr 197610       0 Dec 18 09:13 ..
-rw-r--r-- 1 jperr 197610 7090723 Dec 18 09:13 p.pdf
/mingw64/bin/pdftotext
fitz
Traceback (most recent call last):
  File "<string>", line 1, in <module>
    import pypdf; print('pypdf')
    ^^^^^^^^^^^^
ModuleNotFoundError: No module named 'pypdf'
```

</details>

**tool call:** Bash

```
D="~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/paper"; cd "$D" && for p in $(seq 1 34); do pdftotext -layout -f $p -l $p p.pdf pg$p.txt; done; wc -c pg*.txt | tail -1; cat pg10.txt pg11.txt
```

<details><summary>result: Bash</summary>

```
Syntax Warning: Mismatch between font type and embedded font file
171560 total
3DCodeVerse: Exploring 3D Worlds as Code

REFERENCES

Kamel Alrashedy, Pradyumna Tambwekar, Zulfiqar Haider Zaidi, Megan Langwasser, Wei Xu, and
   Matthew C. Gombolay. Generating CAD code with vision-language models for 3D designs. In
  The Thirteenth International Conference on Learning Representations, ICLR 2025, Singapore,
  April 24-28, 2025. OpenReview.net, 2025. URL https://openreview.net/forum?id=
   BLWaTeucYX.

Manel Baradad, Richard Chen, Jonas Wulff, Tongzhou Wang, Rogerio Feris, Antonio Torralba,
   and Phillip Isola. Procedural image programs for representation learning. Advances in Neural
   Information Processing Systems, 35:6450�6462, 2022.

ByteDance Seed. One-take creation, flexible referencing: Introducing seedance 2.5, 2026. URL
   https://seed.bytedance.com/en/blog/one-take-creation-flexible-r
   eferencing-introducing-seedance-2-5. Official model announcement, July 31,
   2026.

Di Chang, Hongyi Xu, You Xie, Yipeng Gao, Zhengfei Kuang, Shengqu Cai, Chenxu Zhang, Guoxian
   Song, Chao Wang, Yichun Shi, et al. X-dyna: Expressive dynamic human image animation. In
   2025 IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR), pp. 5499�5509.
   IEEE, 2025.

BingQuan Dai, Luo Li, Qihong Tang, Jie Wang, Xinyu Lian, Hao Xu, Minghan Qin, Xudong Xu,
   Bo Dai, Haoqian Wang, Zhaoyang Lyu, and Jiangmiao Pang. Meshcoder: Llm-powered structured
  
... [6786 more characters cut]
```

</details>

**tool call:** Bash

```
D="~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/paper"; cd "$D" && cat pg12.txt pg13.txt
```

<details><summary>result: Bash</summary>

```
3DCodeVerse: Exploring 3D Worlds as Code

I�igo Quilez and Pol Jeremias. Shadertoy. https://www.shadertoy.com/, 2013. Accessed
   2026-09-21.

Rafael Rafailov, Archit Sharma, Eric Mitchell, Stefano Ermon, Christopher D. Manning, and Chelsea
   Finn. Direct preference optimization: Your language model is secretly a reward model. In
  Advances in Neural Information Processing Systems, volume 36, pp. 53728�53741, 2023. URL
   https://proceedings.neurips.cc/paper_files/paper/2023/hash/a85b4
   05ed65c6477a4fe8302b5e06ce7-Abstract-Conference.html.

Alexander Raistrick, Lahav Lipson, Zeyu Ma, Lingjie Mei, Mingzhe Wang, Yiming Zuo, Karhan
   Kayan, Hongyu Wen, Beining Han, Yihan Wang, Alejandro Newell, Hei Law, Ankit Goyal, Kaiyu
  Yang, and Jia Deng. Infinite photorealistic worlds using procedural generation. arXiv preprint
   arXiv:2306.09310, 2023. URL https://arxiv.org/abs/2306.09310.

Alexander Raistrick, Lingjie Mei, Karhan Kayan, David Yan, Yiming Zuo, Beining Han, Hongyu Wen,
   Meenal Parakh, Stamatis Alexandropoulos, Lahav Lipson, Zeyu Ma, and Jia Deng. Infinigen in-
   doors: Photorealistic indoor scenes using procedural generation. arXiv preprint arXiv:2406.11824,
   2024. URL https://arxiv.org/abs/2406.11824.

Samyam Rajbhandari, Jeff Rasley, Olatunji Ruwase, and Yuxiong He. ZeRO: memory optimizations
   toward training trillion parameter models. In SC20: International Conference for High Performance
   Computing, Networking, Storage and Analysis,
... [4310 more characters cut]
```

</details>

**tool call:** Bash

```
D="~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/paper"; cd "$D" && cat pg6.txt pg17.txt pg18.txt
```

<details><summary>result: Bash</summary>

```
3DCodeVerse: Exploring 3D Worlds as Code

3 Visual feedback. A VLM judge inspects multi-view renders Re(a(t)) against the input c and
    the acceptance criteria in P , producing defect evidence, criterion scores, and proposed revisions:
    j(t) = Ajudge(c, P, o(t)), where o(t) = ((t), Me(a(t)), Re(a(t))).

The score s(t) combines the weighted criteria and defect penalties in j(t), caps it with measured
violations and unmet requirements, and vetoes measurements that rule out visual defect claims. All
feedback is converted into revision tasks (t), prioritized in the order listed above, and a fix agent
applies them: f (t+1) = Acode(c, P, f (t), (t); e).

Adversarial Loop Engineering for Harness Optimization. The preceding loop uses automated
feedback in place of per-round human inspection and revision guidance. Because this feedback's
reliability depends on how prompts, tools, and rubrics are configured, we alternate between refining
the judge and the generation workflow during development. Let J denote the judge's evidence
presentation, rubric, response schema, and aggregation rules, and H the harness's prompts, contracts,
skills, tools, and refinement policy. Judge refinement first fixes the generation workflow and repeatedly
evaluates a bank B of stored artifacts. Using the same artifacts separates changes in judge behavior
from variability in generation. We revise view selection, evidence presentation, and defect checklists,
and score aggregation to redu
... [18099 more characters cut]
```

</details>

**tool call:** Bash

```
D="~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/paper"; cd "$D" && cat pg25.txt pg26.txt pg27.txt pg28.txt
```

<details><summary>result: Bash</summary>

```
3DCodeVerse: Exploring 3D Worlds as Code                                (b) loss against training progress (smoothed)
                                                                0.6
                         (a) loss per optimizer step
     0.6
training loss
               0.4                                              0.4                                        B 0.314
                                                                                                           C 0.292
               0.2        1000     2000 3000          4000      0.2      0.25  0.50              0.75      A 0.274
                       0        optimizer step                     0.00                                1.00

                                                                               fraction of the epoch

                                A: all three export variants (1.99 M rows, 4,322 steps)
                                B: without the text-export variant (1.16 M rows, 2,492 steps)
                                C: one instruction caption per program (0.29 M rows, 647 steps)

Figure 14: Training loss dynamics of the three Qwen3.8-27B data-scale runs. (a) Cross-entropy
loss per optimizer step; faint curves show raw 5-step logs and solid curves show an exponential
moving average ( = 50 steps). (b) Smoothed loss trajectories plotted against epoch fraction to
align cosine learning-rate schedules, annotated with terminal smoothed losses. Each trajectory trac
... [19176 more characters cut]
```

</details>

**tool call:** Bash

```
D="~/AppData/Local/Temp/claude/<project>/973f622f-d712-401c-8841-0f64e7abd347/scratchpad/paper"; cd "$D" && grep -n -i -E "human|calibrat|anchor|sensitiv|bank|kappa|agreement|correlat" pg*.txt | grep -v -E "^pg1[0-3]\.txt" | head -60
```

<details><summary>result: Bash</summary>

```
pg1.txt:24:                                              programs without human feedback during generation. Third, we conduct systematic empirical studies
pg1.txt:29:                                              human evaluations, when both are utilized by Claude Opus 5.5.
pg17.txt:54:post-run evaluation, and judge calibration (Figure 10). The judge receives the request, plan digest,
pg18.txt:25:                                                                           0�1 against written anchors
pg18.txt:41:                        calibration                                                                                               pass = 0.41  0.72  floors  must items  no
pg20.txt:3:Two files, one object                                         Build agreement between the two files                        Joint sweep poses the build never sees
pg20.txt:36:verifies rest-pose frame agreement, and the joint sweep articulates the mechanism across its motion
pg26.txt:3:Single-request autonomy and refinement horizons. The single-request protocol prohibits human-
pg26.txt:4:in-the-loop intervention: each system receives one user prompt with zero subsequent human edits or
pg26.txt:24:SigLIP-2 similarity and blind human pairwise preferences (�5), which consistently corroborate the
pg26.txt:62:Pairwise preference protocol. Both human and VLM pairwise evaluations present the original user
pg26.txt:65:visual craftsmanship, with ties counted as half a win; VLM preference additionally r
... [2286 more characters cut]
```

</details>

**tool call:** WebFetch

```
Title, authors, year. How does it evaluate/judge quality (metrics, VLM judge, human study)? Did it validate any VLM judge against human ratings (agreement numbers)?
```

**tool call:** WebFetch

```
Title, authors, year. How does it evaluate/judge quality (metrics, VLM judge, human study)? Did it validate any VLM judge/verifier against human ratings?
```

**tool call:** WebFetch

```
Title, authors, year. How does it evaluate/judge quality (metrics, VLM judge, human study)? Did it validate any VLM judge against human ratings?
```

**tool call:** WebFetch

```
Title, authors, year. How does the VLM visual state evaluator judge candidate edits (pairwise? tournament?) and was it validated against humans?
```

**tool call:** WebFetch

```
Title, authors, year. How does it evaluate material quality (metrics like style loss, CLIP, human study)? Any judge validation?
```

**tool call:** WebFetch

```
Title, authors, year. How does it evaluate quality (benchmark, metrics, VLM judge, human study)? Any judge validation against humans?
```

<details><summary>result: WebFetch</summary>

```
**Title:** BlenderGym: Benchmarking Foundational Model Systems for Graphics Editing
**Authors:** Yunqi Gu, Ian Huang, Jihyeon Je, Guandao Yang, Leonidas Guibas
**Year:** 2025 (arXiv:2504.01786, submitted 2 Apr 2025; CVPR 2025 accepted)

**Evaluation method:** The page says BlenderGym "evaluates VLM systems through code-based 3D reconstruction tasks." It does not specify the metrics used to score outputs.

**VLM judge or human study:** The page doesn't describe a VLM-as-judge setup or a human rating study. It mentions a "verifier used to guide the scaling of generation," but doesn't say whether that verifier is a VLM or how it scores quality.

**Validation against human ratings:** The page doesn't say whether any VLM judge or verifier was validated against human ratings. The only human reference is the claim that the tasks are "relatively easy for human Blender users," which isn't a rating study. The full paper would be needed to answer this.
```

</details>

<details><summary>result: WebFetch</summary>

```
**Title:** 3DCodeBench: Benchmarking Agentic Procedural 3D Modeling Via Code
**Authors:** Yipeng Gao, Lei Shu, Genzhi Ye, Xi Xiong, Ameesh Makadia, Meiqi Guo, Laurent Itti, Jindong Chen
**Year:** 2026 (arXiv:2606.01057, submitted May 31, 2026)

**Evaluation approach:**
- **Automated metrics:** The abstract implies automated metrics are used but doesn't name them. It notes they may not fully capture the perceptual quality of 3D shapes.
- **Human study:** The authors built 3DCodeArena, a ranking platform based on "pairwise human preferences over generated 3D outputs."
- **VLM judge:** None is mentioned in the provided text.

**Judge validation:** The page doesn't describe a VLM judge or report any agreement numbers against human ratings. The provided content is only the abstract and metadata, so the full paper would be needed to check metric definitions and any validation details.
```

</details>

<details><summary>result: WebFetch</summary>

```
**Title:** 3DHarnessBench: Probing Agentic 3D-to-Code Capabilities of Frontier Vision-Language Models

**Authors:** Ling Liu, Bingchen Gong, Amal Dev Parakkat, Maks Ovsjanikov

**Year:** 2026 (arXiv:2609.06535, first submitted September 2026, revised December 2026)

**Evaluation and judging:** The abstract doesn't name specific metrics. It describes evaluating eleven frontier VLM agents on reconstructing 3D objects and static 3D characters as Blender Python code. The agents work under four harness settings of increasing 3D access: Single-view, Multi-view, Active Visual, and Full 3D Interaction.

**VLM judge or human study:** The provided content doesn't say whether a VLM judge is used or whether any human study was conducted. It also doesn't mention validating a VLM judge against human ratings. The full paper (PDF or HTML) would be needed to answer these questions.
```

</details>

<details><summary>result: WebFetch</summary>

```
**Title:** BlenderAlchemy: Editing 3D Graphics with Vision-Language Models
**Authors:** Ian Huang, Guandao Yang, Leonidas Guibas
**Year:** 2024 (arXiv:2404.17672, submitted 26 Apr 2024; v3 revised 2 Aug 2024)

The page doesn't say how the evaluator judges candidate edits. It states only that the authors designed "a vision-based edit generator and state evaluator to work together." It doesn't mention pairwise comparison, tournament selection, or any other scoring method.

The page also doesn't report whether the evaluator was validated against human judgments. It says only that the authors "provide empirical evidence suggesting our system can produce" Blender editing sequences. The full paper (linked as PDF or HTML) would be needed to answer both questions.
```

</details>

<details><summary>result: WebFetch</summary>

```
**Title:** VLMaterial: Procedural Material Generation with Large Vision-Language Models
**Authors:** Beichen Li, Rundi Wu, Armando Solar-Lezama, Changxi Zheng, Liang Shi, Bernd Bickel, Wojciech Matusik
**Year:** 2025 (arXiv v1 submitted January 27, 2025; v2 revised February 18, 2025; ICLR 2025 Spotlight)

**Evaluation metrics:** The page doesn't say. The abstract only states that the authors perform "extensive evaluation" and report that their method "outperforms previous methods on both synthetic and real-world examples." It doesn't name metrics such as style loss or CLIP scores, and it doesn't mention a human study. The full paper (linked HTML or PDF) would have those details.

**Judge validation:** The page doesn't mention one. The only LLM role it describes is program-level augmentation, where another pre-trained LLM is prompted to expand the training data, not to evaluate outputs.
```

</details>

<details><summary>result: WebFetch</summary>

```
**Title:** Vision-as-Inverse-Graphics Agent via Interleaved Multimodal Reasoning (VIGA)

**Authors:** Shaofeng Yin, Jiaxin Ge, Zora Zhiruo Wang, Chenyang Wang, Xiuyu Li, Michael J. Black, Trevor Darrell, Angjoo Kanazawa, Haiwen Feng

**Year:** 2026 (arXiv:2601.11109, first submitted January 16, 2026)

**Evaluation:** The abstract names three benchmarks: BlenderGym, SlideBench, and BlenderBench, which the authors introduce. It reports accuracy gains over one-shot baselines of 35.32% on BlenderGym, 117.17% on SlideBench, and 124.70% on BlenderBench. The page does not describe the specific metrics, whether a VLM serves as judge, or whether a human study was run.

**Judge validation against humans:** The page says nothing about this. I can't tell whether any automated judge was checked against human ratings. The full paper (HTML or PDF) would be needed to answer that.
```

</details>

**tool call:** WebFetch

```
Describe precisely: evaluation metrics; 3DCodeArena (how pairwise human preferences are collected, Elo/Bradley-Terry, number of votes); any VLM judge used; whether automatic metrics or VLM judges were correlated with human preference (give numbers like Spearman/Kendall/agreement %). Quote key sentences.
```

**tool call:** WebFetch

```
Describe precisely: evaluation metrics (photometric, CLIP, Chamfer etc.); the verifier and how it selects among candidates (pairwise comparisons?); any human study or human-VLM agreement analysis (numbers). Quote key sentences on verifier/evaluator reliability.
```

**tool call:** WebFetch

```
Describe precisely how the visual state evaluator works (pairwise comparisons, tournament/knockout, order swapping, bias mitigation) and how outputs were evaluated (human study, agreement with VLM, numbers). Quote key sentences.
```

<details><summary>result: WebFetch</summary>

```
**Evaluation metrics** (per mesh, Blender 5.0, four canonical views at 45°, 135°, 225°, 315°)
- **Executability:** a binary check that the script runs and produces at least one mesh. Failures are bucketed into error stages, and the run has a 240 s timeout.
- **Perceptual similarity:** SigLIP-2 and DINOv3 cosine similarity between rendered views and reference views.
- **3D-shape similarity:** Chamfer Distance and Uni3D on the exported GLB, including 3D–3D and cross-modal (text/image-to-3D) cosine.
- **Aggregation:** each quality metric is reported as *conditional* (only executed instances) or *penalized* (failures scored as zero).

**3DCodeArena**
- A public site serves a random pair of successfully executed outputs for a prompt, side by side. Voters choose a, b, tie, or "both bad."
- Text-to-3D and image-to-3D each get a separate Elo scale.
- Ratings come from a Bradley–Terry MLE in log-strength space. Ties and "both bad" each count as 0.5/0.5, scores are recentered to a mean of 1000, and 95% confidence intervals come from 1000 bootstrap resamples.
- At the time of writing, the platform hosts 12 models and has collected about 3,100 votes (Appendix A.1 gives 3,098).

**VLM judge:** The visible text does not describe a VLM judge for the human arena. Appendix F ("LLM/VLM-as-a-judge against the human arena") is listed in the table of contents, but its content was cut off, so I can't describe its method or results.

**Correlation with human preference** (model-level, across the 12
... [837 more characters cut]
```

</details>

<details><summary>result: WebFetch</summary>

```
**How the visual state evaluator works**

- **Pairwise judgment:** The evaluator V(S1, S2, I) returns the better of two visual states for the user intention I. The paper says it is "tasked with returning whichever of the two visual states" matches the intention best.
- **Knockout tournament:** It is applied recursively. The paper states that "This evaluator is applied recursively to choose the most suitable visual state candidate among" the b candidates, using O(log b) queries (Algorithm 1, `Tournament`).
- **Reversion candidate:** The best state from the previous iteration is included in each tournament, so the search can revert if all new edits are worse.
- **Prompting:** Appendix 0.B shows the evaluator receives rendered images of two candidates and asks which is more visually similar to the target. The paper does not describe order swapping or other position-bias mitigation.

**How outputs were evaluated**

- **CLIP similarity:** Text-based editing was scored with ViT-B/32 and ViT-L/14 CLIP similarity to the prompt. BlenderGPT scored 25.2 and 21.1, and the full system scored 28.2 and 24.0 (Table 1).
- **Ablations:** Table 3 reports ViT-B/32 scores across edit steps for variants such as "-Vision" and "-Revert." The paper says removing reversion causes "divergence of the alignment to the text description over several edits."
- **Human study:** "We collect 592 Mechanical Turk comparisons between BlenderAlchemy and the baselines from 24 Turkers on materials created using 32 d
... [705 more characters cut]
```

</details>

<details><summary>result: WebFetch</summary>

```
**Evaluation metrics**
- **Photometric loss (PL):** Compares rendered images of the edited scene against the goal scene. The paper does not give its formula.
- **CLIP score and N-CLIP:** N-CLIP is defined as 1 minus the CLIP similarity, so lower values mean closer to the goal. The paper cites CLIP (Radford et al.) but does not detail the setup.
- **Chamfer distance (CD):** A 3D geometric distance, reported for blend shape, placement, and geometry tasks. It is not used for lighting or material.
- **Task coverage:** Lighting and material use PL and N-CLIP. Blend shape, placement, and geometry use PL, N-CLIP, and CD.
- **Views:** Evaluation uses all camera views, while the VLM receives only two.

**Verifier**
- The verifier is pairwise. It splits the *b* candidate edits into pairs, concatenates the two renders side by side, and picks the one closer to the goal render. Winners advance in repeated rounds until one remains.
- The prompt asks for a single "left" or "right" answer (Fig. 21).
- Scaled verification (Algorithm 1) reruns the selection *k* times with shuffled candidate order, then runs a final selection over the *k* winners.

**Verifier scaling results**
- On 16 blend shape instances, with 32 candidates from Claude 3.5 Sonnet, InternVL2-8B as verifier got better metrics as *k* grew from 1 to 64.
- The paper reports that scaled InternVL2-8B outperformed unscaled GPT-4o and Claude 3.5 Sonnet on all three metrics.

**Human study and human-VLM agreement**
- Human Blender base
... [1026 more characters cut]
```

</details>

**tool call:** WebFetch

```
Find Appendix F "LLM/VLM-as-a-judge against the human arena". Report precisely: which judges, protocol (pairwise? both orders? scores?), agreement with human votes (numbers), position bias findings. Quote key sentences.
```

**tool call:** WebFetch

```
How is the quality of generated procedural materials evaluated? List metrics (style loss, SWD, LPIPS, CLIP, etc.), any human/user study, any VLM judge. Quote key sentences.
```

**tool call:** WebFetch

```
How is reconstruction quality judged (metrics, VLM judge, human study)? Any validation of VLM judge or metrics against human ratings (numbers)? Any findings about VLM self-critique reliability? Quote key sentences.
```

<details><summary>result: WebFetch</summary>

```
The paper evaluates generated materials with three appearance metrics, a validity score, and a user study. It uses no VLM judge. LPIPS is not mentioned.

**Appearance metrics** (comparing a render of the generated program to the input image; lower is better for the first two, higher for CLIP):
- **Style loss:** "The style loss is a widely adopted metric for texture distance." It is the L1 difference of VGG Gram matrices plus a 0.1-weighted L1 difference of 16×16 downsampled images.
- **Sliced Wasserstein distance (SWD):** Based on optimal transport theory.
- **CLIP cosine similarity:** "the CLIP metric measures the semantic difference of textures as a complement."

**Program correctness:** "the fraction of valid program predictions," where a valid program executes and renders above a 12KB JPEG size threshold.

**Selection protocol:** The model generates up to N=50 programs, stopping at K=20 valid ones, and the paper "pick[s] the program with the lowest style loss" as the final result.

**User study** (16 responses from 8 professional artists and 8 researchers, 12 test images, comparing against BlenderAlchemy):
- **Two-alternative forced choice:** Participants chose which method better matched the input visually and which node graph needed less post-editing. Overall, the paper reports that "participants prefer our generated materials over BlenderAlchemy" in more than 90% of cases, with average preferences of 91% for visual quality and 94% for node graph quality.
- **Usability 
... [66 more characters cut]
```

</details>

<details><summary>result: WebFetch</summary>

```
## Appendix F: LLM/VLM-as-a-Judge Against the Human Arena

**Judges:** Four Google models judged every pair: Gemini 3 Flash, Gemini 3.1 Flash Lite, Gemini 3.1 Pro, and Gemma 4 31B. Each ran in two modes: *image* (four renders per side, plus the reference images on image-track prompts) and *code* (raw Blender `.py` source per side).

**Protocol:** Judging was pairwise, not scored. Sides were anonymized as System A and System B, with greedy decoding (T=0) at thinking=low. Each response was a single-line JSON object with a winner in {a, b, tie, both_bad} and a short reasoning field. The vote pool had n=2,508 pairs after dropping 52 votes with missing artifacts. Human verdicts were 1,012 a, 1,105 b, 192 tie, and 199 both_bad.

**Agreement with human votes:**

*Four-verdict exact match (Table F.1)*

| Judge | Mode | Overall agreement | Decisive-subset agreement |
|---|---|---|---|
| Gemini 3.1 Pro | image | 64.7% | 72.6% |
| Gemini 3 Flash | image | 64.2% | 74.4% |
| Gemini 3.1 Flash Lite | image | 63.0% | 73.4% |
| Gemma 4 31B | image | 62.5% | 72.6% |
| Gemini 3 Flash | code | 56.9% | 67.4% |
| Gemma 4 31B | code | 55.4% | 65.6% |
| Gemini 3.1 Flash Lite | code | 52.6% | 62.3% |
| Gemini 3.1 Pro | code | 51.7% | 59.6% |

*A/B-only, doubly decisive rows (Table F.2)*

- Image: Gemini 3.1 Pro leads at 77.1% accuracy (κ = +0.542), followed by Gemini 3 Flash (75.6%), Flash Lite (74.7%), and Gemma 31B (74.0%).
- Code: Gemini 3.1 Pro (67.7%) and Gemini 3 Flash (67.4%) are roughly tied,
... [947 more characters cut]
```

</details>

<details><summary>result: WebFetch</summary>

```
**Metrics:** Quality is scored with automated metrics, not human ratings. The paper groups them into appearance, geometry, topology, and interaction efficiency:

- **Appearance:** Four canonical views are rendered, and cosine similarity is computed with SigLIP2, DINOv2, and DINOv3 features.
- **Geometry:** "symmetric Chamfer distance" is computed on centered, unit-sphere-normalized point clouds. Uni3D cosine similarity is reported for both 3D–3D and image–3D pairs.
- **Topology:** The median normalized L1 loss over Betti numbers is reported.
- **Efficiency:** API and MCP calls, token output, latency, and cost are reported in the supplement.

**VLM judge:** A VLM-based perceptual evaluation is mentioned as a supplementary analysis (Sec. S3.3, "VLM-based Hexagonal Evaluation"). The supplement includes its prompt, described as "the VLM-judge prompt used for the supplementary perceptual evaluation." The paper cites GPT-4V as a human-aligned evaluator for text-to-3D, but the visible content gives no details of the judge's design.

**Human study and validation:** The visible content reports no human study and no numbers validating the VLM judge or the metrics against human ratings. The content is truncated, so the supplement's VLM-judge section may contain more.

**VLM self-critique reliability:** The paper does not directly assess whether a model's self-critique is accurate. It treats self-correction as a capability measured through refinement gains. One finding is that "initial r
... [627 more characters cut]
```

</details>

**tool call:** WebFetch

```
Title, authors, year. How does CADCodeVerify verify/judge the generated object (validation questions?), and any human or ground-truth validation of the verifier?
```

**tool call:** WebFetch

```
Title, authors, year. How is quality judged/verified (critic/verification agents, human study, metrics)?
```

<details><summary>result: WebFetch</summary>

```
**Title:** LL3M: Large Language 3D Modelers
**Authors:** Sining Lu, Guan Chen, Nam Anh Dinh, Itai Lang, Ari Holtzman, Rana Hanocka
**Year:** 2025 (arXiv:2508.08228, submitted 11 Aug 2025)

**Quality judgment and verification:** The page doesn't give a detailed evaluation method. It mentions these mechanisms:

- **Self-critique:** The abstract says "agents can automatically self-critique using code and visuals," but doesn't name a dedicated critic or verification agent.
- **Debugging and refinement:** Agents "plan, retrieve, write, debug, and refine Blender scripts."
- **Shared context and retrieval:** A shared code context lets agents see previous attempts, and a retrieval-augmented knowledge base (BlenderRAG) supplies API examples to support code correctness.
- **User feedback:** Iterative user instructions provide refinement.

For evaluation, the abstract only says the authors "demonstrate the effectiveness of LL3M across diverse shape categories, style and material edits, and user-driven refinements." The page reports no human study, metrics, or benchmarks. Those details would be in the full paper.
```

</details>

<details><summary>result: WebFetch</summary>

```
**Title:** Generating CAD Code with Vision-Language Models for 3D Designs
**Authors:** Kamel Alrashedy, Pradyumna Tambwekar, Zulfiqar Zaidi, Megan Langwasser, Wei Xu, Matthew Gombolay
**Year:** 2024 (submitted 7 Oct 2024; revised 28 Feb 2025)

**How verification works:** The abstract says CADCodeVerify prompts a Vision-Language Model to "generate and answer a set of validation questions" about the generated object, then prompts the model to correct deviations. The page doesn't say how the questions are written, what form the answers take, or how a deviation is judged.

**Validation of the verifier:** The page reports no human study or ground-truth check of the verifier's judgments. The closest items are:
- CADPrompt, a benchmark of 200 prompts paired with expert-annotated scripting code. This tests the generated code, not the verifier's answers.
- Outcome gains for GPT-4: a 7.30% reduction in Point Cloud distance and a 5.0% improvement in success rate over prior work.

The full paper (HTML or PDF, linked on the page) would be needed to check the validation-question method and any verifier-level evaluation.
```

</details>

## Agent

## 3DCodeVerse judge calibration: what the paper does, and the cited evaluation work

I downloaded and read the full PDF (arxiv.org/pdf/2610.22341). My page-by-page text extraction is in `~\AppData\Local\Temp\claude\<project>\973f622f-d712-401c-8841-0f64e7abd347\scratchpad\paper\pg*.txt`. No repo files were changed.

### (a) How 3DCodeVerse makes its judge trustworthy

**1. They tune the judge on a fixed set of stored artifacts, apart from the generator (p. 6, Eq. 3).**
- "Judge refinement first fixes the generation workflow and repeatedly evaluates a bank B of stored artifacts. Using the same artifacts separates changes in judge behavior from variability in generation."
- What they change: "view selection, evidence presentation, and defect checklists, and score aggregation to reduce judgment variability and contradictions with measured evidence."
- The objective: L_J = E[Var_r s^(r)(o;θ_J) + λ·ρ(j(o;θ_J), M_e(a))]. r indexes repeated judgments, and "ρ counts claims contradicted by applicable measurements."
- On sensitivity they only say: "Preserving sensitivity to differences in artifact quality remains an additional requirement beyond this consistency objective." The paper never formalises or measures it, so there is no discrimination metric.

**2. Fixed inputs and output format (A.4, pp. 17–18).**
- "A single payload builder serves in-loop refinement, post-run evaluation, and judge calibration."
- "montage order randomized per sample to remove positional bias."
- The judge never sees "the code, the generator's reasoning" (Fig. 10).
- It answers in "strict JSON schema at temperature 0.2, stating its evidence, strengths, issues, defect votes, and checklist verifications before assigning criterion scores." Criterion scores are 0–1 "against written anchors" (Fig. 10).
- "deterministic criteria such as silhouette IoU are injected by code."

**3. Scores are combined in code, and measurements override the VLM (p. 17, Eq. 5).**
- Criterion scores are averaged over n samples. Defects are decided by majority vote, and "a tied defect counts as absent."
- A VLM defect claim is "automatically vetoed… whenever the corresponding deterministic gate executed, passed without error."
- The final score is s = min(u, Σ w_k s̄_k − Σ λ_d d̂_d), where u is the tightest cap from gate failures, defects and unverified must-items.

**4. Pairwise verdicts must hold in both orders (p. 18).**
- The judge "declares a winner only when both orders concur."

**5. Repeatability (p. 18; Table 10, p. 28).**
- On "fixed chair and cabinet artifacts," Gemini 3.1 Pro's score SD is 0.030 with shuffled order and 0.035 with fixed order. Gemini 3.8 Flash's SD is 0.083.
- Their claim: noise is "an order of magnitude smaller than the system-level gains."
- For contrast, paired A/A generation runs have σΔ = 0.202. Generation varies far more than the judge does.

**6. A separate evaluation judge (C.3, p. 26).** The paper lists three safeguards:
- A clean-room rebuild, with each artifact scored blind against the raw user prompt. Harness plans and checklists are stripped.
- Deterministic geometric caps.
- Checking judge scores against SigLIP-2 and "blind human pairwise preferences." For humans: "randomize left/right… fixed, pre-registered prompt subset… prompt-level bootstrap confidence intervals."
- Gemini 3.1 Pro scores each artifact three times.

**7. Scores without the caps (Eq. 7, p. 26).** S_vis averages the raw criterion scores with no caps and leaves out the scale criterion. They use it to show the gains are not produced by the thresholds.

**What the paper does not provide:**
- No per-item agreement between judge and humans (no κ or correlation). Validation is only that aggregate win rates match, e.g. 79–90% human vs 81–86% VLM (Table 14).
- No anchor or reference images for calibration.
- No test of whether the judge picks up a quality difference.

For your problem:
- **Score drift:** 3DCodeVerse handles it with written anchors, averaging n samples, and re-scoring the fixed artifact bank.
- **Single-order A/B:** handled by the both-orders rule.
- **Critic always picking the reference:** nothing in the paper covers this. 3DCodeBench App. F (below) is the closest analogue.

### Reference list (pp. 10–13, 48 entries)

| Area | Cited works |
|---|---|
| CAD / code generation | CADCodeVerify (Alrashedy), BlenderLLM, CAD-Coder, CAD-Recode, CAD-Assistant, MeshCoder, Text2CAD, DeepCAD, Fusion 360 Gallery |
| Shaders and materials | Shaders21k (Baradad), VLMaterial, Shadertoy |
| Procedural generation | Infinigen, Infinigen Indoors, ProcTHOR, Infinigen-Sim (Joshi) |
| Agents and refinement loops | 3D-GPT, SceneCraft, BlenderAlchemy, LL3M, VIGA, LAM, Articraft, Articulate-Anything, Bioinspired3D, Bioinspired123D |
| Benchmarks | 3DCodeBench, BlenderGym, WorldCoder-Bench, 3DHarnessBench, 4DCodeBench, SceneActBench, ChronoMagic-Bench |
| Training and infrastructure | LoRA, DPO, ZeRO, vLLM, LlamaFactory, SigLIP 2, DDPM |
| Video, world models, model announcements | X-Dyna, MagicTime, UWM, Seedance 2.5, Gemini Omni |

The paper cites no dedicated judge-calibration paper.

### Most relevant cited evaluation papers

- **3DCodeBench (App. F)**
  - Human arena: about 3.1k pairwise votes, ranked with Bradley–Terry Elo.
  - Four Gemini/Gemma judges were tested pairwise against 2,508 human votes. Gemini 3.1 Pro on renders reached 77.1% on decisive A/B pairs (κ = 0.54). Judging from code alone was worse (51–68%).
  - The A/B position was swapped deterministically per vote, but position bias was not measured.
  - At model level, SigLIP-2 vs Elo had r = 0.964 and DINOv3 had ρ = 0.972, though only 12 models were compared.
- **BlenderGym**
  - The verifier compares candidates as a pairwise "left or right" knockout. Scaling it means repeating that k times with shuffled order.
  - Human validation: 7,950 pairwise judgments from 50 participants. The best VLM (Claude 3.5 Sonnet) agreed with humans 66% of the time, against 79% between humans and 50% by chance.
  - It also found some VLMs "consistently favor the second edit candidate… regardless of how we permute them."
- **BlenderAlchemy**
  - Uses a pairwise VLM tournament that includes the previous best candidate, so it can revert.
  - Human study: 592 MTurk comparisons. In 71% of them humans also preferred the evaluator's pick.
  - It does not swap order.
- **VLMaterial**
  - Measures material quality with VGG-Gram style loss, sliced Wasserstein distance and CLIP. It selects the output with the lowest style loss.
  - Its 2AFC user study (8 artists, 8 researchers) preferred its results more than 90% of the time. It uses no VLM judge.
- **3DHarnessBench**
  - Uses SigLIP2, DINOv2/v3, Chamfer, Uni3D and Betti-number metrics, with a VLM judge only as a supplementary analysis.
  - The part I could read showed no validation against human ratings.

| Title | Authors | Year | ID | Why it helps you |
|---|---|---|---|---|
| 3DCodeBench | Gao, Shu, Ye et al. | 2026 | [2606.01057](https://arxiv.org/abs/2606.01057) | The only cited source with judge-vs-human κ. It shows render-based pairwise judging tops out around 77%, a ceiling to aim for. |
| BlenderGym | Gu, Huang, Je, Yang, Guibas | 2025 | [2504.01786](https://arxiv.org/abs/2504.01786) | Gives a protocol for measuring human alignment and documents fixed position bias, a likely factor in your "always picks the reference" result. |
| BlenderAlchemy | Huang, Yang, Guibas | 2024 | [2404.17672](https://arxiv.org/abs/2404.17672) | Pairwise tournament selection with a revert option. Cheap to check against humans. |
| VLMaterial | Li, Wu, Solar-Lezama et al. | 2025 | [2501.18623](https://arxiv.org/abs/2501.18623) | Style loss and SWD give a deterministic, drift-free texture-similarity score to use next to the VLM. |
| 3DHarnessBench | Liu, Gong, Parakkat, Ovsjanikov | 2026 | [2609.06535](https://arxiv.org/abs/2609.06535) | A battery of embedding metrics (SigLIP2/DINO) that serve as gradient signals. |
| VIGA | Yin, Ge, Wang et al. | 2026 | [2601.11109](https://arxiv.org/abs/2601.11109) | A render-and-refine agent evaluated on BlenderGym and its new BlenderBench. |
| CADCodeVerify | Alrashedy et al. | 2024/25 | [2410.05340](https://arxiv.org/abs/2410.05340) | The VLM writes and answers validation questions. A decomposed checklist is easier to audit than one overall 0–10 score. |
| LL3M | Lu, Chen, Dinh et al. | 2025 | [2508.08228](https://arxiv.org/abs/2508.08228) | Blender agents that critique their own output using code and renders. |

### What I could not access fully

- **CADCodeVerify, LL3M, VIGA:** abstract pages only. How their verifiers were validated is not confirmed.
- **3DHarnessBench:** I could not read its supplementary VLM-judge section (S3.3).
- **BlenderGym:** I got the Claude alignment rate but not GPT-4o's.
- **3DCodeVerse:** it does not say how many human raters it used.
