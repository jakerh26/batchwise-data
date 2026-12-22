"""Medicare's medical marijuana option: a June 2027 calendar with the start day circled, beside a dropper bottle."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *
INK, GREY, TEAL, RED = "#1E2226", "#6A7076", "#1F5E63", "#B3261E"
def make(out):
    table("cloth #5E7F74", "#5B6B62", "soft", 1.0)
    def d(p, W, H):
        p.rectangle((0, 0, W, H * .15), fill=TEAL); center(p, W / 2, H * .078, "JUNE 2027", font("b", H * .095), "#FFFFFF")
        x0, x1, y0, y1 = W * .035, W * .965, H * .225, H * .655; cw, ch = (x1 - x0) / 7, (y1 - y0) / 5
        for i, t in enumerate("SUN MON TUE WED THU FRI SAT".split()): center(p, x0 + cw * (i + .5), H * .19, t, font("b", H * .03), GREY)
        for i in range(8): p.line([(x0 + cw * i, y0), (x0 + cw * i, y1)], fill="#BDB9AE", width=3)
        for j in range(6): p.line([(x0, y0 + ch * j), (x1, y0 + ch * j)], fill="#BDB9AE", width=3)
        for n in range(1, 31):
            k = n + 1; c, r = k % 7, k // 7                       # June 1, 2027 is a Tuesday
            center(p, x0 + cw * (c + .5), y0 + ch * (r + .5), str(n), font("b", H * .05), RED if n == 1 else INK)
        cx, cy = x0 + cw * 2.5, y0 + ch * .5; p.ellipse((cx - H * .04, cy - H * .04, cx + H * .04, cy + H * .04), outline=RED, width=9)
        center(p, W / 2, H * .745, "JUNE 1: MEDICARE", font("b", H * .088), RED)
        center(p, W / 2, H * .84, "Medical marijuana option starts", font("b", H * .06), INK); center(p, W / 2, H * .915, "in some care groups", font("s", H * .048), INK)
    s = sheet(25, 19, printed("cal", 25, 19, d, ppcm=80), .3, .012, 4, .0)
    prop("calendar", [s], (4.0, .2, 0), (0, 0, -5))
    def b(p, W, H):
        p.rectangle((0, 0, W, H * .2), fill=TEAL); center(p, W / 2, H * .42, "MEDICAL", font("b", H * .15), INK); center(p, W / 2, H * .65, "MARIJUANA", font("b", H * .15), INK); center(p, W / 2, H * .86, "oral drops", font("s", H * .11), GREY)
    dropper_bottle((-12.9, -1.4, 0), printed("drops", 11.2, 5.5, b), h=10.6, r=2.75, rot=(0, 0, 14))
    camera((0, -50, 44), (-.3, .2, 1.9), 65, 10); render(out, square_skip=())
if __name__ == "__main__": make(os.path.join(sys.argv[1], "medicare-medical-marijuana-june.jpg"))
