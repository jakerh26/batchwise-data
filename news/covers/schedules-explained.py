"""Schedule I and III explained: one printed page, with recreational marijuana in one group and medical in the other."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *
INK, GREY, NAVY = "#1E2226", "#4F565C", "#24425C"
def make(out):
    table("walnut", "#4A5560", "window", 1.12)
    def d(p, W, H):
        p.text((W * .07, H * .1), "FEDERAL DRUG SCHEDULES", font=font("b", W * .05), fill=NAVY, anchor="lm"); p.line([(W * .07, H * .165), (W * .93, H * .165)], fill=NAVY, width=7)
        for y, n, t, s in ((.36, "I", "Recreational marijuana", "Same group as heroin and LSD"), (.76, "III", "Medical marijuana", "Same group as ketamine and testosterone")):
            p.text((W * .07, H * (y - .09)), "Schedule " + n, font=font("b", W * .095), fill=INK, anchor="lm"); p.text((W * .07, H * (y + .045)), t, font=font("b", W * .062), fill="#B3261E", anchor="lm"); p.text((W * .07, H * (y + .135)), s, font=font("r", W * .04), fill=GREY, anchor="lm")
        p.line([(W * .07, H * .575), (W * .93, H * .575)], fill="#BDB9AE", width=4)
    s = sheet(21, 16, printed("sched", 21, 16, d, ppcm=75), .35, .012, 4, .0)
    for f in s.data.polygons: f.use_smooth = abs(f.normal.z) > .8 and f.use_smooth
    s.data.set_sharp_from_angle(angle=R(30))
    prop("page", [s], (-3.6, -.6, 0), (0, 0, 4))
    js = [joint((10.2, -3.4, .66), (0, 0, -6), seed=31), joint((12.9, -4.3, .66), (0, 0, -17), seed=47)]; settle(*js, spin=.99)
    camera((0, -47, 47), (.3, -1.0, 0), 73, 9); render(out, square_skip=())
if __name__ == "__main__": make(os.path.join(sys.argv[1], "schedules-explained.jpg"))
