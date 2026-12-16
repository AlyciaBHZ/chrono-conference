"""Act 3: the line. The real arXiv page; the numbers that said two; the exact point above it; the Lean declaration."""
import bpy, math, random, os
from mathutils import Vector
import bl
from bl import C
import timeline as TL
from timeline import ss, sss, lerp, clamp

ASSET = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "")
PW, PH = 0.216, 0.2795                     # US letter, the arXiv PDF page
CX = 50.0                                   # the chart lives here
LX = 100.0                                  # the Lean card lives here
ADV = 0.386


def pdf_xy(x, y):
    return ((x / 612 - 0.5) * PW, (0.5 - y / 792) * PH)


def build(act, pct=100, samples=16):
    bl.reset()
    bl.setup(pct, samples, world="#000000")
    rnd = random.Random(2)
    # ------------------------------------------------ 3a paper
    bl.plane("table", 3, 3, bl.m_pbr("slate", "#0b0c0e", rough=0.55), loc=(0, 0, -0.0005))
    paper = bl.plane("page9", PW, PH, bl.m_image("p9", ASSET + "page9.png", emissive=False, rough=0.85), loc=(0, 0, 0))
    paper.rotation_euler = (0, 0, math.radians(-4))
    bl.area_light("key", (-0.35, -0.25, 0.55), (0.02, 0.05, 0), 9, "#fff1d8", size=0.35)
    bl.area_light("fill", (0.5, 0.4, 0.4), (0, 0, 0), 1.2, "#9fb3d6", size=0.6)
    hm = bl.m_pbr("hl", "#ffcf4a", rough=0.7, alpha=0.42)
    hl = []
    for (x0, y0, x1, y1, ta, tb) in [(361.5, 66.2, 561.0, 77.4, 25.35, 25.95), (314.0, 78.0, 404.0, 87.6, 25.95, 26.35),
                                    (314.0, 97.8, 561.0, 108.2, 26.9, 27.2), (314.0, 109.2, 561.0, 120.0, 27.2, 27.5),
                                    (314.0, 120.6, 522.0, 131.6, 27.5, 27.8)]:
        ax, ay = pdf_xy(x0, y0); bx, by = pdf_xy(x1, y1)
        w, h = bx - ax, ay - by
        q = bl.mesh_obj("hl", [(0, -h / 2, 0), (w, -h / 2, 0), (w, h / 2, 0), (0, h / 2, 0)], [(0, 1, 2, 3)], hm,
                        parent=paper, loc=(ax, (ay + by) / 2, 0.0003))
        hl.append((q, ta, tb))
    # ------------------------------------------------ 3b chart
    m_line = bl.m_emit("cline", C["gold2"], 1.6)
    conj = bl.curve("conj", [[(CX - 1.62, 0, 0), (CX + 1.62, 0, 0)]], 0.006, m_line)
    m_lab = bl.m_emit("clab", C["gold2"], 1.0)
    conj_lab = bl.text("2 · conjectured", "ui-m", 0.085, m_lab, loc=(CX - 1.25, -0.002, 0.0), rot=(math.pi / 2, 0, 0), ay="BOTTOM")
    m_ceil = bl.m_emit("ceil", C["muted"], 0.6)
    dashes = [[(CX - 1.62 + i * 0.1, 0, 0), (CX - 1.62 + i * 0.1 + 0.055, 0, 0)] for i in range(33)]
    ceil = bl.curve("ceil", dashes, 0.0035, m_ceil)
    ceil_lab = bl.text("log₂5 ≈ 2.32 · proven ceiling", "ui", 0.075, bl.m_emit("ceill", C["muted"], 1.0),
                       loc=(CX + 1.6, -0.002, 0), rot=(math.pi / 2, 0, 0), ax="RIGHT", ay="BOTTOM")
    tick_m = [bl.m_emit("tk", C["muted"], 0.9) for _ in range(14)]
    grid_m = [bl.m_emit("gd", "#2a2e38", 1.0) for _ in range(14)]
    ticks = [bl.text("", "mono", 0.068, tick_m[i], loc=(CX - 1.6, -0.002, 0), rot=(math.pi / 2, 0, 0), ay="BOTTOM") for i in range(14)]
    grids = [bl.curve(f"g{i}", [[(CX - 1.62, 0.02, 0), (CX + 1.62, 0.02, 0)]], 0.0015, grid_m[i]) for i in range(14)]
    vis = bl.text("visualization · numerical samples", "mono", 0.05, bl.m_emit("visl", "#6d6a63", 1.0), loc=(CX - 1.6, 0, 0.66), rot=(math.pi / 2, 0, 0))
    m_pt = bl.m_emit("pt", C["gold"], 1.2)
    pts = []
    vals = sorted([2.0 - abs(rnd.gauss(0, 0.05)) - 0.004 for _ in range(259)])
    vals = [min(v, 1.9709) for v in vals]; vals[-1] = 1.97092
    for i, v in enumerate(vals):
        o = bl.sphere(f"p{i}", rnd.uniform(0.008, 0.013), m_pt, sub=1)
        pts.append(dict(o=o, x=rnd.uniform(-1.5, 1.5), v=v, t0=rnd.uniform(29.7, 32.7)))
    m_hero = bl.m_emit("hero", "#ffe2a0", 2.4)
    hero = bl.sphere("hero", 0.024, m_hero, sub=3)
    m_ring = bl.m_emit("ring", C["gold2"], 2.0)
    ring = bl.torus("ring", 0.03, 0.003, m_ring, rot=(math.pi / 2, 0, 0))
    HX = CX + 0.42
    # ------------------------------------------------ 3c Lean card
    card = bl.box("card", 2.5, 0.05, 1.32, bl.m_pbr("cardm", "#14161b", rough=0.32, metal=0.3), bevel=0.02, loc=(LX, 0, 0))
    card.rotation_euler = (math.radians(4), 0, math.radians(-10))
    cz = -0.0255
    tl = []
    def ctext(s, fk, size, col, x, z, strength=1.0):
        m = bl.m_emit("ct", col, strength)
        o = bl.text(s, fk, size, m, loc=(x, cz, z), rot=(math.pi / 2, 0, 0), parent=card)
        tl.append((o, m)); return o
    ctext("-- trureturing · Lean 4 · frozen declaration", "mono", 0.058, C["muted"], -1.12, 0.45)
    ctext("-- D5/S3/Quantum/Entanglement/FredkinEntanglingPowerRefutation", "mono", 0.058, C["muted"], -1.12, 0.34)
    ctext("theorem", "mono-m", 0.118, C["gold2"], -1.12, 0.07, 1.2)
    ctext("result : ¬ claim", "mono-m", 0.118, C["ink"], -1.12 + 8 * ADV * 0.118, 0.07, 1.1)
    ctext("statement sha256:96a43ff1…71db905  ·  line 142", "mono", 0.05, "#7d7a72", -1.12, -0.16)
    pill = bl.rrect("pill", 0.95, 0.15, 0.075, bl.m_emit("pillm", "#173324", 1.0), parent=card, loc=(-1.12 + 0.475, cz + 0.0003, -0.43), rot=(math.pi / 2, 0, 0))
    pill_t = ctext("✓ LEAN  kernel-checked", "mono-m", 0.06, C["green"], -1.12 + 0.475, -0.43, 1.4)
    pill_t.data.align_x = "CENTER"; pill_t.location.y = cz - 0.0005
    ctext("refutes Conjecture 21 (Qiu–Song–Chen)", "ui", 0.058, C["muted"], -0.05, -0.43)
    bl.area_light("ckey", (LX - 1.8, -2.2, 1.6), (LX, 0, 0), 120, "#fff1dc", size=1.2)
    bl.area_light("crim", (LX + 1.6, 1.5, 0.9), (LX, 0, 0), 160, "#d4a24c", size=1.0)
    cam = bl.camera(50, dof=2.8)
    focus = bl.empty("focus"); cam.data.dof.focus_object = focus
    bpy.context.view_layer.update()

    def ylin(v, S, y0=-0.12):
        return (v - 2.0) * S + y0

    def update(t):
        if t < TL.PAPER[1]:
            for q, ta, tb in hl:
                g = clamp((t - ta) / (tb - ta)); q.scale = (max(g, 1e-4), 1, 1); q.hide_render = g <= 0.0
            c = paper.matrix_world @ Vector((*pdf_xy(445, 98), 0))
            x = sss(t, 24.4, 29.6)
            g = c + Vector((lerp(-0.035, 0.0, x), lerp(0.01, -0.012, x), 0))
            e = g + Vector((lerp(-0.05, -0.02, x), lerp(-0.2, -0.12, x), lerp(0.24, 0.155, x)))
            bl.look(cam, e, g); cam.data.lens = 50; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.4
            focus.location = g
        elif t < TL.CHART[1]:
            S = TL.chart_scale(t)
            cam.data.dof.use_dof = False
            x = ss(t, 29.6, 36.2)
            bl.look(cam, (CX + lerp(-0.25, 0.15, x), -4.3 + 0.25 * x, lerp(0.12, 0.05, x)), (CX + lerp(-0.1, 0.12, x), 0, lerp(0.0, 0.05, x)))
            cam.data.lens = 40
            Y2 = ylin(2.0, S)
            conj.location.z = Y2; conj_lab.location.z = Y2 + 0.035
            Yc = ylin(math.log2(5), S); ceil.location.z = Yc; ceil_lab.location.z = Yc + 0.035
            ceil.hide_render = ceil_lab.hide_render = Yc > 1.2
            # ticks: pick the finest step whose spacing stays readable
            step = 0.1
            for st in [0.1, 0.05, 0.02, 0.01, 0.005, 0.002, 0.001, 0.0005, 0.0002, 0.0001]:
                if st * S >= 0.2: step = st
            dec = max(1, -int(math.floor(math.log10(step) + 1e-9)))
            if step in (0.05, 0.005, 0.0005, 0.002, 0.0002, 0.02): dec = max(dec, len(f"{step:.6f}".rstrip("0").split(".")[1]))
            vlo = 2.0 + (-0.85 + 0.12) / S; k0 = math.ceil(vlo / step)
            for i in range(14):
                v = (k0 + i) * step; Y = ylin(v, S)
                a = 1 - ss(abs(Y), 0.62, 0.8)
                o = ticks[i]; o.data.body = f"{v:.{dec}f}"; o.location.z = Y + 0.018
                grids[i].location.z = Y - 0.0
                bl.set_a(tick_m[i], a); bl.set_a(grid_m[i], a * 0.8)
                o.hide_render = grids[i].hide_render = a <= 0.01
            for p in pts:
                a = ss(t, p["t0"], p["t0"] + 0.25)
                rise = sss(t, p["t0"], p["t0"] + 0.7)
                Y = ylin(p["v"] - 0.06 * (1 - rise), S)
                p["o"].location = (CX + p["x"], 0, Y)
                p["o"].hide_render = a <= 0.01 or Y < -1.5
                p["o"].scale = (a, a, a)
            hv = TL.hero_value(t)
            hero.hide_render = t < 33.35
            hero.location = (HX, -0.01, ylin(hv, S))
            hs = ss(t, 33.35, 33.6); hero.scale = (hs, hs, hs)
            tc = 33.86
            rp = ss(t, tc, tc + 0.8)
            ring.hide_render = not (tc <= t <= tc + 0.8)
            ring.location = hero.location; ring.scale = (1 + 7 * rp, 1 + 7 * rp, 1 + 7 * rp); bl.set_a(m_ring, 1 - rp)
            bl.set_e(m_line, 1.6 + 2.0 * ss(t, tc - 0.05, tc) * (1 - ss(t, tc + 0.1, tc + 0.9)))
        else:
            x = sss(t, 36.2, 39.0)
            g = Vector((LX + lerp(-0.1, 0.0, x), 0, lerp(0.02, 0.0, x)))
            e = Vector((LX + lerp(0.55, 0.25, x), lerp(-3.4, -2.85, x), lerp(0.42, 0.22, x)))
            bl.look(cam, e, g); cam.data.lens = 50; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 4.0
            focus.location = (LX - 0.2, -0.05, 0.05)
            for i, (o, m) in enumerate(tl):
                bl.set_a(m, ss(t, 36.25 + 0.08 * i, 36.55 + 0.08 * i))
    return update
