"""Who else is in the boat: Shyam's aunt, the women on the benches, the servant, and the two little ones. His mother's has a yellow cap, the
aunt's a red one, so that nobody takes one for the other."""

from book.wash.brush import HAIR, closed, limb, mix, open_line
from book.wash.others import seat_front
from book.wash.people import SHADE, SKIN, at, head

AUNT = dict(sari="#8a5a9a", border="#d9a13a", blouse="#3f6a8a")
AUNT_SKIN = "#9a6038"
CHILD = "#a5673d"
OURS = dict(cap="#e6b13a", band="#b8433f", shirt="#f3e2b4")  # his mother's own
HERS = dict(cap="#c8433f", band="#f0c86a", shirt="#cfe0d6")  # the aunt's


def veil(c=AUNT):
    """The end of the sari drawn over the head, in the measure of a head from the side."""
    dark = mix(c["sari"], HAIR, .5)
    return [("cloth", closed("8,-9.5 3,-15 -7,-16 -15,-10 -18.5,0 -18,12 -12,20 -5,17 -3.5,9 -5.5,2 -3.5,-4 2,-7.5"), c["sari"]),
        ("edge", open_line("8.4,-9.4 2.4,-7 -3.2,-3.4 -5,3 -3.2,10 -4.6,17"), c["border"], 2),
        ("fold", open_line("-6,-13 -13,-6 -14,8"), dark, .8)]


def small_face(who, mood="calm"):
    """The face of a child of one, from the front; the chin is at 0, 10. `mood`: calm or cries."""
    p = [("skin", closed("-10,1 -9,-6 -5,-11 0,-12 5,-11 9,-6 10,1 8,7 4,10.5 0,11.2 -4,10.5 -8,7"), CHILD),
        ("cloth", closed("-10.8,2 -11,-6 -7,-12.5 0,-14.6 7,-12.5 11,-6 10.8,2 8.6,-2 6,-6 0,-7.6 -6,-6 -8.6,-2"), who["cap"]),
        ("edge", open_line("-9.6,1.4 -8.2,-2.4 -5.6,-6 0,-7.4 5.6,-6 8.2,-2.4 9.6,1.4"), who["band"], 1.5)]
    if mood == "cries":
        return p + [("ink", "M-7.2 -.6L-3 .8L-7 2M7.2 -.6L3 .8L7 2", 1), ("thing", closed("-4.6,5 0,2.8 4.6,5 3.6,9 0,10 -3.6,9"), "#7a2434"),
            ("edge", open_line("-2.4,8.6 0,7.8 2.4,8.6"), "#d97a7a", 1.4), ("edge", "M-6.6 4.6l-.5 2.2M6.6 4.6l.5 2.2", "#7fb0dc", 1.7)]
    return p + [("ink", "M-4.4 .8l0 .3M4.4 .8l0 .3", 2.3), ("ink", "M-1.8 6.2q1.8 1.2 3.6 0", 1), ("ink", "M-.7 3.4q.7 .7 1.4 0", .8)]


def little_one(who, mood="calm", arms="down"):
    """Sitting in somebody's lap, seen from the front; the seat is at 0, 0. `arms`: down, or up when it cries."""
    left, right = ("-7,-20 -17,-24 -21,-35", "7,-20 17,-25 20,-36") if arms == "up" else ("-7,-20 -12,-13 -6,-7", "7,-20 12,-13 6,-7")
    return [("skin", limb("-5,-3 -13,1 -19,5", 6.5, 5), CHILD), ("skin", limb("5,-3 13,1 18,6", 6.5, 5), CHILD),
        ("cloth", closed("-11,1 -11,-12 -8,-23 0,-26 8,-23 11,-12 11,1 0,4"), who["shirt"]),
        ("shade", closed("-11,1 -11,-12 -8,-22 -5,-10 -4,3"), SHADE, .35), ("edge", open_line("-10,0 0,3 10,0"), who["band"], 1.4),
        ("skin", limb(left, 5.2, 4), CHILD), ("skin", limb(right, 5.2, 4), CHILD), at(0, -34, 1.08, small_face(who, mood), 1,
        -6 if mood == "cries" else 4)]


def woman_front(sari, border, blouse, eyes="down", mouth="", skin=SKIN, covered=False):
    """On a bench, seen from the front down to her knees."""
    dark = mix(sari, HAIR, .5)
    p = [("skin", limb("0,-58 0,-68", 8, 8), skin), ("cloth", closed("-17,-12 -17,-36 -18,-50 -11,-58 0,-59 11,-58 18,-50 17,-36 17,-12 0,-8"),
        blouse),
        ("cloth", closed("-32,-6 -31,-17 -18,-21 0,-17 18,-21 31,-17 32,-6 16,1 -16,1"), sari),
        ("cloth", closed("-17,-14 -17,-32 -6,-42 6,-54 12,-60 18,-54 20,-38 19,-14 0,-11"), sari), ("edge", open_line("-17,-32 -6,-42 6,-54 11,-60"),
            border, 2.2),
        ("fold", open_line("16,-52 8,-34 -6,-16"), dark, .9), ("fold", open_line("18,-40 12,-26 4,-14"), dark, .8),
        ("skin", limb("-17,-44 -20,-28 -6,-17", 6.5, 4.5), skin), ("skin", limb("19,-42 21,-28 6,-16", 6, 4.5), skin)]
    crown = head("front", "woman", eyes, mouth, skin)
    if covered:
        crown = [("cloth", closed("-13,12 -14,-4 -9,-14 0,-17 9,-14 14,-4 13,12 0,15"), sari)] + crown[1:] + [
            ("cloth", closed("-12,8 -14,-4 -9,-14 0,-17 9,-14 14,-4 12,8 9.6,0 7,-7 0,-10.5 -7,-7 -9.6,0"), sari), ("edge",
                open_line("-11,7 -9.6,0 -7,-7 0,-10.5 7,-7 9.6,0 11,7"), border, 1.6)]
    return p + [at(0, -78, .96, crown)]


def servant():
    """The man of the house who holds her own child for her; seen from the front."""
    turban = [("cloth", closed("-11.5,-3 -12,-11 -5,-16.5 5,-16.5 12,-11 11.5,-3 0,-6.5"), "#d98a3a"), ("fold", open_line("-10,-8 0,-12 10,-8"),
        "#8a4a2a", .9),
        ("fold", open_line("-7,-13 2,-9 11,-6"), "#8a4a2a", .8)]
    man = seat_front("#e6d3b0", None, "moustache", "#8f5634", "down")
    return man + [at(0, -78, .96, turban), at(0, -9, 1.12, little_one(OURS)), ("skin", limb("-21,-26 -17,-14 -5,-12", 6, 4.5), "#8f5634"),
        ("skin", limb("21,-26 17,-14 5,-11", 6, 4.5), "#8f5634")]
