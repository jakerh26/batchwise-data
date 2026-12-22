"""THC lemonade with a seal that can fail: an open bottle with its cap beside it."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *; from photo import _add, _bake
RED, INK, GREY, NAVY, GREEN = "#B3261E", "#1E2226", "#5A6066", "#24425C", "#2C6E49"
def sign(top, a, b, color, w, h, loc, rot=0, big=.15):
    def d(p, W, H): p.rectangle((0, 0, W, H * .32), fill=color); center(p, W / 2, H * .165, top, font("b", H * .14), "#FFFFFF"); center(p, W / 2, H * .52, a, font("s", H * .11), INK); center(p, W / 2, H * .76, b, font("b", H * big), INK)
    return tent_card(printed("sign", w, h, d), w, h, loc, (0, 0, rot))
def lemonade(x, y):
    h, r = 15.5, 3.1; g = clear("#FCFFFE")
    o = [lathe(soft([(0, .02), (r - .3, .02), (r, .35), (r, h - 5.4), (r - .5, h - 4.2), (1.55, h - 2.4), (1.55, h), (1.3, h), (1.3, h - 2.5), (r - .8, h - 4.4), (r - .28, h - 5.6), (r - .28, .6), (0, .45)], .3), g),
        lathe(soft([(0, .46), (r - .3, .62), (r - .3, h - 5.7), (r - .85, h - 4.5), (1.7, h - 3.4), (0, h - 3.4)], .1), M("#F0788E", .05, Transmission_Weight=.55, IOR=1.34, Subsurface_Weight=.3, Subsurface_Radius=(1, .4, .4), Subsurface_Scale=.6).m)]
    o += [lathe(soft([(1.54, h - .35 - i * .45), (1.68, h - .45 - i * .45), (1.54, h - .55 - i * .45)], .02), g) for i in range(3)]
    def d(p, W, H): p.rectangle((0, 0, W, H * .13), fill="#D9506C"); center(p, W / 2, H * .4, "THC", font("b", H * .27), "#C23A57"); center(p, W / 2, H * .7, "LEMONADE", font("b", H * .165), INK); p.rectangle((0, H * .92, W, H), fill="#F3C64B")
    o.append(wrap(printed("lem", 9.8, 6, d, "#FFFBF2"), r, 5.6, 6, 181)); return prop("bottle", o, (x, y, 0))
def cap(x, y):
    p = plastic("#F3F1EB", .38); r, t = 1.95, 1.9
    o = [lathe(soft([(0, 0), (r - .12, 0), (r, .12), (r, t), (r - .22, t), (r - .22, .28), (0, .25)], .08), p), lathe(soft([(0, .255), (r - .24, .255), (r - .24, .34), (0, .34)], .02), plain("#D8D4C8", .6))]
    o += [box((r * math.cos(a), r * math.sin(a), t / 2 + .05), (.06, .12, t - .35), p, .02, (0, 0, math.degrees(a)), 1) for a in [2 * math.pi * i / 48 for i in range(48)]]
    e = prop("cap", o, (x, y, 0)); e["hollow"] = 1; return e
def make(out):
    table("marble", "#8FA9A0", "soft", 1.05)
    lemonade(-1.6, 1.4); cap(4.6, -2.6)
    camera((0, -56, 22), (1.2, 0, 7.6), 66, 10, (0, -1, 6)); render(out)
if __name__ == "__main__": make(os.path.join(sys.argv[1], "ca-almora-lemonade-seal.jpg"))
