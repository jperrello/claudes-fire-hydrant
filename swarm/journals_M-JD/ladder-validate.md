# ladder-validate (M-JD)

- STARTED 2026-12-18. Cause: hydrant round_2 (ladder v2) VOID on "ladder order 4/6" with a reliable judge (PC 1.00,
  PF 0.01, RS 0.97). The ladder itself is not perceptually monotone (L0 > L1, L8 > L10, ties L2~L3, L6~L7, L9~L10;
  free-BT tau 0.38). Rule implemented: keep only ladder steps the judge can tell apart (paper_blendergym.md req. 8,
  paper_textured-mesh-qa.md req. 5).
- LIVE: `python -m assetgen.judge.pairwise.ladder make <base> [--crops 6] [--rep 12] [--instructions DIR]`.
  Rung-vs-rung pairs only: every k/k+1 and k/k+2 on whole + one crop per view (never far), both orders, 12 groups
  judged twice. Same composer and CRITIC.md Part 2 prompt (hash fb53dc84417e unchanged). Key:
  `ladder/<base>/lv_<n>/key.json` (records the ladder bench_hash). Sets and verdicts go in the neutral folder
  `assetgen/out/judge/blind/<tok>/` (the path names neither the ladder nor the base).
- LIVE: `python -m assetgen.judge.pairwise.ladder score <base> [--run N] [--ci-rule overlap|step] [--margin 1.0]`.
  Steps: both-order rule; reliability (PF, RS and error rate at the asset-round thresholds; failing any = VOID);
  free BT over the rungs, centred, with a 1000-resample bootstrap; pool-adjacent-violators; then greedy merging of
  adjacent levels whose 95% CIs overlap. Each of the K levels keeps its rungs, a representative rung and a position
  from 0 to 10. A per-framing BT records which level pairs each framing separates, plus notes. K < 5 = REJECTED, with
  the reason. Writes `ladder/<base>/valid.json` (live copy), `lv_<n>/valid.json` and `lv_<n>/validation.md`. Exit
  codes: 0 valid, 1 rejected/void, 2 input error.
- make.py: if valid.json exists, opponents are each level's representative rung. The 6 ladder-order controls are
  level pairs at least 2 apart, each on a framing that separated them. Far = the 4 widest level pairs; rep = 12
  pairs, adjacent or 2 apart. key.json gets a `valid` snapshot. make refuses a stale (other bench hash), rejected
  or void valid.json; `--raw-ladder` restores the old 11-rung plan.
- score.py: each representative rung is pinned at its level's position, so S is on the valid ladder's 0-10 scale.
  If ours beats the top level (both orders agree) in every framing, S = 10 and at_top is set; report.md then says
  "At or above the ladder top (ref <base>)". Merging rounds made on different valid ladders is refused. Thresholds
  and the both-order rule are unchanged.
- bt.py: added `pav_blocks` and `centered_strengths`, and clipped the sigmoid (overflow warning). report.py adds the
  valid-levels table and the at-top line. CRITIC.md: new Part 1 step 1b; Part 2 untouched.
- Selftest `python -m assetgen.judge.pairwise.selftest`: 44/44 (old 25 plus 19 new). It uses a synthetic ladder
  with inverted ends, a flat middle and a 'whole' framing blind above L3. Result: K = 5, L0+L1 | L2 | L3 | L4-6 | L7-10.
  'whole' is flagged and kept out of upper controls; the asset round is valid with S 8.9 vs truth 8.4; ours above the
  top gives S = 10 "at or above"; a 3-level ladder is REJECTED and make refuses it. `harness/run.py --selftest --only
  judge` 8/8.
- Note: the default overlap rule is conservative (overlap of two 95% CIs is about a 0.5% test). If the hydrant
  ladder comes out below 5 levels only because of CI width, `--ci-rule step` (step CI excludes 0) is the standard
  alternative. Run it into a new lv run; never edit verdicts.
- Hydrant ladder validation run 0 (base fire_hydrant, bench 603724a2, seed 2954790679): 290 pair images in 5 sets of
  58. Framings: whole, crop:top34_0, crop:left_0, crop:low34_6, crop:back_9, crop:right_9, crop:front_2.
  Key `assetgen/out/judge/ladder/fire_hydrant/lv_0/key.json`. One fresh critic per set; instructions in
  `C:\Users\jperr\AppData\Local\Temp\claude\critics_lv\c_<set>\instructions.txt`:
  - c_8a288d -> blind/0504483e/set_8a288d (58) -> blind/0504483e/verdict_8a288d.json
  - c_ff7892 -> blind/0504483e/set_ff7892 (58) -> blind/0504483e/verdict_ff7892.json
  - c_e768c6 -> blind/0504483e/set_e768c6 (58) -> blind/0504483e/verdict_e768c6.json
  - c_9f3789 -> blind/0504483e/set_9f3789 (58) -> blind/0504483e/verdict_9f3789.json
  - c_4ef20d -> blind/0504483e/set_4ef20d (58) -> blind/0504483e/verdict_4ef20d.json
  (paths are under assetgen/out/judge/). STOPPED here, as briefed. Next, for the orchestrator: run the 5 critics, then
  `python -m assetgen.judge.pairwise.ladder score fire_hydrant`, then a NEW hydrant round with
  `pairwise.make hydrant --round 3` (round_2 is judged and stays as is; render round 3 first).
