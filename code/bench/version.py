"""C23 bench version: the render settings and bench_hash() = sha1(render code files + settings + Blender version).

bench_hash identifies the INSTRUMENT (how images are made), not the inputs: the asset's GLB / masks, the library
textures (matlib) and reference files are recorded separately in each bench.json (`inputs`). Two renders with equal
bench_hash and equal inputs are comparable (and bit-stable: assetgen/bench/check.py). Pairwise scoring must refuse to
compare renders whose bench_hash differs (C23 bench rules); re-render the stored GLB instead.
Plain Python (no bpy): importable by gates (harness/gates/*.py) and the judge.
"""
from __future__ import annotations

import functools
import hashlib
import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BLENDER = os.environ.get("BLENDER", r"C:\Program Files\Blender Foundation\Blender 5.1\blender.exe")
# every file whose code decides a pixel: driver, Blender side, this file, and the C22 preview of the Godot shaders
CODE_FILES = ("assetgen/bench/render.py", "assetgen/bench/bl_bench.py", "assetgen/bench/version.py",
              "assetgen/render/render_views.py")

SETTINGS = {
    "engine": "BLENDER_EEVEE",            # Eevee, raytracing off (screen-space tracing differs per asset/framing)
    "raytracing": False,
    "samples": 64,                        # TAA samples, RGB
    "normal_samples": 16,                 # TAA samples, normal + coverage pass
    "shadow_rays": 2, "shadow_steps": 6,
    "view_transform": "AgX",              # every RGB image; look None, exposure 0, gamma 1 (game: AgX)
    "ambient": 0.42,                      # uniform grey world = soft ambient
    "key_energy": 3.0, "key_angle_deg": 3.0,
    "key_off_deg": 65.0,                  # key sun 65 deg off each camera's axis, from its upper-left (raking)
    "ground": 0.2,
    "res": 1024,                          # whole.png, far.png
    "whole_az": 35.0, "whole_el": 24.0,   # 3/4 view, 50 mm, object fills 90 %
    "far_m": 20.0, "far_eye_m": 1.7, "far_vfov": 62.0,   # godot/actors/player/player.tscn fov 62 (vertical)
    "crop_res": 512,                      # crops: orthographic, fixed physical width
    "crop_m_small": 0.25, "crop_small_below_m": 1.5,     # 0.25 m crops for objects < 1.5 m, scaled with size above
    "crop_views": {"front": [0.0, 0.0], "back": [180.0, 0.0], "left": [-90.0, 0.0], "right": [90.0, 0.0],
                   "top34": [35.0, 55.0], "low34": [215.0, 8.0]},   # [azimuth from -Y toward +X, elevation] deg
    "crop_stride": 0.5,                   # grid stride = 0.5 x crop width (overlapping: no object straddles every cell)
    "min_cover": 0.40,                    # keep a crop only if > 40 % of its pixels hit the object
    "cover_rays": 16,                     # 16 x 16 ray casts per candidate crop (placement only)
    "swatch_res": 1024, "swatch_rake_deg": 60.0,         # swatch: 1 m plane, head-on ortho; key along view / 60 deg
    # J2 ladder v2 (2026-12-18): v1 (albedo /16 at L0, no albedo-detail knob) spanned too little: critics could not
    # order rungs 2 apart. v2: L0 = placeholder (albedo = its 1/64 low-pass = local mean colour, normal 0, roughness
    # flat at its mean, flat-shaded, wear masks flat); geometric albedo divisors to 64; rung parameter t_k eased so
    # DISTS(L_k, L10) on the crops falls evenly (calibration table: swarm/journal/bench.md "ladder v2").
    "ladder_version": 2,
    "knobs": {"albedo": [1, 1.189, 1.414, 2, 2.828, 4, 5.657, 8, 16, 32, 64],
              "detail": [1, 0.75, 0.5, 0.25, 0],    # albedo lerped to its low-pass (1/detail_lowpass_div): 0 = flat
              "normal": [1, 0.75, 0.5, 0.25, 0], "rough": [1, 0.75, 0.5, 0.25, 0],
              "edge": [1, 0.75, 0.5, 0.25, 0], "wear": [1, 0.75, 0.5, 0.25, 0]},
    "albedo_max_div": 64,
    "detail_lowpass_div": 64,
    "rungs": 11,                          # L0..L10: every knob at t_k (albedo divisor 64^(1-t_k), others = t_k)
    "rung_t": [0.0, 0.299, 0.375, 0.454, 0.53, 0.599, 0.66, 0.723, 0.788, 0.872, 1.0],
    "seed": 0,                            # no random numbers are drawn anywhere; recorded for the record
}


def crop_width(max_dim_m: float, s: dict = SETTINGS) -> float:
    """fixed physical crop width: 0.25 m below 1.5 m, then proportional to the object's largest dimension"""
    return round(s["crop_m_small"] * max(1.0, max_dim_m / s["crop_small_below_m"]), 4)


@functools.lru_cache(maxsize=4)
def blender_version(exe: str = BLENDER) -> str:
    try:
        out = subprocess.run([exe, "--version"], capture_output=True, text=True, timeout=60).stdout
        return out.strip().splitlines()[0].strip()
    except (OSError, subprocess.SubprocessError, IndexError):
        return "unknown"


def code_sha1() -> str:
    h = hashlib.sha1()
    for rel in CODE_FILES:
        h.update(rel.encode())
        h.update((ROOT / rel).read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()


def bench_hash(settings: dict | None = None, exe: str = BLENDER) -> str:
    s = SETTINGS if settings is None else settings
    h = hashlib.sha1()
    h.update(code_sha1().encode())
    h.update(json.dumps(s, sort_keys=True).encode())
    h.update(blender_version(exe).encode())
    return h.hexdigest()


def file_sha1(p: Path) -> str:
    h = hashlib.sha1()
    with open(p, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def tree_sha1(paths) -> str:
    """sha1 over (name, content sha1) of files, sorted: library textures, reference folders"""
    h = hashlib.sha1()
    for p in sorted(Path(x) for x in paths):
        h.update(p.name.encode())
        h.update(file_sha1(p).encode())
    return h.hexdigest()


if __name__ == "__main__":
    print(bench_hash())
