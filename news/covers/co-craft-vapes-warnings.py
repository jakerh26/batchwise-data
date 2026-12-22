"""Colorado vape warnings: a row of vape cartridges in front of a health advisory."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *; from photo import _add, _bake
RED, INK, GREY, NAVY, GREEN = "#B3261E", "#1E2226", "#5A6066", "#24425C", "#2C6E49"
def sign(top, a, b, color, w, h, loc, rot=0, big=.15):
    def d(p, W, H): p.rectangle((0, 0, W, H * .32), fill=color); center(p, W / 2, H * .165, top, font("b", H * .14), "#FFFFFF"); center(p, W / 2, H * .52, a, font("s", H * .11), INK); center(p, W / 2, H * .76, b, font("b", H * big), INK)
    return tent_card(printed("sign", w, h, d), w, h, loc, (0, 0, rot))
def make(out):
    table("slate", "#54626C", "soft", 1.15)
    def d(p, W, H): p.rectangle((0, 0, W, H * .25), fill=RED); center(p, W / 2, H * .13, "HEALTH ADVISORY", font("b", H * .105), "#FFFFFF"); center(p, W / 2, H * .37, "Check your vape", font("b", H * .115), INK)
    tent_card(printed("adv", 15, 12.6, d), 15, 12.6, (0, 5.2, 0), (0, 0, 2))
    for i, x in enumerate((-5.6, -2.8, 0, 2.8, 5.6)): cartridge((x, -2.2 + (.3, -.2, .1, -.3, .2)[i], 0), (0, 0, i * 40), ("#D9921A", "#C97F14", "#DDA02E", "#C98A1C", "#D9921A")[i], (.8, .55, .7, .85, .4)[i])
    camera((0, -50, 20), (0, 0, 5.7), 72, 10, (0, -2, 3)); render(out)
if __name__ == "__main__": make(os.path.join(sys.argv[1], "co-craft-vapes-warnings.jpg"))
