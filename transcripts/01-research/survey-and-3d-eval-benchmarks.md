# Survey references + 3D evaluation benchmarks

## User / orchestrator

Research task, read-only (do not edit repo files). Use web search and web fetch.

Context: I build 3D game assets as Blender Python code and need a trustworthy way to JUDGE their visual and material quality. Currently a vision-LLM critic compares our render with a professional CC0 reference (Poly Haven) in blind A/B and scores 0-10 on texture_detail, wear, material_read, edges_light, silhouette, believability. Problems: the critic picks the reference 100% of the time, so the test gives no gradient; absolute scores drift between rounds (the same reference image scored 6.3-7.4); there's no calibration against humans.

Task:
1. Fetch "Progress and Prospects in 3D Generative AI: A Technical Overview including 3D human" (Bai & Li, 2024), arXiv:2401.02620, and extract its reference list. Identify any cited works on evaluation metrics or user studies for 3D generation (local summary: game2\site\docs\3d-generative-ai-overview.md).
2. Search for and read the key papers on EVALUATING 3D generated assets with vision-language models or human-aligned metrics. Candidates to verify, not assume: GPTEval3D ("GPT-4V(ision) is a Human-Aligned Evaluator for Text-to-3D Generation", Wu et al. 2024), T3Bench, 3DGen-Bench / 3DGen-Arena, Eval3D, MATE-3D / HyperScore, any 2025-2026 follow-ups, and texture/material-specific evaluation (e.g. texture-generation benchmarks that score PBR quality). For each: how it judges (pairwise vs absolute, Elo / Bradley-Terry, reference images or not), how well it agrees with humans, and what it found about VLM judge biases.
3. Find work on making an LLM/VLM judge reliable: position bias, both-order swapping, calibration on anchored examples, "judge the judge" meta-evaluation (e.g. Zheng et al. 2023 MT-Bench/Chatbot Arena; self-preference bias papers; VLM-as-a-judge benchmarks such as MLLM-as-a-Judge). Keep only what gives a concrete protocol.

Deliver a concise report (≤1000 words): a table of papers (title, authors, year, arXiv ID/URL, one line on the method, one line on why it helps me), then the 3 concrete protocol ideas best supported by this literature. Only list papers you actually found with a working ID/URL; flag anything uncertain.

**tool call:** ToolSearch

```
{
 "query": "select:WebSearch,WebFetch",
 "max_results": 2
}
```

<details><summary>result: ToolSearch</summary>

```

```

</details>

**tool call:** WebFetch

```
List every reference in the bibliography that relates to evaluation metrics, benchmarks, user studies, CLIP score, FID, human preference, or quality assessment for 3D generation. Give the reference text as written. Also note any section discussing evaluation.
```

**tool call:** WebSearch

```
{
 "query": "GPT-4V(ision) is a Human-Aligned Evaluator for Text-to-3D Generation arXiv",
 "mode": "standard"
}
```

**tool call:** WebSearch

```
{
 "query": "3DGen-Bench 3DGen-Arena human preference 3D generation arXiv 2025",
 "mode": "standard"
}
```

<details><summary>result: WebSearch</summary>

```
Web search results for query: "3DGen-Bench 3DGen-Arena human preference 3D generation arXiv 2025"

Links: [{"title":"arxiv.org","url":"https://arxiv.org/abs/2503.21745v3"},{"title":"arxiv.org","url":"https://arxiv.org/pdf/2503.21745v2"},{"title":"arxiv.org","url":"https://arxiv.org/abs/2503.21745v2"},{"title":"3DGen-Bench: Comprehensive Benchmark Suite for 3D Generative Models","url":"https://arxiv.org/html/2503.21745v2"},{"title":"3DGen-Bench: Comprehensive Benchmark Suite for 3D Generative Models","url":"https://arxiv.org/pdf/2503.21745"},{"title":"3D Arena: An Open Platform for Generative 3D Evaluation","url":"https://arxiv.org/html/2506.18787v1"},{"title":"3D Arena: An Open Platform for Generative 3D Evaluation","url":"https://arxiv.org/html/2506.18787"},{"title":"arxiv.org","url":"https://arxiv.org/pdf/2506.18787v1.pdf"},{"title":"arxiv.org","url":"https://web3.arxiv.org/pdf/2506.18787"},{"title":"huggingface.co","url":"https://huggingface.co/papers/2503.21745"}]

The 3DGen-Bench paper is arXiv:2503.21745, by Yuhan Zhang, Mengchen Zhang, Tong Wu, Tengfei Wang, Gordon Wetzstein, Dahua Lin, and Ziwei Liu. It was first submitted on 27 March 2025 and last revised on 27 July 2025 (v3). Subjects: Computer Vision and Pattern Recognition (cs.CV)

- **Platform and dataset:** The authors built 3DGen-Arena, a pairwise battle platform, to collect human preferences. The resulting dataset, 3DGen-Bench, draws on both public users and expert annotators. The dataset includes 58k+ battle 
... [1110 more characters cut]
```

</details>

<details><summary>result: WebSearch</summary>

```
Web search results for query: "GPT-4V(ision) is a Human-Aligned Evaluator for Text-to-3D Generation arXiv"

Links: [{"title":"arxiv.org","url":"https://arxiv.org/html/2401.04092v2"},{"title":"close this message","url":"https://arxiv.org/abs/2401.04092v2"},{"title":"arxiv.org","url":"https://arxiv.org/pdf/2401.04092"},{"title":"GPT-4V(ision) is a Human-Aligned Evaluator for Text-to-3D Generation","url":"https://openaccess.thecvf.com/content/CVPR2024/html/Wu_GPT-4Vision_is_a_Human-Aligned_Evaluator_for_Text-to-3D_Generation_CVPR_2024_paper.html"},{"title":"GPT-4V(ision) is a Human-Aligned Evaluator for Text-to-3D Generation","url":"https://huggingface.co/papers/2401.04092"},{"title":"cvpr.thecvf.com","url":"https://cvpr.thecvf.com/virtual/2024/poster/31541"},{"title":"Semantic Score Distillation Sampling for Compositional Text-to-3D Generation","url":"https://arxiv.org/pdf/2410.09009"},{"title":"DreamDPO: Aligning Text-to-3D Generation with Human Preferences via Direct Preference Optimization","url":"https://arxiv.org/pdf/2502.04370"},{"title":"Wu GPT 4Vision is a CVPR 2024 supplemental","url":"https://openaccess.thecvf.com/content/CVPR2024/supplemental/Wu_GPT-4Vision_is_a_CVPR_2024_supplemental.pdf"},{"title":"Wu GPT 4Vision is a Human Aligned Evaluator for Text to 3D Generation CVPR 2024 paper","url":"https://openaccess.thecvf.com/content/CVPR2024/papers/Wu_GPT-4Vision_is_a_Human-Aligned_Evaluator_for_Text-to-3D_Generation_CVPR_2024_paper.pdf"}]

The paper is arXiv:2401.04092
... [829 more characters cut]
```

</details>

<details><summary>result: WebFetch</summary>

```
**References with evaluation content**

- **[5] RichDreamer:** "RichDreamer: A generalizable normal-depth diffusion model for detail richness in text-to-3d, 2023." The paper reports the highest CLIP scores and user study ratings among the methods it reviews (Section 2.1).
- **[17] One-2-3-45++:** "One-2-3-45++: Fast single image to 3d objects with consistent multi-view generation and 3d diffusion." Its reported metrics are F-score, CLIP similarity, user preference, and time (Section 2.1). Section 3.2 also cites it as using 2D image metrics.
- **[19] Wonder3D:** "Wonder3d: Single image to 3d using cross-domain diffusion, 2023." It is evaluated with Chamfer Distance, Volume IoU, PSNR, SSIM, and LPIPS, and tested on the Google Scanned Objects dataset (Section 2.1). Section 3.2 also cites it.
- **[33] Google Scanned Objects:** "Google scanned objects: A high-quality dataset of 3d scanned household items, 2022." This is the test benchmark used for Wonder3D (Section 2.1).
- **[25] One-2-3-45:** "One-2-3-45: Any single image to 3d mesh in 45 seconds without per-shape optimization." The paper groups its metrics with One-2-3-45++ (Section 2.1).
- **[12] GTA:** "Global-correlated 3d-decoupling transformer for clothed avatar reconstruction, 2023." Its comparison standards are Chamfer, P2S, Normals, and PSNR (Section 2.2).
- **[43] DreamWaltz:** "Dreamwaltz: Make a scene with complex 3d animatable avatars, 2023." Its evaluation is a user study, which the paper says ranks best among compa
... [1471 more characters cut]
```

</details>

**tool call:** WebFetch

```
Extract: (1) exact protocol: pairwise vs absolute, how multi-view images/normal maps presented, how Elo is computed, any ensemble/ multiple queries, how they handle position bias or swap order; (2) agreement with humans (Kendall tau numbers per criterion vs baselines like CLIP); (3) any stated limitations or biases of GPT-4V as judge.
```

**tool call:** WebFetch

```
Extract: evaluation dimensions, pairwise vs absolute scoring, rating system (Elo/Bradley-Terry), how 3DGen-Score and 3DGen-Eval work, their agreement with humans (numbers), comparison to GPT-4V / GPTEval3D, and any noted MLLM judge biases.
```

**tool call:** WebSearch

```
{
 "query": "Eval3D interpretable fine-grained evaluation 3D generation arXiv",
 "mode": "standard"
}
```

**tool call:** WebSearch

```
{
 "query": "MATE-3D HyperScore multi-dimensional quality evaluator text-to-3D arXiv",
 "mode": "standard"
}
```

<details><summary>result: WebSearch</summary>

```
Web search results for query: "Eval3D interpretable fine-grained evaluation 3D generation arXiv"

Links: [{"title":"arxiv.org","url":"https://arxiv.org/abs/2504.18509v1"},{"title":"Computer Science > Computer Vision and Pattern Recognition","url":"https://arxiv.org/abs/2504.18509"},{"title":"Eval3D: Interpretable and Fine-grained Evaluation for 3D Generation","url":"https://cvpr.thecvf.com/virtual/2025/poster/35203"},{"title":"Eval3D: Interpretable and Fine-grained Evaluation for 3D Generation","url":"https://arxiv.org/pdf/2504.18509"},{"title":"eval3d codebase","url":"https://github.com/eval3d/eval3d-codebase"},{"title":"alphaxiv.org","url":"https://alphaxiv.org/overview/2504.18509v1"},{"title":"Eval3D: Interpretable and Fine-grained Evaluation for 3D Generation","url":"https://eval3d.github.io"},{"title":"Duggal Eval3D Interpretable and CVPR 2025 supplemental","url":"https://openaccess.thecvf.com/content/CVPR2025/supplemental/Duggal_Eval3D_Interpretable_and_CVPR_2025_supplemental.pdf"},{"title":"3DGen-Bench: Comprehensive Benchmark Suite for 3D Generative Models","url":"https://arxiv.org/pdf/2503.21745"},{"title":"www.emergentmind.com","url":"https://www.emergentmind.com/papers/2504.18509"}]

Eval3D is a CVPR 2025 paper, arXiv:2504.18509, submitted 25 April 2025. It is titled "Eval3D: Interpretable and Fine-grained Evaluation for 3D Generation" and is listed under Computer Vision and Pattern Recognition.

- **Problem:** The authors argue that existing 3D metrics often overl
... [1564 more characters cut]
```

</details>

<details><summary>result: WebFetch</summary>

```
**1. Protocol**

- **Pairwise, not absolute:** GPT-4V sees one text prompt and two 3D assets, then picks the better one for a given criterion and briefly explains why.
- **Visual input:** Each asset is shown as a grid of RGB renders and world-space surface-normal renders from 1, 4 (2x2), or 9 (3x3) viewpoints. The two assets' grids are concatenated into one image.
- **Ensemble:** Multiple perturbed queries are combined to estimate the probability that GPT-4V prefers each asset. Perturbations include random seeds, render layout, view count, visual type (RGB, normals, or both), instruction variant (joint, per-criterion, or geometry-first), and augmentations (horizontal flip, vertical flip, watermark). The final setup uses 4-5 strategies.
- **Elo:** Win probability follows the standard Elo logistic form. Scores are fit by maximum likelihood with Adam, initialized at 1000 and calibrated so DreamFusion equals 1000. Ties are handled by adding a win to both sides, following Nichol et al.
- **Position bias:** The paper does not describe a systematic order-swapping scheme. Its horizontal-flip augmentation changes object left-right positions, and the authors flag position bias as a limitation.

**2. Agreement with humans**

- **Kendall's tau (Table 1, average across five criteria):** Ours 0.710, Aesthetic-S 0.671, CLIP-E 0.628, Aesthetic-E 0.611, CLIP-S 0.568, PickScore 0.562.
- **Ours per criterion:** Alignment 0.821, Plausibility 0.641, Texture-Geometry coherency 0.564, Texture detai
... [1465 more characters cut]
```

</details>

<details><summary>result: WebSearch</summary>

```
Web search results for query: "MATE-3D HyperScore multi-dimensional quality evaluator text-to-3D arXiv"

Links: [{"title":"Benchmarking and Learning Multi-Dimensional Quality Evaluator","url":"https://arxiv.org/html/2412.11170v2"},{"title":"Benchmarking and Learning Multi-Dimensional Quality Evaluator","url":"https://arxiv.org/html/2412.11170v1"},{"title":"arxiv.org","url":"https://arxiv.org/abs/2412.11170v2"},{"title":"arxiv.org","url":"https://arxiv.org/abs/2412.11170v1"},{"title":"web3.arxiv.org","url":"https://web3.arxiv.org/pdf/2412.11170"},{"title":"Computer Science > Computer Vision and Pattern Recognition","url":"https://web3.arxiv.org/abs/2412.11170"},{"title":"Benchmarking and Learning Multi-Dimensional Quality Evaluator for Text-to-3D Generation","url":"https://arxiv.org/pdf/2412.11170"},{"title":"Benchmarking and Learning Multi-Dimensional Quality Evaluator for Text-to-3D Generation","url":"https://iccv.thecvf.com/virtual/2025/poster/1900"},{"title":"huggingface.co","url":"https://huggingface.co/papers/2412.11170"},{"title":"Benchmarking and Learning Multi-Dimensional Quality Evaluator for Text-to-3D Generation","url":"https://openaccess.thecvf.com/content/ICCV2025/html/Zhang_Benchmarking_and_Learning_Multi-Dimensional_Quality_Evaluator_for_Text-to-3D_Generation_ICCV_2025_paper.html"}]

The paper you're looking for is arXiv:2412.11170, "Benchmarking and Learning Multi-Dimensional Quality Evaluator for Text-to-3D Generation" by Yujie Zhang, Bingyang Cui, Qi Yang, Z
... [906 more characters cut]
```

</details>

<details><summary>result: WebFetch</summary>

```
**Evaluation dimensions:** Five criteria: Geometry Plausibility, Geometry Details, Texture Quality, Geometry-Texture Coherence, and Prompt-Asset Alignment.

**Pairwise vs. absolute scoring:**
- **Pairwise:** Annotators pick the better of two models generated from the same prompt, per dimension (A better, B better, tie, or both bad). Votes come from the public 3DGen-Arena platform and from expert annotators. Expert comparisons yielded about 68,400 cleaned votes.
- **Absolute:** Experts score each model on a fixed range per dimension ([0,9], [0,4], or [0,1]), after ranking all models for the same prompt. Each model had two annotators, producing 56,100 weighted entries.

**Rating system:** Human leaderboards use Elo ratings (Elo, 1967) over about 13.8k expert comparisons. Bradley-Terry is not mentioned. For GPTEval3D and the authors' models, ranking scores start at 1,000 with a K-factor of 32.

**3DGen-Score (CLIP-based):**
- Initialized from CLIP-ViT-H/14, using four-view normal and RGB renderings.
- Trained in two stages: first contrastive alignment, then preference training on comparison votes (KL loss over softmaxed scores).
- Outputs a win-rate tuple across the five dimensions.
- A companion absolute-score predictor, 3DGen-SP, adds predictor heads trained with MSE.

**3DGen-Eval (MLLM-based):**
- Built on MV-LLaVA/LLaVA, answering in a question-and-answer style with explanations.
- Takes a 2×2 grid of images that includes normal renderings.
- Trained in two stages: vision-e
... [1402 more characters cut]
```

</details>

**tool call:** WebSearch

```
{
 "query": "T3Bench benchmarking text-to-3D generation arXiv 2310.02977",
 "mode": "standard"
}
```

**tool call:** WebSearch

```
{
 "query": "benchmark texture generation 3D PBR material quality evaluation human preference VLM 2025 arXiv",
 "mode": "extended"
}
```

**tool call:** WebSearch

```
{
 "query": "MLLM-as-a-Judge benchmark vision-language arXiv 2402.04788 pair comparison scoring bias",
 "mode": "standard"
}
```

**tool call:** WebSearch

```
{
 "query": "LLM judge position bias swap order calibration paper \"Large Language Models are not Fair Evaluators\" arXiv",
 "mode": "standard"
}
```

<details><summary>result: WebSearch</summary>

```
Web search results for query: "T3Bench benchmarking text-to-3D generation arXiv 2310.02977"

Links: [{"title":"arxiv.org","url":"https://arxiv.org/abs/2310.02977?context=cs"},{"title":"arxiv.org","url":"https://arxiv.org/abs/2310.02977v2"},{"title":"11institutetext: Tsinghua University 22institutetext: Shanghai Jiao Tong University","url":"https://arxiv.org/html/2310.02977v2"},{"title":"T$^3$Bench: Benchmarking Current Progress in Text-to-3D Generation","url":"https://arxiv.org/pdf/2310.02977"},{"title":"T$^3$Bench: Benchmarking Current Progress in Text-to-3D Generation","url":"https://katalog.lib.cas.cz/KNAV/EdsRecord/edsarx,edsarx.2310.02977"},{"title":"www.bibsonomy.org","url":"https://www.bibsonomy.org/bibtex/1c0e37a66781369f65cb4991cbf04eaed?lang=en"},{"title":"www.catalyzex.com","url":"https://www.catalyzex.com/paper/arxiv:2310.02977"},{"title":"T$^3$Bench: Benchmarking Current Progress in Text-to-3D Generation","url":"https://aitopics.org/doc/arxivorg:228BBD6B"},{"title":"benchmarking current progress","url":"https://aitopics.org/tag/benchmarking current progress"},{"title":"Text-to-3D by Stitching a Multi-view Reconstruction Network to a Video Generator","url":"https://arxiv.org/pdf/2510.13454"}]

The T3Bench paper is arXiv:2310.02977, "T$^3$Bench: Benchmarking Current Progress in Text-to-3D Generation," by Yuze He, Yushi Bai, and seven other Tsinghua and Shanghai Jiao Tong University co-authors. It was first submitted on 4 October 2023 and revised on 17 April 2024 (v
... [1072 more characters cut]
```

</details>

<details><summary>result: WebSearch</summary>

```
Web search results for query: "benchmark texture generation 3D PBR material quality evaluation human preference VLM 2025 arXiv"

Links: [{"title":"UltraTex: Aligning Physical Knowledge for High-Fidelity PBR Texture Generation","url":"https://arxiv.org/html/2611.24941v1"},{"title":"UltraTex: Aligning Physical Knowledge for High-Fidelity PBR Texture Generation","url":"https://arxiv.org/pdf/2611.24941"},{"title":"SUPRA-TEX:","url":"https://arxiv.org/html/2610.22352v1"},{"title":"3DGen-Bench: Comprehensive Benchmark Suite for 3D Generative Models","url":"https://arxiv.org/pdf/2503.21745"},{"title":"VideoMat: Extracting PBR Materials from Video Diffusion Models","url":"https://arxiv.org/html/2506.09665v2"},{"title":"MVPainter: Accurate and Detailed 3D Texture Generation via Multi-View Diffusion with Geometric Control","url":"https://arxiv.org/pdf/2505.12635"},{"title":"PacTure: Efficient PBR Texture Generation on Packed Views with Visual Autoregressive Models","url":"https://arxiv.org/pdf/2505.22394"},{"title":"3D-DefectBench: A Controlled Factorial Study of","url":"https://arxiv.org/pdf/2607.10826"},{"title":"LumiTex: Towards High-Fidelity PBR Texture Generation with Illumination Context","url":"https://arxiv.org/pdf/2511.19437"}]

The search turned up several recent papers that pair human preference studies with VLM-based evaluation for texture and PBR quality. None is a standalone PBR benchmark, so the closest fit is a combined evaluation protocol.

- **UltraTex (arXiv 2611.249
... [1601 more characters cut]
```

</details>

<details><summary>result: WebSearch</summary>

```
Web search results for query: "LLM judge position bias swap order calibration paper "Large Language Models are not Fair Evaluators" arXiv"

Links: [{"title":"arxiv.org","url":"https://arxiv.org/pdf/2305.17926v1.pdf"},{"title":"Large Language Models are not Fair Evaluators","url":"https://arxiv.org/pdf/2305.17926"},{"title":"arxiv.org","url":"https://arxiv.org/pdf/2305.17926v2.pdf"},{"title":"Computer Science > Computation and Language","url":"https://arxiv.org/abs/2305.17926v1"},{"title":"2024.acl long.511","url":"https://aclanthology.org/2024.acl-long.511"},{"title":"arxiv.org","url":"https://arxiv.org/pdf/2406.07791v4"},{"title":"2024.acl long.511","url":"https://aclanthology.org/2024.acl-long.511.pdf"},{"title":"Juding the Judges: A Systematic Investigation of Position Bias in Pairwise Comparative Assessments by LLMs","url":"https://arxiv.org/html/2406.07791v6"},{"title":"Judging the Judges: A Systematic Study of Position Bias in LLM-as-a-Judge","url":"https://arxiv.org/html/2406.07791v7"},{"title":"Juding the Judges: A Systematic Investigation of Position Bias in Pairwise Comparative LLM-as-a-Judge","url":"https://arxiv.org/html/2406.07791v5"}]

The main paper is arXiv 2305.17926, "Large Language Models are not Fair Evaluators" by Peiyi Wang and colleagues at Peking University. It was first submitted on 29 May 2023 and revised in August 2023, and it was published at ACL 2024 (pages 9440–9450). The authors uncover a systematic bias in using LLMs such as GPT-4 as referees t
... [1516 more characters cut]
```

</details>

<details><summary>result: WebSearch</summary>

```
Web search results for query: "MLLM-as-a-Judge benchmark vision-language arXiv 2402.04788 pair comparison scoring bias"

Links: [{"title":"arxiv.org","url":"https://arxiv.org/pdf/2402.04788.pdf"},{"title":"arxiv.org","url":"https://arxiv.org/pdf/2402.04788v3"},{"title":"arxiv.org","url":"https://arxiv.org/abs/2402.04788"},{"title":"arxiv.org","url":"https://arxiv.org/abs/2402.04788v1"},{"title":"arxiv.org","url":"https://arxiv.org/abs/2402.04788v2"},{"title":"MLLM-as-a-Judge: Assessing Multimodal LLM-as-a-Judge with Vision-Language Benchmark","url":"https://arxiv.org/pdf/2402.04788"},{"title":"proceedings.mlr.press","url":"https://proceedings.mlr.press/v235/chen24h.html"},{"title":"icml.cc","url":"https://icml.cc/virtual/2024/poster/33545"},{"title":"mllm as a judge","url":"https://github.com/dongping-chen/mllm-as-a-judge"},{"title":"2026.acl long.1162","url":"https://aclanthology.org/2026.acl-long.1162.pdf"}]

The paper is arXiv:2402.04788, "MLLM-as-a-Judge: Assessing Multimodal LLM-as-a-Judge with Vision-Language Benchmark" by Dongping Chen and nine co-authors. It was submitted on 7 Feb 2024 and last revised 11 Jun 2024, and is listed as an ICML 2024 (Oral) paper.

- **Tasks:** The benchmark covers three distinct tasks: Scoring Evaluation, Pair Comparison, and Batch Ranking.
- **Pair comparison vs. other tasks:** MLLMs exhibit alignment with human judgments in Pair Comparison, while notable discrepancies can be found in Scoring Evaluation and Batch Ranking.
- **Bias and rel
... [948 more characters cut]
```

</details>

**tool call:** WebFetch

```
Give full title, authors, date, and the abstract. What did it find about VLM judges vs humans, including texture defects, position bias, absolute vs pairwise, reference images?
```

**tool call:** WebFetch

```
Title, authors, date, abstract. Describe the VLM-based texture evaluation protocol (pairwise, Elo, local crops, dimensions) if described.
```

**tool call:** WebSearch

```
{
 "query": "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena 2306.05685 position bias swap; self-preference bias LLM evaluators recognize favor own generations arXiv",
 "mode": "standard"
}
```

<details><summary>result: WebFetch</summary>

```
**Title:** MVPainter: Accurate and Detailed 3D Texture Generation via Multi-View Diffusion with Geometric Control

**Authors:** Mingqi Shao, Feng Xiong, Zhaoxu Sun, Mu Xu

**Date:** Submitted May 19, 2025 (arXiv:2505.12635, cs.CV)

**Abstract summary:** The paper studies 3D texture generation along three dimensions: reference-texture alignment, geometry-texture consistency, and local texture quality. It proposes MVPainter, which uses data filtering and augmentation to improve texture fidelity and detail, and ControlNet-based geometric conditioning to improve texture-geometry alignment. It also extracts physically-based rendering (PBR) attributes from generated views to produce PBR meshes. The authors report state-of-the-art results on all three dimensions, and they release their full pipeline as open source.

**Evaluation protocol:** The page does not describe a VLM-based evaluation protocol. It says only that the method's results were shown through "human-aligned evaluations." It does not mention pairwise comparisons, Elo ratings, local crops, or per-dimension scoring procedures. The full paper, available through the HTML or PDF links on the page, would be needed for those details.
```

</details>

<details><summary>result: WebFetch</summary>

```
**Title:** 3D-DefectBench: A Controlled Factorial Study of Vision-Language Model Evaluation Pipelines for Fine-Grained 3D Generation Defects

**Authors:** Zhenyu Zhao, Nanshan Jia, Jihyeon Je, Yifu Tang, Alvin Chan, Michael Spedden, Michael V. Palleschi, Sui Huang, Jingshen Wang, Zeyu Zheng

**Date:** Submitted 12 July 2026 (v1); revised 6 October 2026 (v2). arXiv:2607.10826 (cs.CV)

**Abstract summary:** The paper introduces 3D-DefectBench, a benchmark for analyzing how automated vision-language model (VLM) judges of generated 3D assets perform. It adds nine binary fine-grained defect labels (geometry, texture, prompt adherence) and optional human severity annotations to holistic ratings and pairwise preferences. Using a factorial design across 84 inference configurations, the authors vary the VLM, camera protocol, visual input, and prompt schema.

**Findings on VLM judges vs. humans:**
- **Model choice matters most.** The paper says model choice is "the dominant source of variation in agreement with human labels." Other pipeline factors also affect agreement, interact with the model, and can change which configuration performs best.
- **Compact camera setup works well.** A six-view RGB protocol performs about as well as denser view sets and configurations with depth or normal channels, so the authors suggest it as a cost-effective default.
- **VLMs still trail humans.** Even the best of 12 VLMs falls short of trained human labelers.
- **Texture is hardest.** Texture agreeme
... [758 more characters cut]
```

</details>

<details><summary>result: WebSearch</summary>

```
Web search results for query: "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena 2306.05685 position bias swap; self-preference bias LLM evaluators recognize favor own generations arXiv"

Links: [{"title":"Judging LLM-as-a-Judge","url":"https://arxiv.org/html/2306.05685v4"},{"title":"arxiv.org","url":"https://arxiv.org/pdf/2306.05685v1"},{"title":"arxiv.org","url":"https://arxiv.org/pdf/2306.05685"},{"title":"par.nsf.gov","url":"https://par.nsf.gov//servlets/purl/10524103"},{"title":"Judging LLM-as-a-Judge","url":"https://ar5iv.labs.arxiv.org/html/2306.05685"},{"title":"Computer Science > Computation and Language","url":"https://arxiv.org/abs/2306.05685"},{"title":"Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena","url":"https://neurips.cc/virtual/2023/poster/73434"},{"title":"arxiv.org","url":"https://arxiv.org/abs/2306.05685v1"},{"title":"nips.cc","url":"https://nips.cc/virtual/2023/poster/73434"},{"title":"License: CC BY 4.0","url":"https://arxiv.org/html/2604.23178"}]

The search confirms the paper and its main bias findings, though it didn't return the position-swap details or the self-preference experiments themselves.

- **Paper:** The arXiv abstract page lists it as "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena," first submitted 9 June 2023 and last revised 24 December 2023 (v4). The MT-bench questions, 3K expert votes, and 30K conversations with human preferences are publicly available.
- **Biases studied:** The paper examines the usage and limit
... [1017 more characters cut]
```

</details>

**tool call:** WebFetch

```
Describe exactly the evaluation protocol for texture quality: VLM used, pairwise vs absolute, Elo, why (e.g. VLM misses local detail in large concatenated images), crops/zoom, and any human validation numbers.
```

**tool call:** WebSearch

```
{
 "query": "Panickssery \"LLM Evaluators Recognize and Favor Their Own Generations\" arXiv 2404.13076",
 "mode": "standard"
}
```

**tool call:** WebSearch

```
{
 "query": "Prometheus-Vision vision-language model as a judge fine-grained evaluation score rubric reference arXiv",
 "mode": "standard"
}
```

<details><summary>result: WebSearch</summary>

```
Web search results for query: "Prometheus-Vision vision-language model as a judge fine-grained evaluation score rubric reference arXiv"

Links: [{"title":"arxiv.org","url":"https://arxiv.org/html/2401.06591v1"},{"title":"Prometheus-Vision: Vision-Language Model as a Judge for Fine-Grained Evaluation","url":"https://iclr.cc/virtual/2024/21189"},{"title":"arxiv.org","url":"https://arxiv.org/pdf/2401.06591v1.pdf"},{"title":"arxiv.org","url":"https://arxiv.org/abs/2401.06591v1"},{"title":"2024.findings acl.672","url":"https://aclanthology.org/2024.findings-acl.672"},{"title":"2024.findings acl.672","url":"https://aclanthology.org/2024.findings-acl.672.pdf"},{"title":"Prometheus-Vision: Vision-Language Model as a Judge for Fine-Grained Evaluation","url":"https://arxiv.org/pdf/2401.06591"},{"title":"Prometheus-Vision: Vision-Language Model as a Judge for Fine-Grained Evaluation","url":"https://www.paperswithcode.com/paper/prometheus-vision-vision-language-model-as-a"},{"title":"huggingface.co","url":"https://huggingface.co/prometheus-eval/prometheus-vision-7b-v1.0/raw/main/README.md"},{"title":"sue park","url":"https://aclanthology.org/people/sue-park/"}]

The paper is arXiv:2401.06591, "Prometheus-Vision: Vision-Language Model as a Judge for Fine-Grained Evaluation" by Seongyun Lee, Seungone Kim, Sue Hyun Park, Geewook Kim, and Minjoon Seo (KAIST AI and NAVER). It was submitted on 12 Jan 2024 under cs.CL, and the peer-reviewed version appeared in Findings of ACL 2024, pages 11286–
... [1226 more characters cut]
```

</details>

<details><summary>result: WebFetch</summary>

```
**Evaluation protocol for texture quality**

- **Why not standard metrics:** The authors avoid FID, PSNR, LPIPS, and SSIM, which compare against ground truth and can be distorted by brightness and saturation differences.
- **Judge model:** Qwen2.5-VL-32B serves as the vision-language model (VLM). The approach is inspired by GPTEval3D.
- **Dimensions:** Each method is judged separately on reference-texture alignment, geometry-texture consistency, and local texture quality.
- **Rendering:** For each method, four images are rendered from the textured mesh.
- **Pairwise comparison:** For each pair of methods, their renders are concatenated into one image, and the VLM judges which is better. Outcomes are scored 1 (first wins), 0 (second wins), or 0.5 (tie).
- **Why pairwise:** The authors found that when many methods are concatenated into one large image, the VLM struggles to capture local details, making its judgments less accurate. They therefore compare two methods at a time.
- **Elo scoring:** Comparison outcomes are converted to Elo ratings using the standard expected-score update. The comparisons are shuffled and the calculation is repeated 100 times, and the average is reported. The paper does not give the K-factor or initial ratings.
- **Crops and zoom:** The paper does not mention cropping or zooming into regions. Local detail is assessed only through the concatenated full renders.
- **Human validation:** Five participants made pairwise judgments on textured TripoSG meshe
... [270 more characters cut]
```

</details>

<details><summary>result: WebSearch</summary>

```
Web search results for query: "Panickssery "LLM Evaluators Recognize and Favor Their Own Generations" arXiv 2404.13076"

Links: [{"title":"Computer Science > Computation and Language","url":"https://www.arxiv.org/abs/2404.13076"},{"title":"arxiv.org","url":"https://arxiv.org/abs/2404.13076v1"},{"title":"www.arxiv.org","url":"https://www.arxiv.org/pdf/2404.13076"},{"title":"arxiv.org","url":"https://arxiv.org/pdf/2404.13076v1"},{"title":"LLM Evaluators Recognize and Favor Their Own Generations","url":"https://neurips.cc/virtual/2024/oral/97998"},{"title":"LLM Evaluators Recognize and Favor Their Own Generations","url":"https://arxiv.org/html/2404.13076v1"},{"title":"LLM Evaluators Recognize and Favor Their Own Generations","url":"https://nips.cc/virtual/2024/oral/97998"},{"title":"huggingface.co","url":"https://huggingface.co/papers/2404.13076"},{"title":"LLM Evaluators Recognize and Favor Their Own Generations","url":"https://papers.nips.cc/paper_files/paper/2024/hash/7f1f0218e45f5414c79c0679633e47bc-Abstract-Conference.html"},{"title":"LLM Evaluators Recognize and Favor Their Own Generations","url":"https://neurips.cc/virtual/2024/poster/96672"}]

The paper is arXiv:2404.13076, "LLM Evaluators Recognize and Favor Their Own Generations" by Arjun Panickssery, Samuel R. Bowman, and Shi Feng. It was submitted on 15 April 2024 and later appeared at NeurIPS 2024 as a main-track paper.

- **Core question:** The authors ask whether LLM evaluators favor their own outputs because they
... [1153 more characters cut]
```

</details>

**tool call:** WebFetch

```
Give exact details: position bias consistency rates for GPT-4 (Table), the swap-position mitigation (how inconsistent results are handled), few-shot judge effect on consistency, reference-guided judge, and agreement numbers GPT-4 vs human and human vs human.
```

<details><summary>result: WebFetch</summary>

```
**Position bias:** GPT-4 with the default prompt gave consistent verdicts in 65.0% of cases when answer order was swapped (Table 2). It favored the first position in 30.0% of cases and the second in 5.0%. With the renamed-assistants prompt, consistency was 66.2%. The paper says only GPT-4 was consistent in more than 60% of cases.

**Swap-position mitigation:** The judge is called twice with the two answers in swapped order. A win is declared only if the same answer is preferred in both orders. If the verdicts conflict, the result is recorded as a tie. The paper uses this conservative approach in its experiments. A more aggressive alternative is random position assignment, which the paper suggests can work at large scale.

**Few-shot judge:** Adding three worked judgment examples raised GPT-4's consistency from 65.0% to 77.5% (Table 13). First-position bias fell to 10.0% and second-position bias rose to 12.5%. The paper cautions that high consistency doesn't guarantee accuracy, and the longer prompts make API calls about 4× more expensive. Few-shot pairwise GPT-4 agreed with humans at roughly the same level as zero-shot.

**Reference-guided judge:** On 10 math questions (20 judgments with both orderings), the default prompt had a failure rate of 14/20 (70%). Chain-of-thought gave 6/20 (30%), and the reference-guided prompt gave 3/20 (15%). A failure means GPT-4 judged an incorrect answer to be correct.

**Agreement, GPT-4 vs. human (MT-bench, non-tie votes, S2):** 85% on the f
... [408 more characters cut]
```

</details>

## Agent

I verified 15 papers below, each with a working arXiv ID or URL. Three limits: for 3D-DefectBench I read only the abstract, for MVPainter only the evaluation section, and for T3Bench, Eval3D and MATE-3D only the arXiv listings.

**Bai & Li 2024 (arXiv:2401.02620).** The overview cites no dedicated evaluation or user-study papers. Its evaluation content is the metrics that individual methods report:
- CLIP score and user studies (RichDreamer [5], One-2-3-45++ [17])
- Chamfer distance, PSNR, SSIM and LPIPS on Google Scanned Objects (Wonder3D [19], [33])
- avatar user studies (DreamWaltz [43], HumanNorm [44])

Its Section 3.2 says there is no precise metric for 3D generation and that the field relies on blind user tests. Its reference list is a dead end for your question.

## Papers

| Title | Authors, year | ID / URL | Method | Why it helps you |
|---|---|---|---|---|
| GPT-4V(ision) is a Human-Aligned Evaluator for Text-to-3D Generation (GPTEval3D) | Wu, Yang, … Wetzstein, 2024 (CVPR) | arXiv:2401.04092 | Pairwise only. Each asset shown as 1/4/9-view grids of RGB and normal renders; the answer is an ensemble of perturbed queries (layout, view count, flips, prompt variant), turned into Elo. Kendall τ 0.710 with experts on average, 0.821 on texture detail. | Pairwise judging plus a perturbation ensemble is the proven recipe. The authors admit position bias the flips only partly fix, and report that low-level noise distracts the judge. |
| 3DGen-Bench / 3DGen-Arena | Zhang, Zhang, Wu, … Liu, 2025 | arXiv:2503.21745 | Arena of about 68k expert pairwise votes plus absolute scores on 5 dimensions (including texture quality), Elo with K=32. Trains a CLIP scorer (3DGen-Score) and an MLLM judge (3DGen-Eval). | A trained scorer beat GPTEval3D on human agreement (image-to-3D τ 0.856 vs 0.600). The authors say black-box MLLM judges are "irreproducible", which matches your 6.3–7.4 drift. |
| T³Bench | He, Bai, … 2023 | arXiv:2310.02977 | Multi-view text-image quality score plus caption→GPT-4 alignment score. | Early baseline only. Too weak to judge texture. |
| Eval3D | Duggal, Hu, … Ma, 2025 (CVPR) | arXiv:2504.18509 | Measures how much several foundation models and tools agree, per pixel (geometric, semantic, structural consistency, plus aesthetics). | Model for deterministic checks that can sit beside a VLM. They criticise "black-box MLLM coarse assessment". |
| MATE-3D / HyperScore | Zhang, Cui, Yang, Li, Xu, 2024/25 (ICCV) | arXiv:2412.11170 | 1,280 meshes, each rated by 21 people on alignment, geometry, texture and overall. Hypernetwork predicts a score per dimension. | Shows each criterion needs its own scorer. Also an absolute-rating dataset you could use for calibration. |
| MVPainter | Shao, Xiong, Sun, Xu, 2025 | arXiv:2505.12635 | Texture judge (Qwen2.5-VL-32B) compares two methods at a time on 4 renders; Elo averaged over 100 shuffled orderings. | Found the VLM misses local texture detail when many images are packed into one, so they compare only pairs. Human check: 5 people, trends matched, but agreement was worst on local texture quality. |
| 3D-DefectBench | Zhao, Jia, … Zheng, 2026 | arXiv:2607.10826 | 12 VLMs × 84 pipeline setups tested against human labels for 9 defect types. | The choice of VLM matters most. Six RGB views is enough as a default. Texture is the hardest category, and every VLM is still below trained humans. |
| Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena | Zheng et al., 2023 (NeurIPS) | arXiv:2306.05685 | Judge each pair in both orders; a win counts only if both orders agree, otherwise tie. | GPT-4 kept its verdict when the order was swapped only 65% of the time. 3 worked examples raised that to 77.5%. A reference answer cut wrong verdicts from 70% to 15%. Judge–human agreement (85%) was about human–human (81%). |
| Large Language Models are not Fair Evaluators | Wang et al., 2023 (ACL 2024) | arXiv:2305.17926 | Measures how often verdicts flip when order is swapped (conflict rate). Fixes it by having the judge write its evidence before scoring and by averaging scores over both orders. | A concrete fix for position bias when you need an absolute score. |
| Judging the Judges: position bias in LLM-as-a-Judge | Shi et al., 2024 | arXiv:2406.07791 | Metrics: repetition stability, position consistency, preference fairness. | Judges look consistent when the quality gap is large, which is why your critic picks the reference 100% of the time. You need opponents closer in quality. |
| MLLM-as-a-Judge | Chen et al., 2024 (ICML) | arXiv:2402.04788 | Compares absolute scoring, pairwise comparison and batch ranking for VLM judges. | VLMs agree with humans on pairwise comparison but diverge on absolute scoring and batch ranking. This is direct evidence against your 0–10 scores. |
| Prometheus-Vision | Lee, Kim, … Seo, 2024 | arXiv:2401.06591 | The judge gets a rubric with a description for each score level plus a reference answer. | Pattern for anchoring absolute scores. |
| LLM Evaluators Recognize and Favor Their Own Generations | Panickssery, Bowman, Feng, 2024 (NeurIPS) | arXiv:2404.13076 | The more a model can recognise its own output, the more it favours it. | Your critic may share a model family with the Blender code's author. A judge from a different family removes that risk. Lower priority. |
| 3D Arena | Ebert, 2025 | arXiv:2506.18787 | About 123k human votes on image-to-3D pairs. | A source of human preference data. |
| VideoMat | 2025 | arXiv:2506.09665 | PBR realism judged by both human annotators and GPT-4o as win rates against baselines. | Seen only in search snippets. |

**Uncertain, not verified (search snippets only):**
- UltraTex (arXiv:2611.24941): 31 professional modellers rated albedo, roughness and metallic on a 1–5 scale.
- SUPRA-Tex (arXiv:2610.22352)
- MM-JudgeBias (ACL 2026)

Treat their claims as unverified.

## Three protocols the literature supports best

**1. Stop scoring "ours vs. pro" and rank everything on one Bradley-Terry/Elo ladder with graded anchors.** Your critic finds the reference too easy to spot, so the test always gives the same answer.
- Build an anchor ladder by degrading each Poly Haven reference in steps: remove the normal and roughness maps, halve the texture resolution, flatten the albedo, remove the wear. This gives known rungs between 0 and 10.
- Also include several past versions of your own asset.
- Run pairwise comparisons only (MLLM-as-a-Judge, MVPainter), one criterion per query, on six RGB views plus normals (GPTEval3D, 3D-DefectBench).
- Fit Elo or Bradley-Terry and report which rung your asset sits between. That gives you a gradient, and because anchors are always in the pool, rounds stay comparable.

**2. Make every judgment both-order and ensembled, and measure the bias as you go.**
- Ask each pair in both orders and count a win only if both agree; otherwise it is a tie (Zheng).
- Add GPTEval3D-style perturbations: flip the images, change the grid layout, show RGB only vs. normals.
- Log the conflict rate and how often repeated runs agree (Wang; Shi). A high conflict rate on a criterion means that criterion is noise.
- If you must keep absolute scores, put fixed anchor images and a description for each score level in every prompt (Prometheus-Vision). Have the critic write evidence before the number (Wang).
- Rescale each round so the anchors hold their fixed values. That cancels the 6.3–7.4 drift.

**3. Check the critic against humans before trusting it.**
- Collect 50–100 pairs labelled by you and ideally one more person. Include close pairs, not just ours-vs-reference.
- Report pairwise agreement and Kendall τ per criterion against your own human–human agreement. GPTEval3D reached τ ≈ 0.71; Zheng's bar is "about human–human".
- Drop or reweight criteria where the critic fails. Texture and local detail are the most likely to fail (3D-DefectBench, MVPainter). For those, add close-up crops at the same scale for both images, since full grids hide local detail.
- Re-run this check whenever you change the judge model or prompt. Use a judge from a different model family than the one that writes the assets (Panickssery).
