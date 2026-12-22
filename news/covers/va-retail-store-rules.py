"""Virginia adult-use sales date: a paper shopping bag printed with the date, beside a jar of flower."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *; from photo import _add, _bake
from mathutils import noise as nz3
KRAFT = "#B48C5E"
def fibres(p, W, H, seed=4):
    """Real kraft: thousands of short darker and lighter fibres and faint machine lines."""
    random.seed(seed); base = (180, 140, 94)
    for x in range(0, W, 7): k = random.randint(-4, 4); p.line((x, 0, x, H), fill=tuple(c + k for c in base), width=4)
    for i in range(26000):
        x, y, a, q = random.random() * W, random.random() * H, random.gauss(1.57, .7), random.uniform(5, 26); k = random.choice((-26, -17, -10, 9, 15)); p.line((x, y, x + q * math.cos(a), y + q * math.sin(a)), fill=tuple(c + k for c in base), width=random.choice((1, 2, 2)))
def dent(x, z, s):
    """Handling: soft buckles, plus the sharp fold lines left from being shipped flat."""
    fold = lambda t, at, w: max(0, 1 - abs(t - at) / w)
    a = nz3.noise(Vector((x * .16, z * .13, s * 7.3))) * .3 + abs(nz3.noise(Vector((x * .3 + z * .22, z * .24 - x * .12, s * 3.1 + 5)))) * .32
    return a - .13 * fold(z, 4.6, .35) + .1 * fold(z, 12.2, .28)
def bag(img, loc, rot, w=17, h=19, d=8.5):
    """A standing kraft shopping bag: printed front, side gussets folded inward, twisted paper handles."""
    m = M(rough=.86); m.image(img); m.bump(m.noise(16, 8, (1, 1, .5)), .3, .012); k = M(rough=.88); k.image(printed("plain", w, h, fibres, KRAFT)); k.bump(k.noise(16, 8, (1, 1, .5)), .3, .012)
    o = []; nz = 130
    def front(u, v, s):
        y = d / 2 * (1 - .1 * v) + .22 * math.sin(math.pi * v) * (1 - u * u) + dent(u * w / 2, v * h, s) * (1 - u ** 8) * min(1, v * 9)
        return (u * w / 2, s * y, v * h)
    def side(t, v, s): return (s * (w / 2 - (1 - abs(t)) * (.1 + 2.1 * v ** 1.3)), t * d / 2 * (1 - .1 * v), v * h)
    def grid(f, nx, mat, flip):
        vs = [f(i / nx * 2 - 1, j / nz) for j in range(nz + 1) for i in range(nx + 1)]; fs = []
        for j in range(nz):
            for i in range(nx): q = j * (nx + 1) + i; a = (q, q + 1, q + nx + 2, q + nx + 1); fs.append(a[::-1] if flip else a)
        me = bpy.data.meshes.new("bag"); me.from_pydata(vs, [], fs); uv = me.uv_layers.new()
        for p in me.polygons:
            for li in p.loop_indices: q = me.loops[li].vertex_index; uv.data[li].uv = ((q % (nx + 1)) / nx, (q // (nx + 1)) / nz)
        ob = _add(me, mat); so = ob.modifiers.new("s", "SOLIDIFY"); so.thickness = .04; so.offset = -1; bpy.context.view_layer.update(); return _bake(ob)
    o += [grid(lambda u, v: front(u, v, -1), 110, m.m, False), grid(lambda u, v: front(u, v, 1), 110, k.m, True), grid(lambda t, v: side(t, v, 1), 24, k.m, False), grid(lambda t, v: side(t, v, -1), 24, k.m, True)]
    o.append(box((0, 0, .06), (w - .5, d - .5, .08), k.m, .01, seg=1)); cord = M("#A87F50", .9); cord.bump(cord.noise(7, 4, (1, 1, .35)), .9, .08)
    for s in (-1, 1):
        y = s * (d / 2 * .9 - .3); top = h
        o.append(box((0, y + s * .06, top - 2.0), (8.6, .07, 2.8), k.m, .02, seg=1))
        path = []                                     # an arch, then two strands twisted round it
        for n in range(241):
            t = n / 240
            if t < .25: q = (-3.4, y, top - 2.6 + t / .25 * 4.4)
            elif t > .75: q = (3.4, y, top - 2.6 + (1 - t) / .25 * 4.4)
            else: a = math.pi * (1 - (t - .25) * 2); q = (3.4 * math.cos(a), y + s * .25 * math.sin(a), top + 1.8 + 3.3 * math.sin(a))
            path.append(Vector(q))
        for ph in (0, math.pi):
            pts = []
            for n, q in enumerate(path):
                d1 = (path[min(240, n + 1)] - path[max(0, n - 1)]).normalized(); e1 = Vector((0, 1, 0)); e2 = d1.cross(e1).normalized(); a = ph + n * .3; pts.append(tuple(q + (e1 * math.cos(a) + e2 * math.sin(a)) * .1))
            o.append(tube(pts, .125, cord.m))
    return prop("bag", o, loc, rot)
def make(out):
    table("cloth #CFC6B4", "#6E8791", "soft", 1.0)
    def f(p, W, H):
        fibres(p, W, H); G = "#1F4A38"; center(p, W / 2, H * .27, "VIRGINIA", font("b", W * .165), G); p.rectangle((W * .1, H * .355, W * .9, H * .362), fill=G)
        center(p, W / 2, H * .44, "Cannabis store", font("s", W * .092), "#1E2226"); center(p, W / 2, H * .52, "sales start", font("s", W * .092), "#1E2226")
        center(p, W / 2, H * .655, "JULY 1", font("b", W * .2), G); center(p, W / 2, H * .8, "2027", font("b", W * .15), G)
    bag(printed("bag", 17, 19, f, KRAFT), (-4.6, 1.5, 0), (0, 0, 7))
    def l(p, W, H): p.rectangle((0, 0, W, H * .2), fill="#1F4A38"); center(p, W / 2, H * .5, "CANNABIS", font("b", H * .2), "#1E2226"); center(p, W / 2, H * .76, "FLOWER", font("s", H * .16), "#1F4A38")
    j = jar((10.3, -1.2, 0), None, h=9.3, seed=8); lab = wrap(printed("jar", 10.4, 5.4, l), 3.5, 3.25, 5.4, 170, -5); lab.parent = j
    camera((0, -78, 27), (1.2, 0, 11.6), 57, 20, (-2, -3, 9)); render(out)
if __name__ == "__main__": make(os.path.join(sys.argv[1], "va-retail-store-rules.jpg"))
