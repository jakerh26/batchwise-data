"""Oklahoma recalled several batches of pre-rolls in ten days: an open pack of pre-rolls next to a recall notice."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *; from photo import _add, _bake
RED, INK, GREY = "#B3261E", "#1E2226", "#6B7075"


def tray_body(w, h, z, t, m):
    """An open cardboard tray made in one piece, so the corners close properly."""
    def ring(a, b, c): return [(-a, -b, c), (a, -b, c), (a, b, c), (-a, b, c)]
    W, H = w / 2, h / 2; vs = ring(W, H, 0) + ring(W, H, z) + ring(W - t, H - t, z) + ring(W - t, H - t, t)
    fs = [(3, 2, 1, 0), (12, 13, 14, 15)] + [(r + i, r + (i + 1) % 4, r + 4 + (i + 1) % 4, r + 4 + i) for r in (0, 4, 8) for i in range(4)]
    me = bpy.data.meshes.new("tray"); me.from_pydata(vs, [], fs); o = _add(me, m); b = o.modifiers.new("b", "BEVEL"); b.width = .05; b.segments = 3; bpy.context.view_layer.update(); return _bake(o)


def cover(out):
    table("walnut", "#4A4038", "window", 1.15)
    def d(p, W, H):
        p.rectangle((0, 0, W, H * .3), fill=RED); center(p, W / 2, H * .155, "RECALLED", font("b", H * .17), "#FFFFFF")
        center(p, W / 2, H * .51, "PRE-ROLLS", font("b", H * .15), INK); center(p, W / 2, H * .75, "Check your batch number", font("s", H * .085), INK)
    tent_card(printed("sign", 15, 9.6, d), 15, 9.6, (-.6, 6.2, 0), (0, 0, 3))
    # a shallow kraft tray, the way multi-packs are sold, holding a row of pre-rolls
    k = kraft(); w, h, t, z, at, turn = 15.8, 12.6, .22, 1.25, (.3, -5.0), -3
    tray = prop("tray", [tray_body(w, h, z, t, k)], (*at, 0), (0, 0, turn))
    tray["hollow"] = 1; c, s = math.cos(R(turn)), math.sin(R(turn)); js = []
    for i in range(8):
        x, y = -6.4 + i * 1.82, -5.75 + (.1, .35, .05, .25, .4, .1, .3, .15)[i]
        js.append(joint((at[0] + x * c - y * s, at[1] + x * s + y * c, .95), (0, 0, turn + (1, -1, .5, 1.5, -1, .5, -1.5, 1)[i]), (10.5, 10.3, 10.6, 10.4, 10.2, 10.6, 10.35, 10.5)[i], seed=i * 3 + 21))
    settle(*js, spin=.995); camera((0, -63, 50), (-.3, -.2, 2.2), 74, 10, (0, -3, 1)); render(out)


if __name__ == "__main__": cover(os.path.join(sys.argv[1], "ok-preroll-recalls-december.jpg"))
