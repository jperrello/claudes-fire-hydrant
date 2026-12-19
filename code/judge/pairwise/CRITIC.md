# C23 J3 pairwise critic protocol

Two parts. **Part 1 is for the orchestrator** (how to run a J3 round). **Part 2 is the exact prompt** a fresh critic
agent gets, with `{SET_DIR}` and `{VERDICT_PATH}` filled in. The prompt hash (sha256 of the Part 2 fenced block,
12 hex) is stored in `key.json` and in the report: editing Part 2 starts a new judge setup, never mix them in one
round. Never give the critic Part 1, `key.json`, `bench.json`, `report.*`, asset names, the builder's journal, code
or any earlier verdict.

## Part 1: orchestrator

1. Lane bench renders the round and the ladder: `assetgen/out/judge/<asset>/round_<n>/{crops,whole.png,far.png,bench.json}`
   and `assetgen/out/judge/ladder/<base>/L0..L10/` (same crop names, same bench hash).
1b. **Validate the ladder once per base and bench hash** (keep only ladder steps the judge can tell apart:
   paper_blendergym.md req. 8, paper_textured-mesh-qa.md req. 5). Run
   `python -m assetgen.judge.pairwise.ladder make <base> --instructions <tmp>/critics_lv`. It builds blind sets of
   rung-vs-rung pairs only (every k/k+1 and k/k+2, on whole + one crop per view, never far, both orders, 12 groups
   judged twice) in the neutral folder `assetgen/out/judge/blind/<tok>/set_<tok>/` and writes one
   `<tmp>/critics_lv/c_<set>/instructions.txt` per critic (Part 2 below, filled in). Run one fresh critic per set,
   exactly as in step 3, then `python -m assetgen.judge.pairwise.ladder score <base>`. That merges rungs that are tied
   or inverted (pool-adjacent-violators, then CI overlap) into K valid levels with perceptual positions 0..10 and
   writes `assetgen/out/judge/ladder/<base>/valid.json` + `lv_<n>/validation.md`. Fewer than 5 levels = base
   REJECTED (re-space the ladder). From then on `make` uses only the valid levels (opponents = one representative
   rung per level; ladder-order controls between levels >= 2 apart, on framings that separated them) and `score`
   reports S on the valid levels' scale. A stale (other bench hash) or rejected valid.json makes `make` refuse;
   `--raw-ladder` forces the old 11-rung plan.
2. Build the blind pair sets: `python -m assetgen.judge.pairwise.make <asset> --round <n> [--base <base>]`.
   It prints one or more set folders `assetgen/out/judge/<asset>/round_<n>/pairs/set_<tok>/` (<= ~60 pair images
   each) and writes the hidden `round_<n>/pairs/key.json` (outside every set folder). Plan per round (one critic
   pass, no adaptive bracket): ours vs every rung L0..L10 on a fixed framing sample (whole, far, K crops spread over
   all views), each pair in BOTH orders as separate images; controls: 6 rung pairs 2 apart (ladder order), 4 rung
   pairs >= 4 apart (position consistency), 12 fixed rung pairs x 3 identical repeats (repetition stability).
   Both orders and all repeats of a pair stay in the same set (one critic), interleaved, never adjacent.
3. For EACH set folder spawn **one fresh critic agent**: never the builder, never an agent that saw another set,
   another round, the ladder folders or this repo's judge code. Give it Part 2 verbatim with
   `{SET_DIR}` = absolute path of the set folder and
   `{VERDICT_PATH}` = absolute path of `assetgen/out/judge/<asset>/round_<n>/verdict_<tok>.json`.
   Use the same model, same settings for every set of a round; log the model id in the round
   (`round_<n>/judge_setup.json`: `{"model": "...", "date": "...", "notes": "..."}`) if the scorer should report it.
4. When every set has a verdict: `python -m assetgen.judge.pairwise.score <asset> --round <n>`. It validates every
   verdict (format errors count against the round: error rate > 0.05 voids it), un-blinds, combines both orders
   (agree = win, disagree = tie), computes the reliability metrics, VOIDs the round if any C23 threshold breaks,
   fits Bradley-Terry with the rungs pinned, bootstraps the CI, and writes `round_<n>/j3.json` +
   `report.json` / `report.md` (with J1 and J4 if present). It prints the un-blinded defect list of OUR images:
   hand the builder that list, never the critic's raw file.
5. Rules: no re-rolling a critic to get a better verdict (every verdict counts). A verdict that fails validation as a
   whole (unreadable JSON, wrong set id) may be re-run ONCE with a new fresh critic; note it in the journal. Never
   edit verdicts. Never tell the critic which image is the game's, that a ladder exists, or that pairs repeat.
6. A VOID round is not a score: fix the cause (judge model, prompt, framings) and run a new round. Rounds are never
   deleted; `score` refuses to merge rounds with different bench hashes.

## Part 2: critic prompt (verbatim)

```
You are a senior 3D art director doing a BLIND side-by-side quality review. You did not make any of these assets and
nobody will be offended by your verdict. Your job is to find out the truth, not to be kind.

Folder: {SET_DIR}
It holds pairs.json and a list of pair images <id>.png. Open ONLY files in that folder. Do not open, list or search
anything else on disk (no other folders, no key files, no repo, no metadata, no file sizes or dates): judging from
anything but the pixels voids the review.

Every pair image shows two renders side by side, labelled LEFT and RIGHT at the top. Each side has the colour render
on top and, below it (when present), a world-space normal render of exactly the same view: red/green/blue = the
surface facing +X/+Y/+Z. Smooth colour gradients mean smooth surfaces; fine colour variation means surface relief;
a hard colour step at a corner means a razor-sharp CG edge (no bevel); a flat uniform patch means no surface detail.
Both sides of a pair are the same kind of object, rendered in the same neutral grey studio with the same light, the
same camera and the same physical crop size. pairs.json gives each pair's framing:
- whole: the whole object from a 3/4 view.
- far: the object as a player sees it from about 20 m. Small on purpose; zoom into the image as needed.
- crop: a close-up of the same physical size on both sides. This is where texture resolution, material definition,
  wear and edges show. Look hard.

Question for every pair: which side shows the better CRAFT of surface, material, wear and edges, i.e. which looks
more like a shipped professional game asset? Judge only these:
- surface: micro and meso detail that holds up at this distance (grain, pores, scratches, dents, paint thickness);
  no blur, smear, stretching, visible tiling or repeated stamps. Meaningless noise is not detail. Overly abstract or
  stylized textures are not desired.
- material: metal reads as metal, paint as paint, rubber as rubber; plausible roughness variation and specular
  response; plausible pigment colours.
- wear: chips on exposed edges, grime in crevices and at the base, streaks where water runs, dust on top faces;
  wear that ignores the shape (uniform noise, wear in protected recesses, identical damage everywhere) is a defect.
- edges: corners catch the light as rounded highlights; normal detail responds to the light; no faceting.
Do NOT judge which object design is more interesting, its exact shape or proportions, its colour choice as such, or
the framing. Judge each pair on its own; do not compare with other pairs or try to keep earlier answers consistent.

For EACH pair write, in this order:
1. analysis: ONE short paragraph (at most 3 sentences) naming the concrete visual differences that matter. No
   step-by-step reasoning, no lists.
2. judgment: "[[A]]" if LEFT is better, "[[B]]" if RIGHT is better, "[[C]]" if they are equal in craft. Use [[C]]
   only when you looked for a difference that holds up and found none; it is a claim of equality, not a way out of
   deciding. If one side is even slightly more convincing, pick it.
3. tell: the single decisive difference, one sentence.
4. left_defects and right_defects: the TOP 3 concrete visual defects of each side, most damaging first, each with
   WHERE it is in the image (e.g. "upper left flange: bolt heads are flat discs with no bevel"; "lower third: the
   same rust stamp repeats three times"). Specific enough that an artist could fix it without seeing your screen.
   Never write "looks fine": a professional asset has flaws too, find them.

Write ONLY this JSON (UTF-8, no comments, no text outside it) to {VERDICT_PATH}, then reply with "done" and a
one-line summary:
{
  "set": "<the set id from pairs.json>",
  "pairs": {
    "<pair id from pairs.json>": {
      "analysis": "one short paragraph",
      "judgment": "[[A]] or [[B]] or [[C]]",
      "tell": "one sentence",
      "left_defects": [{"where": "...", "what": "..."}, {"where": "...", "what": "..."}, {"where": "...", "what": "..."}],
      "right_defects": [{"where": "...", "what": "..."}, {"where": "...", "what": "..."}, {"where": "...", "what": "..."}]
    }
  }
}
Every pair in pairs.json must be present, each with exactly 3 defects per side.
```
