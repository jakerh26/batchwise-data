"""The farm bill is law and the hemp THC ban stays: a thick printed bill with that line on it and hemp gummies beside it."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *
def make(out):
    table("concrete", "#8A7F70", "window", 1.05)
    import random as rn; rn.seed(11); z = 0; o = []; W0, H0 = 19, 15.5
    for i in range(62):
        t = rn.uniform(.035, .05); o.append(box((rn.uniform(-.13, .13), rn.uniform(-.13, .13), z + t / 2), (W0, H0, t), paper(("#F4F1E8", "#EFEBE0", "#F8F6EF")[i % 3]), 0, (0, 0, rn.uniform(-.7, .7)), 1)); z += t + .003
    def d(p, W, H):
        p.rectangle((0, 0, W, H * .3), fill="#2C5A45"); center(p, W / 2, H * .155, "2026 FARM BILL", font("b", H * .135), "#FFFFFF")
        center(p, W / 2, H * .49, "Hemp THC ban", font("b", H * .155), "#1E2226"); center(p, W / 2, H * .75, "STAYS", font("b", H * .24), "#B3261E")
    s = sheet(W0, H0, printed("fb", W0, H0, d, "#FBFAF6"), .05, .012, 4, .0); s.location.z = z + .005; o.append(s); prop("stack", o, (-4.6, .8, 0), (0, 0, 6))
    def b(p, W, H): p.rectangle((0, 0, W, H * .2), fill="#2C5A45"); center(p, W / 2, H * .42, "HEMP", font("b", H * .22), "#1E2226"); center(p, W / 2, H * .7, "THC GUMMIES", font("b", H * .125), "#B3261E")
    supplement_bottle(printed("hb", 7.6, 4.2, b), (10.2, 2.6, 0), (0, 0, -6))
    for x, y, c, r, n in ((8.4, -3.4, "red", 14, 1), (10.9, -4.3, "green", -22, 2), (12.6, -2.2, "orange", 38, 3)): gummy((x, y, .785), c, (0, 0, r), 2.1, n, 1900)
    loose_sugar(45, (3.4, 2), (10.6, -3.4))
    camera((0, -48, 40), (.6, .2, 2.4), 62, 11, (-2, -2, 3)); render(out)
if __name__ == "__main__": make(os.path.join(sys.argv[1], "farm-bill-hemp-ban-stays.jpg"))
