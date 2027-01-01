"""Poison Help number on California edibles: a flat box of gummies with the number printed on top, and a few gummies beside it."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *
INK, PLUM, RED = "#1E2226", "#23506B", "#C2261F"
def make(out):
    table("linen", "#7C8F86", "window", 1.15)
    W0, D0, H0 = 16, 10.4, 2.9
    def d(p, W, H):
        p.rectangle((0, 0, W, H * .36), fill=PLUM); center(p, W / 2, H * .135, "CANNABIS GUMMIES", font("b", H * .125), "#FFFFFF"); center(p, W / 2, H * .275, "California", font("s", H * .075), "#FFFFFF")
        center(p, W / 2, H * .5, "POISON HELP", font("b", H * .15), RED); center(p, W / 2, H * .69, "1-800-222-1222", font("b", H * .155), INK); p.line([(W * .1, H * .82), (W * .9, H * .82)], fill="#CFCBC0", width=3); center(p, W / 2, H * .895, "Free and confidential call", font("r", H * .055), INK)
    top = sheet(W0 - .3, D0 - .3, printed("phtop", W0 - .3, D0 - .3, d), .0, .012, 4, .0)
    for f in top.data.polygons: f.use_smooth = abs(f.normal.z) > .8 and f.use_smooth
    top.data.set_sharp_from_angle(angle=R(30)); top.location.z = H0 + .012
    c = plain("#F4F1E8", .5, .05, 40)
    prop("carton", [box((0, 0, H0 * .32), (W0 - .25, D0 - .25, H0 * .64), plain(PLUM, .5, .05, 40), .08), box((0, 0, H0 * .69), (W0, D0, H0 * .62), c, .1), top], (-3.0, 1.0, 0), (0, 0, 6))
    gs = [gummy((x, y, 1.1), k, (0, 0, a), seed=i + 5) for i, (x, y, k, a) in enumerate([(8.0, -3.2, "red", 20), (10.6, -1.4, "green", 55), (8.9, 1.4, "orange", 5), (6.2, -6.0, "purple", 70)])]; settle(*gs, spin=.9)
    camera((0, -44, 42), (.6, -.5, 1.2), 82, 11, (0, -2, 2)); render(out)
if __name__ == "__main__": make(os.path.join(sys.argv[1], "ca-poison-help-edibles.jpg"))
