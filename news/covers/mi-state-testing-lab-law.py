"""Michigan's state lab can double-check private labs: a testing checklist on a clipboard with both checks ticked, beside a jar of flower."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *
INK, GREY, NAVY, GREEN = "#1E2226", "#5A6066", "#24425C", "#2C6E49"
def make(out):
    table("cloth #4A6A62", "#8FA39B", "window", 1.1)
    def d(p, W, H):
        p.rectangle((0, 0, W, H * .3), fill=NAVY); center(p, W / 2, H * .145, "MICHIGAN", font("b", H * .1), "#FFFFFF"); center(p, W / 2, H * .247, "Who can check the THC", font("s", H * .05), "#FFFFFF")
        for y, a, b in ((.47, "Private labs", "do the routine tests"), (.8, "State lab", "new: can double-check")):
            q = W * .15; x0, y0 = W * .07, H * y - q / 2; p.rounded_rectangle((x0, y0, x0 + q, y0 + q), 14, outline=INK, width=9, fill="#FFFFFF")
            p.line([(x0 + q * .18, y0 + q * .52), (x0 + q * .42, y0 + q * .78), (x0 + q * .86, y0 + q * .2)], fill=GREEN, width=int(W * .028), joint="curve")
            p.text((W * .28, H * (y - .035)), a, font=font("b", H * .088), fill=INK, anchor="lm"); p.text((W * .28, H * (y + .05)), b, font=font("s", H * .054), fill="#3A4046", anchor="lm")
        p.line([(W * .07, H * .635), (W * .93, H * .635)], fill="#D0D3D0", width=5)
    w, h = 19, 19.6
    clip = [box((0, 0, .2), (21.4, 25, .4), wood("#6E4A2C", "#8F6640", .5, "y", 1.4), .15, seg=4), box((.12, -.75, .415), (w, h, .02), paper("#F2EFE6"), .003, (0, 0, -.6), 1)]
    s = sheet(w, h, printed("q", w, h, d, "#FCFBF7", 80), 0, .012, 4, 0, nx=2, ny=2); s.data.shade_flat(); s.location = (0, -.65, .43); clip.append(s); st = plain("#1C1E21", .42, .03, 90); wire = M("#B9BCC0", .28, Metallic=1).m
    clip += [box((0, 9.6, .76), (9.6, 2.4, .5), st, .2), box((0, 10.8, 1.25), (6.0, 1.3, .7), st, .28), tube([(-4.4, 10.7, 1.1), (-4.4, 11.0, 1.45), (4.4, 11.0, 1.45), (4.4, 10.7, 1.1)], .16, wire)]
    prop("clipboard", clip, (-6.2, -.6, 0), (0, 0, 7))
    def lab(p, W, H): p.rectangle((0, 0, W, H * .3), fill=GREEN); center(p, W / 2, H * .155, "CANNABIS", font("b", H * .17), "#FFFFFF"); center(p, W / 2, H * .63, "FLOWER", font("b", H * .25), INK)
    jar((12.4, -1.8, 0), printed("label", 9.2, 4.5, lab), seed=3, lh=4.5, h=7.6, r=3.1, lid="#E8E6DF")
    camera((0, -58, 58), (.2, -.8, 1.2), 75, 11, (-3, -2, 1)); render(out)
if __name__ == "__main__": make(os.path.join(sys.argv[1], "mi-state-testing-lab-law.jpg"))
