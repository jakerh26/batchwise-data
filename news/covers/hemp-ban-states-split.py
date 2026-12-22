"""Hemp ban, state by state: the same can on a shop shelf in two states, one keeping its own hemp rules, one enforcing the federal ban."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *
def can(x, y, n):
    """A slim 12 oz drink can: printed body, necked top with a raised rim, bare aluminum ends."""
    h, r = 15.6, 2.88; al = M("#D0D2D4", .3, Metallic=1).m
    def d(p, W, H):
        p.rectangle((0, 0, W, H * .06), fill="#D8E3DC"); p.rectangle((0, H * .06, W, H * .1), fill="#2F6B52")
        center(p, W / 2, H * .21, "HEMP", font("b", H * .115), "#1F4D3A"); center(p, W / 2, H * .325, "THC SELTZER", font("b", H * .062), "#C2612C"); center(p, W / 2, H * .405, "Lime  12 fl oz", font("s", H * .036), "#44544C")
        p.rectangle((0, H * .5, W, H), fill="#2F6B52")
    o = [lathe(soft([(0, .35), (1.9, .35), (2.25, .0), (2.4, .0), (r, .9), (r, h - 1.7), (2.62, h - .75), (2.5, h - .35), (2.62, h - .05), (2.5, h), (2.38, h - .06), (2.34, h - .24), (0, h - .24)], .07), al)]
    o.append(wrap(printed("can" + n, 18.1, 12.7, d, "#EDF2EC", 70), r, .95 + 6.4, 12.7, 359.6, 0, .015))
    dk = M("#8E9194", .4, Metallic=1).m; o += [lathe([(.78, h - .235), (.84, h - .2), (.9, h - .235)], dk, (0, -1.15, 0)), box((0, .25, h - .14), (1.15, 1.9, .1), dk, .045), box((0, .72, h - .085), (.62, .55, .03), M("#3C3F42", .5, Metallic=1).m, .01)]
    return prop("can", o, (x, y, 0), (0, 0, 7 if x < 0 else -9))
def make(out):
    table("oak", "#7F98A5", "window", 1.05)
    for x, n, t, c, a in ((-7.6, "KENTUCKY", "Keeps its own rules", "#2C7A4B", 4), (7.6, "FLORIDA", "Enforcing the ban", "#B3261E", -4)):
        can(x, 3.6, n)
        def d(p, W, H): p.rectangle((0, 0, W, H * .42), fill=c); center(p, W / 2, H * .215, n, font("b", H * .235), "#FFFFFF"); center(p, W / 2, H * .7, t, font("b", H * .185), "#1E2226")
        tent_card(printed("st" + n, 11.4, 5.8, d), 11.4, 5.8, (x, -3.2, 0), (0, 0, a))
    camera((0, -61, 28), (0, 0, 7.4), 61, 9, (0, -1.5, 5)); render(out)
if __name__ == "__main__": make(os.path.join(sys.argv[1], "hemp-ban-states-split.jpg"))
