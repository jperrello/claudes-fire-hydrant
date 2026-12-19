"""Shared bits of the J3 pairwise judge (contract C23): paths, hashes, pair-image composer, reliability metrics."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "assetgen" / "out" / "judge"
CRITIC = Path(__file__).resolve().parent / "CRITIC.md"
N_RUNGS = 11
JUDGMENTS = {"[[A]]": "A", "[[B]]": "B", "[[C]]": "C"}

# C23 J3 reliability thresholds (round VOID if broken)
TH_PC_FAR = 0.8      # position consistency on rung pairs >= 4 apart (paper_judging-the-judges.md req. 4)
TH_PF = 0.2          # |preference fairness| (paper_judging-the-judges.md req. 5)
TH_RS = 0.85         # repetition stability on 12 fixed control pairs x 3 (paper_judging-the-judges.md req. 2)
TH_LADDER = 5        # of 6 control pairs 2 rungs apart ordered correctly (paper_3d-defectbench.md req. 5)
TH_ERR = 0.05        # error rate (invalid / missing answers) (paper_judging-the-judges.md req. 3, our choice)


def rung(k: int) -> str:
    return f"L{k}"


def rung_index(item: str) -> int | None:
    m = re.fullmatch(r"L(\d+)", item)
    return int(m.group(1)) if m else None


def sha(data: bytes, n: int = 12) -> str:
    return hashlib.sha256(data).hexdigest()[:n]


def critic_prompt(path: Path = CRITIC) -> str:
    """The verbatim critic prompt = the first fenced block after '## Part 2'."""
    txt = path.read_text(encoding="utf-8")
    part2 = txt.split("## Part 2", 1)[1]
    m = re.search(r"```[a-z]*\n(.*?)\n```", part2, re.S)
    if not m:
        raise ValueError(f"{path}: no fenced prompt in Part 2")
    return m.group(1)


def prompt_hash(path: Path = CRITIC) -> str:
    return sha(critic_prompt(path).encode("utf-8"))


def read_json(p: Path, default=None):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def write_json(p: Path, obj) -> None:
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=1, ensure_ascii=False), encoding="utf-8")


def bench_hash_of(folder: Path) -> str | None:
    """bench.json {bench_hash} in folder or its parents up to OUT (ladder rungs may store it at ladder/<base>/)."""
    folder = Path(folder)
    for d in [folder, *folder.parents]:
        for fn in ("bench.json", "ladder.json"):  # bench writes rounds' hash to bench.json, ladders' to ladder.json
            b = read_json(d / fn)
            if isinstance(b, dict) and b.get("bench_hash"):
                return str(b["bench_hash"])
        if d.name == "judge" or d == d.parent:
            break
    return None


# ------------------------------------------------------------------ pair image composer

def _font(size: int):
    from PIL import ImageFont
    try:
        return ImageFont.load_default(size=size)
    except TypeError:  # very old Pillow
        return ImageFont.load_default()


def _fit(img, w: int):
    from PIL import Image
    if img.width == w:
        return img
    h = max(1, round(img.height * w / img.width))
    return img.resize((w, h), Image.LANCZOS)


def compose(left_rgb: Path, right_rgb: Path, left_n: Path | None, right_n: Path | None, out: Path,
            panel: int = 768) -> None:
    """One pair image: LEFT | RIGHT panels, each = RGB on top + world-normal below (if both normals exist), labels
    drawn above each panel. Same size and processing for both sides; metadata-free PNG."""
    from PIL import Image, ImageDraw
    l = Image.open(left_rgb).convert("RGB")
    r = Image.open(right_rgb).convert("RGB")
    w = min(panel, max(l.width, r.width))
    l, r = _fit(l, w), _fit(r, w)
    h = max(l.height, r.height)
    rows = [(l, r)]
    if left_n and right_n and Path(left_n).exists() and Path(right_n).exists():
        rows.append((_fit(Image.open(left_n).convert("RGB"), w), _fit(Image.open(right_n).convert("RGB"), w)))
    gap, head = max(8, w // 40), max(36, w // 12)
    hn = max(rows[-1][0].height, rows[-1][1].height) if len(rows) > 1 else 0
    W = 2 * w + 3 * gap
    H = head + h + (gap + hn if hn else 0) + gap
    canvas = Image.new("RGB", (W, H), (24, 24, 24))
    d = ImageDraw.Draw(canvas)
    f = _font(int(head * 0.7))
    for col, label in enumerate(("LEFT", "RIGHT")):
        x0 = gap + col * (w + gap)
        tw = d.textlength(label, font=f)
        d.text((x0 + (w - tw) / 2, head * 0.12), label, fill=(255, 255, 255), font=f)
        canvas.paste(rows[0][col], (x0, head))
        if hn:
            canvas.paste(rows[1][col], (x0, head + h + gap))
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out, format="PNG", optimize=False)


# ------------------------------------------------------------------ reliability (paper_judging-the-judges.md)

def side_score(j: str) -> int:
    """+1 picked LEFT, -1 picked RIGHT, 0 tie."""
    return {"A": 1, "B": -1, "C": 0}[j]


def classify_order_pair(j1: str, j2: str) -> str:
    """j1, j2 = judgments of the same pair in its two orders. Consistent: same item or both ties; primacy: net LEFT
    preference ((A,A), (A,C), (C,A)); recency: net RIGHT preference (paper_judging-the-judges.md Fig. 1b)."""
    t = side_score(j1) + side_score(j2)
    if t == 0:  # only (A,B), (B,A), (C,C)
        return "consistent"
    return "primacy" if t > 0 else "recency"


def position_consistency(pairs: list[tuple[str, str]]) -> float | None:
    if not pairs:
        return None
    return sum(classify_order_pair(a, b) == "consistent" for a, b in pairs) / len(pairs)


def preference_fairness(pairs: list[tuple[str, str]]) -> float | None:
    """PF (Eq. 3): PF_raw = rcn*irr - pcn*ipr = (r - p)/N; scaled with S_min = -1, S_max = +1 (the extremes, reached
    at PC = 0 with every inconsistent pair on one side), so PF = (r - p)/N in [-1, 1]; + = recency (RIGHT) bias,
    - = primacy (LEFT) bias, 0 when PC = 1."""
    if not pairs:
        return None
    c = [classify_order_pair(a, b) for a, b in pairs]
    p, r = c.count("primacy"), c.count("recency")
    n = len(c)
    inc = p + r
    if inc == 0:
        return 0.0
    raw = (r / n) * (r / inc) - (p / n) * (p / inc)
    smin, smax = -1.0, 1.0
    return (raw - smin) / (smax - smin) * 2 - 1


def repetition_stability(groups: list[list[str]]) -> float | None:
    """RS (Eq. 1): mean over repeated queries of the modal answer's share."""
    gs = [g for g in groups if g]
    if not gs:
        return None
    return sum(max(g.count(x) for x in set(g)) / len(g) for g in gs) / len(gs)


def combine_orders(item_a: str, item_b: str, j1: str, j2: str) -> float:
    """Score of item_a. j1 = judgment with item_a LEFT, j2 = with item_a RIGHT. Agree = win, disagree = tie 0.5
    (C23 J3; paper_mllm-as-a-judge.md req. 3)."""
    w1 = {"A": item_a, "B": item_b, "C": None}[j1]
    w2 = {"A": item_b, "B": item_a, "C": None}[j2]
    if w1 == w2 == item_a:
        return 1.0
    if w1 == w2 == item_b:
        return 0.0
    return 0.5
