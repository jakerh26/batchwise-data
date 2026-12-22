"""A four-year follow-up of teens and adults: a questionnaire on a clipboard."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *; from photo import _add, _bake
RED, INK, GREY, NAVY, GREEN = "#B3261E", "#1E2226", "#5A6066", "#24425C", "#2C6E49"
def sign(top, a, b, color, w, h, loc, rot=0, big=.15):
    def d(p, W, H): p.rectangle((0, 0, W, H * .32), fill=color); center(p, W / 2, H * .165, top, font("b", H * .14), "#FFFFFF"); center(p, W / 2, H * .52, a, font("s", H * .11), INK); center(p, W / 2, H * .76, b, font("b", H * big), INK)
    return tent_card(printed("sign", w, h, d), w, h, loc, (0, 0, rot))
def make(out):
    table("#7E9A8C", "#6A8578", "window", 1.15)
    def d(p, W, H):
        p.text((W * .08, H * .075), "CANNABIS STUDY", font=font("b", W * .05), fill=NAVY, anchor="lm"); p.text((W * .08, H * .145), "4-year check-in", font=font("sb", W * .098), fill=INK, anchor="lm"); p.line([(W * .08, H * .195), (W * .92, H * .195)], fill=NAVY, width=6)
        p.text((W * .08, H * .245), "Your age when you joined", font=font("s", W * .045), fill=GREY, anchor="lm")
        for x, t in ((.08, "16 to 17"), (.52, "26 to 29")): p.rectangle((W * x, H * .285, W * x + W * .058, H * .285 + W * .058), outline=INK, width=6); p.text((W * x + W * .085, H * .285 + W * .029), t, font=font("b", W * .06), fill=INK, anchor="lm")
        p.text((W * .08, H * .405), "Days you used cannabis this week", font=font("s", W * .045), fill=GREY, anchor="lm")
        for i in range(8): x = W * (.115 + i * .11); y = H * .46; q = W * .036; p.ellipse((x - q, y - q, x + q, y + q), outline=INK, width=5); center(p, x, y, str(i), font("s", W * .04), INK)
        p.text((W * .08, H * .555), "How have things been?", font=font("s", W * .045), fill=GREY, anchor="lm")
        for i, t in enumerate(("Felt down", "Felt anxious", "Hard to cut back")):
            y = H * (.61 + i * .075); p.text((W * .08, y), t, font=font("b", W * .046), fill=INK, anchor="lm"); p.line([(W * .08, y + H * .037), (W * .92, y + H * .037)], fill="#D5D7D4", width=3)
            for k in range(4): x = W * (.6 + k * .1); q = W * .024; p.ellipse((x - q, y - q, x + q, y + q), outline=INK, width=4)
    clip = [box((0, 0, .2), (20, 27, .4), wood("#6E4A2C", "#8F6640", .5, "y", 1.4), .15, seg=4), box((0, -.7, .47), (17.6, 24, .1), paper("#F2EFE6"), .01, (0, 0, .5), 1)]; s = sheet(17.6, 24, printed("q", 17.6, 24, d, "#FCFBF7", 75), .0, .012, 4, .0); s.location = (0, -.7, .53); clip.append(s); st = metal("#C2C5C9", .2)
    clip += [box((0, 12.0, .78), (9.6, 2.4, .5), st, .2), box((0, 13.0, 1.25), (6.0, 1.3, .7), st, .28), tube([(-4.4, 12.9, 1.1), (-4.4, 13.2, 1.45), (4.4, 13.2, 1.45), (4.4, 12.9, 1.1)], .16, st)]
    prop("clipboard", clip, (-1.6, -1.0, 0), (0, 0, 10)); e = pencil((13.0, -4.0, .6), (0, 0, 8), L=13); settle(e, spin=.98)
    camera((0, -46, 58), (.6, -.6, 0), 58, 9); render(out, allow_crop=("clipboard",), square_skip=())
if __name__ == "__main__": make(os.path.join(sys.argv[1], "teens-adults-four-year-study.jpg"))
