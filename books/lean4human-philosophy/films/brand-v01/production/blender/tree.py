"""Act 2: the technology tree. Time runs along +x; the growth front lights it; past AI it bursts into the frontier."""
import bpy, math, random
from mathutils import Vector
import bl
from bl import C
import timeline as TL
from timeline import ss, sss, lerp, clamp

TOPICS = ["entanglement", "prime gaps", "Ramsey bounds", "spin glasses", "Bell inequalities", "graph colouring",
          "quantum channels", "Hamiltonian spectra", "sphere packing", "random matrices"]
RING_DIVE = Vector((8.55, 0.0, 0.1))     # the "entanglement" node the camera dives into


def trunk_pt(x):
    return Vector((x, 0.07 * math.sin(1.25 * x) + 0.03 * math.sin(3.1 * x), 0.06 * math.sin(0.8 * x + 1.0)))


def walk(rnd, p0, d0, length, step, bias_x, jitter):
    pts = [p0.copy()]; d = d0.normalized(); p = p0.copy(); n = max(2, int(length / step))
    for _ in range(n):
        d = (d + Vector((rnd.gauss(0, jitter), rnd.gauss(0, jitter), rnd.gauss(0, jitter)))).normalized()
        if d.x < bias_x: d.x = bias_x; d.normalize()
        p = p + d * step; pts.append(p.copy())
    return pts


def build(act, pct=100, samples=16):
    bl.reset()
    bl.setup(pct, samples, world="#000000")
    rnd = random.Random(1440)
    m_trunk = bl.m_emit("trunk", C["gold2"], 1.7)
    m_br = bl.m_emit("br", C["gold"], 0.95)
    m_sub = bl.m_emit("sub", C["gold"], 0.6)
    m_node = bl.m_emit("node", C["gold2"], 1.4)
    m_burst = bl.m_emit("burst", C["gold2"], 1.15)
    m_dust = bl.m_emit("dust", "#7d8597", 0.35)
    growers = []   # (curve object, x_start, x_end, kind)
    nodes = []     # (sphere object, x, kind)

    # trunk
    X_AI = TL.year_x(2017)
    xs = [i * 0.04 for i in range(int(X_AI / 0.04) + 2)]
    tr = bl.curve("trunk", [[tuple(trunk_pt(x)) for x in xs]], 0.011, m_trunk)
    growers.append((tr, 0.0, xs[-1], "trunk"))
    # branches: denser as time goes on
    for i in range(170):
        u = rnd.random() ** 0.55
        yb = 1405 + u * (2012 - 1405); xb = TL.year_x(yb)
        a = rnd.uniform(0, 2 * math.pi)
        d0 = Vector((rnd.uniform(0.5, 1.0), math.cos(a) * rnd.uniform(0.5, 1.0), math.sin(a) * rnd.uniform(0.4, 0.9)))
        L = rnd.uniform(0.25, 0.75) + 0.6 * u
        pts = walk(rnd, trunk_pt(xb), d0, L, 0.035, 0.35, 0.28)
        pts = [p for p in pts if p.x <= X_AI + 0.05] or pts[:2]
        if len(pts) < 2: continue
        ob = bl.curve(f"br{i}", [[tuple(p) for p in pts]], rnd.uniform(0.0035, 0.0055), m_br)
        growers.append((ob, pts[0].x, pts[-1].x, "br"))
        nodes.append((bl.sphere(f"n{i}", rnd.uniform(0.009, 0.015), m_node, sub=2, location=pts[-1]), pts[-1].x, "n"))
        for j in range(rnd.randint(0, 3)):
            k = rnd.randint(1, len(pts) - 1)
            b = Vector((rnd.uniform(0.4, 1.0), rnd.gauss(0, 1), rnd.gauss(0, 1)))
            sp = walk(rnd, pts[k], b, rnd.uniform(0.12, 0.4), 0.03, 0.3, 0.35)
            sp = [p for p in sp if p.x <= X_AI + 0.05]
            if len(sp) < 2: continue
            so = bl.curve(f"sb{i}_{j}", [[tuple(p) for p in sp]], 0.0025, m_sub)
            growers.append((so, sp[0].x, sp[-1].x, "sub"))
            if rnd.random() < 0.5:
                nodes.append((bl.sphere(f"sn{i}{j}", 0.007, m_node, sub=1, location=sp[-1]), sp[-1].x, "n"))
    # milestones
    ms = []
    for (yr, name, lab) in TL.MILESTONES:
        x = TL.year_x(yr); p = trunk_pt(x)
        mr = bl.m_emit("msr", C["gold2"], 1.6)
        ring = bl.torus(f"ms{yr}", 0.05, 0.0055, mr, loc=p, rot=(math.pi / 2, 0, 0))
        core = bl.sphere(f"mc{yr}", 0.02, mr, sub=2, location=p)
        mt = bl.m_emit("mst", C["ink"], 1.0); mn = bl.m_emit("msn", C["muted"], 1.0)
        t1 = bl.text(lab, "disp-sb", 0.12, mt, loc=p + Vector((0, -0.02, 0.12)), rot=(math.pi / 2, 0, 0), ax="CENTER")
        t2 = bl.text(name, "ui", 0.07, mn, loc=p + Vector((0, -0.02, -0.13)), rot=(math.pi / 2, 0, 0), ax="CENTER")
        ms.append(dict(x=x, objs=[ring, core, t1, t2], mats=[mr, mt, mn], yr=yr))
    # the AI burst: fast branches out to the frontier
    burst = []
    pAI = trunk_pt(X_AI)
    for i in range(90):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(0.2, 1.0)
        d0 = Vector((1.0, math.cos(a) * r * 1.4, math.sin(a) * r))
        pts = walk(rnd, pAI, d0, rnd.uniform(0.7, 1.6), 0.05, 0.45, 0.18)
        ob = bl.curve(f"bu{i}", [[tuple(p) for p in pts]], rnd.uniform(0.003, 0.006), m_burst)
        ob.data.bevel_factor_end = 0.0
        delay = rnd.uniform(0.0, 0.35)
        nd = bl.sphere(f"bn{i}", rnd.uniform(0.01, 0.017), m_node, sub=2, location=pts[-1])
        burst.append((ob, nd, delay))
    pulse_m = bl.m_emit("pulse", C["gold2"], 2.2)
    pulse = bl.torus("pulse", 0.05, 0.004, pulse_m, loc=pAI, rot=(math.pi / 2, 0, 0))
    # the frontier: hollow nodes nobody has reached
    fr = []
    spots = [RING_DIVE]
    while len(spots) < 30:
        p = Vector((rnd.uniform(8.0, 10.6), rnd.uniform(-1.6, 1.6), rnd.uniform(-1.0, 1.0)))
        if all((p - q).length > 0.42 for q in spots): spots.append(p)
    for i, p in enumerate(spots):
        m = bl.m_emit("fr", C["gold"], 0.7)
        R = 0.07 if i == 0 else rnd.uniform(0.045, 0.09)
        ring = bl.torus(f"fr{i}", R, 0.005, m, loc=p, rot=(math.pi / 2, 0, 0))
        lab = None
        if i < len(TOPICS):
            lm = bl.m_emit("frl", C["muted"], 1.0)
            lab = bl.text(TOPICS[i], "ui", 0.11, lm, loc=p + Vector((0, -0.01, -R - 0.1)), rot=(math.pi / 2, 0, 0), ax="CENTER")
            fr.append(dict(ring=ring, m=m, lab=lab, lm=lm, i=i, d=rnd.uniform(0, 1.2)))
        else:
            fr.append(dict(ring=ring, m=m, lab=None, lm=None, i=i, d=rnd.uniform(0, 1.2)))
    # dust for depth
    dpts = [(rnd.uniform(-3, 13), rnd.uniform(-1, 9), rnd.uniform(-4, 4)) for _ in range(900)]
    dpts = [p for p in dpts if abs(p[1]) > 0.8 or abs(p[2]) > 0.8]
    bl.points_spheres("dust", dpts, [rnd.uniform(0.004, 0.009) for _ in dpts], m_dust, sub=1)
    # growth front glow
    fm = bl.m_emit("front", "#fff1cf", 4.0)
    front = bl.sphere("front", 0.016, fm, sub=2)
    cam = bl.camera(35)

    def update(t):
        fy = TL.front_year(t); fx = TL.year_x(min(fy, 2017))
        for ob, x0, x1, kind in growers:
            g = clamp((fx - x0) / max(1e-4, x1 - x0))
            ob.data.bevel_factor_end = g
            ob.hide_render = g <= 0.001
        for ob, x, kind in nodes:
            s = ss(fx, x - 0.01, x + 0.06)
            ob.scale = (s, s, s); ob.hide_render = s <= 0.01
        for m in ms:
            a = ss(fx, m["x"] - 0.03, m["x"] + 0.08)
            for o in m["objs"]: o.hide_render = a <= 0.01
            for mm in m["mats"]: bl.set_a(mm, a)
            if m["yr"] == 2017:
                bl.set_e(m["mats"][0], 1.6 + 4.0 * ss(t, 14.85, 15.0) * (1 - ss(t, 15.1, 16.0)))
        b = TL.burst(t)
        for ob, nd, delay in burst:
            g = clamp((b - delay) / (1 - delay)) if b > delay else 0.0
            ob.data.bevel_factor_end = g; ob.hide_render = g <= 0.001
            s = ss(g, 0.92, 1.0); nd.scale = (s, s, s); nd.hide_render = s <= 0.01
        ps = ss(t, 14.9, 15.9)
        pulse.hide_render = not (14.9 <= t <= 15.9)
        pulse.scale = (1 + 6 * ps, 1 + 6 * ps, 1 + 6 * ps); bl.set_a(pulse_m, 1 - ps)
        # front
        front.hide_render = t > 15.4
        front.location = trunk_pt(fx)
        # frontier
        for f in fr:
            a = ss(t, 17.4 + f["d"], 18.4 + f["d"])
            f["ring"].hide_render = a <= 0.01; bl.set_a(f["m"], a)
            if f["i"] == 0:
                bl.set_e(f["m"], lerp(0.7, 2.6, ss(t, 22.6, 23.8)))
            if f["lab"] is not None:
                la = a * (1 - (ss(t, 23.0, 23.5) if f["i"] == 0 else ss(t, 22.3, 22.9)))
                f["lab"].hide_render = la <= 0.01; bl.set_a(f["lm"], la)
        # camera
        tgt_track = trunk_pt(fx) + Vector((0.32, 0, 0.02))
        e_track = tgt_track + Vector((-0.75, -2.1, 0.42))
        e_wide, g_wide = Vector((5.4, -9.3, 1.7)), Vector((5.6, 0.2, 0.1))
        e_wide2 = e_wide + Vector((0.4, 0.9, -0.1))
        if t < 15.6:
            e, g = e_track, tgt_track
        else:
            x = sss(t, 15.6, 19.4)
            fx2 = TL.year_x(2017)
            et = trunk_pt(fx2) + Vector((0.32, 0, 0.02)) + Vector((-0.75, -2.1, 0.42))
            gt = trunk_pt(fx2) + Vector((0.32, 0, 0.02))
            e = et.lerp(e_wide, x).lerp(e_wide2, ss(t, 19.4, 22.4) * 0.6); g = gt.lerp(g_wide, x)
            if t > 22.3:
                y = clamp((t - 22.3) / 2.1); y = y ** 1.7
                e_end = RING_DIVE + Vector((0, 0.35, 0)); g_end = RING_DIVE + Vector((0, 1.5, 0))
                e = e.lerp(e_end, y); g = g.lerp(g_end, ss(t, 22.3, 23.6))
        bl.look(cam, e, g)
        cam.data.lens = 35
    return update
