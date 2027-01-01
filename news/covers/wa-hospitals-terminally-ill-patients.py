"""Washington hospitals must allow medical cannabis for terminally ill patients: a locked steel box for it and a hospital wristband."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *; from photo import _add, _bake
INK, TEAL = "#1E2226", "#1F5F73"
def lockbox(img, loc, rot):
    """A closed enamelled steel lock box: body, overlapping lid, keyed lock on the front, folding handle on top. 26 x 18 x 12 cm."""
    en = M("#DADDDD", .34, Coat_Weight=.25, Coat_Roughness=.2); en.bump(en.noise(90, 3), .04, .004); en = en.m; st = M("#C4C7CA", .3, Metallic=1).m; dk = plain("#15171A", .7)
    o = [box((0, 0, 4.9), (26, 18, 9.4), en, .35), box((0, 0, 10.5), (26.5, 18.5, 2.6), en, .4), box((0, 0, 9.3), (25.7, 17.7, .5), dk, .05)]
    o += [box((x, y, .12), (1.6, 1.6, .3), dk, .08) for x in (-11, 11) for y in (-7, 7)]
    o += [lathe(soft([(0, 0), (1.25, 0), (1.25, .35), (1.0, .55), (0, .55)], .1), st, (0, -9.15, 10.45), (90, 0, 0)), box((0, -9.72, 10.45), (.16, .06, .95), dk, .02)]
    o += [lathe(soft([(0, 0), (.75, 0), (.75, .5), (.5, .8), (0, .8)], .1), st, (x, 0, 11.75)) for x in (-5, 5)] + [tube([(-5, 0, 12.3), (-5, -.2, 12.8), (-4.6, -1.6, 13.2), (-3.4, -2.2, 13.2), (0, -2.3, 13.2), (3.4, -2.2, 13.2), (4.6, -1.6, 13.2), (5, -.2, 12.8), (5, 0, 12.3)], .36, st)]
    f = sheet(19, 6.6, img, 0, .012, wave=0, nx=2, ny=2); f.matrix_world = Matrix.Translation((0, -9.0, 4.7)) @ Matrix.Rotation(R(90), 4, "X"); f.data.polygons.foreach_set("use_smooth", [False] * len(f.data.polygons)); o.append(f)
    return prop("lock box", o, loc, rot)
def wristband(img, loc, rot, L=23, h=3.0):
    """An open hospital ID band lying down: soft vinyl strip, rounded ends, snap stud at one end, punched size holes at the other, ends curling up."""
    nx, ny = 200, 10; vs, fs = [], []; r = h / 2
    for i in range(nx + 1):
        x = -L / 2 + L * i / nx; d = L / 2 - abs(x); hw = r if d >= r else max(.02, (r * r - (r - d) ** 2) ** .5); u = abs(x) / (L / 2); z = .03 + 2.0 * max(0, (u - .5) / .5) ** 2.2 * (1 if x > 0 else .7)
        for j in range(ny + 1): v = j / ny * 2 - 1; vs.append((x, v * hw + .5 * (x / L * 2) ** 2, z))
    for i in range(nx):
        for j in range(ny): k = i * (ny + 1) + j; fs.append((k, k + ny + 1, k + ny + 2, k + 1))
    me = bpy.data.meshes.new("wb"); me.from_pydata(vs, [], fs); uv = me.uv_layers.new()
    for p in me.polygons:
        for li in p.loop_indices: x, y, _ = me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv = (x / L + .5, (y - .5 * (x / L * 2) ** 2) / h + .5)
    m = M(rough=.33, Coat_Weight=.3, Coat_Roughness=.2); m.image(img); m.bump(m.noise(.9, 3), .25, .05); o = _add(me, m.m); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .05; s.offset = 1; bpy.context.view_layer.update(); o = _bake(o)
    for k in range(5):
        x = L * (.76 + k * .042 - .5); q = abs(x) / (L / 2); c = lathe([(0, -1), (.17, -1), (.17, 1), (0, 1)], None, (x, .5 * q * q, .05 + 2.0 * max(0, (q - .5) / .5) ** 2.2), (0, -12 * q, 0), 24)
        b = o.modifiers.new("h", "BOOLEAN"); b.operation = "DIFFERENCE"; b.solver = "EXACT"; b.object = c; bpy.context.view_layer.update(); o = _bake(o); bpy.data.objects.remove(c, do_unlink=True)
    wp = plastic("#F4F4F0", .3); u = (L / 2 - 1.2) / (L / 2); z = .03 + 1.4 * ((u - .5) / .5) ** 2.2; stud = lathe(soft([(0, -.03), (.62, -.03), (.62, .18), (.35, .2), (.3, .42), (0, .44)], .06), wp, (-L / 2 + 1.2, .5 * u * u, z + .05), (0, 14, 0))
    e = prop("wristband", [o, stud], loc, rot); e["hollow"] = 1; return e
def make(out):
    table("linen", "#8FA3A8", "window", 1.05)
    def l(p, W, H):
        p.rectangle((0, 0, W, H * .3), fill=TEAL); center(p, W / 2, H * .155, "HOSPITAL PATIENT’S OWN SUPPLY", font("b", H * .135), "#FFFFFF")
        center(p, W / 2, H * .64, "MEDICAL CANNABIS", font("b", H * .27), INK)
    lockbox(printed("lb", 19, 6.6, l), (-1, 5, 0), (0, 0, -7))
    def w(p, W, H):
        random.seed(5); x = W * .14
        while x < W * .27: b = random.choice((4, 6, 10)); p.rectangle((x, H * .2, x + b, H * .8), fill=INK); x += b + random.choice((5, 7, 11))
        p.text((W * .31, H * .34), "HOSPITAL PATIENT", font=font("b", H * .31), fill=INK, anchor="lm"); p.text((W * .31, H * .69), "WASHINGTON STATE", font=font("b", H * .26), fill=TEAL, anchor="lm")
    wristband(printed("wb", 23, 3.0, w, "#FBFBF8"), (3.5, -11.6, 0), (0, 0, 5))
    camera((3, -66, 36), (.6, -2, 4.6), 60, 13, (0, -7, 4)); render(out)
if __name__ == "__main__": make(os.path.join(sys.argv[1], "wa-hospitals-terminally-ill-patients.jpg"))
