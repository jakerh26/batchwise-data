"""Ancient cannabis seeds: an old clay bowl of seeds on sandy ground."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *; from photo import _add, _bake
RED, INK, GREY, NAVY, GREEN = "#B3261E", "#1E2226", "#5A6066", "#24425C", "#2C6E49"
def sign(top, a, b, color, w, h, loc, rot=0, big=.15):
    def d(p, W, H): p.rectangle((0, 0, W, H * .32), fill=color); center(p, W / 2, H * .165, top, font("b", H * .14), "#FFFFFF"); center(p, W / 2, H * .52, a, font("s", H * .11), INK); center(p, W / 2, H * .76, b, font("b", H * big), INK)
    return tent_card(printed("sign", w, h, d), w, h, loc, (0, 0, rot))
def seeds(n, heaped=False):
    """Hemp seeds: 4 mm eggs, grey-brown with a darker net pattern."""
    import random as rn; rn.seed(5 + n); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=.2); base = [v.co.copy() for v in bm.verts]; tri = [tuple(v.index for v in f.verts) for f in bm.faces]; vs, fs = [], []; put = []
    for _ in range(n * 6):
        if len(put) >= n: break
        if heaped: a, r = rn.uniform(0, 6.283), 4.25 * math.sqrt(rn.random()); x, y = r * math.cos(a), r * math.sin(a); z = 2.55 + .968 * max(0, 1 - (r / 4.4) ** 2) ** .5 + rn.uniform(.02, .16)
        else:
            x, y = rn.gauss(6.0, 2.6), rn.gauss(-4.6, 1.9); z = .15
            if math.hypot(x + 1.6, y - 1) < 4.2 or any(math.hypot(x - p, y - q) < .36 for p, q in put): continue
        put.append((x, y)); q = Matrix.Rotation(rn.uniform(0, 6.283), 3, "Z") @ Matrix.Rotation(rn.uniform(-.5, .5) if heaped else 0, 3, "X"); s = rn.uniform(.85, 1.12); k = len(vs)
        vs += [Vector((x, y, z)) + q @ Vector((v.x * s, v.y * 1.32 * s * (1 - .25 * v.y), v.z * .86 * s)) for v in base]; fs += [tuple(k + i for i in f) for f in tri]
    me = bpy.data.meshes.new("seeds"); me.from_pydata(vs, [], fs); m = M(rough=.5, Coat_Weight=.15); m.color(m.ramp(m.noise(7, 6, rough=.7), [(.32, "#4B3D2A"), (.5, "#85765A"), (.68, "#A8997B")])); return _add(me, m.m)
def make(out):
    table("#A98E68", "#7A6A55", "window", 1.2)
    e = bpy.data.objects["surface"]; m = M(rough=.95); m.color(m.ramp(m.noise(.9, 10, rough=.75), [(.3, "#8F744F"), (.55, "#B0946B"), (.75, "#C4AA80")])); m.bump(m.noise(9, 10), .9, .07); m.bump(m.noise(.35, 5), .5, .35); e.data.materials[0] = m.m
    c = M(rough=.88); c.color(c.ramp(c.noise(.5, 9, rough=.7), [(.3, "#4A2E20"), (.5, "#7C4C32"), (.68, "#9A6642"), (.8, "#5A4236")])); c.bump(c.noise(1.2, 8), .5, .12); c.bump(c.noise(14, 6), .4, .03)
    b = lathe(soft([(0, 0), (2.6, 0), (3.2, .3), (5.2, 2.2), (5.9, 4.2), (5.7, 4.7), (5.3, 4.6), (4.7, 2.5), (2.8, .9), (0, .75)], .22), c.m, steps=160); t = bpy.data.textures.new("t", "CLOUDS"); t.noise_scale = 2.2; q = b.modifiers.new("d", "DISPLACE"); q.texture = t; q.strength = .28; q.mid_level = .5; bpy.context.view_layer.update(); b = _bake(b)
    lo = min(v.co.z for v in b.data.vertices)
    for v in b.data.vertices: v.co.z -= lo
    heap = ball((0, 0, 0), 4.4, plain("#4E3C28", .9), (1, 1, .22), 5); heap.location = (0, 0, 2.55); bowl = prop("bowl", [b, heap, seeds(620, heaped=True)], (-1.6, 1.0, 0)); prop("loose seeds", [seeds(46)], (0, 0, 0))
    camera((0, -40, 30), (.4, -.4, 1.8), 72, 9, (0, -2, 2)); render(out)
if __name__ == "__main__": make(os.path.join(sys.argv[1], "siberia-tomb-cannabis-seeds.jpg"))
