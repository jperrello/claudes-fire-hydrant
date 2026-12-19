# Transcripts

Every agent conversation that built the hydrant and the judge that scored it, in the order they ran.
Converted from Claude Code session logs by `tools/export.py`: prompts, replies and tool calls are kept;
model reasoning, embedded images and system blocks are dropped, tool output is cut to 1500 characters, local paths are rewritten to `game2/` or `~`.

- [00 orchestrator](00-orchestrator.md): the main session. The user's requests, the swarm plan, every
  decision, and the agents' final reports as they came in.


## 01-research

- [3DCodeVerse references on judging](01-research/3dcodeverse-references.md)
- [Survey references + 3D evaluation benchmarks](01-research/survey-and-3d-eval-benchmarks.md)
- [Objective texture / material metrics](01-research/objective-texture-metrics.md)

## 02-papers

- [Paper: 3D-DefectBench](02-papers/3d-defectbench.md)
- [Paper: 3DGen-Bench](02-papers/3dgen-bench.md)
- [Paper: 3DCodeBench](02-papers/3dcodebench.md)
- [Paper: BlenderGym](02-papers/blendergym.md)
- [Paper: GPTEval3D](02-papers/gpteval3d.md)
- [Paper: DISTS (image quality assessment)](02-papers/dists.md)
- [Paper: Judging the Judges](02-papers/judging-the-judges.md)
- [Paper: MLLM-as-a-Judge](02-papers/mllm-as-a-judge.md)
- [Paper: MatSynth](02-papers/matsynth.md)
- [Paper: Textured Mesh Quality Assessment](02-papers/textured-mesh-qa.md)
- [Paper: VLMaterial](02-papers/vlmaterial.md)
- [Paper: VisTexRes](02-papers/vistexres.md)
- [PBR Guide + validation ranges](02-papers/pbr-guide.md)

## 03-code-maps

- [Code map: bench, review, harness](03-code-maps/bench-review-harness.md)
- [Code map: material library and wear masks](03-code-maps/matlib-and-wear.md)
- [Code map: assets, builds, gates](03-code-maps/assets-builds-gates.md)

## 04-lanes

- [Lane metrics (J1 measurements)](04-lanes/01-metrics-J1.md)
- [Lane refs (CC0 reference materials)](04-lanes/02-refs.md)
- [Lane bench (renderer, ladders)](04-lanes/03-bench.md)
- [Lane pairwise (J3 judge)](04-lanes/04-pairwise-J3.md)
- [Lane calib (J4 human calibration page)](04-lanes/05-calib-J4.md)
- [Lane library (fix the material library to J1)](04-lanes/06-library.md)
- [Lane j1-closeout (last library surfaces)](04-lanes/07-j1-closeout.md)
- [Lane ladder-validate (J2 validation round)](04-lanes/08-ladder-validate.md)
- [Lane hydrant-final (hydrant fixes)](04-lanes/09-hydrant-final.md)

## 05-critics/round1

- [Critic, hydrant round 1, set bae253](05-critics/round1/set-bae253.md)
- [Critic, hydrant round 1, set 413147](05-critics/round1/set-413147.md)
- [Critic, hydrant round 1, set eb08e1](05-critics/round1/set-eb08e1.md)
- [Critic, hydrant round 1, set 9e7bbe](05-critics/round1/set-9e7bbe.md)

## 05-critics/round2

- [Critic, hydrant round 2, set abaadd](05-critics/round2/set-abaadd.md)
- [Critic, hydrant round 2, set bf2da6](05-critics/round2/set-bf2da6.md)
- [Critic, hydrant round 2, set 333a3b](05-critics/round2/set-333a3b.md)
- [Critic, hydrant round 2, set 347315](05-critics/round2/set-347315.md)

## 05-critics/ladder-validation

- [Critic, ladder validation, set 8a288d](05-critics/ladder-validation/set-8a288d.md)
- [Critic, ladder validation, set ff7892](05-critics/ladder-validation/set-ff7892.md)
- [Critic, ladder validation, set e768c6](05-critics/ladder-validation/set-e768c6.md)
- [Critic, ladder validation, set 9f3789](05-critics/ladder-validation/set-9f3789.md)
- [Critic, ladder validation, set 4ef20d](05-critics/ladder-validation/set-4ef20d.md)

## 05-critics/round4-final

- [Critic, hydrant round 4 (final), set 463c65](05-critics/round4-final/set-463c65.md)
- [Critic, hydrant round 4 (final), set 36cdf1](05-critics/round4-final/set-36cdf1.md)
- [Critic, hydrant round 4 (final), set 97dfc8](05-critics/round4-final/set-97dfc8.md)
