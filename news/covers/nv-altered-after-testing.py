"""Nevada bulletin: packaged pre-rolls next to a card telling people to check the lot number."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *; from photo import _add, _bake
RED, INK, GREY, NAVY, GREEN = "#B3261E", "#1E2226", "#5A6066", "#24425C", "#2C6E49"
def sign(top, a, b, color, w, h, loc, rot=0, big=.15):
    def d(p, W, H): p.rectangle((0, 0, W, H * .32), fill=color); center(p, W / 2, H * .165, top, font("b", H * .14), "#FFFFFF"); center(p, W / 2, H * .52, a, font("s", H * .11), INK); center(p, W / 2, H * .76, b, font("b", H * big), INK)
    return tent_card(printed("sign", w, h, d), w, h, loc, (0, 0, rot))
def tubed(x, y, i):
    """A pre-roll in the clear plastic tube it is sold in, standing on its cap end up."""
    r, h = 1.05, 11.4; g = clear("#FAFDFC", .02, 1.4); k = plastic("#17191B", .4)
    e = prop("tube", [lathe(soft([(0, .02), (r - .15, .02), (r, .2), (r, h), (r - .1, h), (r - .1, .28), (0, .16)], .08), g), lathe(soft([(0, h + 1.1), (r + .02, h + 1.1), (r + .12, h + .95), (r + .12, h - .5), (r + .02, h - .5), (r + .02, h + .1), (0, h + .1)], .08), k)], (x, y, 0)); e["hollow"] = 1
    def d(p, W, H): center(p, W / 2, H * .36, "PRE-ROLL", font("b", W * .125), INK); center(p, W / 2, H * .68, "LOT", font("s", W * .13), GREY)
    l = wrap(printed("tb%d" % i, 2.6, 2.4, d), r, 3.2, 2.4, 142); l.parent = e; l.location = (0, 0, 0)
    j = joint((x, y, .2), (90, 0, 35 * i), 10.4, seed=i * 4 + 5); return e
def make(out):
    table("cloth #7B4A3A", "#8C6A58", "window", 1.2)
    sign("NEVADA", "Passed, then changed", "Check your lot", "#2E3E52", 12.6, 8.2, (5.4, 3.0, 0), -6, .16)
    for i, x in enumerate((-8.6, -5.4, -2.2)): tubed(x, .6 + (.5, 0, .6)[i], i)
    camera((0, -50, 20), (0, 0, 5.6), 68, 10, (0, -1, 5)); render(out)
if __name__ == "__main__": make(os.path.join(sys.argv[1], "nv-altered-after-testing.jpg"))
