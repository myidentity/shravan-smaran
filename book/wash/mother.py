"""Shyam's mother: a green sari with a yellow border, a red blouse, two green glass rings on her arm."""

import math

from book.wash.brush import HAIR, closed, limb, mix, n, open_line, pts
from book.wash.people import at, head

MOTHER = dict(sari="#2f7f80", border="#e0a030", blouse="#8a2f4a")
ARM = "#a4683f"


# ---- the mother
def local(X, Y, x, y, s, flip=1, bend=0):
    """A point of the picture, in the measure of the upper half of someone seated at x, y and bent forward."""
    u, v, a = (X - x) / s / flip - bend * .62, (Y - y) / s, math.radians(-bend)
    return f"{u * math.cos(a) - v * math.sin(a):.1f},{u * math.sin(a) + v * math.cos(a):.1f}"


def bangles(t, w=9):
    """Two green glass rings on the forearm that runs through the last two joints of t."""
    (x0, y0), (x1, y1) = pts(t)[-2:]
    m = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / m, (y1 - y0) / m
    rings = ""
    for k in (.66, .74):
        x, y = x0 + ux * m * k, y0 + uy * m * k
        rings += f"M{n(x - uy * w / 2)} {n(y + ux * w / 2)}L{n(x + uy * w / 2)} {n(y - ux * w / 2)}"
    return "fold", rings, "#2f8f5f", 1.9


def knees_aside(sari, border, dark):
    return [("skin", limb("56,-8 74,-5 84,-6", 8, 5), ARM), ("cloth",
            closed("-44,-4 -50,-24 -40,-44 -14,-52 14,-46 42,-36 64,-22 71,-8 48,1 0,3 -30,2"), sari),
        ("shade", closed("-44,-4 -30,-14 10,-12 50,-16 71,-8 48,1 0,3 -30,2"), HAIR, .3),
        ("edge", open_line("70,-19 73,-10 69,-2"), border, 3), ("edge", open_line("-46,-14 -20,-24 14,-20 40,-8 50,1"), border,
            2.6), ("fold", open_line("-20,-44 10,-38 40,-28 62,-16"), dark, 1.1),
        ("fold", open_line("-30,-36 -4,-34 26,-28 52,-12"), dark, 1), ("fold", open_line("-40,-32 -20,-32 0,-28"), dark, .9)]


def cross_legged(sari, border, dark):
    return [("cloth", closed("-46,-4 -53,-20 -44,-40 -16,-51 12,-47 38,-38 60,-24 67,-11 56,0 14,5 -26,3"), sari),
        ("shade", closed("-46,-4 -34,-13 0,-10 44,-13 67,-11 56,0 14,5 -26,3"), HAIR, .3),
        ("fold", open_line("-22,-44 8,-40 36,-31 57,-17"), dark, 1.1), ("fold", open_line("-34,-34 -8,-34 20,-28 44,-16"), dark, 1),
        ("cloth", closed("60,-15 40,-19 10,-14 -8,-6 -4,2 20,6 50,3 62,-4"), sari), ("fold", open_line("50,-12 26,-9 4,-3"), dark, .9),
        ("skin", closed("-24,-4 -14,-8 0,-6 3,0 -6,4 -20,3"), ARM), ("edge", open_line("1,-10 -4,-5 1,4"), border, 3),
        ("edge", open_line("61,-6 40,3 14,5 -2,3"), border, 2.2)]


def one_knee_up(sari, border, dark):
    return [("skin", limb("44,-8 58,-4 71,-3", 8, 5), ARM),
        ("cloth", closed("-44,-4 -50,-24 -40,-44 -14,-52 12,-46 26,-30 34,-14 48,-6 40,2 0,4 -30,2"), sari),
        ("shade", closed("-44,-4 -30,-14 6,-12 34,-14 48,-6 40,2 0,4 -30,2"), HAIR, .3),
        ("cloth", closed("-6,-50 14,-60 34,-66 44,-60 48,-40 54,-20 57,-8 46,-4 34,-8 30,-26 20,-38 2,-38"), sari),
        ("shade", closed("22,-38 34,-46 44,-34 50,-8 34,-8 30,-26"), HAIR, .25), ("edge", open_line("57,-10 46,-6 34,-10"), border, 3),
        ("edge", open_line("-46,-14 -22,-20 8,-14 30,-3"), border, 2.4), ("fold", open_line("4,-50 22,-57 36,-59"), dark, 1),
        ("fold", open_line("40,-54 42,-36 47,-14"), dark, 1), ("fold", open_line("-38,-32 -20,-32 0,-24 16,-12"), dark, .9)]


SEATS = {"knees aside": knees_aside, "cross-legged": cross_legged, "one knee up": one_knee_up}


def mother_sitting(arm="reach", bend=0, seat="knees aside", c=MOTHER, skin="#a4683f", eyes="down", mouth="smile", hand="48,-68", far=None, veil=()):
    """On her mat, turned to the right. `seat`: how her legs lie. `arm`: reach (to a hand in front of her), weep (the end of her sari at her eyes), down (to `hand`, wherever
    that lies: on a head, in her lap). `far` is where her other hand lies, if it is seen. `veil`: what lies over her head."""
    sari, border, blouse = c["sari"], c["border"], c["blouse"]
    dark = mix(sari, HAIR, .5)
    legs = SEATS[seat](sari, border, dark)
    up = [("skin", limb("-8,-106 -4,-120", 11, 10), skin), ("cloth",
            closed("-34,-42 -36,-70 -31,-96 -18,-108 -4,-107 8,-96 11,-78 6,-60 8,-42 -14,-36"), blouse),
        ("cloth", closed("8,-46 6,-62 -2,-82 -10,-108 -24,-109 -36,-96 -42,-70 -44,-40 -30,-32 -8,-34"), sari),
        ("shade", closed("-24,-109 -36,-96 -42,-70 -44,-40 -30,-32 -30,-60 -26,-90"), HAIR, .3),
        ("edge", open_line("8,-52 0,-76 -9,-107"), border, 3), ("fold", open_line("-20,-104 -18,-76 -8,-44"), dark, 1.1),
        ("fold", open_line("-28,-98 -28,-70 -20,-40"), dark, 1)]
    back = [("skin", limb(f"2,-90 22,-72 {far}", 10, 7.5), skin),
        ("cloth", closed("-4,-102 8,-100 18,-84 14,-74 4,-74 -4,-86"), blouse), bangles(f"22,-72 {far}")] if far else []
    top = [at(-1, -132, 1.42, head("side", "mother", eyes=eyes, mouth=mouth, skin=skin) + list(veil), 1, 8 + bend * .5)]
    sleeve = ("cloth", closed("-20,-104 -9,-106 1,-92 3,-80 -8,-74 -17,-84"), blouse)
    if arm == "reach":
        arms = [("skin", limb(f"-8,-88 14,-64 {hand}", 11, 7.5), skin), sleeve, ("edge", open_line("-8,-75 3,-81"), border, 2),
            bangles(f"14,-64 {hand}")]
    elif arm == "weep":
        # the far arm rests; the near one lifts the end of the sari to the eyes
        arms = [("cloth", closed("4,-118 14,-122 22,-116 24,-100 18,-84 12,-70 4,-72 8,-90 4,-104"), sari),
            ("edge", open_line("22,-116 24,-100 18,-84 12,-70"), border, 2.8),
            ("fold", open_line("12,-116 14,-100 9,-78"), dark, 1), ("skin", limb("-8,-88 14,-78 14,-108", 11, 7.5), skin),
            ("skin", closed("8,-108 10,-117 17,-119 21,-113 19,-105 12,-103"), skin),
            ("ink", "M13 -117L12 -109M17 -117L16 -108", .7), sleeve, ("edge", open_line("-8,-75 3,-81"), border, 2),
            ("fold", "M9 -99L19 -97M9 -96L19 -94", "#2f8f5f", 1.9)]
    else:
        arms = [("skin", limb(f"-8,-88 16,-64 {hand}", 11, 7.5), skin), sleeve, ("edge", open_line("-8,-75 3,-81"), border, 2),
            bangles(f"16,-64 {hand}")]
    return legs + [("at", (0, 0, 1, 1, 0), [("at", (bend * .62, 0, 1, 1, bend), back + up + top + arms)])]


def mother_standing(eyes="down", mouth="", c=MOTHER, skin=ARM):
    """In the doorway, turned a little to the left: she has seen, and says nothing. One hand on the door post."""
    sari, border, blouse = c["sari"], c["border"], c["blouse"]
    dark = mix(sari, HAIR, .5)
    return [("skin", limb("-7,-14 -7,-3 -11,-1", 5, 4), skin), ("skin", limb("7,-14 7,-3 10,-1", 5, 4), skin),
        ("cloth", closed("-14,-58 0,-56 1,-34 0,-13 -8,-8 -16,-13 -18,-36"), sari),
        ("cloth", closed("0,-57 13,-58 18,-36 16,-13 8,-8 0,-13 -1,-34"), sari),
        ("edge", open_line("-16,-14 -8,-9 0,-14 8,-9 16,-14"), border, 2.4),
        ("fold", open_line("-4,-54 -5,-34 -5,-14"), dark, 1), ("fold", open_line("4,-54 5,-34 5,-14"), dark, 1),
        ("fold", open_line("0,-52 0,-34 0,-18"), dark, 1), ("fold", open_line("-11,-52 -13,-34 -12,-16"), dark, .9),
        ("skin", limb("0,-90 0,-98", 7, 7), skin), ("cloth", closed("-13,-58 -14,-76 -11,-88 0,-91 11,-88 14,-76 13,-58 0,-54"),
            blouse), ("cloth", closed("-14,-56 -13,-68 -2,-78 6,-90 13,-88 16,-74 16,-52 10,-48 0,-54"), sari),
        ("edge", open_line("-13,-68 -2,-78 6,-90"), border, 2.2), ("skin", limb("-12,-80 -20,-68 -28,-80", 6, 4.5), skin),
        ("cloth", limb("-10,-85 -15,-76", 9, 8), blouse), ("skin", limb("13,-80 17,-66 6,-60", 6, 4.5), skin),
        at(-1, -104, .92, head("front", "mother", eyes, mouth, skin), 1, 8)]


def mother_from_behind(c=MOTHER, skin=ARM):
    """Sitting, her back to us: the end of her sari over one shoulder, her hair in its knot."""
    sari, border = c["sari"], c["border"]
    dark = mix(sari, HAIR, .5)
    return [("cloth", closed("-32,-4 -34,-16 -20,-24 0,-26 20,-24 34,-16 32,-4 14,2 -14,2"), sari), ("skin", limb("0,-62 0,-74", 8.5, 8), skin),
        ("cloth", closed("-18,-14 -20,-36 -20,-52 -12,-62 0,-64 12,-62 20,-52 20,-36 18,-14 0,-10"), c["blouse"]),
        ("cloth", closed("-19,-14 -21,-36 -20,-54 -12,-63 0,-65 10,-62 8,-46 12,-28 16,-12 0,-8"), sari), ("edge",
        open_line("9,-62 8,-46 12,-28 16,-13"), border, 2.6),
        ("shade", closed("-19,-14 -21,-36 -20,-54 -13,-62 -12,-36 -9,-10"), HAIR, .3), ("fold", open_line("-3,-60 -4,-38 0,-14"), dark, 1), ("fold",
        open_line("4,-58 2,-40 8,-16"), dark, .9),
        at(0, -84, 1.05, head("back", "mother", skin=skin))]
