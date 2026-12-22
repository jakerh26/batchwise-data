"""Daily cannabis use passes daily drinking in Canada: a pint of beer and a jar of cannabis, each with its number."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *; from photo import _add, _bake
RED, INK, GREY, NAVY, GREEN = "#B3261E", "#1E2226", "#5A6066", "#24425C", "#2C6E49"
def sign(top, a, b, color, w, h, loc, rot=0, big=.15):
    def d(p, W, H): p.rectangle((0, 0, W, H * .32), fill=color); center(p, W / 2, H * .165, top, font("b", H * .14), "#FFFFFF"); center(p, W / 2, H * .52, a, font("s", H * .11), INK); center(p, W / 2, H * .76, b, font("b", H * big), INK)
    return tent_card(printed("sign", w, h, d), w, h, loc, (0, 0, rot))
def pint(x, y):
    h, r0, r1 = 14.6, 2.9, 4.1; g = clear("#FCFFFE"); f = lambda z: r0 + (r1 - r0) * z / h
    beer = M("#D98A12", .02, Transmission_Weight=.85, IOR=1.33, Subsurface_Weight=.12, Subsurface_Radius=(1, .6, .1), Subsurface_Scale=.6).m; foam = M("#FBF4E2", .8, Subsurface_Weight=.5, Subsurface_Radius=(1, .9, .7), Subsurface_Scale=.15); foam.bump(foam.noise(9, 6), .6, .04)
    o = [lathe(soft([(0, .02), (r0 - .25, .02), (r0, .25), (f(h), h), (f(h) - .14, h + .06), (f(h) - .28, h), (r0 - .22, .95), (0, .85)], .12), g), lathe(soft([(0, .87), (r0 - .26, .97), (f(11.6) - .31, 11.6), (0, 11.6)], .05), beer), lathe(soft([(0, 11.61), (f(11.6) - .31, 11.61), (f(13.4) - .33, 13.3), (f(13.4) - 1.2, 13.75), (0, 13.85)], .25), foam.m)]
    return prop("beer", o, (x, y, 0))
def make(out):
    table("oak", "#4F6A5E", "window", 1.1)
    pint(-6.4, 2.6); jar((6.4, 2.6, 0), None, 34, 10.6, 3.6, seed=6)
    for x, a, b, c in ((-6.4, "DRINK DAILY", "5.2%", "#8A6116"), (6.4, "USE CANNABIS DAILY", "5.7%", GREEN)):
        def d(p, W, H): p.rectangle((0, 0, W, H * .36), fill=c); center(p, W / 2, H * .185, a, font("b", H * (.17 if len(a) < 14 else .135)), "#FFFFFF"); center(p, W / 2, H * .69, b, font("b", H * .42), INK)
        tent_card(printed("ca" + b[2], 10.4, 5.6, d), 10.4, 5.6, (x, -4.2, 0), (0, 0, 3 if x < 0 else -3))
    camera((0, -60, 26), (0, 0, 6.6), 60, 10, (0, -2, 4)); render(out)
if __name__ == "__main__": make(os.path.join(sys.argv[1], "canada-daily-cannabis-alcohol.jpg"))
