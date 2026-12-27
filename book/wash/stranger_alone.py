"""The stranger as he was when he lived in the palace, on his feet and alone: seen from behind, and laughing. The feet are at 0, 0, as everywhere
(`people.py`). His short coat, his trousers and his moustache are those of `travellers.py`."""

from book.wash.brush import HAIR, closed, limb, mix, open_line
from book.wash.people import at, head
from book.wash.travellers import COAT, TROUSERS, YOUNG, sun_hat

SHOE = "#5a3a30"


def legs(cloth=TROUSERS):
    dark = mix(cloth, HAIR, .45)
    return [("hair", closed("-13,-5 -5,-5 -4,2 -14,2"), SHOE), ("hair", closed("4,-5 12,-5 14,2 4,2"), SHOE), ("cloth", limb("-6,-48 -8,-26 -8,-4", 13, 9), cloth),
        ("cloth", limb("6,-48 8,-26 8,-4", 13, 9), cloth), ("fold", open_line("0,-44 0,-34"), dark, 1), ("fold", open_line("-6,-40 -7,-22 -7,-8"), dark, .8)]


def from_behind(coat=COAT):
    """He stands and listens; his hat is still on his head, his arms hang down."""
    dark = mix(coat, HAIR, .5)
    return legs() + [("skin", limb("0,-80 0,-90", 8, 8), YOUNG), ("cloth", limb("-13,-76 -18,-60 -17,-46", 8.4, 6.6), coat), ("cloth", limb("13,-76 18,-60 17,-46", 8.4, 6.6), coat),
        ("skin", limb("-17,-46 -16,-40", 5, 4), YOUNG), ("skin", limb("17,-46 16,-40", 5, 4), YOUNG),
        ("cloth", closed("-14,-42 -13,-60 -15,-76 -8,-83 0,-85 8,-83 15,-76 13,-60 14,-42 0,-39"), coat), ("shade", closed("4,-41 5,-62 6,-82 15,-76 13,-60 14,-42"), HAIR, .28),
        ("fold", open_line("0,-83 0,-62 0,-41"), dark, .9), at(0, -98, .96, head("back", "man", skin=YOUNG)), at(0, -106, .92, sun_hat())]


def laughing(coat=COAT):
    """From the front, his head thrown back, his hat in one hand, the other at his side."""
    dark = mix(coat, HAIR, .5)
    lip = [("hair", closed("-5.4,4.6 -2.4,2.8 0,4 2.4,2.8 5.4,4.6 2.6,5.6 0,5 -2.6,5.6"), HAIR), ("skin", closed("-3.6,6 0,5.4 3.6,6 2.6,10 0,11 -2.6,10"), "#7a2f3a"),
        ("edge", "M-2.6 6.6L2.6 6.6", "#fdf6e8", 1.4)]
    face = head("front", "man", "down", "open", YOUNG)
    return legs() + [("skin", limb("0,-80 0,-91", 8, 8), YOUNG),
        ("cloth", closed("-14,-42 -13,-60 -15,-76 -8,-83 0,-84 8,-83 15,-76 13,-60 14,-42 0,-39"), coat), ("shade", closed("5,-41 6,-62 6,-82 15,-76 13,-60 14,-42"), HAIR, .28),
        ("cloth", closed("-5,-84 0,-70 5,-84 2,-86 -2,-86"), "#fdf6e8"), ("fold", open_line("0,-70 0,-56 0,-41"), dark, 1), ("edge", "M2.6 -64l0 .1M2.6 -56l0 .1M2.6 -48l0 .1", "#ffd97a", 2),
        ("cloth", limb("13,-77 22,-64 15,-52", 8.6, 7), coat), ("skin", limb("15,-52 9,-49", 5, 4.6), YOUNG),
        ("cloth", limb("-13,-77 -22,-62 -24,-48", 8.6, 7), coat), ("skin", limb("-24,-48 -24,-41", 5, 4.6), YOUNG), at(-27, -36, .92, sun_hat(), 1, 18),
        at(0, -99, 1, face + lip, 1, -9)]
