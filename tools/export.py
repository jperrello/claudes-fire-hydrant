"""Build this repository from the game2 working tree and the Claude Code session that made the hydrant.

    python tools/export.py            (run from the repo root; reads ../game2 and the session transcripts)

What it does, all copies (game2 is never modified):
  1. code/      verbatim copies (unmodified) of the hydrant builder file, its spec rows and part spec, and the
                material-library, bench and judge code it ran through
  2. results/   the judge reports and renders of every hydrant round, the ladder and its validation
  3. papers/    our notes on the papers, verbatim (the PDFs themselves are not redistributed; see PAPERS.md)
  4. transcripts/  every agent conversation that went into the hydrant, as Markdown: prompts, replies and tool
                calls. Model reasoning, embedded images and system blocks are dropped; tool output is shortened;
                local paths and the account e-mail are scrubbed.
"""
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GAME = ROOT.parent / "game2"
HOME = Path.home()
PROJ = HOME / ".claude" / "projects" / "C--Users-jperr-Documents-game2"
SESSION = "973f622f-d712-401c-8841-0f64e7abd347"
SUB = PROJ / SESSION / "subagents"

TOOL_OUT_MAX = 1500      # chars of each tool result kept
TOOL_IN_MAX = 1200       # chars of each tool call input kept

# ------------------------------------------------------------------ transcript selection
# (agent id, folder, file name, title). Everything here worked on the hydrant or on the judge that scored it.
AGENTS = [
    ("a921e9f620e267852", "01-research", "3dcodeverse-references", "3DCodeVerse references on judging"),
    ("a682670a53a52460b", "01-research", "survey-and-3d-eval-benchmarks", "Survey references + 3D evaluation benchmarks"),
    ("ab860cb5b8df87636", "01-research", "objective-texture-metrics", "Objective texture / material metrics"),
    ("a51e97f638ee93d66", "02-papers", "3d-defectbench", "Paper: 3D-DefectBench"),
    ("a17c4060cdeb516c0", "02-papers", "3dgen-bench", "Paper: 3DGen-Bench"),
    ("aad8d506b16fbe6cf", "02-papers", "3dcodebench", "Paper: 3DCodeBench"),
    ("a827031cbe60e1dea", "02-papers", "blendergym", "Paper: BlenderGym"),
    ("ad8af61f09cf05200", "02-papers", "gpteval3d", "Paper: GPTEval3D"),
    ("a85cf94b42376a449", "02-papers", "dists", "Paper: DISTS (image quality assessment)"),
    ("ab2fd9bf83b2bd1b6", "02-papers", "judging-the-judges", "Paper: Judging the Judges"),
    ("a871bc4e82292cb31", "02-papers", "mllm-as-a-judge", "Paper: MLLM-as-a-Judge"),
    ("adbcfe34685a2485f", "02-papers", "matsynth", "Paper: MatSynth"),
    ("aaf646e9691ce6f6b", "02-papers", "textured-mesh-qa", "Paper: Textured Mesh Quality Assessment"),
    ("a699c78cfaf765046", "02-papers", "vlmaterial", "Paper: VLMaterial"),
    ("a60851cd1d89dbd03", "02-papers", "vistexres", "Paper: VisTexRes"),
    ("a550ca871e145f24d", "02-papers", "pbr-guide", "PBR Guide + validation ranges"),
    ("a5f3afb8b187b15e4", "03-code-maps", "bench-review-harness", "Code map: bench, review, harness"),
    ("ab254299572ed3205", "03-code-maps", "matlib-and-wear", "Code map: material library and wear masks"),
    ("a7b955405afeafdeb", "03-code-maps", "assets-builds-gates", "Code map: assets, builds, gates"),
    ("aefb610e8fabb8e79", "04-lanes", "01-metrics-J1", "Lane metrics (J1 measurements)"),
    ("a4e2f75476aaaea71", "04-lanes", "02-refs", "Lane refs (CC0 reference materials)"),
    ("a46a1fa7a744ce143", "04-lanes", "03-bench", "Lane bench (renderer, ladders)"),
    ("a513b8632723acad2", "04-lanes", "04-pairwise-J3", "Lane pairwise (J3 judge)"),
    ("a150725e35744cd13", "04-lanes", "05-calib-J4", "Lane calib (J4 human calibration page)"),
    ("a3d49d5c27744ba11", "04-lanes", "06-library", "Lane library (fix the material library to J1)"),
    ("a8bae2ebdac63560a", "04-lanes", "07-j1-closeout", "Lane j1-closeout (last library surfaces)"),
    ("accbf33f79a4fb913", "04-lanes", "08-ladder-validate", "Lane ladder-validate (J2 validation round)"),
    ("a8178f518d5569c3a", "04-lanes", "09-hydrant-final", "Lane hydrant-final (hydrant fixes)"),
    ("af796e6b27577cdf7", "05-critics/round1", "set-bae253", "Critic, hydrant round 1, set bae253"),
    ("a711f16ed938b4c13", "05-critics/round1", "set-413147", "Critic, hydrant round 1, set 413147"),
    ("ae396e5c75f2f8737", "05-critics/round1", "set-eb08e1", "Critic, hydrant round 1, set eb08e1"),
    ("a2a00765145d36076", "05-critics/round1", "set-9e7bbe", "Critic, hydrant round 1, set 9e7bbe"),
    ("a3f3e67da32da75a2", "05-critics/round2", "set-abaadd", "Critic, hydrant round 2, set abaadd"),
    ("a38b82be9a2b5774e", "05-critics/round2", "set-bf2da6", "Critic, hydrant round 2, set bf2da6"),
    ("a671aa9783b815ef5", "05-critics/round2", "set-333a3b", "Critic, hydrant round 2, set 333a3b"),
    ("a3b850b62d13354e2", "05-critics/round2", "set-347315", "Critic, hydrant round 2, set 347315"),
    ("aea78033bb98d2428", "05-critics/ladder-validation", "set-8a288d", "Critic, ladder validation, set 8a288d"),
    ("a5ef25b98be45599c", "05-critics/ladder-validation", "set-ff7892", "Critic, ladder validation, set ff7892"),
    ("ad072595ccf7ad1d6", "05-critics/ladder-validation", "set-e768c6", "Critic, ladder validation, set e768c6"),
    ("a7b8fc55a9e48366c", "05-critics/ladder-validation", "set-9f3789", "Critic, ladder validation, set 9f3789"),
    ("a1fe7afae11957f31", "05-critics/ladder-validation", "set-4ef20d", "Critic, ladder validation, set 4ef20d"),
    ("ade1f80d951012e3a", "05-critics/round4-final", "set-463c65", "Critic, hydrant round 4 (final), set 463c65"),
    ("a561e64b0f8ce4023", "05-critics/round4-final", "set-36cdf1", "Critic, hydrant round 4 (final), set 36cdf1"),
    ("a308b3618287d842c", "05-critics/round4-final", "set-97dfc8", "Critic, hydrant round 4 (final), set 97dfc8"),
]

SCRUB = [
    (re.compile(r"[\w.+-]+@gmail\.com", re.I), "<user e-mail>"),
    (re.compile(r"jperrello", re.I), "<user>"),
    (re.compile(r"C:[\\/]+Users[\\/]+jperr[\\/]+Documents[\\/]+game2", re.I), "game2"),
    (re.compile(r"/c/Users/jperr/Documents/game2", re.I), "game2"),
    (re.compile(r"C:[\\/]+Users[\\/]+jperr", re.I), "~"),
    (re.compile(r"/c/Users/jperr", re.I), "~"),
    (re.compile(r"C--Users-jperr-Documents-game2"), "<project>"),
]
SYS = re.compile(r"<system-reminder>.*?</system-reminder>", re.S)
TASK = re.compile(r"<task-notification>.*?<summary>(.*?)</summary>.*?(?:<result>(.*?)</result>)?.*?</task-notification>", re.S)


def scrub(s: str) -> str:
    for rx, rep in SCRUB:
        s = rx.sub(rep, s)
    return s


def clip(s: str, n: int) -> str:
    s = s.strip()
    return s if len(s) <= n else s[:n] + f"\n... [{len(s) - n} more characters cut]"


def user_text(s: str) -> str:
    """User turns: keep the words; reduce system reminders to the agent-completion notices they carry."""
    notes = [f"**[agent finished: {m.group(1).strip()}]**\n\n{(m.group(2) or '').strip()}" for m in TASK.finditer(s)]
    s = SYS.sub("", s)
    s = re.sub(r"<local-command-caveat>.*?</local-command-caveat>", "", s, flags=re.S)
    s = re.sub(r"<command-name>.*?</command-message>|<command-args>.*?</command-args>|<local-command-stdout>.*?</local-command-stdout>",
               "", s, flags=re.S)
    return "\n\n".join([x for x in [s.strip(), *notes] if x])


def block_text(content) -> str:
    if isinstance(content, str):
        return content
    out = []
    for b in content or []:
        if b.get("type") == "text":
            out.append(b.get("text", ""))
        elif b.get("type") == "image":
            out.append("[image]")
    return "\n".join(out)


def convert(jsonl: Path, title: str) -> str:
    L = [f"# {title}", ""]
    last_tool = {}
    for line in jsonl.open(encoding="utf-8"):
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            continue
        if d.get("type") not in ("user", "assistant"):
            continue
        msg = d.get("message") or {}
        content = msg.get("content")
        role = d["type"]
        if role == "user":
            if isinstance(content, str):
                t = user_text(content)
                if t:
                    L += ["## User / orchestrator", "", t, ""]
                continue
            for b in content or []:
                if b.get("type") == "text":
                    t = user_text(b.get("text", ""))
                    if t:
                        L += ["## User / orchestrator", "", t, ""]
                elif b.get("type") == "tool_result":
                    res = block_text(b.get("content"))
                    name = last_tool.get(b.get("tool_use_id"), "tool")
                    if "[image]" in res and name.startswith("Read"):
                        res = res.replace("[image]", "[image viewed by the agent; not embedded]")
                    L += [f"<details><summary>result: {name}</summary>", "", "```", clip(res, TOOL_OUT_MAX), "```",
                          "", "</details>", ""]
        else:
            for b in content or []:
                if b.get("type") == "text" and b.get("text", "").strip():
                    L += ["## Agent", "", b["text"].strip(), ""]
                elif b.get("type") == "tool_use":
                    inp = b.get("input") or {}
                    label = b.get("name", "tool")
                    if "file_path" in inp:
                        label += f" `{inp['file_path']}`"
                    elif "command" in inp:
                        label += ""
                    last_tool[b.get("id")] = label
                    body = inp.get("command") or inp.get("prompt") or json.dumps(inp, ensure_ascii=False, indent=1)
                    L += [f"**tool call:** {label}", "", "```", clip(str(body), TOOL_IN_MAX), "```", ""]
    return scrub("\n".join(L))


def transcripts():
    out = ROOT / "transcripts"
    if out.exists():
        shutil.rmtree(out)
    index = ["# Transcripts", "",
             "Every agent conversation that built the hydrant and the judge that scored it, in the order they ran.",
             "Converted from Claude Code session logs by `tools/export.py`: prompts, replies and tool calls are kept;",
             "model reasoning, embedded images and system blocks are dropped, tool output is cut to "
             f"{TOOL_OUT_MAX} characters, local paths are rewritten to `game2/` or `~`.", "",
             "- [00 orchestrator](00-orchestrator.md): the main session. The user's requests, the swarm plan, every",
             "  decision, and the agents' final reports as they came in.", ""]
    main = PROJ / f"{SESSION}.jsonl"
    (out).mkdir(parents=True)
    (out / "00-orchestrator.md").write_text(convert(main, "Orchestrator session (main conversation)"), encoding="utf-8")
    group = None
    for aid, folder, name, title in AGENTS:
        src = SUB / f"agent-{aid}.jsonl"
        if not src.exists():
            print("missing", aid, file=sys.stderr)
            continue
        dst = out / folder / f"{name}.md"
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(convert(src, title), encoding="utf-8")
        if folder != group:
            index += ["", f"## {folder}", ""]
            group = folder
        index.append(f"- [{title}]({folder}/{name}.md)")
    (out / "README.md").write_text("\n".join(index) + "\n", encoding="utf-8")


# ------------------------------------------------------------------ code, results, papers
def cp(src: Path, dst: Path):
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.is_dir():
        shutil.copytree(src, dst, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns("__pycache__", "_cache", "*.pyc", "legacy_c21"))
    else:
        shutil.copy2(src, dst)


def code():
    c = ROOT / "code"
    if c.exists():
        shutil.rmtree(c)
    # verbatim copies: the hydrant builder lives in street.py (section "hydrant"), its spec row in specs_props.py
    for rel in ["assetgen/src/props/street.py", "assetgen/src/props/specs_props.py", "assetgen/src/props/lib.py",
                "assetgen/src/props/build.py", "assetgen/src/props/wear_policy.py"]:
        cp(GAME / rel, c / "hydrant" / Path(rel).name)
    cp(GAME / "assetgen/specs/parts/hydrant.yaml", c / "hydrant/hydrant.yaml")
    for rel in ["assetgen/matlib/bl.py", "assetgen/matlib/registry.py", "assetgen/matlib/texgen.py",
                "assetgen/matlib/cc0.py", "assetgen/matlib/build.py", "assetgen/matlib/conform.py",
                "assetgen/matlib/j1.py"]:
        cp(GAME / rel, c / "matlib" / Path(rel).name)
    for p in sorted((GAME / "godot/core/matlib").glob("*.gdshader*")):
        if not p.name.endswith(".uid"):
            cp(p, c / "shaders" / p.name)
    cp(GAME / "assetgen/render", c / "render")
    cp(GAME / "assetgen/bench", c / "bench")
    judge = GAME / "assetgen/judge"
    for p in judge.iterdir():
        if p.name in ("refs", "__pycache__"):
            continue
        cp(p, c / "judge" / p.name)
    cp(judge / "refs/categories.json", c / "judge/refs/categories.json")
    for p in (judge / "refs").glob("*.json"):
        cp(p, c / "judge/refs" / p.name)


def results():
    r = ROOT / "results"
    for d in (r, ROOT / "asset"):
        if d.exists():
            shutil.rmtree(d)
    out = GAME / "assetgen/out/judge"
    for n in (1, 2, 3, 4):
        rd = out / f"hydrant/round_{n}"
        for f in ("whole.png", "far.png", "report.md", "bench.json"):
            if (rd / f).exists():
                cp(rd / f, r / f"hydrant_round_{n}" / f)
        crops = sorted(p for p in (rd / "crops").glob("*.png") if not p.stem.endswith(("_n", "_mask")))[:0]
        for p in crops:
            cp(p, r / f"hydrant_round_{n}/crops" / p.name)
    for f in ("measure.md", "measure.json"):
        cp(out / "hydrant" / f, r / "hydrant_round_4" / f)
    rd = out / "hydrant/round_4/crops"
    for stem in ("front_1", "left_1", "right_4", "low34_7", "top34_2", "back_2"):
        for suf in ("", "_n"):
            p = rd / f"{stem}{suf}.png"
            if p.exists():
                cp(p, r / "hydrant_round_4/crops" / p.name)
    lad = out / "ladder/fire_hydrant"
    for f in ("ladder.json", "valid.json", "lv_0/validation.md"):
        if (lad / f).exists():
            cp(lad / f, r / "ladder_fire_hydrant" / f.replace("lv_0/", ""))
    for k in range(11):
        cp(lad / f"L{k}/whole.png", r / "ladder_fire_hydrant/rungs" / f"L{k}_whole.png")
        crop = lad / f"L{k}/crops/front_2.png"
        if crop.exists():
            cp(crop, r / "ladder_fire_hydrant/rungs" / f"L{k}_front_2.png")
    cp(out / "fire_hydrant/round_3/whole.png", r / "reference_polyhaven_fire_hydrant/whole.png")
    for f in ("hydrant.glb", "hydrant_masks.png", "hydrant_masks.json"):  # the generated asset itself
        cp(GAME / "godot/assets/gen/props" / f, ROOT / "asset" / f)
    for f in (GAME / "site/lab/img").glob("*hydrant*.jpg"):  # earlier stages (C20 / C21 hero pass), archived
        if f.name.startswith(("bench_", "views_compare_")):
            cp(f, r / "history" / f.name)
    pair_dir = out / "hydrant/round_4/pairs"
    ex = sorted(pair_dir.glob("set_*/*.png"))
    if ex:
        cp(ex[0], r / "example_pair_image.png")


def papers():
    p = ROOT / "papers"
    if p.exists():
        shutil.rmtree(p)
    for slug in ["3d-defectbench", "3dgen-bench", "3dcodebench", "blendergym", "gpteval3d", "dists",
                 "judging-the-judges", "mllm-as-a-judge", "matsynth", "textured-mesh-qa", "vlmaterial", "vistexres",
                 "pbr-guide", "3dcodeverse", "3d-generative-ai-overview", "modeling-3d-shapes-rl"]:
        cp(GAME / "site/docs" / f"{slug}.md", p / "notes" / f"{slug}.md")
        ext = GAME / "swarm/reference/m-judge" / f"paper_{slug}.md"
        if ext.exists():
            cp(ext, p / "extractions" / f"{slug}.md")


def swarm_docs():
    """Verbatim: the blackboards (plan, contracts, every orchestrator decision) and the lane journals."""
    d = ROOT / "swarm"
    if d.exists():
        shutil.rmtree(d)
    cp(GAME / "swarm/blackboard.md", d / "blackboard_M-JD_judge.md")
    cp(GAME / "swarm/archive/blackboard_M-HP.md", d / "blackboard_M-HP_hero_pass.md")
    for n in ("hydrant", "wear", "bench"):
        cp(GAME / f"swarm/archive/journal_M-HP/{n}.md", d / "journals_M-HP" / f"{n}.md")
    for n in ("metrics", "refs", "bench", "pairwise", "calib", "library", "j1-closeout", "ladder-validate",
              "hydrant-final"):
        cp(GAME / f"swarm/journal/{n}.md", d / "journals_M-JD" / f"{n}.md")
    for f in (GAME / "swarm/reference/m-judge").glob("code_*.md"):
        cp(f, d / "code_maps" / f.name)


if __name__ == "__main__":
    code()
    results()
    papers()
    swarm_docs()
    transcripts()
    print("done")
