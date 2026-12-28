"""Arkansas visiting patients: a visiting patient card and a closed bottle of medical cannabis, beside a sign turning visitors away."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *; from photo import _add
INK, NAVY, RED, TEAL = "#1E2226", "#24425C", "#B3261E", "#1F6B62"
def id_card(img, loc, rot, w=12.0, h=7.6, t=.16, r=.55):
    """A plastic card with rounded corners, printed on top."""
    n = 10; ring = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        ring += [(cx + r * math.cos(R(a0 + 90 * i / n)), cy + r * math.sin(R(a0 + 90 * i / n))) for i in range(n + 1)]
    k = len(ring); s = lambda p, d: (p[0] * (1 - 2 * d / w), p[1] * (1 - 2 * d / h))
    vs = [(*s(p, .04), 0) for p in ring] + [(*p, .04) for p in ring] + [(*p, t - .04) for p in ring] + [(*s(p, .04), t) for p in ring]
    fs = [tuple(range(k))[::-1], tuple(range(3 * k, 4 * k))] + [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(3) for i in range(k)]
    me = bpy.data.meshes.new("idc"); me.from_pydata(vs, [], fs); uv = me.uv_layers.new()
    for p in me.polygons:
        for li in p.loop_indices: x, y, _ = me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv = (x / w + .5, y / h + .5)
    m = M(rough=.34, Coat_Weight=.25, Coat_Roughness=.2); m.image(img); return prop("id card", [_add(me, m.m, angle=30)], loc, rot)
def make(out):
    table("cloth #7C8B93", "#8C7B6A", "window", 1.5)
    def s(p, W, H):
        p.rectangle((0, 0, W, H * .26), fill=NAVY); center(p, W / 2, H * .135, "ARKANSAS DISPENSARY", font("b", H * .1), "#FFFFFF")
        center(p, W / 2, H * .45, "No sales to", font("s", H * .125), INK); center(p, W / 2, H * .66, "OUT-OF-STATE", font("b", H * .165), RED); center(p, W / 2, H * .86, "PATIENTS", font("b", H * .165), RED)
    tent_card(printed("sign", 19, 12.4, s), 19, 12.4, (-5.0, 4.2, 0), (0, 0, -13))
    def c(p, W, H):
        p.rectangle((0, 0, W, H * .27), fill=TEAL); center(p, W / 2, H * .14, "MEDICAL MARIJUANA", font("b", H * .115), "#FFFFFF")
        center(p, W / 2, H * .5, "VISITING PATIENT", font("b", H * .15), INK); center(p, W / 2, H * .76, "CARD", font("b", H * .15), INK)
    id_card(printed("idc", 12, 7.6, c, "#F4F3EE"), (3.2, -6.2, .02), (0, 0, -9))
    def j(p, W, H):
        p.rectangle((0, 0, W, H * .22), fill=TEAL); center(p, W / 2, H * .48, "MEDICAL", font("b", H * .15), INK); center(p, W / 2, H * .74, "CANNABIS", font("b", H * .15), INK)
    supplement_bottle(printed("jl", 9.4, 5.4, j), (12.2, 1.2, 0), (0, 0, -13), 10.4, 2.9)
    camera((0, -50, 33), (1.6, -.4, 4.0), 58, 11, (2, -4, 3)); render(out)
if __name__ == "__main__": make(os.path.join(sys.argv[1], "arkansas-visiting-patients-dea.jpg"))
