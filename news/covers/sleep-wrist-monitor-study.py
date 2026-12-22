"""Cannabis and sleep: a wrist sleep monitor showing a broken-up night, next to a pre-roll."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *; from photo import _add, _bake
RED, INK, GREY, NAVY, GREEN = "#B3261E", "#1E2226", "#5A6066", "#24425C", "#2C6E49"
def sign(top, a, b, color, w, h, loc, rot=0, big=.15):
    def d(p, W, H): p.rectangle((0, 0, W, H * .32), fill=color); center(p, W / 2, H * .165, top, font("b", H * .14), "#FFFFFF"); center(p, W / 2, H * .52, a, font("s", H * .11), INK); center(p, W / 2, H * .76, b, font("b", H * big), INK)
    return tent_card(printed("sign", w, h, d), w, h, loc, (0, 0, rot))
def tracker(loc, turn):
    """A wrist sleep monitor lying open: rounded case, glass face, two-piece rubber strap."""
    n = 26
    def scr(p, W, H):
        center(p, W / 2, H * .13, "LAST NIGHT", font("b", W * .1), "#9DB4CC"); b = [.26, .36, .22, .06, .33, .38, .05, .28, .07, .36, .24, .05, .3, .22]; q = W * .84 / len(b)
        for i, v in enumerate(b): x = W * .08 + i * q; lo = v < .1; p.rounded_rectangle((x + q * .14, H * (.66 - (.4 if lo else v)), x + q * .86, H * .66), 5, fill="#F0803C" if lo else "#5B9BE6")
        for x, c, t in ((.14, "#5B9BE6", "Asleep"), (.55, "#F0803C", "Awake")): p.ellipse((W * x, H * .765, W * x + W * .055, H * .765 + W * .055), fill=c); p.text((W * x + W * .085, H * .765 + W * .028), t, font=font("s", W * .085), fill="#E6EBF0", anchor="lm")
    S = rubber("#23262A"); o = [box((0, 0, .85), (4.7, 5.6, 1.15), metal("#3A3E43", .3), .5, seg=8)]
    m = M("#000000", .08, Coat_Weight=1, Coat_Roughness=.03); t = m.n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(printed("scr", 4.1, 5.0, scr, "#0B0E12", 170)); m.l.new(m.co.outputs["UV"], t.inputs[0]); m.l.new(t.outputs[0], m.b.inputs["Emission Color"]); m.b.inputs["Emission Strength"].default_value = 1.1
    o.append(box((0, 0, 1.42), (4.3, 5.2, .1), plastic("#050607", .1), .04)); me = bpy.data.meshes.new("face"); me.from_pydata([(-2.05, -2.5, 1.476), (2.05, -2.5, 1.476), (2.05, 2.5, 1.476), (-2.05, 2.5, 1.476)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new()
    for li, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[li].uv = c
    o += [_add(me, m.m, False), box((2.42, .7, .85), (.24, 1.0, .4), metal("#4A4F55", .3), .1)]
    for s, L in ((1, 7.6), (-1, 8.6)):
        vs, fs = [], []
        for i in range(n + 1):
            t = i / n; y = s * (2.6 + L * t); hw = (1.75 - .35 * t) * (max(0, 1 - max(0, (t - .93) / .07) ** 2) ** .5 if t > .93 else 1); z = .75 * (1 - t) ** 2.2 + .02; vs += [(-max(hw, .3), y, z), (max(hw, .3), y, z), (max(hw, .3), y, z + .26), (-max(hw, .3), y, z + .26)]
        for i in range(n):
            for k in range(4): a, b = i * 4 + k, i * 4 + (k + 1) % 4; fs.append((a, b, b + 4, a + 4))
        fs += [(0, 1, 2, 3), tuple(n * 4 + k for k in (3, 2, 1, 0))]; me = bpy.data.meshes.new("strap"); me.from_pydata(vs, [], fs); q = _add(me, S); b = q.modifiers.new("b", "BEVEL"); b.width = .07; b.segments = 3; b.limit_method = "ANGLE"; bpy.context.view_layer.update(); o.append(_bake(q))
        if s < 0: o += [lathe([(.0, 0), (.16, 0), (.16, .02), (0, .02)], plastic("#08090A", .9), (0, -(2.6 + L * (.45 + k * .09)), .75 * (1 - (.45 + k * .09)) ** 2.2 + .285), steps=24) for k in range(5)]
        else: o += [box((0, s * (2.6 + L * .97), .2), (3.0, .3, .34), metal("#8D9196", .25), .1)]
    return prop("sleep monitor", o, loc, (0, 0, turn))
def make(out):
    table("cloth #2F4260", "#2A3850", "window", 1.35)
    tracker((-3.2, .3, 0), 12); j = joint((4.6, -4.8, .7), (0, 0, -14), seed=8); settle(j, spin=.99)
    camera((0, -30, 42), (.6, -.3, .3), 76, 9); render(out)
if __name__ == "__main__": make(os.path.join(sys.argv[1], "sleep-wrist-monitor-study.jpg"))
