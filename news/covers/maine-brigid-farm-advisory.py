"""Maine advisory: a jar of flower next to how far over the yeast and mold limit it tested."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *
RED, INK, GREY = "#B3261E", "#1E2226", "#5A6066"
def make(out):
    table("ash", "#8A9A92", "window", 1.0)
    def l(p, W, H): p.rectangle((0, 0, W, H * .2), fill="#3F5B4C"); center(p, W / 2, H * .5, "CANNABIS", font("b", H * .17), INK); center(p, W / 2, H * .74, "FLOWER", font("s", H * .14), GREY)
    j = jar((9.4, .6, 0), None, 34, 9.3, 3.7, seed=8); lab = wrap(printed("jar", 11.6, 5.9, l), 3.7, 3.3, 5.9, 180, -8); lab.parent = j      # tall label: only the top of the flower shows
    def d(p, W, H):
        x0, full = W * .07, W * .86; p.text((x0, H * .13), "Yeast and mold per gram", font=font("b", H * .1), fill=INK, anchor="lm")
        p.line([(x0, H * .235), (W * .93, H * .235)], fill="#B8B2A2", width=5)
        p.text((x0, H * .34), "Adult-use limit: 10,000", font=font("s", H * .1), fill=GREY, anchor="lm"); p.rectangle((x0, H * .42, x0 + full * 10 / 47, H * .53), fill="#7B8288")
        p.text((x0, H * .67), "This flower: 47,000", font=font("b", H * .12), fill=RED, anchor="lm"); p.rectangle((x0, H * .77, x0 + full, H * .88), fill=RED)
    tent_card(printed("bars", 16.5, 11.5, d, "#FAF8F2"), 16.5, 11.5, (-4.4, .6, 0), (0, 0, 17))
    camera((0, -58, 33), (1.0, 0, 4.6), 72, 10, (0, -1, 5)); render(out)
if __name__ == "__main__": make(os.path.join(sys.argv[1], "maine-brigid-farm-advisory.jpg"))
