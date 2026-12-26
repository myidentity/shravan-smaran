"""Who is on the pictures of The Hungry Stones: the talker, now and when he was young, his two listeners, the old clerk, the servants. The feet, or
the seat, are at 0, 0, as everywhere (`people.py`)."""

from book.wash.brush import HAIR, closed, limb, mix, open_line
from book.wash.lights import lantern
from book.wash.people import SHADE, at, head

TALKER, YOUNG, CLERK = "#b98058", "#b98058", "#a87850"
PALE = "#f4ecd8"
SERVANTS = (("#c8603f", "#e6d8bc", "#7a4a30"), ("#e0a030", "#d9c9b0", "#8a5236"), ("#a8324a", "#e9dcc4", "#6f4630"), ("#d9c4a0", "#b98a6a",
    "#8f5634"),
    ("#4f7f8a", "#efe2c8", "#7a4a30"))  # turban, coat, skin


def turban(c, view="front"):
    dark = mix(c, HAIR, .45)
    if view == "front":
        return [("cloth", closed("-12,-3 -13.5,-10 -7,-17 4,-18 13,-12 12,-3 0,-6.5"), c), ("fold", open_line("-11,-6 0,-12 9,-15"), dark, .9),
            ("fold", open_line("-8,-14 2,-9 12,-6"), dark, .9)]
    return [("cloth", closed("-13,-1 -14,-11 -5,-18 7,-15 11,-7 4,-6 -5,-3"), c), ("fold", open_line("9,-11 -2,-10 -12,-4"), dark, .9), ("fold",
        open_line("4,-15 -5,-13 -12,-8"), dark, .8)]


def servant_coming_down(which, holds):
    """From the front, one foot a step lower than the other; `holds`: lantern, or a bundle on the head."""
    cap, coat, skin = SERVANTS[which]
    dark = mix(coat, HAIR, .5)
    p = [("skin", limb("7,-26 8,-12 7,-7", 6, 4.4), skin), ("skin", closed("3,-8 11,-8 12,-3 4,-2"), skin), ("skin", limb("-6,-26 -7,-10 -6,0", 6.4,
        4.6),
        skin), ("skin", closed("-11,-2 -2,-2 -1,4 -11,4"), skin),
        ("cloth", closed("-13,-52 13,-52 15,-30 11,-19 1,-26 -4,-13 -13,-16 -15,-34"), PALE), ("shade", closed("2,-50 13,-52 15,-30 11,-19 1,-26"),
            SHADE,
            .5),
        ("fold", open_line("-6,-48 -8,-32 -8,-18"), "#8a7a92", .9), ("skin", limb("0,-80 0,-89", 7, 7), skin),
        ("cloth", closed("-13,-42 -14,-64 -12,-78 0,-82 12,-78 14,-64 13,-42 0,-38"), coat), ("shade", closed("4,-80 12,-78 14,-64 13,-42 5,-39"),
            SHADE, .45),
        ("fold", open_line("0,-80 0,-60 1,-41"), dark, .9), ("cloth", limb("-13,-49 0,-48 13,-49", 6, 6), cap)]
    crown = [at(0, -97, .92, head("front", "moustache", "down", skin=skin) + turban(cap))]
    if holds == "lantern":
        arms = [("cloth", limb("12,-74 18,-62 14,-52", 7, 6), coat), ("skin", limb("14,-52 9,-47", 4.6, 4), skin), ("cloth",
            limb("-12,-74 -21,-64 -24,-56",
            7.4, 6), coat), ("skin", limb("-24,-56 -26,-49", 4.8, 4.2), skin), at(-26, -48, 1.1, [lantern()])]
        return p + crown + arms
    pack = [("cloth", closed("-20,-116 -17,-130 -4,-136 12,-133 20,-122 18,-112 0,-109"), mix(cap, "#7f8fb8", .5)), ("fold",
        open_line("-18,-118 0,-124 18,-119"),
        HAIR, .8), ("fold", open_line("-4,-135 0,-122 -3,-111"), HAIR, .8)]
    arms = [("cloth", limb("-12,-74 -22,-86 -21,-97", 7, 6), coat), ("skin", limb("-21,-97 -16,-110", 4.8, 4), skin), ("cloth",
        limb("12,-74 22,-86 21,-97", 7, 6),
        coat), ("skin", limb("21,-97 16,-110", 4.8, 4), skin)]
    return p + crown + pack + arms


# ---- sitting on a bench or a chair, seen from the side, looking to the right; the feet are 46 under the seat
def lower_half(cloth, shoe, dhoti=False):
    dark = mix(cloth, HAIR, .5)
    if dhoti:  # wide folds to the ankle, a bare shin under them
        return [("skin", limb("36,18 37,36", 6, 5), YOUNG), ("hair", closed("31,37 41,36 53,42 53,46 31,46"), shoe),
            ("cloth", closed("-15,2 -15,-14 -4,-19 24,-19 42,-15 46,-4 47,14 45,28 34,31 27,26 26,8 8,4"), cloth), ("shade",
                closed("-15,2 8,-4 27,-2 28,26 26,8 8,4"), SHADE,
                .5),
            ("fold", open_line("4,-14 28,-12 38,-4 38,24"), dark, .9), ("fold", open_line("0,-9 24,-6 32,2 32,26"), dark, .8)]
    return [("cloth", limb("34,-8 34,14 33,34", 13, 9), mix(cloth, HAIR, .2)), ("hair", closed("27,37 37,36 49,42 49,46 27,46"), shoe), ("cloth",
        limb("-6,-9 20,-10 40,-9", 18, 14), cloth), ("cloth", limb("40,-9 41,14 41,36", 13, 9), cloth), ("hair",
            closed("36,38 46,37 58,42 59,46 36,46"), shoe),
        ("fold", open_line("4,-13 24,-14 40,-12"), dark, .8), ("fold", open_line("43,-6 43,12 42,32"), dark, .8)]


def upper_half(coat, crown, near, far=None, lean=0, skin=TALKER, shawl=None, long_coat=False, sleeve=None):
    """`near` and `far`: where each hand lies, by way of its elbow, "x,y x,y"."""
    dark = mix(coat, HAIR, .5)
    sleeve = sleeve or coat
    def arm(way, shoulder, w):
        elbow, hand = way.split()
        (a, b), (c, d) = (tuple(float(v) for v in p.split(",")) for p in (elbow, hand))
        cuff = f"{a + (c - a) * .78:.1f},{b + (d - b) * .78:.1f}"
        return [("skin", limb(f"{cuff} {hand}", 5, 4.4), skin), ("skin",
            closed(f"{c - 3},{d - 3} {c + 3},{d - 4} {c + 5},{d} {c + 1},{d + 3} {c - 4},{d + 2}"), skin),
            ("cloth", limb(f"{shoulder} {elbow} {cuff}", w, 6.4), sleeve)]
    up = (arm(far, "5,-48", 8) if far else []) + [("skin", limb("0,-54 3,-66", 8.5, 8), skin),
        ("cloth", closed("-14,2 -17,-22 -15,-44 -7,-57 4,-58 11,-50 14,-32 14,-12 14,2 0,5"), coat), ("shade",
            closed("-14,2 -17,-22 -15,-44 -8,-56 -7,-30 -5,3"), HAIR,
            .28),
        ("edge", open_line("0,-58 6,-55 9,-48"), "#fdf6e8", 2.4), ("fold", open_line("9,-48 11,-26 11,0"), dark, .9), ("fold",
            open_line("-4,-22 -8,-14 -13,-10"), dark,
            .8)]
    if shawl:
        up += [("cloth", closed("-16,-6 -18,-30 -13,-54 -2,-61 6,-56 2,-40 0,-20 2,-2 -8,2"), shawl), ("fold", open_line("-4,-56 -8,-34 -7,-4"),
            mix(shawl, HAIR, .4), 1)]
    up += [at(4, -77, 1.02, crown)] + arm(near, "-2,-47", 9.5)
    skirt = [("cloth", closed("-16,0 -14,-12 0,-14 16,-13 34,-12 40,-2 36,8 14,4 -6,8 -16,8"), coat), ("fold", open_line("4,-10 22,-8 34,-3"), dark,
        .9)] if long_coat else []
    return skirt + [("at", (0, 0, 1, 1, lean), up)]


def the_talker(near="16,-30 30,-52", far="18,-34 34,-40", lean=4, mouth="open", eyes="open"):
    """In the train and in the waiting room: half dressed as in Europe, half as in Persia."""
    beard = [("hair", closed("-3,4 2,8 6,7 10,7.4 9.4,11 6,14 0,12.5 -4,8"), "#5a4258"), ("hair", closed("5,4.6 10,4 11.4,6 8,6 5,6.4"), "#5a4258")]
    lips = [("ink", "M10 7.4L7.4 7.8", 1.2)] if mouth else []
    crown = head("side", "man", eyes, "", TALKER) + beard + lips + tall_cap()
    coat = "#3f6a62"
    return lower_half("#e6dccb", "#6a3a2a") + upper_half(coat, crown, near, far, lean, TALKER, None, True) + [
        ("at", (0, 0, 1, 1, lean), [("edge", "M10.5 -44l0 .1M12 -36l0 .1M13 -28l0 .1M13.4 -20l0 .1", "#ffd97a", 2.4)])]


def tall_cap(view="side"):
    """Of black lambskin, a little higher at the back."""
    if view == "front":
        return [("cloth", closed("-10.5,-3.4 -10.5,-14 -8,-21 0,-22.5 8,-21 10.5,-14 10.5,-3.4 0,-6"), "#3f3448"), ("fold",
            "M-6 -18q3 -2 5 .4M1 -14q3 -2 5 .4M-7 -10q3 -2 5 .4",
            "#8a7a92", .9)]
    return [("cloth", closed("-13,-2 -13,-13 -11,-21 -2,-22.5 6,-20 9.4,-13 9.6,-6.4 2,-6 -6,-3"), "#3f3448"), ("fold",
        "M-8 -17q3 -2 5 .4M-1 -13q3 -2 5 .4M-9 -9q3 -2 5 .4",
        "#8a7a92", .9)]


def spectacles(view="side"):
    glass = lambda x, size: f"M{x} -.6a{size} {size} 0 1 0 {2 * size} 0a{size} {size} 0 1 0 {-2 * size} 0"
    return [("ink", glass(3.6, 2.8) + "M3.6 -.6L-4 -1.4" if view == "side" else glass(-7.4, 3.2) + glass(1, 3.2) + "M-1 -1l2 0", .8)]


def first_kinsman(near="12,-30 26,-20", lean=6):
    """He who tells of the journey: a brown coat over his dhoti, a shawl, a moustache."""
    lip = [("hair", closed("4.6,4.8 9.6,4 11.4,6.2 8,6 5,6.6"), HAIR)]
    return lower_half("#f4ecd8", "#4a3040", True) + upper_half("#8a5a48", head("side", "man", "open", "", "#a87048") + lip, near, None, lean,
        "#a87048", "#c9a878")


def second_kinsman(near="16,-32 27,-44", lean=12, eyes="open"):
    """His relative, all ear: a dark blue coat, spectacles."""
    return lower_half("#f4ecd8", "#4a3040", True) + upper_half("#4f5f8a", head("side", "man", eyes, "smile", "#9a6440") + spectacles(), near, None,
        lean, "#9a6440")


# ---- by lamplight and by day
def the_talker_facing_us():
    """Behind the table in the waiting room, one hand raised: he has begun."""
    coat, dark = "#3f6a62", mix("#3f6a62", HAIR, .5)
    beard = [("hair", closed("-8.6,3 -5,5 0,4.4 5,5 8.6,3 7.6,9.6 4,14.6 0,16 -4,14.6 -7.6,9.6"), "#5a4258"), ("skin",
        closed("-3,6.6 0,6 3,6.6 2,9 -2,9"), "#8a3a3a")]
    return [("skin", limb("0,-54 0,-66", 8.5, 8), TALKER), ("cloth", closed("-19,4 -20,-34 -19,-48 -11,-57 0,-59 11,-57 19,-48 20,-34 19,4 0,6"),
        coat),
        ("shade", closed("6,4 9,-34 8,-57 18,-50 20,-34 19,4"), HAIR, .25), ("cloth", closed("-6,-58 0,-46 6,-58 3,-60 -3,-60"), "#fdf6e8"), ("fold",
            open_line("0,-46 0,-20 0,2"), dark,
            1),
        ("edge", "M3 -40l0 .1M3 -30l0 .1M3 -20l0 .1M3 -10l0 .1", "#ffd97a", 2.8), ("cloth", limb("-16,-48 -27,-32 -18,-14", 10.5, 8), coat), ("skin",
            limb("-18,-14 -10,-9", 5.4, 5), TALKER),
        ("cloth", limb("16,-48 31,-40 34,-60", 10.5, 8), coat), ("skin", limb("34,-60 34,-67", 5.4, 5), TALKER), ("skin",
            closed("29,-67 28,-75 31,-79 38,-78 40,-71 38,-66"), TALKER),
        ("skin", limb("32,-77 32,-86", 2.8, 2.4), TALKER), at(0, -77, 1.02, head("front", "man", "open", skin=TALKER) + beard + tall_cap("front"))]


def listener_from_behind(coat, shawl, skin, lean=0):
    """On a chair, his back to us; the chair's back is of cane."""
    dark = mix(coat, HAIR, .5)
    man = [("skin", limb("0,-58 0,-70", 8.5, 8), skin), ("cloth", closed("-19,0 -21,-34 -20,-50 -12,-60 0,-62 12,-60 20,-50 21,-34 19,0 0,3"), coat),
        ("shade", closed("5,0 9,-34 7,-59 16,-55 21,-34 19,0"), HAIR, .28), ("fold", open_line("0,-58 0,-34 0,0"), dark, .9)]
    if shawl:
        man += [("cloth", closed("-20,-4 -22,-32 -20,-52 -8,-62 2,-62 -4,-44 -8,-24 -8,-2"), shawl), ("fold", open_line("-8,-58 -14,-36 -14,-6"),
            mix(shawl, HAIR, .4), 1)]
    cane = "".join(f"M{x} -24L{x} 2" for x in range(-16, 20, 6))
    chair = [("fold", "M-22 -30L-22 40M22 -30L22 40", "#6a4030", 4.4), ("thing", "M-24 -34L24 -34L24 -27L-24 -27Z", "#8a5a40"), ("fold", cane,
        "#c9a070", 1.7), ("thing",
        "M-26 1L26 1L27 9L-27 9Z", "#8a5a40")]
    return [("at", (0, 0, 1, 1, lean), man + [at(0, -80, 1, head("back", "man", skin=skin))])] + chair


def the_old_clerk():
    """On the floor behind his desk, one finger raised: he warns. From the front; he looks to the left."""
    white, dark = "#f3ecdc", "#8a7a92"
    beard = [("hair", closed("-8.8,1 -6,5 0,4 6,5 8.8,1 8.4,10 5,19 0,23 -5,19 -8.4,10"), "#cfc8d6"), ("ink", "M-2.6 7.4q2.6 1.4 5 .2", .9), ("fold",
        open_line("-3,10 -2,16 -1,20"), "#8f8798", .8),
        ("fold", open_line("3,10 2,16 1.4,20"), "#8f8798", .8)]
    cap = [("cloth", closed("-10.5,-4 -9.6,-11.4 0,-14.6 9.6,-11.4 10.5,-4 0,-6.4"), "#fbf3e2")]
    crown = head("front", "elder", "aside", skin=CLERK)[:-1] + beard + cap + spectacles("front")
    return [("cloth", closed("-38,-5 -36,-16 -18,-20 0,-15 18,-20 36,-16 38,-5 18,2 -18,2"), white), ("skin", limb("0,-54 0,-66", 8, 7.6), CLERK),
        ("cloth", closed("-17,-10 -18,-34 -17,-48 -10,-57 0,-58 10,-57 17,-48 18,-34 17,-10 0,-6"), white), ("shade",
            closed("5,-8 8,-34 6,-57 15,-52 18,-34 17,-10"), SHADE, .5),
        ("fold", open_line("0,-56 -1,-34 0,-10"), dark, .9), ("cloth", limb("16,-46 25,-30 14,-18", 10, 8), white), ("skin", limb("14,-18 4,-15", 5,
            4.6), CLERK),
        ("cloth", limb("-15,-46 -29,-38 -33,-56", 10, 7.4), white), ("skin", limb("-33,-56 -34,-63", 5, 4.6), CLERK), ("skin",
            closed("-39,-63 -40,-70 -37,-74 -31,-73 -29,-67 -31,-62"), CLERK),
        ("skin", limb("-36,-72 -37,-82", 2.8, 2.2), CLERK), at(0, -76, 1, crown, 1, 3)]


def sun_hat(view="up"):
    """The white hat of pith the English brought; `down`: it lies on its brim."""
    return [("cloth", closed("-17,1 -9,-2 -8,-9 0,-13 8,-9 9,-2 17,1 0,4"), "#f3e6c8"), ("fold", open_line("-9,-2 0,0 9,-2"), "#8a6a5a", 1.6)]


COAT, TROUSERS = "#8fa6c4", "#d9cfbc"


def the_young_man(near="14,-26 27,-15", far=None, lean=2, eyes="open", mouth=""):
    """The talker as he was when he came to Barich: a short coat, tight trousers, a moustache and no beard yet."""
    lip = [("hair", closed("4.6,4.8 9.6,4 11.6,6 8,6 5,6.6"), HAIR)]
    return lower_half(TROUSERS, "#5a3a30") + upper_half(COAT, head("side", "man", eyes, mouth, YOUNG) + lip, near, far, lean, YOUNG)


def in_the_long_chair():
    """He lies back in it, his legs up, and looks out over the water to the right. The feet of the chair are at 0."""
    lip = [("hair", closed("4.6,4.8 9.6,4 11.6,6 8,6 5,6.6"), HAIR)]
    dark = mix(COAT, HAIR, .5)
    wood = "#8a5236"
    behind = [("fold", "M-30 -20L-44 0M38 -24L48 0", wood, 4.4), ("thing", closed("-70,-84 -63,-88 -20,-24 30,-28 32,-21 -24,-15"), "#d9b47a"),
        ("fold", "M-60 -76L-54 -80M-50 -62L-44 -66M-40 -47L-34 -51M-30 -33L-24 -36",
        "#8a6a4a", .9)]
    man = [("cloth", limb("-10,-30 26,-46 40,-36", 17, 12), mix(TROUSERS, HAIR, .16)), ("cloth", limb("40,-36 62,-37 78,-36", 11, 8), mix(TROUSERS,
        HAIR, .16)), ("skin", limb("-40,-73 -45,-83", 9, 8.4), YOUNG),
        ("cloth", closed("-22,-20 -40,-42 -56,-66 -50,-79 -38,-78 -24,-66 -8,-50 2,-34 -4,-22"), COAT), ("shade",
            closed("-22,-20 -40,-42 -56,-66 -51,-76 -40,-54 -14,-24"), HAIR, .25),
        ("fold", open_line("-32,-72 -14,-50 -2,-30"), dark, .9), ("cloth", limb("-12,-28 24,-40 42,-31", 18, 13), TROUSERS), ("cloth",
            limb("42,-31 62,-31 80,-30", 12, 8.6), TROUSERS), ("hair",
            closed("78,-36 84,-46 89,-45 90,-34 86,-26 78,-26"), "#5a3a30"), ("fold", open_line("0,-36 24,-44 40,-35"), mix(TROUSERS, HAIR, .5), .8),
        at(-46, -94, 1.02, head("side", "man", "open", "", YOUNG) + lip, 1, -10)]
    front = [("fold", "M-52 -46L86 -24", "#a8683f", 5), ("fold", "M-26 -42L-32 0M44 -31L36 0", wood, 4.6), ("cloth", limb("-40,-66 -28,-46 -14,-42",
        10.5, 7.6), COAT), ("skin", limb("-14,-42 -4,-40", 5.4, 4.8), YOUNG),
        ("skin", closed("-6,-43 4,-42 9,-39 6,-36 -5,-37"), YOUNG)]
    return behind + man + front
