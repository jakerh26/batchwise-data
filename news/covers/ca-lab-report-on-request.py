"""California lab reports on request: a store counter sign, the printed report and two pre-rolls."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *
INK, GREY, GREEN = "#1E2226", "#5A6066", "#1F5E46"
def make(out):
    table("concrete", "#6E7F78", "window", 1.1)
    def d(p, W, H):
        p.rectangle((0, 0, W, H * .27), fill=GREEN); center(p, W / 2, H * .14, "CALIFORNIA", font("b", H * .13), "#FFFFFF")
        center(p, W / 2, H * .41, "Ask to see the", font("s", H * .105), INK); center(p, W / 2, H * .62, "LAB REPORT", font("b", H * .19), INK); center(p, W / 2, H * .84, "Starts January 1, 2027", font("s", H * .085), GREEN)
    tent_card(printed("casign", 16, 11, d), 16, 11, (-5.6, 5.6, 0), (0, 0, 5))
    def r(p, W, H):
        p.text((W * .06, H * .12), "LAB REPORT", font=font("b", H * .1), fill=INK, anchor="lm"); p.text((W * .06, H * .225), "Certificate of analysis", font=font("r", H * .06), fill=INK, anchor="lm"); p.line([(W * .06, H * .3), (W * .94, H * .3)], fill=GREEN, width=8)
        for i, (a, b) in enumerate((("THC", "Matches label"), ("Solvents", "Within limit"), ("Microbes", "Within limit"))):
            y = H * (.42 + i * .19); p.text((W * .06, y), a, font=font("s", H * .085), fill=INK, anchor="lm"); p.text((W * .94, y), b, font=font("b", H * .085), fill=GREEN, anchor="rm"); p.line([(W * .06, y + H * .095), (W * .94, y + H * .095)], fill="#CFCBC0", width=3)
    s = sheet(17, 11.5, printed("carep", 17, 11.5, r, ppcm=80), .06, .012, 6, .0)
    for f in s.data.polygons: f.use_smooth = abs(f.normal.z) > .8 and f.use_smooth
    s.data.set_sharp_from_angle(angle=R(30))
    prop("page", [s], (.2, -6.4, 0), (0, 0, -3))
    js = [joint((8.6, 1.2, .66), (0, 0, -8), seed=31), joint((12.2, .8, .66), (0, 0, -20), seed=47)]; settle(*js, spin=.99)
    camera((0, -50, 37), (1.0, .2, 2.6), 57, 10, (0, -3, 1)); render(out)
if __name__ == "__main__": make(os.path.join(sys.argv[1], "ca-lab-report-on-request.jpg"))
