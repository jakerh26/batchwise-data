"""Connecticut: creams, drops and capsules now sold to adults, on a shop counter."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *; from photo import _add, _bake
RED, INK, GREY, NAVY, GREEN = "#B3261E", "#1E2226", "#5A6066", "#24425C", "#2C6E49"
def sign(top, a, b, color, w, h, loc, rot=0, big=.15):
    def d(p, W, H): p.rectangle((0, 0, W, H * .32), fill=color); center(p, W / 2, H * .165, top, font("b", H * .14), "#FFFFFF"); center(p, W / 2, H * .52, a, font("s", H * .11), INK); center(p, W / 2, H * .76, b, font("b", H * big), INK)
    return tent_card(printed("sign", w, h, d), w, h, loc, (0, 0, rot))
def make(out):
    table("ash", "#8A9B8A", "soft", 1.0)
    def a(p, W, H): center(p, W / 2, H * .34, "CREAM", font("b", H * .2), "#5B7A56"); center(p, W / 2, H * .6, "with THC", font("s", H * .12), INK)
    pump_bottle((-9.4, 1.6, 0), printed("cr", 9.4, 6.8, a, "#F7F4EA"), 11.5, 2.6, "#E9EEE4")
    def b(p, W, H): p.rectangle((0, 0, W, H * .2), fill="#A8622A"); center(p, W / 2, H * .5, "THC", font("b", H * .28), INK); center(p, W / 2, H * .79, "CAPSULES", font("b", H * .15), INK)
    supplement_bottle(printed("cp", 8.0, 4.8, b), (-3.3, -1.6, 0))
    def c(p, W, H): center(p, W / 2, H * .36, "THC", font("b", H * .28), NAVY); center(p, W / 2, H * .7, "DROPS", font("b", H * .17), INK)
    dropper_bottle((1.6, 1.8, 0), printed("dr", 6.8, 3.4, c))
    sign("CONNECTICUT", "Now on sale for", "adult shoppers", GREEN, 13, 8.2, (10.2, .2, 0), -8, .16)
    camera((0, -62, 24), (.8, 0, 5.6), 62, 10, (0, -1, 5)); render(out)
if __name__ == "__main__": make(os.path.join(sys.argv[1], "ct-october-cannabis-changes.jpg"))
