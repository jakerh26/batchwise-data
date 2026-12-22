"""A passed batch mixed with a failed one: three bowls of flower, passed, failed and mixed."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *; from photo import _add, _bake
RED, INK, GREY, NAVY, GREEN = "#B3261E", "#1E2226", "#5A6066", "#24425C", "#2C6E49"
def sign(top, a, b, color, w, h, loc, rot=0, big=.15):
    def d(p, W, H): p.rectangle((0, 0, W, H * .32), fill=color); center(p, W / 2, H * .165, top, font("b", H * .14), "#FFFFFF"); center(p, W / 2, H * .52, a, font("s", H * .11), INK); center(p, W / 2, H * .76, b, font("b", H * big), INK)
    return tent_card(printed("sign", w, h, d), w, h, loc, (0, 0, rot))
def bowl(x, y, word, color, seed, n):
    """A small glazed bowl holding a few flowers, with its own little card."""
    r, h = 3.3, 2.5; m = M("#F1EFE9", .2, Coat_Weight=.4, Coat_Roughness=.08); m.bump(m.noise(1.4, 3), .06, .04)
    e = prop("bowl", [lathe(soft([(0, 0), (1.6, 0), (1.75, .2), (2.7, .9), (r, h), (r - .22, h + .03), (2.45, 1.05), (1.5, .42), (0, .36)], .12), m.m, steps=128)], (x, y, 0)); e["hollow"] = 1
    b = [bud((x + (.95 * math.cos(q * 2.1 + seed)) * (n > 1), y + .95 * math.sin(q * 2.1 + seed) * (n > 1), 1.2 + q * .9), .62, seed * 5 + q, (30 * q, 15, 70 * q)) for q in range(n)]; BUDS.extend(b)
    def d(p, W, H): center(p, W / 2, H * .5, word, font("b", H * .42), "#FFFFFF")
    tent_card(printed("c" + word, 6.4, 2.7, d, color), 6.4, 2.7, (x, y - 5.2, 0))
BUDS = []
def make(out):
    table("walnut", "#5E5248", "window", 1.2)
    bowl(-8.6, 2, "PASSED", GREEN, 1, 3); bowl(0, 2, "FAILED", RED, 2, 3); bowl(8.6, 2, "MIXED", "#C2701C", 3, 3); settle(*BUDS, spin=.95)
    camera((0, -46, 34), (0, .9, .9), 74, 10, (0, -1, 1)); render(out)
if __name__ == "__main__": make(os.path.join(sys.argv[1], "ok-mixed-batch-recall-october.jpg"))
