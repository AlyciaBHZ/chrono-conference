"""Act 2 (v2): one continuous 3D shot, 9.0-35.75 s.

The technology tree grows upward through the centuries while the camera climbs around it with the growth front.
Past AI it bursts into a crown whose edge is the open frontier: hollow nodes nobody has reached. The camera pulls
back; a million AI scientists fill the space around the tree, all wired through one sealed gate to a handful of
questions. The questions nobody chose flicker and go dark. The gate opens, the minds wire to each other and every
node on the frontier lights.

World: z up, the tree's root at the origin, 1400 at z = 0 and the AI node at z = Z_AI."""
import bpy, math, random
from mathutils import Vector, kdtree
import bl
from bl import C
import timeline as TL
from timeline import ss, sss, lerp, clamp
import sys

VERT = "--vert" in sys.argv
LABEL = 0.31 if VERT else 0.25          # frontier label size: larger in the 9:16 cut, which is mostly watched on phones

Z_AI = 4.2
TOPICS = [x["en"] for x in TL.SCRIPT["topics"]]


def zy(year):
    """height of a year on the trunk; stretched so the crowded 20th century gets room"""
    return Z_AI * clamp((year - 1400) / 617.0) ** 1.6


def trunk_pt(z):
    return Vector((0.09 * math.sin(1.1 * z + 0.4) + 0.03 * math.sin(2.9 * z), 0.07 * math.sin(0.8 * z + 1.3), z))


def walk(rnd, p0, d0, length, step, up_min, jitter, zmax=None):
    pts = [p0.copy()]; d = d0.normalized(); p = p0.copy()
    for _ in range(max(2, int(length / step))):
        d = (d + Vector((rnd.gauss(0, jitter), rnd.gauss(0, jitter), rnd.gauss(0, jitter)))).normalized()
        if d.z < up_min: d.z = up_min; d.normalize()
        p = p + d * step
        if zmax is not None and p.z > zmax: break
        pts.append(p.copy())
    return pts


def seg(a, b, step=0.4):
    """a straight line as a polyline of short pieces (long single segments make a slow BVH)"""
    a, b = Vector(a), Vector(b); n = max(1, int((b - a).length / step))
    return [tuple(a.lerp(b, i / n)) for i in range(n + 1)]


def cap_dir(rnd, max_polar):
    """a random unit vector within max_polar of +z, uniform on the cap"""
    c = rnd.uniform(math.cos(max_polar), 1.0); s = math.sqrt(1 - c * c); a = rnd.uniform(0, 2 * math.pi)
    return Vector((s * math.cos(a), s * math.sin(a), c))


# ---------------------------------------------------------------- camera path (shared with the 2D layer)
P_AI = trunk_pt(Z_AI)
CROWN = P_AI + Vector((0, 0, 0.9))         # centre of the crown and the frontier dome
GATE = P_AI + Vector((0, 0, 1.25))         # the one gate every wire runs through
_AZ = []


def _az_table():
    a = -2.05; t = 9.0; out = []
    while t <= TL.A5 + 0.1:
        out.append(a)
        rate = lerp(0.26, 0.075, ss(t, 15.0, 20.5)) + 0.035 * ss(t, 33.4, 35.7)
        a += rate * 0.01; t += 0.01
    return out


def azimuth(t):
    if not _AZ: _AZ.extend(_az_table())
    i = (t - 9.0) / 0.01; i0 = int(clamp(i, 0, len(_AZ) - 2)); f = clamp(i - i0)
    return lerp(_AZ[i0], _AZ[i0 + 1], f)


def camera_at(t):
    """(eye, target, f-stop)"""
    zf = zy(min(TL.front_year(t), 2017))
    track = trunk_pt(zf) - Vector((0, 0, 0.3))
    xb = sss(t, 15.3, 19.6)
    R = lerp(2.15, 10.0, xb); el = lerp(0.10, 0.25, xb); g = track.lerp(CROWN, xb)
    R = lerp(R, 11.0, ss(t, 19.6, 21.9))
    xd = sss(t, 21.5, 26.4); R = lerp(R, 19.5, xd); el = lerp(el, 0.31, xd)
    xe = sss(t, 27.0, 32.6); R = lerp(R, 17.0, xe); el = lerp(el, 0.22, xe); g = g.lerp(GATE, 0.7 * xe)
    xg = sss(t, 33.5, 35.75); R = lerp(R, 24.0, xg); el = lerp(el, 0.36, xg); g = g.lerp(CROWN, xg)
    a = azimuth(t)
    eye = g + Vector((R * math.cos(el) * math.cos(a), R * math.cos(el) * math.sin(a), R * math.sin(el)))
    return eye, g, lerp(lerp(2.0, 3.4, xb), 4.5, xd), R


def pick_labels(spots, crown):
    """{spot index: topic} for the frontier labels. While they are up (about 18-21.6 s) a label must stay in the
    frame, clear of the year readout and the super, off the crown's branches (crown: points along them), and clear of
    every other label; checked at five instants with the shot's own camera. While the camera is still pulling back
    (18.6 s) a label may enter from the edge, so only the later instants need it whole. The 9:16 cut (--vert) sees a
    different window on the same camera (vertical.py), so it picks its own spots: same topics, same rules, its own
    frame, readout and super."""
    W, H = 1920, 1080; fpx = 35 / 36 * W
    if VERT:
        import vertical as V
        OW, OH, size, edge, top = V.W, V.H, (32, 120), 50, 140
        year = lambda r: r[0] < 480 and r[1] < 450                     # the readout: H * 0.16, top left
        sup = lambda r: r[1] < 615 and r[3] > 345                      # the super, full width at H * 0.25
    else:
        OW, OH, size, edge, top = W, H, (24, 90), 70, 150
        year = lambda r: r[0] < 560 and r[1] < 320
        sup = lambda r: r[0] < 1330 and r[2] > 590 and r[1] < 615 and r[3] > 465
    views = []
    for t in (18.6, 19.2, 19.8, 20.4, 21.0):
        eye, g, _, _ = camera_at(t)
        q = (g - eye).to_track_quat("-Z", "Y")
        win = V.window(t) if VERT else (0, 0, W, H)
        views.append((t, eye, q, q.inverted(), q @ Vector((0, 1, 0)), win, OH / (win[3] - win[1])))

    def proj(v, p):
        """output pixels (x, y) and the scale from landscape pixels, or None behind the camera"""
        c = v[3] @ (p - v[1]); d = -c.z
        if d <= 0.5: return None
        x0, y0, _, _ = v[5]; s = v[6]
        return ((W / 2 + c.x / d * fpx - x0) * s, (H / 2 - c.y / d * fpx - y0) * s, d)

    crown = {v[0]: [c for c in (proj(v, p) for p in crown) if c] for v in views}

    def rects(p, text):
        out = []
        for v in views:
            a = proj(v, p - v[4] * 0.42)
            if a is None: return None
            # em size in pixels; the ui face sets about 0.36 em per character and its glyphs span about 0.6 em
            x, y, d = a; h = LABEL * fpx / d * v[6]; w = 0.36 * h * len(text)
            r = (x - w / 2, y - h * 0.32, x + w / 2, y + h * 0.32)
            if not size[0] <= h <= size[1]: return None
            if v[0] > 19 and not (r[0] > edge and r[2] < OW - edge and r[1] > top and r[3] < OH - top): return None
            if v[0] < 19.4 and year(r): return None
            if v[0] > 19.1 and sup(r): return None
            # text over the branches is hard to read: allow only a few branch points under the label
            hits = 0
            for c in crown[v[0]]:
                if r[0] - 10 < c[0] < r[2] + 10 and r[1] - 10 < c[1] < r[3] + 10: hits += 1
            if hits > 3: return None
            out.append(r)
        return out

    def clash(ra, rb, pad=24):
        return any(a[0] < b[2] + pad and b[0] < a[2] + pad and a[1] < b[3] + pad and b[1] < a[3] + pad
                   for a, b in zip(ra, rb))

    taken = []; out = {}
    for i, p in enumerate(spots):
        if len(out) == len(TOPICS): break
        text = TOPICS[len(out)]; r = rects(p, text)
        if r is None or any(clash(r, rr) for rr in taken): continue
        taken.append(r); out[i] = text
    return out


FADED = []


def fade(m):
    """emission colour × a factor that falls with distance from the camera (set per frame in set_fade)"""
    nt = m.node_tree; N = nt.nodes; em = N["E"]
    col = tuple(em.inputs["Color"].default_value)
    rgb = N.new("ShaderNodeRGB"); rgb.outputs[0].default_value = col
    cd = N.new("ShaderNodeCameraData")
    mr = N.new("ShaderNodeMapRange"); mr.name = "FADE"; mr.clamp = True
    vm = N.new("ShaderNodeVectorMath"); vm.operation = "MULTIPLY"
    nt.links.new(cd.outputs["View Distance"], mr.inputs["Value"])
    nt.links.new(rgb.outputs[0], vm.inputs[0]); nt.links.new(mr.outputs["Result"], vm.inputs[1])
    nt.links.new(vm.outputs[0], em.inputs["Color"])
    FADED.append(mr)
    return m


def set_fade(near, far, lo):
    for mr in FADED:
        mr.inputs["From Min"].default_value = near; mr.inputs["From Max"].default_value = far
        mr.inputs["To Min"].default_value = 1.0; mr.inputs["To Max"].default_value = lo


def build(act, pct=100, samples=16):
    bl.reset()
    bl.setup(pct, samples, world="#000000")
    FADED.clear()
    rnd = random.Random(1440)
    m_trunk = bl.m_emit("trunk", C["gold2"], 1.8)
    m_br = bl.m_emit("br", C["gold"], 0.95)
    m_sub = bl.m_emit("sub", C["gold"], 0.6)
    m_node = bl.m_emit("node", C["gold2"], 1.4)
    m_burst = bl.m_emit("burst", C["gold2"], 1.15)
    m_dust = bl.m_emit("dust", "#7d8597", 0.4)
    m_root = bl.m_emit("root", C["gold"], 0.45)
    for m in (m_trunk, m_br, m_sub, m_node, m_burst, m_dust, m_root): fade(m)
    growers = []   # (curve, z_start, z_end)
    nodes = []     # (sphere, z)
    bills = []     # objects that always face the camera: (object, anchor, offset in camera (right, up))

    # ---- trunk
    zs = [i * 0.03 for i in range(int(Z_AI / 0.03) + 2)]
    tr = bl.curve("trunk", [[tuple(trunk_pt(z)) for z in zs]], 0.016, m_trunk)
    growers.append((tr, 0.0, zs[-1]))
    # ---- roots: the millennia before 1400, there from the first frame
    rr = []
    for i in range(70):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(0.5, 1.0)
        d0 = Vector((math.cos(a) * r, math.sin(a) * r, -rnd.uniform(0.3, 1.0)))
        p = trunk_pt(-rnd.uniform(0.0, 0.25)); d = d0.normalized(); pts = [p.copy()]
        for _ in range(int(rnd.uniform(0.5, 1.6) / 0.04)):
            d = (d + Vector((rnd.gauss(0, .22), rnd.gauss(0, .22), rnd.gauss(0, .22)))).normalized()
            if d.z > -0.25: d.z = -0.25; d.normalize()          # roots only go down
            p = p + d * 0.04; pts.append(p.copy())
        if len(pts) >= 3: rr.append([tuple(p) for p in pts])
    bl.curve("roots", rr, 0.0045, m_root)
    bl.curve("taproot", [[tuple(trunk_pt(-z * 0.04)) for z in range(0, 40)]], 0.014, m_root)
    # ---- branches: more of them, and longer, as the centuries go on
    for i in range(190):
        u = rnd.random() ** 0.6
        zb = Z_AI * 0.97 * u
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(0.65, 1.0)
        d0 = Vector((math.cos(a) * r, math.sin(a) * r, rnd.uniform(0.25, 0.8)))
        pts = walk(rnd, trunk_pt(zb), d0, rnd.uniform(0.3, 0.6) + 1.0 * u, 0.035, 0.18, 0.26, Z_AI + 0.05)
        if len(pts) < 3: continue
        ob = bl.curve(f"br{i}", [[tuple(p) for p in pts]], rnd.uniform(0.004, 0.0065), m_br)
        growers.append((ob, pts[0].z, pts[-1].z))
        nodes.append((bl.sphere(f"n{i}", rnd.uniform(0.011, 0.018), m_node, sub=2, location=pts[-1]), pts[-1].z))
        for j in range(rnd.randint(0, 3)):
            k = rnd.randint(1, len(pts) - 1)
            b = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.uniform(0.2, 1.0)))
            sp = walk(rnd, pts[k], b, rnd.uniform(0.12, 0.45), 0.03, 0.15, 0.35, Z_AI + 0.05)
            if len(sp) < 3: continue
            so = bl.curve(f"sb{i}_{j}", [[tuple(p) for p in sp]], 0.003, m_sub)
            growers.append((so, sp[0].z, sp[-1].z))
            if rnd.random() < 0.5:
                nodes.append((bl.sphere(f"sn{i}{j}", 0.009, m_node, sub=1, location=sp[-1]), sp[-1].z))
    # ---- milestones on the trunk, labelled beside the node (alternating sides)
    ms = []
    for k, (yr, name, lab) in enumerate(TL.MILESTONES):
        p = trunk_pt(zy(yr))
        mr = bl.m_emit("msr", C["gold2"], 1.6)
        ring = bl.torus(f"ms{yr}", 0.065, 0.007, mr)
        core = bl.sphere(f"mc{yr}", 0.026, mr, sub=2, location=p)
        bills.append((ring, p, (0, 0)))
        ms.append(dict(z=p.z, objs=[ring, core], mats=[mr], yr=yr))
    # ---- the AI burst: fast branches up and out into a crown
    burst = []; crown_pts = []
    for i in range(120):
        d0 = cap_dir(rnd, math.radians(84))
        pts = walk(rnd, P_AI, d0, rnd.uniform(1.6, 3.4), 0.06, -0.25, 0.16)
        ob = bl.curve(f"bu{i}", [[tuple(p) for p in pts]], rnd.uniform(0.0035, 0.0065), m_burst)
        ob.data.bevel_factor_end = 0.0
        nd = bl.sphere(f"bn{i}", rnd.uniform(0.012, 0.02), m_node, sub=2, location=pts[-1])
        burst.append((ob, nd, rnd.uniform(0.0, 0.35)))
        crown_pts.extend(pts[::2])
    pulse_m = bl.m_emit("pulse", C["gold2"], 2.2)
    pulse = bl.torus("pulse", 0.07, 0.0035, pulse_m)
    bills.append((pulse, P_AI, (0, 0)))
    # ---- the frontier: hollow nodes on a dome around the crown
    spots = []
    while len(spots) < 42:
        d = cap_dir(rnd, math.radians(88))
        p = P_AI + d * rnd.uniform(3.9, 4.8)
        if all((p - q).length > 0.95 for q in spots): spots.append(p)
    # a handful of questions get chosen: well apart, on the camera-facing half while the wires grow
    chosen = [0, 9, 17, 26]
    topic = pick_labels(spots, crown_pts)
    print("frontier labels:", topic)
    fr = []
    for i, p in enumerate(spots):
        m = fade(bl.m_emit("fr", C["gold"], 0.7))
        R = rnd.uniform(0.09, 0.15)
        ring = bl.torus(f"fr{i}", R, 0.008, m)
        core = bl.sphere(f"frc{i}", R * 0.32, m, sub=1, location=p)
        bills.append((ring, p, (0, 0)))
        lab = lm = None
        if i in topic:
            lm = bl.m_emit("frl", C["muted"], 1.0)
            lab = bl.text(topic[i], "ui", LABEL, lm, ax="CENTER")
            bills.append((lab, p, (0, -R - 0.3)))
        fr.append(dict(p=p, ring=ring, core=core, m=m, lab=lab, lm=lm, i=i, d=rnd.uniform(0, 1.2),
                       chosen=i in chosen, miss=rnd.uniform(TL.MISSED[0], TL.MISSED[0] + 0.75)))
    # ---- dust, for parallax
    dpts = []
    while len(dpts) < 1400:
        p = Vector((rnd.uniform(-26, 26), rnd.uniform(-26, 26), rnd.uniform(-8, 20)))
        if (p - CROWN).length > 3.0: dpts.append(tuple(p))
    bl.points_spheres("dust", dpts, [rnd.uniform(0.012, 0.03) for _ in dpts], m_dust, sub=1)
    # ---- growth front glow
    fm = bl.m_emit("front", "#fff1cf", 4.0)
    front = bl.sphere("front", 0.022, fm, sub=2)

    # ================================================================ part two: the minds
    P = []
    while len(P) < 3400:
        p = Vector((rnd.uniform(-12, 12), rnd.uniform(-12, 12), rnd.uniform(-3.5, 14.0)))
        if ((p.x / 12) ** 2 + (p.y / 12) ** 2 + ((p.z - CROWN.z) / 8.8) ** 2) > 1: continue
        if (p - CROWN).length < 6.0: continue
        P.append(p)
    m_pt = bl.m_emit("mind", C["gold"], 1.2)
    m_pt2 = bl.m_emit("mind2", C["gold2"], 1.7)
    fade(m_pt); fade(m_pt2)
    near = [p for p in P if rnd.random() < 0.5]
    far = [p for p in P if p not in near]
    cloud_a = bl.points_gn("mindsA", near, 0.034, m_pt, sub=2)
    cloud_b = bl.points_gn("mindsB", far, 0.022, m_pt2, sub=2)
    # every wire runs through the gate
    m_wire = fade(bl.m_emit("wire", C["gold"], 0.32))
    wired = rnd.sample(P, 420)
    wires = bl.curve("wires", [seg(p, GATE) for p in wired], 0.0035, m_wire)
    wires.data.bevel_factor_end = 0.0
    m_beam = bl.m_emit("beam", C["gold2"], 1.6)
    beams = bl.curve("beams", [seg(GATE, spots[i]) for i in chosen], 0.012, m_beam)
    beams.data.bevel_factor_end = 0.0
    # the gate: a bright ring around a sealed dark disc
    m_gate = bl.m_emit("gate", C["gold2"], 1.8)
    gate = bl.torus("gate", 0.42, 0.03, m_gate, maj=64, minr=10)
    m_disc = bl.m_pbr("disc", "#14110b", rough=0.45, metal=0.5)
    dv = [(0.42 * math.cos(2 * math.pi * i / 48), 0.42 * math.sin(2 * math.pi * i / 48), -0.004) for i in range(48)]
    disc = bl.mesh_obj("disc", dv, [tuple(range(48))], m_disc)
    m_shock = bl.m_emit("shock", C["gold2"], 2.0)
    shock = bl.torus("shock", 0.42, 0.02, m_shock, maj=96, minr=8)
    bills += [(gate, GATE, (0, 0)), (disc, GATE, (0, 0)), (shock, GATE, (0, 0))]
    # questions far out in the cloud that nobody visits
    m_miss = []; miss = []
    for i in range(44):
        p = rnd.choice(P) + Vector((rnd.uniform(-.4, .4), rnd.uniform(-.4, .4), rnd.uniform(-.4, .4)))
        m = fade(bl.m_emit("miss", C["gold2"], 1.3)); m_miss.append(m)
        o = bl.torus(f"miss{i}", rnd.uniform(0.12, 0.2), 0.009, m)
        bills.append((o, p, (0, 0)))
        miss.append(dict(o=o, m=m, t_on=rnd.uniform(29.65, 30.35), t_off=rnd.uniform(30.55, 31.85)))
    # the open network: neighbours wire to neighbours, growing outward from the gate
    kd = kdtree.KDTree(len(P))
    for i, p in enumerate(P): kd.insert(p, i)
    kd.balance()
    edges = set()
    for i, p in enumerate(P):
        for (co, j, d) in kd.find_n(p, 4)[1:]:
            if d < 2.2: edges.add((min(i, j), max(i, j)))
    shells = [[] for _ in range(6)]
    for i, j in edges:
        a, b = P[i], P[j]
        if (a - GATE).length > (b - GATE).length: a, b = b, a
        k = min(5, int(max(0.0, (a - GATE).length - 5.5) / 1.5))
        shells[k].append(seg(a, b))
    m_net = [fade(bl.m_emit("net", C["gold"], 0.75)) for _ in shells]
    nets = []
    for k, sp in enumerate(shells):
        if not sp: continue
        o = bl.curve(f"net{k}", sp, 0.004, m_net[k]); o.data.bevel_factor_end = 0.0
        nets.append((o, m_net[k], k))
    # the gate reaches every question, and every question reaches its nearest minds
    m_spoke = bl.m_emit("spoke", C["gold2"], 1.1)
    spokes = bl.curve("spokes", [seg(GATE, p) for p in spots], 0.006, m_spoke)
    spokes.data.bevel_factor_end = 0.0
    reach = []
    for p in spots:
        for (co, j, d) in kd.find_n(p, 3): reach.append(seg(p, co))
    m_reach = fade(bl.m_emit("reach", C["gold"], 0.8))
    reach_o = bl.curve("reach", reach, 0.004, m_reach); reach_o.data.bevel_factor_end = 0.0

    cam = bl.camera(35, dof=2.0)
    focus = bl.empty("focus"); cam.data.dof.focus_object = focus

    def update(t):
        # ---- camera first: the billboards need its orientation
        eye, g, fst, Rc = camera_at(t)
        set_fade(Rc * 0.75, Rc * 2.1, 0.22)
        bl.look(cam, eye, g); focus.location = g; cam.data.dof.aperture_fstop = fst
        q = (g - eye).to_track_quat("-Z", "Y"); rot = q.to_euler()
        right, up = q @ Vector((1, 0, 0)), q @ Vector((0, 1, 0))
        for o, anchor, (dx, dy) in bills:
            o.location = anchor + right * dx + up * dy; o.rotation_euler = rot
        # ---- the tree
        fy = TL.front_year(t); zf = zy(min(fy, 2017))
        for ob, z0, z1 in growers:
            gr = clamp((zf - z0) / max(1e-4, z1 - z0))
            ob.data.bevel_factor_end = gr; ob.hide_render = gr <= 0.001
        for ob, z in nodes:
            s = ss(zf, z - 0.01, z + 0.06); ob.scale = (s, s, s); ob.hide_render = s <= 0.01
        for m in ms:
            a = ss(zf, m["z"] - 0.03, m["z"] + 0.08)
            for o in m["objs"]: o.hide_render = a <= 0.01
            bl.set_a(m["mats"][0], a)
            if m["yr"] == 2017:
                bl.set_e(m["mats"][0], 1.6 + 4.0 * ss(t, 14.85, 15.0) * (1 - ss(t, 15.1, 16.0)))
        b = TL.burst(t)
        for ob, nd, delay in burst:
            gr = clamp((b - delay) / (1 - delay)) if b > delay else 0.0
            ob.data.bevel_factor_end = gr; ob.hide_render = gr <= 0.001
            s = ss(gr, 0.92, 1.0); nd.scale = (s, s, s); nd.hide_render = s <= 0.01
        ps = ss(t, 14.9, 15.9)
        pulse.hide_render = not (14.9 <= t <= 15.9)
        pulse.scale = (1 + 7 * ps,) * 3; bl.set_a(pulse_m, (1 - ps) ** 2)
        front.hide_render = t > 15.4; front.location = trunk_pt(zf)
        # the tree dims a little while the minds hold the stage, and lights fully when the frontier opens
        dim = 1 - 0.35 * ss(t, 22.0, 24.0) + 0.35 * ss(t, 34.0, 35.2)
        bl.set_e(m_trunk, 1.8 * dim); bl.set_e(m_br, 0.95 * dim); bl.set_e(m_burst, 1.15 * dim)
        # ---- the frontier
        for f in fr:
            a = ss(t, TL.FRONTIER[0] + f["d"], TL.FRONTIER[0] + 1.0 + f["d"])
            e = 0.7
            if f["chosen"]:
                e += 2.2 * ss(t, 27.2, 28.0) * (1 - ss(t, 33.0, 33.8))
            else:
                # the questions nobody chose flicker, then go dark until the gate opens
                fl = ss(t, f["miss"], f["miss"] + 0.25) * (1 - ss(t, f["miss"] + 0.5, f["miss"] + 1.4))
                e += 1.8 * fl
                a *= 1 - 0.85 * ss(t, f["miss"] + 0.5, f["miss"] + 1.4) * (1 - ss(t, 34.0, 34.8))
            e += 2.4 * ss(t, 34.1 + 0.02 * f["i"], 34.7 + 0.02 * f["i"])     # reached: every node lights
            for o in (f["ring"], f["core"]): o.hide_render = a <= 0.01
            f["core"].scale = (ss(t, 34.1, 34.9),) * 3 if not f["chosen"] else (max(ss(t, 27.4, 28.0), ss(t, 34.1, 34.9)),) * 3
            bl.set_a(f["m"], a); bl.set_e(f["m"], e)
            if f["lab"] is not None:
                la = a * (1 - ss(t, 20.6, 21.6))
                f["lab"].hide_render = la <= 0.01; bl.set_a(f["lm"], la)
        # ---- the minds
        a_in = ss(t, 21.85, 23.35)
        for o in (cloud_a, cloud_b): o.hide_render = a_in <= 0.001
        bl.set_a(m_pt, a_in); bl.set_a(m_pt2, a_in)
        tw = 1.0 + 0.1 * math.sin(t * 2.3)
        bl.set_e(m_pt, 1.2 * tw); bl.set_e(m_pt2, 1.7 * (2 - tw))
        gw = sss(t, *TL.WIRES)
        wires.data.bevel_factor_end = gw; wires.hide_render = gw <= 0.001 or t > 33.4
        bl.set_a(m_wire, 1.0 - ss(t, 32.15, 33.25)); bl.set_e(m_wire, 0.32 + 0.16 * ss(t, 27.8, 28.8))
        gb = ss(t, 27.3, 28.0)
        beams.data.bevel_factor_end = gb; beams.hide_render = gb <= 0.001 or t > 33.4
        bl.set_a(m_beam, 1.0 - ss(t, 32.15, 33.25))
        # the gate
        op = sss(t, *TL.GATE_OPEN)
        ga = ss(t, 25.4, 26.3)
        gate.hide_render = disc.hide_render = ga <= 0.001 or op > 0.55
        bl.set_e(m_gate, 1.6 + 1.0 * ss(t, 27.8, 28.8) + 2.2 * ss(t, 32.0, 32.4) * (1 - ss(t, 32.6, 33.3)))
        bl.set_a(m_gate, ga * (1 - ss(op, 0.0, 0.5))); bl.set_a(m_disc, ga * (1 - ss(op, 0.0, 0.45)))
        gate.scale = (1 + 0.5 * op,) * 3; disc.scale = (1 - 0.9 * op,) * 3
        sk = ss(t, 32.55, 33.9)
        shock.hide_render = not (32.55 <= t <= 33.9)
        shock.scale = (1 + 26 * sk ** 0.7,) * 3; bl.set_a(m_shock, (1 - sk) ** 1.5)
        for mm in miss:
            a = ss(t, mm["t_on"], mm["t_on"] + 0.3) * (1 - ss(t, mm["t_off"], mm["t_off"] + 0.25))
            mm["o"].hide_render = a <= 0.01; bl.set_a(mm["m"], a)
        # the network
        nb = sss(t, *TL.MESH_GROW)
        spokes.data.bevel_factor_end = ss(t, 33.4, 34.3); spokes.hide_render = t < 33.4
        reach_o.data.bevel_factor_end = ss(t, 34.0, 34.8); reach_o.hide_render = t < 34.0
        for o, m, k in nets:
            gk = clamp(nb * 6.0 - k * 0.85)
            o.data.bevel_factor_end = gk; o.hide_render = gk <= 0.001
    return update
