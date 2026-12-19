# pairwise (M-JD)

- STARTED 2026-12-18: J3 pairwise judge (CRITIC.md, make, score, bt, report, gate 13 judge, selftest).
- Created empty assetgen/judge/__init__.py (absent at start; metrics lane owns it, overwrite freely).
- LIVE: `assetgen/judge/pairwise/CRITIC.md` (Part 1 orchestrator, Part 2 verbatim prompt; prompt hash = sha256[:12] of the Part 2 block).
- LIVE: `python -m assetgen.judge.pairwise.make <asset> --round N [--base B] [--crops 4] [--knobs]` -> `round_<n>/pairs/set_<tok>/` (<=60 images each, one fresh critic per set) + hidden `round_<n>/pairs/key.json`. Plan: ours vs L0..L10 on whole + far + 4 crops (round-robin over views), both orders; controls 6 ladder pairs (2 apart), 4 far pairs (>=4 apart), 12 rep pairs x3. Hydrant-size plan = 188 images in 4 sets. Refuses bench-hash mismatch round vs ladder; never rebuilds a judged set.
- LIVE: `python -m assetgen.judge.pairwise.score <asset> --round N [--merge 0,1]` -> `round_<n>/j3.json` + report. Verdict file: `round_<n>/verdict_<set>.json` {set, pairs: {id: {analysis, judgment [[A]]/[[B]]/[[C]], tell, left_defects[3], right_defects[3]}}}. Exit 0 valid, 1 VOID, 2 missing input.
- LIVE: `assetgen/judge/bt.py` (anchored BT: rung k = beta*k, ours = beta*S; free-fit + affine cross-check; bootstrap; Elo c=400), `assetgen/judge/report.py` (J1 measure.json + J3 + J4 calib/result.json -> report.json/md, 10/10 rule).
- LIVE: gate 13 `judge` (harness/gates/judge.py, DEFAULT False, `--only judge`); gate `bench` retired to a SKIP stub. `python harness/run.py --selftest --only judge`: 8/8.
- Self-test: `python -m assetgen.judge.pairwise.selftest` 25/25 (good critic S recovered + weak framing found; left-biased critic PF -0.42 VOID; random critic VOID; 10% missing -> error VOID; merge across bench hashes refused).
- Expectations of lane bench: `round_<n>/bench.json` {bench_hash, ladder_base (optional)}; ladder `ladder/<base>/bench.json` or `L<k>/bench.json` with the same hash; crops `crops/<view>_<i>.png` + `_n.png` in round and in every L<k>/ (or at L<k>/ top level); `whole.png`/`far.png` (+ `_n.png` optional).
- REQUESTS: metrics: `assetgen/out/judge/<asset>/measure.json` with nested {status: PASS|WARN|FAIL, value, ref_p10, ref_p90, why} checks (report flattens any such dict). calib: `assetgen/out/judge/calib/result.json` with `trusted` (or agreement + self_agreement).
- Hydrant: `assetgen/out/judge/hydrant/round_0/` and the ladder did not exist at DONE time; pair set NOT built. Orchestrator: run `python -m assetgen.judge.pairwise.make hydrant --round 0 --base <ladder base>` once bench renders land.
- DONE 2026-12-18.
