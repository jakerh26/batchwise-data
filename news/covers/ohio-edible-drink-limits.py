"""Ohio edible limit: ten 10 mg gummies make one 100 mg pack."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *; from photo import _add, _bake
RED, INK, GREY, NAVY, GREEN = "#B3261E", "#1E2226", "#5A6066", "#24425C", "#2C6E49"
def sign(top, a, b, color, w, h, loc, rot=0, big=.15):
    def d(p, W, H): p.rectangle((0, 0, W, H * .32), fill=color); center(p, W / 2, H * .165, top, font("b", H * .14), "#FFFFFF"); center(p, W / 2, H * .52, a, font("s", H * .11), INK); center(p, W / 2, H * .76, b, font("b", H * big), INK)
    return tent_card(printed("sign", w, h, d), w, h, loc, (0, 0, rot))
def make(out):
    table("linen", "#7C8C96", "window", 1.05)
    cs = ["red", "orange", "yellow", "green", "purple", "orange", "purple", "red", "pink", "yellow"]; gs = [gummy((-6 + (i % 5) * 3.0, -1.6 - (i // 5) * 3.1, .75), cs[i], (0, 0, (4, -6, 9, -3, 6, -8, 3, 7, -5, 2)[i]), seed=i + 2) for i in range(10)]; settle(*gs, spin=.99)
    def d(p, W, H): p.rectangle((0, 0, W, H * .28), fill=NAVY); center(p, W / 2, H * .145, "OHIO LIMIT", font("b", H * .15), "#FFFFFF"); center(p, W / 2, H * .47, "10 mg a serving", font("b", H * .15), INK); center(p, W / 2, H * .75, "100 mg a pack", font("b", H * .15), INK)
    tent_card(printed("oh", 14, 8.6, d), 14, 8.6, (0, 4.6, 0), (0, 0, -2))
    camera((0, -48, 33), (0, -.2, 2.1), 68, 10, (0, -2, 1)); render(out)
if __name__ == "__main__": make(os.path.join(sys.argv[1], "ohio-edible-drink-limits.jpg"))
