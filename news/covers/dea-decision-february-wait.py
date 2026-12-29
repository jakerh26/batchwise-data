"""The DEA case got more time: a thick printed decision, its first deadline struck out in red and a later one under it."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *
def make(out):
    table("cloth #5C7280", "#5C7280", "window", 1.0)
    import random as rn; rn.seed(5); z = .13; o = [box((0, .3, .06), (20.5, 23.2, .1), paper("#D9BE8C"), .02), box((5.2, 12.5, .06), (6.4, 2.0, .1), paper("#D9BE8C"), .03)]; W0, H0 = 18, 21
    for i in range(30):
        t = rn.uniform(.03, .04); o.append(box((rn.uniform(-.16, .16), rn.uniform(-.16, .16), z + t / 2), (W0, H0, t), paper(("#F4F1E8", "#EFEBE0", "#F8F6EF")[i % 3]), 0, (0, 0, rn.uniform(-.5, .5)), 1)); z += t + .003
    def d(p, W, H):
        p.rectangle((0, 0, W, H * .25), fill="#24425C")
        center(p, W / 2, H * .085, "DEA CASE", font("b", H * .062), "#FFFFFF"); center(p, W / 2, H * .175, "Recreational marijuana", font("b", H * .062), "#FFFFFF")
        center(p, W / 2, H * .35, "Government deadline", font("s", H * .06), "#1E2226")
        center(p, W / 2, H * .51, "January 7", font("b", H * .125), "#5A6066")
        p.line([(W * .17, H * .525), (W * .83, H * .495)], fill="#B3261E", width=int(H * .016))
        center(p, W / 2, H * .72, "January 27", font("b", H * .15), "#B3261E")
        center(p, W / 2, H * .88, "Extended 20 days", font("s", H * .062), "#1E2226")
    s = sheet(W0, H0, printed("dw", W0, H0, d, "#FBFAF6"), .0, .006, 4, .0); s.data.shade_flat(); s.location.z = z + .005; o.append(s); prop("stack", o, (-4.2, 0, 0), (0, 0, 5))
    js = [joint((9.8, -4.6, 1.0), (0, 0, -10), 10.5, 3), joint((12.6, -3.6, 1.0), (0, 0, -19), 10.5, 8)]; settle(*js, spin=.99)
    camera((0, -50, 50), (.4, .4, .6), 62, 11, (-3, -2, 2)); render(out)
if __name__ == "__main__": make(os.path.join(sys.argv[1], "dea-decision-february-wait.jpg"))
