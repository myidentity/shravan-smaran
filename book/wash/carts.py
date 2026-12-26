"""On the road to the harbour: the bullocks and their covered cart, and who walks beside it."""

import math

from book.wash.boats import headcloth
from book.wash.brush import HAIR, closed, limb, mix, open_line
from book.wash.children import boy_kneeling
from book.wash.mother import mother_sitting
from book.wash.people import SHADE, SKIN, at, head

WHEEL, PLANK, STRAW = "#a8703f", "#8a5236", "#d9b872"


def bullock(coat="#f3efe6", gear="#c23a4a", step=0):
    """White, with a hump and long horns, a bell at its neck; looking to the right. `step` puts its legs otherwise."""
    leg = lambda t: ("skin", limb(t, 9, 4.6), coat)
    hoof = lambda x: ("hair", f"M{x - 3} -4L{x + 3} -4L{x + 5} 1L{x - 4} 1Z", "#5a4450")
    a, b = (("26,-32 20,-18 26,-4", 26), ("36,-34 42,-19 38,-4", 38)) if step else (("26,-32 28,-18 32,-4", 32), ("36,-34 33,-18 27,-4", 27))
    far = [leg(a[0]), hoof(a[1]), leg("-24,-34 -20,-19 -26,-4"), hoof(-26)]
    near = [leg(b[0]), hoof(b[1]), ("skin", limb("-32,-40 -40,-20 -36,-4", 13, 4.8), coat), hoof(-36)]
    body = ("-45,-46 -41,-57 -24,-61 -4,-59 12,-61 20,-71 30,-75 38,-68 46,-62 57,-63 66,-67 73,-62 79,-51 85,-44"
            " 83,-38 76,-37 67,-45 58,-40 48,-31 30,-27 0,-25 -24,-27 -39,-30 -46,-37")
    return [("fold", open_line("-44,-52 -53,-40 -51,-22"), mix(coat, HAIR, .3), 2), ("hair", closed("-53,-24 -49,-24 -48,-14 -51,-10 -54,-15"),
        "#6a5a6a"),
        ("fold", open_line("71,-66 78,-77 77,-91"), "#8a7480", 3.4)] + far + [("skin", closed(body), coat),
        ("skin", closed("44,-46 58,-44 56,-32 48,-24 40,-27"), coat), ("shade",
        closed("-44,-42 -20,-38 14,-38 44,-40 56,-34 46,-27 20,-26 -24,-27 -42,-32"), "#7a78a8", .42),
        ("shade", closed("16,-68 28,-74 36,-66 26,-60"), "#7a78a8", .3)] + near + [("fold", open_line("66,-66 68,-79 63,-92"), "#6f5a66", 3.8),
        ("skin", closed("62,-62 53,-65 49,-60 57,-56"), mix(coat, "#d99a86", .3)), ("ink", "M73 -55l.4 .4", 2.6), ("ink", "M82 -42l.2 .3", 1.6),
        ("edge", open_line("66,-66 71,-56 79,-46"), gear, 1.8), ("edge", open_line("45,-63 50,-48 49,-33"), gear, 3), ("edge", "M49 -30l0 .1",
        "#e0a030", 7.5),
        ("ink", "M49 -28l0 .3", 1.8)]


def wheel(size=27):
    """Of plain wood, eight spokes; its middle is at 0, 0."""
    a, b = size + 4, size - 3
    ring = f"M{a} 0A{a} {a} 0 1 1 {-a} 0A{a} {a} 0 1 1 {a} 0ZM{b} 0A{b} {b} 0 1 0 {-b} 0A{b} {b} 0 1 0 {b} 0Z"
    spokes = "".join(f"M0 0L{math.cos(t) * size:.1f} {math.sin(t) * size:.1f}" for t in [i * math.tau / 8 + .3 for i in range(8)])
    return [("fold", spokes, PLANK, 3.2), ("thing", ring, WHEEL), ("thing", "M7 0A7 7 0 1 1 -7 0A7 7 0 1 1 7 0Z", PLANK)]


def driver(c="#c8433f"):
    """On the board behind the bullocks, a rope in his hands; looking to the right."""
    return [("skin", limb("12,-22 28,-18 30,-2", 9, 6), SKIN), ("cloth", closed("-16,-4 -17,-22 -4,-31 14,-30 30,-22 30,-14 14,-10 6,-2"), "#f0e2c4"),
        ("cloth", closed("-13,-24 -14,-48 -10,-66 0,-72 9,-68 12,-52 9,-24"), "#e6e0d6"), ("shade",
        closed("-13,-24 -14,-48 -10,-66 -5,-70 -6,-46 -3,-24"), SHADE, .35),
        ("skin", limb("1,-70 3,-80", 7, 7), SKIN), at(5, -89, .98, head("side", "man", eyes="open", skin=SKIN) + headcloth(c)),
        ("skin", limb("0,-60 14,-46 34,-48", 7, 4.6), SKIN), ("cloth", closed("-6,-66 4,-67 11,-55 5,-47 -5,-52"), "#e6e0d6")]


def cart(aboard=True):
    """A mat bent into a roof over its hind half; under its edge Shyam and his mother look out. The wheel stands on 0, 0."""
    roof = "-58,-52 -62,-84 -48,-112 -18,-120 10,-112 20,-90 18,-52"
    weave = "M-60 -66C-34 -62 -8 -62 19 -66M-61 -82C-34 -78 -8 -78 20 -82M-55 -98C-32 -95 -10 -95 16 -98M-44 -112C-30 -110 -10 -110 5 -113"
    ribs = "M-40 -53C-46 -76 -42 -100 -34 -115M-20 -53C-22 -80 -20 -104 -18 -119M0 -53C2 -80 0 -102 -2 -116"
    inside = [at(20, -46, .44, mother_sitting("down", 4, eyes="open", mouth="", hand="40,-52")), at(42, -47, .43, boy_kneeling("40,-44", 0, "smile",
        "open"))] if aboard else []
    return [("fold", "M-10 -48L132 -60", PLANK, 5)] + inside + [("cloth", closed(roof), STRAW), ("shade",
        closed("-58,-52 -62,-80 -40,-72 -10,-70 19,-76 18,-52"), "#8a5a5a", .45),
        ("fold", weave, "#9a7440", 1.2), ("fold", ribs, "#9a7440", 1), ("edge", open_line("18,-52 20,-90 10,-112 -18,-120"), "#a87a3a", 2.6),
        ("thing", "M-66 -52L66 -52L68 -43L-64 -42Z", PLANK), ("fold", "M-62 -47L64 -48", "#5a3436", 1.1), at(0, -31, 1, wheel()), at(66, -52, .74,
        driver())]


def porter(shirt="#e6d3b0", c="#d98a3a", bundle="#a9607a", skin=SKIN):
    """Walking, a bundle on his head, one hand up to it; looking to the right."""
    return [("skin", limb("-5,-30 -9,-15 -13,-3", 7, 5), skin), ("skin", limb("-13,-2.5 -5,-1.2", 4.5, 3), skin), ("skin", limb("5,-30 9,-15 8,-3", 7,
        5), skin),
        ("skin", limb("8,-2.5 16,-1.2", 4.5, 3), skin), ("cloth", closed("-10,-52 9,-52 13,-38 15,-24 8,-18 -3,-18 -14,-22 -14,-38"), "#f0e2c4"),
        ("shade", closed("-10,-52 -3,-50 -5,-34 -5,-19 -14,-22 -14,-38"), SHADE, .4), ("fold", open_line("3,-50 5,-36 2,-20"), "#a98a70", 1),
        ("skin", limb("0,-80 2,-90", 7, 6.5), skin), ("cloth", closed("-10,-46 -12,-64 -9,-78 -1,-84 7,-80 11,-66 10,-46 0,-44"), shirt),
        ("shade", closed("-10,-46 -12,-64 -9,-78 -4,-82 -5,-62 -3,-45"), SHADE, .35), at(4, -98, .92, head("side", "man", eyes="open",
        skin=skin) + headcloth(c)),
        ("cloth", closed("-16,-114 -20,-126 -10,-136 6,-138 20,-132 24,-120 18,-112 2,-110"), bundle), ("fold", open_line("-14,-118 2,-124 20,-118"),
        mix(bundle, HAIR, .5), 1.1),
        ("fold", open_line("0,-137 3,-124 2,-112"), mix(bundle, HAIR, .5), 1), ("cloth", closed("-2,-138 -8,-146 0,-143 6,-147 5,-138"), bundle),
        ("skin", limb("0,-74 14,-88 15,-112", 6, 4.4), skin), ("cloth", closed("-5,-80 4,-81 12,-84 11,-74 3,-66 -4,-68"), shirt)]
