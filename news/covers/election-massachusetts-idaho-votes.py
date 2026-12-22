"""Election results: a wooden ballot box with a ballot in the slot."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *; from photo import _add, _bake
RED, INK, GREY, NAVY, GREEN = "#B3261E", "#1E2226", "#5A6066", "#24425C", "#2C6E49"
def sign(top, a, b, color, w, h, loc, rot=0, big=.15):
    def d(p, W, H): p.rectangle((0, 0, W, H * .32), fill=color); center(p, W / 2, H * .165, top, font("b", H * .14), "#FFFFFF"); center(p, W / 2, H * .52, a, font("s", H * .11), INK); center(p, W / 2, H * .76, b, font("b", H * big), INK)
    return tent_card(printed("sign", w, h, d), w, h, loc, (0, 0, rot))
def ballotbox(x, y):
    w_, d_, h = 13, 10, 10.5; k = wood("#8A6238", "#B58A58", .5, "x", 1.6); o = [box((0, 0, h / 2), (w_, d_, h), k, .18)]
    for s in (-1, 1): o.append(box((0, s * 2.85, h + .35), (w_ + .7, d_ / 2 - .1 - .35 + .02, .7), k, .12))
    for s in (-1, 1): o.append(box((s * (4.0 + 2.85 / 2 + .0), 0, h + .35), (w_ / 2 - 3.9 + .33, 1.2, .69), k, .06))
    o.append(box((0, 0, h + .04), (8.4, 1.1, .06), plain("#0D0B0A", .95), .01))
    def d(p, W, H): center(p, W / 2, H * .5, "BALLOTS", font("b", H * .5), "#F4EFE2")
    q = sheet(8.4, 2.6, printed("bal", 8.4, 2.6, d, "#2B4A78"), 0, .05, wave=0, nx=2, ny=2); q.rotation_euler = (R(90), 0, 0); q.location = (0, -d_ / 2 - .03, h * .48); o.append(q)
    def b(p, W, H):
        for i in range(4): p.line([(W * .12, H * (.2 + i * .13)), (W * (.86 - .14 * (i % 2)), H * (.2 + i * .13))], fill="#9AA0A6", width=7)
        p.rectangle((W * .12, H * .72, W * .22, H * .86), outline=INK, width=6)
    f = sheet(7.4, 6.4, printed("vote", 7.4, 6.4, b, "#FCFBF6"), 0, .04, wave=0, nx=2, ny=2); f.rotation_euler = (R(84), 0, 0); f.location = (0, .05, h + 2.6); o.append(f); return prop("ballot box", o, (x, y, 0), (0, 0, 9))
def make(out):
    table("walnut", "#5B6B7E", "window", 1.2)
    ballotbox(-7.2, 3.6)
    sign("QUESTION 8", "End cannabis sales?", "Voters said NO", "#2B4A78", 13.5, 8.6, (8.6, -1.2, 0), -9, .155)
    camera((0, -64, 31), (.2, 0, 7.0), 54, 10, (0, -1, 5)); render(out)
if __name__ == "__main__": make(os.path.join(sys.argv[1], "election-massachusetts-idaho-votes.jpg"))
