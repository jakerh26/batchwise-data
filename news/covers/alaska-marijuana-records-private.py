"""Alaska marijuana records kept private: a printed background check page, a jar of flower."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *
INK, GREY, NAVY, GREEN = "#1E2226", "#5A6066", "#1F3F5F", "#1F5E46"
def make(out):
    import photo; w0 = photo.wrap; photo.wrap = lambda i, r, z, h, *k: w0(i, r, 2.75, h, *k)   # label low on the jar, buds showing above
    table("slate", "#6F8792", "window", 1.4)
    def d(p, W, H):
        p.rectangle((0, 0, W, H * .2), fill=NAVY); p.text((W * .06, H * .1), "ALASKA PUBLIC BACKGROUND CHECK", font=font("b", H * .063), fill="#FFFFFF", anchor="lm")
        p.text((W * .06, H * .34), "Marijuana possession", font=font("b", H * .115), fill=INK, anchor="lm"); p.text((W * .06, H * .462), "Less than one ounce", font=font("s", H * .07), fill=GREY, anchor="lm")
        p.line([(W * .06, H * .54), (W * .94, H * .54)], fill="#C9CCCB", width=4)
        p.text((W * .06, H * .68), "HIDDEN ON REQUEST", font=font("b", H * .125), fill=GREEN, anchor="lm"); p.text((W * .06, H * .84), "Starts January 1, 2027", font=font("s", H * .07), fill=GREY, anchor="lm")
    s = sheet(23, 15.5, printed("akrec", 23, 15.5, d, "#FCFBF7", 70), .0, .05, 5, .0)
    s.data.shade_flat()
    prop("page", [s], (-5.0, -.6, 0), (0, 0, 4))
    def l(p, W, H): p.rectangle((0, 0, W, H * .3), fill=GREEN); center(p, W / 2, H * .56, "CANNABIS", font("b", H * .2), INK); center(p, W / 2, H * .82, "FLOWER", font("s", H * .13), GREY)
    jar((11.6, 3.6, 0), printed("akjar", 9.6, 4.6, l), seed=6, lh=4.6); photo.wrap = w0
    camera((0, -50, 44), (-.6, .3, 1.8), 62, 10); render(out)
if __name__ == "__main__": make(os.path.join(sys.argv[1], "alaska-marijuana-records-private.jpg"))
