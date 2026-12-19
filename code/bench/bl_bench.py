"""C23 bench, Blender side (run by assetgen/bench/render.py: blender -b --factory-startup --python bl_bench.py -- --job j.json).

One process = one base (our GLB, a reference glTF/GLB, or a 1 m material swatch) rendered under any number of knob
configs (J2 ladder rungs). Everything a config changes is undone before the next one, so every config renders the
same scene with only the knobs different.

Studio (identical for ours, references and swatches; values in render.SETTINGS, hashed into bench_hash):
  Eevee, raytracing OFF (Eevee's tracing is screen-space: what reflects depends on what else is on screen, so two
  assets would not get the same light: code_bench.md risk 3), shadows on, fixed TAA samples, dither 0 (bit-stable
  8-bit PNGs). View transform AgX / look None / exposure 0 for every RGB image (= the game's tonemapper,
  godot/world/fx/atmosphere.gd); normal passes use Raw. Soft ambient = uniform grey world; ONE raking key sun placed
  relative to each camera (from upper-left, 65 deg off the view axis), so every crop of every side gets the same
  grazing light. Grey ground at z = 0. No text, no checker.
  Treat-alike rules for references (so ours and a reference differ only in the asset): imported lights / cameras
  removed, metallic x 0.6 (the C22 preview of ours does the same: no environment to reflect), transmission glass ->
  alpha-blended glass (alpha = 1 - 0.78 x transmission, like ours' glass_alpha .22), never raytraced refraction.

Knobs (J2, paper_vistexres / paper_textured-mesh-qa), all applied to the built material node trees, so the same code
degrades ours and references:
  detail  k: every albedo image lerped toward its low-pass (1/64 box + bilinear up) by k; 0 = local mean colour
  albedo  resolution divisor d: every albedo image (anything upstream of Base Color that is not a data map) is
          box-downsampled to size/d and upsampled back to size (Blender ImBuf scale, in memory, never re-encoded)
  normal  strength k: shading normal = normalize(base + k (N_material - N_smooth))
  rough   variance k: roughness channel (G of ORM / metal-rough packs, all of a pure roughness map) lerped to its mean
  edge    softness k: base = normalize(mix(face normal, smooth normal, k)); 0 = faceted, no rounded / bevelled read
  wear    contrast k (ours, C22 masked assets): every channel of <glb>_masks.png lerped toward its mean over used texels
"""
from __future__ import annotations

import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SUFFIX = re.compile(r"\.\d{3}$")
DATA_IMG = re.compile(r"(macro|wear_noise|_masks|normal|nor_gl|nor_dx|_orm|orm\.|rough|metal|grime|_ao|height|disp)",
                      re.I)


def _load_render_views():
    """assetgen/render/render_views.py as a module (it has no __main__ guard: its trailing main() is stripped). The C22
    preview of the Godot shaders is used as-is, never copied."""
    import types
    p = os.path.join(ROOT, "assetgen", "render", "render_views.py")
    src = open(p, encoding="utf-8").read()
    src = re.sub(r"^main\(\)\s*$", "", src, flags=re.M)
    m = types.ModuleType("render_views")
    m.__file__ = p
    sys.modules["render_views"] = m
    exec(compile(src, p, "exec"), m.__dict__)
    return m


def main(job_path):
    import bpy
    import numpy as np
    from mathutils import Vector

    job = json.load(open(job_path, encoding="utf-8"))
    S = job["settings"]
    sc = bpy.context.scene

    # ------------------------------------------------------------------ studio
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    rv = _load_render_views()
    sc.render.engine = "BLENDER_EEVEE"
    ee = sc.eevee
    ee.use_raytracing = False
    ee.use_shadows = True
    ee.shadow_ray_count = S["shadow_rays"]
    ee.shadow_step_count = S["shadow_steps"]
    ee.use_fast_gi = False
    sc.render.resolution_percentage = 100
    sc.render.dither_intensity = 0.0
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_depth = "8"
    sc.render.use_stamp = False
    sc.render.filter_size = 1.5
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.0
    sc.view_settings.gamma = 1.0
    w = bpy.data.worlds.new("bench_studio")
    sc.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (*([S["ambient"]] * 3), 1)
    bg.inputs["Strength"].default_value = 1.0
    key = bpy.data.lights.new("key", "SUN")
    key.energy = S["key_energy"]
    key.angle = math.radians(S["key_angle_deg"])
    key.shadow_maximum_resolution = 0.0001
    key.shadow_filter_radius = 1.5
    ee.shadow_pool_size = "1024"
    ko = bpy.data.objects.new("key", key)
    sc.collection.objects.link(ko)
    cam = bpy.data.objects.new("_cam", bpy.data.cameras.new("_cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.clip_start = 0.01
    cam.data.clip_end = 3000
    swatch = job.get("swatch")
    ground = fig = None
    if not swatch:
        gm = bpy.data.materials.new("_bench_ground")
        gb = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        gb.inputs["Base Color"].default_value = (*([S["ground"]] * 3), 1)
        gb.inputs["Roughness"].default_value = 0.95
        bpy.ops.mesh.primitive_plane_add(size=800, location=(0, 0, 0))
        ground = bpy.context.active_object
        ground.name = "_ground"
        ground.data.materials.append(gm)
        fig = rv.mannequin()
        fig.hide_render = True
        fig.location = (1.0e4, 1.0e4, 0.0)   # parked far away: crop-placement rays must never hit it
        for o in [fig] + list(fig.children_recursive):
            o.visible_shadow = False   # the scale figure never shadows the asset
    rv.emission_glow(sc)   # bloom of the emission pass only (same as the review sheets)

    def key_for(fwd, up_hint=Vector((0, 0, 1)), off_deg=None, side=(-0.7071, 0.7071)):
        """key sun from camera upper-left, `off_deg` off the view axis (raking on surfaces facing the camera)"""
        off = math.radians(S["key_off_deg"] if off_deg is None else off_deg)
        fwd = fwd.normalized()
        right = fwd.cross(up_hint)
        if right.length < 1e-4:
            right = fwd.cross(Vector((0, 1, 0)))
        right.normalize()
        up = right.cross(fwd).normalized()
        L = (-fwd) * math.cos(off) + (right * side[0] + up * side[1]) * math.sin(off)
        ko.rotation_euler = L.normalized().to_track_quat("Z", "Y").to_euler()

    # ------------------------------------------------------------------ load the base
    objs, meshes, kind = set(), [], None
    base = job["base"]
    if swatch:
        kind = "swatch"
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, 0, 0))
        pl = bpy.context.active_object
        pl.name = "_swatch"
        me = pl.data
        uv = me.uv_layers.active.data
        for poly in me.polygons:   # UV = metres (0..1 on the 1 m plane): the library's mesh-UV convention
            for li in poly.loop_indices:
                v = me.vertices[me.loops[li].vertex_index].co
                uv[li].uv = (v.x + 0.5, v.y + 0.5)
        ca = me.color_attributes.new("Color", "BYTE_COLOR", "CORNER")
        tint = swatch.get("tint_srgb") or [1.0, 1.0, 1.0]
        for d in ca.data:
            d.color_srgb = (*tint, 0.0)
        me.color_attributes.render_color_index = 0
        if swatch["kind"] == "surf":
            v = swatch["variant"]
            if v in rv.MAN["variants"] and swatch.get("neutral"):
                rv.MAN["variants"][v] = {k: x for k, x in rv.MAN["variants"][v].items() if k != "tint"}
            mat = rv.library_material("surf_" + v, None, None)
            if mat is None:
                raise SystemExit(f"no library variant surf_{v}")
        else:
            mat = _ref_swatch_material(bpy, swatch)
        me.materials.append(mat)
        meshes = [pl]
        objs = {pl.name}
    elif base["kind"] == "ours":
        kind = "ours"
        new, meshes, _ = rv.import_glb(base["path"])
        rv.prepare_materials(meshes, base["path"])
        for o in new:   # lights, cameras, colliders (*colonly, hidden in render): out, or rays would hit them
            if o.type in ("LIGHT", "CAMERA") or (o.type == "MESH" and o not in meshes):
                bpy.data.objects.remove(o, do_unlink=True)
    else:
        kind = "ref"
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=base["path"])
        new = [o for o in bpy.data.objects if o not in before]
        keep = base.get("keep")
        for o in new:
            nm = SUFFIX.sub("", o.name)
            if o.type in ("LIGHT", "CAMERA") or (o.type == "MESH" and (o.hide_render or nm.endswith("colonly") or
                                                                    (keep and not re.search(keep, nm)))):
                bpy.data.objects.remove(o, do_unlink=True)
        meshes = [o for o in bpy.data.objects if o.type == "MESH" and o not in (ground, fig) and
                  not o.name.startswith("_")]
        for m in {s.material for o in meshes for s in o.material_slots if s.material}:
            _treat_ref_material(m)
    if not swatch:
        # one root: yaw, real-size scale, ground (min z = 0), centre in XY
        root = bpy.data.objects.new("_root", None)
        sc.collection.objects.link(root)
        for o in list(bpy.data.objects):
            if o.parent is None and o not in (root, ground, fig, cam, ko) and not o.name.startswith("_") and \
                    o.type in ("MESH", "EMPTY", "ARMATURE"):
                o.parent = root
        root.rotation_euler = (0, 0, math.radians(base.get("yaw_deg") or 0.0))
        bpy.context.view_layer.update()
        P, _ = rv.gather_points(meshes)
        if base.get("real_size_m"):
            s = base["real_size_m"] / max(float(P[:, 2].max() - P[:, 2].min()), 1e-4)
            root.scale = (s, s, s)
            bpy.context.view_layer.update()
            P, _ = rv.gather_points(meshes)
        lo, hi = P.min(0), P.max(0)
        root.location = Vector((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2])) + root.location
        bpy.context.view_layer.update()
        objs = {o.name for o in meshes}
    P, tris = rv.gather_points(meshes)
    lo, hi = P.min(0), P.max(0)
    size = (hi - lo)

    # ------------------------------------------------------------------ instrument materials (knob hooks + passes)
    mats = sorted({s.material for o in meshes for s in o.material_slots if s.material}, key=lambda m: m.name)
    hooks = [_instrument(bpy, m) for m in mats]
    img_roles = _image_roles(bpy, mats, kind)

    # ------------------------------------------------------------------ knobs
    made = []

    def apply_knobs(kn):
        for h in hooks:
            h["ns"].outputs[0].default_value = float(kn.get("normal", 1.0))
            h["edge"].outputs[0].default_value = float(kn.get("edge", 1.0))
        swap = {}
        d = float(kn.get("albedo", 1.0))
        dt = float(kn.get("detail", 1.0))
        if d > 1.0001 or dt < 0.9999:
            for im in img_roles["albedo"]:
                c = im.copy()
                c.name = "_k_" + im.name
                W, H = im.size[:]
                if d > 1.0001:
                    c.scale(max(1, int(round(W / d))), max(1, int(round(H / d))))
                    c.scale(W, H)
                if dt < 0.9999:   # detail: lerp toward the low-pass (box 1/64 + bilinear up) = local mean colour
                    lp = im.copy()
                    q = float(S["detail_lowpass_div"])
                    lp.scale(max(1, int(round(W / q))), max(1, int(round(H / q))))
                    lp.scale(W, H)
                    a = np.empty(W * H * 4, np.float32)
                    b = np.empty(W * H * 4, np.float32)
                    c.pixels.foreach_get(a)
                    lp.pixels.foreach_get(b)
                    c.pixels.foreach_set(b + (a - b) * dt)
                    c.update()
                    bpy.data.images.remove(lp)
                swap[im.name] = c
        r = float(kn.get("rough", 1.0))
        if r < 0.9999:
            for im, chans in img_roles["rough"]:
                c = im.copy()
                c.name = "_k_" + im.name
                a = np.empty(im.size[0] * im.size[1] * 4, np.float32)
                im.pixels.foreach_get(a)
                a = a.reshape(-1, 4)
                for ch in chans:
                    mu = float(a[:, ch].mean())
                    a[:, ch] = mu + (a[:, ch] - mu) * r
                c.pixels.foreach_set(a.ravel())
                c.update()
                swap[im.name] = c
        wk = float(kn.get("wear", 1.0))
        if wk < 0.9999:
            for im in img_roles["mask"]:
                c = im.copy()
                c.name = "_k_" + im.name
                a = np.empty(im.size[0] * im.size[1] * 4, np.float32)
                im.pixels.foreach_get(a)
                a = a.reshape(-1, 4)
                used = a.max(1) > 1e-3
                if used.any():
                    mu = a[used].mean(0)
                    a[used] = mu + (a[used] - mu) * wk
                c.pixels.foreach_set(a.ravel())
                c.update()
                swap[im.name] = c
        for m in mats:
            for n in m.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image is not None and n.image.name in swap:
                    n["_orig"] = n.image.name
                    n.image = swap[n.image.name]
        made[:] = list(swap.values())

    def reset_knobs():
        for m in mats:
            for n in m.node_tree.nodes:
                if n.type == "TEX_IMAGE" and "_orig" in n:
                    n.image = bpy.data.images[n["_orig"]]
                    del n["_orig"]
        for c in made:
            bpy.data.images.remove(c)
        made.clear()

    # ------------------------------------------------------------------ passes
    def set_pass(normal):
        for h in hooks:
            out = h["out"]
            for l in list(out.inputs["Surface"].links):
                h["nt"].links.remove(l)
            h["nt"].links.new(h["emit"].outputs[0] if normal else h["surface_src"], out.inputs["Surface"])
        sc.render.film_transparent = normal
        sc.render.use_compositing = not normal
        sc.view_settings.view_transform = "Raw" if normal else S["view_transform"]
        ee.taa_render_samples = S["normal_samples"] if normal else S["samples"]
        if ground is not None:
            ground.hide_render = normal
        sc.render.image_settings.color_mode = "RGBA" if normal else "RGB"

    def render(path, normal_too=True):
        set_pass(False)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        if normal_too:
            set_pass(True)
            sc.render.filepath = path[:-4] + "_nraw.png"
            bpy.ops.render.render(write_still=True)
            set_pass(False)

    # ------------------------------------------------------------------ cameras
    def persp(lens=50.0):
        cam.data.type = "PERSP"
        cam.data.sensor_fit = "AUTO"
        cam.data.lens, cam.data.sensor_width = lens, 36.0

    def dirv(az, el):
        a, e = math.radians(az), math.radians(el)
        return Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))

    def look(dv, target, dist):
        cam.location = Vector(target) + dv.normalized() * dist
        cam.rotation_euler = (-dv).to_track_quat("-Z", "Y").to_euler()
        key_for(-dv)

    def fit_whole(fill=0.9):
        persp()
        d34 = dirv(S["whole_az"], S["whole_el"])
        t = 18.0 / 50.0 * fill
        fwd = -d34
        right = fwd.cross(Vector((0, 0, 1))).normalized()
        up = right.cross(fwd).normalized()
        R, U, F = (np.array(v) for v in (right, up, fwd))
        aim = (lo + hi) / 2
        D = 1.0
        for _ in range(3):
            lo_d, hi_d = 0.05, 5000.0
            for _ in range(60):
                D = (lo_d + hi_d) / 2
                rel = P - (aim + np.array(d34) * D)
                z = rel @ F
                if (z <= 0.01).any():
                    lo_d = D
                    continue
                m = max(np.abs(rel @ R / z).max(), np.abs(rel @ U / z).max())
                lo_d, hi_d = (D, hi_d) if m > t else (lo_d, D)
            rel = P - (aim + np.array(d34) * D)
            z = rel @ F
            xs, ys = rel @ R / z, rel @ U / z
            aim = aim + R * (xs.max() + xs.min()) / 2 * D + U * (ys.max() + ys.min()) / 2 * D
        look(d34, aim, D)

    def shoot_far():
        d34 = dirv(S["whole_az"], 0.0)
        h34 = Vector((d34.x, d34.y, 0)).normalized()
        ctr = Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2))
        right = (-h34).cross(Vector((0, 0, 1))).normalized()
        rel = P - np.array(ctr)
        fig.location = ctr + right * (float((rel @ np.array(right)).min()) - 0.6)
        fig.location.z = 0.0
        fig.rotation_euler = (0, 0, math.atan2(h34.y, h34.x) + math.pi / 2)
        fig.hide_render = False
        cam.data.type = "PERSP"
        cam.data.sensor_fit = "VERTICAL"
        cam.data.angle_y = math.radians(S["far_vfov"])
        camp = Vector((ctr.x, ctr.y, 0)) + h34 * S["far_m"]
        camp.z = S["far_eye_m"]
        aim = Vector((ctr.x, ctr.y, min(float(hi[2]) / 2, 1.2)))
        cam.location = camp
        fwd = aim - camp
        cam.rotation_euler = fwd.to_track_quat("-Z", "Y").to_euler()
        key_for(fwd)

    # ------------------------------------------------------------------ crop grid (fixed physical width, every side)
    def crop_grid():
        W = job["crop_m"]
        res = S["crop_res"]
        diag = float(np.linalg.norm(size)) + 1.0
        ctr = Vector(((lo + hi) / 2).tolist())
        cells = []
        dg = bpy.context.evaluated_depsgraph_get()
        G = S["cover_rays"]
        for view, (az, el) in S["crop_views"].items():
            dv = dirv(az, el)
            fwd = -dv
            right = fwd.cross(Vector((0, 0, 1))).normalized()
            up = right.cross(fwd).normalized()
            rel = P - np.array(ctr)
            xs, ys = rel @ np.array(right), rel @ np.array(up)
            # cells of width W at stride st (S["crop_stride"] x W, overlapping) spanning the projected bbox, centred
            st = W * S["crop_stride"]
            nx = max(1, math.ceil((xs.max() - xs.min() - W) / st - 1e-6) + 1)
            ny = max(1, math.ceil((ys.max() - ys.min() - W) / st - 1e-6) + 1)
            x0 = (xs.max() + xs.min()) / 2 - (nx - 1) * st / 2
            y1 = (ys.max() + ys.min()) / 2 + (ny - 1) * st / 2
            i = 0
            for r in range(ny):
                for c in range(nx):
                    cx, cy = x0 + c * st, y1 - r * st
                    centre = ctr + right * cx + up * cy
                    hits = 0
                    for gj in range(G):
                        for gi in range(G):
                            o = centre + right * ((gi + 0.5) / G - 0.5) * W + up * ((gj + 0.5) / G - 0.5) * W + dv * diag
                            h = sc.ray_cast(dg, o, fwd, distance=2 * diag)
                            if h[0] and h[4] is not None and h[4].name in objs:
                                hits += 1
                    cov = hits / (G * G)
                    if cov > S["min_cover"]:
                        cells.append({"view": view, "i": i, "row": r, "col": c, "cover_est": round(cov, 3),
                                      "centre_m": [round(x, 4) for x in centre], "dir": [round(x, 4) for x in dv],
                                      "width_m": W, "m_per_px": W / res})
                        i += 1
        return cells, diag

    def shoot_crop(cell, diag):
        cam.data.type = "ORTHO"
        cam.data.sensor_fit = "AUTO"
        cam.data.ortho_scale = cell["width_m"]
        dv = Vector(cell["dir"])
        look(dv, Vector(cell["centre_m"]), diag)

    # ------------------------------------------------------------------ swatch frames
    def swatch_frames(od):
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = 1.0
        cam.location = (0, 0, 2.0)
        cam.rotation_euler = (0, 0, 0)
        sc.render.resolution_x = sc.render.resolution_y = S["swatch_res"]
        key_for(Vector((0, 0, -1)), up_hint=Vector((0, 1, 0)), off_deg=0.0)   # head-on, light along the view
        render(os.path.join(od, "head.png"))
        key_for(Vector((0, 0, -1)), up_hint=Vector((0, 1, 0)), off_deg=S["swatch_rake_deg"], side=(-1.0, 0.0))
        render(os.path.join(od, "rake.png"), normal_too=False)

    # ------------------------------------------------------------------ run every config
    import time
    cells, diag = ([], 0.0) if swatch else crop_grid()
    report = {"kind": kind, "size_m": [round(float(x), 4) for x in size], "tris": int(tris), "crop_m": job.get("crop_m"),
              "crops": cells, "materials": [m.name for m in mats],
              "images": {k: sorted({(x[0] if isinstance(x, tuple) else x).name for x in v}) for k, v in img_roles.items()},
              "configs": {}}
    for cfg in job["configs"]:
        t0 = time.time()
        od = cfg["out"]
        os.makedirs(os.path.join(od, "crops"), exist_ok=True)
        apply_knobs(cfg["knobs"])
        if swatch:
            swatch_frames(od)
        else:
            sc.render.resolution_x = sc.render.resolution_y = S["res"]
            fig.hide_render = True
            fit_whole()
            render(os.path.join(od, "whole.png"))
            shoot_far()
            render(os.path.join(od, "far.png"), normal_too=False)
            fig.hide_render = True
            sc.render.resolution_x = sc.render.resolution_y = S["crop_res"]
            for cell in cells:
                shoot_crop(cell, diag)
                render(os.path.join(od, "crops", f"{cell['view']}_{cell['i']}.png"))
        reset_knobs()
        report["configs"][cfg["name"]] = {"seconds": round(time.time() - t0, 1)}
        json.dump({"seconds": round(time.time() - t0, 1)}, open(os.path.join(od, "_cfg_done.json"), "w"))
        print(f"[bench] {cfg['name']} {time.time() - t0:.1f} s", flush=True)
    json.dump(report, open(job["report_out"], "w", encoding="utf-8"), indent=1)


# ----------------------------------------------------------------------------- material helpers
def _upstream(node, seen=None):
    seen = set() if seen is None else seen
    if node.name in seen:
        return seen
    seen.add(node.name)
    for inp in node.inputs:
        for l in inp.links:
            _upstream(l.from_node, seen)
    return seen


def _sock_upstream(sock):
    s = set()
    for l in sock.links:
        _upstream(l.from_node, s)
    return s


def _instrument(bpy, m):
    """Insert the normal / edge knob chain before every BSDF Normal input and an emission node that shows the final
    shading normal (world, 0.5 + 0.5 n) for the normal pass. Returns the hook dict."""
    nt = m.node_tree
    N = nt.nodes
    out = next((n for n in N if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None) or \
        next(n for n in N if n.type == "OUTPUT_MATERIAL")
    surface_src = out.inputs["Surface"].links[0].from_socket if out.inputs["Surface"].links else None
    geo = N.new("ShaderNodeNewGeometry")
    ns = N.new("ShaderNodeValue")
    ns.name = "_knob_normal"
    ns.outputs[0].default_value = 1.0
    ed = N.new("ShaderNodeValue")
    ed.name = "_knob_edge"
    ed.outputs[0].default_value = 1.0
    mix = N.new("ShaderNodeMix")
    mix.data_type = "VECTOR"
    nt.links.new(ed.outputs[0], mix.inputs[0])
    nt.links.new(geo.outputs["True Normal"], mix.inputs[4])
    nt.links.new(geo.outputs["Normal"], mix.inputs[5])
    base = N.new("ShaderNodeVectorMath")
    base.operation = "NORMALIZE"
    nt.links.new(mix.outputs[1], base.inputs[0])
    final_first, principled_seen = None, False
    for b in [n for n in N if n.type.startswith("BSDF_") and "Normal" in n.inputs]:
        src = b.inputs["Normal"].links[0].from_socket if b.inputs["Normal"].links else None
        if src is None:
            fin = base.outputs[0]
        else:
            for l in list(b.inputs["Normal"].links):
                nt.links.remove(l)
            d = N.new("ShaderNodeVectorMath")
            d.operation = "SUBTRACT"
            nt.links.new(src, d.inputs[0])
            nt.links.new(geo.outputs["Normal"], d.inputs[1])
            sc_ = N.new("ShaderNodeVectorMath")
            sc_.operation = "SCALE"
            nt.links.new(d.outputs[0], sc_.inputs[0])
            nt.links.new(ns.outputs[0], sc_.inputs["Scale"])
            ad = N.new("ShaderNodeVectorMath")
            ad.operation = "ADD"
            nt.links.new(base.outputs[0], ad.inputs[0])
            nt.links.new(sc_.outputs[0], ad.inputs[1])
            nn = N.new("ShaderNodeVectorMath")
            nn.operation = "NORMALIZE"
            nt.links.new(ad.outputs[0], nn.inputs[0])
            fin = nn.outputs[0]
        nt.links.new(fin, b.inputs["Normal"])
        if b.type == "BSDF_PRINCIPLED" and not principled_seen:
            final_first, principled_seen = fin, True
        elif final_first is None:
            final_first = fin
    if final_first is None:
        final_first = base.outputs[0]
    # normal pass: emission = 0.5 + 0.5 n (world), written through the Raw view transform
    h = N.new("ShaderNodeVectorMath")
    h.operation = "MULTIPLY_ADD"
    nt.links.new(final_first, h.inputs[0])
    h.inputs[1].default_value = (0.5, 0.5, 0.5)
    h.inputs[2].default_value = (0.5, 0.5, 0.5)
    em = N.new("ShaderNodeEmission")
    nt.links.new(h.outputs[0], em.inputs["Color"])
    em.inputs["Strength"].default_value = 1.0
    if surface_src is None:
        surface_src = em.outputs[0]
    pr = next((n for n in N if n.type == "BSDF_PRINCIPLED"), None)
    if pr is not None and pr.inputs["Alpha"].links and m.surface_render_method == "DITHERED":
        # cut-out (decals, lettering): the normal / coverage pass keeps the same holes (blended glass stays solid)
        tr = N.new("ShaderNodeBsdfTransparent")
        mx = N.new("ShaderNodeMixShader")
        nt.links.new(pr.inputs["Alpha"].links[0].from_socket, mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(em.outputs[0], mx.inputs[2])
        em = mx
    return {"nt": nt, "out": out, "surface_src": surface_src, "emit": em, "ns": ns, "edge": ed}


def _image_roles(bpy, mats, kind):
    """albedo images (upstream of Base Color, not data maps), roughness images + channels, C22 mask images"""
    alb, rough, mask = {}, {}, {}
    for m in mats:
        N = m.node_tree.nodes
        for b in [n for n in N if n.type == "BSDF_PRINCIPLED"]:
            up_a = _sock_upstream(b.inputs["Base Color"])
            up_r = _sock_upstream(b.inputs["Roughness"])
            for n in N:
                if n.type != "TEX_IMAGE" or n.image is None:
                    continue
                nm = n.image.name
                if "_masks" in nm:
                    mask[nm] = n.image
                    continue
                if n.name in up_a and not re.search(r"macro|wear_noise", nm, re.I) and (
                        re.search(r"albedo|diff|base.?colou?r|_col|_color", nm, re.I) or
                        (n.image.colorspace_settings.name == "sRGB" and not DATA_IMG.search(nm))):
                    alb[nm] = n.image
                if n.name in up_r and re.search(r"(orm|rough)", nm, re.I) and not re.search(r"macro|wear_noise", nm):
                    # packed (ORM / glTF metal-rough): the image feeds a Separate node -> roughness = G only
                    packed = any(l.to_node.type.startswith("SEPARATE") for l in n.outputs["Color"].links)
                    rough[nm] = (n.image, (1,) if packed else (0, 1, 2))
    return {"albedo": list(alb.values()), "rough": list(rough.values()), "mask": list(mask.values())}


def _treat_ref_material(m):
    """Reference materials get ours' preview treatment: metallic x 0.6, transmission -> alpha-blended glass."""
    nt = m.node_tree
    if nt is None:
        return
    for b in [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"]:
        mi = b.inputs["Metallic"]
        mul = nt.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        mul.use_clamp = True
        mul.inputs[1].default_value = 0.6
        if mi.links:
            src = mi.links[0].from_socket
            nt.links.remove(mi.links[0])
            nt.links.new(src, mul.inputs[0])
        else:
            mul.inputs[0].default_value = mi.default_value
        nt.links.new(mul.outputs[0], mi)
        tw = b.inputs.get("Transmission Weight")
        if tw is not None and (tw.links or tw.default_value > 0.01):
            t = 1.0 if tw.links else tw.default_value
            for l in list(tw.links):
                nt.links.remove(l)
            tw.default_value = 0.0
            al = b.inputs["Alpha"]
            if not al.links:
                al.default_value = min(al.default_value, 1.0 - 0.78 * t)
            m.surface_render_method = "BLENDED"
    if hasattr(m, "use_raytrace_refraction"):
        m.use_raytrace_refraction = False


def _ref_swatch_material(bpy, sw):
    """A reference material folder (albedo / normal (OpenGL +Y) / roughness / metallic / ao maps) as a Principled
    material at its physical tile_m, with ours' preview rules: AO x 0.5 on albedo, metallic x 0.6."""
    m = bpy.data.materials.new("ref_" + sw["name"])
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Specular IOR Level"].default_value = 0.35
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeVectorMath")
    mp.operation = "SCALE"
    nt.links.new(tc.outputs["UV"], mp.inputs[0])
    mp.inputs["Scale"].default_value = 1.0 / float(sw["tile_m"])

    def img(path, data):
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(path, check_existing=True)
        if data:
            n.image.colorspace_settings.name = "Non-Color"
        nt.links.new(mp.outputs[0], n.inputs["Vector"])
        return n
    maps = sw["maps"]
    alb = img(maps["albedo"], False).outputs["Color"] if maps.get("albedo") else None
    if alb is not None and maps.get("ao"):
        ao = img(maps["ao"], True)
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.blend_type = "MULTIPLY"
        mx.inputs[0].default_value = 0.5
        nt.links.new(alb, mx.inputs[6])
        nt.links.new(ao.outputs["Color"], mx.inputs[7])
        alb = mx.outputs[2]
    if alb is not None:
        nt.links.new(alb, b.inputs["Base Color"])
    if maps.get("roughness"):
        nt.links.new(img(maps["roughness"], True).outputs["Color"], b.inputs["Roughness"])
    met = nt.nodes.new("ShaderNodeMath")
    met.operation = "MULTIPLY"
    met.inputs[1].default_value = 0.6
    met.inputs[0].default_value = 0.0
    if maps.get("metallic"):
        nt.links.new(img(maps["metallic"], True).outputs["Color"], met.inputs[0])
    nt.links.new(met.outputs[0], b.inputs["Metallic"])
    if maps.get("normal"):
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nt.links.new(img(maps["normal"], True).outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    return m


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    try:
        main(args[args.index("--job") + 1])
        # everything is on disk: skip Blender's GPU teardown, which intermittently crashes on exit (GLVaoCache::remove,
        # Blender 5.1.2 on this machine) and would turn a finished job into a failed one
        sys.stdout.flush()
        sys.stderr.flush()
        os._exit(0)
    except SystemExit:
        raise
    except Exception:
        import traceback
        traceback.print_exc()
        sys.exit(1)
