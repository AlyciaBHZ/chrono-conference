"""Acts 1 and 5: the same desk, the same laptop, the same person; only the question changes."""
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix
import bl
from bl import C
import timeline as TL
from timeline import ss, sss, lerp, clamp

ASSET = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "")
DW, DH = 0.2928, 0.183          # display (16:10)
LID_TILT = math.radians(-18)
QS = ["Can we find a counterexample?", "Is this bound tight?", "Does it hold for n = 5?", "What if we add an ancilla?",
      "Prove it or break it.", "Where does the proof fail?", "Is the constant optimal?", "Can the kernel check this?",
      "Is 2 really the limit?", "Which assumption is doing the work?", "What breaks at the boundary?", "Can we make it exact?"]


def cylinder(name, r1, r2, depth, mat, seg=48, cap=True, loc=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=cap, segments=seg, radius1=r1, radius2=r2, depth=depth)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); bl.link(ob); me.materials.append(mat); ob.location = loc
    return ob


def wood():
    m = bpy.data.materials.new("wood"); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.0, 7.0, 1.0)
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "Y"
    wv.inputs["Scale"].default_value = 2.2; wv.inputs["Distortion"].default_value = 7.0; wv.inputs["Detail"].default_value = 4
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 40.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = bl.lin("#0b0806"); cr.color_ramp.elements[1].color = bl.lin("#22170e")
    mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MULTIPLY_ADD"; mx.inputs[1].default_value = 0.85; mx.inputs[2].default_value = 0.0
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.04
    nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], wv.inputs[0])
    nt.links.new(wv.outputs["Fac"], mx.inputs[0]); nt.links.new(mx.outputs[0], cr.inputs[0])
    nt.links.new(cr.outputs[0], p.inputs["Base Color"]); nt.links.new(wv.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs[0], p.inputs["Normal"])
    p.inputs["Roughness"].default_value = 0.42; p.inputs["Specular IOR Level"].default_value = 0.45
    return m


def display_mat(name, bg):
    """two emissions mixed by F: 0 = flat UI background colour, 1 = image (site screenshot)"""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    e1 = nt.nodes.new("ShaderNodeEmission"); e1.name = "BG"; e1.inputs[0].default_value = bl.lin(bg)
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.name = "IMG"; tex.interpolation = "Cubic"
    e2 = nt.nodes.new("ShaderNodeEmission"); e2.name = "IE"; nt.links.new(tex.outputs[0], e2.inputs[0])
    mx = nt.nodes.new("ShaderNodeMixShader"); mx.name = "F"; mx.inputs[0].default_value = 0.0
    nt.links.new(e1.outputs[0], mx.inputs[1]); nt.links.new(e2.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
    return m


class Laptop:
    """base + keyboard + lid + display. Shared meshes when `proto` is given (linked duplicates)."""
    def __init__(self, name, loc, rotz, mats, proto=None):
        self.root = bl.empty(name, loc); self.root.rotation_euler = (0, 0, rotz)
        al, keym, bez, tp = mats
        if proto is None:
            self.base = bl.box(name + "base", 0.31, 0.215, 0.012, al, bevel=0.0035, parent=self.root, loc=(0, 0, 0.006))
            specs = []
            for r in range(5):
                for c in range(13):
                    specs.append((-0.114 + c * 0.019, 0.083 - r * 0.0185, 0.0121, 0.0165, 0.0155, 0.0016))
            specs.append((0.0, 0.083 - 5 * 0.0185, 0.0121, 0.095, 0.0155, 0.0016))
            self.keys = bl.boxes(name + "keys", specs, keym, parent=self.root)
            self.pad = bl.rrect(name + "pad", 0.118, 0.072, 0.006, tp, parent=self.root, loc=(0, -0.058, 0.01205))
        else:
            self.base = proto.base.copy(); bl.link(self.base); self.base.parent = self.root
            self.keys = proto.keys.copy(); bl.link(self.keys); self.keys.parent = self.root
            self.pad = proto.pad.copy(); bl.link(self.pad); self.pad.parent = self.root
        self.lid = bl.empty(name + "lid", (0, 0.1075, 0.012), parent=self.root); self.lid.rotation_euler = (LID_TILT, 0, 0)
        if proto is None:
            self.shell = bl.box(name + "shell", 0.31, 0.007, 0.205, al, bevel=0.003, parent=self.lid, loc=(0, 0.0035, 0.1025))
            self.bezel = bl.rrect(name + "bezel", 0.304, 0.199, 0.008, bez, parent=self.lid, loc=(0, -0.0002, 0.1025), rot=(math.pi / 2, 0, 0))
        else:
            self.shell = proto.shell.copy(); bl.link(self.shell); self.shell.parent = self.lid
            self.bezel = proto.bezel.copy(); bl.link(self.bezel); self.bezel.parent = self.lid
        self.dmat = display_mat(name + "dmat", "#0e0f13")
        self.disp = bl.plane(name + "disp", DW, DH, self.dmat, parent=self.lid, loc=(0, -0.0005, 0.1015), rot=(math.pi / 2, 0, 0))

    def world(self, x, y, d=0.0):
        """display-local point (x right, y up, d toward viewer) -> world"""
        return self.disp.matrix_world @ Vector((x, y, d))

    def normal(self):
        return (self.disp.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()


def build(act, pct=100, samples=32):
    bl.reset()
    sc = bl.setup(pct, samples, world="#020306", world_strength=1.0)
    rnd = random.Random(7)
    # ---- materials
    al = bl.m_pbr("alu", "#2f3136", rough=0.33, metal=0.85)
    keym = bl.m_pbr("key", "#0c0d0f", rough=0.55)
    bez = bl.m_pbr("bezel", "#040405", rough=0.12, spec=0.6)
    tp = bl.m_pbr("pad", "#26282c", rough=0.22, metal=0.6)
    mats = (al, keym, bez, tp)
    wd = wood()
    # ---- main desk + props
    bl.rrect("desk", 2.6, 1.7, 0.02, wd, loc=(0.05, 0.25, 0))
    lap = Laptop("L0", (0, 0, 0), 0.0, mats)
    paper_m = bl.m_image("p1", ASSET + "page1.png", emissive=False, rough=0.85)
    blank = bl.m_pbr("blank", "#d8d3c6", rough=0.9)
    bl.plane("sheet0", 0.216, 0.2795, blank, loc=(-0.36, -0.01, 0.0004), rot=(0, 0, math.radians(17)))
    bl.plane("sheet1", 0.216, 0.2795, paper_m, loc=(-0.345, -0.03, 0.0008), rot=(0, 0, math.radians(9)))
    pen = cylinder("pen", 0.0045, 0.0045, 0.14, bl.m_pbr("penm", "#111214", rough=0.25, metal=0.4), seg=24, loc=(-0.255, -0.2, 0.0045))
    pen.rotation_euler = (0, math.pi / 2, math.radians(-24))
    cer = bl.m_pbr("ceramic", "#141416", rough=0.22, coat=0.4)
    mug = cylinder("mug", 0.041, 0.043, 0.095, cer, cap=False, loc=(0.3, 0.0, 0.0475))
    cylinder("mugbot", 0.041, 0.041, 0.004, cer, loc=(0.3, 0.0, 0.002))
    cylinder("mugin", 0.0385, 0.0405, 0.092, cer, cap=False, loc=(0.3, 0.0, 0.049))
    cylinder("coffee", 0.039, 0.039, 0.002, bl.m_pbr("coffee", "#0b0604", rough=0.05, spec=0.6), loc=(0.3, 0.0, 0.072))
    bl.torus("rim", 0.0418, 0.0016, cer, loc=(0.3, 0.0, 0.095))
    h = bl.torus("handle", 0.026, 0.0055, cer, loc=(0.343, 0.0, 0.05)); h.rotation_euler = (math.pi / 2, 0, 0)
    # ---- lights: cool window from the back left, a faint warm lamp off frame right
    wl = bl.area_light("window", (-1.5, 1.3, 1.25), (0.25, 0.35, 0.0), 26, "#8eaad8", size=1.0, size_y=0.7); wl.data.spread = math.radians(65)
    bl.area_light("lamp", (0.75, 0.35, 0.7), (0.15, -0.05, 0.0), 13, "#ffad5e", size=0.3, shape="DISK")
    bl.area_light("fill", (0.2, -1.6, 0.8), (0, 0, 0.1), 1.5, "#8090b0", size=1.5)

    # ---- chat UI on the main display (display-local coords, z = toward viewer)
    D = lap.disp
    Z = 0.0003
    hdr_m = bl.m_emit("hdr", C["muted"], 1.0)
    hdr_o = bl.text("New chat", "ui-m", 0.0066, hdr_m, loc=(-0.131, 0.079, Z), parent=D, name="hdr")
    sep_o = bl.rrect("sep", 0.27, 0.0004, 0.0001, bl.m_emit("sepm", C["line"], 1.0), parent=D, loc=(0, 0.0725, Z))
    chat = []   # objects hidden when the display shows something else
    rows = []   # dict(appear, root, mats)
    PITCH, YB, US, RS = 0.026, -0.044, 0.0084, 0.0078
    ADV = 0.386

    def user_row(s, t_app):
        root = bl.empty("row", (0, YB, 0), parent=D)
        tm = bl.m_emit("ut", C["gold2"], 1.0); bm_ = bl.m_emit("ub", C["bubble"], 1.0)
        w = len(s) * ADV * US + 0.014
        bl.rrect("bub", w, 0.0185, 0.006, bm_, parent=root, loc=(0.131 - w / 2, 0, Z))
        bl.text(s, "mono-m", US, tm, loc=(0.131 - 0.007, -0.0003, Z * 2), ax="RIGHT", parent=root)
        rows.append(dict(appear=t_app, root=root, mats=[tm, bm_]))
        chat.append(root)

    def reply_row(s, t_app):
        root = bl.empty("row", (0, YB, 0), parent=D)
        tm = bl.m_emit("rt", C["muted"], 1.0)
        bl.text(s, "ui", RS, tm, loc=(-0.131, 0, Z), parent=root)
        rows.append(dict(appear=t_app, root=root, mats=[tm]))
        chat.append(root)

    for (p, ta, tb, tc, rep) in TL.P1:
        user_row(p, tc); reply_row(rep, tc + 0.16)
    user_row(TL.A5_TYPE[0], TL.A5_SEND)
    inp_m = bl.m_emit("inpbox", C["raised"], 1.0)
    inp = bl.rrect("input", 0.262, 0.029, 0.008, inp_m, parent=D, loc=(0, -0.0705, Z))
    IS = 0.0092
    in_m = bl.m_emit("intext", C["ink"], 1.0)
    in_t = bl.text("", "mono", IS, in_m, loc=(-0.122, -0.0705, Z * 2), parent=D)
    ph_m = bl.m_emit("ph", "#5e5b54", 1.0)
    ph_t = bl.text("Message…", "ui", 0.0082, ph_m, loc=(-0.122, -0.0705, Z * 2), parent=D)
    car_m = bl.m_emit("caret", C["gold2"], 1.3)
    car = bl.plane("caret", 0.0034, 0.0118, car_m, parent=D, loc=(-0.122, -0.0705, Z * 2))
    snd_m = bl.m_emit("send", C["gold"], 1.0)
    snd = bl.rrect("sendb", 0.019, 0.019, 0.0095, snd_m, parent=D, loc=(0.1205, -0.0705, Z * 2))
    arr_m = bl.m_emit("arrow", "#14110a", 1.0)
    bl.text("↑", "ui-sb", 0.012, arr_m, loc=(0.1205, -0.0707, Z * 3), ax="CENTER", parent=snd)
    snd.children[0].location = (0, -0.0002, Z)
    chat += [inp, in_t, ph_t, car, snd]

    # ---- act 5 extras: cursor, terminal, textures
    imgs = {k: bpy.data.images.load(ASSET + f"tex-{k}.png") for k in ("agent-a", "agent-b", "problem")}
    cur = bl.empty("cursor", (0, 0, 0), parent=D)
    arrow = [(0, 0), (0, -0.0105), (0.0027, -0.0081), (0.0046, -0.0123), (0.0062, -0.0116), (0.0043, -0.0075), (0.0078, -0.0074)]
    cx = sum(p[0] for p in arrow) / len(arrow); cy = sum(p[1] for p in arrow) / len(arrow)
    big = [(cx + (x - cx) * 1.28, cy + (y - cy) * 1.22) for x, y in arrow]
    bl.mesh_obj("cur_o", [(x, y, 0.0006) for x, y in big], [tuple(range(7))], bl.m_emit("curo", "#000000", 1.0), parent=cur)
    bl.mesh_obj("cur_w", [(x, y, 0.0009) for x, y in arrow], [tuple(range(7))], bl.m_emit("curw", "#ffffff", 1.2), parent=cur)
    term = []
    TS = 0.0068
    goal = ["/goal Use the lean4human-prove (mode=open) skill. Pick one open",
            "problem, prove or disprove it, verify the result locally and submit a PR."]
    tlines = [("~/research ›", C["muted"], 0.0), (goal[0], C["ink"], 0.15), (goal[1], C["ink"], 0.15),
              ("▸ reading open problems …", C["muted"], 0.55), ("▸ candidate counterexample found", C["gold2"], 0.95),
              ("▸ lake build                         ✓", C["green"], 1.35), ("▸ no sorry · no new axioms            ✓", C["green"], 1.7),
              ("▸ PR opened · Lean kernel ✓ · NanoDa ✓", C["green"], 2.05)]
    for i, (s, col, dt) in enumerate(tlines):
        m = bl.m_emit("tl", col, 1.0)
        o = bl.text(s, "mono", TS, m, loc=(-0.134, 0.072 - i * 0.0106 - (0.006 if i >= 3 else 0), Z), parent=D)
        term.append((o, m, dt))

    # ---- the other desks (seen when the camera pulls back in act 5)
    others = []
    if act == 5:
        k = 0
        for gx in range(-6, 7):
            for gy in range(-1, 11):
                x = gx * 2.1 + rnd.uniform(-0.6, 0.6); y = gy * 2.0 + rnd.uniform(-0.5, 0.5)
                if abs(x) < 1.9 and y < 1.6: continue
                if rnd.random() < 0.18: continue
                rz = rnd.uniform(-0.7, 0.7)
                rootd = bl.rrect(f"d{k}", rnd.uniform(1.0, 1.4), rnd.uniform(0.6, 0.8), 0.02, wd, loc=(x, y + 0.12, 0), rot=(0, 0, rz))
                L = Laptop(f"L{k + 1}", (x, y, 0), rz, mats, proto=lap)
                q = QS[k % len(QS)]
                qm = bl.m_emit("q", C["gold2"], 2.4)
                qt = bl.text("", "mono-m", 0.015, qm, loc=(-0.125, 0.0, 0.0003), parent=L.disp)
                L.dmat.node_tree.nodes["BG"].inputs[0].default_value = bl.lin("#171a21")
                L.dmat.node_tree.nodes["BG"].inputs[1].default_value = 2.2
                lp = bl.point_light(f"pl{k}", (x + rnd.uniform(-.3, .3), y + rnd.uniform(-.1, .3), 0.55), rnd.uniform(1.2, 2.4), "#ffae60", radius=0.12)
                cm = bl.m_emit("qc", C["gold2"], 1.3)
                cp = bl.plane("qcar", 0.005, 0.019, cm, parent=L.disp, loc=(0, 0, 0.0004))
                t0 = 63.2 + rnd.uniform(0.0, 2.6) + max(0.0, math.hypot(x, y) - 3) * 0.08
                others.append(dict(txt=qt, car=cp, q=q, t0=t0, dur=0.05 * len(q) + rnd.uniform(0, .4)))
                k += 1

    cam = bl.camera(50, dof=2.8)
    focus = bl.empty("focus"); cam.data.dof.focus_object = focus
    bpy.context.view_layer.update()
    N = lap.normal()
    up = (lap.disp.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()

    def cam_disp(x, y, dist):
        tgt = lap.world(x, y)
        return tgt + N * dist, tgt

    def place(eye, tgt, lens, fstop):
        bl.look(cam, eye, tgt); cam.data.lens = lens; cam.data.dof.aperture_fstop = fstop
        focus.location = tgt

    def update(t):
        # ---------- camera
        if act == 1:
            e0, g0 = cam_disp(0.0, -0.03, lerp(0.45, 0.415, ss(t, 0, 5.6)))
            e1, g1 = Vector((0.40, -0.80, 0.37)), Vector((0.0, 0.06, 0.075))
            x = sss(t, 5.5, 8.9)
            place(e0.lerp(e1, x), g0.lerp(g1, x), lerp(50, 40, x), lerp(2.8, 4.0, x))
        else:
            if t < TL.A5_BROWSER - 0.1:
                e, g = cam_disp(0.0, -0.045, lerp(0.41, 0.375, ss(t, 53, 56.6))); place(e, g, 50, 2.8)
            elif t < TL.A5_PLAQUE:
                e, g = cam_disp(0.0, 0.0, lerp(0.50, 0.475, ss(t, 56.6, 61.3))); place(e, g, 50, 3.5)
            elif t < TL.A5_PULL:
                x = sss(t, TL.A5_PLAQUE, 62.6)
                e, g = cam_disp(lerp(0.0, 0.098, x), lerp(0.0, -0.002, x), lerp(0.475, 0.30, x)); place(e, g, 50, 3.5)
            else:
                e0, g0 = cam_disp(0.098, -0.002, 0.30)
                e1, g1 = Vector((0.40, -0.80, 0.37)), Vector((0.0, 0.06, 0.075))
                e2, g2 = Vector((1.5, -3.7, 2.7)), Vector((0.25, 2.3, -0.1))
                x1 = sss(t, TL.A5_PULL, 64.9); x2 = sss(t, 64.3, 67.8)
                e = e0.lerp(e1, x1).lerp(e2, x2); g = g0.lerp(g1, x1).lerp(g2, x2)
                place(e, g, lerp(lerp(50, 40, x1), 30, x2), lerp(3.5, 6.0, x2))
                focus.location = g0.lerp(g1, x1).lerp(Vector((0.1, 0.8, 0.1)), x2)
        # ---------- what the main display shows
        mode = "chat"
        if act == 5 and t >= TL.A5_BROWSER:
            mode = "agent" if t < TL.A5_TERM else "term" if t < TL.A5_PLAQUE else "problem"
        F = lap.dmat.node_tree.nodes["F"]; IMG = lap.dmat.node_tree.nodes["IMG"]
        lap.dmat.node_tree.nodes["BG"].inputs[0].default_value = bl.lin(C["term"] if mode == "term" else "#0e0f13")
        if mode in ("agent", "problem"):
            F.inputs[0].default_value = 1.0
            IMG.image = imgs["problem"] if mode == "problem" else imgs["agent-b" if t >= TL.A5_CLICK + 0.06 else "agent-a"]
        else:
            F.inputs[0].default_value = 0.0
        for o in chat: bl.hide(o, mode != "chat")
        for o in chat:
            for ch in o.children_recursive: bl.hide(ch, mode != "chat")
        bl.hide(hdr_o, mode != "chat"); bl.hide(sep_o, mode != "chat")
        # cursor
        bl.hide(cur, mode != "agent"); [bl.hide(c, mode != "agent") for c in cur.children]
        if mode == "agent":
            x = sss(t, 56.95, 57.95)
            px, py = lerp(0.035, -0.0545, x), lerp(0.012, -0.0672, x)
            cur.location = (px, py, 0.0)
            s = 1.0 - 0.18 * (ss(t, 58.12, 58.2) - ss(t, 58.24, 58.34))
            cur.scale = (s, s, 1)
        # terminal
        for o, m, dt in term:
            vis = mode == "term" and t >= TL.A5_TERM + 0.1 + dt
            bl.hide(o, not vis)
            if vis: bl.set_a(m, ss(t, TL.A5_TERM + 0.1 + dt, TL.A5_TERM + 0.22 + dt))
        if mode != "chat":
            pass
        else:
            # rows
            for j, r in enumerate(rows):
                k = sum(ss(t, rr["appear"], rr["appear"] + 0.14) for rr in rows[j + 1:])
                y = YB + PITCH * k
                a = ss(t, r["appear"], r["appear"] + 0.12) * (1 - ss(y, 0.056, 0.067))
                r["root"].location.y = y
                vis = a > 0.002
                bl.hide(r["root"], not vis); [bl.hide(c, not vis) for c in r["root"].children]
                for m in r["mats"]: bl.set_a(m, a)
            # input text
            s = ""; caret_on = True
            if act == 1:
                for (p, ta, tb, tc, rep) in TL.P1:
                    if ta <= t < tc:
                        n = int(math.ceil(clamp((t - ta) / (tb - ta)) * len(p))); s = p[:n]
                d, da, db = TL.D1
                if t >= da: s = d[:int(math.ceil(clamp((t - da) / (db - da)) * len(d)))]
            else:
                d = TL.D1[0]; q, qa, qb = TL.A5_TYPE
                if t < TL.A5_DEL[0]: s = d
                elif t < TL.A5_DEL[1]: s = d[:len(d) - int(clamp((t - TL.A5_DEL[0]) / (TL.A5_DEL[1] - TL.A5_DEL[0])) * len(d))]
                elif t < qa: s = ""
                elif t < TL.A5_SEND: s = q[:int(math.ceil(clamp((t - qa) / (qb - qa)) * len(q)))]
                else: s = ""
            in_t.data.body = s
            bl.hide(ph_t, bool(s))
            typing = any(ta <= t < tc for (_, ta, tb, tc, _) in TL.P1) or (act == 1 and TL.D1[1] <= t < TL.D1[2]) or \
                (act == 5 and (TL.A5_DEL[0] <= t < TL.A5_DEL[1] or TL.A5_TYPE[1] <= t < TL.A5_SEND))
            blink = 1.0 if typing else (1.0 if (t * 1.15) % 1.0 < 0.55 else 0.0)
            car.location.x = -0.122 + len(s) * ADV * IS + 0.002
            bl.set_a(car_m, blink)
            bl.set_e(snd_m, 1.0 if s else 0.25)
        # other desks
        for o in others:
            n = int(clamp((t - o["t0"]) / o["dur"]) * len(o["q"]))
            o["txt"].data.body = o["q"][:n]
            o["car"].location.x = -0.125 + n * ADV * 0.015 + 0.003
            bl.set_a(o["car"].data.materials[0], 1.0 if (t * 1.1 + o["t0"]) % 1.0 < 0.55 else 0.0)
    return update
