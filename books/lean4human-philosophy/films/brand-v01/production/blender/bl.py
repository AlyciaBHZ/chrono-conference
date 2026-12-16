"""Small Blender helpers for the Lean4Human brand film (Cycles, headless)."""
import bpy, bmesh, math
from mathutils import Vector

INTER = "/usr/share/fonts/opentype/inter/"
FONTS = {
    "ui": INTER + "Inter-Regular.otf", "ui-m": INTER + "Inter-Medium.otf", "ui-sb": INTER + "Inter-SemiBold.otf",
    "disp": INTER + "InterDisplay-Medium.otf", "disp-sb": INTER + "InterDisplay-SemiBold.otf",
    "mono": "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Regular.ttf",
    "mono-m": "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Medium.ttf",
}
C = dict(bg="#0b0c0f", panel="#13151a", raised="#1b1e25", line="#292d38", ink="#f5f2eb", muted="#aca89e",
         gold="#d4a24c", gold2="#e7c278", paper="#efe9dc", green="#7dc49e", term="#07080a", bubble="#2a2418")
_fonts = {}


def lin(h):
    """sRGB hex -> linear RGBA"""
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    f = lambda v: v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (f(c[0]), f(c[1]), f(c[2]), 1.0)


def font(k):
    if k not in _fonts:
        _fonts[k] = bpy.data.fonts.load(FONTS[k])
    return _fonts[k]


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _fonts.clear()


def setup(pct=100, samples=32, world="#000000", world_strength=1.0):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    cy = sc.cycles
    cy.device = "CPU"; cy.samples = samples; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.03
    cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"
    cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transmission_bounces = 2
    cy.transparent_max_bounces = 12; cy.volume_bounces = 0; cy.caustics_reflective = False; cy.caustics_refractive = False
    cy.blur_glossy = 1.0
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, pct
    sc.render.use_persistent_data = True
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_depth = "8"
    sc.render.image_settings.compression = 15
    sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
    sc.render.fps = 24
    w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
    bgn = w.node_tree.nodes["Background"]; bgn.inputs[0].default_value = lin(world); bgn.inputs[1].default_value = world_strength
    return sc


def link(ob, coll=None):
    (coll or bpy.context.scene.collection).objects.link(ob)
    return ob


# ---------------- materials ----------------
def m_emit(name, color, strength=1.0):
    """emission with an alpha mix: set_a(mat, a), set_e(mat, strength)"""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission"); em.name = "E"
    em.inputs["Color"].default_value = lin(color) if isinstance(color, str) else color
    em.inputs["Strength"].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader"); mx.name = "A"; mx.inputs[0].default_value = 1.0
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    return m


def set_a(m, a):
    a = max(0.0, min(1.0, a)); n = m.node_tree.nodes
    if "A" in n: n["A"].inputs[0].default_value = a
    else: n["Principled BSDF"].inputs["Alpha"].default_value = a


def set_e(m, s):
    m.node_tree.nodes["E"].inputs["Strength"].default_value = s


def set_c(m, color):
    m.node_tree.nodes["E"].inputs["Color"].default_value = lin(color) if isinstance(color, str) else color


def m_pbr(name, color, rough=0.5, metal=0.0, spec=0.5, alpha=1.0, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = lin(color) if isinstance(color, str) else color
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    p.inputs["Specular IOR Level"].default_value = spec
    p.inputs["Alpha"].default_value = alpha
    if coat:
        p.inputs["Coat Weight"].default_value = coat
    return m


def m_image(name, path, strength=1.0, emissive=True, rough=0.8):
    """image on a plane: emissive (screens) or diffuse (paper)"""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; img = bpy.data.images.load(path, check_existing=True)
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img; tex.name = "IMG"; tex.interpolation = "Cubic"
    if emissive:
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img; tex.name = "IMG"; tex.interpolation = "Cubic"
        em = nt.nodes.new("ShaderNodeEmission"); em.name = "E"; em.inputs["Strength"].default_value = strength
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader"); mx.name = "A"; mx.inputs[0].default_value = 1.0
        nt.links.new(tex.outputs[0], em.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs[0])
    else:
        p = nt.nodes["Principled BSDF"]; nt.links.new(tex.outputs[0], p.inputs["Base Color"])
        p.inputs["Roughness"].default_value = rough
    return m


# ---------------- geometry ----------------
def mesh_obj(name, verts, faces, mat=None, uv=None, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    if uv is not None:
        lay = me.uv_layers.new(name="UVMap")
        for poly in me.polygons:
            for li in poly.loop_indices:
                lay.data[li].uv = uv[me.loops[li].vertex_index]
    if smooth:
        for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); link(ob)
    if mat: me.materials.append(mat)
    if parent: ob.parent = parent
    ob.location = loc; ob.rotation_euler = rot
    return ob


def plane(name, w, h, mat=None, **kw):
    v = [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)]
    return mesh_obj(name, v, [(0, 1, 2, 3)], mat, uv=[(0, 0), (1, 0), (1, 1), (0, 1)], **kw)


def rrect_pts(w, h, r, seg=6):
    r = min(r, w / 2, h / 2); pts = []
    for cx, cy, a0 in ((w / 2 - r, -h / 2 + r, -90), (w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180)):
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg); pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def rrect(name, w, h, r, mat=None, **kw):
    pts = rrect_pts(w, h, r)
    v = [(x, y, 0) for x, y in pts]
    uv = [((x + w / 2) / w, (y + h / 2) / h) for x, y in pts]
    return mesh_obj(name, v, [tuple(range(len(v)))], mat, uv=uv, **kw)


def box(name, sx, sy, sz, mat=None, bevel=0.0, seg=3, **kw):
    x, y, z = sx / 2, sy / 2, sz / 2
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    ob = mesh_obj(name, v, f, mat, **kw)
    if bevel:
        b = ob.modifiers.new("bev", "BEVEL"); b.width = bevel; b.segments = seg; b.limit_method = "NONE"
        for p in ob.data.polygons: p.use_smooth = True
        ob.modifiers.new("wn", "WEIGHTED_NORMAL")
    return ob


def boxes(name, specs, mat=None, **kw):
    """many axis-aligned boxes in one mesh: specs = [(cx, cy, cz, sx, sy, sz)]"""
    v, f = [], []
    for cx, cy, cz, sx, sy, sz in specs:
        x, y, z = sx / 2, sy / 2, sz / 2; o = len(v)
        v += [(cx - x, cy - y, cz - z), (cx + x, cy - y, cz - z), (cx + x, cy + y, cz - z), (cx - x, cy + y, cz - z),
              (cx - x, cy - y, cz + z), (cx + x, cy - y, cz + z), (cx + x, cy + y, cz + z), (cx - x, cy + y, cz + z)]
        f += [tuple(o + i for i in q) for q in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]]
    return mesh_obj(name, v, f, mat, **kw)


def sphere(name, r, mat=None, sub=2, **kw):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); link(ob)
    if mat: me.materials.append(mat)
    for k, v in kw.items(): setattr(ob, {'loc': 'location', 'rot': 'rotation_euler'}.get(k, k), v)
    return ob


def points_spheres(name, pts, radii, mat=None, sub=1):
    """many small spheres in one mesh (for particle fields)"""
    bm = bmesh.new()
    for p, r in zip(pts, radii):
        ret = bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
        bmesh.ops.translate(bm, verts=ret["verts"], vec=Vector(p))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); link(ob)
    if mat: me.materials.append(mat)
    return ob


def torus(name, R, r, mat=None, maj=48, minr=8, **kw):
    bm = bmesh.new()
    verts = []
    for i in range(maj):
        a = 2 * math.pi * i / maj
        for j in range(minr):
            b = 2 * math.pi * j / minr
            verts.append(bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b))))
    for i in range(maj):
        for j in range(minr):
            a = verts[i * minr + j]; b = verts[((i + 1) % maj) * minr + j]
            c = verts[((i + 1) % maj) * minr + (j + 1) % minr]; d = verts[i * minr + (j + 1) % minr]
            bm.faces.new((a, b, c, d))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); link(ob)
    if mat: me.materials.append(mat)
    for k, v in kw.items(): setattr(ob, {'loc': 'location', 'rot': 'rotation_euler'}.get(k, k), v)
    return ob


def curve(name, splines, radius, mat=None, cyclic=False, res=2):
    """poly/bezier-free curve with a round bevel; splines = list of point lists"""
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"
    cu.bevel_depth = radius; cu.bevel_resolution = res; cu.use_fill_caps = True
    cu.bevel_factor_mapping_start = "SPLINE"; cu.bevel_factor_mapping_end = "SPLINE"
    for pts in splines:
        s = cu.splines.new("POLY"); s.points.add(len(pts) - 1)
        for i, p in enumerate(pts): s.points[i].co = (p[0], p[1], p[2], 1)
        s.use_cyclic_u = cyclic
    ob = bpy.data.objects.new(name, cu); link(ob)
    if mat: cu.materials.append(mat)
    return ob


def text(body, fk, size, mat, loc=(0, 0, 0), rot=(0, 0, 0), ax="LEFT", ay="CENTER", parent=None, name="txt", space=1.0):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = body; cu.font = font(fk); cu.size = size
    cu.align_x = ax; cu.align_y = ay; cu.space_character = space
    ob = bpy.data.objects.new(name, cu); link(ob); cu.materials.append(mat)
    if parent: ob.parent = parent
    ob.location = loc; ob.rotation_euler = rot
    return ob


def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); link(e); e.location = loc
    if parent: e.parent = parent
    return e


def area_light(name, loc, target, power, color="#ffffff", size=1.0, size_y=None, shape="RECTANGLE"):
    d = bpy.data.lights.new(name, "AREA"); d.energy = power; d.color = lin(color)[:3]
    d.shape = shape; d.size = size; d.size_y = size_y if size_y else size
    ob = bpy.data.objects.new(name, d); link(ob); ob.location = loc
    look(ob, loc, target)
    return ob


def point_light(name, loc, power, color="#ffffff", radius=0.05):
    d = bpy.data.lights.new(name, "POINT"); d.energy = power; d.color = lin(color)[:3]; d.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, d); link(ob); ob.location = loc
    return ob


def look(ob, eye, target, roll=0.0):
    eye, target = Vector(eye), Vector(target)
    ob.location = eye
    q = (target - eye).to_track_quat("-Z", "Y")
    ob.rotation_euler = q.to_euler()
    if roll:
        ob.rotation_euler.rotate_axis("Z", roll)


def camera(lens=50, dof=None):
    d = bpy.data.cameras.new("Cam"); d.lens = lens; d.sensor_width = 36; d.clip_start = 0.005; d.clip_end = 400
    ob = bpy.data.objects.new("Cam", d); link(ob); bpy.context.scene.camera = ob
    if dof:
        d.dof.use_dof = True; d.dof.aperture_fstop = dof
    return ob


def vlerp(a, b, x):
    return tuple(a[i] + (b[i] - a[i]) * x for i in range(len(a)))


def hide(ob, h=True):
    ob.hide_render = h


def points_gn(name, coords, radius, mat, sub=1):
    """a vertex cloud drawn as instanced ico spheres (geometry nodes); move points with set_points()"""
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(c) for c in coords], [], []); me.update()
    ob = bpy.data.objects.new(name, me); link(ob)
    ng = bpy.data.node_groups.new(name + "GN", "GeometryNodeTree")
    ng.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    gi = ng.nodes.new("NodeGroupInput"); go = ng.nodes.new("NodeGroupOutput")
    ico = ng.nodes.new("GeometryNodeMeshIcoSphere"); ico.inputs["Radius"].default_value = radius; ico.inputs["Subdivisions"].default_value = sub
    sm = ng.nodes.new("GeometryNodeSetMaterial"); sm.inputs["Material"].default_value = mat
    sh = ng.nodes.new("GeometryNodeSetShadeSmooth")
    iop = ng.nodes.new("GeometryNodeInstanceOnPoints"); iop.name = "IOP"
    ng.links.new(ico.outputs["Mesh"], sh.inputs["Geometry"]); ng.links.new(sh.outputs["Geometry"], sm.inputs["Geometry"])
    ng.links.new(gi.outputs[0], iop.inputs["Points"]); ng.links.new(sm.outputs["Geometry"], iop.inputs["Instance"])
    ng.links.new(iop.outputs["Instances"], go.inputs[0])
    md = ob.modifiers.new("GN", "NODES"); md.node_group = ng
    return ob


def set_points(ob, coords):
    flat = [c for p in coords for c in p]
    ob.data.vertices.foreach_set("co", flat); ob.data.update()


def set_point_scale(ob, s):
    ob.modifiers["GN"].node_group.nodes["IOP"].inputs["Scale"].default_value = (s, s, s)
