"""DEA supply rule: a small pharmacy shelf of medical cannabis with most of its places empty, and a counter sign."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *
def shelf(loc, rot, w=27, d=8, h=26.5, t=.8):
    """A solid two-tier white-painted pharmacy shelf, one piece: sides, base, middle board, top and a thin back."""
    m = v = plain("#E6E4DE", .42, .04, 14)
    o = [box((0, 0, z), (w, d, t), m, .08) for z in (t / 2, h / 2, h - t / 2)] + [box((s * (w / 2 - t / 2), 0, h / 2), (t, d - .02, h - .02), v, .08) for s in (-1, 1)]
    o.append(box((0, d / 2 - .2, h / 2), (w - .3, .4, h - .3), m, .03)); return prop("shelf", o, loc, rot)
def make(out):
    table("cloth #CFC6B4", "#5F7F86", "soft", 1.05)
    a = math.radians(4); X, Y = -7.2, 3.0; at = lambda x, y, z: (X + x * math.cos(a) - y * math.sin(a), Y + x * math.sin(a) + y * math.cos(a), z)
    shelf((X, Y, 0), (0, 0, 4))
    def b(p, W, H):
        p.rectangle((0, 0, W, H * .2), fill="#2C6A57"); center(p, W / 2, H * .44, "MEDICAL", font("b", H * .145), "#1E2226"); center(p, W / 2, H * .7, "CANNABIS", font("b", H * .145), "#1E2226")
    l = printed("med", 7.6, 4.2, b)
    supplement_bottle(l, at(-9.2, -.6, 13.66), (0, 0, 4)); supplement_bottle(l, at(8.4, -.6, .81), (0, 0, 4))
    def s(p, W, H):
        p.rectangle((0, 0, W, H * .3), fill="#24425C"); center(p, W / 2, H * .155, "DEA SUPPLY RULE", font("b", H * .125), "#FFFFFF")
        center(p, W / 2, H * .48, "Some medical cannabis", font("s", H * .098), "#1E2226"); center(p, W / 2, H * .71, "may run short", font("b", H * .15), "#B3261E")
    tent_card(printed("sign", 15.5, 10.5, s), 15.5, 10.5, (15.6, -2.4, 0), (0, 0, -7))
    camera((0, -84, 22), (1.4, 0, 12.6), 55, 14, (0, -2, 8)); render(out)
if __name__ == "__main__": make(os.path.join(sys.argv[1], "dea-supply-rule-utah-patients.jpg"))
