"""What his cook needs for the dinner he has ordered: the pot over the fire, the ghee, the spices. The cook himself is not on it."""

from book.wash.brush import HAIR, blob, closed, line, mix, open_line, path, rng
from book.wash.lights import lamplight, lit, oil_lamp
from book.wash.paper import grad, keep_white, picture, wash
from book.wash.people import draw

COPPER, BRASS, CLAY = "#b8653a", "#d09a3a", "#a8705a"
SPICES = (("#c8402f", 1), ("#e0a020", 1.06), ("#74462e", .98), ("#8f9a4a", 1.02))  # chilli, turmeric, cloves, cardamom


def pot():
    """Of copper, tinned within, its lid sealed with a string of dough; it stands on 0, 0 and is about 110 wide."""
    return [("thing", closed("-50,-8 -58,-34 -46,-58 -34,-64 34,-64 46,-58 58,-34 50,-8 26,2 -26,2"), COPPER), ("shade", closed("8,-62 34,-64 46,-58 58,-34 50,-8 26,2 6,1 30,-24"), HAIR, .3),
        ("thing", closed("-44,-62 -42,-72 -26,-82 0,-86 26,-82 42,-72 44,-62 0,-58"), mix(COPPER, "#e6b48a", .3)), ("edge", open_line("-44,-62 -20,-58 20,-58 44,-62"), "#f3e6cc", 4.4),
        ("thing", closed("-7,-85 -8,-94 0,-98 8,-94 7,-85"), BRASS), ("edge", open_line("-42,-26 -44,-38 -38,-50"), "#f0c49a", 2.6)]


def hearth(r):
    """Of clay, open in front, wood burning low in it."""
    mouth = closed("-26,2 -28,-22 -14,-34 14,-34 28,-22 26,2")
    out = draw([("thing", closed("-66,4 -70,-40 -60,-50 -30,-48 30,-48 60,-50 70,-40 66,4"), CLAY), ("shade", closed("20,-46 60,-50 70,-40 66,4 34,4 40,-20"), HAIR, .28), ("hair", mouth, "#4a2a30")])
    logs = "".join(line(d, "#6a4030", 5) for d in ("M-22 0L18 -6", "M-16 -5L22 0"))
    flames = "".join(path(blob(r, x, y, w, h, 8, .2), c) for x, y, w, h, c in ((-8, -10, 9, 8, "#f0801e"), (8, -9, 8, 7, "#f0901e"), (0, -11, 7, 9, "#ffc040"), (0, -7, 12, 4, "#ffd878")))
    return out + wash(logs, "skin2") + f'<g filter="url(#skin1)">{flames}</g>'


def bowl(colour, s=1):
    """A small one of brass, heaped with a spice."""
    return [("cloth", closed("-15,-14 -8,-23 0,-26 8,-23 15,-14 0,-10"), colour), ("thing", closed("-19,-14 -15,-3 -7,1 7,1 15,-3 19,-14 0,-9"), BRASS), ("edge", open_line("-18,-13 0,-9 18,-13"), "#f6dca0", 1.6)]


def jar_of_ghee():
    return [("thing", closed("-17,-2 -20,-22 -12,-36 12,-36 20,-22 17,-2 0,3"), "#e6d8c4"), ("thing", closed("-13,-35 -13,-43 13,-43 13,-35 0,-33"), "#d9c4a4"), ("cloth", closed("-11,-42 0,-46 11,-42 0,-39"), "#f6d060"),
        ("fold", open_line("4,-42 14,-54 24,-66"), "#8a5a3a", 2.8), ("shade", closed("6,-34 12,-36 20,-22 17,-2 6,2 10,-18"), HAIR, .22)]


def for_a_good_dinner():
    r = rng(305)
    wall, ground = "M-30 -20L420 -20L420 372L-30 372Z", "M-30 370L420 370L420 500L-30 500Z"
    b = [f'<g filter="url(#dry)" opacity=".55">{path(wall, "url(#clay_wall)")}</g>' + wash(path(wall, "url(#clay_wall)"), "wall2"), keep_white(ground) + wash(path(ground, "url(#earth)"), "wall3")]
    b.append(lit(132, 380, 120, 92, .55) + lit(326, 300, 70, 66, .6))
    shelf = "M236 300L420 296L420 304L236 308Z"
    b.append(keep_white(shelf) + wash(path(shelf, "#7a4a38"), "small2") + oil_lamp(326, 299, .92))
    b.append(draw(jar_of_ghee(), 270, 301, .8, seed=2) + draw(pot(), 382, 298, .38, seed=3))
    b.append(wash(path(blob(r, 132, 428, 96, 9), "#3a2438"), "mid2", .7) + f'<g transform="translate(130 424) scale(1.12)">{hearth(r)}</g>' + draw(pot(), 130, 372, 1.02, seed=1))
    steam = "".join(line(open_line(way), "#fdf3e2", w, opacity=o) for way, w, o in (("78,300 70,282 82,264 74,244", 5, .5), ("92,292 86,276 96,262", 4, .4), ("184,300 192,280 182,262 190,240", 5, .5)))
    b.append(f'<g filter="url(#steam)">{steam}</g>')  # thin, and no shape in it
    mat = "M206 446C250 438 340 438 392 446L398 462C340 456 250 456 200 462Z"
    b.append(keep_white(mat) + wash(path(mat, "#c98a5a"), "small3"))
    for (colour, s), (x, y) in zip(SPICES, ((226, 444), (274, 437), (322, 437), (368, 445))):
        b.append(wash(path(blob(r, x, y + 1, 21 * s, 4), "#3a2438"), "small2", .55) + draw(bowl(colour), x, y, 1.12 * s, seed=int(x)))
    return picture("".join(b), '<filter id="steam" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="3"/></filter>' + lamplight(20)
        + grad("clay_wall", (0, "#7a5a78", .8), (.6, "#8a5f6a", .9), (1, "#a8705a", .95)) + grad("earth", (0, "#8a5a50", .95), (1, "#b98a6a", .8)))
