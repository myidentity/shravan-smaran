"""The pictures of The Hungry Stones at the palace, from outside: the river, the palace over its stair, the servants who go, and the stair again."""

from book.wash.brush import band, blob, path, rng
from book.wash.lights import lamplight, lit
from book.wash.paper import picture, wash
from book.wash.shore import foam, sea, waves
from book.wash.travellers import servant_coming_down
from book.wash.people import draw
from book.wash.white_palace import DAY, DUSK, cheeks, day_paint, dry_hill, dusk_paint, palace, rocks, stair, wood


# ---- 05. The white palace, alone over its stair
def alone_at_the_foot_of_the_hills():
    r = rng(205)
    b = [wash(path(blob(r, 90, 150, 190, 60), "#8fc0dc"), "wet1", .85) + wash(path(blob(r, 330, 120, 150, 52), "#a9cce0"), "wet2", .8)
        + wash(path(blob(r, 230, 214, 230, 36), "#ffe0a4"), "wet3", .8)]
    b.append(dry_hill(r, [(-30, 232), (60, 204), (130, 230), (230, 186), (300, 220), (420, 192)], 330, "#b9a4b4", "mid1", 12))
    b.append(dry_hill(r, [(-30, 260), (40, 246), (110, 268), (196, 222), (290, 258), (350, 236), (420, 260)], 372, "url(#dry_hill)", "mid4", 26))
    b.append(wash(path(band(r, lambda x: 346 + abs(x - 205) / 12, 470, wob=2), "url(#bank)"), "mid3"))
    b.append(wood(r, [(-4, 334, 46, 32), (36, 346, 36, 24), (70, 354, 30, 17), (98, 352, 20, 12), (394, 330, 46, 34), (354, 344, 36, 24), (320, 354,
        30,
        15)]))
    top, foot = (150, 260, 330), (66, 344, 438)
    b.append(rocks(r, [(12, 420, 17), (38, 431, 13), (372, 418, 18), (352, 432, 12), (28, 396, 8), (366, 392, 9)]))
    b.append(palace(205, 326, .74) + stair(r, top, foot, 50) + cheeks(top, foot, (6, 18), DAY, (.4, 1)))
    b.append(sea(r, 439) + waves(r, 445, 474, 16))
    b.append(wash(path(blob(r, 205, 458, 120, 12), "#f3e6cc"), "wet2", .7) + foam(r, [(x, 440) for x in range(-10, 410, 24)], 1.8))
    return picture("".join(b), day_paint())


def bank_in_shadow(r, y):
    """The ground beside the stair once the sun is gone: even and dark, so that no pale spot draws the eye."""
    d = band(r, y, 490, wob=2)
    return path(d, "#6f6c9c") + wash(path(d, "url(#bank)"), "cloth2", .7)


def after_the_sun(r, gold="#ffb870"):
    """The sky once the sun is behind the hills: still light over their edge, blue above."""
    return (wash(path(blob(r, 100, 130, 210, 56), "#6f78b8"), "wet1", .85) + wash(path(blob(r, 320, 120, 170, 52), "#8a7cb8"), "wet2", .85)
        + wash(path(blob(r, 200, 200, 260, 40), "#e89a8a"), "wet3", .8) + wash(path(blob(r, 210, 226, 170, 22), gold), "wet4", .95))


# ---- 09. The servants go before it is night
COMING = ((172, 352, .36, "bundle"), (238, 364, .42, "lantern"), (138, 388, .54, "lantern"), (276, 402, .62, "bundle"), (196, 428, .76, "lantern"))


def servants_leave():
    r = rng(209)
    b = [after_the_sun(r)]
    b.append(dry_hill(r, [(-30, 236), (70, 212), (150, 240), (220, 206), (300, 234), (420, 206)], 330, "url(#dry_hill)", "mid1", 18, "#2f2b55",
        "#8a86b0"))
    b.append(bank_in_shadow(r, 318))
    b.append(wood(r, [(6, 318, 50, 34), (50, 330, 36, 22), (386, 316, 50, 36), (344, 330, 36, 22)], "#5a6a86", "#2f3a62"))
    top, foot = (138, 272, 308), (14, 396, 456)
    b.append(palace(205, 304, .86, DUSK) + stair(r, top, foot, 40, DUSK, 1.8) + cheeks(top, foot, (7, 24), DUSK, (.34,)))
    for i, (x, y, s, holds) in enumerate(COMING):
        b.append(wash(path(blob(r, x + 6 * s, y, 22 * s, 4 * s), "#2f2b55"), "small2", .6))
        if holds == "lantern":
            b.append(lit(x - 24 * s, y - 24 * s, 46 * s, 40 * s, .6))
        b.append(draw(servant_coming_down(i, holds), x, y, s, seed=i + 1))
    b.append(sea(r, 457) + waves(r, 462, 478, 9, strong=.4))
    return picture("".join(b), dusk_paint() + lamplight(7))


# ---- 12. He has turned round: the whole stair, and nobody
def nobody_on_the_stair():
    r = rng(212)
    b = [after_the_sun(r, "#ffc98a")]
    b.append(dry_hill(r, [(-30, 226), (50, 206), (120, 232), (206, 182), (300, 226), (360, 200), (420, 220)], 350, "url(#dry_hill)", "mid1", 22,
        "#2f2b55", "#8a86b0"))
    b.append(bank_in_shadow(r, 306))
    b.append(wood(r, [(0, 300, 56, 38), (54, 314, 36, 22), (96, 316, 26, 14), (392, 298, 54, 40), (340, 314, 36, 22), (308, 316, 24, 13)], "#5a6a86",
        "#2f3a62"))
    top, foot = (158, 252, 292), (-96, 506, 488)
    b.append(palace(205, 289, .58, DUSK) + stair(r, top, foot, 46, DUSK, 2) + cheeks(top, foot, (5, 44), DUSK, (.26,)))
    return picture("".join(b), dusk_paint())
