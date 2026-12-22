"""The age gap in 149 studies: a printed report with three bars, one per age group."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *; from photo import _add, _bake
RED, INK, GREY, NAVY, GREEN = "#B3261E", "#1E2226", "#5A6066", "#24425C", "#2C6E49"
def sign(top, a, b, color, w, h, loc, rot=0, big=.15):
    def d(p, W, H): p.rectangle((0, 0, W, H * .32), fill=color); center(p, W / 2, H * .165, top, font("b", H * .14), "#FFFFFF"); center(p, W / 2, H * .52, a, font("s", H * .11), INK); center(p, W / 2, H * .76, b, font("b", H * big), INK)
    return tent_card(printed("sign", w, h, d), w, h, loc, (0, 0, rot))
def make(out):
    table("walnut", "#4C5560", "window", 1.25)
    def d(p, W, H):
        p.text((W * .07, H * .09), "149 STUDIES", font=font("b", W * .042), fill=NAVY, anchor="lm"); p.text((W * .07, H * .185), "Psychosis started earlier", font=font("sb", W * .072), fill=INK, anchor="lm"); p.text((W * .07, H * .28), "in cannabis users", font=font("sb", W * .072), fill=INK, anchor="lm")
        p.line([(W * .07, H * .35), (W * .93, H * .35)], fill="#C5C8C9", width=4)
        for y, a, v in ((.47, "Early 20s", 1.6), (.65, "Late 20s", 4.4), (.83, "30 and up", 6.3)):
            p.text((W * .07, H * y), a, font=font("s", W * .046), fill=INK, anchor="lm"); p.rectangle((W * .31, H * (y - .055), W * (.31 + .4 * v / 6.3), H * (y + .055)), fill="#B5532C"); p.text((W * (.33 + .4 * v / 6.3), H * y), "%s years" % v, font=font("b", W * .046), fill=INK, anchor="lm")
    s = sheet(23, 17, printed("psy", 23, 17, d, "#FBFAF6", 80), .3, .012, 8, .0); prop("report", [s], (-1.8, .4, 0), (0, 0, 3))
    e = pen((12.6, -6.4, .7), (0, 0, 12), "#7A1F1A"); e["concave"] = 1; settle(e, spin=.98)
    camera((0, -47, 47), (.7, 0, 0), 66, 9); render(out)
if __name__ == "__main__": make(os.path.join(sys.argv[1], "psychosis-age-149-studies.jpg"))
