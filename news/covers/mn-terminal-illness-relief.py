"""Minnesota's terminal illness study: a wooden bed tray with a dropper bottle and a folded standing card with one column per symptom."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *
INK, NAVY, GREEN, SAND = "#1E2226", "#24425C", "#2C6E49", "#B5732C"
def make(out):
    table("cloth #A9B4BE", "#7C8A93", "window", 1.2)
    w = wood("#7A5230", "#A87C4F", .45); W0, D0 = 39, 20
    o = [box((0, 0, .55), (W0 - .6, D0 - .6, .9), w, .05)] + [box((0, s * (D0 / 2 - .5), 1.4), (W0, 1, 2.8), w, .2) for s in (-1, 1)] + [box((s * (W0 / 2 - .5), 0, 1.4), (1, D0 - 1.9, 2.8), w, .2) for s in (-1, 1)]
    e = prop("tray", o); e["hollow"] = 1; e["concave"] = 1
    def d(p, W, H):
        p.rectangle((0, 0, W, H * .15), fill=NAVY); center(p, W / 2, H * .078, "TERMINALLY ILL PATIENTS", font("b", H * .068), "#FFFFFF")
        center(p, W / 2, H * .205, "Of those with moderate to severe symptoms,", font("s", H * .046), INK); center(p, W / 2, H * .27, "share who got at least 30% better", font("s", H * .046), INK)
        for x, a, v, c in ((.2, "Poor appetite", 52.6, GREEN), (.5, "Nausea", 49.2, GREEN), (.8, "Pain", 34.2, SAND)):
            top = .84 - .39 * v / 52.6; p.rectangle((W * (x - .09), H * top, W * (x + .09), H * .84), fill=c)
            center(p, W * x, H * (top - .055), "%s%%" % v, font("b", H * .08), INK); center(p, W * x, H * .905, a, font("b", H * .058), INK)
        p.line([(W * .07, H * .84), (W * .93, H * .84)], fill=INK, width=5)
    tent_card(printed("sym", 20, 15, d), 20, 15, (-5.4, .6, 1.0), (0, 0, -24))
    def l(p, W, H): p.rectangle((0, 0, W, H * .24), fill=GREEN); center(p, W / 2, H * .5, "MEDICAL", font("b", H * .16), INK); center(p, W / 2, H * .74, "CANNABIS", font("b", H * .16), INK)
    dropper_bottle((11.0, -2.2, 1.0), printed("med", 9.2, 4.2, l), 8, 2.2, (0, 0, -4))
    camera((0, -76, 45), (0, -.4, 5.6), 62, 11, (0, -2, 6)); render(out)
if __name__ == "__main__": make(os.path.join(sys.argv[1], "mn-terminal-illness-relief.jpg"))
