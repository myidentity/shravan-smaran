"""The women who go round the tree, those who sit in the ring, and Krishna with his chariot and horses."""

import math

from book.wash.brush import HAIR, closed, limb, mix, open_line
from book.wash.people import SHADE, SKIN, at, draw, head


# ---- the women of the vow: a nine-yard sari, drawn between the legs and tucked in behind, so that each leg has its own cloth
def walker(sari, border, blouse, old=False, holds="plate", skin=SKIN):
    dark = mix(sari, HAIR, .5)
    legs = [("skin", limb("-6,-24 -10,-12 -15,-3", 5.5, 3.6), skin), ("skin", limb("-15,-2.5 -10,-1.5", 3.6, 3), skin),
        ("skin", limb("7,-22 9,-11 8,-2.5", 5.5, 3.6), skin), ("skin", limb("8,-2 15,-1.2", 3.8, 2.8), skin),
        ("cloth", closed("-9,-52 2,-51 3,-36 -3,-22 -9,-14 -17,-17 -16,-32"), mix(sari, HAIR, .16)),
        ("edge", open_line("-17,-18 -13,-15 -9,-14.5 -5,-19"), border, 2.2),
        ("cloth", closed("-7,-54 9,-54 13,-40 14,-24 12,-15 2,-13 -1,-26 -4,-40"), sari),
        ("edge", open_line("13,-17 8,-14 2,-14"), border, 2.2), # the end that goes between the legs and up the back
            ("edge", open_line("1,-16 -2,-27 -7,-40 -11,-52"), border, 2), ("fold", open_line("4,-51 7,-38 7,-20"), dark,
                .9), ("fold", open_line("0,-51 2,-38 4,-20"), dark, .8), ("fold", open_line("8,-51 11,-38 11,-22"), dark,
                .8), ("fold", open_line("-7,-46 -11,-34 -13,-20"), dark, .8)]
    top = [("skin", limb("1,-82 2,-91", 5, 5), skin), ("cloth", closed("-7,-79 1,-83 7,-78 9,-67 8,-54 -8,-54 -10,-66"),
            blouse), ("cloth", closed("-9,-60 9,-60 11,-49 2,-44 -13,-46"), sari),
        ("cloth", closed("10,-60 5,-72 1,-83 -6,-82 -11,-70 -13,-54 -15,-42 -9,-41 -7,-54 -3,-64 3,-56"), sari),
        ("edge", open_line("10,-60 3,-70 -1,-82"), border, 1.9), ("edge", open_line("-15,-43 -9,-42"), border, 2),
        ("fold", open_line("-7,-78 -9,-64 -11,-48"), dark, .8)]
    if holds == "plate":
        arms = [("skin", limb("2,-76 9,-64 21,-65", 5, 3.4), skin),
            ("cloth", closed("-2,-79 5,-80 9,-70 4,-66 -1,-70"), blouse),
            ("edge", "M13 -67.5Q21 -65.5 30 -68.5", "#c98a2a", 2.8),
            ("edge", "M18 -71l0 .1M22 -71.5l0 .1M26 -71l0 .1", "#cc2b56", 3)]
    elif holds == "pot":
        arms = [("thing", closed("14,-66 18,-72 26,-72 30,-66 28,-58 22,-56 16,-58"), "#c98a2a"),
            ("skin", limb("2,-76 8,-62 21,-60", 5, 3.4), skin), ("cloth", closed("-2,-79 5,-80 9,-70 4,-66 -1,-70"), blouse)]
    elif holds == "stick":
        arms = [("skin", limb("2,-76 7,-63 14,-60", 5, 3.4), skin), ("cloth", closed("-2,-79 5,-80 9,-70 4,-66 -1,-70"), blouse)]
    else:
        arms = [("skin", limb("2,-76 10,-65 16,-76", 5, 3.2), skin),
            ("cloth", closed("-2,-79 5,-80 9,-70 4,-66 -1,-70"), blouse)]
    crown = [at(2.5, -95, .66, head("side", "old" if old else "woman", skin=skin))]
    if old:
        crown += [("cloth",
                "M8 -102C2 -108 -8 -104 -8 -95C-8 -88 -9 -84 -13 -76L-4 -78C-2 -84 -3 -92 0 -97C2 -99 6 -100 8 -102Z", sari),
            ("edge", "M8 -102C2 -99 -1 -95 -2 -88", border, 1.7)]
    if not old:
        return legs + [("at", (0, 0, 1, 1, 0), top + arms + crown)]
    # bent forward from the hip, a stick in her hand
    stick = [("fold", open_line("20,-58 21,-28 24,-1"), "#7a4a35", 2.2)]
    return legs + [("at", (-13, -1, 1, 1, 19), top)] + stick + [("at", (-13, -1, 1, 1, 19), arms + crown)]


def women(args, x, y, s, flip=1, seed=1):
    kw = dict(args)
    build = kw.pop("build", 1)
    return f'<g transform="translate({x} {y}) scale({build} 1)">' + draw(walker(**kw), 0, 0, s, flip, seed=seed) + "</g>"


# ---- seated in the ring
def seat_back(shirt, shawl=None, who="man", skin=SKIN):
    p = [("cloth", closed("-34,-4 -36,-14 -22,-22 0,-24 22,-22 36,-14 34,-4 16,2 -16,2"), "#f4e8cc"),
        ("shade", closed("-34,-4 -30,-9 0,-6 30,-9 34,-4 16,2 -16,2"), SHADE, .4), ("skin", limb("0,-60 0,-70", 8, 8), skin),
        ("cloth", closed("-19,-12 -20,-34 -20,-50 -12,-60 0,-62 12,-60 20,-50 20,-34 19,-12 0,-8"), shirt),
        ("shade", closed("4,-10 8,-34 6,-58 14,-58 20,-48 19,-12"), SHADE, .35),
        ("fold", open_line("-9,-50 -11,-34 -9,-16"), mix(shirt, HAIR, .4), 1),
        ("fold", open_line("3,-20 1,-38 3,-52"), mix(shirt, HAIR, .4), .9)]
    if shawl:
        p += [("cloth", closed("-20,-46 -12,-61 0,-62 10,-60 2,-44 -8,-26 -14,-10 -22,-12 -21,-30"), shawl),
            ("fold", open_line("-4,-56 -12,-40 -17,-18"), mix(shawl, HAIR, .4), 1)]
    return p + [at(0, -80, .98, head("back", who, skin=skin))]


def seat_front(shirt, shawl=None, who="man", skin=SKIN, eyes="open", mouth=""):
    p = [("skin", limb("0,-58 0,-68", 8, 8), skin), ("cloth",
            closed("-17,-14 -18,-36 -18,-50 -11,-58 0,-59 11,-58 18,-50 18,-36 17,-14 0,-10"), shirt),
        ("fold", open_line("0,-56 0,-38"), mix(shirt, HAIR, .45), .9),
        ("cloth", closed("-36,-6 -34,-15 -18,-19 0,-14 18,-19 34,-15 36,-6 18,1 -18,1"), "#f4e8cc"),
        ("skin", limb("-12,-3 4,-5 14,-1", 6, 4.5), skin), ("shade", closed("-36,-6 -20,-6 0,-2 20,-6 36,-6 18,2 -18,2"), SHADE,
            .35), ("cloth", limb("-15,-50 -23,-34 -20,-24", 10, 8), shirt),
        ("cloth", limb("15,-50 23,-34 20,-24", 10, 8), shirt), ("skin", limb("-20,-24 -8,-17 -2,-16", 5, 4), skin),
        ("skin", limb("20,-24 8,-17 2,-16", 5, 4), skin)]
    if shawl:
        p += [("cloth", closed("-16,-54 -6,-60 0,-48 10,-26 18,-14 8,-12 -4,-28 -14,-42"), shawl),
            ("fold", open_line("-9,-54 0,-38 11,-18"), mix(shawl, HAIR, .4), 1)]
    return p + [at(0, -78, .96, head("front", who, eyes=eyes, mouth=mouth, skin=skin))]


# ---- Krishna and the horses
def horse(coat="#eef0f6", gear="#c23a4a", lift=True):
    leg = lambda t: ("skin", limb(t, 10, 5), coat)
    hoof = lambda x, y, r=0: ("hair", f"M{x - 3.5} {y - 3}L{x + 3.5} {y - 3}L{x + 5} {y + 2}L{x - 4} {y + 2}Z", "#5a4450")
    far = [leg("34,-42 38,-24 34,-5"), hoof(34, -3), leg("-22,-46 -20,-26 -28,-6"), hoof(-28, -3)]
    near = [("skin", limb("46,-46 64,-36 56,-18", 12, 5), coat), hoof(56, -15),
        ("skin", limb("-26,-50 -38,-28 -34,-5", 15, 5), coat), hoof(-34, -3)] if lift else [leg("44,-44 48,-24 48,-5"),
        hoof(48, -3), ("skin", limb("-26,-50 -30,-28 -38,-5", 15, 5), coat), hoof(-38, -3)]
    body = (
        "M60 -101L64 -109L67 -100C72 -97 75 -90 79 -83C83 -77 87 -73 86 -69C84 -65 79 -65 75 -68"
        "C70 -71 67 -74 64 -75C61 -66 59 -58 55 -49C50 -40 42 -36 30 -35C14 -33 0 -34 -12 -39"
        "C-20 -40 -28 -42 -33 -48C-37 -58 -32 -68 -20 -70C-6 -71 6 -67 18 -69C28 -72 32 -80 40 -89"
        "C46 -96 52 -101 60 -101Z"
    )
    return [("hair", closed("-34,-62 -46,-60 -54,-44 -52,-26 -47,-14 -43,-28 -42,-44 -34,-54"), "#d9d6e4")] + far + [("skin",
            body, coat), ("shade", closed("-33,-48 -12,-46 20,-44 46,-46 56,-52 44,-38 14,-33 -12,-38"), "#6f78b0", .45),
        ("shade", closed("62,-76 52,-66 40,-70 48,-84"), "#6f78b0", .3)] + near + [("hair",
            closed("60,-102 48,-100 34,-86 22,-70 26,-66 34,-74 38,-72 44,-84 50,-84 56,-94"), "#c9c4dc"),
        ("edge", "M71 -96L66 -76M80 -83L74 -70M66 -84L78 -80", gear, 2.2),
        ("edge", open_line("56,-52 44,-60 34,-70"), gear, 3.4), ("edge", open_line("24,-69 20,-52 24,-36"), gear, 3),
        ("edge", "M52 -54l0 .1M46 -59l0 .1M40 -64l0 .1", "#ffc94d", 3.2),
        ("thing", closed("62,-104 56,-110 52,-121 55,-131 61,-122 65,-112 65,-105"), gear), ("ink", "M71 -89l.3 .4", 2.4),
        ("ink", "M82 -72l.2 .3", 1.6)]


def krishna():
    """Seated on the driver's board, looking to the right; both hands at the reins."""
    blue, gold = "#5b83bd", "#f0b030"
    return [("skin", limb("10,-22 30,-20 33,-3", 11, 7), blue), ("skin", limb("33,-3 43,-1", 6, 4), blue),
        ("cloth", closed("-20,-6 -20,-24 -6,-34 14,-32 34,-28 38,-16 33,-8 22,-10 6,-2"), gold),
        ("shade", closed("-20,-6 0,-14 22,-18 38,-16 33,-8 22,-10 6,-2"), "#c2553a", .45),
        ("edge", open_line("38,-22 39,-14 32,-7"), "#c23a4a", 2.2), ("fold", open_line("-8,-28 12,-26 32,-20"), "#a8602a", 1),
        ("fold", open_line("-14,-20 8,-18 28,-13"), "#a8602a", 1),
        ("skin", closed("-14,-26 -16,-46 -14,-62 -4,-70 8,-68 13,-56 10,-40 10,-28"), blue),
        ("cloth", closed("-15,-60 -6,-69 0,-67 6,-50 14,-34 6,-30 -4,-46"), "#e8743a"),
        ("fold", open_line("-8,-64 2,-46 10,-32"), "#a03a2a", 1), ("edge", open_line("-2,-66 6,-58 11,-58"), "#ffe08a", 2),
        ("skin", limb("2,-68 3,-78", 8, 8), blue), ("skin", limb("2,-60 16,-48 36,-56", 8, 5), blue),
        ("skin", limb("-3,-60 12,-42 34,-50", 8.5, 5.5), blue), ("edge", "M2 -55l8 -5M24 -51l3 6", "#ffe08a", 2.4),
        at(5, -88, 1.05, head("side", "krishna", eyes="down", mouth="smile", skin=blue), 1, 4),
        ("thing", "M-7 -95C-3 -103 8 -106 14 -100L13 -96C7 -99 0 -97 -5 -91Z", gold), ("thing", "M1 -101L4 -111L8 -101Z", gold),
        ("fold", open_line("-1,-99 -7,-108 -10,-118"), "#3f7a55", 1.5),
        ("thing", closed("-10,-104 -18,-114 -20,-126 -13,-133 -5,-127 -3,-115"), "#4f9a6a"),
        ("fold", "M-10 -108L-16 -115M-9 -108L-5 -116M-11 -110L-18 -121", "#2f6a5a", .9),
        ("edge", "M-12.5 -123l0 .1", "#e0a030", 9), ("edge", "M-12.5 -122.5l0 .1", "#3f8fb0", 6),
        ("edge", "M-12.5 -122l0 .1", "#2b2a7a", 3.2)]


def chariot():
    gold, wood = "#e0a030", "#a8463a"
    spokes = "".join(f"M0 0L{math.cos(a) * 27:.1f} {math.sin(a) * 27:.1f}" for a in [i * math.tau / 8 + .2 for i in range(8)])
    return ([("thing", "M-64 -34C-72 -52 -76 -78 -70 -98C-62 -96 -56 -84 -50 -68L6 -66L30 -62L36 -34Z", wood),
            ("shade", "M-64 -34C-70 -46 -74 -60 -74 -70C-50 -52 0 -48 34 -48L36 -34Z", HAIR, .4),
            ("edge", open_line("-71,-97 -62,-88 -50,-67 6,-65 32,-61"), gold, 3.4), ("edge", "M-64 -36L36 -36", gold, 3.4),
            ("fold", "M-44 -52l0 .1M-28 -51l0 .1M-12 -50l0 .1M4 -49l0 .1M20 -48l0 .1", "#ffd97a", 5)],
        [("fold", "M30 -40L112 -52", "#7a4a35", 4.5), ("thing",
                "M31 -31A31 31 0 1 1 -31 -31A31 31 0 1 1 31 -31ZM24 -31A24 24 0 1 0 -24 -31A24 24 0 1 0 24 -31Z", gold),
            ("at", (0, -31, 1, 1, 0), [("fold", spokes, "#a8602a", 3),
                    ("thing", "M7 0A7 7 0 1 1 -7 0A7 7 0 1 1 7 0Z", "#c23a4a")])])
