"""Build every C6 prop GLB into godot/assets/gen/props/.

Usage (Git Bash, from repo root):
  "/c/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b --factory-startup \
      --python assetgen/src/props/build.py -- [--only cone,guardrail_4m] [--out DIR] [--masks-default]

C22 wear masks + bevel per asset (wear_policy.resolve): builder attribute `fn.masks` / `fn.bevel` (set them in your
builder file, next to BUILDERS) > spec row `masks=` / `bevel=` > with `--masks-default` (or env G2_MASKS_DEFAULT=1)
the policy default (preset by dominant surface, bevel within the run_tests.gd tris budget, px by size) > none.
"""
import importlib
import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from lib import bl, clear_scene, export  # noqa: E402
from specs import SPECS  # noqa: E402
import wear_policy  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "godot", "assets", "gen", "props")


# Builder modules are discovered: every module in this folder that defines BUILDERS (props + propsb lanes can add
# new modules without touching this file). Infra modules are skipped.
INFRA = {"lib", "build", "specs", "specs_props", "check_props", "render_props", "wear_policy"}
MODULES = sorted(f[:-3] for f in os.listdir(HERE) if f.endswith(".py") and f[:-3] not in INFRA
                 and "BUILDERS = {" in open(os.path.join(HERE, f), encoding="utf-8").read())


MODULE_OF = {}


def builders():
    b = {}
    for mod in MODULES:
        m = importlib.import_module(mod)
        for k, v in getattr(m, "BUILDERS", {}).items():
            if k in b:
                raise ValueError(f"builder '{k}' defined twice ({mod})")
            b[k] = v
            MODULE_OF[k] = mod
    return b


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    only, out = None, OUT
    i = 0
    while i < len(argv):
        if argv[i] == "--only":
            only = set(argv[i + 1].split(",")); i += 1
        elif argv[i] == "--out":
            out = os.path.abspath(argv[i + 1]); i += 1
        i += 1
    b = builders()
    missing = [n for n in SPECS if n not in b]
    if missing:
        print(f"[build] WARNING no builder for {missing}")
    failed = []
    for name in SPECS:
        if name not in b or (only and name not in only):
            continue
        try:
            clear_scene()
            objs, _ = b[name]()
            tris = 0
            for ob in objs:
                if ob.type == "MESH" and not ob.name.endswith("-convcolonly"):
                    ob.data.calc_loop_triangles()
                    tris += len(ob.data.loop_triangles)
            sp = SPECS[name]
            path = os.path.join(out, name + ".glb")
            extra = ""
            if sp.get("matlib"):  # C12: flat colours -> kit_atlas, emissive / transparent / keep stay named
                keep = tuple(sp.get("keep", ()))
                vis = [o for o in objs if o.type == "MESH" and not o.name.endswith("-convcolonly")]
                masks, bevel = wear_policy.resolve(   # C22: fn.masks/fn.bevel > spec row > --masks-default policy
                    b[name], sp, argv, vis, keep, wear_policy.budget("props", name, sp["tris"]),
                    MODULE_OF.get(name), name=name)
                st = bl.convert(keep=keep, masks=masks, bevel=bevel)
                bl.export(path)
                tris = 0
                for ob in vis:   # after the C22 bevel
                    ob.data.calc_loop_triangles()
                    tris += len(ob.data.loop_triangles)
                if masks:
                    extra = f" masks={masks.get('preset') if isinstance(masks, dict) else masks}"
                    if tris > wear_policy.budget("props", name, sp["tris"]):
                        print(f"[build] WARNING {name}: {tris} tris > gate 4 budget after bevel")
                mats = sorted({m.name for ob in objs if ob.type == "MESH" and not ob.name.endswith("-convcolonly")
                               for m in ob.data.materials if m})
                extra += f" c12={st} mats={mats}"
            else:
                export(path)
            print(f"[build] {name:<24} tris={tris:5d}/{sp['tris']} objs={[o.name for o in objs]}{extra}")
        except Exception as e:  # keep building the rest
            failed.append(name)
            print(f"[build] ERROR {name}: {e!r}")
            traceback.print_exc()
    print(f"[build] done, failed={failed}")
    sys.stdout.flush()
    os._exit(1 if failed else 0)


main()
