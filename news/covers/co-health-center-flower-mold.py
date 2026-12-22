"""Colorado flower with mold and pesticide: a flower pouch marked do not use, and the lab report."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *; from photo import _add, _bake
RED, INK, GREY, NAVY, GREEN = "#B3261E", "#1E2226", "#5A6066", "#24425C", "#2C6E49"
def sign(top, a, b, color, w, h, loc, rot=0, big=.15):
    def d(p, W, H): p.rectangle((0, 0, W, H * .32), fill=color); center(p, W / 2, H * .165, top, font("b", H * .14), "#FFFFFF"); center(p, W / 2, H * .52, a, font("s", H * .11), INK); center(p, W / 2, H * .76, b, font("b", H * big), INK)
    return tent_card(printed("sign", w, h, d), w, h, loc, (0, 0, rot))
def make(out):
    table("oak", "#77887C", "window", 1.05)
    def b(p, W, H):
        p.rectangle((0, 0, W, H * .12), fill="#B9C4A5"); center(p, W / 2, H * .3, "CANNABIS", font("b", W * .13), "#EEF1E6"); center(p, W / 2, H * .4, "FLOWER", font("s", W * .1), "#B9C4A5")
        p.rounded_rectangle((W * .14, H * .53, W * .86, H * .75), 24, fill=RED); center(p, W / 2, H * .64, "DO NOT USE", font("b", W * .105), "#FFFFFF")
    pouch(printed("pch", 11, 15, b, "#2B3A33"), (7.2, 3.4, 0), (0, 0, -8), back="#2B3A33")
    def d(p, W, H):
        p.text((W * .08, H * .1), "LAB REPORT", font=font("b", W * .075), fill=NAVY, anchor="lm"); p.line([(W * .08, H * .165), (W * .92, H * .165)], fill=NAVY, width=7)
        for y, t in ((.32, "Mold"), (.52, "Pesticide")): p.text((W * .08, H * y), t, font=font("s", W * .085), fill=INK, anchor="lm"); p.text((W * .92, H * y), "FAIL", font=font("b", W * .105), fill=RED, anchor="rm"); p.line([(W * .08, H * (y + .095)), (W * .92, H * (y + .095))], fill="#C9CBC8", width=4)
        for i in range(5): p.line([(W * .08, H * (.72 + i * .05)), (W * (.9 - .1 * (i % 3)), H * (.72 + i * .05))], fill="#D3D5D2", width=6)
    s = sheet(15, 18, printed("lab", 15, 18, d, "#FBFAF6"), .3, .012, 3, .02); prop("report", [s], (-6.8, -2.6, 0), (0, 0, 7))
    camera((0, -60, 38), (-.2, 0, 4.6), 58, 10, (0, -2, 3)); render(out)
if __name__ == "__main__": make(os.path.join(sys.argv[1], "co-health-center-flower-mold.jpg"))
