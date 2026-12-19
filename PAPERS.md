# Papers behind the hydrant

References only; the PDFs are not redistributed. For each paper, `papers/notes/<slug>.md` is our page-cited
reading note and `papers/extractions/<slug>.md` lists what the hydrant pipeline took from it.

## Judging 3D assets with vision models

| paper | link | what the hydrant pipeline took |
|---|---|---|
| Wu, Yang, Li et al., *GPT-4V(ision) is a Human-Aligned Evaluator for Text-to-3D Generation* (GPTEval3D), CVPR 2024 | [arXiv:2401.04092](https://arxiv.org/abs/2401.04092) | Pairwise-only judging, an Elo/Bradley-Terry fit, RGB + normal panels, human-agreement targets (τ ≈ 0.7) |
| Chen et al., *MLLM-as-a-Judge*, ICML 2024 | [arXiv:2402.04788](https://arxiv.org/abs/2402.04788) | VLMs agree with humans on pairs but not on absolute scores. One short analysis before the verdict, `[[A]]/[[B]]/[[C]]`, no batch ranking |
| Shi et al., *Judging the Judges: A Systematic Study of Position Bias in LLM-as-a-Judge* | [arXiv:2406.07791](https://arxiv.org/abs/2406.07791) | Position consistency, preference fairness and repetition stability. Which ones void a round and which are flags. Bias peaks on near-equal pairs |
| Gu, Huang, Je, Yang, Guibas, *BlenderGym*, 2025 | [arXiv:2504.01786](https://arxiv.org/abs/2504.01786) | Both orders always, all-pairs instead of knockout, keep only ladder steps a judge can tell apart |
| Gao et al., *3DCodeBench*, 2026 | [arXiv:2606.01057](https://arxiv.org/abs/2606.01057) | Judge vs human agreement (77 %, κ 0.54), Bradley-Terry with bootstrap CIs, ties as half wins, show a reference image |
| Zhang et al., *3DGen-Bench*, 2025 | [arXiv:2503.21745](https://arxiv.org/abs/2503.21745) | Pairwise per criterion, the expected-agreement metric for calibration, gold pairs and swapped repeats |
| Zhao et al., *3D-DefectBench*, 2026 | [arXiv:2607.10826](https://arxiv.org/abs/2607.10826) | Texture defects are the hardest for VLMs, so measure texture deterministically. The judge must order a known ladder |
| Gao et al., *3DCodeVerse: Exploring 3D Worlds as Code*, 2026 | [arXiv:2610.22341](https://arxiv.org/abs/2610.22341) | Assets as code, deterministic gates before the VLM, a judge that never sees code, both-order pairwise verdicts |
| Bai & Li, *Progress and Prospects in 3D Generative AI*, 2024 | [arXiv:2401.02620](https://arxiv.org/abs/2401.02620) | "No precise metric, blind user tests", the motivation for a blind judge |

## Measuring textures and materials

| paper | link | what the hydrant pipeline took |
|---|---|---|
| Ding, Ma, Wang, Simoncelli, *Image Quality Assessment: Unifying Structure and Texture Similarity* (DISTS), TPAMI 2020 | [arXiv:2004.07728](https://arxiv.org/abs/2004.07728) | Texture-tolerant perceptual distance between our maps and reference scans, and a noise floor from crops of the same scan |
| Nehmé et al., *Textured Mesh Quality Assessment*, 2023 | [arXiv:2202.02397](https://arxiv.org/abs/2202.02397) | Degradation ladders (levels per knob, saturating at the top), 2AFC session design with traps and repeats |
| Wolski et al., *Selecting texture resolution using a task-specific visibility metric* (VisTexRes), Pacific Graphics 2019 | [project page](https://texture-metrics.mpi-inf.mpg.de) | Texel-density floors (≈1 texel per pixel at the close-up distance), normal maps one octave below albedo, resolution-ladder spacing |
| Li et al., *VLMaterial: Procedural Material Generation with Large Vision-Language Models*, ICLR 2025 | [arXiv:2501.18623](https://arxiv.org/abs/2501.18623) | Style loss / sliced-Wasserstein distance as "distance to a reference material", fitting procedural parameters to a reference |
| Vecchio & Deschaintre, *MatSynth: A Modern PBR Materials Dataset*, CVPR 2024 | [arXiv:2401.06056](https://arxiv.org/abs/2401.06056) | The source of per-category CC0 reference materials, and the warning that physical scale is mostly unknown |
| McDermott (Allegorithmic/Adobe), *The PBR Guide*, parts 1-2; Lagarde, *DONTNOD PBR chart* | [PBR Guide](https://www.adobe.com/learn/substance-3d-designer/web/the-pbr-guide-part-2), [DONTNOD chart](https://seblagarde.wordpress.com/2014/04/14/dontnod-physically-based-rendering-chart-for-unreal-engine-4/) | PBR validity checks: dielectric albedo 30-240 sRGB, metal reflectance, binary metallic, linear data maps |

## Shape

| paper | link | what the hydrant pipeline took |
|---|---|---|
| Lin et al., *Modeling 3D Shapes by Reinforcement Learning*, ECCV 2020 | [arXiv:2003.12397](https://arxiv.org/abs/2003.12397) | Primitives first, then edit: the hydrant's part spec and blockout before detail |

## CC0 assets used (not included)

- Poly Haven, *fire_hydrant* by Gonçalo Felício, CC0 1.0: the top of the judging ladder.
- 277 CC0 material scans from Poly Haven, ambientCG and MatSynth (CC0 rows only), in 25 categories: the J1
  references. `code/judge/fetch_refs.py` lists and downloads them.
