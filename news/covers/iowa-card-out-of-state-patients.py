"""Iowa opens its medical card to nonresidents: an open standing pamphlet beside a bottle of medical cannabis drops."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *
INK, PLUM, GOLD = "#1E2226", "#5A2A45", "#B5651D"
def pamphlet(left, right, w, h, loc, rot, half=26):
    """A folded pamphlet standing open like a book: two stiff printed panels meeting at the spine."""
    o = []
    for s, img in ((-1, left), (1, right)):
        a = R(half) * -s; base = Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((s * (w / 2 + .02), 0, h / 2))
        b = box((0, 0, 0), (w, .05, h), paper("#F2EEE4"), .012, seg=1); b.matrix_world = base
        f = sheet(w - .03, h - .03, img, 0, .012, wave=0, nx=2, ny=2); f.matrix_world = base @ Matrix.Translation((0, -.026, 0)) @ Matrix.Rotation(R(90), 4, "X"); o += [b, f]
    return prop("pamphlet", o, loc, rot)
def make(out):
    table("marble", "#7E8C86", "window", .95)
    def l(p, W, H):
        p.rectangle((0, 0, W, H), fill=PLUM); center(p, W / 2, H * .3, "IOWA", font("b", W * .26), "#FFFFFF"); p.rectangle((W * .2, H * .43, W * .8, H * .436), fill="#E3C9A2")
        center(p, W / 2, H * .55, "Medical", font("b", W * .135), "#FFFFFF"); center(p, W / 2, H * .66, "cannabis card", font("b", W * .115), "#FFFFFF")
    def r(p, W, H):
        center(p, W / 2, H * .2, "Now open to", font("s", W * .105), INK); center(p, W / 2, H * .36, "OUT-OF-STATE", font("b", W * .108), GOLD); center(p, W / 2, H * .48, "PATIENTS", font("b", W * .135), GOLD)
        p.rectangle((W * .12, H * .6, W * .88, H * .603), fill="#B9B2A4"); center(p, W / 2, H * .7, "Signed certification", font("s", W * .078), INK); center(p, W / 2, H * .78, "required", font("s", W * .078), INK)
    pamphlet(printed("pl", 13, 17, l, PLUM), printed("pr", 13, 17, r), 13, 17, (-4.6, 3.5, 0), (0, 0, 3))
    def j(p, W, H): p.rectangle((0, 0, W, H * .2), fill=PLUM); center(p, W / 2, H * .47, "MEDICAL", font("b", H * .13), INK); center(p, W / 2, H * .72, "CANNABIS", font("b", H * .13), INK)
    dropper_bottle((11.6, -3.5, 0), printed("dl", 7.6, 5.0, j), 9.2, 2.5, (0, 0, -8))
    camera((0, -62, 25), (.2, 0, 8.0), 58, 14, (0, -1, 8)); render(out)
if __name__ == "__main__": make(os.path.join(sys.argv[1], "iowa-card-out-of-state-patients.jpg"))
