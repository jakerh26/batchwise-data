"""Passed, then failed a random recheck: a retest sheet stamped failed, with the rubber stamp."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *; from photo import _add, _bake
RED, INK, GREY, NAVY, GREEN = "#B3261E", "#1E2226", "#5A6066", "#24425C", "#2C6E49"
def sign(top, a, b, color, w, h, loc, rot=0, big=.15):
    def d(p, W, H): p.rectangle((0, 0, W, H * .32), fill=color); center(p, W / 2, H * .165, top, font("b", H * .14), "#FFFFFF"); center(p, W / 2, H * .52, a, font("s", H * .11), INK); center(p, W / 2, H * .76, b, font("b", H * big), INK)
    return tent_card(printed("sign", w, h, d), w, h, loc, (0, 0, rot))
def stamp(loc, rot):
    """A classic wooden-handled rubber stamp."""
    w_ = wood("#6B3A1C", "#9A5F33", .35, "z", .7, .5)
    return prop("stamp", [box((0, 0, .15), (7.2, 2.6, .3), rubber("#9C2A22"), .06), box((0, 0, .85), (7.4, 2.8, 1.1), w_, .18), lathe(soft([(0, 1.3), (1.0, 1.3), (.75, 2.2), (.62, 3.6), (1.05, 5.2), (1.25, 6.2), (.95, 7.1), (0, 7.4)], .35), w_)], loc, rot)
def make(out):
    table("cloth #51677A", "#51677A", "window", 1.15)
    def d(p, W, H):
        p.text((W * .08, H * .1), "RANDOM RETEST", font=font("b", W * .07), fill=NAVY, anchor="lm"); p.line([(W * .08, H * .165), (W * .92, H * .165)], fill=NAVY, width=7)
        for y, a, b in ((.26, "Sample", "Cannabis flower"), (.35, "First test", "Passed"), (.44, "Yeast and mold", "Too high")): p.text((W * .08, H * y), a, font=font("r", W * .046), fill=GREY, anchor="lm"); p.text((W * .46, H * y), b, font=font("b", W * .05), fill=INK, anchor="lm")
        s = Image.new("RGBA", (int(W * .74), int(H * .2)), (0, 0, 0, 0)); q = ImageDraw.Draw(s); q.rounded_rectangle((8, 8, s.width - 8, s.height - 8), 22, outline=(179, 38, 30, 235), width=15); q.text((s.width / 2, s.height / 2), "FAILED", font=font("b", s.height * .62), fill=(179, 38, 30, 235), anchor="mm"); s = s.rotate(7, expand=True, resample=Image.BICUBIC); p._image.paste(s, (int(W * .11), int(H * .55)), s)
        for i in range(2): p.line([(W * .08, H * (.89 + i * .045)), (W * (.88 - .2 * i), H * (.89 + i * .045))], fill="#D3D5D2", width=6)
    s = sheet(17, 19, printed("rt", 17, 19, d, "#FBFAF6"), .3, .012, 6, .02); prop("sheet", [s], (-3.8, -.6, 0), (0, 0, 5))
    st = stamp((9.6, -3.4, 1.4), (90, 0, 28)); settle(st, spin=.97); jar((9.6, 5.0, 0), None, seed=4, h=6.6, r=2.7, buds=18)
    camera((0, -48, 45), (.8, .3, .8), 60, 10, (0, -1, 0)); render(out)
if __name__ == "__main__": make(os.path.join(sys.argv[1], "ok-sol-terra-flower-november.jpg"))
