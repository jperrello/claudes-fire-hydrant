"""J4 human calibration (contract C23, lane calib).

    python -m assetgen.judge.calib build [--asset hydrant --round N --base <ladder base>] [--synthetic]
    python -m assetgen.judge.calib score <choices.json> [--j3 <verdicts.json>]
    python -m assetgen.judge.calib selftest

build   picks ~50 blind 2AFC pairs (rung gaps 1/2/3/5, ours-vs-rung, a few knob pairs, 10 swapped repeats,
        3 traps), composes LEFT | RIGHT images (RGB over normal), writes them to site/calibrate/img/<token>.png and
        site/calibrate/pairs.js. The un-blinding key goes to assetgen/out/judge/calib/key.json (never under site/),
        plus a critic set j3_set/ (every unique pair, both orders, lane pairwise's set layout + CRITIC.md) whose
        hidden key is j3_request.json; the critic answers in j3_set/verdict.json.
score   J3 verdicts come from j3_set/verdict.json, lane pairwise's round_<n>/pairs/key.json + verdict_*.json
        (matched by pair, framing-matched first), --j3 <file>, or its j3.json Elo model as a last resort.
        Un-blinds a choices.json from the page and writes assetgen/out/judge/calib/result.json + result.md:
        trap pass (session rejected on any failed trap), self-agreement on repeats, human ladder ordering
        (accuracy per gap, Kendall tau, rung slope, human position of ours), human-vs-J3 agreement
        (3dgen-bench expected agreement, raw agreement, Cohen's kappa, Kendall tau of the two rankings) and the
        C23 acceptance rule: agreement >= 0.85 x self-agreement and >= 0.75.
selftest simulates humans and judges with known noise and checks every number.

Literature behind the numbers:
- ~50 pairs per session, 2AFC + tie button, decision-tree wording: paper_mllm-as-a-judge.md (s4 req 10, p. 22).
- 10 repeats in swapped order, spaced apart, self-agreement = the ceiling: paper_blendergym.md (req 1, p. 6, inter-
  human 0.79), paper_3d-defectbench.md (req 9, p. 25).
- traps (best vs worst rung), reject a rater who fails one: paper_textured-mesh-qa.md (req 7-8, pp. 9-10),
  paper_3dgen-bench.md (req 7, p. 8).
- agreement = E[p q + (1-p)(1-q)], Kendall tau: paper_3dgen-bench.md (req 6, 9, p. 13-14), paper_gpteval3d.md
  (req 9, p. 8: 0.789 avg; tau 0.710). Cohen's kappa: paper_3d-defectbench.md (req 8).
- tie rate flag (lazy-annotator check): paper_3dgen-bench.md (req 8, p. 8).
- C23 J4 acceptance: swarm/blackboard.md.
"""
import argparse
import datetime
import hashlib
import inspect
import json
import math
import os
import random
import re
import secrets
import shutil
import sys
import tempfile

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT_JUDGE = os.path.join(ROOT, "assetgen", "out", "judge")
CALIB_OUT = os.path.join(OUT_JUDGE, "calib")
SITE = os.path.join(ROOT, "site", "calibrate")

INSTRUCTION = ("Which looks more like a shipped professional game asset? "
               "Look at surface detail, material, wear, edges.")
# decision tree shown on the page (paper_mllm-as-a-judge.md p. 22: decision-tree criteria gave uniform labels)
TREE = [
    "1. Surface detail: which one has crisper, believable fine detail (not blur, not noise)?",
    "2. If equal: which material reads more like the real thing (paint, metal, rust, roughness)?",
    "3. If equal: which has more convincing wear and edges (chips, rounded worn corners)?",
    "4. Still no difference you can point at: press Tie.",
]

N_RUNGS = 11            # L0..L10 (C23 J2)
GAPS = {1: 6, 2: 5, 3: 5, 5: 5}   # rung-vs-rung pairs per gap
N_OURS = 12
N_KNOB = 4
N_REPEAT = 10           # paper_blendergym.md req 1
TRAPS = [(10, 0), (9, 1), (10, 1)]  # paper_textured-mesh-qa.md req 7: top vs bottom rung
REPEAT_MIN_DIST = 15
TIE_RATE_FLAG = 0.30
ACCEPT_REL = 0.85       # C23: agreement >= 0.85 x self-agreement
ACCEPT_ABS = 0.75       # C23: and >= 0.75 (paper_gpteval3d.md req 9)


# ----------------------------------------------------------------------------------------------------- conditions
def rung_of(cond):
    m = re.fullmatch(r"L(\d+)", cond or "")
    return int(m.group(1)) if m else None


def knob_of(cond):
    """knob_<name>_<value> -> (name, float value) or None"""
    m = re.fullmatch(r"knob_(.+)_([0-9.]+)", cond or "")
    if not m:
        return None
    try:
        return m.group(1), float(m.group(2))
    except ValueError:
        return None


def truth_p(a, b):
    """known P(a better than b) from the ladder construction, None when unknown (ours, mixed kinds).
    Rung k > rung j when k > j. Knob ladders: a value nearer the original (larger fraction) is better."""
    ra, rb = rung_of(a), rung_of(b)
    if ra is not None and rb is not None:
        return 0.5 if ra == rb else float(ra > rb)
    ka, kb = knob_of(a), knob_of(b)
    if ka and b == "L10":        # L10 = every knob at the professional original (fraction 1)
        return 0.5 if ka[1] >= 1 else 0.0
    if kb and a == "L10":
        return 0.5 if kb[1] >= 1 else 1.0
    if ka and kb and ka[0] == kb[0]:
        return 0.5 if ka[1] == kb[1] else float(ka[1] > kb[1])
    return None


def norm_cond(s):
    """map a free-form condition label from another lane's files to ours / L<k> / knob_*"""
    if s is None:
        return None
    s = str(s).strip().replace("\\", "/")
    low = s.lower()
    if re.search(r"(^|[/_\- ])ours($|[/_\- .])", low) or low == "ours":
        return "ours"
    m = re.search(r"(?:^|[/_\- ])(?:l|rung[_\- ]?)0*(\d+)$", low)
    if m:
        return "L%d" % int(m.group(1))
    m = re.search(r"(knob_[^/]+?_[0-9.]+)$", s)
    if m:
        return m.group(1)
    return s


# ----------------------------------------------------------------------------------------------- image sources
def _framings_in(d):
    """framing -> {rgb, normal} for one render folder (crops/<view>_<i>.png, whole.png, far.png; *_n.png normals)"""
    out = {}
    if not os.path.isdir(d):
        return out
    cands = []
    cd = os.path.join(d, "crops")
    if os.path.isdir(cd):
        cands += [("crops/" + f[:-4], cd, f[:-4]) for f in sorted(os.listdir(cd))
                  if f.endswith(".png") and not f.endswith("_n.png")]
    for f in sorted(os.listdir(d)):   # top level: whole / far, and crops a ladder rung may keep at its top level
        if f.endswith(".png") and not f.endswith("_n.png"):
            stem = f[:-4]
            fr = stem if stem in ("whole", "far") else "crops/" + stem
            if not any(c[0] == fr for c in cands):
                cands.append((fr, d, stem))
    for fr, folder, stem in cands:
        rgb = os.path.join(folder, stem + ".png")
        nrm = os.path.join(folder, stem + "_n.png")
        out[fr] = {"rgb": rgb, "normal": nrm if os.path.isfile(nrm) else None}
    return out


def discover(asset, rnd, base=None, root=OUT_JUDGE):
    """conditions -> framings -> paths. Returns (conds, base) where conds has 'ours' (if the round exists), 'L<k>'
    and 'knob_*' from assetgen/out/judge/ladder/<base>/."""
    conds = {}
    ours = _framings_in(os.path.join(root, asset, "round_%d" % rnd))
    if ours:
        conds["ours"] = ours
    lad = os.path.join(root, "ladder")
    bj = os.path.join(root, asset, "round_%d" % rnd, "bench.json")
    if base is None and os.path.isfile(bj):
        try:
            b = json.load(open(bj))
            base = next((b[k] for k in ("ladder_base", "base") if isinstance(b.get(k), str)), None)
        except Exception:
            pass
    if base is None and os.path.isdir(lad):
        bases = sorted(b for b in os.listdir(lad) if os.path.isdir(os.path.join(lad, b)))
        named = [b for b in bases if asset.lower() in b.lower()]
        if named:
            base = named[0]
        elif len(bases) == 1:
            base = bases[0]
    if base:
        bd = os.path.join(lad, base)
        for sub in sorted(os.listdir(bd)) if os.path.isdir(bd) else []:
            if rung_of(sub) is not None or knob_of(sub):
                fr = _framings_in(os.path.join(bd, sub))
                if fr:
                    conds[sub] = fr
    return conds, base


def real_ready(asset, rnd, base=None):
    conds, base = discover(asset, rnd, base)
    rungs = [c for c in conds if rung_of(c) is not None]
    return "ours" in conds and len(rungs) >= 6, conds, base


# -------------------------------------------------------------------------------------------- synthetic renders
def _synth_panel(q, framing_seed, size=320):
    """procedural stand-in for a bench render. q = dict of knob fractions (res, normal, rough, wear) in 0..1,
    1 = professional original. Returns (rgb uint8, normal uint8)."""
    from scipy.ndimage import gaussian_filter, zoom
    rs = np.random.default_rng(framing_seed)
    H = np.zeros((size, size))
    for sig, amp in ((24, 1.0), (8, 0.35), (2.5, 0.15), (1.0, 0.06)):
        H += amp * gaussian_filter(rs.standard_normal((size, size)), sig) * sig ** 0.5
    # a raised panel with bevelled edges (edge softness knob rides on normal strength)
    yy, xx = np.mgrid[0:size, 0:size] / size
    box = np.clip(np.minimum.reduce([xx - .18, .82 - xx, yy - .22, .78 - yy]) * 40, 0, 1)
    wear = gaussian_filter(rs.standard_normal((size, size)), 3) + (1 - box) * 1.4 * (box > 0)
    wmask = np.clip((wear - 0.9) * 4, 0, 1) * q["wear"]
    Hs = (H * 2.0 + box * 3.0) * q["normal"]
    gy, gx = np.gradient(Hs)
    n = np.dstack([-gx, -gy, np.ones_like(H) * 0.6])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    paint = np.array([0.62, 0.09, 0.07]) * (1 + 0.35 * q["wear"] * gaussian_filter(rs.standard_normal((size, size)), 1.5))[..., None]
    metal = np.array([0.42, 0.40, 0.38])[None, None] * np.ones((size, size, 1))
    alb = paint * (1 - wmask[..., None]) + metal * wmask[..., None]
    L = np.array([0.5, -0.5, 0.7]); L /= np.linalg.norm(L)
    lam = np.clip((n * L).sum(2), 0, 1)
    rough = 0.55 + 0.35 * q["rough"] * gaussian_filter(rs.standard_normal((size, size)), 2) - 0.25 * wmask
    Hh = L + np.array([0, 0, 1.0]); Hh /= np.linalg.norm(Hh)
    spec = np.clip((n * Hh).sum(2), 0, 1) ** (2 + 60 * (1 - np.clip(rough, 0.05, 1)) ** 2) * 0.5
    rgb = np.clip(alb * (0.25 + 0.85 * lam[..., None]) + spec[..., None], 0, 1)
    nrm = n * 0.5 + 0.5
    f = 2.0 ** ((1 - q["res"]) * 4)            # 16x down at 0 (C23 J2 albedo resolution knob)
    if f > 1.01:
        small = zoom(rgb, (1 / f, 1 / f, 1), order=1)
        rgb = np.clip(zoom(small, (size / small.shape[0], size / small.shape[1], 1), order=3), 0, 1)
    rgb = (rgb ** (1 / 2.2) * 255).astype(np.uint8)
    return rgb, (np.clip(nrm, 0, 1) * 255).astype(np.uint8)


def make_synthetic(root, asset="hydrant", rnd=0, base="synth_hydrant", ours_q=6.3):
    """writes a fake bench tree under root: <asset>/round_<n>/ and ladder/<base>/L<k>/ + knob_* (same names)."""
    from PIL import Image
    framings = ["crops/front_0", "crops/side_1", "crops/back_2", "crops/top_3", "whole", "far"]
    seeds = {fr: 1000 + i for i, fr in enumerate(framings)}

    def write(d, q):
        for fr in framings:
            rgb, nrm = _synth_panel(q, seeds[fr], 320 if fr.startswith("crops") else 256)
            p = os.path.join(d, fr + ".png")
            os.makedirs(os.path.dirname(p), exist_ok=True)
            Image.fromarray(rgb).save(p)
            Image.fromarray(nrm).save(os.path.join(d, fr + "_n.png"))

    for k in range(N_RUNGS):
        f = k / 10
        write(os.path.join(root, "ladder", base, "L%d" % k), dict(res=f, normal=f, rough=f, wear=f))
    for name in ("normal", "res"):
        for v in (0.5, 0.0):
            q = dict(res=1.0, normal=1.0, rough=1.0, wear=1.0)
            q[name] = v
            write(os.path.join(root, "ladder", base, "knob_%s_%s" % (name, v)), q)
    f = ours_q / 10
    write(os.path.join(root, asset, "round_%d" % rnd), dict(res=f, normal=min(1, f + .1), rough=f, wear=max(0, f - .1)))
    return framings


# --------------------------------------------------------------------------------------------------- composer
def _external_composer():
    """lane pairwise's composer (assetgen.judge.pairwise.common.compose), so humans see exactly the J3 images.
    Returns (f(left_rgb, left_nrm, right_rgb, right_nrm, out), name) or (None, None)."""
    try:
        from pathlib import Path
        from assetgen.judge.pairwise.common import compose as pw
        params = list(inspect.signature(pw).parameters)
        if params[:5] != ["left_rgb", "right_rgb", "left_n", "right_n", "out"]:
            return None, None

        def f(lr, ln, rr, rn, out, panel=None):
            kw = {"panel": panel} if panel else {}
            pw(Path(lr), Path(rr), Path(ln) if ln else None, Path(rn) if rn else None, Path(out), **kw)
        return f, "assetgen.judge.pairwise.common.compose"
    except Exception:
        return None, None


def framing_norm(fr):
    """pairwise names framings 'crop:<stem>', bench folders give 'crops/<stem>': one spelling (ours)"""
    if fr is None:
        return None
    fr = str(fr)
    return "crops/" + fr.split(":", 1)[1] if fr.startswith("crop:") else fr


def compose_pair(lrgb, lnrm, rrgb, rnrm, out_path, panel=None):
    """LEFT | RIGHT columns, RGB row over world-normal row, labels drawn on the image (C23 J3 layout)."""
    from PIL import Image, ImageDraw, ImageFont
    imgs = [[Image.open(lrgb).convert("RGB"), Image.open(rrgb).convert("RGB")]]
    if lnrm and rnrm:
        imgs.append([Image.open(lnrm).convert("RGB"), Image.open(rnrm).convert("RGB")])
    w = panel or max(im.width for row in imgs for im in row)
    rows = []
    for row in imgs:
        rows.append([im.resize((w, round(im.height * w / im.width)), Image.LANCZOS) if im.width != w else im for im in row])
    gap, head = 8, 34
    hts = [max(im.height for im in r) for r in rows]
    W = 2 * w + 3 * gap
    Ht = head + sum(hts) + gap * (len(rows) + 1)
    canvas = Image.new("RGB", (W, Ht), (128, 128, 128))
    d = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.load_default(size=22)
    except TypeError:
        font = ImageFont.load_default()
    for i, lab in enumerate(("LEFT", "RIGHT")):
        x0 = gap + i * (w + gap)
        tw = d.textlength(lab, font=font)
        d.text((x0 + (w - tw) / 2, 6), lab, fill=(255, 255, 255), font=font)
    y = head
    for r, h in zip(rows, hts):
        for i, im in enumerate(r):
            canvas.paste(im, (gap + i * (w + gap), y))
        y += h + gap
    canvas.save(out_path, optimize=True)


# ----------------------------------------------------------------------------------------------- pair selection
def select_pairs(conds, rng):
    """returns list of trial dicts {a, b, framing, kind, gap} with a shown LEFT. ~50 trials."""
    rungs = sorted(rung_of(c) for c in conds if rung_of(c) is not None)
    rset = set(rungs)
    framings = sorted(set.intersection(*[set(conds[c]) for c in conds]))
    if not framings:
        raise SystemExit("no framing common to every condition")
    fr_cycle = []

    def next_fr():
        if not fr_cycle:
            fr_cycle.extend(rng.sample(framings, len(framings)))
        return fr_cycle.pop()

    have_ours = "ours" in conds
    knobs = sorted(c for c in conds if knob_of(c))
    gaps = dict(GAPS)
    by = {}
    for c in knobs:
        by.setdefault(knob_of(c)[0], []).append(c)
    kp = []
    for name, cs in sorted(by.items()):
        cs = sorted(cs, key=lambda c: -knob_of(c)[1])
        if "L10" in conds and knob_of(cs[0])[1] < 1:
            cs = ["L10"] + cs                       # the original is the knob's value-1 end
        for i in range(len(cs)):
            for j in range(i + 1, len(cs)):
                kp.append((cs[i], cs[j]))
    n_knob = min(N_KNOB, len(kp))
    extra = (0 if have_ours else N_OURS) + (N_KNOB - n_knob)
    for g in (1, 2, 3, 1, 2, 5, 3, 1, 2, 5, 3, 1, 2, 3, 5, 1):   # spread the freed slots over the gaps
        if extra <= 0:
            break
        gaps[g] += 1
        extra -= 1

    base = []
    trap_set = {frozenset(("L%d" % a, "L%d" % b)) for a, b in TRAPS}
    for g, n in gaps.items():
        lows = [k for k in rungs if k + g in rset and frozenset(("L%d" % k, "L%d" % (k + g))) not in trap_set]
        if not lows:
            continue
        picks = []
        while len(picks) < n:   # spread evenly over the ladder, cycling when n > available
            sh = rng.sample(lows, len(lows))
            picks += sorted(sh[:n - len(picks)])
        for k in picks:
            base.append({"pair": ("L%d" % (k + g), "L%d" % k), "kind": "rung", "gap": g})
    if have_ours:
        targets = [int(round(x)) for x in np.linspace(min(rungs) + 1, max(rungs), N_OURS)]
        for k in targets:
            k = min(rungs, key=lambda r: abs(r - k))
            base.append({"pair": ("ours", "L%d" % k), "kind": "ours", "gap": None})
    if n_knob:
        rng.shuffle(kp)
        for a, b in kp[:n_knob]:
            base.append({"pair": (a, b), "kind": "knob", "gap": None})

    # balanced orientation: half the base pairs show the first (better / ours) item on the LEFT
    sides = [i % 2 == 0 for i in range(len(base))]
    rng.shuffle(sides)
    trials = []
    for t, left_first in zip(base, sides):
        a, b = t["pair"] if left_first else t["pair"][::-1]
        trials.append({"a": a, "b": b, "framing": next_fr(), "kind": t["kind"], "gap": t["gap"]})
    # repeats: swapped order, same framing (paper_blendergym.md req 1). 4 ours + rest rung (close gaps first)
    rep_src = []
    ours_i = [i for i, t in enumerate(trials) if t["kind"] == "ours"]
    rung_i = sorted([i for i, t in enumerate(trials) if t["kind"] == "rung"], key=lambda i: (trials[i]["gap"], rng.random()))
    knob_i = [i for i, t in enumerate(trials) if t["kind"] == "knob"]
    rep_src += rng.sample(ours_i, min(4, len(ours_i)))
    pool = rung_i[:max(0, N_REPEAT - len(rep_src)) * 2]
    rep_src += rng.sample(pool, min(len(pool), N_REPEAT - len(rep_src)))
    if len(rep_src) < N_REPEAT:
        rest = [i for i in ours_i + rung_i + knob_i if i not in rep_src]
        rep_src += rng.sample(rest, N_REPEAT - len(rep_src))
    for i in rep_src:
        t = trials[i]
        trials.append({"a": t["b"], "b": t["a"], "framing": t["framing"], "kind": "repeat", "gap": t["gap"],
                       "repeat_of": i})
    for j, (hi, lo) in enumerate(TRAPS):
        if hi in rset and lo in rset:
            a, b = ("L%d" % hi, "L%d" % lo) if j % 2 == 0 else ("L%d" % lo, "L%d" % hi)
            trials.append({"a": a, "b": b, "framing": next_fr(), "kind": "trap", "gap": hi - lo})
    for i, t in enumerate(trials):
        t["uid"] = i
    return _order(trials, rng)


def _order(trials, rng):
    """shuffle with constraints: repeats >= REPEAT_MIN_DIST after their original, no trap in the first 3."""
    n = len(trials)
    dmin = min(REPEAT_MIN_DIST, n // 3)
    reps = [t for t in trials if t["kind"] == "repeat"]
    rest = [t for t in trials if t["kind"] != "repeat"]
    for _ in range(2000):
        order = rng.sample(rest, len(rest))
        if any(t["kind"] == "trap" for t in order[:3]):
            continue
        pos = {t["uid"]: i for i, t in enumerate(order)}
        if any(pos[r["repeat_of"]] + dmin > len(order) for r in reps):
            continue
        # insert each repeat at a random slot >= dmin after its original. Inserting at x only shifts items at >= x,
        # so distances already satisfied never shrink.
        for r in rng.sample(reps, len(reps)):
            p0 = next(i for i, t in enumerate(order) if t["uid"] == r["repeat_of"])
            order.insert(rng.randint(p0 + dmin, len(order)), r)
        return order
    raise RuntimeError("could not order trials under constraints")


# ------------------------------------------------------------------------------------------------------- build
def build(asset="hydrant", rnd=0, base=None, synthetic=None, seed=None, site=SITE, out=CALIB_OUT, src_root=OUT_JUDGE,
          quiet=False):
    """synthetic: None = auto (real renders when present, else synthetic), True/False = force."""
    ready, conds, base = real_ready(asset, rnd, base) if src_root == OUT_JUDGE else (False, {}, base)
    if synthetic is None:
        synthetic = not ready
    if synthetic:
        sroot = os.path.join(out, "synthetic")
        if not os.path.isdir(os.path.join(sroot, "ladder")):
            make_synthetic(sroot, asset, rnd)
        conds, base = discover(asset, rnd, None, root=sroot)
    elif not conds:
        conds, base = discover(asset, rnd, base, root=src_root)
    if len([c for c in conds if rung_of(c) is not None]) < 6:
        raise SystemExit("need >= 6 ladder rungs; found %s" % sorted(conds))
    seed = seed if seed is not None else secrets.randbits(32)
    rng = random.Random(seed)
    trials = select_pairs(conds, rng)
    session = secrets.token_hex(6)
    composer, composer_name = _external_composer()
    pw_key = os.path.join(OUT_JUDGE, asset, "round_%d" % rnd, "pairs", "key.json")
    panel = None
    if os.path.isfile(pw_key):
        try:
            panel = json.load(open(pw_key)).get("panel")
        except Exception:
            pass
    img_dir = os.path.join(site, "img")
    if os.path.isdir(img_dir):
        shutil.rmtree(img_dir)
    os.makedirs(img_dir)
    os.makedirs(out, exist_ok=True)
    key_trials, page = [], []
    composed = {}
    for i, t in enumerate(trials):
        tok = secrets.token_hex(8)
        dst = os.path.join(img_dir, tok + ".png")
        ck = (t["a"], t["b"], t["framing"])
        if ck in composed:          # never reuse a file name: a repeated file name would leak the repeat
            shutil.copyfile(composed[ck], dst)
        else:
            L, R = conds[t["a"]][t["framing"]], conds[t["b"]][t["framing"]]
            if composer:
                composer(L["rgb"], L["normal"], R["rgb"], R["normal"], dst, panel)
            else:
                compose_pair(L["rgb"], L["normal"], R["rgb"], R["normal"], dst)
            composed[ck] = dst
        page.append({"i": i, "t": tok, "img": "img/%s.png" % tok})
        kt = {"i": i, "token": tok, "left": t["a"], "right": t["b"], "framing": t["framing"], "kind": t["kind"],
              "gap": t["gap"], "uid": t["uid"]}
        if t["kind"] == "repeat":
            kt["repeat_of_uid"] = t["repeat_of"]
        key_trials.append(kt)
    key = {"session": session, "created": datetime.datetime.now().isoformat(timespec="seconds"), "asset": asset,
           "round": rnd, "base": base, "synthetic": bool(synthetic), "seed": seed, "composer": composer_name or
           "calib.compose_pair", "instruction": INSTRUCTION,
           "sources": {c: {fr: v for fr, v in conds[c].items()} for c in conds}, "trials": key_trials}
    with open(os.path.join(out, "key.json"), "w") as f:
        json.dump(key, f, indent=1)
    # J3 critic set on exactly these pairs: every unique non-repeat pair (traps included: the critic's own sanity
    # check), both orders, in lane pairwise's set layout so its CRITIC.md and verdict format apply unchanged.
    # Folder assetgen/out/judge/calib/j3_set/ {pairs.json, <tok>.png}; the critic writes j3_set/verdict.json
    # {"set": "calib_<session>", "pairs": {<tok>: {analysis, judgment, tell, left_defects, right_defects}}}.
    jd = os.path.join(out, "j3_set")
    if os.path.isdir(jd):
        shutil.rmtree(jd)
    os.makedirs(jd)
    uniq = []
    for kt in key_trials:
        k = (kt["left"], kt["right"], kt["framing"])
        if kt["kind"] != "repeat" and k not in uniq:
            uniq.append(k)
    jobs = [(a, b, fr, "ab") for a, b, fr in uniq] + [(b, a, fr, "ba") for a, b, fr in uniq]
    rng.shuffle(jobs)
    images, listing = {}, []
    for l, r, fr, order in jobs:
        tok = secrets.token_hex(4)
        dst = os.path.join(jd, tok + ".png")
        L, R = conds[l][fr], conds[r][fr]
        if composer:
            composer(L["rgb"], L["normal"], R["rgb"], R["normal"], dst, panel)
        else:
            compose_pair(L["rgb"], L["normal"], R["rgb"], R["normal"], dst)
        listing.append({"pair": tok, "file": tok + ".png", "framing": fr.split("/")[0]})
        images[tok] = {"left": l, "right": r, "framing": fr, "order": order}
    set_name = "calib_" + session
    with open(os.path.join(jd, "pairs.json"), "w") as f:
        json.dump({"set": set_name, "n": len(listing), "pairs": listing}, f, indent=1)
    with open(os.path.join(out, "j3_request.json"), "w") as f:
        json.dump({"session": session, "set": set_name, "asset": asset, "round": rnd, "base": base,
                   "folder": os.path.relpath(jd, ROOT), "verdict": os.path.relpath(os.path.join(jd, "verdict.json"), ROOT),
                   "note": "hidden key: never show this file to the critic", "images": images}, f, indent=1)
    js = ("// generated by python -m assetgen.judge.calib build; do not edit\n"
          "window.CALIB = " + json.dumps({"session": session, "instruction": INSTRUCTION, "tree": TREE,
                                          "pairs": page}) + ";\n")
    with open(os.path.join(site, "pairs.js"), "w") as f:
        f.write(js)
    if not quiet:
        kinds = {}
        for t in key_trials:
            kinds[t["kind"]] = kinds.get(t["kind"], 0) + 1
        print("calib build: session %s, %d trials %s, %s renders (base %s), composer %s"
              % (session, len(key_trials), kinds, "SYNTHETIC" if synthetic else "real", base, key["composer"]))
        print("  page: %s\n  key:  %s" % (os.path.join(site, "index.html"), os.path.join(out, "key.json")))
    return key


# ----------------------------------------------------------------------------------------------------- statistics
def soft_agreement(p, q):
    """paper_3dgen-bench.md p. 13 / paper_gpteval3d.md p. 8: mean of p q + (1-p)(1-q)"""
    p, q = np.asarray(p, float), np.asarray(q, float)
    return float(np.mean(p * q + (1 - p) * (1 - q))) if len(p) else None


def label(p):
    return "L" if p > 0.5 else ("R" if p < 0.5 else "T")


def cohen_kappa(x, y, classes=("L", "R", "T")):
    n = len(x)
    if n == 0:
        return None
    po = sum(a == b for a, b in zip(x, y)) / n
    pe = sum((x.count(c) / n) * (y.count(c) / n) for c in classes)
    if pe >= 1.0:
        return 1.0 if po >= 1.0 else 0.0
    return (po - pe) / (1 - pe)


def kendall_tau(x, y):
    from scipy.stats import kendalltau
    if len(x) < 2:
        return None
    t = kendalltau(x, y).statistic
    return None if t is None or (isinstance(t, float) and math.isnan(t)) else float(t)


def bt_fit(comps, ridge=0.01):
    """Bradley-Terry, ties = half win each (paper_gpteval3d.md GLIDE rule). comps = [(a, b, s)] s = P(a won) in
    {0, .5, 1}. Returns {item: theta} (natural log-odds scale, mean 0)."""
    from scipy.optimize import minimize
    items = sorted({c[0] for c in comps} | {c[1] for c in comps})
    if len(items) < 2:
        return {}
    ix = {it: i for i, it in enumerate(items)}
    A = np.array([ix[c[0]] for c in comps]); B = np.array([ix[c[1]] for c in comps])
    S = np.array([c[2] for c in comps], float)

    def f(th):
        d = th[A] - th[B]
        ll = S * -np.logaddexp(0, -d) + (1 - S) * -np.logaddexp(0, d)
        sig = 1 / (1 + np.exp(-d))
        g = np.zeros_like(th)
        np.add.at(g, A, S - sig); np.add.at(g, B, -(S - sig))
        return -ll.sum() + ridge * (th ** 2).sum(), -g + 2 * ridge * th

    r = minimize(f, np.zeros(len(items)), jac=True, method="L-BFGS-B")
    th = r.x - r.x.mean()
    return {it: float(th[ix[it]]) for it in items}


def fit_slope(rung_comps):
    """MLE of a in P(higher rung wins) = sigmoid(a * gap), ties as half. rung_comps = [(gap>0, s_higher)]"""
    from scipy.optimize import minimize_scalar
    if not rung_comps:
        return None
    g = np.array([c[0] for c in rung_comps], float); s = np.array([c[1] for c in rung_comps], float)

    def nll(a):
        d = a * g
        return -(s * -np.logaddexp(0, -d) + (1 - s) * -np.logaddexp(0, d)).sum()

    return float(minimize_scalar(nll, bounds=(-5, 20), method="bounded").x)


def fit_position(ours_comps, a):
    """MLE of S in P(ours beats L_k) = sigmoid(a (S - k)). ours_comps = [(k, s_ours)]"""
    from scipy.optimize import minimize_scalar
    if not ours_comps or not a or a <= 0:
        return None
    k = np.array([c[0] for c in ours_comps], float); s = np.array([c[1] for c in ours_comps], float)

    def nll(S):
        d = a * (S - k)
        return -(s * -np.logaddexp(0, -d) + (1 - s) * -np.logaddexp(0, d)).sum()

    return float(minimize_scalar(nll, bounds=(-2, 12), method="bounded").x)


# --------------------------------------------------------------------------------------------------- J3 loading
_VERDICT_KEYS = ("verdict", "judgment", "judgement", "winner", "result", "outcome", "choice")
_PAIR_KEYS = (("a", "b"), ("left", "right"), ("item_a", "item_b"), ("A", "B"), ("cond_a", "cond_b"))


def _verdict_p(v):
    """P(first-listed item won) from a verdict value"""
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v) if 0 <= v <= 1 else None
    s = str(v).strip().strip("[]").strip().lower()
    if s in ("a", "left", "l", "first"):
        return 1.0
    if s in ("b", "right", "r", "second"):
        return 0.0
    if s in ("c", "tie", "t", "equal", "draw"):
        return 0.5
    return None


def _walk_verdicts(obj, out):
    if isinstance(obj, dict):
        for ka, kb in _PAIR_KEYS:
            if isinstance(obj.get(ka), str) and isinstance(obj.get(kb), str):
                p = None
                for pk in ("p_a", "p_left", "p"):
                    if isinstance(obj.get(pk), (int, float)) and not isinstance(obj.get(pk), bool):
                        p = float(obj[pk]); break
                if p is None:
                    for vk in _VERDICT_KEYS:
                        if vk in obj:
                            p = _verdict_p(obj[vk])
                            if p is not None:
                                break
                if p is not None:
                    a, b = norm_cond(obj[ka]), norm_cond(obj[kb])
                    if obj.get("order") == "ba":          # verdict relative to the shown order b|a
                        p = 1 - p
                    out.append({"a": a, "b": b, "framing": framing_norm(obj.get("framing")), "p": p})
                    return
        for v in obj.values():
            _walk_verdicts(v, out)
    elif isinstance(obj, list):
        for v in obj:
            _walk_verdicts(v, out)


def load_j3(asset, rnd, explicit=None, out=CALIB_OUT, root=OUT_JUDGE):
    """returns (verdict records [{a, b, framing, p}], strengths {cond: theta} or None, source description)."""
    files = []
    if explicit:
        files.append(explicit)
    else:
        files.append(os.path.join(out, "j3_verdicts.json"))
        rd = os.path.join(root, asset, "round_%d" % rnd)
        if os.path.isdir(rd):
            for dp, _, fs in os.walk(rd):
                for f in sorted(fs):
                    if re.search(r"(verdict|judg|compar|result|pairs?_?out)", f, re.I) and f.endswith((".json", ".jsonl")):
                        files.append(os.path.join(dp, f))
    recs, used = [], []
    req, vp = os.path.join(out, "j3_request.json"), os.path.join(out, "j3_set", "verdict.json")
    if not explicit and os.path.isfile(req) and os.path.isfile(vp):
        try:
            rq, v = json.load(open(req)), json.load(open(vp))
            if v.get("set") == rq.get("set"):
                n0 = len(recs)
                for tok, e in (v.get("pairs") or {}).items():
                    m = rq["images"].get(tok)
                    p = _verdict_p(e.get("judgment")) if isinstance(e, dict) else None
                    if m and p is not None and str(e.get("judgment")).strip() in ("[[A]]", "[[B]]", "[[C]]"):
                        recs.append({"a": m["left"], "b": m["right"], "framing": m["framing"], "p": p})
                if len(recs) > n0:
                    used.append(os.path.relpath(vp, ROOT))
            else:
                used.append("j3_set/verdict.json names set %r, expected %r: ignored" % (v.get("set"), rq.get("set")))
        except Exception as ex:
            used.append("j3_set verdict unreadable: %s" % ex)
    for fp in files:
        if not os.path.isfile(fp):
            continue
        try:
            if fp.endswith(".jsonl"):
                data = [json.loads(l) for l in open(fp) if l.strip()]
            else:
                data = json.load(open(fp))
        except Exception:
            continue
        n0 = len(recs)
        _walk_verdicts(data, recs)
        if len(recs) > n0:
            used.append(os.path.relpath(fp, ROOT))
    # lane pairwise: round_<n>/pairs/key.json + verdict_<set>.json (both orders, hidden key)
    rd = os.path.join(root, asset, "round_%d" % rnd)
    if not explicit and os.path.isfile(os.path.join(rd, "pairs", "key.json")):
        try:
            from pathlib import Path
            from assetgen.judge.pairwise.score import parse_round
            parsed = parse_round(Path(rd), partial=True)
            imgs = parsed["key"]["images"]
            n0 = len(recs)
            for img, e in parsed["judged"].items():
                m = imgs.get(img)
                if not m or e.get("j") not in ("A", "B", "C"):
                    continue
                g = parsed["key"]["groups"].get(m.get("group"), {})
                if g.get("kind") == "rep":
                    continue          # repetition-stability copies are J3 health checks, not verdicts to compare
                recs.append({"a": norm_cond(m["left"]), "b": norm_cond(m["right"]),
                             "framing": framing_norm(m["framing"]), "p": {"A": 1.0, "B": 0.0, "C": 0.5}[e["j"]]})
            if len(recs) > n0:
                used.append(os.path.relpath(os.path.join(rd, "pairs", "key.json"), ROOT) + " + verdict_*.json")
        except Exception as ex:
            used.append("pairwise verdicts unreadable: %s" % ex)
    strengths = None
    jp = os.path.join(rd, "j3.json")
    if os.path.isfile(jp):
        try:
            elo = json.load(open(jp)).get("elo") or {}
            if elo and all(isinstance(v, (int, float)) for v in elo.values()):
                # Elo c = 400 (paper_gpteval3d.md): P = 1/(1+10^(-(ea-eb)/400)) -> natural log-odds ea ln10/400
                strengths = {norm_cond(c): float(v) * math.log(10) / 400 for c, v in elo.items()}
                used.append(os.path.relpath(jp, ROOT) + " (BT/Elo model)")
        except Exception:
            pass
    rp = os.path.join(root, asset, "round_%d" % rnd, "report.json")
    if strengths is None and os.path.isfile(rp):
        try:
            rep = json.load(open(rp))
            for k in ("strengths", "theta", "bt", "ratings"):
                v = rep.get(k) if isinstance(rep.get(k), dict) else (rep.get("j3", {}) or {}).get(k)
                if isinstance(v, dict) and all(isinstance(x, (int, float)) for x in v.values()):
                    strengths = {norm_cond(c): float(x) for c, x in v.items()}
                    break
            if strengths is None:
                S = rep.get("S", (rep.get("j3", {}) or {}).get("S"))
                if isinstance(S, (int, float)):
                    # approximation: rungs pinned at k, unit log-odds per rung (J3 slope unknown here)
                    strengths = {"L%d" % k: float(k) for k in range(N_RUNGS)}
                    strengths["ours"] = float(S)
            if strengths:
                used.append(os.path.relpath(rp, ROOT) + " (BT model)")
        except Exception:
            pass
    return recs, strengths, used


def j3_p_for(a, b, framing, recs, strengths):
    """J3 P(a beats b): mean over its verdicts on this pair (both orders, framing-matched if available, else any
    framing); else from its BT strengths; else None."""
    same = [r for r in recs if {r["a"], r["b"]} == {a, b}]
    fm = [r for r in same if r.get("framing") == framing]
    use = fm or same
    if use:
        return float(np.mean([r["p"] if r["a"] == a else 1 - r["p"] for r in use])), ("verdict" if fm else "verdict_anyframe")
    if strengths and a in strengths and b in strengths:
        return float(1 / (1 + math.exp(-(strengths[a] - strengths[b])))), "bt_model"
    return None, None


# ------------------------------------------------------------------------------------------------------- score
def _choice_p(c):
    """P(left won) from a page choice"""
    return {"L": 1.0, "R": 0.0, "T": 0.5}[c]


def score(choices, key, j3=None, j3_strengths=None, j3_sources=None):
    """pure function: choices (page export dict), key (build key dict), J3 records -> result dict"""
    if choices.get("session") != key["session"]:
        raise ValueError("choices session %r does not match key session %r (rebuilt since?)"
                         % (choices.get("session"), key["session"]))
    by_i = {t["i"]: t for t in key["trials"]}
    tok_ok = all(by_i.get(c["i"], {}).get("token") == c.get("t") for c in choices["choices"] if "t" in c)
    if not tok_ok:
        raise ValueError("choice tokens do not match the key")
    shown = {}
    for c in choices["choices"]:
        t = by_i[c["i"]]
        shown[t["uid"]] = dict(t, p_left=_choice_p(c["c"]), ms=c.get("ms"))
    n_total, n_done = len(key["trials"]), len(shown)
    res = {"session": key["session"], "asset": key["asset"], "round": key["round"], "base": key["base"],
           "synthetic": key.get("synthetic", False), "n_trials": n_total, "n_answered": n_done,
           "scored": datetime.datetime.now().isoformat(timespec="seconds")}
    vals = list(shown.values())
    res["tie_rate"] = float(np.mean([v["p_left"] == 0.5 for v in vals])) if vals else None
    res["left_rate"] = float(np.mean([v["p_left"] == 1.0 for v in vals])) if vals else None
    res["median_ms"] = float(np.median([v["ms"] for v in vals if v.get("ms")])) if any(v.get("ms") for v in vals) else None
    flags = []
    if res["tie_rate"] is not None and res["tie_rate"] > TIE_RATE_FLAG:
        flags.append("tie rate %.2f > %.2f (paper_3dgen-bench.md req 8)" % (res["tie_rate"], TIE_RATE_FLAG))

    # traps
    traps = [v for v in vals if v["kind"] == "trap"]
    trap_rows = []
    for v in traps:
        tp = truth_p(v["left"], v["right"])
        passed = (v["p_left"] == tp)   # a tie on a trap is a fail
        trap_rows.append({"left": v["left"], "right": v["right"], "choice": label(v["p_left"]), "pass": passed})
    n_traps_key = sum(1 for t in key["trials"] if t["kind"] == "trap")
    trap_pass = all(r["pass"] for r in trap_rows) and len(trap_rows) == n_traps_key
    res["traps"] = {"n": len(trap_rows), "expected": n_traps_key, "passed": sum(r["pass"] for r in trap_rows),
                    "pass": trap_pass, "rows": trap_rows}
    res["rejected"] = not trap_pass
    if not trap_pass:
        flags.append("session REJECTED: failed or missing trap (paper_textured-mesh-qa.md req 8)")

    def canon(v):
        """(a, b, framing, P(a won)) with a = left of the FIRST showing (repeat flipped back)"""
        if v["kind"] == "repeat":
            return v["right"], v["left"], v["framing"], 1 - v["p_left"]
        return v["left"], v["right"], v["framing"], v["p_left"]

    # self-agreement on repeats (soft formula + exact label match)
    reps = []
    for v in vals:
        if v["kind"] == "repeat" and v["repeat_of_uid"] in shown:
            o = shown[v["repeat_of_uid"]]
            q1, q2 = o["p_left"], 1 - v["p_left"]
            reps.append({"a": o["left"], "b": o["right"], "first": label(q1), "second": label(q2),
                         "agree": q1 * q2 + (1 - q1) * (1 - q2), "exact": label(q1) == label(q2)})
    res["repeats"] = {"n": len(reps), "soft": float(np.mean([r["agree"] for r in reps])) if reps else None,
                             "exact": float(np.mean([r["exact"] for r in reps])) if reps else None,
                             "kappa": cohen_kappa([r["first"] for r in reps], [r["second"] for r in reps]) if reps else None,
                             "rows": reps}

    # unique pairs (repeats merged into their original), traps excluded from agreement stats
    uniq = {}
    for v in vals:
        if v["kind"] == "trap":
            continue
        a, b, fr, p = canon(v)
        u = uniq.setdefault((a, b, fr), {"a": a, "b": b, "framing": fr, "ps": [], "first": None,
                                         "kind": v["kind"] if v["kind"] != "repeat" else None, "gap": v["gap"]})
        u["ps"].append(p)
        if v["kind"] != "repeat":
            u["first"] = p
            u["kind"] = v["kind"]
    for u in uniq.values():
        if u["first"] is None:
            u["first"] = u["ps"][0]
        u["q"] = float(np.mean(u["ps"]))
        u["truth"] = truth_p(u["a"], u["b"])

    # human ladder ordering
    per_gap = {}
    rung_comps, ours_comps, comps = [], [], []
    for u in uniq.values():
        for p in u["ps"]:
            comps.append((u["a"], u["b"], p))
        ra, rb = rung_of(u["a"]), rung_of(u["b"])
        if ra is not None and rb is not None and ra != rb:
            s_hi = np.mean(u["ps"]) if ra > rb else 1 - np.mean(u["ps"])
            for p in u["ps"]:
                rung_comps.append((abs(ra - rb), p if ra > rb else 1 - p))
            per_gap.setdefault(abs(ra - rb), []).append(s_hi)
        if "ours" in (u["a"], u["b"]):
            k = rb if u["a"] == "ours" else ra
            if k is not None:
                for p in u["ps"]:
                    ours_comps.append((k, p if u["a"] == "ours" else 1 - p))
    for v in traps:   # traps are also valid ladder comparisons for the ordering check
        ra, rb = rung_of(v["left"]), rung_of(v["right"])
        comps.append((v["left"], v["right"], v["p_left"]))
        rung_comps.append((abs(ra - rb), v["p_left"] if ra > rb else 1 - v["p_left"]))
    human_bt = bt_fit(comps)
    rung_items = sorted([c for c in human_bt if rung_of(c) is not None], key=rung_of)
    slope = fit_slope(rung_comps)
    S_h = fit_position(ours_comps, slope)
    knob_rows = [{"a": u["a"], "b": u["b"], "q": u["q"], "truth": u["truth"]} for u in uniq.values() if u["kind"] == "knob"]
    res["human_ladder"] = {
        "accuracy_by_gap": {str(g): {"n": len(x), "acc": float(np.mean(x))} for g, x in sorted(per_gap.items())},
        "perceptible_gaps": [g for g, x in sorted(per_gap.items()) if np.mean(x) >= 0.79],
        # Kendall tau restricted to the rung pairs actually compared: mean of concordance sign(2 s_hi - 1) (exact,
        # unlike a tau of a BT fit on a sparse graph, which need not be monotone even for a perfect rater)
        "kendall_tau_vs_truth": float(np.mean([2 * s - 1 for _, s in rung_comps])) if rung_comps else None,
        "kendall_tau_bt_vs_truth": kendall_tau([rung_of(c) for c in rung_items], [human_bt[c] for c in rung_items]),
        "slope_per_rung": slope, "ours_position": S_h,
        "bt": {c: round(t, 4) for c, t in sorted(human_bt.items(), key=lambda kv: kv[1])},
        "knob_accuracy": float(np.mean([r["q"] if r["truth"] == 1 else 1 - r["q"] for r in knob_rows
                                        if r["truth"] in (0.0, 1.0)])) if knob_rows else None,
    }

    # human vs J3
    rows = []
    for u in uniq.values():
        p, how = j3_p_for(u["a"], u["b"], u["framing"], j3 or [], j3_strengths)
        if p is None:
            continue
        rows.append({"a": u["a"], "b": u["b"], "framing": u["framing"], "human_q": u["q"], "human_first": u["first"],
                     "j3_p": p, "j3_from": how, "truth": u["truth"]})
    j3_items = None
    if j3:
        j3_bt = bt_fit([(r["a"], r["b"], r["p"]) for r in j3])
        j3_items = sorted(set(j3_bt) & set(human_bt))
    elif j3_strengths:
        j3_bt = j3_strengths
        j3_items = sorted(set(j3_bt) & set(human_bt))
    agr = {"n_pairs": len(rows), "sources": j3_sources or []}
    if rows:
        agr["agreement"] = soft_agreement([r["j3_p"] for r in rows], [r["human_q"] for r in rows])
        agr["raw_agreement"] = float(np.mean([label(r["j3_p"]) == label(r["human_q"]) for r in rows]))
        agr["cohen_kappa"] = cohen_kappa([label(r["human_first"]) for r in rows], [label(r["j3_p"]) for r in rows])
        # pair-level Kendall tau between the two judges: concordance of their orderings on the shared pairs
        agr["kendall_tau"] = float(np.mean([np.sign(2 * r["human_q"] - 1) * np.sign(2 * r["j3_p"] - 1) for r in rows]))
        agr["kendall_tau_rankings"] = (kendall_tau([human_bt[c] for c in j3_items], [j3_bt[c] for c in j3_items])
                                       if j3_items and len(j3_items) >= 3 else None)
        tr = [r for r in rows if r["truth"] in (0.0, 1.0)]
        agr["j3_vs_truth"] = soft_agreement([r["j3_p"] for r in tr], [r["truth"] for r in tr]) if tr else None
        agr["human_vs_truth"] = soft_agreement([r["human_q"] for r in tr], [r["truth"] for r in tr]) if tr else None
        agr["from_bt_model"] = sum(r["j3_from"] == "bt_model" for r in rows)
        agr["rows"] = rows
    res["human_vs_j3"] = agr

    # C23 acceptance
    sa = res["repeats"]["soft"]
    if res["rejected"]:
        status, why = "REJECTED", "trap failed: session not usable, redo the page"
    elif not rows:
        status, why = "NO_J3", "no J3 verdicts on these pairs yet (write %s)" % os.path.relpath(
            os.path.join(CALIB_OUT, "j3_verdicts.json"), ROOT)
    else:
        need = max(ACCEPT_ABS, ACCEPT_REL * (sa if sa is not None else 1.0))
        ok = agr["agreement"] >= need
        status = "PASS" if ok else "FAIL"
        why = "agreement %.3f %s need %.3f = max(0.75, 0.85 x self-agreement %s)" % (
            agr["agreement"], ">=" if ok else "<", need, "%.3f" % sa if sa is not None else "n/a")
        if len(rows) < 20:
            flags.append("only %d pairs have J3 verdicts" % len(rows))
    res["acceptance"] = {"status": status, "j3_trusted": status == "PASS", "why": why,
                         "rule": "agreement >= 0.85 x self-agreement and >= 0.75 (C23 J4)"}
    res["flags"] = flags
    # flat keys read by assetgen/judge/report.py j4_status (lane pairwise)
    res["trusted"] = status == "PASS"
    res["agreement"] = agr.get("agreement")
    res["self_agreement"] = sa
    res["kappa"] = agr.get("cohen_kappa")
    res["tau"] = agr.get("kendall_tau")
    res["n"] = len(rows)
    return res


def _f(x, d=3):
    return "n/a" if x is None else ("%.*f" % (d, x) if isinstance(x, float) else str(x))


def result_md(r):
    L = ["# J4 human calibration: %s round %d%s" % (r["asset"], r["round"], " (SYNTHETIC renders)" if r["synthetic"] else ""),
         "", "Session `%s`, ladder base `%s`, %d/%d trials answered, scored %s." % (
             r["session"], r["base"], r["n_answered"], r["n_trials"], r["scored"]), "",
         "**Verdict: %s** - %s" % (r["acceptance"]["status"], r["acceptance"]["why"]), "",
         "| measure | value |", "|---|---|",
         "| traps passed | %d / %d |" % (r["traps"]["passed"], r["traps"]["expected"]),
         "| self-agreement (soft, %d repeats) | %s |" % (r["repeats"]["n"], _f(r["repeats"]["soft"])),
         "| self-agreement exact / kappa | %s / %s |" % (_f(r["repeats"]["exact"]), _f(r["repeats"]["kappa"])),
         "| tie rate / left rate | %s / %s |" % (_f(r["tie_rate"]), _f(r["left_rate"])),
         "| human ladder Kendall tau vs truth (pairs / BT) | %s / %s |" % (_f(r["human_ladder"]["kendall_tau_vs_truth"]),
                                                                      _f(r["human_ladder"]["kendall_tau_bt_vs_truth"])),
         "| human slope (log-odds per rung) | %s |" % _f(r["human_ladder"]["slope_per_rung"]),
         "| human position of ours (rungs) | %s |" % _f(r["human_ladder"]["ours_position"], 2),
         "| human knob-pair accuracy | %s |" % _f(r["human_ladder"]["knob_accuracy"])]
    a = r["human_vs_j3"]
    L += ["| J3 pairs matched | %d |" % a["n_pairs"]]
    if a["n_pairs"]:
        L += ["| human-J3 agreement E[pq+(1-p)(1-q)] | %s |" % _f(a["agreement"]),
              "| human-J3 raw agreement | %s |" % _f(a["raw_agreement"]),
              "| human-J3 Cohen's kappa | %s |" % _f(a["cohen_kappa"]),
              "| human-J3 Kendall tau (pairs / BT rankings) | %s / %s |" % (_f(a["kendall_tau"]), _f(a["kendall_tau_rankings"])),
              "| J3 vs ladder truth / human vs truth | %s / %s |" % (_f(a["j3_vs_truth"]), _f(a["human_vs_truth"]))]
        if a.get("from_bt_model"):
            L += ["| pairs predicted from J3 BT model (no direct verdict) | %d |" % a["from_bt_model"]]
    L += ["", "## Human accuracy by rung gap", "", "| gap | n | accuracy |", "|---|---|---|"]
    for g, v in r["human_ladder"]["accuracy_by_gap"].items():
        L.append("| %s | %d | %s |" % (g, v["n"], _f(v["acc"])))
    L += ["", "Gaps the user tells apart at >= 0.79 (paper_blendergym.md req 8): %s" % (
        r["human_ladder"]["perceptible_gaps"] or "none"), ""]
    L += ["## Traps", ""] + ["- %s vs %s: chose %s, %s" % (t["left"], t["right"], t["choice"], "pass" if t["pass"] else "FAIL")
                             for t in r["traps"]["rows"]]
    if r["flags"]:
        L += ["", "## Flags", ""] + ["- " + f for f in r["flags"]]
    if a.get("sources"):
        L += ["", "J3 source: " + ", ".join(a["sources"])]
    return "\n".join(L) + "\n"


def cmd_score(path, j3_path=None, out=CALIB_OUT):
    key = json.load(open(os.path.join(out, "key.json")))
    choices = json.load(open(path))
    recs, strengths, used = load_j3(key["asset"], key["round"], j3_path, out=out)
    if key.get("synthetic"):
        used = used + ["(key is SYNTHETIC: rebuild from real renders before trusting)"]
    r = score(choices, key, recs, strengths, used)
    with open(os.path.join(out, "result.json"), "w") as f:
        json.dump(r, f, indent=1)
    md = result_md(r)
    with open(os.path.join(out, "result.md"), "w") as f:
        f.write(md)
    print(md)
    return r


# ------------------------------------------------------------------------------------------------------ selftest
def simulate_choices(key, quality, alpha, tie_band=0.0, rng=None, always=None):
    """simulated human: P(left wins) = sigmoid(alpha (q_left - q_right)) on a latent quality per condition;
    a tie when |noisy difference| < tie_band. always='L' forces left. Returns a page-style choices dict."""
    rng = rng or np.random.default_rng(0)
    out = []
    for t in key["trials"]:
        if always:
            c = always
        else:
            d = alpha * (quality[t["left"]] - quality[t["right"]]) + rng.logistic()
            c = "T" if abs(d) < tie_band else ("L" if d > 0 else "R")
        out.append({"i": t["i"], "t": t["token"], "c": c, "ms": 1500})
    return {"session": key["session"], "choices": out}


def simulate_j3(key, quality, alpha, rng, both_orders=True):
    recs = []
    seen = set()
    for t in key["trials"]:
        k = (t["left"], t["right"], t["framing"])
        if t["kind"] == "repeat" or k in seen:
            continue
        seen.add(k)
        for order in (("ab", "ba") if both_orders else ("ab",)):
            d = alpha * (quality[t["left"]] - quality[t["right"]]) * (1 if order == "ab" else -1) + rng.logistic()
            v = "[[A]]" if d > 0 else "[[B]]"
            recs.append({"a": t["left"], "b": t["right"], "framing": t["framing"], "order": order, "verdict": v})
    out = []
    _walk_verdicts({"verdicts": recs}, out)
    return out


def selftest():
    from scipy.stats import kendalltau as _kt
    fails = []

    def check(name, ok, detail=""):
        print("  %-62s %s %s" % (name, "ok" if ok else "FAIL", detail))
        if not ok:
            fails.append(name)

    tmp = tempfile.mkdtemp(prefix="calib_selftest_")
    try:
        site, out = os.path.join(tmp, "site"), os.path.join(tmp, "out")
        os.makedirs(site)
        print("calib selftest (temp %s)" % tmp)
        key = build(synthetic=True, seed=7, site=site, out=out, src_root=os.path.join(tmp, "none"), quiet=True)
        T = key["trials"]
        kinds = {}
        for t in T:
            kinds[t["kind"]] = kinds.get(t["kind"], 0) + 1
        check("~50 trials", 45 <= len(T) <= 55, str(len(T)))
        check("10 repeats, 3 traps", kinds.get("repeat") == 10 and kinds.get("trap") == 3, str(kinds))
        gaps = sorted({t["gap"] for t in T if t["kind"] == "rung"})
        check("rung gaps 1,2,3,5 present", set(gaps) >= {1, 2, 3, 5}, str(gaps))
        check("ours-vs-rung pairs present", kinds.get("ours", 0) >= 10, str(kinds.get("ours")))
        uid = {t["uid"]: t for t in T}
        sw = all(uid[t["repeat_of_uid"]]["left"] == t["right"] and uid[t["repeat_of_uid"]]["right"] == t["left"]
                 and uid[t["repeat_of_uid"]]["framing"] == t["framing"] for t in T if t["kind"] == "repeat")
        check("repeats are the swapped order of their original", sw)
        dist = min(t["i"] - uid[t["repeat_of_uid"]]["i"] for t in T if t["kind"] == "repeat")
        check("repeats spaced >= %d trials after original" % REPEAT_MIN_DIST, dist >= REPEAT_MIN_DIST, str(dist))
        better_left = [truth_p(t["left"], t["right"]) == 1 for t in T if t["kind"] in ("rung", "knob")]
        ol = [t["left"] == "ours" for t in T if t["kind"] == "ours"]
        bal = abs(np.mean(better_left + ol) - 0.5)
        check("both orders across the session (better-left share ~0.5)", bal <= 0.15, "%.2f" % (0.5 + bal))
        toks = [t["token"] for t in T]
        js = open(os.path.join(site, "pairs.js")).read()
        leak = any(w in js for w in ("ours", "\"L1", "rung", "knob", "trap", "repeat", "synth"))
        check("pairs.js has no condition names / kinds", not leak)
        check("tokens unique, one image file each", len(set(toks)) == len(toks) and
              all(os.path.isfile(os.path.join(site, "img", tk + ".png")) for tk in toks))
        check("key kept outside site/", not os.path.exists(os.path.join(site, "key.json")))

        # hand-checked formulas
        check("soft agreement formula", abs(soft_agreement([1, 0, .5, .8], [1, 1, .5, .6]) -
                                            np.mean([1, 0, .5, .8 * .6 + .2 * .4])) < 1e-12)
        x = list("LLRRTLRL"); y = list("LRRRTLLL")
        po = 6 / 8; pe = (4 / 8 * 4 / 8) + (3 / 8 * 3 / 8) + (1 / 8 * 1 / 8)
        check("Cohen kappa vs hand value", abs(cohen_kappa(x, y) - (po - pe) / (1 - pe)) < 1e-12)
        check("kappa perfect = 1", cohen_kappa(x, x) == 1.0)
        a = [1, 2, 3, 4, 5]; b = [1, 3, 2, 4, 5]
        conc, disc = 9, 1
        check("Kendall tau vs hand value", abs(kendall_tau(a, b) - (conc - disc) / 10) < 1e-12)
        bt = bt_fit([("x", "y", 1)] * 30 + [("x", "y", 0)] * 10, ridge=1e-6)
        check("BT recovers log-odds log(3)", abs((bt["x"] - bt["y"]) - math.log(3)) < 0.01, "%.3f" % (bt["x"] - bt["y"]))

        quality = {"L%d" % k: float(k) for k in range(N_RUNGS)}
        quality["ours"] = 6.3
        for c in key["sources"]:
            if knob_of(c):
                quality[c] = 7.0 + 3.0 * knob_of(c)[1]

        # 1) perfect human, J3 = truth
        perfect = simulate_choices(key, quality, alpha=1e6, rng=np.random.default_rng(1))
        j3p = simulate_j3(key, quality, 1e6, np.random.default_rng(2))
        r = score(perfect, key, j3p)
        check("perfect: traps pass, not rejected", r["traps"]["pass"] and not r["rejected"])
        check("perfect: self-agreement 1", r["repeats"]["soft"] == 1.0 and r["repeats"]["exact"] == 1.0)
        check("perfect: ladder tau 1, all gaps accuracy 1",
              abs(r["human_ladder"]["kendall_tau_vs_truth"] - 1) < 1e-9 and
              all(v["acc"] == 1 for v in r["human_ladder"]["accuracy_by_gap"].values()))
        check("perfect: knob-pair accuracy 1", r["human_ladder"]["knob_accuracy"] == 1.0,
              _f(r["human_ladder"]["knob_accuracy"]))
        S = r["human_ladder"]["ours_position"]
        check("perfect: ours position brackets 6.3 (between L6 and L7)", 6 <= S <= 7, _f(S, 2))
        h = r["human_vs_j3"]
        check("perfect: agreement 1, kappa 1, tau 1, PASS",
              h["agreement"] == 1 and h["cohen_kappa"] == 1 and h["kendall_tau"] == 1 and h["kendall_tau_rankings"] > 0.9
              and r["acceptance"]["status"] == "PASS", "%s %s %s" % (_f(h["agreement"]), _f(h["cohen_kappa"]),
                                                                    r["acceptance"]["status"]))
        check("perfect: unique pairs all matched by J3", h["n_pairs"] == len({(t["left"], t["right"], t["framing"])
                                                                              for t in T if t["kind"] not in ("repeat", "trap")}))

        # 2) always-left human: repeats swapped -> self-agreement 0; traps oriented both ways -> rejected
        r = score(simulate_choices(key, quality, 1, always="L"), key, j3p)
        check("always-left: self-agreement 0", r["repeats"]["soft"] == 0.0)
        check("always-left: rejected by traps", r["rejected"] and r["acceptance"]["status"] == "REJECTED")
        check("always-left: left rate 1", r["left_rate"] == 1.0)
        # 3) all ties: tie flag, trap fail
        r = score(simulate_choices(key, quality, 1, always="T"), key, j3p)
        check("all-tie: tie flag + rejected + self-agreement 0.5",
              any("tie rate" in f for f in r["flags"]) and r["rejected"] and r["repeats"]["soft"] == 0.5)

        # 4) Monte Carlo: noisy human with known alpha on a big session -> slope, position, self-agreement, agreement
        rngm = np.random.default_rng(11)
        taus = []
        sa_sim, ag_sim, slopes, Ss, kap_rand = [], [], [], [], []
        alpha_h, alpha_j = 0.8, 0.6
        sig = lambda d: 1 / (1 + math.exp(-d))
        for it in range(60):
            rr = rngm.integers(1 << 30)
            ch = simulate_choices(key, quality, alpha_h, rng=np.random.default_rng(rr))
            j3 = simulate_j3(key, quality, alpha_j, np.random.default_rng(rr + 1))
            # traps can fail at random under noise; score anyway (stats are computed regardless of rejection)
            r = score(ch, key, j3)
            sa_sim.append(r["repeats"]["soft"])
            taus.append(r["human_ladder"]["kendall_tau_vs_truth"])
            slopes.append(r["human_ladder"]["slope_per_rung"])
            if r["human_ladder"]["ours_position"] is not None:
                Ss.append(r["human_ladder"]["ours_position"])
            ag_sim.append(r["human_vs_j3"]["agreement"])
            rc = score(simulate_choices(key, quality, 0.0, rng=np.random.default_rng(rr + 2)), key,
                       simulate_j3(key, quality, 0.0, np.random.default_rng(rr + 3)))
            kap_rand.append(rc["human_vs_j3"]["cohen_kappa"])
        # analytic expectations from the generating model
        exp_sa = np.mean([(lambda p: p * p + (1 - p) * (1 - p))(sig(alpha_h * (quality[t["left"]] - quality[t["right"]])))
                          for t in T if t["kind"] == "repeat"])
        # J3 two-order mean: p_j = mean of two independent draws -> E[p_j] = sig(alpha_j d); human q likewise averaged
        # over its showings; independence -> E[pq + (1-p)(1-q)] = E[p]E[q] + (1-E[p])(1-E[q]) per pair.
        exp_ag = []
        seen = set()
        for t in T:
            if t["kind"] in ("repeat", "trap"):
                continue
            d = quality[t["left"]] - quality[t["right"]]
            ph, pj = sig(alpha_h * d), sig(alpha_j * d)
            exp_ag.append(ph * pj + (1 - ph) * (1 - pj))
        exp_ag = float(np.mean(exp_ag))
        check("MC self-agreement matches analytic E[p^2+(1-p)^2]", abs(np.mean(sa_sim) - exp_sa) < 0.04,
              "%.3f vs %.3f" % (np.mean(sa_sim), exp_sa))
        check("MC human-J3 agreement matches analytic", abs(np.mean(ag_sim) - exp_ag) < 0.03,
              "%.3f vs %.3f" % (np.mean(ag_sim), exp_ag))
        check("MC slope recovers alpha %.1f (+-25%%)" % alpha_h, abs(np.median(slopes) - alpha_h) < 0.25 * alpha_h,
              "%.3f" % np.median(slopes))
        check("MC ours position recovers 6.3 (+-0.6)", abs(np.median(Ss) - 6.3) < 0.6, "%.2f" % np.median(Ss))
        exp_tau = np.mean([2 * sig(alpha_h * abs(rung_of(t["left"]) - rung_of(t["right"]))) - 1 for t in T
                           if rung_of(t["left"]) is not None and rung_of(t["right"]) is not None])
        check("MC ladder tau matches analytic E[2 sigmoid(a gap) - 1]", abs(np.mean(taus) - exp_tau) < 0.04,
              "%.3f vs %.3f" % (np.mean(taus), exp_tau))
        check("MC random human vs random J3: kappa ~ 0", abs(np.mean(kap_rand)) < 0.08, "%.3f" % np.mean(kap_rand))

        # 5) J3 loader: verdicts relative to shown order, framing fallback, BT-model fallback
        recs = []
        _walk_verdicts([{"left": "ladder/hydrant/L3", "right": "ours", "order": "ba", "verdict": "[[A]]"},
                        {"a": "rung_07", "b": "L2", "judgment": "[[C]]"},
                        {"item_a": "ours", "item_b": "L5", "p_a": 0.25}], recs)
        check("loader normalises names + orders", recs[0] == {"a": "L3", "b": "ours", "framing": None, "p": 0.0}
              and recs[1]["a"] == "L7" and recs[1]["p"] == 0.5 and recs[2]["p"] == 0.25, str(recs))
        p, how = j3_p_for("ours", "L3", "whole", recs, None)
        check("j3_p_for flips orientation, any-framing fallback", p == 1.0 and how == "verdict_anyframe")
        p, how = j3_p_for("ours", "L9", "whole", [], {"ours": 6.0, "L9": 9.0})
        check("j3_p_for BT-model fallback", abs(p - sig(-3)) < 1e-12 and how == "bt_model")
        # 5b) lane pairwise's real verdict layout: make a pair round on the synthetic tree, answer it perfectly
        try:
            from pathlib import Path
            from assetgen.judge.pairwise.make import make_round
            sroot = os.path.join(out, "synthetic")
            pk = make_round("hydrant", 0, base="synth_hydrant", panel=96, seed=3, out_root=Path(sroot), log=lambda *a: None)
            rdir = os.path.join(sroot, "hydrant", "round_0")
            dd = [{"where": "x", "what": "y"}] * 3
            for st in pk["sets"]:
                pv = {}
                for img, m in pk["images"].items():
                    if m["set"] != st:
                        continue
                    d = quality[norm_cond(m["left"])] - quality[norm_cond(m["right"])]
                    pv[img] = {"analysis": "a", "tell": "t", "left_defects": dd, "right_defects": dd,
                               "judgment": "[[A]]" if d > 0 else ("[[B]]" if d < 0 else "[[C]]")}
                json.dump({"set": st, "pairs": pv}, open(os.path.join(rdir, "verdict_%s.json" % st), "w"))
            recs, stg, used = load_j3("hydrant", 0, out=os.path.join(tmp, "nowhere"), root=sroot)
            nexp = sum(1 for m in pk["images"].values() if pk["groups"][m["group"]]["kind"] != "rep")
            check("pairwise verdict files load (all non-rep images)", len(recs) == nexp and bool(used),
                  "%d/%d" % (len(recs), nexp))
            fr_ok = all(r["framing"] in key["sources"]["ours"] for r in recs)
            check("pairwise framings map onto calib framings", fr_ok)
            r = score(perfect, key, recs)
            check("perfect human vs perfect pairwise J3: PASS, agreement 1",
                  r["acceptance"]["status"] == "PASS" and r["human_vs_j3"]["agreement"] == 1.0,
                  "%s %s n=%d" % (r["acceptance"]["status"], _f(r["human_vs_j3"]["agreement"]), r["n"]))
        except ImportError:
            print("  (lane pairwise not importable: layout test skipped)")
        # 5c) calib's own critic set: both orders of every unique pair, perfect critic -> PASS on all pairs
        rq = json.load(open(os.path.join(out, "j3_request.json")))
        nu = len({(t["left"], t["right"], t["framing"]) for t in T if t["kind"] != "repeat"})
        check("j3_set has both orders of every unique pair", len(rq["images"]) == 2 * nu and
              len(os.listdir(os.path.join(out, "j3_set"))) == 2 * nu + 1, "%d / %d" % (len(rq["images"]), 2 * nu))
        dd = [{"where": "x", "what": "y"}] * 3
        pv = {tok: {"analysis": "a", "tell": "t", "left_defects": dd, "right_defects": dd,
                    "judgment": "[[A]]" if quality[m["left"]] > quality[m["right"]] else "[[B]]"}
              for tok, m in rq["images"].items()}
        json.dump({"set": rq["set"], "pairs": pv}, open(os.path.join(out, "j3_set", "verdict.json"), "w"))
        recs, _, used = load_j3("hydrant", 0, out=out, root=os.path.join(tmp, "none"))
        r = score(perfect, key, recs, None, used)
        check("j3_set verdict -> every non-trap pair matched, PASS",
              r["n"] == nu - 3 and r["acceptance"]["status"] == "PASS", "n=%d" % r["n"])
        # 6) session mismatch refused
        try:
            score({"session": "nope", "choices": []}, key)
            check("session mismatch refused", False)
        except ValueError:
            check("session mismatch refused", True)
        # 7) result.md renders
        md = result_md(score(perfect, key, j3p))
        check("result.md renders with verdict line", "**Verdict: PASS**" in md)
        # 8) the page file exists and references pairs.js
        pg = os.path.join(SITE, "index.html")
        check("site/calibrate/index.html loads pairs.js", os.path.isfile(pg) and "pairs.js" in open(pg).read())
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("calib selftest: %s (%d failed)" % ("PASS" if not fails else "FAIL", len(fails)))
    return not fails


# -------------------------------------------------------------------------------------------------------- main
def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m assetgen.judge.calib")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--asset", default="hydrant")
    b.add_argument("--round", type=int, default=0)
    b.add_argument("--base", default=None)
    b.add_argument("--seed", type=int, default=None)
    g = b.add_mutually_exclusive_group()
    g.add_argument("--synthetic", action="store_true", help="force synthetic placeholder renders")
    g.add_argument("--real", action="store_true", help="require real bench renders")
    s = sub.add_parser("score")
    s.add_argument("choices")
    s.add_argument("--j3", default=None, help="J3 verdict file (default: calib/j3_verdicts.json + round dir)")
    sub.add_parser("selftest")
    a = ap.parse_args(argv)
    if a.cmd == "build":
        if a.real:
            ok, _, _ = real_ready(a.asset, a.round, a.base)
            if not ok:
                raise SystemExit("real renders missing: need %s and >= 6 ladder rungs"
                                 % os.path.join(OUT_JUDGE, a.asset, "round_%d" % a.round))
        build(a.asset, a.round, a.base, True if a.synthetic else (False if a.real else None), a.seed)
    elif a.cmd == "score":
        cmd_score(a.choices, a.j3)
    else:
        sys.exit(0 if selftest() else 1)


if __name__ == "__main__":
    main()
