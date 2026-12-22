"""Maine advisory: what grew in the lab from the flower sample."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *; from photo import _add, _bake
RED, INK, GREY, NAVY, GREEN = "#B3261E", "#1E2226", "#5A6066", "#24425C", "#2C6E49"
def sign(top, a, b, color, w, h, loc, rot=0, big=.15):
    def d(p, W, H): p.rectangle((0, 0, W, H * .32), fill=color); center(p, W / 2, H * .165, top, font("b", H * .14), "#FFFFFF"); center(p, W / 2, H * .52, a, font("s", H * .11), INK); center(p, W / 2, H * .76, b, font("b", H * big), INK)
    return tent_card(printed("sign", w, h, d), w, h, loc, (0, 0, rot))
def make(out):
    table("slate", "#48545C", "window", 1.25)
    petri_dish((-3.4, .4, 0), 5.2, 9, 40); magnifier((6.6, 3.4, 0), (0, 0, 14), 3.0)
    def d(p, W, H): center(p, W / 2, H * .28, "FLOWER SAMPLE", font("b", H * .17), INK); p.line([(W * .12, H * .45), (W * .88, H * .45)], fill="#B8B2A2", width=4); center(p, W / 2, H * .69, "Mold: unsafe", font("b", H * .2), RED)
    prop("label", [sheet(8.4, 4.0, printed("lb", 8.4, 4, d, "#F1ECDD"), .05, .03, 5, .0)], (-3.0, -7.6, 0), (0, 0, -5))
    camera((0, -40, 40), (.6, -1.7, 0), 66, 9); render(out)
if __name__ == "__main__": make(os.path.join(sys.argv[1], "maine-the-b-maine-advisory.jpg"))
