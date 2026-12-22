"""New Jersey law: snacks and drinks for sale beside the flower on a dispensary counter."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *
def juice(x, y):
    h, r = 15.5, 3.0; g = clear("#FAFFFC")
    o = [lathe(soft([(0, .02), (r - .25, .02), (r, .3), (r, h - 5.2), (1.75, h - 2.2), (1.75, h - .1), (1.5, h - .1), (1.5, h - 2.3), (r - .3, h - 5.4), (r - .3, .6), (0, .5)], .25), g),
        lathe(soft([(0, .49), (r - .29, .6), (r - .29, h - 5.4), (1.51, h - 2.7), (0, h - 2.7)], .1), M("#FFB020", .25, Subsurface_Weight=.25).m),
        lathe(soft([(0, h + .55), (1.9, h + .55), (1.98, h + .4), (1.98, h - 1.3), (1.8, h - 1.3), (1.8, h + .1), (0, h + .1)], .08), plastic("#F0EEE8", .4))]
    def d(p, W, H): p.rectangle((0, 0, W, H * .1), fill="#D9730B"); center(p, W / 2, H * .42, "ORANGE", font("b", H * .25), "#B4540A"); center(p, W / 2, H * .7, "JUICE", font("b", H * .2), "#2E5B36")
    o.append(wrap(printed("juice", 9.5, 5.2, d, "#FBF7EC"), r, 5.4, 5.2, 181)); return prop("juice bottle", o, (x, y, 0))
def make(out):
    table("marble", "#5B6B62", "soft", 1.1)
    def f(p, W, H): p.rectangle((0, 0, W, H * .2), fill="#3B5B46"); center(p, W / 2, H * .5, "CANNABIS", font("b", H * .2), "#1E2226"); center(p, W / 2, H * .76, "FLOWER", font("s", H * .16), "#3B5B46")
    jar((-12.6, -2.6, 0), printed("jar", 10.4, 4.2, f), seed=5)
    def b(p, W, H):
        p.rectangle((0, 0, W, H * .12), fill="#C99A3C"); center(p, W / 2, H * .36, "PRETZELS", font("b", W * .155), "#FFF6E2"); center(p, W / 2, H * .47, "lightly salted", font("s", W * .075), "#F0CF8C"); center(p, W / 2, H * .86, "NET WT 5 OZ", font("s", W * .055), "#F0CF8C")
    pouch(printed("pretz", 11, 15, b, "#7A2E1D"), (-4.3, 2.6, 0), (0, 0, 5)); juice(4.7, 2.2)
    def s(p, W, H):
        p.rectangle((0, 0, W, H * .3), fill="#24425C"); center(p, W / 2, H * .155, "NEW JERSEY", font("b", H * .14), "#FFFFFF"); center(p, W / 2, H * .47, "Dispensaries can sell", font("s", H * .095), "#1E2226"); center(p, W / 2, H * .7, "snacks & drinks", font("b", H * .135), "#1E2226")
    tent_card(printed("sign", 14, 10, s), 14, 10, (14.9, -1.6, 0), (0, 0, -7))
    camera((0, -66, 25), (2.2, 0, 6.6), 58, 10, (0, -2, 6)); render(out)
if __name__ == "__main__": make(os.path.join(sys.argv[1], "nj-dispensary-snacks-expiration.jpg"))
