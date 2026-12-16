"""Act 6 (v2): the lit desks become sparks, the sparks land on the Lean4Human logo and it becomes solid: the
black-and-gold figure-eight Klein–Möbius surface, turning. It recedes for the typed question, then returns as
the end-card logo (the words are added in post).

The surface is the one the Lean4Human site renders (the-omega-institute/lean4human web/src/mathModels.ts,
buildKlein, F₈(u, v)): r = 0.42 (cos(u/2) sin v − sin(u/2) sin 2v), y = 0.42 (sin(u/2) sin v + cos(u/2) sin 2v),
point = ((1.15 + r) cos u, y, (1.15 + r) sin u) in its y-up chart, with F₈(2π, v) = F₈(0, −v). Its two narrow
panels on either side of v = 0 (the Möbius core) are gold, the skin alternates in eight bands, and gold
lines run along v = 1/6, 1/4, 3/4, 5/6 of a turn and around eight cross-sections, as on the site."""
import bpy, math, os, random
from mathutils import Vector, Matrix
import bl
from bl import C
import timeline as TL
from timeline import ss, sss, lerp, clamp

A6 = TL.A6
TAU = math.tau
RIBBON = 0.06
PITCH = 0.42                  # the site's default pitch for this specimen
BIG = (0.70, 0.76)            # scale while it forms (frame width 4.32 world units; the surface is ~3.56 wide)
END_S, END_Z = 0.34, 0.56     # end card: ~0.28 W wide, centred 0.27 H from the top


def F8(u, v):
    ch, sh = math.cos(u / 2), math.sin(u / 2)
    r = 0.42 * (ch * math.sin(v) - sh * math.sin(2 * v))
    y = 0.42 * (sh * math.sin(v) + ch * math.sin(2 * v))
    rad = 1.15 + r
    return Vector((rad * math.cos(u), -rad * math.sin(u), y))     # site (x, y-up, z) -> Blender (x, -z, y)


def surface(nu, nv, m_skin, m_skin2, m_gold, parent):
    trans = [0.0, RIBBON] + [TAU * (j + 1) / nv for j in range(nv - 1)] + [TAU - RIBBON]
    trans = sorted(set(round(v, 6) for v in trans))
    w = len(trans)
    verts, faces, mats = [], [], []
    for i in range(nu + 1):
        u = TAU * i / nu
        for v in trans: verts.append(tuple(F8(u, v)))
    for i in range(nu):
        skin = 0 if (8 * i // nu) % 2 == 0 else 1
        for j in range(w):
            k = (j + 1) % w
            faces.append((i * w + j, (i + 1) * w + j, (i + 1) * w + k, i * w + k))
            mats.append(2 if (j == 0 or k == 0) else skin)
    me = bpy.data.meshes.new("klein"); me.from_pydata(verts, [], faces); me.update()
    for m in (m_skin, m_skin2, m_gold): me.materials.append(m)
    for p, mi in zip(me.polygons, mats): p.material_index = mi; p.use_smooth = True
    ob = bpy.data.objects.new("klein", me); bl.link(ob); ob.parent = parent
    return ob


def lines(m_gold, parent, radius):
    sp = []
    for frac in (1 / 6, 1 / 4, 3 / 4, 5 / 6):                 # longitudes; v and −v meet across the seam
        sp.append([tuple(F8(TAU * i / 240, TAU * frac)) for i in range(241)])
    for k in range(8):                                        # eight cross-sections (figure eights)
        u = TAU * k / 8
        sp.append([tuple(F8(u, TAU * j / 120)) for j in range(121)])
    ob = bl.curve("klein_lines", sp, radius, m_gold, res=3); ob.parent = parent
    return ob


def add_rim(m, color, strength, blend=0.32, power=2.4):
    """add a gold rim glow that rises toward the silhouette (the site shades its skin the same way);
    its strength is the value node "RIM" so the fade-in can scale it with the alpha"""
    nt = m.node_tree; N = nt.nodes
    pr = N["Principled BSDF"]; out = N["Material Output"]
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = blend
    pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = power
    k = N.new("ShaderNodeValue"); k.name = "RIM"; k.outputs[0].default_value = strength
    mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = bl.lin(color)
    ad = N.new("ShaderNodeAddShader")
    nt.links.new(lw.outputs["Facing"], pw.inputs[0]); nt.links.new(pw.outputs[0], mu.inputs[0]); nt.links.new(k.outputs[0], mu.inputs[1])
    nt.links.new(mu.outputs[0], em.inputs["Strength"])
    nt.links.new(pr.outputs[0], ad.inputs[0]); nt.links.new(em.outputs[0], ad.inputs[1])
    nt.links.new(ad.outputs[0], out.inputs["Surface"])
    return (m, k, strength)


def build(act, pct=100, samples=16):
    bl.reset()
    sc = bl.setup(pct, samples, world="#000000")
    # world: a studio HDRI that only reflections see; the camera sees black
    w = sc.world; nt = w.node_tree; N = nt.nodes
    env = N.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(os.path.join(os.path.dirname(bpy.app.binary_path), "5.3", "datafiles", "studiolights", "world", "studio.exr"))
    mp = N.new("ShaderNodeMapping"); tc = N.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
    mp.inputs["Rotation"].default_value = (0, 0, math.radians(200))
    bg_env = N["Background"]; nt.links.new(env.outputs["Color"], bg_env.inputs["Color"]); bg_env.inputs["Strength"].default_value = 0.45
    bg_blk = N.new("ShaderNodeBackground"); bg_blk.inputs["Color"].default_value = (0, 0, 0, 1)
    lp = N.new("ShaderNodeLightPath"); mix = N.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
    nt.links.new(bg_env.outputs[0], mix.inputs[1]); nt.links.new(bg_blk.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], N["World Output"].inputs["Surface"])

    # ---- the logo: tilt (the site's pitch) > spin about its own axis > the surface
    tilt = bl.empty("tilt"); spin = bl.empty("spin", parent=tilt)
    skin = bl.m_pbr("obsidian", "#0d0f13", rough=0.2, metal=0.0, spec=0.6, coat=0.8)
    skin2 = bl.m_pbr("obsidian2", "#1a1d24", rough=0.32, metal=0.15, spec=0.5, coat=0.5)
    gold = bl.m_pbr("gold", "#d6a14a", rough=0.18, metal=1.0)
    gline = bl.m_pbr("gline", "#e7c278", rough=0.22, metal=1.0)
    mats = [skin, skin2, gold, gline]
    rims = [add_rim(skin, "#e1b062", 1.6), add_rim(skin2, "#e1b062", 1.3)]
    surf = surface(192, 96, skin, skin2, gold, spin)
    ln = lines(gline, spin, 0.012)
    parts = [surf, ln]

    # ---- lights: a soft key, a rim, a low fill, and a thin strip that sweeps behind the camera (the glint)
    key = bl.area_light("key", (-2.4, -3.4, 2.6), (0, 0, 0), 150, "#fff1dc", size=1.8)
    rim = bl.area_light("rim", (2.8, 1.6, 1.8), (0, 0, 0), 220, "#ffd59a", size=1.4)
    low = bl.area_light("low", (1.4, -3.0, -2.4), (0, 0, 0), 55, "#ffe6c0", size=2.0)
    top = bl.area_light("top", (0, 0.5, 3.5), (0, 0, 0), 60, "#fff6e6", size=3.0)
    strip = bl.area_light("strip", (0, -8, 0), (0, 0, 0), 0, "#fff6e6", size=0.1, size_y=6.0)
    lights = [(key, 150), (rim, 220), (low, 55), (top, 60)]

    # ---- sparks: the lit desks of the last shot, flying in to land on the surface
    rnd = random.Random(68)
    S = []
    while len(S) < 1600:
        u, v = rnd.uniform(0, TAU), rnd.uniform(0, TAU)
        if rnd.random() < 0.35: v = rnd.uniform(-RIBBON, RIBBON) % TAU      # extra on the gold core
        S.append(F8(u, v))
    starts = [Vector((rnd.uniform(-4.0, 4.0), rnd.uniform(0.5, 7.0), rnd.uniform(-2.2, 1.6))) for _ in S]
    delays = [rnd.uniform(0.0, 0.45) for _ in S]
    m_sp = bl.m_emit("spark", C["gold2"], 2.4)
    sparks = bl.points_gn("sparks", [tuple(p) for p in starts], 0.008, m_sp)
    cam = bl.camera(50)
    bl.look(cam, (0, -6, 0), (0, 0, 0))

    def f_light(t):
        return 1.0 - 0.86 * ss(t, A6 + 1.8, A6 + 2.4) + 0.86 * ss(t, A6 + 4.05, A6 + 4.5)

    def pose(t):
        g = sss(t, A6 + 1.7, A6 + 2.45)
        s = lerp(lerp(BIG[0], BIG[1], ss(t, A6, A6 + 1.8)), END_S, g)
        z = lerp(0.0, END_Z, g)
        yaw = 0.6 + 0.42 * (t - A6)
        return s, z, yaw

    def place_pt(p, s, z, yaw):
        q = Matrix.Rotation(PITCH, 3, "X") @ Matrix.Rotation(yaw, 3, "Z") @ p
        return Vector((q.x * s, q.y * s, q.z * s + z))

    def update(t):
        s, z, yaw = pose(t)
        tilt.scale = (s, s, s); tilt.location = (0, 0, z); tilt.rotation_euler = (PITCH, 0, 0)
        spin.rotation_euler = (0, 0, yaw)
        # sparks
        conv = []
        for i, (p0, sv) in enumerate(zip(starts, S)):
            tgt = place_pt(sv, s, z, yaw)
            k = sss(t, A6 + 0.05 + delays[i], A6 + 0.05 + delays[i] + 1.05)
            ang = (1 - k) * 0.9          # a gentle swirl in the picture plane
            q = p0 - tgt
            q = Vector((q.x * math.cos(ang) - q.z * math.sin(ang), q.y, q.x * math.sin(ang) + q.z * math.cos(ang)))
            conv.append(tuple(tgt + q * (1 - k)))
        bl.set_points(sparks, conv)
        sa = ss(t, A6, A6 + 0.3) * (1 - ss(t, A6 + 1.3, A6 + 1.75))
        sparks.hide_render = sa <= 0.002
        bl.set_a(m_sp, sa)
        # the surface solidifies as the sparks land
        a = ss(t, A6 + 1.0, A6 + 1.6)
        for o in parts: o.hide_render = a <= 0.002
        for m in mats: bl.set_a(m, a)
        for m, k, e in rims: k.outputs[0].default_value = e * a * (0.35 + 0.65 * f_light(t))
        # brightness: full while forming, dim while the question is typed, full again for the end card
        f = f_light(t)
        for o, e in lights: o.data.energy = e * f
        bg_env.inputs["Strength"].default_value = 0.45 * f
        # glints: the strip sweeps once as the surface forms, once on the end card
        sw = None
        if A6 + 1.2 <= t <= A6 + 2.1: sw = sss(t, A6 + 1.2, A6 + 2.1)
        elif A6 + 4.25 <= t <= A6 + 5.4: sw = sss(t, A6 + 4.25, A6 + 5.4)
        if sw is None:
            strip.data.energy = 0.0
        else:
            x = lerp(-3.2, 3.2, sw)
            bl.look(strip, (x, -8.0, z * 2.33), (0.0, 0.0, z), roll=math.radians(28))
            strip.data.energy = 150 * math.sin(math.pi * sw) ** 0.6
    return update
