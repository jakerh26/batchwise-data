"""28 trials reviewed: a stack of study reports with a THC and CBD bottle beside it."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *; from photo import _add, _bake
RED, INK, GREY, NAVY, GREEN = "#B3261E", "#1E2226", "#5A6066", "#24425C", "#2C6E49"
def sign(top, a, b, color, w, h, loc, rot=0, big=.15):
    def d(p, W, H): p.rectangle((0, 0, W, H * .32), fill=color); center(p, W / 2, H * .165, top, font("b", H * .14), "#FFFFFF"); center(p, W / 2, H * .52, a, font("s", H * .11), INK); center(p, W / 2, H * .76, b, font("b", H * big), INK)
    return tent_card(printed("sign", w, h, d), w, h, loc, (0, 0, rot))
def make(out):
    table("ash", "#6F7F78", "window", 1.05)
    import random as rn; rn.seed(7); z = 0; o = []
    for i in range(27):
        t = rn.uniform(.16, .27); o.append(box((rn.uniform(-.35, .35), rn.uniform(-.3, .3), z + t / 2), (15, 19, t), paper(("#F4F1E8", "#EFEBE0", "#F8F6EF", "#E9E6DC")[i % 4]), .012, (0, 0, rn.uniform(-2.6, 2.6)), 1)); z += t + .004
    def d(p, W, H):
        p.text((W * .09, H * .09), "REVIEW OF RESEARCH", font=font("s", W * .04), fill=NAVY, anchor="lm"); p.line([(W * .09, H * .125), (W * .91, H * .125)], fill=NAVY, width=6); p.text((W * .09, H * .25), "28 trials", font=font("sb", W * .17), fill=INK, anchor="lm"); p.text((W * .09, H * .375), "THC and CBD for", font=font("sb", W * .08), fill=INK, anchor="lm"); p.text((W * .09, H * .445), "pain and sleep", font=font("sb", W * .08), fill=INK, anchor="lm")
        for i in range(9): p.line([(W * .09, H * (.55 + i * .042)), (W * (.91 - .13 * (i % 3 == 2)), H * (.55 + i * .042))], fill="#CDCFCC", width=6)
    s = sheet(15, 19, printed("rv", 15, 19, d, "#FBFAF6"), .12, .012, 4, .0); s.location.z = z + .005; o.append(s); prop("stack", o, (-3.2, .6, 0), (0, 0, 9))
    def b(p, W, H): p.rectangle((0, 0, W, H * .2), fill="#4B6B4F"); center(p, W / 2, H * .5, "THC", font("b", H * .24), INK); center(p, W / 2, H * .78, "+ CBD", font("b", H * .2), INK)
    dropper_bottle((9.4, -3.2, 0), printed("tc", 6.8, 3.4, b))
    camera((0, -50, 42), (.8, -.2, 3.2), 64, 10, (0, -2, 4)); render(out)
if __name__ == "__main__": make(os.path.join(sys.argv[1], "thc-cbd-pain-sleep-review.jpg"))
