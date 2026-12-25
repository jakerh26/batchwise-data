"""Hawaii's blanket pardon: a stack of old record folders, the top one stamped PARDONED, beside a pre-roll."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *
from PIL import Image, ImageDraw
INK, GREY, RED = "#1E2226", "#5B5F63", "#A8231C"
def make(out):
    table("concrete", "#55636B", "window", 1.2)
    def d(p, W, H):
        x0, x1, y0, y1 = W * .1, W * .9, H * .1, H * .56
        p.rectangle((x0, y0, x1, y1), fill="#F7F4EB", outline="#B9A77E", width=4)
        center(p, W / 2, H * .175, "HAWAII CONVICTION RECORDS", font("b", H * .06), GREY)
        center(p, W / 2, H * .315, "Marijuana", font("b", H * .125), INK); center(p, W / 2, H * .44, "possession", font("b", H * .125), INK)
        im = Image.new("L", (int(W * .8), int(H * .3)), 0); q = ImageDraw.Draw(im); w, h = im.size
        q.rounded_rectangle((8, 8, w - 9, h - 9), 26, outline=255, width=16); q.text((w / 2, h / 2), "PARDONED", font=font("b", h * .56), fill=255, anchor="mm")
        import numpy as np                    # uneven ink, like a real rubber stamp
        g = np.random.default_rng(3); up = lambda k: np.asarray(Image.fromarray((g.random((h // k + 1, w // k + 1)) * 255).astype("uint8")).resize((w, h), Image.BICUBIC), float) / 255
        ink = np.clip(.62 + .55 * up(110) - .25 * up(9), .3, 1) * np.where(up(5) + .35 * up(60) < .27, .25, 1)
        im = Image.fromarray((np.asarray(im, float) * ink).astype("uint8")); im = im.rotate(4, expand=True, resample=Image.BICUBIC); p.bitmap((int(W / 2 - im.width / 2), int(H * .77 - im.height / 2)), im, fill=RED)
    c = paper("#D9BC84"); o = []; z = 0; n = 6
    import random; r = random.Random(7)
    for i in range(n):                       # closed folders, each a little out of line, tabs in different places
        dx, dy, t = (0, 0, 0) if i == n - 1 else (r.uniform(-.35, .35), r.uniform(-.3, .3), r.uniform(-1.6, 1.6))
        k = paper(("#D9BC84", "#D2B278", "#DCC28E")[i % 3])
        g = [box((0, .25, z + .05), (26, 18.5, .1), k, .02, seg=1), box(((-8, 0, 8)[i % 3], 9.5 + .7, z + .05), (6.4, 1.6, .1), k, .04, seg=2),
             box((0, -.1, z + .33), (25, 17.2, .46), paper("#F5F3EE"), .03, seg=1)]
        if i < n - 1: g.append(box((0, 0, z + .61), (26, 18, .1), k, .02, seg=1))
        else: s = sheet(26, 18, printed("front", 26, 18, d, "#D9BC84", 70), 0, .05, wave=.0); s.location.z = z + .585; g.append(s); s.data.shade_flat()
        m = Matrix.Translation((dx, dy, 0)) @ Matrix.Rotation(R(t), 4, "Z")
        bpy.context.view_layer.update()
        for a in g: a.matrix_world = m @ a.matrix_world
        o += g; z += .67
    prop("folders", o, (-4.2, 0, 0), (0, 0, 4))
    settle(joint((12.9, -3.4, .66), (0, 0, -16), seed=23), spin=.99)
    camera((0, -56, 47), (-1.0, -.4, 1.6), 67, 11); render(out, square_skip=())
if __name__ == "__main__": make(os.path.join(sys.argv[1], "hawaii-blanket-pardon.jpg"))
