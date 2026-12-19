# 3D-DefectBench: judge extraction for game2 (m-judge)

Source: Zhao et al., Roblox/Berkeley, arXiv:2607.10826v2 (Oct 2026), 47 pp. Full note: `site/docs/3d-defectbench.md`. Read via text extraction; figure images not viewed, captions and tables read in full.

## What it is
Absolute binary judging of 9 defects (5 geometry, 4 texture), not pairwise (no Elo/BT). Value for game2: measurement discipline, render/prompt protocol, human-ceiling calibration, and where VLM judges fail (texture) (pp. 1, 5).

## Protocols worth copying
- **Render** (Table 24, p. 46): 512×512 per view; azimuth 45/135/225/315° at 0° plus top/bottom, one 3×2 grid (1536×1024); yfov 30°, unit-sphere normalised, 1.10 margin, distance capped "so all panels share one scale". Flat ambient, black background. Lighting never varied (p. 9).
- **One grid image per call**: "fixed token cost and consistent cross-view alignment" (p. 9).
- **Prompt c004** (Rubric-Guided Checklist, App. C pp. 37–39). Verbatim: "Carefully inspect all views before making a judgment. If a geometry defect is visible in any view, even if only partially visible, mark that defect as present." / "Do not assume hidden defects that are not visually supported." Each defect: definition, "This includes:" bullets, named "Examples:", a "Do not mark this category for ..." exclusion. Output strict JSON per defect `{"label": 0 or 1, "evidence": "short evidence or not observed"}`; "Do not include any text outside the JSON."
- **Stats** (p. 10; App. E–F): macro MCC (F1 secondary); asset-cluster bootstrap (1,000–2,000 resamples of whole assets); config comparisons by paired bootstrap ΔMCC, separable only if the 95% CI excludes 0.
- **Human ceiling** (p. 25): hold one human out; score that human and the VLM against the same remaining target.

## Numbers that matter
- Model choice dominates: best-vs-worst model gap 0.169 MCC (geo), 0.117 (tex); visual-input/camera/prompt gaps each ≤0.023 (Table 18). Factors interact with the model, model×visual input strongest (p. 14).
- 14 views do not beat 6; colour-free channels hurt; normals-only texture MCC 0.012 (Table 5, p. 14). Rubric prompts help hard geometry defects slightly (p. 12).
- Best VLM vs held-out human (Table 14): expert ref geo 0.403 vs 0.519, tex 0.206 vs 0.312; silver LOO geo 0.259 vs 0.316, tex 0.219 vs 0.289. Best VLMs ≈70th–77th percentile of individual labelers; none at the top (p. 28).
- Humans disagree on texture: expert κ 0.28–0.36 (Table 2); silver vs expert majority 57.6% on texture (κ 0.16) vs 78.6% geometry (κ 0.44) (Table 13).
- Texture rankings unstable: best texture MCC 0.406 (expert) → 0.168 (silver) (p. 18); texture config ranks do not transfer to TRELLIS (ρ 0.27; c004 falls to rank 20) (Table 6).
- Biases (Table 9): overcall missing parts (silver FP share 0.78) and baked lighting (expert 0.69); strongly undercall misplaced texture (recall 0.25/0.19) and noise/blur on silver (recall 0.31).
- Severity: recall 0.355 → 0.428 against human-Major defects, but binary calls "cannot grade severity" (Table 10, p. 20).
- Image-only keeps most signal (expert geo 0.248 vs full 0.298); prompt-only and CLIP near 0 (Table 11).
- Directional test (p. 23): of 6 human-significant generator gaps, strong judges match direction on 4–5/6, weak 0–2/6; weak judges invent gaps (Qwen2.5-VL-7B: 3 of 9).
- Cheap Gemini 3.1 Flash-Lite competitive on geometry, "useful for pipeline selection" (p. 25). Hosted snapshots drift; raw predictions released (p. 46).

## Concrete requirements for game2
1. **Evidence before verdict, no scores.** Judge prompt uses the c004 structure (definition, "This includes", named examples, "Do not mark" exclusions) and strict JSON with a per-criterion `evidence` string. In pairwise mode emit `{criterion: {winner: A|B|tie, severity, evidence}}`, never a 0–10 number (pp. 9, 37–39).
2. **One fixed grid per asset per call**: six views (az 45/135/225/315 + top/bottom), 512 px, shared scale (p. 46). Adaptation (inferred): flat ambient hides normal/roughness response and lighting was untested (p. 9), so use one fixed studio HDRI, identical for both sides of a pair.
3. **RGB only to the judge**; no depth/normal channels (Table 5, p. 14). Normal and roughness evidence goes to the deterministic metrics (plan a).
4. **Texture decisions rest on measurements** (texel density, normal energy per band, roughness histogram); VLM only as tie-breaker. VLMs undercall noise and misplaced texture (recall 0.19–0.31, Table 9); humans agree at κ ≈ 0.16–0.36 (Tables 2, 13).
5. **Directional acceptance test on the ladder.** Adjacent rung pairs have known order; a judge must pick the better rung in both display orders on ≥5/6 of them, with no spurious reversals, or it is rejected (mirrors p. 23).
6. **Screen models before prompts.** Run ≥3 VLMs (one cheap) on the same ladder pairs; the model gap is ≈10× the prompt gap (Table 18). Re-screen when the model changes, since the best prompt is model-specific (p. 14).
7. **Small factorial, not ad-hoc tweaks.** {2 prompt schemas} × {2 view protocols} × {models}; pick the cheapest member of the statistically tied top cluster (paired bootstrap, 2,000 resamples, CI excludes 0) (App. F).
8. **Statistics.** MCC for binary calls, Cohen's κ for agreement with the user; bootstrap over pairs/assets, not calls; always report always-negative and random baselines (MCC 0) (pp. 10, 21–23, 40).
9. **Calibration page measures the human ceiling.** Within ~50 2AFC pairs repeat ~10 in swapped order; the user's self-agreement is the ceiling (adapted from p. 25). Set the ~75% target relative to it, and report texture-only pairs separately (expect lower: 57.6% between human systems, Table 13).
10. **Severity field** `minor | major` per finding (Table 10, p. 20).
11. **Modality ablation once**: text-only (no image) and image-only prompts on ladder pairs. Text-only above chance means the judge answers from priors (Tables 11–12).
12. **Log every raw judge response** with model ID, date and prompt hash, so stats recompute without re-inference despite snapshot drift (p. 46).
13. **Disjoint tuning and report sets** (paper: 500 selection / 506 holdout, p. 40).

## Cited work worth reading next
- GPTEval3D: Wu et al., "GPT-4V(ision) is a human-aligned evaluator for text-to-3D generation", CVPR 2024. Pairwise VLM judge for 3D with Elo; most relevant to plan (c).
- Zheng et al., "Judging LLM-as-a-judge with MT-Bench and Chatbot Arena", NeurIPS 2023: position bias, Elo.
- 3DGen-Bench (2025, arXiv:2503.21745): crowd + expert votes, learned preference model.
- Hi3DEval (2025, arXiv:2508.05609): part-level geometry/texture scoring.
- Eval3D (CVPR 2025, arXiv:2504.18509); T23D-CompBench (arXiv:2509.23841); GT23D-Bench (arXiv:2412.09997); DB-3DME (CVPR 2026).
- Q-Bench (ICLR 2024): VLM low-level perception; Sprague et al., "To CoT or not to CoT?" (ICLR 2025).
