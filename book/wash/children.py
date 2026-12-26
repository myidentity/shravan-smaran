"""Shyam: a short white shirt, a dhoti to the knee with its pleats and its red line, the tuft of hair. And the children who laugh at him."""

from book.wash.brush import closed, limb, open_line
from book.wash.people import SHADE, at, head

SHIRT, DHOTI, HEM = "#fff3dc", "#f0dcb4", "#b8433f"
BOY = "#9a6038"


def boy_side(bent=10, arm="down", mouth="sad", eyes="down"):
    """Standing, seen from the side, looking to the right."""
    p = [("skin", limb("-4,-30 -5,-14 -6,-3", 8, 5.5), BOY), ("skin", limb("-6,-2.5 2,-1.2", 5, 3.5), BOY),
        ("skin", limb("4,-30 4,-14 3,-3", 8, 5.5), BOY), ("skin", limb("3,-2.5 12,-1.2", 5, 3.5), BOY),
        ("cloth", closed("-11,-51 9,-51 13,-38 14,-20 8,-13 -4,-13 -13,-18 -15,-36"), DHOTI),
        ("shade", closed("-11,-50 -4,-49 -6,-34 -5,-14 -13,-18 -15,-36"), SHADE, .4),
        ("edge", open_line("-13,-19 -4,-14 7,-14 14,-20"), HEM, 1.5), ("edge", open_line("5,-50 9,-36 3,-24 0,-15"), HEM, 1.3),
        ("fold", open_line("9,-46 11,-34 11,-18"), "#a98a70", 1), ("fold", open_line("0,-48 2,-36 -2,-18"), "#a98a70", .9),
        ("fold", open_line("-6,-46 -9,-34 -8,-18"), "#a98a70", .9)]
    up = [("skin", limb("0,-78 2,-88", 7, 6.5), BOY), ("cloth",
            closed("-10,-46 -11,-62 -9,-76 -2,-82 6,-79 10,-66 10,-46 0,-43"), SHIRT),
        ("shade", closed("-10,-46 -11,-62 -9,-76 -4,-81 -5,-60 -3,-44"), SHADE, .35)]
    up += [("skin", limb("0,-70 2,-56 9,-44", 6, 4.5), BOY), ("cloth", closed("-5,-76 4,-77 7,-66 4,-60 -4,-62"), SHIRT),
        ("fold", open_line("4,-60 -4,-62"), "#b39aa6", 1)] if arm == "down" else [("skin", limb("0,-70 8,-62 18,-66", 6, 4.5),
            BOY), ("cloth", closed("-5,-76 4,-77 8,-68 4,-61 -4,-63"), SHIRT)]
    return p + up + [at(4, -95 + bent * .2, 1, head("side", "boy", eyes=eyes, mouth=mouth, skin=BOY), 1, bent)]


def boy_ashamed():
    """Standing, his back bent and his head low; both hands hold the hem of his shirt."""
    legs = [("skin", limb("5,-30 6,-14 7,-3", 8, 5.5), BOY), ("skin", limb("7,-2.5 16,-1.2", 5, 3.5), BOY),
        ("skin", limb("-5,-30 -4,-14 -4,-3", 8, 5.5), BOY), ("skin", limb("-4,-2.5 5,-1", 5, 3.5), BOY),
        ("cloth", closed("-12,-51 8,-51 14,-38 15,-20 9,-13 -3,-13 -13,-18 -16,-36"), DHOTI),
        ("shade", closed("-12,-50 -4,-49 -6,-34 -5,-14 -13,-18 -16,-36"), SHADE, .4),
        ("edge", open_line("-13,-19 -4,-14 8,-14 15,-20"), HEM, 1.5), ("edge", open_line("5,-50 10,-36 4,-24 1,-15"), HEM, 1.3),
        ("fold", open_line("9,-46 12,-34 12,-18"), "#a98a70", 1), ("fold", open_line("-6,-46 -9,-34 -8,-18"), "#a98a70", .9)]
    up = [("skin", limb("5,-76 10,-86", 7, 6.5), BOY),
        ("cloth", closed("-11,-46 -12,-60 -8,-74 1,-81 9,-78 13,-66 13,-54 11,-44 0,-42"), SHIRT),
        ("shade", closed("-11,-46 -12,-60 -8,-74 -2,-79 -5,-60 -3,-43"), SHADE, .35),
        ("fold", open_line("9,-62 6,-54 10,-46"), "#b39aa6", .9), ("skin", limb("7,-68 16,-58 15,-47", 5.5, 4.5), BOY),
        ("skin", limb("0,-68 5,-55 15,-48", 6, 4.5), BOY), ("cloth", closed("-5,-74 4,-76 9,-65 6,-59 -3,-60"), SHIRT),
        ("fold", open_line("6,-59 -3,-60"), "#b39aa6", 1), ("skin", closed("12,-51 17,-51 19,-47 16,-43 12,-45"), BOY)]
    return legs + up + [at(13, -91, 1, head("side", "boy", "down", "sad", BOY), 1, 34)]


def boy_kneeling(hand="48,-56", bent=0, mouth="", eyes="open"):
    """Sitting on his heels, looking to the right."""
    return [("skin", limb("8,-4 -18,-3 -36,-3", 9, 5), BOY),
        ("cloth", closed("-26,-6 -27,-22 -14,-33 8,-34 32,-26 42,-12 36,-2 8,0"), DHOTI),
        ("shade", closed("-26,-6 -10,-12 20,-10 42,-12 36,-2 8,0"), SHADE, .4),
        ("edge", open_line("38,-22 43,-12 38,-3"), HEM, 1.9), ("fold", open_line("-6,-30 14,-26 36,-16"), "#a98a70", 1),
        ("fold", open_line("-12,-24 8,-20 34,-10"), "#a98a70", 1), ("skin", limb("2,-74 5,-86", 8, 8), BOY),
        ("cloth", closed("-16,-26 -17,-48 -14,-68 -4,-77 7,-74 13,-60 13,-40 10,-26"), SHIRT),
        ("shade", closed("-16,-26 -17,-48 -14,-68 -7,-76 -8,-50 -4,-26"), SHADE, .35),
        ("fold", open_line("4,-34 2,-44 5,-54"), "#b39aa6", 1),
        at(8 + bent * .3, -96 + bent * .25, 1.12, head("side", "boy", eyes=eyes, mouth=mouth, skin=BOY), 1, bent),
        ("skin", limb(f"-1,-64 16,-48 {hand}", 8, 5.5), BOY), ("cloth", closed("-9,-70 1,-74 10,-64 8,-54 -2,-52 -8,-60"),
            SHIRT), ("fold", open_line("8,-54 -2,-52"), "#b39aa6", 1)]


def boy_crouching():
    """Down on his haunches, his knees up, something white at his mouth; looking to the right."""
    return [("skin", limb("-14,-4 -10,-2 2,-1.5", 6, 4), BOY), ("skin", limb("10,-22 12,-10 8,-3", 7, 5), BOY),
        ("skin", limb("8,-3 19,-1.5", 5, 3.5), BOY), ("cloth", closed(
                "-22,-8 -20,-22 -8,-28 10,-36 21,-34 20,-24 12,-14 0,-6 -12,-3"), DHOTI),
        ("shade", closed("-22,-8 -8,-14 10,-20 20,-24 12,-14 0,-6 -12,-3"), SHADE, .45),
        ("edge", open_line("21,-33 20,-24 13,-15"), HEM, 1.6), ("fold", open_line("-14,-20 2,-24 16,-32"), "#a98a70", 1),
        ("skin", limb("2,-60 6,-70", 7.5, 7), BOY), ("cloth", closed(
                "-21,-16 -20,-36 -14,-54 -4,-63 6,-61 11,-50 8,-36 0,-24 -10,-14"), SHIRT),
        ("shade", closed("-21,-16 -20,-36 -14,-54 -8,-60 -11,-38 -10,-14"), SHADE, .4),
        at(9, -78, 1.05, head("side", "boy", eyes="open", skin=BOY), 1, 6), ("skin", limb("-1,-52 12,-42 20,-62", 7, 5), BOY),
        ("cloth", closed("-8,-57 1,-61 9,-52 8,-44 -1,-43 -7,-48"), SHIRT),
        ("thing", "M16 -70C20 -76 29 -74 30 -66C29 -61 22 -60 18 -63Z", "#7a4a2c"),
        ("white", "M18.5 -69C22 -73 27 -71.5 28 -67", "#fffdf6", 3),
        ("skin", closed("17,-64 23,-66 26,-62 22,-58 17,-59"), BOY)]


def boy_from_behind():
    """Sitting, his back to us, the tuft of hair on his neck."""
    return [("cloth", closed("-26,-4 -28,-14 -16,-22 0,-24 16,-22 28,-14 26,-4 12,2 -12,2"), DHOTI), ("skin", limb("0,-58 0,-68", 8, 8), BOY),
        ("cloth", closed("-16,-12 -17,-34 -17,-48 -10,-58 0,-60 10,-58 17,-48 17,-34 16,-12 0,-8"), SHIRT),
        ("shade", closed("-16,-12 -17,-34 -17,-48 -10,-57 -8,-34 -7,-10"), SHADE, .35), ("fold", open_line("4,-22 2,-38 5,-52"), "#b39aa6", .9),
        at(0, -78, 1.02, head("back", "boy", skin=BOY))]


def boy_astride():
    """On somebody's shoulders, which are at 0, 0; both hands before him, looking to the right."""
    return [("skin", limb("-2,-6 12,-2 14,22", 7.5, 5), BOY), ("skin", limb("14,22 20,24", 4.6, 3.4), BOY),
        ("cloth", closed("-13,-2 -14,-14 -4,-19 8,-16 16,-6 14,4 4,3 -6,4"), DHOTI), ("edge", open_line("16,-5 15,4 8,4"), HEM, 1.5),
        ("cloth", closed("-10,-12 -12,-30 -9,-44 -1,-50 7,-47 10,-34 9,-13 0,-10"), SHIRT), ("shade",
        closed("-10,-12 -12,-30 -9,-44 -4,-49 -5,-30 -3,-12"), SHADE, .35),
        ("skin", limb("1,-48 3,-57", 7, 6.5), BOY), at(5, -65, .98, head("side", "boy", eyes="open", mouth="smile", skin=BOY)),
        ("skin", limb("0,-40 10,-28 17,-17", 6, 4.4), BOY), ("cloth", closed("-5,-46 4,-47 9,-37 5,-30 -4,-32"), SHIRT)]


def boy_at_feet():
    """Down on his knees and elbows, his forehead on her feet; the head is at the right."""
    return [("skin", limb("-30,-5 -48,-4 -62,-3", 8, 5), BOY),
        ("cloth", closed("-52,-6 -54,-24 -42,-40 -22,-44 -8,-34 -8,-14 -14,-2 -34,0"), DHOTI),
        ("shade", closed("-52,-6 -40,-12 -20,-10 -8,-14 -14,-2 -34,0"), SHADE, .45),
        ("edge", open_line("-10,-6 -7,-16 -9,-26"), HEM, 1.7), ("fold", open_line("-42,-34 -28,-22 -14,-8"), "#a98a70", 1),
        ("fold", open_line("-32,-38 -20,-26 -11,-16"), "#a98a70", 1),
        ("cloth", closed("-34,-42 -18,-46 2,-42 20,-34 28,-24 20,-14 4,-14 -10,-22 -26,-28"), SHIRT),
        ("shade", closed("-26,-28 -10,-30 10,-24 28,-24 20,-14 4,-14 -10,-22"), SHADE, .4),
        ("fold", open_line("-20,-42 -14,-34 -14,-26"), "#b39aa6", 1),
        at(35, -15, 1.05, head("side", "boy", eyes="shut", skin=BOY), 1, 74), ("skin", limb("16,-22 18,-7 42,-4", 7, 5), BOY),
        ("cloth", closed("8,-30 20,-31 26,-21 21,-14 10,-16"), SHIRT)]


def mocker(shirt, pose, skin, who="boy", slate=True):
    """A child laughing; looking to the right. pose: points, holds (his belly), hands (over the mouth)."""
    p = [("skin", limb("-5,-26 -8,-13 -10,-3", 7, 5), skin), ("skin", limb("-10,-2.5 -3,-1.2", 4.5, 3), skin),
        ("skin", limb("5,-26 8,-13 7,-3", 7, 5), skin), ("skin", limb("7,-2.5 15,-1.2", 4.5, 3), skin),
        ("cloth", closed("-10,-46 8,-46 13,-32 14,-17 7,-11 -4,-12 -14,-16 -14,-34"), "#efe0c0"),
        ("shade", closed("-10,-46 -4,-45 -6,-32 -6,-12 -14,-16 -14,-34"), SHADE, .4),
        ("fold", open_line("2,-44 4,-32 1,-14"), "#a98a70", 1), ("fold", open_line("6,-44 9,-32 9,-14"), "#a98a70", .9),
        ("edge", open_line("-14,-17 -4,-13 7,-12 14,-18"), "#8a5a8a", 1.3)]
    up = [("skin", limb("0,-72 1,-82", 6.5, 6), skin), ("cloth",
            closed("-10,-42 -11,-58 -9,-70 0,-76 8,-71 10,-58 9,-42 0,-40"), shirt),
        ("shade", closed("-10,-42 -11,-58 -9,-70 -4,-74 -5,-56 -3,-41"), SHADE, .35),
        at(4, -89, 1, head("side", who, eyes="shut", mouth="laugh", skin=skin), 1, -10)]
    if pose == "points":
        up += [("skin", limb("0,-65 16,-64 32,-69", 6, 3), skin), ("cloth", closed("-5,-71 6,-71 11,-65 8,-59 -4,-58"), shirt)]
    elif pose == "holds":
        up += [("skin", limb("0,-65 6,-54 -1,-48", 6, 4.5), skin), ("cloth", closed("-6,-70 4,-71 9,-60 3,-55 -5,-58"), shirt)]
    else:
        up += [("skin", limb("0,-65 12,-62 13,-80", 6, 4.5), skin),
            ("cloth", closed("-6,-70 4,-71 10,-62 3,-56 -5,-58"), shirt)]
    if slate and pose == "points":
        up += [("skin", limb("-3,-64 -14,-54 -11,-44", 6, 4.5), skin), ("thing", "M-22 -52L-6 -55L-4 -40L-20 -37Z", "#8a5a3a"),
            ("fold", "M-18 -49L-9 -51L-7.5 -43L-16.5 -41Z", "#4a4458", 3.5)]
    return p + [("at", (-3, 0, 1, 1, -5 if pose == "points" else 7), up)]
