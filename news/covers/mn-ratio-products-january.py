"""Minnesota ratio products: a straight-sided white dish of sugar-coated gummies and a card with the most THC and CBD in a serving."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *
INK, PLUM, TEAL = "#1E2226", "#4B2E63", "#0F6A73"
def make(out):
    table("slate", "#6A6478", "window", 1.25)
    r, h = 5.3, 2.7; m = M("#F1EFE9", .2, Coat_Weight=.4, Coat_Roughness=.08); m.bump(m.noise(1.4, 3), .06, .04)
    e = prop("bowl", [lathe(soft([(0, 0), (5.0, 0), (5.1, .2), (r, h), (r - .32, h), (4.75, .5), (0, .42)], .12), m.m, steps=128)], (-8.4, -.6, 0)); e["hollow"] = 1
    cs = ["purple", "red", "orange", "green", "yellow", "purple", "pink", "orange", "red"]
    at = [(-2.6, -2.2, 1.6), (.2, -2.6, 1.6), (2.7, -1.6, 1.6), (-3.0, .8, 1.6), (0, .3, 1.6), (2.8, 1.3, 1.6), (-1.2, 3.0, 1.6), (-1.3, -.8, 3.9), (1.5, .2, 3.9)]
    gs = [gummy((-8.4 + x, y - .6, z), cs[i], (0, 0, 37 * i), seed=i + 3) for i, (x, y, z) in enumerate(at)]; settle(*gs, spin=.9)
    def d(p, W, H):
        p.rectangle((0, 0, W, H * .24), fill=PLUM); center(p, W / 2, H * .125, "MINNESOTA", font("b", H * .12), "#FFFFFF")
        center(p, W / 2, H * .4, "10 mg THC", font("b", H * .17), INK); center(p, W / 2, H * .62, "+ 100 mg CBD", font("b", H * .17), TEAL); center(p, W / 2, H * .84, "maximum per serving", font("s", H * .08), INK)
    tent_card(printed("mnsign", 16, 11.6, d), 16, 11.6, (7.2, .8, 0), (0, 0, -7))
    camera((0, -50, 30), (1.0, 0, 3.9), 62, 10, (0, -2, 3)); render(out)
if __name__ == "__main__": make(os.path.join(sys.argv[1], "mn-ratio-products-january.jpg"))
