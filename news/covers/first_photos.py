"""Covers for the first 13 stories. usage: python covers/first_photos.py OUT_DIR [id ...]"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *
RED, INK, GREY = "#B3261E", "#1E2226", "#6B7075"


def ok_recall(out):
    table("concrete", "#4C5A60", "window")
    js = [joint((-5.4 + i * 1.55, -4.6 + (.35, -.25, .1, -.4, .2)[i], .62), (0, 0, (2, -1.5, 1, -2.5, 3)[i]), seed=i + 1) for i in range(5)]
    def d(p, W, H): p.rectangle((0, H * .26, W, H * .62), fill=RED); center(p, W / 2, H * .44, "RECALLED", font("b", W * .155), "#FFFFFF"); center(p, W / 2, H * .73, "Do not use", font("s", W * .105), INK); center(p, W / 2, H * .86, "Check your batch", font("r", W * .08), GREY)
    settle(*js, spin=.995); tag(printed("tag", 6.2, 8.2, d), 6.2, 8.2, (6.6, -1.6, 0), (0, 0, -4))
    camera((0, -42, 35), (.6, .4, 0), 82, 7); render(out)


def or_recall(out):
    table("slate", "#59656B", "soft")
    def c(word, sub, col):
        def d(p, W, H): p.rectangle((0, 0, W, H * .2), fill=col); center(p, W / 2, H * .1, sub, font("s", H * .085), "#FFFFFF"); center(p, W / 2, H * .76, word, font("b", H * .3), col)
        return d
    for x, a, w, s, col in ((-5.2, 3, "PASS", "FIRST TEST", "#2C6E49"), (5.0, -3, "FAIL", "SECOND TEST", RED)):
        k = sheet(8.6, 9.4, printed(w, 8.6, 9.4, c(w, s, col)), .06, .05, 3 if x < 0 else 5, .03); prop("card", [k], (x, 0, 0), (0, 0, a))
    a = cartridge((-7.9, 1.1, .66), (0, 90, 5)); b = cartridge((2.3, .9, .66), (0, 90, -5)); settle(a, b, spin=.995); camera((0, -36, 33), (0, -.1, 0), 80, 8); render(out)


def hemp_ban(out):
    table("ash", "#8FA39B", "soft")
    def lab(p, W, H): p.rectangle((0, 0, W, H), fill="#2F5D50"); p.rectangle((0, H * .1, W, H * .16), fill="#F0B94A"); center(p, W / 2, H * .33, "HEMP", font("b", W * .23), "#FFF6E3"); center(p, W / 2, H * .455, "THC GUMMIES", font("b", W * .105), "#F0B94A"); center(p, W / 2, H * .86, "20 PIECES", font("s", W * .06), "#FFF6E3")
    def sign(p, W, H): p.rectangle((0, 0, W, H * .3), fill=RED); center(p, W / 2, H * .155, "NOTICE", font("b", H * .17), "#FFFFFF"); center(p, W / 2, H * .5, "No longer sold", font("b", H * .15), INK); center(p, W / 2, H * .72, "as of Dec 11", font("s", H * .125), INK)
    pouch(printed("pouch", 11, 15, lab), (-6.6, 3, 0), (0, 0, 9)); tent_card(printed("sign", 13, 9.6, sign), 13, 9.6, (7.2, 3.2, 0), (0, 0, -7))
    gs = [gummy((x, y, z), c, (0, 0, a), seed=i + 1) for i, (x, y, z, c, a) in enumerate(((-6, -4, .8, "red", 20), (-3.4, -4.9, .8, "yellow", 50), (-1.4, -3.4, .8, "green", 10), (-3.9, -2.8, .8, "orange", 70), (-3.7, -3.9, 2.6, "purple", 30), (1.6, -5.2, .8, "red", 62)))]
    settle(*gs); loose_sugar(140, (9, 3), (-3, -4.6)); camera((0, -70, 24), (.2, 0, 6.9), 76, 8, (0, -1, 5)); render(out, allow_crop=())


def hemp_industry(out):
    table("oak", "#A9A091", "window")
    def lo(p, W, H): center(p, W / 2, H * .27, "CBD", font("b", H * .3), "#38584C"); center(p, W / 2, H * .56, "BODY LOTION", font("s", H * .1), "#38584C"); p.line([(W * .3, H * .7), (W * .7, H * .7)], fill="#38584C", width=5); center(p, W / 2, H * .82, "Unscented", font("r", H * .075), GREY)
    def oi(p, W, H): center(p, W / 2, H * .34, "CBD", font("b", H * .32), "#38584C"); center(p, W / 2, H * .66, "OIL DROPS", font("s", H * .13), "#38584C")
    carton((0, 2, 0), 21, 15, 10, (0, 0, 14)); L = printed("lotion", 9.4, 6.8, lo); D = printed("drops", 6.8, 3.4, oi)
    c, s = math.cos(R(14)), math.sin(R(14))
    for i, (x, y, k) in enumerate(((-6.6, 1.5, 0), (-.4, 2.2, 0), (5.8, 1.6, 0), (-3.4, -3.8, 1), (3.0, -3.9, 1))):
        X, Y = x * c - y * s, 2 + x * s + y * c
        if k: dropper_bottle((X, Y, .36), D, 7.4, 1.9, (0, 0, 6 * i - 20))
        else: pump_bottle((X, Y, .36), L, 13.5, 2.75, rot=(0, 0, (8, -14, -4)[i]))
    pump_bottle((-18.0, -9.5, 0), L, 13.5, 2.75, rot=(0, 0, 14)); dropper_bottle((17.5, -8.5, 0), D, 7.4, 1.9, (0, 0, -8)); camera((0, -98, 51), (-.5, 0, 6.6), 78, 8, (0, -6, 8)); render(out)


def dea(out):
    table("walnut", "#2A3440", "window")
    def d(p, W, H): p.rectangle((W * .08, H * .36, W * .92, H * .86), fill="#F7F4EC", outline=INK, width=6); center(p, W / 2, H * .5, "SCHEDULE I", font("b", H * .17), INK); center(p, W / 2, H * .7, "MARIJUANA", font("s", H * .095), RED)
    folder(printed("folder", 24, 17, d, "#DCC08A", 70), (-3.5, 9.5, 0), (0, 0, 4)); sound_block((1.5, -4.6, 0)); g = gavel((.6, -3.6, 4.4), (-9, 0, 32)); g["concave"] = 1; settle(g, spin=.9)
    camera((0, -62, 47), (1.5, 1.6, 0), 80, 8, (1, -4, 3)); render(out)


def who_smoke(out):
    table("oak", "#5B4A42", "low", turn=60, warm=1)
    ashtray(); j = joint((-1.2, -2.4, 4.2), (6, 0, -42), 10.5, used=.38, seed=4); settle(j)
    random.seed(9); fl = [ball((random.gauss(.6, 1.1), random.gauss(.3, 1.0), .6), random.uniform(.05, .19), plain(random.choice(("#77726D", "#A39E98", "#4B4743")), .95, 1, 20), (1.2, 1, .4), 2) for _ in range(60)]
    for f in fl:
        for v in f.data.vertices: v.co *= random.uniform(.55, 1.25)
    camera((-3, -34, 25), (0, 0, 1.2), 85, 7); render(out)


def stress(out):
    table("oak", "#6C8796", "window")
    def l(t):
        def d(p, W, H): p.rectangle((0, 0, W, H * .16), fill="#2E4A62"); center(p, W / 2, H * .52, t, font("b", W * (.26 if len(t) < 5 else .155)), INK); center(p, W / 2, H * .82, "STUDY SAMPLE", font("s", W * .062), GREY)
        return d
    for x, t, s in ((-5.1, "THC", 1), (5.1, "PLACEBO", 2)): jar((x, 0, 0), printed(t, 9.2, 4.6, l(t)), 30, seed=s, arc=150, lh=4.6)
    camera((0, -62, 20), (0, 0, 4.7), 90, 9, (0, -3, 4)); render(out)


def sex(out):
    table("cloth #3F5A4E", "#8C8474", "window")
    def l(t):
        def d(p, W, H): p.rectangle((W * .05, W * .05, W * .95, H - W * .05), outline="#B9B2A2", width=4); center(p, W / 2, H * .87, t, font("b", W * .125), INK)
        return d
    for i, (x, t, a) in enumerate(((-5.3, "MEN", 2), (5.3, "WOMEN", -2))): prop("card", [sheet(9, 14, printed(t, 9, 14, l(t)), .05, .05, 3 + i, .02)], (x, 0, 0), (0, 0, a))
    js = [joint((-5.0, -3.4, .72), (0, 0, 2), 8.4, seed=7), joint((5.15, -3.4, .72), (0, 0, -2), 8.4, seed=7)]; settle(*js, spin=.995); camera((0, -36, 42), (0, 0, 0), 82, 8); render(out)


def driving(out):
    table("slate", "#7C948C", "window"); k = car_key((3.2, -.9, .1), (0, 0, 38))
    gs = [gummy((x, y, z), c, (r, 0, a), seed=i + 1) for i, (x, y, z, c, r, a) in enumerate(((-5.4, -1.4, 1, "red", 5, 20), (-3.0, -2.6, 1, "green", -6, 55), (-5.0, 1.2, 1, "orange", 3, -15), (-4.4, -.6, 3, "purple", 8, 35)))]
    settle(k, *gs); loose_sugar(150, (7, 4), (-4.3, -1.5)); camera((-1, -41, 28), (-.2, .5, .5), 85, 7); render(out)


def memory(out):
    # the headline as the study itself: it got people high, it didn't make them less stressed
    table("oak", "#5F7480", "window")
    def l(p, W, H): p.rectangle((0, 0, W, H * .2), fill="#2E4A62"); center(p, W / 2, H * .1, "LOW DOSE", font("s", H * .105), "#FFFFFF"); center(p, W / 2, H * .48, "THC", font("b", H * .36), INK); center(p, W / 2, H * .8, "5 mg", font("s", H * .19), INK)
    text = [("Background", "Many people use THC to take the edge off a bad memory. This study tested that idea on a small scale."),
            ("Methods", "Thirty-six occasional users did a stressful mock job interview on camera. A week later they took a capsule with no THC, 5 mg or 10 mg, then watched clips of their own interview."),
            ("Findings", "Both doses made people feel high. Neither one lowered their distress, bad mood or body stress signs while they watched. A week later there was still no difference. People who took 10 mg liked the effects less than people who took placebo."),
            ("Limits", "The groups were small, and the stress was a staged interview, not a real trauma. Nobody in the study had PTSD or an anxiety disorder."),
            ("Meaning", "For people who use small doses of THC to calm upsetting memories, this study found no sign that it helps.")]
    supplement_bottle(printed("low", 8.0, 4.76, l), (-10.2, 3.2, 0))
    study_paper("RESEARCH STUDY", ("Low-dose THC", "and stress"), "36 adults took a placebo, 5 mg or 10 mg", [("Felt high", True), ("Less stressed", False)], text, (4.0, -4.6, 0), (0, 0, -5))
    camera((0, -50, 58), (.1, .9, .6), 81, 11, (1, 0, .5)); render(out, allow_crop=("study",), square_skip=())


def school(out):
    table("oak", "#8A857C", "window"); notebook((0, 1, 0), (0, 0, -7), 24, 21)
    vs = [vape((-5.2, -.8, 1.4), "#D8406B", (0, 0, 24), "#F08A3C"), vape((-.5, .2, 1.4), "#2F8F9D", (0, 0, -8), "#6BCB8B"), vape((3.9, -.6, 1.4), "#5B3FA0", (0, 0, 17), "#C04FA8")]; p = pencil((8.4, -8, 1.6), (0, 0, 8)); settle(*vs, p)
    camera((0, -46, 40), (.4, .2, .8), 82, 8); render(out, allow_crop=("notebook",))


def pesticide(out):
    table("walnut", "#4A4038", "window")
    def d(p, W, H):
        p.rectangle((0, 0, W, H * .13), fill="#24425C"); p.text((W * .07, H * .065), "PRODUCT RECALL NOTICE", font=font("b", W * .056), fill="#FFFFFF", anchor="lm")
        for i, (a, b) in enumerate((("Product", "Cannabis flower"), ("Status", "Recalled"), ("Reason", "Failed for pesticides"), ("Action", "Stop using it"))): y = H * (.24 + i * .115); p.text((W * .07, y), a, font=font("r", W * .042), fill=GREY, anchor="lm"); p.text((W * .29, y), b, font=font("b", W * (.05 if i != 2 else .058)), fill=RED if i == 2 else INK, anchor="lm"); p.line([(W * .07, y + H * .055), (W * .93, y + H * .055)], fill="#D5D0C4", width=3)
        for i in range(6): p.line([(W * .07, H * (.74 + i * .035)), (W * (.93 if i < 5 else .55), H * (.74 + i * .035))], fill="#C9C5BB", width=7)
    prop("notice", [sheet(19, 24, printed("notice", 19, 24, d, ppcm=70), 0, .02, 4, .03)], (-.5, -2, 0), (0, 0, 3)); magnifier((3.7, -1.15, .05), (0, 0, 40), 3.5)
    camera((0, -40, 42), (.8, -.6, 0), 78, 9); render(out, allow_crop=("notice", "magnifier"), square_skip=("magnifier",))


def potency(out):
    table("cloth #5C7486", "#6F7F8A", "soft")
    def l(p, W, H): p.rectangle((0, 0, W, H * .2), fill="#24302B"); center(p, W / 2, H * .1, "FLOWER", font("s", H * .11), "#FFFFFF"); center(p, W / 2, H * .44, "THC", font("s", H * .16), INK); center(p, W / 2, H * .74, "30%", font("b", H * .37), INK)
    def r(p, W, H):
        p.text((W * .08, H * .09), "LAB RESULT", font=font("b", W * .08), fill="#24425C", anchor="lm"); p.line([(W * .08, H * .15), (W * .92, H * .15)], fill="#24425C", width=6); p.text((W * .08, H * .25), "Total THC", font=font("s", W * .065), fill=INK, anchor="lm"); p.text((W * .08, H * .41), "24%", font=font("b", W * .27), fill=RED, anchor="lm")
        for i in range(8): p.line([(W * .08, H * (.58 + i * .045)), (W * .56, H * (.58 + i * .045))], fill="#CBC7BD", width=7); p.line([(W * .72, H * (.58 + i * .045)), (W * .92, H * (.58 + i * .045))], fill="#CBC7BD", width=7)
    jar((-6.2, 1, 0), printed("j", 8.6, 5, l), 30, seed=4, arc=140, lh=5); prop("report", [sheet(13, 16.5, printed("rep", 13, 16.5, r), .25, .02, 6, .05)], (5.6, -1, 0), (0, 0, -6)); pn = pen((10.9, -7, .7), (0, 0, 14)); settle(pn)
    camera((0, -56, 38), (.4, 0, 3.2), 80, 9, (0, -2, 2.5)); render(out, allow_crop=("report", "pen"), square_skip=())


COVERS = {"ok-recall": ok_recall, "or-recall": or_recall, "hemp-ban": hemp_ban, "hemp-industry": hemp_industry, "dea-judge-schedule-i": dea, "who-cannabis-smoke-cancer-rating": who_smoke, "stress-study": stress, "sex-study": sex,
          "driving-study": driving, "memory-study": memory, "school-vapes": school, "guide-pesticide": pesticide, "guide-potency": potency}
if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for i in sys.argv[2:] or COVERS:
        print("==", i, flush=True)
        try: COVERS[i](os.path.join(out, f"{i}.jpg"))
        except SystemExit as e: print(e, flush=True)
        except Exception: import traceback; traceback.print_exc()
