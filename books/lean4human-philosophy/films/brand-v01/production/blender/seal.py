"""Act 6: the lit desks become sparks, the sparks land on the mark, the mark becomes a gold seal.
It recedes for the typed question, then returns as the end-card seal (text is added in post)."""
import bpy, math, random
from mathutils import Vector
import bl
from bl import C
import mark as MK
from timeline import ss, sss, lerp, clamp

BIG = (1.04, 1.15)          # seal width while it forms (push-in), world units; frame height is 2.43
END_S, END_Z = 0.40, 0.389  # end-card seal: 0.165H wide, centred at 0.34H from the top


def offset(poly, d):
    """offset a convex polygon (SVG units, y down) outward by d (negative = inward), mitred corners"""
    n = len(poly); out = []
    cx = sum(p[0] for p in poly) / n; cy = sum(p[1] for p in poly) / n
    def nrm(a, b):
        ex, ey = b[0] - a[0], b[1] - a[1]; L = math.hypot(ex, ey)
        nx, ny = ey / L, -ex / L
        mx, my = (a[0] + b[0]) / 2 - cx, (a[1] + b[1]) / 2 - cy
        return (nx, ny) if nx * mx + ny * my > 0 else (-nx, -ny)
    for i in range(n):
        n1 = nrm(poly[i - 1], poly[i]); n2 = nrm(poly[i], poly[(i + 1) % n])
        k = d / (1 + n1[0] * n2[0] + n1[1] * n2[1])
        out.append((poly[i][0] + (n1[0] + n2[0]) * k, poly[i][1] + (n1[1] + n2[1]) * k))
    return out


def rect(a, b, width, cap):
    """a stroked segment with square caps, as a polygon"""
    L = math.dist(a, b); ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L; nx, ny = -uy, ux; h = width / 2
    a = (a[0] - ux * cap, a[1] - uy * cap); b = (b[0] + ux * cap, b[1] + uy * cap)
    return [(a[0] + nx * h, a[1] + ny * h), (b[0] + nx * h, b[1] + ny * h), (b[0] - nx * h, b[1] - ny * h), (a[0] - nx * h, a[1] - ny * h)]


def solid(name, polys, depth, bevel, mat, parent, y=0.0):
    """filled 2D curve (later polys become holes), extruded; built at seal width 1.0, facing -Y"""
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"
    cu.extrude = depth; cu.bevel_depth = bevel; cu.bevel_resolution = 3; cu.resolution_u = 1
    for poly in polys:
        sp = cu.splines.new("POLY"); sp.points.add(len(poly) - 1)
        for i, p in enumerate(poly):
            x, z = MK.w(p, 1.0); sp.points[i].co = (x, z, 0, 1)
        sp.use_cyclic_u = True
    ob = bpy.data.objects.new(name, cu); bl.link(ob)
    ob.data.materials.append(mat); ob.rotation_euler = (math.pi / 2, 0, 0); ob.location = (0, y, 0)
    ob.parent = parent
    return ob


def build(act, pct=100, samples=16):
    bl.reset()
    sc = bl.setup(pct, samples, world="#000000")
    # world: a studio HDRI that only reflections see; the camera sees black
    w = sc.world; nt = w.node_tree; N = nt.nodes
    env = N.new("ShaderNodeTexEnvironment")
    import os; env.image = bpy.data.images.load(os.path.join(os.path.dirname(bpy.app.binary_path), "5.3", "datafiles", "studiolights", "world", "studio.exr"))
    mp = N.new("ShaderNodeMapping"); tc = N.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
    mp.inputs["Rotation"].default_value = (0, 0, math.radians(200))
    bg_env = N["Background"]; nt.links.new(env.outputs["Color"], bg_env.inputs["Color"]); bg_env.inputs["Strength"].default_value = 0.35
    bg_blk = N.new("ShaderNodeBackground"); bg_blk.inputs["Color"].default_value = (0, 0, 0, 1)
    lp = N.new("ShaderNodeLightPath"); mix = N.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
    nt.links.new(bg_env.outputs[0], mix.inputs[1]); nt.links.new(bg_blk.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], N["World Output"].inputs["Surface"])

    # ---- the seal (built at width 1.0 under an empty that moves and scales)
    seal = bl.empty("seal")
    gold = bl.m_pbr("gold", "#c9922f", rough=0.17, metal=1.0)
    gold2 = bl.m_pbr("gold2", "#deb05a", rough=0.15, metal=1.0)
    dark = bl.m_pbr("plate", "#0b0c0f", rough=0.6, metal=0.0, spec=0.25)
    faint = bl.m_pbr("faint", "#7d6236", rough=0.35, metal=1.0)
    mats = [gold, gold2, dark, faint]
    h = MK.STROKE / 2
    parts = [
        solid("band", [offset(MK.OCT, h), offset(MK.OCT, -h)], 0.026, 0.006, gold, seal),
        solid("plate", [offset(MK.OCT, -h)], 0.004, 0.0, dark, seal, y=0.022),
        solid("inner", [offset(MK.INNER, MK.INNER_W / 2), offset(MK.INNER, -MK.INNER_W / 2)], 0.006, 0.0015, faint, seal, y=0.012),
        solid("tsv", [rect((8.6, 9.5), (8.6, 22.5), MK.TS_W, MK.TS_W / 2)], 0.032, 0.006, gold2, seal, y=-0.004),
        solid("tsh", [rect((8.6, 16.0), (17.0, 16.0), MK.TS_W, MK.TS_W / 2)], 0.031, 0.006, gold2, seal, y=-0.003),
        solid("dia", [MK.DIA], 0.032, 0.006, gold2, seal, y=-0.004),
    ]

    # ---- lights: a soft key, a rim, and a thin strip that sweeps behind the camera (the glint)
    key = bl.area_light("key", (-2.2, -3.2, 2.4), (0, 0, 0), 120, "#fff1dc", size=1.6)
    rim = bl.area_light("rim", (2.6, 1.4, 1.6), (0, 0, 0), 160, "#ffd59a", size=1.2)
    low = bl.area_light("low", (1.4, -3.0, -2.2), (0, 0, 0), 40, "#ffe6c0", size=2.0)
    strip = bl.area_light("strip", (0, -8, 0), (0, 0, 0), 0, "#fff6e6", size=0.1, size_y=6.0)
    lights = [(key, 120), (rim, 160), (low, 40)]

    # ---- sparks: the lit desks of the last shot, flying in to land on the mark's strokes
    rnd = random.Random(68)
    samples_svg = MK.outline_samples(4.2, rnd)
    rnd.shuffle(samples_svg)
    S = samples_svg[:1400]
    starts, delays = [], []
    for _ in S:
        starts.append(Vector((rnd.uniform(-4.0, 4.0), rnd.uniform(0.5, 7.0), rnd.uniform(-2.2, 1.6))))
        delays.append(rnd.uniform(0.0, 0.45))
    m_sp = bl.m_emit("spark", C["gold2"], 2.4)
    sparks = bl.points_gn("sparks", [tuple(p) for p in starts], 0.008, m_sp)
    cam = bl.camera(50)
    bl.look(cam, (0, -6, 0), (0, 0, 0))

    def seal_at(t):
        g = sss(t, 69.7, 70.45)
        s = lerp(lerp(BIG[0], BIG[1], ss(t, 68.0, 69.8)), END_S, g)
        z = lerp(0.0, END_Z, g)
        return s, z

    def update(t):
        s, z = seal_at(t)
        seal.scale = (s, s, s); seal.location = (0, 0, z)
        yaw = 0.05 * math.sin((t - 68.0) * 0.55) + 0.04 * ss(t, 72.2, 75.0)
        seal.rotation_euler = (0.03 * math.sin((t - 68) * 0.4), 0, yaw)
        # sparks
        conv = []
        for i, (p0, sv) in enumerate(zip(starts, S)):
            x, zz = MK.w(sv, 1.0)
            tgt = Vector((x * s, -0.03, zz * s + z))
            k = sss(t, 68.05 + delays[i], 68.05 + delays[i] + 1.05)
            ang = (1 - k) * 0.9          # a gentle swirl in the picture plane
            q = p0 - tgt
            q = Vector((q.x * math.cos(ang) - q.z * math.sin(ang), q.y, q.x * math.sin(ang) + q.z * math.cos(ang)))
            conv.append(tuple(tgt + q * (1 - k)))
        bl.set_points(sparks, conv)
        sa = ss(t, 68.0, 68.3) * (1 - ss(t, 69.3, 69.75))
        sparks.hide_render = sa <= 0.002
        bl.set_a(m_sp, sa)
        # the seal solidifies as the sparks land
        a = ss(t, 69.0, 69.6)
        for o in parts: o.hide_render = a <= 0.002
        for m in mats: bl.set_a(m, a)
        # brightness: full while forming, dim while the question is typed, full again for the end card
        f = 1.0 - 0.86 * ss(t, 69.8, 70.4) + 0.86 * ss(t, 72.05, 72.5)
        for o, e in lights: o.data.energy = e * f
        bg_env.inputs["Strength"].default_value = 0.35 * f
        # glints: the strip sweeps once as the seal forms, once on the end card
        sw = None
        if 69.2 <= t <= 70.1: sw = sss(t, 69.2, 70.1)
        elif 72.25 <= t <= 73.4: sw = sss(t, 72.25, 73.4)
        if sw is None:
            strip.data.energy = 0.0
        else:
            x = lerp(-3.2, 3.2, sw) + z * 0
            bl.look(strip, (x, -8.0, z * 2.33), (x * 0.0, 0.0, z), roll=math.radians(28))
            strip.data.energy = 150 * math.sin(math.pi * sw) ** 0.6
    return update
