"""Cannabis and stroke risk: a stethoscope beside a single pre-roll."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *; from photo import _add, _bake
RED, INK, GREY, NAVY, GREEN = "#B3261E", "#1E2226", "#5A6066", "#24425C", "#2C6E49"
def sign(top, a, b, color, w, h, loc, rot=0, big=.15):
    def d(p, W, H): p.rectangle((0, 0, W, H * .32), fill=color); center(p, W / 2, H * .165, top, font("b", H * .14), "#FFFFFF"); center(p, W / 2, H * .52, a, font("s", H * .11), INK); center(p, W / 2, H * .76, b, font("b", H * big), INK)
    return tent_card(printed("sign", w, h, d), w, h, loc, (0, 0, rot))
def scope():
    """A stethoscope laid out on a table: chest piece, one tube that splits, two metal ear tubes."""
    t = rubber("#1D3E5C"); s = metal("#D2D5D8", .16); z = .5; o = []
    o.append(tube([(-5.6, -5.0, .62), (-4.0, -6.6, z), (.6, -7.0, z), (3.6, -4.4, z), (2.4, -.8, z), (-1.8, .2, z), (-4.6, 2.0, z), (-3.6, 4.6, z), (-.4, 5.2, z)], .44, t))
    o.append(tube([(-.8, 5.2, z), (.8, 5.4, z), (2.4, 6.4, z), (4.2, 7.0, z)], .36, t)); o.append(tube([(-.8, 5.2, z), (.8, 5.0, z), (2.6, 4.0, z), (4.4, 3.4, z)], .36, t))
    o.append(tube([(4.0, 6.95, z), (6.4, 7.7, z), (9.4, 7.6, z), (11.2, 6.7, z)], .24, s)); o.append(tube([(4.2, 3.45, z), (6.6, 2.6, z), (9.6, 2.9, z), (11.3, 4.0, z)], .24, s))
    for x, y, a in ((11.3, 6.62, 60), (11.4, 4.08, 120)): o.append(ball((x, y, z), .48, rubber("#22262A"), (1, .85, .9), 4))
    c = [lathe(soft([(0, 0), (2.15, 0), (2.3, .15), (2.3, .5), (1.9, .85), (.9, 1.1), (.75, 1.5), (0, 1.55)], .1), s), lathe(soft([(2.28, .1), (2.42, .14), (2.42, .42), (2.28, .46)], .03), rubber("#22262A"))]
    for q in c: q.location = (-7.6, -4.0, 0)
    o += c + [tube([(-7.6, -4.0, 1.0), (-6.6, -4.5, .8), (-5.4, -5.15, .62)], .34, s)]; return prop("stethoscope", o)
def make(out):
    table("#B9CBD3", "#8FA9B6", "soft", 1.0)
    scope(); j = joint((6.2, -6.4, .7), (0, 0, -58), 9.6, seed=17); settle(j, spin=.99)
    camera((0, -44, 42), (1.0, .2, 0), 60, 9); render(out)
if __name__ == "__main__": make(os.path.join(sys.argv[1], "stroke-heart-survey-study.jpg"))
