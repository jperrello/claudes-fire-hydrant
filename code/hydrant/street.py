"""v2 street furniture (C12-native): mailbox, picket_fence, hydrant, traffic_light, bus_stop, road_sign_post
(+ road_sign_speed, road_sign_street), shopping_cart, newspaper_box, bench.

Flat colours fold into kit_atlas; every word, lens, poster and wire mesh is an atlas region (decals/props.py);
bench slats are the library wood (surf_wood_weathered); the shelter glazing is the named transparent `plexi`.
Blender space: +Z up, front = -Y (Godot +Z), origin at ground contact.
"""
import math
import random

from mathutils import Vector

from lib import Kit, T, collider, rot, surf


# ----------------------------------------------------------------------------- mailbox
def build_mailbox():
    """Rural curbside mailbox on a timber post, door toward the road (-Y), red flag up on the +X side."""
    k = Kit("Mailbox", c20=True)
    wood = surf("wood_weathered")
    k.box((0, 0.12, 0.55), (0.1, 0.1, 1.1), wood, color=(0.85, 0.8, 0.72))  # post (box overhangs it to -Y)
    k.box((0, 0.05, 1.08), (0.2, 0.36, 0.04), wood, color=(0.85, 0.8, 0.72))  # mounting board
    L, w, hs = 0.5, 0.18, 0.12  # length (Y), width, straight wall height; round top radius w/2
    prof = [(-w / 2, 0.0), (w / 2, 0.0), (w / 2, hs)]
    for i in range(1, 6):
        a = math.pi * i / 6
        prof.append((w / 2 * math.cos(a), hs + w / 2 * math.sin(a)))
    prof.append((-w / 2, hs))
    y0 = -0.2
    k.prism(prof, L, "mailbox_grey", xf=T(0, 0, 1.1) @ rot(z=0), y0=y0)
    for sx in (-1, 1):  # "U.S. MAIL" stamped on both flanks
        k.panel("mail_us", (0, 0, 0), (0.3, 0.075), xf=T(sx * (w / 2 + 0.002), y0 + L / 2, 1.1 + 0.075)
                @ rot(z=90 if sx > 0 else -90))
    # door (slightly open) + flag on its pivot
    k.prism(prof, 0.012, "mailbox_grey", xf=T(0, y0, 1.1) @ rot(x=-12), y0=-0.012, color=(0.8, 0.8, 0.8))
    k.panel("se_mail_number", (0, -0.0135, 0.04), (0.12, 0.045), xf=T(0, y0, 1.1) @ rot(x=-12))  # house number (low: the ajar door tilts in)
    k.box((0, y0 - 0.03, 1.1 + hs + 0.02), (0.05, 0.02, 0.02), "metal_dark")
    k.panel("se_rust_streaks", (0, 0, 0), (0.12, 0.1), xf=T(w / 2 + 0.002, y0 + 0.2, 1.1 + hs - 0.03) @ rot(z=90))
    k.box((w / 2 + 0.01, y0 + 0.36, 1.23), (0.012, 0.03, 0.24), "flag_red")
    k.box((w / 2 + 0.01, y0 + 0.31, 1.31), (0.012, 0.1, 0.07), "flag_red")
    ob = k.to_object()
    col = collider("Mailbox", lo=(-0.1, -0.22, 0.0), hi=(0.1, 0.3, 1.34))
    return [ob, col], k


# ----------------------------------------------------------------------------- picket fence
def build_picket_fence():
    """3 m picket fence section, exactly x -1.5..+1.5 (chain along X). Post at x -1.5 (-1.5..-1.41), two rails,
    19 pointed pickets on the front (-Y) face, a couple missing / leaning: old paint (off-white, varied)."""
    rng = random.Random(41)
    k = Kit("PicketFence", c20=True)
    k.box((-1.455, 0.02, 0.55), (0.09, 0.09, 1.1), "fence_white", color=(0.82, 0.8, 0.76))  # post
    k.box((-1.455, 0.02, 1.12), (0.09, 0.11, 0.04), "fence_white", color=(0.82, 0.8, 0.76))  # cap
    for z in (0.28, 0.78):
        k.boxp((-1.41, 0.035, z - 0.04), (1.5, 0.075, z + 0.04), "fence_white", color=(0.78, 0.76, 0.72))
    pw, gap = 0.085, 0.067
    n = 19
    x = -1.41 + 0.03
    for i in range(n):
        if i in (6, 13):  # missing pickets
            x += pw + gap
            continue
        c = rng.uniform(0.72, 1.0)
        h = rng.uniform(0.96, 1.02)
        poly = [(-pw / 2, 0.04), (pw / 2, 0.04), (pw / 2, h - 0.07), (0, h), (-pw / 2, h - 0.07)]
        lean = 9 if i == 15 else rng.uniform(-1.2, 1.2)
        k.prism(poly, 0.02, "fence_white", xf=T(x + pw / 2, 0.025, 0) @ rot(y=lean), y0=-0.01,
                color=(c, c, c * 0.97))
        x += pw + gap
    ob = k.to_object()
    col = collider("PicketFence", lo=(-1.5, -0.03, 0.0), hi=(1.5, 0.08, 1.05))
    return [ob, col], k


# ----------------------------------------------------------------------------- hydrant
# M-HP hero prop (C21 blind bench, C22 wear masks). US dry-barrel hydrant: ground flange with a bolt ring, barrel
# with a cast parting seam, nozzle section, bolted bonnet flange, domed bonnet, weather shield + pentagon operating
# nut; 4.5" pumper nozzle to -Y and two 2.5" hose nozzles to +-X, each capped (pentagon nut, wrench lugs, chain eye)
# and chained to a lug on the barrel. Everything painted on surf_paint_clean (wear = C22 masks: chips on rims and
# bolts, grime in crevices, rust streaks, mud from the ground); chains bare rusty steel.
HYD_RED = "#A63E22"       # fire-hydrant red (wear lane pigment guidance; sun_fade in the masks chalks it)
HYD_CAP = "#8A321E"       # caps / nut repainted a touch darker
HYD_FADE = "#C9A496"      # sun-bleached chalky red on top faces


def _hyd_link(k, c, d, up, mat, L=0.021, W=0.012, r=0.0015, sides=4, ring=6):
    """One oval chain link centred at c, long axis d, plane spanned by d and `up`."""
    import bmesh
    d = d.normalized()
    s = up.cross(d).normalized()   # link plane normal
    u = d.cross(s).normalized()    # in-plane side axis
    b = bmesh.new()
    rings = []
    for i in range(ring):
        a = 2 * math.pi * i / ring
        p = c + d * (L / 2 - r) * math.cos(a) + u * (W / 2 - r) * math.sin(a)
        t = (-d * (L / 2 - r) * math.sin(a) + u * (W / 2 - r) * math.cos(a)).normalized()
        n1 = t.cross(s).normalized()
        rings.append([b.verts.new(p + (n1 * math.cos(2 * math.pi * j / sides) + s * math.sin(2 * math.pi * j / sides)) * r)
                      for j in range(sides)])
    for i in range(ring):
        for j in range(sides):
            f = b.faces.new([rings[i][j], rings[(i + 1) % ring][j], rings[(i + 1) % ring][(j + 1) % sides],
                             rings[i][(j + 1) % sides]])
            f.smooth = True
    k.add(b, mat, None, (0.55, 0.5, 0.48), smooth=True)


def _hyd_chain(k, a, b, sag, mat):
    """Chain hanging from a to b (parabolic sag), links alternating 90 deg."""
    a, b = Vector(a), Vector(b)
    pitch = 0.0176
    pts = [a + (b - a) * (i / 64) - Vector((0, 0, sag * 4 * (i / 64) * (1 - i / 64))) for i in range(65)]
    acc, out = 0.0, [pts[0]]
    for p, q in zip(pts, pts[1:]):
        acc += (q - p).length
        if acc >= pitch:
            out.append(q)
            acc = 0.0
    for i, (p, q) in enumerate(zip(out, out[1:])):
        d = q - p
        up = Vector((0, 0, 1)) if abs(d.normalized().z) < 0.8 else Vector((1, 0, 0))
        if i % 2:
            up = d.normalized().cross(up)
        _hyd_link(k, (p + q) / 2, d, up, mat)


def _hyd_nut(k, xf, z_seat, rn, hn, mat, washer=True, stud=True, rust=None, wsegs=8):
    """Hex nut seated on a washer at z_seat (local frame xf): chamfered top (the hex corners cut, as forged nuts
    are), washer under it, bolt stud proud of it. The C22 bevel rounds the remaining edges."""
    z = z_seat
    if washer:
        k.lathe([(rn * 1.45, z - 0.0015), (rn * 1.45, z + 0.0018), (0.0, z + 0.0018)], wsegs, mat, xf=xf)
        z += 0.0018
    z1 = z + hn
    if hn > 0:
        _hyd_prism_nut(k, xf, 6, rn, z, z1, mat)
    if stud:
        k.lathe([(rn * 0.42, max(z, z1) - 0.002), (rn * 0.42, max(z, z1) + 0.0055), (0.0, max(z, z1) + 0.0055)], 6,
                rust or mat, xf=xf)


def _hyd_prism_nut(k, xf, n, rn, z0, z1, mat, phase=0.0, cc=0.0016, ct=0.0022):
    """n-sided nut (hex / pentagon) from z0 to z1 in local frame xf with modelled chamfers: every vertical corner cut
    `cc` m wide (2n side faces), the top edge chamfered `ct` m: cheap light-catching edges (no bevel modifier)."""
    import bmesh
    pts = []
    for i in range(n):
        a = phase + 2 * math.pi * i / n
        c = Vector((math.cos(a), math.sin(a), 0)) * rn
        for sgn in (-1, 1):   # the corner cut: two points on the two adjacent sides, cc/2 from the corner
            nb = Vector((math.cos(a + sgn * 2 * math.pi / n), math.sin(a + sgn * 2 * math.pi / n), 0)) * rn
            pts.append(c + (nb - c).normalized() * cc * 0.5)
    pts = [pts[i] for i in [j for i in range(n) for j in (2 * i, 2 * i + 1)]]
    # order around: corner i gives (toward i-1, toward i+1); walk -> i(-), i(+), i+1(-), ...
    b = bmesh.new()
    cen = Vector((0, 0, 0))
    lo = [b.verts.new((p.x, p.y, z0)) for p in pts]
    mid = [b.verts.new((p.x, p.y, z1 - ct)) for p in pts]
    sc = max(0.5, 1 - ct / rn * 1.2)
    top = [b.verts.new((p.x * sc, p.y * sc, z1)) for p in pts]
    m = len(pts)
    for i in range(m):
        j = (i + 1) % m
        b.faces.new([lo[i], lo[j], mid[j], mid[i]])
        b.faces.new([mid[i], mid[j], top[j], top[i]])
    b.faces.new(top)
    # smooth + face-area weighted normals (build_hydrant): flat faces stay flat, the chamfers carry the turn and catch
    # the light like a cast / forged bevel (critics round 2: "hard faceted hex silhouette, no bevel")
    k.add(b, mat, xf, smooth=True)


def _hyd_boss(k, base, d, r, h, mat):
    """Small cast boss growing out of a surface at `base` along unit d: filleted foot (1.6 r), tapered body, rounded
    top. Starts 4 mm inside the casting so it blends in (no floating cube)."""
    from lib import frame
    k.lathe([(r * 1.6, -0.004), (r * 1.6, 0.0), (r, 0.005), (r * 0.8, h - 0.002), (0.0, h)], 8, mat,
            xf=frame(base, base + d))


def _hyd_nozzle(k, d, z, boss, cap, nut, paint, gloss, segs=20, nut_turn=0.0, hw=None):
    """Nozzle along horizontal unit d at height z: boss + thread ring (paint) + cap (gloss: exposed, chips heavily)
    with a raised cast lettering band, pentagon nut, 2 wrench lugs and a chain eye. Returns the chain eye position."""
    from lib import frame
    p0 = Vector((0, 0, z)) + d * 0.085
    xf = frame(p0, p0 + d)
    rb, lb = boss
    rc, lc = cap
    k.lathe([(0.0, 0.0), (rb, 0.0), (rb, lb - 0.005), (rb + 0.004, lb), (0.0, lb)], segs, paint, xf=xf)  # boss + ring
    t0 = lb
    rf = rc - 0.011
    tf, hb = t0 + lc, 0.0022            # cap face, raised band height
    # cap: outer chamfer, flat face, a raised annular band carrying the cast letters (relief = the band's rims and
    # its own light catch; the letters themselves stay an atlas region per C12), inner face, nut seat
    k.lathe([(0.0, t0), (rc, t0), (rc, tf - 0.009), (rc - 0.011, tf), (rf * 0.97, tf), (rf * 0.95, tf + hb),
             (rf * 0.62, tf + hb), (rf * 0.60, tf), (0.0, tf)], segs, gloss, xf=xf)
    yaw = math.degrees(math.atan2(d.y, d.x))
    k.panel("hp_hydrant_cap_ring", (0, 0, 0), (2 * rf, 2 * rf), xf=T(*(p0 + d * (tf + hb + 0.0004))) @ rot(z=yaw + 90))
    rn, ln = nut
    _hyd_prism_nut(k, xf, 5, rn, tf - 0.002, tf + ln, hw or gloss, phase=math.pi / 2 + nut_turn, cc=0.002, ct=0.003)
    # wrench lugs: two cast ears on the cap rim (left / right of the nozzle axis)
    side = d.cross(Vector((0, 0, 1))).normalized()
    from lib import frame as _fr
    for sgn in (-1, 1):   # wrench ears: chamfered cast lugs growing out of the cap rim
        c = p0 + d * (t0 + lc * 0.45) + side * sgn * (rc - 0.004)
        _hyd_prism_nut(k, _fr(c, c + side * sgn) @ rot(z=45), 4, lc * 0.38, 0.0, 0.0085, gloss, cc=0.003, ct=0.0025)
    ctr = p0 + d * (t0 + lc * 0.45)
    _hyd_boss(k, ctr - Vector((0, 0, rc - 0.004)), Vector((0, 0, -1)), 0.009, 0.010, gloss)   # chain eye boss
    return ctr - Vector((0, 0, rc + 0.005))


def build_hydrant():
    """US dry-barrel fire hydrant, 0.78 m to the operating nut, pumper nozzle faces -Y, hose nozzles +-X. Not a toy:
    bolts vary (turned, one missing, one rusted), the left hose cap is dented, a touch-up patch of fresher paint, and
    the whole casting leans ~1.4 deg. Broad paint loss = C22 chip_patch / chip_exposure (masks), not decals.
    Two paint materials carry the wear by exposure (C22 per-material chip amounts): `paint_clean` (matte, weathered)
    = exposed (bonnet, bonnet-flange top / rim, caps, ground flange), `paint_clean_gloss` = barrel sides, under the
    flange (sheltered: keeps its sheen, few chips); `paint_vehicle` = painted hardware (nuts, washers, studs)."""
    rng = random.Random(1968)
    k = Kit("Hydrant", c20=True)
    # exposed parts weather matte (paint_clean, heavy chips); sheltered barrel keeps some sheen (gloss, light chips)
    paint, gloss = surf("paint_clean_gloss"), surf("paint_clean")
    hw = surf("paint_vehicle")   # painted hardware (nuts, washers, studs): the only bevelled material
    rust = surf("rust_metal")
    SEG = 40   # hydrant-final: 36 -> 40 (bonnet / flange rims read round), + weighted normals
    prof = [(0.150, 0.0), (0.150, 0.034), (0.112, 0.040), (0.104, 0.056), (0.104, 0.330), (0.112, 0.344), (0.112, 0.45), (0.112, 0.548), (0.140, 0.553), (0.140, 0.588),
            (0.122, 0.592), (0.122, 0.612), (0.121, 0.626), (0.116, 0.642), (0.108, 0.659), (0.097, 0.675),
            (0.083, 0.689), (0.066, 0.701), (0.050, 0.710), (0.051, 0.727), (0.0, 0.730)]
    exposed = {0, 1, 10, 11} | set(range(12, len(prof) - 1))
    k.lathe(prof, SEG, paint, face_mats=[gloss if i in exposed else paint for i in range(len(prof) - 1)])
    # operating nut (pentagon, chamfered top + foot), turned off-square
    _hyd_prism_nut(k, None, 5, 0.029, 0.726, 0.778, hw, phase=math.pi / 2 + 0.31, cc=0.003, ct=0.004)

    def flange_z(r, lower):   # top surface of the flange at radius r (the nuts sit flush on it)
        if lower:
            return 0.034 + (0.150 - r) / 0.038 * 0.006
        return 0.588 + (0.140 - r) / 0.018 * 0.004
    # bolt rings: 8 washered hex nuts + studs per flange, each turned / seated differently;
    # ground-flange nut 5 gone (bare rusty stud on its washer), nut 2 rusted bare
    for ring, (rr, rn, hn) in enumerate(((0.129, 0.0105, 0.013), (0.1315, 0.0085, 0.010))):
        for i in range(8):
            a = 2 * math.pi * (i + 0.5) / 8
            xf = T(rr * math.cos(a), rr * math.sin(a), 0) @ rot(z=rng.uniform(0, 60))
            mat = rust if (ring == 0 and i == 2) else hw
            missing = ring == 0 and i == 5
            _hyd_nut(k, xf, flange_z(rr, ring == 0), rn, 0.0 if missing else hn * rng.uniform(0.92, 1.08), mat,
                     rust=rust if (ring == 0 and i in (2, 5)) else None, wsegs=8 if ring == 0 else 6)
    # cast parting seam down the barrel under the right hose nozzle (the left one ground off)
    k.box((0.1045, 0, 0.198), (0.006, 0.005, 0.27), paint)
    # nozzles: pumper (-Y), hose (+-X)
    eyes = [_hyd_nozzle(k, Vector((0, -1, 0)), 0.440, (0.058, 0.058), (0.074, 0.040), (0.025, 0.022), paint, gloss,
                        32, 0.4, hw)]
    for sx in (-1, 1):
        eyes.append(_hyd_nozzle(k, Vector((sx, 0, 0)), 0.462, (0.036, 0.042), (0.048, 0.032), (0.017, 0.017), paint,
                                gloss, 24, rng.uniform(0, 1.2), hw))
    # dent in the left hose cap rim (a knock from a car bumper / plough)
    _hyd_dent(k, Vector((-0.152, -0.022, 0.506)), Vector((-0.152, 0.0, 0.462)), 0.022, 0.006)
    # chain lugs on the barrel + chains (bare rusty steel), all three attached
    lugs = [Vector((0.055, -0.094, 0.335)), Vector((0.098, -0.052, 0.36)), Vector((-0.098, -0.052, 0.36))]
    for lg in lugs:   # cast chain bosses, filleted into the barrel
        d = Vector((lg.x, lg.y, 0)).normalized()
        _hyd_boss(k, lg - d * 0.006, d, 0.010, 0.016, gloss)
    _hyd_paint(k, (paint, gloss, hw))
    for e, lg, sag in zip(eyes[:2], lugs[:2], (0.05, 0.035)):   # the left hose cap's chain is long gone
        dl = Vector((lg.x, lg.y, 0)).normalized()
        _hyd_chain(k, e - Vector((0, 0, 0.004)), lg + dl * 0.01, sag, rust)
    # lean: the casting settled ~1.4 deg toward the kerb (front-left); re-ground
    m = rot(x=1.1, y=-0.8)
    for v in k.bm.verts:
        v.co = m @ v.co
    z0 = min(v.co.z for v in k.bm.verts)
    for v in k.bm.verts:
        v.co.z = max(0.0, v.co.z - z0 - 0.002)
    ob = k.to_object()
    _sharpen(ob, 40.0)
    _weighted_normals(ob)
    col = collider("Hydrant", lo=(-0.15, -0.15, 0.0), hi=(0.15, 0.15, 0.78))
    return [ob, col], k


def _hyd_dent(k, p, toward, radius, depth):
    """Push vertices within `radius` of p toward `toward` (smooth falloff): a knock in a cast rim."""
    d = (toward - p).normalized()
    for v in k.bm.verts:
        r = (v.co - p).length
        if r < radius:
            v.co += d * depth * (1 - r / radius) ** 2


def _sharpen(ob, angle):
    """Mark edges sharper than `angle` deg as sharp (split normals at export): smooth lathes keep crisp rims, and
    no micro chamfer strips are needed."""
    import bmesh
    b = bmesh.new()
    b.from_mesh(ob.data)
    lo = math.radians(angle)
    for e in b.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > lo:
            e.smooth = False
    b.to_mesh(ob.data)
    b.free()


def _weighted_normals(ob):
    """Face-area weighted custom normals (keep the sharp edges from _sharpen): big faces of lathes / nuts stay flat,
    the narrow chamfer and rim strips take the curvature, so caps, rims and nuts shade like rounded castings with
    no faceting and no extra triangles (the C22 bevel would add ~1800)."""
    import bpy
    w = ob.modifiers.new("hyd_wnormal", "WEIGHTED_NORMAL")
    w.mode = "FACE_AREA"
    w.keep_sharp = True
    w.weight = 50
    dg = bpy.context.evaluated_depsgraph_get()
    new = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    ob.modifiers.remove(w)
    old = ob.data
    ob.data = new
    if old.users == 0:
        bpy.data.meshes.remove(old)


def _hyd_paint(k, paints):
    """Per-loop paint colour (before the lean) on both paint materials: caps / nuts repainted a touch darker; slow
    blotchy shade variation (old coats under the last one, +-8 %); a touch-up patch of fresher red on the barrel front;
    sun-bleach toward HYD_FADE on up faces / higher up; the ground flange dusted a little lighter."""
    from lib import hex_lin
    idx = {k.slots.index(p) for p in paints if p in k.slots}
    fade, capv, red = Vector(hex_lin(HYD_FADE)), Vector(hex_lin(HYD_CAP)), Vector(hex_lin(HYD_RED))
    fresh, dusty = Vector(hex_lin("#B23C2E")), Vector(hex_lin("#8E7464"))
    for f in k.bm.faces:
        if f.material_index not in idx:
            continue
        f.normal_update()
        c = f.calc_center_median()
        is_cap = (0.36 < c.z < 0.53 and math.hypot(c.x, c.y) > 0.15) or c.z > 0.726
        base = capv if is_cap else red
        up = max(0.0, f.normal.z)
        t = min(1.0, 0.45 * up ** 1.5 + 0.35 * max(0.0, (c.z - 0.25) / 0.53))
        for lp in f.loops:
            q = lp.vert.co
            n = (math.sin(q.x * 23 + q.z * 9) * math.sin(q.y * 19 - q.z * 14 + 1.3)
                 + 0.5 * math.sin(q.z * 41 + q.x * 31 - q.y * 7))
            col = base * (1.0 + 0.08 * n)
            if not is_cap and q.y < -0.05 and 0.13 < q.z < 0.31 and q.x > -0.02 and q.x < 0.08:   # touch-up patch
                col = col.lerp(fresh, 0.5)
            if c.z > 0.59 and not is_cap:          # bonnet: sun-bleached lighter (value step at 20 m)
                col = col.lerp(fade, 0.10 + 0.12 * up)
            else:
                col = col.lerp(fade, t * 0.15)
            if q.z < 0.2:                           # road grime darkening toward the ground
                col = col * (0.8 + 0.2 * q.z / 0.2)
            if not is_cap and 0.05 < q.z < 0.552 and math.hypot(q.x, q.y) < 0.116:
                # water staining run down from the bonnet flange: darker / browner columns fading downward
                ang = math.atan2(q.y, q.x)
                w = max(0.0, math.sin(ang * 3 + 0.7) * math.sin(ang * 7 - 1.1)) ** 2
                fall = min(1.0, max(0.0, (q.z - 0.04) / 0.40))
                col = col.lerp(Vector(hex_lin("#5A3424")), 0.7 * w * fall)
            if q.z < 0.045:
                col = col.lerp(dusty, 0.18)
            lp[k.col] = (*col, 1.0)


# ----------------------------------------------------------------------------- traffic light
def _signal_head(k, xf, n=3):
    """Dead 3-lens signal head (box + visors) facing local -Y; lenses = atlas region."""
    k.box((0, 0.0, 0), (0.32, 0.24, 0.9), "signal_body", xf=xf)
    k.panel("traffic_lenses", (0, -0.122, 0), (0.3, 0.75), xf=xf)  # 64 x 160 px region (2 : 5)
    for i in range(n):
        z = (i - 1) * 0.25
        k.box((0, -0.17, z + 0.12), (0.26, 0.1, 0.012), "signal_body", xf=xf)  # visor hood
    k.box((0, 0.12, 0.47), (0.06, 0.06, 0.06), "metal_dark", xf=xf)


def build_traffic_light():
    """Dead traffic signal: steel pole (origin) with a mast arm along +X over the road; two heads hang from the arm
    facing -Y (the far one twisted on its bracket), one pole-mounted head at eye level."""
    k = Kit("TrafficLight", c20=True)
    k.lathe([(0.16, 0.0), (0.16, 0.12), (0.12, 0.14), (0.11, 6.4), (0.09, 6.45), (0.0, 6.45)], 8, "steel_galv")
    k.box((0, 0, 0.06), (0.42, 0.42, 0.12), surf("concrete_stained"))  # footing
    arm = [(0.0, 0.0, 6.0), (1.5, 0.0, 6.15), (3.0, 0.0, 6.25), (4.6, 0.0, 6.3)]
    k.tube(arm, [0.09, 0.075, 0.06, 0.05], 6, "steel_galv")
    k.cyl((0.0, 0.0, 6.4), (1.6, 0.0, 6.2), 0.02, segs=4, mat="steel_galv", smooth=False)  # tie rod
    _signal_head(k, T(2.3, -0.02, 5.62))
    k.box((2.3, 0.0, 6.12), (0.04, 0.04, 0.14), "metal_dark")
    _signal_head(k, T(4.2, -0.02, 5.68) @ rot(z=24) @ rot(x=7))  # twisted on its bracket
    k.box((4.2, 0.0, 6.17), (0.04, 0.04, 0.16), "metal_dark")
    _signal_head(k, T(0.0, -0.3, 3.2))  # pole head (bracket below)
    k.box((0.0, -0.15, 3.2), (0.06, 0.2, 0.06), "metal_dark")
    k.box((0.0, 0.12, 2.6), (0.22, 0.012, 0.3), "steel_galv")  # control box on the back
    k.panel("street_main", (0, 0, 0), (0.9, 0.225), xf=T(1.2, -0.05, 5.82), both_sides=True)  # street blade
    ob = k.to_object()
    col = collider("TrafficLight", lo=(-0.16, -0.16, 0.0), hi=(0.16, 0.16, 6.4))
    return [ob, col], k


# ----------------------------------------------------------------------------- bus stop
def build_bus_stop():
    """Bus shelter 3.2 x 1.6 x 2.5: steel frame, sloped roof, plexi back + end screens (one cracked out), cola
    poster box on the +X end, BUS STOP plate on a roof-edge blade, a bench inside. Open side = front (-Y)."""
    k = Kit("BusStop", c20=True)
    W, D, H = 3.2, 1.6, 2.45
    x0, x1, y0, y1 = -W / 2, W / 2, -D / 2, D / 2
    for x in (x0 + 0.04, x1 - 0.04):
        for y in (y0 + 0.04, y1 - 0.04):
            k.box((x, y, H / 2), (0.07, 0.07, H), "shelter_green")
    k.box((0, 0, 0), (W + 0.2, D + 0.25, 0.08), "shelter_green", xf=T(0, 0, H + 0.04) @ rot(x=-3))  # roof
    k.box((0, y0 - 0.12, H + 0.0), (W + 0.2, 0.04, 0.16), "shelter_green")  # fascia
    for z in (0.12, H - 0.08):  # back rails
        k.box((0, y1 - 0.04, z), (W - 0.08, 0.05, 0.05), "shelter_green")
    # glazing: back wall (2 panes, one smashed out) + the -X end screen
    k.box((-W / 4, y1 - 0.04, 1.27), (W / 2 - 0.1, 0.012, 2.15), surf("glass_dirty"))
    k.box((-W / 2 + 0.04, 0.0, 1.27), (0.012, D - 0.1, 2.15), surf("glass_dirty"))
    for i in range(5):  # shards left in the smashed pane's frame
        xa = 0.1 + i * 0.28
        k.prism([(xa, 0.2), (xa + 0.2, 0.2), (xa + 0.08, 0.2 + 0.25 + 0.15 * (i % 2))], 0.01, surf("glass_dirty"),
                y0=y1 - 0.045)
    k.panel("se_timetable", (0, 0, 0), (0.34, 0.47), xf=T(-1.15, y1 - 0.052, 1.55))  # route timetable, inside
    # poster box on the +X end: double-sided ad (cola poster both faces)
    k.box((x1 - 0.04, 0.0, 1.35), (0.08, 1.12, 1.62), "shelter_green")
    for sx in (-1, 1):
        k.panel("ad_cola", (0, 0, 0), (1.0, 1.5), xf=T(x1 - 0.04 + sx * 0.042, 0.0, 1.35)
                @ rot(z=90 if sx > 0 else -90))
    # bench: two slats on steel brackets along the back
    for x in (-1.0, 0.0, 1.0):
        k.box((x, y1 - 0.35, 0.22), (0.05, 0.4, 0.44), "shelter_green")
    k.box((0, y1 - 0.38, 0.46), (W - 0.4, 0.36, 0.04), surf("wood_weathered"))
    # BUS STOP blade hanging off the front -X post, across the pavement (both faces)
    k.box((x0 - 0.25, y0 + 0.04, H - 0.3), (0.5, 0.04, 0.04), "shelter_green")  # arm off the front -X post
    k.panel("bus_stop_sign", (0, 0, 0), (0.48, 0.36), xf=T(x0 - 0.3, y0 + 0.04, H - 0.52) @ rot(z=90),
            both_sides=True)
    ob = k.to_object()
    cols = [collider("BusStopBack", lo=(x0, y1 - 0.08, 0.0), hi=(x1, y1, H)),
            collider("BusStopEndL", lo=(x0, y0, 0.0), hi=(x0 + 0.08, y1, H)),
            collider("BusStopEndR", lo=(x1 - 0.1, -0.6, 0.0), hi=(x1, 0.6, H)),
            collider("BusStopRoof", lo=(x0 - 0.1, y0 - 0.14, H - 0.04), hi=(x1 + 0.1, y1 + 0.12, H + 0.14)),
            collider("BusStopBench", lo=(-W / 2 + 0.2, y1 - 0.56, 0.0), hi=(W / 2 - 0.2, y1 - 0.08, 0.48))]
    return [ob] + cols, k


# ----------------------------------------------------------------------------- road signs
def _post(k, top):
    k.box((0, 0.0, top / 2), (0.06, 0.035, top), "steel_post")


def build_road_sign_post():
    """STOP sign: galvanised post + octagon blank, face = atlas region `sign_stop` (cutout)."""
    k = Kit("RoadSignStop", c20=True)
    _post(k, 2.35)
    zc, d = 2.05, 0.76
    r = d / 2 / math.cos(math.pi / 8) * 0.99
    octa = [(r * math.cos(math.pi / 8 + i * math.pi / 4), zc + r * math.sin(math.pi / 8 + i * math.pi / 4))
            for i in range(8)]
    k.prism(octa, 0.01, "steel_galv", y0=-0.028)
    k.panel("sign_stop", (0, -0.029, zc), (2 * r / 0.99, 2 * r / 0.99))
    ob = k.to_object()
    col = collider("RoadSign", lo=(-0.05, -0.04, 0.0), hi=(0.05, 0.04, 1.8))
    return [ob, col], k


def build_road_sign_speed():
    """SPEED LIMIT 35 plate on a galvanised post."""
    k = Kit("RoadSignSpeed", c20=True)
    _post(k, 2.3)
    zc, w, h = 1.95, 0.6, 0.75
    k.box((0, -0.023, zc), (w, 0.01, h), "steel_galv")
    k.panel("sign_speed_35", (0, -0.029, zc), (w, h))
    ob = k.to_object()
    col = collider("RoadSign", lo=(-0.05, -0.04, 0.0), hi=(0.05, 0.04, 1.8))
    return [ob, col], k


def build_road_sign_street():
    """Street-name corner post: MAIN ST blade along X, ELM ST blade along Y (both faces each), STOP below."""
    k = Kit("RoadSignStreet", c20=True)
    _post(k, 2.9)
    k.panel("street_main", (0, 0, 0), (0.9, 0.225), xf=T(0, 0, 2.78), both_sides=True)
    k.panel("street_elm", (0, 0, 0), (0.9, 0.225), xf=T(0, 0, 2.52) @ rot(z=90), both_sides=True)
    k.box((0, 0, 2.65), (0.08, 0.08, 0.04), "metal_dark")  # bracket
    zc, d = 1.95, 0.6
    r = d / 2 / math.cos(math.pi / 8) * 0.99
    octa = [(r * math.cos(math.pi / 8 + i * math.pi / 4), zc + r * math.sin(math.pi / 8 + i * math.pi / 4))
            for i in range(8)]
    k.prism(octa, 0.01, "steel_galv", y0=-0.028)
    k.panel("sign_stop", (0, -0.029, zc), (2 * r / 0.99, 2 * r / 0.99))
    ob = k.to_object()
    col = collider("RoadSign", lo=(-0.05, -0.04, 0.0), hi=(0.05, 0.04, 1.8))
    return [ob, col], k


# ----------------------------------------------------------------------------- shopping cart
def _wire_wall(k, p0, p1, p2, p3):
    """Double-sided wire-mesh quad (atlas cutout `wire_grid`), corners ll, lr, ur, ul."""
    k.quad2("wire_grid", [p0, p1, p2, p3])


def build_shopping_cart():
    """Abandoned shopping cart: tapered wire basket (atlas wire mesh, double-sided), tube frame, red handle,
    four casters. Handle at +Y (back), nose to -Y."""
    k = Kit("ShoppingCart", c20=True)
    zb, zt = 0.45, 0.98
    bb = (0.22, -0.42, 0.3)   # bottom: half width, front y, back y
    tb = (0.28, -0.5, 0.42)   # top
    B = [(-bb[0], bb[1], zb), (bb[0], bb[1], zb), (bb[0], bb[2], zb), (-bb[0], bb[2], zb)]
    U = [(-tb[0], tb[1], zt), (tb[0], tb[1], zt), (tb[0], tb[2], zt), (-tb[0], tb[2], zt)]
    _wire_wall(k, B[0], B[1], U[1], U[0])  # front (nose)
    _wire_wall(k, B[2], B[3], U[3], U[2])  # back
    _wire_wall(k, B[1], B[2], U[2], U[1])  # right
    _wire_wall(k, B[3], B[0], U[0], U[3])  # left
    _wire_wall(k, B[3], B[2], B[1], B[0])  # floor
    for a, b in zip(U, U[1:] + U[:1]):  # top rim tube
        k.cyl(a, b, 0.01, segs=4, mat="cart_steel", smooth=False)
    for a, b in zip(B, B[1:] + B[:1]):
        k.cyl(a, b, 0.008, segs=4, mat="cart_steel", smooth=False)
    # chassis: two side rails sloping down to the casters + lower tray
    for sx in (-1, 1):
        k.cyl((sx * 0.2, -0.42, 0.1), (sx * 0.24, 0.42, 0.1), 0.012, segs=4, mat="cart_steel", smooth=False)
        k.cyl((sx * 0.24, 0.38, 0.1), (sx * 0.26, 0.44, zt + 0.02), 0.012, segs=4, mat="cart_steel", smooth=False)
        k.cyl((sx * 0.2, -0.4, 0.1), (sx * 0.21, -0.4, zb), 0.01, segs=4, mat="cart_steel", smooth=False)
    k.cyl((-0.3, 0.47, zt + 0.04), (0.3, 0.47, zt + 0.04), 0.018, segs=6, mat="cart_red")  # handle
    _wire_wall(k, (-0.2, -0.38, 0.13), (0.2, -0.38, 0.13), (0.22, 0.36, 0.13), (-0.22, 0.36, 0.13))  # bottom tray
    for x, y in ((-0.2, -0.4), (0.2, -0.4), (-0.24, 0.4), (0.24, 0.4)):  # casters
        k.box((x, y, 0.07), (0.03, 0.05, 0.05), "cart_steel")
        k.cyl((x - 0.015, y, 0.045), (x + 0.015, y, 0.045), 0.045, segs=8, mat="tire_rubber", smooth=False)
    ob = k.to_object()
    col = collider("ShoppingCart", pts=[(x * 1.05, y, z) for x, y, z in B + U]
                   + [(-0.2, -0.4, 0.0), (0.2, -0.4, 0.0), (-0.24, 0.42, 0.0), (0.24, 0.42, 0.0)])
    return [ob, col], k


# ----------------------------------------------------------------------------- newspaper box
def build_newspaper_box():
    """Coin-op newspaper box on short legs: blue steel, DAILY HERALD header panel, dark window front."""
    k = Kit("NewspaperBox", c20=True)
    w, d = 0.46, 0.4
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box((sx * (w / 2 - 0.04), sy * (d / 2 - 0.04), 0.1), (0.03, 0.03, 0.2), "metal_dark")
    k.box((0, 0, 0.6), (w, d, 0.8), "news_blue")
    k.box((0, 0.02, 1.02), (w + 0.02, d + 0.02, 0.04), "news_blue", taper=(0.95, 0.95))  # lid
    k.box((0, -d / 2 - 0.004, 0.72), (w - 0.08, 0.008, 0.34), surf("glass_dirty"))  # window
    k.panel("se_newsprint", (0, -d / 2 - 0.002, 0.7), (0.22, 0.3))  # today's paper behind the glass
    k.panel("news_herald", (0, -d / 2 - 0.004, 0.94), (0.3, 0.12))
    k.box((0.15, -d / 2 - 0.01, 0.5), (0.08, 0.02, 0.1), "chrome_dull")  # coin box
    k.box((0, -d / 2 - 0.012, 0.54), (0.14, 0.02, 0.025), "metal_dark")  # handle
    ob = k.to_object()
    col = collider("NewspaperBox", lo=(-w / 2, -d / 2, 0.0), hi=(w / 2, d / 2, 1.04))
    return [ob, col], k


# ----------------------------------------------------------------------------- bench
def build_bench():
    """Park bench 1.8 m: cast-iron ends, weathered wooden slats (library wood), seat faces -Y."""
    k = Kit("Bench", c20=True)
    wood = surf("wood_weathered")
    for x in (-0.78, 0.78):  # iron end frames: leg + armrest + back support (flat profile extruded along X)
        prof = [(-0.28, 0.0), (-0.22, 0.0), (-0.2, 0.4), (0.12, 0.4), (0.16, 0.0), (0.22, 0.0), (0.2, 0.44),
                (0.26, 0.86), (0.21, 0.87), (0.15, 0.46), (-0.22, 0.46), (-0.26, 0.66), (-0.3, 0.66), (-0.27, 0.42)]
        k.prism([(y, z) for y, z in prof], 0.05, "bench_iron", xf=T(x, 0, 0) @ rot(z=90), y0=-0.025)
    for i, y in enumerate((-0.2, -0.08, 0.04)):  # seat slats
        k.box((0, y, 0.45), (1.8, 0.1, 0.035), wood, color=(0.9 - 0.05 * i,) * 3)
    for z in (0.6, 0.76):  # back slats on the front of the leaning back supports
        k.box((0, 0.0, 0.0), (1.8, 0.035, 0.1), wood, xf=T(0, 0.15 + (z - 0.46) * 0.146 - 0.02, z) @ rot(x=-16),
              color=(0.85,) * 3)
    ob = k.to_object()
    col = collider("Bench", lo=(-0.9, -0.3, 0.0), hi=(0.9, 0.27, 0.86))
    return [ob, col], k


# ----------------------------------------------------------------------------- dumpster (dtown request)
def build_dumpster():
    """Front-load dumpster 2.0 x 1.2 x 1.4: steel body on the library `painted_metal` (chipped paint over rust;
    vertex colour white so `MatLib.vary(tint)` recolours it exactly), sloped top with two black plastic lids (the
    -X one propped ajar), fork pockets on the flanks, four casters. Front (-Y) = the low, vertical face."""
    k = Kit("Dumpster", c20=True)
    body = surf("painted_metal")
    W, D = 2.0, 1.2
    zb, zf, zr = 0.12, 1.12, 1.3  # bottom, front top edge, rear top edge
    y0, y1 = -D / 2, D / 2
    # body: trapezoid side profile (rear taller, bottom tucked in) extruded along X
    prof = [(y0 + 0.12, zb), (y1 - 0.05, zb), (y1, zr), (y0, zf)]
    # rot(z=90): profile x -> world +Y (was z=-90, which mirrored the body front-to-back under the lids)
    k.prism([(y, z) for y, z in prof], W, body, xf=rot(z=90), y0=-W / 2)
    for sx in (-1, 1):  # fork pockets
        k.boxp((min(sx * W / 2, sx * (W / 2 + 0.06)), -0.35, 0.62), (max(sx * W / 2, sx * (W / 2 + 0.06)), 0.35, 0.76),
               body, color=(0.8, 0.8, 0.8))
    for x0, x1, ajar in ((-W / 2, -0.01, 18), (0.01, W / 2, 0)):  # lids, hinged at the rear edge
        xf = T(0, y1, zr) @ rot(x=-ajar) @ rot(x=math.degrees(math.atan2(zr - zf, D)))
        k.boxp((x0, -D - 0.04, 0.0), (x1, 0.02, 0.04), surf("plastic"), xf=xf, color=(0.07, 0.08, 0.07))
    k.boxp((-W / 2 + 0.1, y0 - 0.02, zf - 0.12), (W / 2 - 0.1, y0, zf - 0.06), "metal_dark")  # front lip
    def yf(z):  # front face y at height z (slopes back toward the bottom), 3 mm proud
        return y0 + 0.12 - 0.12 * (z - zb) / (zf - zb) - 0.003
    za, zb2 = 0.5, 0.6  # company stencil
    k.quad("se_dumpster_stencil", [(-0.75, yf(za), za), (0.75, yf(za), za), (0.75, yf(zb2), zb2), (-0.75, yf(zb2), zb2)])
    for x in (-0.8, 0.8):
        for y in (y0 + 0.25, y1 - 0.2):
            k.box((x, y, 0.09), (0.06, 0.06, 0.06), "metal_dark")
            k.cyl((x - 0.03, y, 0.055), (x + 0.03, y, 0.055), 0.055, segs=8, mat="tire_rubber", smooth=False)
    ob = k.to_object()
    col = collider("Dumpster", pts=[(x, y, z) for x in (-W / 2, W / 2) for y, z in prof]
                   + [(x, y, 0.0) for x in (-W / 2, W / 2) for y in (y0 + 0.12, y1 - 0.05)])
    return [ob, col], k


BUILDERS = {
    "dumpster": build_dumpster,
    "mailbox": build_mailbox,
    "picket_fence": build_picket_fence,
    "hydrant": build_hydrant,
    "traffic_light": build_traffic_light,
    "bus_stop": build_bus_stop,
    "road_sign_post": build_road_sign_post,
    "road_sign_speed": build_road_sign_speed,
    "road_sign_street": build_road_sign_street,
    "shopping_cart": build_shopping_cart,
    "newspaper_box": build_newspaper_box,
    "bench": build_bench,
}


# ----------------------------------------------------------------------------- C22 wear masks (lane roll-street, M-JD)
# Explicit per asset (fn.masks / fn.bevel win over the spec row and the --masks-default policy). Bevel budgets are
# min(gate 4 row, spec tris) because check_props.py holds the spec value. hydrant: masks live in its spec row (infra).
_NO_PAINT = {"chip": 0.0, "chip_metal": 0.0, "chip_patch": 0.0, "rust": 0.0, "decal_wear": 0.0}   # plastic / rubber
_WOOD = {"chip": 0.0, "chip_metal": 0.0, "chip_patch": 0.0, "rust": 0.0, "streaks": 0.3, "sun_fade": 0.5,
         "sun_fade_side": 0.6, "grime_color": "#3B3834", "dust_color": "#9C978E"}
_GALV = {"chip": 0.0, "chip_metal": 0.0, "chip_patch": 0.0}   # bare / galvanised steel: rust + grime, never paint chips
# dumpster: alley bin, lid slammed + kicked, rusty sheet, wet garbage grime, wheels in the mud
build_dumpster.masks = {"preset": "painted_steel_abandoned", "chip_exposure": 0.6, "grime": 0.75, "mud": 0.45,
                        "mud_height": 0.2, "px": 512,
                        "surf_plastic": dict(_NO_PAINT), "surf_rubber": dict(_NO_PAINT, dust=0.2),
                        "surf_steel_dirty": dict(_GALV, rust=0.5)}
build_dumpster.bevel = False   # bevel cannot fit 400 tris
# mailbox: painted steel box on a weathered wood post; chips on the box edges, door and flag handled
build_mailbox.masks = {"preset": "painted_steel", "chip": 0.5, "chip_exposure": 0.5, "rust": 0.35, "sun_fade": 0.5,
                       "mud": 0.35, "mud_height": 0.2, "px": 512,
                       "surf_wood_weathered": dict(_WOOD), "surf_steel_dirty": dict(_GALV, rust=0.45)}
build_mailbox.bevel = {"max_tris": 400}
# picket fence: painted WOOD: chips expose grey wood (not primer / metal), no rust, rain splash at the base
build_picket_fence.masks = {"preset": "painted_steel", "chip": 0.55, "chip_color": "#6E6458", "chip_metal": 0.0,
                            "chip_patch": 0.3, "rust": 0.0, "streaks": 0.3, "grime": 0.45, "sun_fade": 0.55,
                            "mud": 0.45, "mud_height": 0.2, "px": 512}
build_picket_fence.bevel = False   # bevel does not fit (320 tris, 600 budget, full bevel over)
# traffic light: galvanised pole, painted signal heads (sun-bleached), concrete footing
build_traffic_light.masks = {"preset": "bare_steel", "rust": 0.2, "streaks": 0.6, "mud": 0.25, "mud_height": 0.3,
                             "px": 1024,
                             "surf_paint_worn": {"chip": 0.35, "chip_metal": 0.3, "sun_fade": 0.45, "decal_wear": 0.3},
                             "surf_concrete_stained": {"rust": 0.0}}
build_traffic_light.bevel = {"segments": 1, "max_tris": 1200}
# bus stop: painted frame, kicked at the bench / posts, grimy glass corners, weathered wood bench, faded ads
build_bus_stop.masks = {"preset": "painted_steel", "chip": 0.45, "chip_exposure": 0.5, "grime": 0.55,
                        "decal_wear": 0.45, "sun_fade": 0.45, "mud": 0.3, "mud_height": 0.2, "px": 1024,
                        "surf_wood_weathered": dict(_WOOD)}
build_bus_stop.bevel = {"max_tris": 1500}
# road signs: galvanised post + plate, sun-faded worn sign face, road spray at the foot
_SIGN = {"preset": "bare_steel", "rust": 0.25, "streaks": 0.6, "decal_wear": 0.3, "sun_fade": 0.4, "mud": 0.35,
         "mud_height": 0.3, "px": 512}
build_road_sign_post.masks = dict(_SIGN)
build_road_sign_post.bevel = {"segments": 1, "max_tris": 200}
build_road_sign_speed.masks = dict(_SIGN)
build_road_sign_speed.bevel = {"max_tris": 200}
build_road_sign_street.masks = dict(_SIGN)
build_road_sign_street.bevel = {"max_tris": 300}
# shopping cart: abandoned chromed wire basket, rust blooming at the welds, plastic handle + rubber wheels
build_shopping_cart.masks = {"preset": "bare_steel", "rust": 0.45, "streaks": 0.5, "grime": 0.55, "dust": 0.4,
                             "mud": 0.35, "mud_height": 0.12, "px": 512,
                             "surf_plastic": dict(_NO_PAINT, sun_fade=0.5), "surf_rubber": dict(_NO_PAINT)}
build_shopping_cart.bevel = False   # wire frame: bevel does not fit
# newspaper box: coin box handled + kicked, faded decals, grime round the window
build_newspaper_box.masks = {"preset": "painted_steel", "chip": 0.5, "chip_exposure": 0.6, "rust": 0.35,
                             "decal_wear": 0.5, "sun_fade": 0.5, "grime": 0.55, "px": 512,
                             "surf_steel": dict(_GALV), "surf_steel_dirty": dict(_GALV, rust=0.45)}
build_newspaper_box.bevel = False   # bevel does not fit 300 tris
# bench: weathered slats (silver-grey tops), painted steel frame chipped at the feet
build_bench.masks = {"preset": "wood", "mud": 0.35, "mud_height": 0.15, "px": 512,
                     "surf_paint_worn": {"chip": 0.5, "chip_metal": 0.4, "chip_exposure": 0.6, "rust": 0.35,
                                         "streaks": 0.6, "sun_fade": 0.35}}
build_bench.bevel = {"segments": 1, "max_tris": 400}
