"""Caramel sauce with allergens missing from the label: an open jar, a spoon, and what was left out."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *; from photo import _add, _bake
RED, INK, GREY, NAVY, GREEN = "#B3261E", "#1E2226", "#5A6066", "#24425C", "#2C6E49"
def sign(top, a, b, color, w, h, loc, rot=0, big=.15):
    def d(p, W, H): p.rectangle((0, 0, W, H * .32), fill=color); center(p, W / 2, H * .165, top, font("b", H * .14), "#FFFFFF"); center(p, W / 2, H * .52, a, font("s", H * .11), INK); center(p, W / 2, H * .76, b, font("b", H * big), INK)
    return tent_card(printed("sign", w, h, d), w, h, loc, (0, 0, rot))
def caramel(x, y):
    h, r = 7.2, 3.5; g = clear("#FBFFFC"); c = M("#B8641A", .12, Subsurface_Weight=.5, Subsurface_Radius=(1, .45, .12), Subsurface_Scale=.5, Coat_Weight=.6, Coat_Roughness=.05).m
    o = [lathe(soft([(0, .02), (r - .3, .02), (r, .35), (r, h - 1.3), (r - .3, h - .9), (r - .3, h), (r - .55, h), (r - .55, h - 1.0), (r - .24, h - 1.5), (r - .24, .6), (0, .45)], .16), g)]
    top = lathe([(0, .46)] + [(r - .26, .62), (r - .26, h - 1.75)] + [((r - .26) * (1 - i / 14), h - 1.72 + .1 * math.sin(i * .8) + .22 * (i / 14) ** 2) for i in range(1, 15)], c); o.append(top)
    o += [lathe(soft([(r - .31, h - .25 - i * .3), (r - .2, h - .33 - i * .3), (r - .31, h - .41 - i * .3)], .02), g) for i in range(2)]
    def d(p, W, H): p.rectangle((0, 0, W, H * .14), fill="#8A4B16"); center(p, W / 2, H * .36, "CARAMEL", font("b", H * .2), "#8A4B16"); center(p, W / 2, H * .59, "SAUCE", font("b", H * .2), "#8A4B16"); center(p, W / 2, H * .83, "cannabis infused", font("s", H * .1), INK)
    o.append(wrap(printed("car", 10.6, 4.4, d, "#FBF3E4"), r, 3.1, 4.4, 174)); return prop("caramel jar", o, (x, y, 0))
def spoon(loc, turn):
    """A steel dessert spoon lying on its back: bowl, narrow neck, widening handle."""
    n, m = 90, 16; vs, fs = [], []; L = 15.5
    for i in range(n + 1):
        t = i / n; y = t * L; b = max(0, 1 - ((y - 2.6) / 2.6) ** 2) ** .5 if y < 5.2 else 0; hw = max(1.65 * b, .28 + .42 * max(0, (y - 5) / 10.5) ** 1.5 if y > 4.4 else 0, .02)
        if y > L - .7: hw *= max(.05, 1 - ((y - L + .7) / .7) ** 2) ** .5
        z0 = .1 + .95 * max(0, min(1, (y - 2.8) / 3.4)) ** 2 * (3 - 2 * max(0, min(1, (y - 2.8) / 3.4))) - .75 * max(0, (y - 6.5) / 9) ** 1.2
        for j in range(m + 1): u = j / m * 2 - 1; dip = .75 * b * b * (1 - u * u); vs.append((u * hw, y, z0 + .75 * b * b * .98 * 1 - dip + (0 if b else .05 * (1 - u * u))))
    for i in range(n):
        for j in range(m): k = i * (m + 1) + j; fs.append((k, k + 1, k + m + 2, k + m + 1))
    lo = min(v[2] for v in vs); vs = [(a, b, c - lo + .1) for a, b, c in vs]
    me = bpy.data.meshes.new("sp"); me.from_pydata(vs, [], fs); o = _add(me, metal("#D3D5D7", .14), angle=60); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .1; s.offset = -1; q = o.modifiers.new("b", "SUBSURF"); q.levels = 1; bpy.context.view_layer.update()
    o = _bake(o); o.location = (0, 0, 0); return prop("spoon", [o], loc, (0, 0, -90 + turn))
def make(out):
    table("#E4D9C6", "#A58E74", "window", 1.0)
    caramel(-4.2, .8); spoon((-1.6, -6.0, .02), 8)
    sign("NOT ON THE LABEL", "This jar didn’t list its", "ALLERGENS", RED, 12.5, 8.4, (6.2, 2.0, 0), -8, .19)
    camera((0, -48, 27), (.6, -.6, 3.2), 68, 10, (0, -2, 3)); render(out)
if __name__ == "__main__": make(os.path.join(sys.argv[1], "ca-moca-caramel-allergens.jpg"))
