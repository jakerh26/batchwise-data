"""Maine advisory: pre-rolls next to what the lab found."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art")); from photo import *
def make(out):
    table("concrete", "#5E7480", "soft")
    def d(p, W, H): p.rectangle((0, 0, W, H * .32), fill="#B3261E"); center(p, W / 2, H * .165, "PATIENT ADVISORY", font("b", H * .125), "#FFFFFF"); center(p, W / 2, H * .53, "Unsafe levels of", font("s", H * .115), "#1E2226"); center(p, W / 2, H * .75, "mold and bacteria", font("b", H * .15), "#1E2226")
    tent_card(printed("adv", 15, 9, d), 15, 9, (5.2, 5.6, 0), (0, 0, -5)); petri_dish((5.4, -3.6, 0), 4.3, 4)
    js = [joint((-9.4 + i * 2.3, -7.4 + (0, .4, -.2)[i], .66), (0, 0, (5, 1, -4)[i]), seed=i + 11) for i in range(3)]; settle(*js, spin=.995)
    camera((0, -56, 40), (-.4, .5, 2.2), 77, 9, (0, -3, 1)); render(out)
if __name__ == "__main__": make(os.path.join(sys.argv[1], "maine-grove-cannabis-advisory.jpg"))
