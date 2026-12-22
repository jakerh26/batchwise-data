"""TrueBud cover photos: still lifes built at real size (1 unit = 1 cm) and lit with real studio light.

They should look like something a photographer set up on a table: a real surface, believable materials, things lying where
gravity puts them, one clear idea. render() refuses to make a picture when objects cut through each other or float.

    from photo import *
    table("oak"); a = gummy((0, 0, 1)); k = car_key((5, -1, 1)); settle(a, k); camera((0, -34, 20), (0, 0, 1)); render("x.jpg")
"""
import hashlib, json, math, os, random
import bpy, bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); R = math.radians; TMP = "/tmp/tb_print"; os.makedirs(TMP, exist_ok=True)
FONTS = {"b": "PlusJakartaSans-ExtraBold.ttf", "s": "PlusJakartaSans_600SemiBold.ttf", "r": "PlusJakartaSans_400Regular.ttf", "sb": "LiberationSerif-Bold.ttf", "sr": "LiberationSerif-Regular.ttf"}
EXPOSURE = [.3]
PROPS = {}          # name -> empty that holds the prop
_n = [0]


def font(k, s): return ImageFont.truetype(os.path.join(HERE, FONTS[k]), int(s))
def rgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)


# ---------------------------------------------------------------- materials
class M:
    """Small helper around a node material."""
    def __init__(s, color="#FFFFFF", rough=.5, **k):
        s.m = bpy.data.materials.new("m"); s.m.use_nodes = True; s.n, s.l = s.m.node_tree.nodes, s.m.node_tree.links
        s.b = next(x for x in s.n if x.type == "BSDF_PRINCIPLED"); s.out = next(x for x in s.n if x.type == "OUTPUT_MATERIAL")
        s.set("Base Color", rgb(color)); s.set("Roughness", rough)
        for a, v in k.items(): s.set(a.replace("_", " "), v)
        s.co = s.n.new("ShaderNodeTexCoord")
    def set(s, k, v): s.b.inputs[k].default_value = v
    def noise(s, scale, detail=6, stretch=(1, 1, 1), rough=.55, distort=0):
        mp = s.n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = stretch; s.l.new(s.co.outputs["Object"], mp.inputs[0])
        t = s.n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = scale; t.inputs["Detail"].default_value = detail; t.inputs["Roughness"].default_value = rough; t.inputs["Distortion"].default_value = distort
        s.l.new(mp.outputs[0], t.inputs["Vector"]); return t.outputs[0]
    def ramp(s, src, stops):
        r = s.n.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for x, (p, c) in zip(e, stops): x.position = p; x.color = rgb(c) if isinstance(c, str) else (c, c, c, 1)
        s.l.new(src, r.inputs[0]); return r.outputs[0]
    def color(s, out): s.l.new(out, s.b.inputs["Base Color"]); return s
    def roughness(s, out): s.l.new(out, s.b.inputs["Roughness"]); return s
    def bump(s, src, strength=.2, dist=.02):
        b = s.n.new("ShaderNodeBump"); b.inputs["Strength"].default_value = strength; b.inputs["Distance"].default_value = dist; s.l.new(src, b.inputs["Height"])
        prev = s.b.inputs["Normal"].links
        if prev: s.l.new(prev[0].from_socket, b.inputs["Normal"])
        s.l.new(b.outputs[0], s.b.inputs["Normal"]); return s
    def image(s, path):
        t = s.n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path); t.interpolation = "Cubic"; s.l.new(s.co.outputs["UV"], t.inputs[0]); return s.color(t.outputs[0])


def wood(dark="#5A3319", light="#8A5A30", rough=.42, along="x", scale=1, coat=.15):
    m = M(rough=rough, Coat_Weight=coat, Coat_Roughness=.25); st = {"x": (.06, 1, 1), "y": (1, .06, 1), "z": (1, 1, .06)}[along]
    big = m.noise(.55 / scale, 4, st, .6, 1.1); fine = m.noise(7 / scale, 8, tuple(v if v == 1 else .035 for v in st), .7)
    mix = m.n.new("ShaderNodeMix"); mix.data_type = "FLOAT"; mix.inputs[0].default_value = .38; m.l.new(big, mix.inputs[2]); m.l.new(fine, mix.inputs[3])
    m.color(m.ramp(mix.outputs[0], [(.32, dark), (.5, light), (.64, dark), (.72, light)])); m.bump(fine, .12, .015)
    m.roughness(m.ramp(fine, [(.3, rough - .1), (.7, rough + .14)])); return m.m


def plain(c, rough=.55, grain=.05, scale=30): m = M(c, rough); m.bump(m.noise(scale), grain, .01); return m.m
def plastic(c, rough=.32): m = M(c, rough); m.roughness(m.ramp(m.noise(3), [(.3, rough - .05), (.7, rough + .08)])); m.bump(m.noise(120, 2), .03, .003); return m.m
def rubber(c="#1A1B1D"): return plain(c, .62, .08, 90)
def metal(c="#C9CBCE", rough=.24): m = M(c, rough, Metallic=1); m.roughness(m.ramp(m.noise(8, 8), [(.3, rough - .06), (.75, rough + .16)])); return m.m
def paper(c="#F2EEE4", rough=.88): m = M(c, rough); m.bump(m.noise(22, 8), .16, .01); return m.m
def kraft(): m = M("#B08A5C", .85); m.color(m.ramp(m.noise(30, 8), [(.35, "#A47F52"), (.65, "#BC9769")])); m.bump(m.noise(26, 8), .15, .01); return m.m
def clear(c="#FFFFFF", rough=.0, ior=1.47):
    """Glass that lets light onto what's inside."""
    m = M(c, rough, Transmission_Weight=1, IOR=ior); t = m.n.new("ShaderNodeBsdfTransparent"); t.inputs[0].default_value = rgb(c); p = m.n.new("ShaderNodeLightPath"); x = m.n.new("ShaderNodeMixShader")
    m.l.new(p.outputs["Is Shadow Ray"], x.inputs[0]); m.l.new(m.b.outputs[0], x.inputs[1]); m.l.new(t.outputs[0], x.inputs[2]); m.l.new(x.outputs[0], m.out.inputs[0]); return m.m


# ---------------------------------------------------------------- shapes
def _add(me, m=None, smooth=True, angle=35):
    o = bpy.data.objects.new("o", me); bpy.context.collection.objects.link(o)
    if m: me.materials.append(m)
    if smooth and hasattr(me, "polygons"):
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        try: me.set_sharp_from_angle(angle=R(angle))
        except Exception: pass
    return o


def _bake(o):
    """Turn modifiers into real geometry."""
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); mw = o.matrix_world.copy(); ms = list(o.data.materials)
    n = bpy.data.objects.new("o", me); bpy.context.collection.objects.link(n); n.matrix_world = mw; bpy.data.objects.remove(o, do_unlink=True)
    if not me.materials:
        for x in ms: me.materials.append(x)
    return n


def box(loc, size, m, bevel=.08, rot=(0, 0, 0), seg=4, cuts=0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel, min(size) * .49), segments=seg, profile=.6, affect="EDGES")
    if cuts: bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    me = bpy.data.meshes.new("b"); bm.to_mesh(me); o = _add(me, m); o.location = loc; o.rotation_euler = [R(a) for a in rot]; return o


def lathe(prof, m, loc=(0, 0, 0), rot=(0, 0, 0), steps=96):
    """Spin an outline [(radius, height), ...] into a round object: how bottles, jars and gavels are made."""
    bm = bmesh.new(); vs = [bm.verts.new((r, 0, z)) for r, z in prof]; es = [bm.edges.new((a, b)) for a, b in zip(vs, vs[1:])]
    bmesh.ops.spin(bm, geom=vs + es, axis=(0, 0, 1), cent=(0, 0, 0), dvec=(0, 0, 0), angle=2 * math.pi, steps=steps); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("l"); bm.to_mesh(me); o = _add(me, m, angle=28); o.location = loc; o.rotation_euler = [R(a) for a in rot]; return o


def soft(prof, r=.08, n=5):
    """Round the corners of a lathe outline so edges catch light like real ones."""
    out = [prof[0]]
    for a, b, c in zip(prof, prof[1:], prof[2:]):
        a, b, c = Vector((*a, 0)), Vector((*b, 0)), Vector((*c, 0)); u, v = a - b, c - b; k = min(r, u.length * .45, v.length * .45)
        p, q = b + u.normalized() * k, b + v.normalized() * k
        for i in range(n + 1): t = i / n; w = p.lerp(b, t).lerp(b.lerp(q, t), t); out.append((w.x, w.y))
    return out + [prof[-1]]


def ball(loc, r, m, scale=(1, 1, 1), sub=4):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r); me = bpy.data.meshes.new("s"); bm.to_mesh(me); o = _add(me, m); o.location = loc; o.scale = scale; return o


def tube(pts, r, m, cyclic=False):
    c = bpy.data.curves.new("c", "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 6; c.use_fill_caps = True; s = c.splines.new("NURBS"); s.points.add(len(pts) - 1)
    s.use_cyclic_u = cyclic; s.use_endpoint_u = not cyclic; s.order_u = 4; s.resolution_u = 14
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    o = bpy.data.objects.new("c", c); bpy.context.collection.objects.link(o); c.materials.append(m); bpy.context.view_layer.update(); return _bake(o)


def sheet(w, h, img, curl=.12, thick=.012, seed=1, wave=.05, back="#F2EEE4", nx=40, ny=52):
    """A printed sheet or card lying down, with a little natural curl. Its underside touches z = 0."""
    random.seed(seed); a, b = random.uniform(0, 6), random.uniform(0, 6); corner = random.choice(((1, 1), (-1, 1)))
    vs, fs = [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, v = i / nx * 2 - 1, j / ny * 2 - 1; c = max(0, (u * corner[0] + v * corner[1]) / 2 - .55) / .45
            vs.append((u * w / 2, v * h / 2, thick + curl * c * c * 2 + wave * .5 * (1 + math.sin(u * 2.2 + a) * math.cos(v * 1.9 + b)) * (abs(u) ** 3 + abs(v) ** 3) / 2))
    for j in range(ny):
        for i in range(nx): k = j * (nx + 1) + i; fs.append((k, k + 1, k + nx + 2, k + nx + 1))
    me = bpy.data.meshes.new("sh"); me.from_pydata(vs, [], fs); uv = me.uv_layers.new()
    for p in me.polygons:
        for li in p.loop_indices: x, y, _ = me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv = (x / w + .5, y / h + .5)
    m = M(rough=.82); m.image(img); m.bump(m.noise(14, 8), .1, .01); o = _add(me, m.m); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = thick; s.offset = -1; bpy.context.view_layer.update(); return _bake(o)


def wrap(img, r, z, h, arc=170, turn=0, off=.012):
    """A printed label around a round container."""
    n = 90; vs, fs = [], []
    for i in range(n + 1):
        a = R(-90 - arc / 2 + arc * i / n + turn); vs += [((r + off) * math.cos(a), (r + off) * math.sin(a), z - h / 2), ((r + off) * math.cos(a), (r + off) * math.sin(a), z + h / 2)]
    for i in range(n): fs.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    me = bpy.data.meshes.new("w"); me.from_pydata(vs, [], fs); uv = me.uv_layers.new()
    for p in me.polygons:
        for li in p.loop_indices: k = me.loops[li].vertex_index; uv.data[li].uv = ((k // 2) / n, k % 2)
    m = M(rough=.6); m.image(img); m.bump(m.noise(20, 6), .06, .008); return _add(me, m.m)


def prop(name, objs, loc=(0, 0, 0), rot=(0, 0, 0), scale=1):
    """Everything that makes up one real-world thing. The mistake check works prop against prop."""
    _n[0] += 1; name = f"{name}.{_n[0]}"; e = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(e)
    for o in objs:
        if o.parent is None: o.parent = e
    e.location = loc; e.rotation_euler = [R(a) for a in rot]; e.scale = (scale,) * 3; PROPS[name] = e; bpy.context.view_layer.update(); return e


def _parts(e):
    out = []
    for c in e.children: out += _parts(c) if c.type == "EMPTY" else [c]
    return out


# ---------------------------------------------------------------- printing (labels, documents, signs)
def printed(name, w, h, draw, bg="#F6F3EA", ppcm=90):
    """Make a printed picture: draw(d, W, H) paints it with PIL. Returns the file."""
    im = Image.new("RGB", (int(w * ppcm), int(h * ppcm)), bg); draw(ImageDraw.Draw(im), *im.size)
    p = os.path.join(TMP, f"{name}_{_n[0]}.png"); im.filter(ImageFilter.GaussianBlur(.5)).save(p); return p


def center(d, x, y, t, f, fill): d.text((x, y), t, font=f, fill=fill, anchor="mm")


# ---------------------------------------------------------------- props
def gavel(loc=(0, 0, 3), rot=(0, 0, 0)):
    w = wood("#3A1B0D", "#6E3A1E", .28, "z", .6, .6); b = metal("#C79A45", .2)
    head = soft([(0, 0), (1.95, 0), (2.25, .3), (2.25, 1.0), (1.85, 1.3), (1.85, 1.75), (2.0, 1.85), (2.0, 6.15), (1.85, 6.25), (1.85, 6.7), (2.25, 7), (2.25, 7.7), (1.95, 8), (0, 8)], .12)
    hz = [lathe(head, w), lathe(soft([(1.86, 1.36), (1.98, 1.38), (1.98, 1.68), (1.86, 1.7)], .03), b), lathe(soft([(1.86, 6.3), (1.98, 6.32), (1.98, 6.62), (1.86, 6.64)], .03), b)]
    for o in hz: o.matrix_world = Matrix.Rotation(R(90), 4, "Y") @ Matrix.Translation((0, 0, -4)) @ o.matrix_world
    wy = wood("#3A1B0D", "#6E3A1E", .28, "z", .6, .6)
    hd = lathe(soft([(0, 0), (.62, 0), (.8, .35), (.72, 1.0), (.55, 2.2), (.6, 6), (.78, 10), (.7, 13), (.5, 14.5), (.62, 15.2), (.62, 17.3), (0, 17.3)], .15), wy)
    hd.matrix_world = Matrix.Translation((0, 0, 0)) @ Matrix.Rotation(R(90), 4, "X") @ Matrix.Translation((0, 0, 1.6)) @ hd.matrix_world
    hd.matrix_world = Matrix.Rotation(R(180), 4, "Z") @ Matrix.Scale(-1, 4, (0, 1, 0)) @ hd.matrix_world if False else hd.matrix_world
    return prop("gavel", hz + [hd], loc, rot)


def sound_block(loc=(0, 0, 0)):
    w = wood("#3A1B0D", "#6E3A1E", .28, "x", .7, .6); return prop("sound block", [lathe(soft([(0, 0), (5.2, 0), (5.5, .25), (5.5, .9), (5.0, 1.25), (4.7, 1.9), (4.4, 2.1), (0, 2.1)], .14), w)], loc)


GUMMY = {"red": "#E0141C", "orange": "#FF6A08", "yellow": "#FFC414", "green": "#3FAE2F", "purple": "#8A1F96", "pink": "#F0407A"}
def gummy(loc=(0, 0, 0), color="red", rot=(0, 0, 0), size=1.9, seed=1, sugar=1150):
    """A square THC edible: soft, see-through, slightly slumped, rolled in sugar crystals."""
    random.seed(seed); c = GUMMY.get(color, color)
    m = M(c, .3, Subsurface_Weight=.75, Subsurface_Radius=(1, .35, .25), Subsurface_Scale=.45, Transmission_Weight=.22, IOR=1.4); m.bump(m.noise(2.2, 5), .35, .08)
    o = box((0, 0, 0), (size, size, size * .74), m.m, size * .17, seg=7)
    for v in o.data.vertices: k = 1 - .055 * (v.co.z / (size * .37)); v.co.x *= k * (1 + random.uniform(-.004, .004)); v.co.y *= k; v.co.z += -.035 * size * max(0, 1 - (v.co.x ** 2 + v.co.y ** 2) / (size * .5) ** 2) * (v.co.z > 0)
    g = M("#FFFFFF", .12, Transmission_Weight=.7, IOR=1.5).m
    tris = []; me = o.data; me.calc_loop_triangles(); tot = 0
    for t in me.loop_triangles: tot += t.area; tris.append((tot, t))
    import bisect; keys = [a for a, _ in tris]; vs, fs = [], []; patch = [Vector([random.uniform(-1, 1) for _ in "xyz"]).normalized() for _ in range(5)]
    for _ in range(sugar):
        t = tris[bisect.bisect(keys, random.uniform(0, tot * .9999))][1]; a, b = random.random(), random.random()
        if a + b > 1: a, b = 1 - a, 1 - b
        A, B, C = (me.vertices[i].co for i in t.vertices); p = A + (B - A) * a + (C - A) * b; nrm = t.normal
        if any(nrm.dot(q) > .93 for q in patch[:2]) and random.random() < .65: continue
        s = random.uniform(.014, .036); q = Matrix.Rotation(random.uniform(0, 6.28), 3, Vector([random.uniform(-1, 1) for _ in "xyz"]).normalized() if True else "Z"); k = len(vs)
        for x in (-1, 1):
            for y in (-1, 1):
                for z in (-1, 1): vs.append(p + nrm * s * .45 + q @ Vector((x * s, y * s * random.uniform(.7, 1), z * s)))
        fs += [tuple(k + i for i in f) for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    sm = bpy.data.meshes.new("sugar"); sm.from_pydata(vs, [], fs); return prop("gummy", [o, _add(sm, g, False)], loc, rot)


def loose_sugar(n=160, spread=(9, 6), at=(0, 0), seed=3):
    random.seed(seed); g = M("#FFFFFF", .2, Transmission_Weight=.4).m; vs, fs = [], []
    for _ in range(n):
        x, y = random.gauss(at[0], spread[0] / 2), random.gauss(at[1], spread[1] / 2); s = random.uniform(.018, .042); a = random.uniform(0, 1.6); k = len(vs)
        for X in (-1, 1):
            for Y in (-1, 1):
                for z in (0, 2): vs.append((x + s * (X * math.cos(a) - Y * math.sin(a)), y + s * (X * math.sin(a) + Y * math.cos(a)), z * s))
        fs += [tuple(k + i for i in f) for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    me = bpy.data.meshes.new("ls"); me.from_pydata(vs, [], fs); return _add(me, g, False)


def car_key(loc=(0, 0, 1), rot=(0, 0, 0)):
    """A modern remote key with a flip-out blade and a split ring."""
    b = plastic("#17181A", .38); trim = metal("#B9BCC0", .2); btn = rubber("#26282B"); ink = plain("#D8DADC", .6)
    o = [box((0, 0, .65), (3.7, 7.2, 1.2), b, .5, seg=8), box((0, 0, .65), (3.78, 6.6, .16), trim, .07)]
    for y, k in ((1.75, 0), (.1, 1), (-1.55, 2)):
        o.append(box((0, y, 1.27), (2.1, 1.25, .16), btn, .07))
        if k < 2: o += [box((0, y - .12, 1.36), (.5, .38, .02), ink, .01), tube([(-.16, y + .06, 1.36), (-.16, y + .3, 1.36), ((.16 if k == 0 else .1), y + .34, 1.36), ((.16), y + (.06 if k == 0 else .26), 1.36)], .03, ink)]
        else: o += [box((0, y, 1.36), (.72, .3, .02), ink, .01), box((-.02, y + .2, 1.36), (.42, .16, .02), ink, .01)]
    o += [box((0, 3.75, .65), (1.5, .9, .62), trim, .12), box((0, 6.9, .65), (.92, 6.2, .24), metal("#C6C8CB", .26), .05), box((0, 6.7, .775), (.22, 5.2, .02), metal("#8E9093", .4), .005)]
    o += [box((.36 * s, 5.0 + i * .62, .775), (.16, .3, .02), metal("#8E9093", .4), .004) for i in range(8) for s in (1,)]
    ring = [(1.55 * math.cos(a) + 0, -4.7 + 1.55 * math.sin(a), .12 + (.13 if a > 3.3 else 0)) for a in [i / 24 * 2 * math.pi for i in range(24)]]
    o += [tube([(-.55, -3.45, .6), (-.4, -3.85, .5), (.4, -3.85, .5), (.55, -3.45, .6)], .13, trim), tube(ring, .085, metal(), True)]
    return prop("car key", o, loc, rot)


def joint(loc=(0, 0, .6), rot=(0, 0, 0), length=10.5, seed=1, used=0):
    """A store-bought pre-roll lying along +Y: thin see-through brown paper with the ground flower showing, a plain tan
    filter tip at the narrow end, and an open, slightly crimped top. Never white paper. used = how much has burned (0-.8)."""
    from mathutils import noise as N
    random.seed(seed); L = length; r0, r1, T = .37, .64, L * .25; s = 120; end = L * (1 - used); off = Vector((seed * 7.3, seed * 3.1, 0))
    def rad(y): return r0 + (r1 - r0) * min(1, y / L)
    def skin(y0, y1, n, lump, m, rim=0):
        vs, fs = [], []
        for j in range(n + 1):
            y = y0 + (y1 - y0) * j / n
            for i in range(s):
                a = 2 * math.pi * i / s; p = Vector((math.cos(a), y, math.sin(a))); k = max(0, 1 - (y1 - y) / .5) if rim else 0
                r = rad(y) * (1 + lump * (N.noise(p * 1.5 + off) * .05 + N.noise(p * 4.5 + off) * .022)) * (1 + rim * k * (.05 * math.sin(4 * a + seed) + .035 * math.sin(9 * a + 2 * seed)))
                if lump and abs((a - 1.2 - y * .03 + math.pi) % (2 * math.pi) - math.pi) < .1: r += .008          # glued seam
                vs.append((r * math.cos(a), y + rim * k * (.09 * math.sin(3 * a + seed) + .05 * math.sin(8 * a)), r * math.sin(a)))
        for j in range(n):
            for i in range(s): a, b = j * s + i, j * s + (i + 1) % s; fs.append((a, a + s, b + s, b))
        me = bpy.data.meshes.new("j"); me.from_pydata(vs, [], fs); return _add(me, m, angle=70)
    # flower seen through the paper: flecks of green, olive, straw and brown, all muted by the brown wrap
    m = M("#6B5836", .62, Coat_Weight=.12, Coat_Roughness=.4); v = m.n.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 9; v.inputs["Randomness"].default_value = 1; m.l.new(m.co.outputs["Object"], v.inputs["Vector"])
    sp = m.n.new("ShaderNodeSeparateColor"); m.l.new(v.outputs["Color"], sp.inputs[0]); fleck = m.ramp(sp.outputs[0], [(.05, "#43401F"), (.3, "#5E5229"), (.5, "#75602F"), (.72, "#8A7440"), (.95, "#A08A55")])
    cloud = m.ramp(m.noise(3.2, 8, rough=.7), [(.3, "#4C4424"), (.52, "#74602F"), (.72, "#94794A")]); mx = m.n.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[0].default_value = .5; m.l.new(fleck, mx.inputs[6]); m.l.new(cloud, mx.inputs[7])
    wrap_ = m.n.new("ShaderNodeMix"); wrap_.data_type = "RGBA"; wrap_.inputs[0].default_value = .3; m.l.new(mx.outputs[2], wrap_.inputs[6]); wrap_.inputs[7].default_value = rgb("#A47E4E"); m.color(wrap_.outputs[2]); m.bump(m.noise(6, 8), .35, .05); m.bump(m.noise(60, 3, (1, .1, 1)), .1, .006)
    tipm = M("#B58250", .74); tipm.color(tipm.ramp(tipm.noise(30, 6, (1, .15, 1)), [(.35, "#A37C52"), (.65, "#B99368")])); tipm.bump(tipm.noise(40, 4, (1, .1, 1)), .12, .008)
    o = [skin(T - .02, end, 150, 1, m.m, 0 if used else 1), skin(0, T, 30, .12, tipm.m)]
    k = plain("#C99B68", .85); sp = [((.05 + .27 * t / 40) * math.cos(t * .55), .03, (.05 + .27 * t / 40) * math.sin(t * .55)) for t in range(41)]; o.append(tube(sp, .026, k)); o.append(lathe([(0, 0), (rad(0) * .97, 0)], plain("#7A5432", .95), (0, .1, 0), (-90, 0, 0), 48))
    if not used:                                       # open top: loose ground flower just below the paper edge
        g = M("#6A6A38", .92); g.color(g.ramp(g.noise(6, 8, rough=.75), [(.3, "#3F4222"), (.52, "#6D6B38"), (.72, "#9A9460")])); g.bump(g.noise(12, 6), 1, .08); c = ball((0, end - .2, 0), rad(end) * .93, g.m, (1, .28, 1), 5)
        for q in c.data.vertices: q.co *= 1 + .2 * N.noise(q.co * 5 + off) + .1 * N.noise(q.co * 13 + off)
        o.append(c)
    else:
        ash = M("#8B8783", .95); ash.color(ash.ramp(ash.noise(9, 8), [(.35, "#4A4643"), (.6, "#B9B5B0")])); ash.bump(ash.noise(8, 8), 1, .12); rr = rad(end)
        a = lathe(soft([(0, 0), (rr * .97, 0), (rr * .95, .5), (rr * .78, .95), (rr * .3, 1.2), (0, 1.22)], .12), ash.m, (0, end - .02, 0), (-90, 0, 0), 48); d = a.modifiers.new("d", "DISPLACE"); t = bpy.data.textures.new("t", "CLOUDS"); t.noise_scale = .22; d.texture = t; d.strength = .14; bpy.context.view_layer.update(); o.append(_bake(a))
        o.append(lathe([(rad(end - .3) + .03, -.3), (rad(end) + .025, 0), (rad(end) - .05, .03)], M("#1D1512", .95).m, (0, end, 0), (-90, 0, 0), 48))
    return prop("pre-roll", o, loc, rot)


def study_paper(kicker, title, sub, results, text, loc=(0, 0, 0), rot=(0, 0, 0), w=19, h=25):
    """A stapled, printed research paper: title, a results box with ticks and crosses, two columns of small print.
    results = [("Felt high", True), ...]. text = our own plain sentences about the study, never the real paper's words."""
    ink, red, green = "#1B1D20", "#B3261E", "#2C6E49"
    def d(p, W, H):
        L, Rr = W * .085, W * .915; p.text((L, H * .05), kicker, font=font("s", W * .026), fill="#24425C", anchor="lm"); p.line([(L, H * .07), (Rr, H * .07)], fill="#24425C", width=6); y = H * .115
        for t in title: p.text((L, y), t, font=font("sb", W * .088), fill=ink, anchor="lm"); y += H * .068
        p.text((L, y - H * .008), sub, font=font("sr", W * .036), fill="#55595E", anchor="lm"); y += H * .032; bh = H * .058 + H * .078 * len(results)
        p.rectangle((L, y, Rr, y + bh), fill="#E9EEF2"); p.rectangle((L, y, L + 10, y + bh), fill="#24425C"); p.text((L + W * .04, y + H * .03), "Results", font=font("sb", W * .045), fill="#24425C", anchor="lm"); q = W * .062; t = int(W * .011)
        for i, (r, ok) in enumerate(results):
            Y = y + H * .058 + H * .078 * i + H * .03; x0, y0 = L + W * .04, Y - q / 2; p.rectangle((x0, y0, x0 + q, y0 + q), fill="#FFFFFF", outline=ink, width=5); p.text((x0 + q * 1.5, Y), r, font=font("sb", W * .068), fill=ink, anchor="lm")
            if ok: p.line([(x0 + q * .18, y0 + q * .52), (x0 + q * .42, y0 + q * .78), (x0 + q * .86, y0 + q * .2)], fill=green, width=t, joint="curve")
            else: p.line([(x0 + q * .2, y0 + q * .2), (x0 + q * .8, y0 + q * .8)], fill=red, width=t); p.line([(x0 + q * .8, y0 + q * .2), (x0 + q * .2, y0 + q * .8)], fill=red, width=t)
        y += bh + H * .03; f = font("sr", W * .0235); cw = (Rr - L) * .478; lh = H * .0195; words = []; lines = []
        for head, body in text:
            lines.append((head, 1)); cur = ""
            for x in body.split():
                if p.textlength(cur + " " + x, font=f) > cw: lines.append((cur, 0)); cur = x
                else: cur = (cur + " " + x).strip()
            lines += [(cur, 0), ("", 0)]
        per = int((H * .95 - y) / lh)
        while per < len(lines) and per > 1 and (lines[per - 1][1] or not lines[per - 1][0]) and lines[per - 1][1]: lines.insert(per - 1, ("", 0))      # never leave a heading alone at the foot of a column
        for i, (t_, b) in enumerate(lines[:per * 2]): p.text((L + (i // per) * (Rr - L) * .522, y + (i % per) * lh), t_, font=font("sb", W * .0255) if b else f, fill="#24425C" if b else "#34373B", anchor="lm")
    top = sheet(w, h, printed("study", w, h, d, "#FBFAF6", 95), .22, .015, 4, .05); top.location.z = .075
    under = [box((x, y, .02 + i * .025), (w, h, .02), paper("#F3F1EA"), .004, (0, 0, a), 1) for i, (x, y, a) in enumerate(((.18, -.14, -.9), (-.08, -.05, .5)))]
    st = box((-w / 2 + 1.5, h / 2 - 1.1, .165), (1.2, .09, .07), metal("#C3C6CA", .2), .02, (0, 0, 38), 2); return prop("study", [top, st] + under, loc, rot)


def crumpled(loc=(0, 0, 2), r=2.4, seed=1):
    """A sheet of paper crushed into a ball: flat facets, sharp creases."""
    from mathutils import noise as N
    random.seed(seed); m = M("#F1EEE6", .92); o = ball((0, 0, 0), r, m.m, sub=5); off = Vector((seed * 9.1, seed * 4.7, seed))
    v = m.n.new("ShaderNodeTexVoronoi"); v.feature = "DISTANCE_TO_EDGE"; v.inputs["Scale"].default_value = 1.5; m.l.new(m.co.outputs["Object"], v.inputs["Vector"]); m.bump(m.ramp(v.outputs[0], [(0, 1.0), (.09, .35), (.3, 0.0)]), .45, .06); m.bump(m.noise(2.6, 7, rough=.62), .5, .12)
    for v in o.data.vertices:
        d = v.co.normalized(); k = 1 + .3 * N.noise(d * 1.5 + off)
        for f, w in ((1.9, .3), (4.1, .13)): q, _ = N.voronoi(d * f + off * f, distance_metric="DISTANCE"); k -= w * max(0, .42 - (q[1] - q[0])) * random.uniform(.9, 1.1)         # valleys along the folds
        v.co = d * r * k
    w = o.modifiers.new("d", "DECIMATE"); w.ratio = .055; w = o.modifiers.new("b", "BEVEL"); w.width = r * .016; w.segments = 2; w.limit_method = "ANGLE"; w.angle_limit = R(14); bpy.context.view_layer.update(); o = _bake(o)
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); o.data.set_sharp_from_angle(angle=R(24))
    return prop("crumpled paper", [o], loc, (seed * 50, seed * 30, 0))


def snapped_pencil(a=(0, 0, .5), b=(8, 0, .5), turn_a=0, turn_b=0, c="#E0A21B"):
    """A pencil broken in two, with splintered wood at the break. Returns both halves."""
    def stub(L, seed):
        random.seed(seed); vs, fs = [], []; n = 72; w = wood("#C79A66", "#E8C798", .75, "z", .5, 0); H = [random.uniform(0, .35) + (random.uniform(.3, 1.1) if random.random() < .22 else 0) for _ in range(n)]; H = [(H[i - 1] + 2 * H[i] + H[(i + 1) % n]) / 4 for i in range(n)]
        for q, z in ((.355, -.3), (.35, None), (.2, None), (.1, None)):
            for i in range(n): t = 2 * math.pi * i / n; h = z if z is not None else H[i] * {.35: 1, .2: .75, .1: .4}[q] + random.uniform(-.05, .05); vs.append((q * math.cos(t), L + h, q * math.sin(t)))
        for j in range(3):
            for i in range(n): p, r_ = j * n + i, j * n + (i + 1) % n; fs.append((p, p + n, r_ + n, r_))
        me = bpy.data.meshes.new("st"); me.from_pydata(vs, [], fs); return [_add(me, w, False), lathe([(0, 0), (.1, 0), (.1, .5), (.04, .62), (0, .6)], plain("#2A2A2C", .4), (0, L, 0), (-90, 0, 0), 20)]
    p = plastic(c, .3); body = lambda L: lathe([(0, 0), (.4, 0), (.4, L), (.36, L + .02), (0, L + .02)], p, (0, 0, 0), (-90, 0, 0), 6)
    er = [body(7), lathe(soft([(0, 0), (.4, 0), (.41, .4), (.38, .5), (.41, .6), (.41, 1.2), (0, 1.2)], .03), metal("#C9B06A", .25), (0, -1.15, 0), (-90, 0, 0)), lathe(soft([(0, 0), (.33, 0), (.38, .1), (.38, 1.0), (0, 1.0)], .08), rubber("#D77C84"), (0, -2.0, 0), (-90, 0, 0))] + stub(7, 3)
    tp = [body(6), lathe([(.36, 0), (.1, 1.7), (0, 1.7)], wood("#C79A66", "#E2BE8C", .6, "z", .5, 0), (0, 0, 0), (90, 0, 0), 48), lathe([(.11, 1.62), (.03, 2.1), (0, 2.12)], plain("#2A2A2C", .4), (0, 0, 0), (90, 0, 0), 24)] + stub(6, 8)
    return prop("pencil half", er, a, (0, 0, turn_a)), prop("pencil half", tp, b, (0, 0, turn_b))


def supplement_bottle(label, loc=(0, 0, 0), rot=(0, 0, 0), h=8.2, r=2.3):
    """A closed amber supplement bottle with a ribbed white cap."""
    g = clear("#8A4210", .0, 1.5); w = plastic("#F0EFEA", .4)
    o = [lathe(soft([(0, .02), (r - .2, .02), (r, .2), (r, h - 1.5), (r - .5, h - .6), (r - .55, h), (r - .75, h), (r - .7, h - .65), (r - .2, h - 1.6), (r - .2, .4), (0, .32)], .18), g), lathe(soft([(0, h + 1.35), (r - .3, h + 1.35), (r - .2, h + 1.2), (r - .2, h - .35), (r - .5, h - .35), (r - .5, h + .2), (0, h + .2)], .1), w), wrap(label, r, h * .42, h * .58, 200)]
    o += [box(((r - .2) * math.cos(t), (r - .2) * math.sin(t), h + .42), (.06, .12, 1.3), w, .02, (0, 0, math.degrees(t)), 1) for t in [2 * math.pi * i / 56 for i in range(56)]]
    return prop("bottle", o, loc, rot)


def ashtray(loc=(0, 0, 0), c="#23262A"):
    """Glazed stoneware with rests cut into the rim."""
    m = M(c, .22, Coat_Weight=.5, Coat_Roughness=.08); m.color(m.ramp(m.noise(1.4, 8), [(.35, c), (.7, "#3A4046")])); m.bump(m.noise(1.8, 3), .1, .06)
    o = lathe(soft([(0, 0), (5.4, 0), (6.4, .5), (6.6, 2.6), (6.2, 2.9), (5.6, 2.6), (5.2, 1.0), (4.6, .6), (0, .55)], .22), m.m, steps=180)
    for v in o.data.vertices:
        a = math.atan2(v.co.y, v.co.x); r = math.hypot(v.co.x, v.co.y)
        for q in (R(-52), R(90), R(205)):
            w = r * abs(math.sin(a - q)) if math.cos(a - q) > 0 else 9
            if r > 5 and v.co.z > 1.7 and w < .95: v.co.z -= (v.co.z - 1.75) * (1 - (w / .95) ** 2) ** .5
    e = prop("ashtray", [o], loc); e["hollow"] = 1; return e


def bud(loc=(0, 0, 0), size=1, seed=1, rot=(0, 0, 0)):
    """A trimmed flower: a few hundred small overlapping bracts, sugar leaves, amber hairs, a light frost."""
    random.seed(seed); vs, fs = [], []; hue = []
    lobes = [(Vector((0, 0, .9)), 1.0)] + [(Vector((random.uniform(-.55, .55), random.uniform(-.45, .45), random.uniform(.2, 1.9))), random.uniform(.5, .78)) for _ in range(7)]
    mats = []
    for a, b in (("#4C5A34", "#7E875C"), ("#646F48", "#9A9F78"), ("#3E4C30", "#6D7850")):
        m = M(rough=.85, Subsurface_Weight=.15, Subsurface_Radius=(.4, 1, .2), Subsurface_Scale=.04); f = m.noise(7, 6); m.color(m.ramp(f, [(.38, a), (.62, b), (.72, "#DDE2C6")])); m.bump(m.noise(40, 4), .5, .02); mats.append(m.m)
    P = [[] for _ in mats]; F = [[] for _ in mats]
    for _ in range(400):
        c, r = random.choice(lobes); d = Vector([random.gauss(0, 1) for _ in "xyz"]).normalized(); p = c + d * r * random.uniform(.82, 1.0)
        up = (d + Vector((0, 0, random.uniform(.35, .9)))).normalized(); side = up.cross(d); side = side.normalized() if side.length > .01 else Vector((1, 0, 0)); nrm = side.cross(up)
        L, W = random.uniform(.38, .66), random.uniform(.19, .31); q = random.randrange(3); k = len(P[q])
        P[q] += [p, p + up * L * .4 + side * W + nrm * .03, p + up * L * .45 + nrm * .15, p + up * L * .4 - side * W + nrm * .03, p + up * L + nrm * random.uniform(-.09, .02), p + up * L * .4 - nrm * .09]
        F[q] += [tuple(k + i for i in f) for f in ((0, 1, 2), (0, 2, 3), (1, 4, 2), (2, 4, 3), (0, 5, 1), (0, 3, 5), (1, 5, 4), (3, 4, 5))]
    out = []
    for v, f, m in zip(P, F, mats): me = bpy.data.meshes.new("bd"); me.from_pydata(v, [], f); out.append(_add(me, m))
    out.append(ball((0, 0, .95), .8, mats[2], (1, .9, 1.15), 3)); hv, hf = [], []
    for _ in range(90):                                # fine amber hairs
        c, r = random.choice(lobes); d = Vector([random.gauss(0, 1) for _ in "xyz"]).normalized(); p = c + d * r * .98; k = len(hv); w = .014
        for q in (p, p + d * .12 + Vector((0, 0, .05)), p + d * .2 + Vector((random.uniform(-.12, .12), random.uniform(-.12, .12), random.uniform(0, .16)))): hv += [q + Vector(t) * w for t in ((1, 0, 0), (-.5, .87, .3), (-.5, -.87, -.3))]
        hf += [(k + 3 * j + i, k + 3 * j + (i + 1) % 3, k + 3 * j + 3 + (i + 1) % 3, k + 3 * j + 3 + i) for j in range(2) for i in range(3)]
    me = bpy.data.meshes.new("hair"); me.from_pydata(hv, [], hf); hv = [_add(me, plain("#C8752A", .7))]
    return prop("bud", out + hv, loc, rot, size)


def jar(loc=(0, 0, 0), label=None, buds=30, h=8.5, r=3.5, lid="#141516", seed=1, arc=170, lh=4.2):
    g = clear("#FBFFFC"); o = [lathe(soft([(0, .02), (r - .2, .02), (r, .25), (r, h - .9), (r - .35, h - .5), (r - .35, h + .3), (r - .6, h + .3), (r - .6, h - .55), (r - .28, h - 1.0), (r - .28, .6), (r - .5, .42), (0, .42)], .12), g),
        lathe(soft([(0, h + 1.35), (r - .05, h + 1.35), (r + .02, h + 1.25), (r + .02, h - .45), (r - .1, h - .45), (r - .1, h + .5), (0, h + .5)], .08), plastic(lid, .4))]
    for i in range(60): a = 2 * math.pi * i / 60; o.append(box(((r + .02) * math.cos(a), (r + .02) * math.sin(a), h + .4), (.05, .12, 1.45), plastic(lid, .4), .02, (0, 0, math.degrees(a)), 1))
    if label: o.append(wrap(label, r, h * .46, lh, arc))
    j = prop("jar", o, loc); random.seed(seed); k = 0; z = .5 + .95
    while z < h - 1.9 and k < buds:                    # packed in rings like a real jar: against the glass, layer on layer
        for i in range(6):
            if k >= buds: break
            a = 2 * math.pi * (i / 5) + z * 1.3; q = r - 1.55 if i < 5 else .1; sz = random.uniform(.76, .9); m = Matrix.Rotation(random.uniform(0, 6.28), 4, "Z") @ Matrix.Rotation(R(random.uniform(-60, 60)), 4, "X")
            b = bud(seed=seed * 10 + k % 7, size=sz); b.matrix_world = Matrix.Translation((loc[0] + q * math.cos(a), loc[1] + q * math.sin(a), loc[2] + z + random.uniform(-.1, .15))) @ m @ Matrix.Scale(sz, 4) @ Matrix.Translation((0, 0, -.95)); PROPS.pop(b.name, None); k += 1; _keep_inside(b, loc, r - .3, .46, h - .6)
        z += 1.45
    return j


def _keep_inside(b, at, r, z0, z1):
    """Contents must never poke through the glass: nudge, and shrink if needed, until they clear it."""
    for _ in range(12):
        bpy.context.view_layer.update(); vs = _world_mesh(_parts(b))[0]; lo, hi = min(v.z for v in vs) - at[2], max(v.z for v in vs) - at[2]; far = max(vs, key=lambda v: math.hypot(v.x - at[0], v.y - at[1])); d = math.hypot(far.x - at[0], far.y - at[1])
        if lo >= z0 - .01 and hi <= z1 + .01 and d <= r + .01: return
        if lo < z0: b.location.z += z0 - lo
        elif hi > z1: b.location.z -= hi - z1
        if d > r: b.location.x -= (far.x - at[0]) / d * (d - r + .02); b.location.y -= (far.y - at[1]) / d * (d - r + .02)
        b.scale = [q * .985 for q in b.scale]
    raise SystemExit("NOT RENDERED: contents don't fit inside the jar")


def dropper_bottle(loc=(0, 0, 0), label=None, h=6.6, r=1.65, rot=(0, 0, 0)):
    amber = clear("#8A4210", .0, 1.5); o = [lathe(soft([(0, .02), (r - .2, .02), (r, .2), (r, h - 1.1), (r - .5, h - .35), (.95, h), (.95, h + .5), (.72, h + .5), (.72, h - .05), (r - .7, h - .5), (r - .2, h - 1.2), (r - .2, .4), (0, .32)], .16), amber),
        lathe(soft([(0, .34), (r - .22, .42), (r - .22, h * .66), (0, h * .66)], .05), M("#C9862A", .02, Transmission_Weight=.8, IOR=1.4).m), lathe(soft([(0, h + 1.5), (1.08, h + 1.5), (1.12, h + .1), (1.0, h + .1), (1.0, h + .6), (0, h + .6)], .08), plastic("#101112", .42)),
        lathe(soft([(.55, h + 1.4), (.6, h + 1.7), (.68, h + 2.6), (.6, h + 3.4), (.35, h + 3.8), (0, h + 3.85)], .2), rubber("#141416"))]
    if label: o.append(wrap(label, r, h * .43, h * .52, 235))
    return prop("dropper bottle", o, loc, rot)


def pump_bottle(loc=(0, 0, 0), label=None, h=13, r=2.7, c="#F1F0EC", rot=(0, 0, 0)):
    p = plastic(c, .36); o = [lathe(soft([(0, 0), (r - .2, 0), (r, .25), (r, h - 1.6), (r - .7, h - .5), (1.15, h), (1.15, h + .6), (0, h + .6)], .3), p), lathe(soft([(0, h + 1.9), (1.0, h + 1.9), (1.3, h + 1.6), (1.32, h + .3), (0, h + .3)], .1), p),
        lathe([(.34, h + 1.8), (.34, h + 3.2)], p), lathe(soft([(0, h + 4.1), (1.0, h + 4.1), (1.05, h + 3.2), (0, h + 3.1)], .15), p), box((1.5, 0, h + 3.72), (2.4, .8, .62), p, .22), box((2.62, 0, h + 3.35), (.5, .5, .7), p, .15)]
    if label: o.append(wrap(label, r, h * .43, h * .52, 200))
    return prop("pump bottle", o, loc, rot)


def carton(loc=(0, 0, 0), w=20, d=15, h=11, rot=(0, 0, 0), t=.35):
    """An open shipping box with its flaps folded out."""
    k = kraft(); o = [box((0, 0, t / 2), (w, d, t), k, .04, seg=2)]
    for s in (-1, 1): o += [box((s * (w / 2 - t / 2), 0, h / 2), (t, d, h), k, .04, seg=2), box((0, s * (d / 2 - t / 2), h / 2), (w - 2 * t, t, h), k, .04, seg=2)]
    for s, a in ((-1, 28), (1, 38)): f = box((0, 0, 0), (d * .48, d - .1, t * .8), k, .04, seg=2); f.matrix_world = Matrix.Translation((s * (w / 2 - .1), 0, h + .05)) @ Matrix.Rotation(R(s * a), 4, "Y") @ Matrix.Translation((s * d * .24, 0, 0)); o.append(f)
    for s, a in ((-1, 50), (1, 24)): f = box((0, 0, 0), (w - .1, d * .48, t * .8), k, .04, seg=2); f.matrix_world = Matrix.Translation((0, s * (d / 2 - .1), h + .05)) @ Matrix.Rotation(R(-s * a), 4, "X") @ Matrix.Translation((0, s * d * .24, 0)); o.append(f)
    return prop("carton", o, loc, rot)


def cartridge(loc=(0, 0, .6), rot=(0, 0, 0), oil="#D9921A", fill=.8):
    """A 510 vape cartridge standing up (rotate it to lie down)."""
    st = metal("#CFD1D4", .2); g = clear("#FFFFFF"); top = plastic("#0F1011", .3); H = 2.9
    o = [lathe(soft([(0, 0), (.33, 0), (.33, .42), (.5, .46), (.53, .55), (.53, .95), (0, .95)], .03), st)] + [lathe(soft([(.325, .06 + i * .07), (.355, .085 + i * .07), (.325, .11 + i * .07)], .01), st, steps=48) for i in range(5)]
    o += [lathe(soft([(.53, .95), (.53, .95 + H), (.44, .95 + H), (.44, .95)], .02), g), lathe(soft([(.13, .97), (.13, .93 + H)], .01), st), lathe(soft([(.15, .97), (.432, .97), (.432, .97 + H * fill), (.15, .97 + H * fill)], .01), M(oil, .02, Transmission_Weight=.75, IOR=1.45, Subsurface_Weight=.2, Subsurface_Radius=(1, .5, .1), Subsurface_Scale=.2).m),
          lathe(soft([(0, .95 + H), (.54, .95 + H), (.54, 1.2 + H), (0, 1.2 + H)], .02), st), lathe(soft([(.5, 1.2 + H), (.5, 1.6 + H), (.4, 2.6 + H), (.36, 3.1 + H), (.12, 3.15 + H), (0, 3.0 + H)], .1), top)]
    return prop("cartridge", o, loc, rot)


def vape(loc=(0, 0, .6), c="#D8406B", rot=(0, 0, 0), c2=None):
    """A disposable vape lying on its back, mouthpiece toward +Y."""
    b = M(c, .34, Coat_Weight=.35, Coat_Roughness=.2)
    if c2:
        g = b.n.new("ShaderNodeSeparateXYZ"); b.l.new(b.co.outputs["Object"], g.inputs[0]); mp = b.n.new("ShaderNodeMapRange"); mp.inputs[1].default_value = -3.5; mp.inputs[2].default_value = 3.5; b.l.new(g.outputs[1], mp.inputs[0]); b.color(b.ramp(mp.outputs[0], [(.15, c), (.85, c2)]))
    def lab(d, W, H): center(d, W / 2, H * .36, "THC", font("b", H * .5), "#1E2226"); center(d, W / 2, H * .78, "1 GRAM", font("s", H * .2), "#1E2226")
    mouth = box((0, 5.0, .65), (2.1, 2.7, 1.1), plastic("#151618", .3), .3, seg=7, cuts=6)       # flattened, tapering mouthpiece
    for v in mouth.data.vertices: t = max(0, (v.co.y + 1.35) / 2.7); v.co.x *= 1 - .42 * t * t; v.co.z *= 1 - .5 * t
    st = sheet(1.7, 1.5, printed("vlab", 1.7, 1.5, lab, "#F4F2EC", 160), 0, .012, wave=0, nx=2, ny=2); st.location = (0, -2.0, 1.245)
    o = [box((0, 0, .65), (2.3, 7.8, 1.2), b.m, .42, seg=8), mouth, box((0, 6.33, .65), (.6, .06, .16), plastic("#000000", .9), .02), st,
         box((0, 1.75, 1.235), (1.12, 2.9, .06), plastic("#0D0E0F", .3), .03), box((0, 1.55, 1.262), (.84, 2.2, .05), M("#E08E12", .05, Coat_Weight=1, Subsurface_Weight=.4, Subsurface_Radius=(1, .5, .1), Subsurface_Scale=.2).m, .02), box((0, 2.86, 1.262), (.84, .38, .03), plastic("#8A8478", .15), .01), box((0, 1.75, 1.3), (.9, 2.7, .03), clear("#FFFFFF"), .012),
         ball((0, -3.35, 1.245), .09, plastic("#E8ECEF", .2), (1, 1, .25), 3)]
    return prop("vape", o, loc, rot)


def pencil(loc=(0, 0, .5), rot=(0, 0, 0), c="#E0A21B", L=16):
    p = plastic(c, .3); o = []
    def hexa(r, y0, y1, m, r1=None): return lathe([(0, 0), (r, 0), (r1 or r, y1 - y0), (0, y1 - y0)], m, (0, y0, 0), (-90, 0, 0), 6 if r1 is None else 48)
    o += [hexa(.4, 0, L, p), lathe([(.36, 0), (.1, 1.7), (0, 1.7)], wood("#C79A66", "#E2BE8C", .6, "z", .5, 0), (0, L, 0), (-90, 0, 0), 48), lathe([(.11, 1.62), (.03, 2.1), (0, 2.12)], plain("#2A2A2C", .4), (0, L, 0), (-90, 0, 0), 24),
          lathe(soft([(0, 0), (.4, 0), (.41, .4), (.38, .5), (.41, .6), (.41, 1.2), (0, 1.2)], .03), metal("#C9B06A", .25), (0, -1.15, 0), (-90, 0, 0)), lathe(soft([(0, 0), (.33, 0), (.38, .1), (.38, 1.0), (0, 1.0)], .08), rubber("#D77C84"), (0, -2.0, 0), (-90, 0, 0))]
    return prop("pencil", o, loc, rot)


def pen(loc=(0, 0, .5), rot=(0, 0, 0), c="#16233F"):
    p = plastic(c, .22); s = metal("#C9CBCE", .15)
    return prop("pen", [lathe(soft([(0, 0), (.42, 0), (.5, .3), (.52, 7), (.5, 7.1)], .08), p, rot=(-90, 0, 0)), lathe(soft([(.5, 7.1), (.54, 7.15), (.54, 7.45), (.5, 7.5)], .02), s, rot=(-90, 0, 0)), lathe(soft([(.5, 7.5), (.5, 11.5), (.3, 13), (.12, 13.6), (.05, 13.9), (0, 13.9)], .1), p, rot=(-90, 0, 0)), box((0, 2.0, .62), (.28, 4.4, .1), s, .04), box((0, .45, .52), (.28, .5, .28), s, .05)], loc, rot)


def petri_dish(loc=(0, 0, 0), r=4.5, seed=1, colonies=34):
    """A lab dish with mold and bacteria growing on it: shallow clear dish, amber gel, fuzzy and smooth colonies."""
    random.seed(seed); g = clear("#FBFDFC"); gel = M("#D9B878", .18, Transmission_Weight=.35, Subsurface_Weight=.4, Subsurface_Radius=(1, .7, .4), Subsurface_Scale=.3).m
    o = [lathe(soft([(0, .02), (r, .02), (r, 1.4), (r - .12, 1.4), (r - .12, .14), (0, .14)], .04), g), lathe(soft([(0, .15), (r - .16, .15), (r - .16, .5), (0, .47)], .05), gel)]; spots = []
    fuzz = []
    for a, b, c in (("#5E6B4C", "#93A07C", "#E9EBDD"), ("#3E4A44", "#7C8A80", "#DDE3DC")): m = M(rough=.98); m.color(m.ramp(m.noise(6, 8), [(.35, a), (.55, b), (.75, c)])); m.bump(m.noise(26, 6), 1, .1); fuzz.append(m.m)
    wet = [plain("#EFE6CC", .3), plain("#E3C98F", .28)]
    for i in range(colonies * 12):
        if len(spots) >= colonies: break
        big = len(spots) < 7; q = random.uniform(.5, 1.15) if big else random.uniform(.1, .26); t, d = random.uniform(0, 6.28), (r - .4 - q) * math.sqrt(random.random()); x, y = d * math.cos(t), d * math.sin(t)
        if any(math.hypot(x - X, y - Y) < q + Q + .06 for X, Y, Q in spots): continue
        spots.append((x, y, q)); c = ball((x, y, .47), q, random.choice(fuzz if big else wet), (1, 1, .22 if big else .35), 4)
        if big:
            for v in c.data.vertices: v.co *= random.uniform(.93, 1.05)
        o.append(c)
    return prop("petri dish", o, loc)


def tent_card(img, w, h, loc=(0, 0, 0), rot=(0, 0, 0), lean=14):
    """A folded card standing on the counter."""
    a = sheet(w, h, img, 0, .05, wave=0, nx=2, ny=2); a.matrix_world = Matrix.Translation((0, -h * math.sin(R(lean)), 0)) @ Matrix.Rotation(R(90 - lean), 4, "X") @ Matrix.Translation((0, h / 2, 0))
    b = box((0, 0, 0), (w, h, .05), paper("#EDE9DD"), .01, seg=1); b.matrix_world = Matrix.Translation((0, h * math.sin(R(lean)) + .06, 0)) @ Matrix.Rotation(R(90 + lean), 4, "X") @ Matrix.Translation((0, h / 2, 0)); return prop("card", [a, b], loc, rot)


# ---------------------------------------------------------------- set, light, camera
SURF = {
    "walnut": lambda: wood("#38241A", "#5A3E2C", .5, "x", 2.2), "oak": lambda: wood("#A98A66", "#C2A681", .55, "x", 2.2), "ash": lambda: wood("#C9BCA6", "#DDD2BF", .6, "x", 2.2),
    "slate": lambda: _stone("#24282C", "#3A4046"), "concrete": lambda: _stone("#8E8C87", "#ABA8A1"), "marble": lambda: _marble(), "linen": lambda: _linen("#C9BFAD"), "denim": lambda: _linen("#2B3A55")}


def notebook(loc=(0, 0, 0), rot=(0, 0, 0), w=20, h=26):
    """An open-topped view of a ruled school notepad with a margin line and spiral holes."""
    def d(p, W, H):
        for i in range(1, 32): p.line([(0, H * (.09 + i * .03)), (W, H * (.09 + i * .03))], fill="#A9C3DC", width=3)
        p.line([(W * .16, 0), (W * .16, H)], fill="#D98A8F", width=4)
        for i in range(24): p.ellipse((W * .03, H * (.03 + i * .04), W * .03 + 26, H * (.03 + i * .04) + 26), fill="#4A4B4D")
    o = [box((0, 0, .1), (w + .3, h + .3, .2), plain("#23507A", .5), .08), box((0, 0, .55), (w, h, .7), paper("#F4F2EC"), .03, seg=1)]; t = sheet(w, h, printed("note", w, h, d, "#FAF9F4", 60), 0, wave=0, nx=2, ny=2); t.location.z = .9; o.append(t); wire = metal("#BFC1C4", .25)
    for i in range(24): y = h / 2 - h * (.03 + i * .04) - .2; o.append(tube([(-w / 2 + .85 + .0, y, .9), (-w / 2 + .5, y, 1.35), (-w / 2 - .2, y, 1.2), (-w / 2 - .45, y, .5), (-w / 2 - .2, y, .12)], .06, wire))
    return prop("notebook", o, loc, rot)


def pouch(img, loc=(0, 0, 0), rot=(0, 0, 0), w=11, h=15, depth=5, back="#E9E4D6"):
    """A stand-up snack pouch: flat sealed top, full belly, folded bottom, foil creases."""
    m = M(rough=.33, Coat_Weight=.25, Coat_Roughness=.2); m.image(img); m.bump(m.noise(.5, 5, (1, .5, 1)), .35, .25); o = []; nx, ny = 60, 80
    for s in (-1, 1):
        vs, fs = [], []
        for j in range(ny + 1):
            for i in range(nx + 1):
                u, v = i / nx * 2 - 1, j / ny; belly = max(0, 1 - max(0, (v - .12) / .75) ** 1.6); side = max(0, 1 - abs(u) ** 2.4) ** .75
                y = depth / 2 * belly * side + .035 + .05 * math.sin(u * 5 + v * 9) * side * (.3 + v) * (1 if v < .86 else 0); vs.append((u * w / 2 * (1 - .035 * belly), s * y, v * h))
        for j in range(ny):
            for i in range(nx): k = j * (nx + 1) + i; fs.append((k, k + 1, k + nx + 2, k + nx + 1) if s < 0 else (k, k + nx + 1, k + nx + 2, k + 1))
        me = bpy.data.meshes.new("p"); me.from_pydata(vs, [], fs); uv = me.uv_layers.new()
        for p in me.polygons:
            for li in p.loop_indices: q = me.loops[li].vertex_index; uv.data[li].uv = ((q % (nx + 1)) / nx, (q // (nx + 1)) / ny)
        o.append(_add(me, m.m if s < 0 else plastic(back, .35)))
    for z in (.875, .895): o.append(box((0, -.06, h * z), (w * .98, .1, .07), plastic(back, .3), .02))
    return prop("pouch", o, loc, rot)


def tag(img, w, h, loc=(0, 0, 0), rot=(0, 0, 0), seed=2):
    """A card hang tag with a punched hole and a loop of cotton string, lying flat."""
    t = sheet(w, h, img, .05, .05, seed, .03); st = plain("#D9CBAF", .9, .5, 60); y = h / 2 - .75
    s = tube([(0, y, .17), (.5, y + 1.0, .16), (1.9, y + 2.4, .08), (3.2, y + 2.2, .08), (3.3, y + 1.0, .08), (2.0, y + .95, .1), (.7, y + .7, .17), (0, y, .19)], .065, st)
    return prop("tag", [t, lathe([(.2, .095), (.36, .105), (.36, .125), (.2, .125)], metal("#C9A65A", .25), (0, y, 0)), s], loc, rot)


def folder(img, loc=(0, 0, 0), rot=(0, 0, 0), w=24, h=17):
    """A manila folder with a few sheets inside."""
    c = paper("#D9BC84"); f = sheet(w, h, img, .0, .05, wave=.03); f.location.z = .42
    return prop("folder", [box((0, .25, .06), (w, h + .5, .1), c, .02, seg=1), box((w * .28, h / 2 + .8, .06), (6, 1.5, .1), c, .04, seg=2), box((0, -.05, .26), (w - 1.2, h - .7, .28), paper("#F5F3EE"), .02, seg=1), f], loc, rot)


def magnifier(loc=(0, 0, 0), rot=(0, 0, 0), r=3.6):
    """Lying flat on its rim; the glass is a real lens, so it really magnifies."""
    st = metal("#B9BCC0", .18); n = 24; lens = [(r * i / n, .62 - .0 - .28 * (i / n) ** 2) for i in range(n + 1)] ; lens = [(0, .3)] + [(r * i / n, .3) for i in range(1, n + 1)][::1]
    top = [(r * i / n, .56 - .2 * (i / n) ** 2) for i in range(n, -1, -1)]
    return prop("magnifier", [lathe(lens + top, clear("#FFFFFF", 0, 1.52), steps=128), lathe(soft([(r, .1), (r + .35, 0), (r + .45, .35), (r + .35, .75), (r, .7), (r, .1)], .1), st, steps=128), lathe(soft([(0, 0), (.4, 0), (.4, 1.3), (0, 1.3)], .08), st, (0, -r - .35, .42), (90, 0, 0)), lathe(soft([(0, 0), (.42, 0), (.6, .6), (.55, 3), (.62, 7.5), (.45, 8.4), (0, 8.4)], .2), plastic("#17181A", .3), (0, -r - 1.6, .62), (90, 0, 0))], loc, rot)


def camcorder(screen, loc=(0, 0, 0), rot=(0, 0, 0)):
    """A video camera seen from behind, with its flip-out screen open. screen = what it is filming."""
    b = plastic("#1B1C1F", .42); g = rubber("#101113"); s = metal("#8F9296", .3)
    o = [box((0, 0, 3.4), (5.4, 11, 6.2), b, .9, seg=8), lathe(soft([(0, 0), (2.4, 0), (2.5, 3), (2.3, 3.2), (0, 3.2)], .15), g, (0, 5.3, 3.8), (-90, 0, 0)), lathe(soft([(2.5, .5), (2.56, .55), (2.56, .9), (2.5, .95)], .02), s, (0, 5.3, 3.8), (-90, 0, 0)),
         box((.2, -5.6, 5.0), (2.4, 1.2, 1.7), g, .3), box((.2, -6.18, 5.0), (1.5, .1, .95), plastic("#050506", .1), .04), box((0, -5.55, 2.2), (3.9, .5, 2.6), plastic("#25272A", .5), .15), ball((1.9, -5.55, 5.9), .2, M("#D01818", .2, Emission_Color=rgb("#FF2020"), Emission_Strength=2.5).m, (1, .5, 1), 3),
         box((-1.2, 1, 6.75), (1.0, 6, .5), g, .2), box((.8, 1.5, 6.62), (1.7, .8, .35), s, .1), tube([(2.6, 4, 4.6), (3.6, 2, 4.4), (3.7, -2, 3.8), (2.6, -4, 3.4)], .32, g)]
    P = [box((0, 0, 0), (9.6, .75, 6.6), b, .28, seg=6), box((0, -.36, 0), (8.9, .08, 5.9), plastic("#060607", .12), .03)]; m = M("#000000", .12, Coat_Weight=.5); m.b.inputs["Emission Strength"].default_value = .8; t = m.n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(screen); m.l.new(m.co.outputs["UV"], t.inputs[0]); m.l.new(t.outputs[0], m.b.inputs["Emission Color"])
    me = bpy.data.meshes.new("scr"); me.from_pydata([(-4.2, -.41, -2.65), (4.2, -.41, -2.65), (4.2, -.41, 2.65), (-4.2, -.41, 2.65)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new()
    for li, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[li].uv = c
    P.append(_add(me, m.m, False)); e = bpy.data.objects.new("screen", None); bpy.context.collection.objects.link(e)
    for q in P: q.parent = e
    e.location = (-7.7, -3.6, 4.2); e.rotation_euler = (R(-8), 0, R(-8)); o += [box((-2.85, -3.4, 4.2), (1.0, .7, 5.4), g, .2), e]
    base = [box((0, 0, -.1), (5, 7, .9), g, .2), lathe(soft([(0, -9), (1.3, -9), (1.3, -3), (2.0, -2.4), (2.0, -.5), (0, -.5)], .15), plastic("#222326", .4))]; return prop("camera", o + base, loc, rot)


def chair(loc=(0, 0, 0), rot=(0, 0, 0)):
    """A plain wooden interview chair, 45 cm seat."""
    w = wood("#7A5230", "#A87C4F", .45, "z", 4); f = plain("#3B4A55", .9, .6, 8); o = [box((0, 0, 44), (42, 42, 3), w, 1), box((0, 0, 46.5), (40, 40, 4), f, 1.8, seg=6), box((0, 20, 78), (40, 3, 20), f, 1.4, seg=6)]
    o += [box((x, y, 21.5 if y < 0 else 44), (3.2, 3.2, 43 if y < 0 else 88), w, .7) for x in (-19, 19) for y in (-19, 20)] + [box((x, 0, 22), (2, 38, 2.4), w, .5) for x in (-19, 19)] + [box((0, -19, 26), (36, 2, 2.4), w, .5)]; return prop("chair", o, loc, rot)


def _stone(a, b): m = M(rough=.72); m.color(m.ramp(m.noise(.16, 10, rough=.68), [(.3, a), (.7, b)])); m.bump(m.noise(1.6, 10), .22, .05); m.roughness(m.ramp(m.noise(.4, 8), [(.3, .55), (.7, .85)])); return m.m
def _marble(): m = M(rough=.16, Coat_Weight=.3); m.color(m.ramp(m.noise(.07, 12, rough=.62, distort=1.6), [(.44, "#E9E7E3"), (.5, "#B4B3B2"), (.535, "#EDEBE7"), (.8, "#DAD7D2")])); return m.m
def _linen(c):
    m = M(c, .95); w1, w2 = [m.n.new("ShaderNodeTexWave") for _ in "ab"]
    for w, d in ((w1, "X"), (w2, "Y")): w.bands_direction = d; w.inputs["Scale"].default_value = 3.6; w.inputs["Distortion"].default_value = .7; w.inputs["Detail"].default_value = 3; m.l.new(m.co.outputs["Object"], w.inputs[0]); m.bump(w.outputs[1], .5, .03)
    return m.m


def table(surface="walnut", back="#39424A", light="window", strength=1, turn=0, warm=0):
    """Start a new picture: a surface, an out-of-focus wall and real light. light: window (side light), soft, or low (moody)."""
    bpy.ops.wm.read_factory_settings(use_empty=True); PROPS.clear(); sc = bpy.context.scene
    f = box((0, 20, -1), (260, 130, 2), SURF[surface]() if surface in SURF else _linen(surface[6:]) if surface.startswith("cloth ") else plain(surface, .7, .1, 8), .3); f.name = "surface"
    m = M(back, .9); m.color(m.ramp(m.noise(.02, 5), [(.3, back), (.75, back)])); w = box((0, 150, 60), (700, 2, 300), m.m, 0); w.name = "wall"
    wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; n, l = wd.node_tree.nodes, wd.node_tree.links; bg = next(x for x in n if x.type == "BACKGROUND")
    e = n.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(os.path.join(HERE, "light", "ferndale_studio_04_1k.hdr" if light != "low" else "monochrome_studio_02_1k.hdr")); mp = n.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value[2] = R(turn); tc = n.new("ShaderNodeTexCoord")
    l.new(tc.outputs["Generated"], mp.inputs[0]); l.new(mp.outputs[0], e.inputs[0]); hs = n.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = .25; l.new(e.outputs[0], hs.inputs["Color"]); l.new(hs.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = {"window": .24, "soft": .42, "low": .2}[light] * strength
    def area(loc, sx, sy, p, c, aim=(0, 0, 0)):
        a = bpy.data.lights.new("a", "AREA"); a.shape = "RECTANGLE"; a.size, a.size_y = sx, sy; a.energy = p * strength; a.color = c; o = bpy.data.objects.new("a", a); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    k = (1, .95 - .05 * warm, .88 - .14 * warm)
    if light == "window": area((-62, 22, 48), 46, 60, 52000, k); area((50, -40, 40), 60, 60, 3000, (.85, .92, 1))
    elif light == "soft": area((-30, 10, 80), 90, 90, 60000, k); area((60, -30, 40), 60, 60, 5000, (.9, .95, 1))
    else: area((-50, 40, 40), 22, 40, 42000, k); area((55, 30, 30), 14, 40, 9000, (.75, .85, 1))
    area((0, 90, 70), 120, 60, 26000, k, (0, 150, 40))


def camera(at=(0, -46, 26), look=(0, 0, 1.5), lens=85, fstop=5.6, focus=None):
    c = bpy.data.cameras.new("c"); c.lens = lens; c.clip_end = 2000; o = bpy.data.objects.new("c", c); bpy.context.collection.objects.link(o); o.location = at; o.rotation_euler = (Vector(look) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = o; c.dof.use_dof = True; c.dof.focus_distance = (Vector(focus or look) - Vector(at)).length; c.dof.aperture_fstop = fstop / 100     # 1 unit = 1 cm


# ---------------------------------------------------------------- gravity and the mistake check
def _world_mesh(objs, hull=False):
    dg = bpy.context.evaluated_depsgraph_get(); vs, fs = [], []
    for o in objs:
        me = o.evaluated_get(dg).to_mesh(); k = len(vs); vs += [o.matrix_world @ v.co for v in me.vertices]; fs += [tuple(k + i for i in p.vertices) for p in me.polygons]; o.evaluated_get(dg).to_mesh_clear()
    return vs, fs


def _hull(vs, n=420):
    """The outermost points only: the same resting shape, far faster to simulate."""
    import numpy as np
    a = np.array([tuple(v) for v in vs]); i = np.arange(n) + .5; ph = np.arccos(1 - 2 * i / n); th = math.pi * (1 + 5 ** .5) * i
    d = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1); d = np.concatenate([d, np.eye(3), -np.eye(3)]); keep = np.unique((a @ d.T).argmax(0)); return [Vector(p) for p in a[keep]]


def settle(*props, frames=140, friction=.8, spin=.55):
    """Let props fall and come to rest on the table and on everything already placed."""
    bpy.context.view_layer.update(); sc = bpy.context.scene; moving = {}; made = []
    for e in props:                                    # never start inside the table: physics would fling it away
        lo = min(v.z for v in _world_mesh(_parts(e))[0])
        if lo < .03: e.location.z += .03 - lo
    bpy.context.view_layer.update()
    def body(vs, fs, kind, shape):
        if shape == "CONVEX_HULL" and len(vs) > 8: vs, fs = _hull(vs), []
        me = bpy.data.meshes.new("rb"); me.from_pydata(vs, [], fs); o = bpy.data.objects.new("rb", me); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.rigidbody.object_add(type=kind)
        r = o.rigid_body; r.collision_shape = shape; r.friction = friction; r.restitution = .02; r.use_margin = True; r.collision_margin = .0 if shape == "MESH" else .001; r.linear_damping = .25; r.angular_damping = spin; o.select_set(False); made.append(o); return o
    if sc.rigidbody_world is None: bpy.ops.rigidbody.world_add()
    sc.rigidbody_world.substeps_per_frame = 20; sc.rigidbody_world.solver_iterations = 40; sc.gravity = (0, 0, -98); sc.rigidbody_world.point_cache.frame_end = frames
    body(*_world_mesh([bpy.data.objects["surface"]]), "PASSIVE", "BOX") if False else body([Vector(p) for p in ((-150, -150, -4), (150, -150, -4), (150, 150, -4), (-150, 150, -4), (-150, -150, 0), (150, -150, 0), (150, 150, 0), (-150, 150, 0))], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (0, 4, 7, 3)], "PASSIVE", "CONVEX_HULL")
    for n, e in PROPS.items():
        parts = [o for o in _parts(e) if o.data.name.split(".")[0] != "sugar"]
        if e in props:
            vs, _ = _world_mesh(parts); c = sum(vs, Vector()) / len(vs); big = sorted(parts, key=lambda o: -max(o.dimensions))[:10 if e.get("concave") else 0]
            if big:                                    # odd shapes (gavel, pen with clip): one hull per part, so nothing passes through the gaps
                core = [Vector((x, y, z)) * .02 + c for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
                me = bpy.data.meshes.new("rb"); me.from_pydata([v - c for v in core], [], []); o = bpy.data.objects.new("rb", me); bpy.context.collection.objects.link(o); o.location = c; bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.rigidbody.object_add(type="ACTIVE"); o.rigid_body.collision_shape = "COMPOUND"
                o.rigid_body.linear_damping, o.rigid_body.angular_damping, o.rigid_body.friction, o.rigid_body.restitution = .25, spin, friction, .02; o.select_set(False); made.append(o); bpy.context.view_layer.update()
                for p in big:
                    pv, pf = _world_mesh([p]); q = body([v - c for v in pv], pf, "ACTIVE", "CONVEX_HULL"); q.parent = o
            else:
                vs, fs = _world_mesh(parts); o = body([v - c for v in vs], fs, "ACTIVE", "CONVEX_HULL"); o.location = c
            bpy.context.view_layer.update(); o.rigid_body.mass = 1; moving[e] = (o, o.matrix_basis.copy())
        else:
            for p in ([None] if e.get("hollow") else parts): vs, fs = _world_mesh([p] if p else parts); body(vs, fs, "PASSIVE", "CONVEX_HULL" if p else "MESH")
    for f in range(1, frames + 1): sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); end = {e: (o.evaluated_get(dg).matrix_world.copy(), start) for e, (o, start) in moving.items()}
    for o in made: bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.rigidbody.world_remove(); sc.frame_set(1)
    for e, (m, start) in end.items(): e.matrix_world = m @ start.inverted() @ e.matrix_world
    bpy.context.view_layer.update()
    for e in props:                                    # the simulated shape is slightly simplified: take out the last millimetre
        lo = min(v.z for v in _world_mesh(_parts(e))[0])
        if -.2 < lo < 0: e.matrix_world = Matrix.Translation((0, 0, -lo)) @ e.matrix_world
    bpy.context.view_layer.update()


def problems(tol=.06, gap=.12):
    """What a sharp-eyed reader would catch: things passing through each other, floating, or sunk into the table."""
    bpy.context.view_layer.update(); out = []; W = {}
    for n, e in PROPS.items():
        vs, fs = _world_mesh([o for o in _parts(e) if o.data.name.split(".")[0] != "sugar"]); W[n] = (vs, fs, BVHTree.FromPolygons(vs, fs))
    dirs = [Vector(d) for d in ((0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0))]
    names = list(W)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if {a, b} & set(PROPS[a].get("inside", "").split("|")) or b.split(".")[0] in PROPS[a].get("holds", ""): pass
            if not W[a][2].overlap(W[b][2]): continue
            if all(BVHTree.FromPolygons([v + d * tol for v in W[a][0]], W[a][1]).overlap(W[b][2]) for d in dirs): out.append(f"{a} cuts into {b}")
        low = min(v.z for v in W[a][0])
        if low < -tol: out.append(f"{a} is sunk {-low:.2f} cm into the table")
        if low > gap:
            down = BVHTree.FromPolygons([v + Vector((0, 0, -gap)) for v in W[a][0]], W[a][1])
            if not any(down.overlap(W[b][2]) for b in names if b != a) and not PROPS[a].get("hangs"): out.append(f"{a} floats {low:.2f} cm up with nothing under it")
    return out


def in_frame(margin=.0):
    from bpy_extras.object_utils import world_to_camera_view as w2c
    sc = bpy.context.scene; out = []
    for n, e in PROPS.items():
        vs, _ = _world_mesh(_parts(e)); p = [w2c(sc, sc.camera, v) for v in vs[::max(1, len(vs) // 400)]]; x0, x1, y0, y1 = min(q.x for q in p), max(q.x for q in p), min(q.y for q in p), max(q.y for q in p)
        cut = [s for s, t in (("left", x0 < margin), ("right", x1 > 1 - margin), ("bottom", y0 < margin), ("top", y1 > 1 - margin)) if t]
        if cut: out.append(f"{n} is cropped at the {' and '.join(cut)}")
    return out


def render(path, w=1200, h=750, samples=110, allow_crop=(), square_skip=None):
    """Checks the scene, then renders. Raises instead of making a picture with a mistake in it."""
    slip = path.replace(".jpg", ".check.json")
    for old in (path, path.replace(".jpg", "-sq.jpg"), slip):          # a refused scene must never leave yesterday's picture behind to be published
        if os.path.exists(old): os.remove(old)
    bad = problems()
    if bad: raise SystemExit("NOT RENDERED, fix these first:\n  - " + "\n  - ".join(bad))
    for x in in_frame():
        if x.split(".")[0] not in allow_crop: print("  look at the framing:", x)
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; c = sc.cycles; s = float(os.environ.get("TB_SCALE", 1)); sc.unit_settings.scale_length = .01
    c.device = "CPU"; c.samples = int(os.environ.get("TB_SAMPLES", samples)); c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 12; c.transmission_bounces = 12; c.sample_clamp_indirect = 8; c.caustics_reflective = c.caustics_refractive = False
    sc.view_settings.exposure = EXPOSURE[0]; sc.render.resolution_x, sc.render.resolution_y = int(w * s), int(h * s); sc.view_settings.view_transform = "AgX"
    try: sc.view_settings.look = "AgX - High Contrast"
    except TypeError: pass
    _shoot(path, sc)
    from bpy_extras.object_utils import world_to_camera_view as w2c            # the app also shows covers as small squares: frame that one separately so nothing gets cut off
    xs = [min(1, max(0, w2c(sc, sc.camera, v).x)) for n, e in PROPS.items() if n.split(".")[0] not in (allow_crop if square_skip is None else square_skip) for vs in [_world_mesh(_parts(e))[0]] for v in vs[::max(1, len(vs) // 500)]]; x0, x1 = min(xs), max(xs); wide = min(1, max(h / w, (x1 - x0) * 1.08)); cam = sc.camera.data
    cam.shift_x = (x0 + x1) / 2 - .5; cam.shift_x /= wide; cam.lens /= wide; sc.render.resolution_x = sc.render.resolution_y = int(480 * max(s, .5)); _shoot(path.replace(".jpg", "-sq.jpg"), sc)
    prints = {k: hashlib.sha256(open(p, "rb").read()).hexdigest()[:16] for k, p in (("file", path), ("square", path.replace(".jpg", "-sq.jpg")))}
    json.dump({**prints, "scene": "passed", "props": sorted(n.split(".")[0] for n in PROPS), "samples": c.samples, "scale": s}, open(slip, "w"))      # publish.py wants this slip


def _shoot(path, sc):
    raw = path + ".png"; sc.render.image_settings.file_format = "PNG"; sc.render.filepath = os.path.abspath(raw); bpy.ops.render.render(write_still=True)
    im = Image.open(raw).convert("RGB"); W, H = im.size                                     # finish like a photo: a touch of lens falloff and grain
    v = Image.new("L", (W, H), 0); ImageDraw.Draw(v).ellipse((-W * .18, -H * .25, W * 1.18, H * 1.25), fill=255); v = v.filter(ImageFilter.GaussianBlur(W * .12)); im = Image.composite(im, im.point(lambda x: int(x * .8)), v)
    g = Image.effect_noise((W, H), 9).convert("L"); im = Image.blend(im, Image.merge("RGB", [g] * 3), .018); im.save(path, quality=92); os.remove(raw)
