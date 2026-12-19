# bench

- 2026-12-17 STARTED: lane bench (C21): references, render bench, critic protocol, score, gate.
- 2026-12-17 References (all Poly Haven, CC0 verified on each page + polyhaven.com/license): hydrant: fire_hydrant (worn
  `_aged` variant); ammo_crate_stack: wooden_military_crate, old_military_crate (closed `_a`), ammo_box;
  containment_tank (no CC0 sci-fi tank exists): chemistry_set (beaker + clamp stand only), Lantern_01, propane_tank.
  READMEs in assetgen/reference/<asset>/README.md; raw files git-ignored (`assetgen/reference/*/raw/`).
- **LIVE: bench** (C21)
  - Builder, render round n: `python assetgen/bench/render.py <hydrant|ammo_crate_stack|containment_tank>`
    (next free round; `--round N` to redo one; `--glb path` to try a scratch GLB; `--keep-raw` keeps un-blinded
    renders in round_<n>/_raw/ for yourself, never for the critic). ~10-20 s per asset.
  - Orchestrator: protocol + verbatim critic prompt in `assetgen/bench/CRITIC.md`. Blind images:
    `assetgen/out/bench/<asset>/round_<n>/blind/set_<tok>/` (<pair>_A.png / _B.png + pairs.json). ONE fresh critic
    per set (a set = ours vs one reference; ours repeats across sets, so sets must not share a critic). Critic writes
    `round_<n>/verdict_<tok>.json`; then `python assetgen/bench/score.py <asset> --round <n>` -> verdict.json,
    C21 score, history.json, our defects for the builder. Hidden: round_<n>/key.json, meta.json, _raw/.
  - Gate: `python harness/run.py --only bench` (gate 13, DEFAULT False, WARN until 10/10 on the current GLB).
  - Round 0 rendered for all 3 pilot assets (not critiqued by bench).
- To lane wear: bench imports `assetgen/render/render_views.py` as a module (no fork) and calls `import_glb`,
  `prepare_materials`, `gather_points`, `emission_glow`, `mannequin`. Please keep those names / signatures. That file
  has no `if __name__ == "__main__":` guard (its last line runs main()); bench strips that line when loading, so
  adding the guard is welcome but not required.
