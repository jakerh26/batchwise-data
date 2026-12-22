"""A leftover solvent in a vape: a vape cartridge beside a lab bottle of solvent."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *; from photo import _add, _bake
RED, INK, GREY, NAVY, GREEN = "#B3261E", "#1E2226", "#5A6066", "#24425C", "#2C6E49"
def sign(top, a, b, color, w, h, loc, rot=0, big=.15):
    def d(p, W, H): p.rectangle((0, 0, W, H * .32), fill=color); center(p, W / 2, H * .165, top, font("b", H * .14), "#FFFFFF"); center(p, W / 2, H * .52, a, font("s", H * .11), INK); center(p, W / 2, H * .76, b, font("b", H * big), INK)
    return tent_card(printed("sign", w, h, d), w, h, loc, (0, 0, rot))
def reagent(x, y):
    h, r = 12.5, 3.3; g = clear("#7A3A0E", 0, 1.5)
    o = [lathe(soft([(0, .02), (r - .3, .02), (r, .35), (r, h - 3.6), (r - .5, h - 2.7), (1.5, h - 1.5), (1.5, h), (1.2, h), (1.2, h - 1.6), (r - .8, h - 2.9), (r - .25, h - 3.8), (r - .25, .6), (0, .45)], .35), g),
        lathe(soft([(0, .46), (r - .27, .62), (r - .27, h * .58), (0, h * .58)], .06), M("#B98A4A", .02, Transmission_Weight=.9, IOR=1.36).m),
        lathe(soft([(0, h + 1.0), (1.75, h + 1.0), (1.85, h + .85), (1.85, h - 1.0), (1.62, h - 1.0), (1.62, h + .1), (0, h + .1)], .08), plastic("#16181A", .4))]
    o += [box((1.85 * math.cos(t), 1.85 * math.sin(t), h), (.06, .12, 1.6), plastic("#16181A", .4), .02, (0, 0, math.degrees(t)), 1) for t in [2 * math.pi * i / 44 for i in range(44)]]
    def d(p, W, H): p.rectangle((0, 0, W, H * .24), fill=NAVY); center(p, W / 2, H * .125, "LAB USE", font("b", H * .12), "#FFFFFF"); center(p, W / 2, H * .56, "SOLVENT", font("b", H * .21), INK); p.line([(W * .14, H * .77), (W * .86, H * .77)], fill="#A9AEB2", width=4); p.line([(W * .14, H * .87), (W * .66, H * .87)], fill="#A9AEB2", width=4)
    o.append(wrap(printed("solv", 9.6, 5.6, d), r, 4.6, 5.6, 167)); return prop("solvent bottle", o, (x, y, 0))
def beaker(x, y):
    h, r = 7.6, 2.9; g = clear("#FBFEFF"); ink = plain("#F4F6F7", .6)
    o = [lathe(soft([(0, .02), (r - .3, .02), (r, .35), (r, h - .25), (r + .22, h), (r + .1, h + .05), (r - .16, h - .2), (r - .16, .45), (r - .4, .22), (0, .22)], .12), g), lathe(soft([(0, .235), (r - .42, .235), (r - .18, .47), (r - .18, 2.9), (0, 2.9)], .05), M("#EAF1F4", 0, Transmission_Weight=1, IOR=1.36).m)]
    for i in range(5):
        z = 1.6 + i * 1.05; L = 1.1 if i % 2 else .7; o.append(tube([((r + .015) * math.sin(a), -(r + .015) * math.cos(a), z) for a in [-.2 + L / r * k / 6 for k in range(7)]], .035, ink))
    return prop("beaker", o, (x, y, 0))
def make(out):
    table("#C7CDD1", "#6E8796", "window", 1.1)
    reagent(-3.6, 2.2); beaker(4.2, 1.6); c = cartridge((.4, -4.6, .6), (0, 90, 14)); settle(c, spin=.99)
    camera((0, -52, 21), (.4, 0, 6.0), 62, 10, (0, -2, 4)); render(out)
if __name__ == "__main__": make(os.path.join(sys.argv[1], "co-best-dabs-vape-solvent.jpg"))
