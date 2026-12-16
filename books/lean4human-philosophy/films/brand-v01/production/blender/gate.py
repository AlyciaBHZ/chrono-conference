"""Act 4: a million minds, all wired to one sealed gate. The gate opens into the mark; the minds wire to each other."""
import bpy, math, random
from mathutils import Vector, kdtree
import bl
from bl import C
import mark as MK
import timeline as TL
from timeline import ss, sss, lerp, clamp

SIZE = 1.3   # gate width (world units)


def poly_curve(name, pts2d, radius, mat, cyclic=True, y=0.0):
    pts = [(MK.w(p, SIZE)[0], y, MK.w(p, SIZE)[1]) for p in pts2d]
    return bl.curve(name, [pts], radius, mat, cyclic=cyclic)


def build(act, pct=100, samples=16):
    bl.reset()
    bl.setup(pct, samples, world="#000000")
    rnd = random.Random(39)
    # ---- the minds
    P = []
    while len(P) < 3200:
        x, y, z = rnd.uniform(-8, 8), rnd.uniform(-3, 5), rnd.uniform(-3.6, 3.6)
        if (x / 8) ** 2 + ((y - 1) / 4) ** 2 + (z / 3.6) ** 2 > 1: continue
        if math.hypot(x, z) < 1.1 and y < 1.5: continue
        P.append(Vector((x, y, z)))
    m_pt = bl.m_emit("mind", C["gold"], 1.1)
    m_pt2 = bl.m_emit("mind2", C["gold2"], 1.6)
    near = [p for p in P if rnd.random() < 0.5]
    far = [p for p in P if p not in near]
    cloud_a = bl.points_gn("mindsA", near, 0.017, m_pt)
    cloud_b = bl.points_gn("mindsB", far, 0.011, m_pt2)
    # ---- wires to the gate
    m_wire = bl.m_emit("wire", C["gold"], 0.32)
    wired = rnd.sample(P, 520)
    wires = bl.curve("wires", [[tuple(p), (p.x * 0.06, 0.0, p.z * 0.06)] for p in wired], 0.0019, m_wire)
    wires.data.bevel_factor_end = 0.0
    # ---- missed discoveries: hollow rings far out that nobody visits
    m_miss = []
    miss = []
    for i in range(46):
        while True:
            p = Vector((rnd.uniform(-7.5, 7.5), rnd.uniform(-2, 4), rnd.uniform(-3.3, 3.3)))
            if math.hypot(p.x, p.z) > 3.0: break
        m = bl.m_emit("miss", C["gold2"], 1.2); m_miss.append(m)
        r = bl.torus(f"miss{i}", rnd.uniform(0.07, 0.12), 0.006, m, loc=p, rot=(math.pi / 2, 0, 0))
        miss.append(dict(o=r, m=m, t_on=rnd.uniform(46.9, 47.6), t_off=rnd.uniform(47.8, 49.1)))
    # ---- the gate: 8 edge segments, a sealed plate, the mark behind it
    m_gate = bl.m_emit("gate", C["gold2"], 1.8)
    segs = []
    for i in range(8):
        a, b = MK.OCT[i], MK.OCT[(i + 1) % 8]
        o = poly_curve(f"edge{i}", [a, b], 0.036, m_gate, cyclic=False)
        mid = Vector(((a[0] + b[0]) / 2 - 16, 0, 16 - (a[1] + b[1]) / 2)).normalized()
        segs.append((o, mid))
    m_plate = bl.m_pbr("plate", "#1d1810", rough=0.4, metal=0.6, alpha=1.0)
    pv = [(MK.w(p, SIZE)[0], 0.01, MK.w(p, SIZE)[1]) for p in MK.INNER]
    plate = bl.mesh_obj("plate", pv, [tuple(range(8))[::-1]], m_plate)
    m_mark = bl.m_emit("mark", C["gold2"], 0.0)
    r_ts = MK.TS_W / 2 / 32 * SIZE
    mk = [poly_curve("tsv", [(8.6, 8.2), (8.6, 23.8)], r_ts, m_mark, cyclic=False, y=0.04),
          poly_curve("tsh", [(8.6, 16.0), (18.3, 16.0)], r_ts, m_mark, cyclic=False, y=0.04),
          bl.mesh_obj("dia", [(MK.w(p, SIZE)[0], -0.02, MK.w(p, SIZE)[1]) for p in MK.DIA], [(0, 1, 2, 3)], m_mark)]
    m_in = bl.m_emit("inner", C["gold"], 0.0)
    inner = poly_curve("inner", MK.INNER, MK.INNER_W / 2 / 32 * SIZE, m_in, y=0.04)
    gl = bl.point_light("gatelight", (0, -0.4, 0), 0.0, "#ffcf7a", radius=0.3)
    # ---- the open network: neighbours wire to neighbours, growing outward from the gate
    kd = kdtree.KDTree(len(P))
    for i, p in enumerate(P): kd.insert(p, i)
    kd.balance()
    edges = set()
    for i, p in enumerate(P):
        for (co, j, d) in kd.find_n(p, 4)[1:]:
            if d < 1.15: edges.add((min(i, j), max(i, j)))
    shells = [[] for _ in range(6)]
    for i, j in edges:
        a, b = P[i], P[j]
        if a.length > b.length: a, b = b, a
        k = min(5, int(a.length / 1.45))
        shells[k].append([tuple(a), tuple(b)])
    for i in range(len(P[:0])): pass
    m_net = [bl.m_emit("net", C["gold"], 0.75) for _ in shells]
    nets = []
    for k, sp in enumerate(shells):
        if not sp: continue
        o = bl.curve(f"net{k}", sp, 0.0022, m_net[k]); o.data.bevel_factor_end = 0.0
        nets.append((o, m_net[k], k))
    # from the gate to the first ring of minds
    spokes = bl.curve("spokes", [[(p.x * 0.07, 0, p.z * 0.07), tuple(p)] for p in P if p.length < 2.2][:160], 0.0024, m_net[0])
    spokes.data.bevel_factor_end = 0.0
    cam = bl.camera(35)

    def update(t):
        a_in = ss(t, 39.1, 40.6)
        bl.set_a(m_pt, a_in); bl.set_a(m_pt2, a_in)
        tw = 1.0 + 0.1 * math.sin(t * 2.3)
        bl.set_e(m_pt, 1.1 * tw); bl.set_e(m_pt2, 1.6 * (2 - tw))
        # wires grow in, then fade as the gate opens
        g = sss(t, 43.0, 45.2)
        wires.data.bevel_factor_end = g; wires.hide_render = g <= 0.001 or t > 50.6
        bl.set_a(m_wire, 1.0 - ss(t, 49.4, 50.5))
        bl.set_e(m_wire, 0.32 + 0.14 * ss(t, 45.0, 46.0))
        # missed rings
        for m in miss:
            a = ss(t, m["t_on"], m["t_on"] + 0.3) * (1 - ss(t, m["t_off"], m["t_off"] + 0.25))
            m["o"].hide_render = a <= 0.01; bl.set_a(m["m"], a)
        # gate
        open_ = sss(t, *TL.GATE_OPEN)
        bl.set_e(m_gate, 1.4 + 1.2 * ss(t, 43.5, 45.5) + 1.5 * ss(t, 49.2, 49.6) * (1 - ss(t, 49.8, 51.0)))
        for o, d in segs:
            o.location = d * (2.4 * open_ ** 1.4)
            o.rotation_euler = (0, open_ * 0.6 * (1 if d.x >= 0 else -1), 0)
        bl.set_a(m_gate, 1.0 - ss(t, 50.2, 51.0))
        plate.hide_render = open_ > 0.6
        bl.set_a(m_plate, 1.0 - ss(open_, 0.0, 0.6))
        bl.set_e(m_mark, 2.4 * ss(t, 49.6, 50.6))
        bl.set_e(m_in, 0.45 * ss(t, 49.9, 50.8))
        gl.data.energy = 25 * ss(t, 49.6, 50.6)
        # the network
        b = sss(t, *TL.MESH_GROW)
        spokes.data.bevel_factor_end = ss(t, 50.6, 51.4); spokes.hide_render = t < 50.6
        for o, m, k in nets:
            gk = clamp(b * 6.0 - k * 0.85)
            o.data.bevel_factor_end = gk; o.hide_render = gk <= 0.001
        # camera
        x1 = sss(t, 39.0, 46.3)
        e = Vector((0.9, -5.2, 0.7)).lerp(Vector((0.0, -14.0, 2.0)), x1)
        x2 = sss(t, 46.6, 50.4)
        e = e.lerp(Vector((0.0, -6.8, 0.55)), x2)
        x3 = sss(t, 50.6, 53.4)
        e = e.lerp(Vector((-2.6, -12.5, 2.6)), x3)
        g = Vector((0, 0.4, 0)).lerp(Vector((0, 0, 0)), x2)
        bl.look(cam, e, g)
    return update
