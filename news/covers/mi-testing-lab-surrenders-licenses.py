"""Michigan testing lab loses its licenses: a rack of cannabis samples beside a sign with the day the license ends."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *; from photo import _bake
RED, INK = "#B3261E", "#1E2226"
def rack(loc, rot, n=4, gap=3.0):
    """A white lab rack: base with sockets, top plate with real holes, two ends; corked-style capped tubes a third full of ground flower."""
    W = n * gap + 1.4; pl = plastic("#E9ECEE", .38); r = .95; o = [box((0, 0, .4), (W, 4.4, .8), pl, .12)]
    top = box((0, 0, 6.2), (W, 4.4, .5), pl, .06); xs = [(i - (n - 1) / 2) * gap for i in range(n)]
    for x in xs:
        bpy.ops.mesh.primitive_cylinder_add(radius=r + .14, depth=3, location=(x, 0, 6.2), vertices=64); c = bpy.context.object
        b = top.modifiers.new("h", "BOOLEAN"); b.operation = "DIFFERENCE"; b.object = c; b.solver = "EXACT"; bpy.context.view_layer.update(); top = _bake(top); bpy.data.objects.remove(c)
    o.append(top); o += [box((s * (W / 2 + .2), 0, 3.4), (.5, 4.4, 6.6), pl, .1) for s in (-1, 1)]
    g = clear("#F8FDFC"); rnd = random.Random(5); H = 11.5; cap = plastic("#24425C", .4)
    herb = [M(c, .9).m for c in ("#5E6A38", "#7A8450", "#949A66", "#48522C", "#9A6A34", "#A09C70")]
    for x in xs:
        prof = [(r * math.sin(a), r - r * math.cos(a)) for a in [math.pi / 2 * k / 12 for k in range(13)]] + [(r, H), (r - .05, H)] + [((r - .05) * math.sin(a), r - (r - .05) * math.cos(a)) for a in [math.pi / 2 * k / 12 for k in range(12, -1, -1)]]
        o += [lathe(prof, g, (x, 0, .805)), lathe(soft([(0, H + .75), (r + .16, H + .75), (r + .16, H - .75), (r + .02, H - .75), (r + .02, H + .05), (0, H + .05)], .08), cap, (x, 0, .805))]
        top_z = (8.3, 6.9, 7.8, 7.3)[xs.index(x) % 4]
        core = [((r - .4) * math.sin(a), r - (r - .4) * math.cos(a)) for a in [math.pi / 2 * k / 10 for k in range(11)]] + [(r - .4, top_z - .15), (0, top_z)]
        o.append(lathe(core, plain("#3C4524", .95, .9, 9), (x, 0, .805), steps=48)); bits = []
        for k in range(4200):
            s = rnd.uniform(.05, .17); z = rnd.uniform(.3, top_z + .08); m = r - .06 - s * .3; lim = m if z > r else max(.03, math.sqrt(max(0, m ** 2 - (r - z) ** 2)))
            q = lim if z < top_z - .15 else lim * math.sqrt(rnd.random()); q *= rnd.uniform(.86, 1); a = rnd.uniform(0, 6.283)
            b = ball((x + q * math.cos(a), q * math.sin(a), .805 + z), s, herb[rnd.choice((0, 0, 1, 1, 2, 3, 4, 5))], (1, rnd.uniform(.25, .85), rnd.uniform(.14, .5)), 1); 
            for v in b.data.vertices: v.co *= rnd.uniform(.45, 1.3)      # torn, leafy bits, not pebbles
            b.data.shade_flat(); b.rotation_euler = (rnd.uniform(0, 3), rnd.uniform(0, 3), 0); bits.append(b)
        bpy.ops.object.select_all(action="DESELECT")
        for b in bits: b.select_set(True)
        bpy.context.view_layer.objects.active = bits[0]; bpy.ops.object.join(); j = bits[0]; bpy.context.view_layer.update(); mw = j.matrix_world.copy(); iv = mw.inverted(); lim = r - .062
        for v in j.data.vertices:            # flower presses flat against the inside of the glass
            c = mw @ v.co; dx, dy, dz = c.x - x, c.y, min(0, c.z - .805 - r); q = math.sqrt(dx * dx + dy * dy + dz * dz)
            if q > lim: k = lim / q; v.co = iv @ Vector((x + dx * k, dy * k, c.z - dz + dz * k))
        o.append(j)
        for k in range(48): a = 2 * math.pi * k / 48; o.append(box((x + (r + .16) * math.cos(a), (r + .16) * math.sin(a), .805 + H - .02), (.05, .07, 1.2), cap, .02, (0, 0, math.degrees(a)), 1))
    return prop("sample rack", o, loc, rot)
def make(out):
    table("#D3D8D6", "#7C6F86", "window", 1.05)
    rack((-7.0, 1.4, 0), (0, 0, 9))
    def d(p, W, H):
        p.rectangle((0, 0, W, H * .3), fill=RED); center(p, W / 2, H * .155, "CANNABIS TESTING LAB", font("b", H * .104), "#FFFFFF")
        center(p, W / 2, H * .47, "Michigan license ends", font("s", H * .1), INK); center(p, W / 2, H * .73, "January 15", font("b", H * .19), INK)
    tent_card(printed("sign", 15, 10.6, d), 15, 10.6, (8.8, -.2, 0), (0, 0, -8))
    camera((0, -62, 25), (.8, 0, 5.7), 70, 12, (0, -1, 5)); render(out)
if __name__ == "__main__": make(os.path.join(sys.argv[1], "mi-testing-lab-surrenders-licenses.jpg"))
