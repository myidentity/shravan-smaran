"""The pictures of Night Two in the rowing boat: two mothers sit side by side, each with her little one."""

from book.wash.boats import far_side, near_side, oar, rower
from book.wash.brush import HAIR, closed, limb, mix, open_line, path, rng
from book.wash.children import boy_kneeling
from book.wash.mother import ARM, MOTHER, local, mother_sitting
from book.wash.others import seat_front
from book.wash.paper import grad, keep_white, picture, wash
from book.wash.passengers import AUNT, AUNT_SKIN, CHILD, HERS, OURS, little_one, servant, veil, woman_front
from book.wash.people import SHADE, draw
from book.wash.shore import foam, hundred_moons, moon, night_paint, night_sky, sea, spray, stars, waves

HULL = grad("hull", (0, "#5a3040", .1), (.4, "#4a2a48", .7), (1, "#33204a", .9))


def boat(r, crowd, light=(346, 254, 19), sky=1):
    """The night, the sea, the boat from side to side, and those who sit at its far side; `light` is where the moon stands,
    `sky` which clouds there are."""
    b = [night_sky(r, 322, sky), stars(r, 34, 280), moon(*light), sea(r, 314), waves(r, 320, 350, 14),
        hundred_moons(r, light[0] - 6, 320, 352, 30, (14, 60), (1.4, 3.8))]
    rail = "M-20 344C80 354 250 354 420 332"
    b.append(far_side(rail, rail + "L420 420L-20 430Z"))
    for i, (x, y, s, flip, who) in enumerate(crowd):
        b.append(draw(who, x, y, s, flip, seed=i + 2))
    return b


def water_before(r, dip=None, down=0):
    """The near side of the boat, the water along it, and the spray; `dip` is where an oar goes in, `down` how far lower all of it lies."""
    front = "M-30 446C90 456 260 450 430 430L430 500L-30 500Z"
    b = [near_side(), keep_white(front), wash(path(front, "url(#water)"), "wall3"), waves(r, 458, 480, 9)]
    b.append(foam(r, [(x, 449 - 14 * (max(0, x - 200) / 200) ** 1.5) for x in range(-10, 410, 22)], 2.6))
    drops = spray(r, 60, 448, 60, 34, 26)
    if dip:
        drops += spray(r, *dip, 34, 40, 46) + spray(r, dip[0], dip[1], 16, 12, 24, (1.4, 2.8))
    return f'<g transform="translate(0 {down})">{"".join(b)}<g opacity=".95">{drops}</g></g>'


def closer(b, zoom, x, y):
    """The same boat from nearer by; the point x, y stays where it is."""
    return f'<g transform="translate({x - x * zoom:.1f} {y - y * zoom:.1f}) scale({zoom})">' + "".join(b) + "</g>"


def crowd(eyes=("down",) * 6, flips=(1,) * 6):
    """Packed together on the far bench, from left to right."""
    who = [seat_front("#f6ead2", "#7a8ab8", "moustache", "#8f5634", eyes[0]), woman_front("#c2603f", "#e8b85a", "#3f6a6a", eyes[1]),
        seat_front("#fdf6e8", None, "cap", "#9a6038", eyes[2]), woman_front("#5f7fb0", "#e0a030", "#8a2f4a", eyes[3], covered=True),
        seat_front("#e6d3b0", "#b8604a", "elder", "#8f5634", eyes[4]), woman_front("#c9a03a", "#8a2f4a", "#4a5a8a", eyes[5])]
    places = ((12, 392, .72), (64, 390, .7), (178, 390, .72), (217, 391, .69), (254, 388, .7), (336, 384, .68))
    return [(*place, flip, one) for place, flip, one in zip(places, flips, who)]


MINE, HIS_AUNT = (116, 440, 1.08), (288, 440, 1.05)  # where the two sit, and how large
AT_MINE, AT_HERS = (158, 394), (246, 394)  # where a child sits in each lap


def his_mother(bend=9, hand=(170, 384), far=None, **more):
    x, y, s = MINE
    reach = "reach" if far else "down"
    return draw(mother_sitting(reach, bend, "cross-legged", hand=local(*hand, x, y, s, 1, bend), far=far and local(*far, x, y, s, 1, bend), **more),
        x, y, s, seed=1)


def his_aunt(bend=7, hand=(236, 384), **more):
    x, y, s = HIS_AUNT
    return draw(mother_sitting("down", bend, "cross-legged", AUNT, AUNT_SKIN, veil=veil(), hand=local(*hand, x, y, s, -1, bend), **more), x, y, s, -1,
        seed=3)


# ---- 07. Each with her little one
def two_mothers():
    r = rng(61)
    b = boat(r, crowd(("down", "down", "down", "open", "down", "open")))
    b.append(draw(rower(hands="44,-50"), 378, 408, .84, -1, seed=3) + draw(boy_kneeling("40,-40", 4, "", "open"), 36, 440, .92, seed=2))
    b.append(his_mother() + draw(little_one(OURS), *AT_MINE, 1.05, seed=2))
    b.append(his_aunt(mouth="") + draw(little_one(HERS), *AT_HERS, 1.02, seed=1))
    b.append(water_before(r, (372, 452)) + oar(341, 366, 374, 458))
    return picture("".join(b), night_paint() + HULL)


# ---- 09. The aunt's child cries, and there is no room to turn
LOOK_ROUND = ("aside",) * 6, (-1, -1, -1, -1, 1, 1)  # all to the child in the aunt's lap


def crying():
    r = rng(62)
    around = crowd(*LOOK_ROUND)
    b = boat(r, around[:2] + around[3:], sky=2)
    b.append(draw(rower(hands="44,-50"), 378, 408, .84, -1, seed=3) + draw(boy_kneeling("30,-34", 6, "sad", "open"), 172, 410, .84, seed=2))
    b.append(his_mother(5, eyes="open", mouth="") + draw(little_one(OURS), *AT_MINE, 1.05, seed=2))
    b.append(his_aunt(11, (238, 386), mouth="sad") + draw(little_one(HERS, "cries", "up"), AT_HERS[0] - 2, AT_HERS[1], 1.06, 1, -5, seed=1))
    b.append(water_before(r, (372, 452)) + oar(341, 366, 374, 458))
    return picture(closer(b, 1.2, 252, 392), night_paint() + HULL)


# ---- 10. "Give him to me"
def give_him_to_me():
    r = rng(61)
    b = boat(r, crowd(*LOOK_ROUND)[:2] + crowd(*LOOK_ROUND)[4:], sky=3)
    b.append(draw(rower(hands="44,-50"), 378, 408, .84, -1, seed=3) + draw(boy_kneeling("30,-40", 6, "", "open"), 176, 410, .84, seed=2))
    b.append(draw(servant(), 40, 432, 1, seed=4))
    b.append(his_mother(13, (212, 374), (216, 362), eyes="open", mouth="smile"))
    b.append(draw([("skin", closed("-4,-4 6,-5 15,-3 18,0 10,3 0,4 -5,3"), ARM), ("ink", "M8 -1L17 0", .7)], 212, 374, 1, turn=-8))
    b.append(draw([("skin", closed("-4,-3 6,-4 14,-2 16,1 8,3 -2,3"), ARM)], 215, 361, .95, turn=-14))
    b.append(his_aunt(9, (246, 386), eyes="open", mouth="sad") + draw(little_one(HERS, "cries", "up"), AT_HERS[0] + 4, AT_HERS[1], 1.06, 1, 4,
        seed=1))
    b.append(water_before(r, (372, 452)) + oar(341, 366, 374, 458))
    return picture(closer(b, 1.14, 178, 392), night_paint() + HULL)


# ---- 11. She nurses the aunt's child, and he is quiet
def at_her_breast():
    """The child across her lap, his face hidden; the end of her sari lies over her and him. In the measure of the picture."""
    green, dark, border = MOTHER["sari"], mix(MOTHER["sari"], HAIR, .5), MOTHER["border"]
    return [("skin", limb("196,392 212,388 224,397", 9, 6), CHILD), ("skin", limb("222,397 229,396", 6, 5), CHILD),
        ("skin", limb("192,398 206,400 216,406", 9, 6), CHILD), ("skin", limb("215,406 222,406", 6, 5), CHILD),
        ("cloth", closed("158,366 172,362 188,372 202,384 206,396 194,404 176,402 160,390"), HERS["shirt"]),
        ("shade", closed("164,386 184,392 206,394 194,404 176,402 160,392"), SHADE, .35), ("edge", open_line("204,382 208,393 198,404"), HERS["band"],
        1.8),
        ("skin", closed("156,346 166,344 172,352 170,362 160,366 152,358"), CHILD),
        ("cloth", closed("156,344 166,339 177,344 181,355 176,366 168,367 170,358 166,350"), HERS["cap"]), ("edge",
            open_line("158,344 167,350 171,359 168,367"), HERS["band"], 1.6),
        # the end of her sari, from her shoulder over her and over his face
        ("cloth", closed("132,330 146,328 156,336 165,350 167,364 162,380 152,394 140,396 134,376 134,350"), green),
        ("shade", closed("134,350 144,352 150,372 146,394 138,394 134,376"), HAIR, .25), ("edge",
        open_line("150,330 162,344 167.5,362 162,380 152,394"), border, 2.8),
        ("fold", open_line("143,332 152,350 152,374"), dark, 1), ("fold", open_line("138,336 144,360 143,384"), dark, .9),
        ("skin", limb("178,374 170,372 163,374", 5.4, 4.6), CHILD), ("skin", closed("164,370 158,369.5 155,373 158,377 164,377"), CHILD),
        # her arm round him
        ("skin", limb("130,348 144,390 190,399", 12, 8.5), ARM), ("cloth", closed("118,330 131,328 142,342 145,356 133,364 122,352"),
            MOTHER["blouse"]),
        ("edge", open_line("133,364 145,356.5"), border, 2.2), ("fold", "M170 389.5L168 400M175 390.8L173.4 401.4", "#2f8f5f", 2.1),
        ("skin", closed("186,394 196,393 204,396 206,400 198,404 188,404"), ARM), ("ink", "M196 397L205 399M195 400.5L203 402.5", .7)]


def nursing():
    r = rng(61)
    b = boat(r, crowd()[:2] + crowd()[5:], (212, 262, 17), 5)
    b.append(draw(rower(hands="44,-50"), 378, 408, .84, -1, seed=3) + draw(boy_kneeling("30,-34", 10, "smile", "open"), 196, 412, .84, -1, seed=2))
    b.append(draw(servant(), 40, 432, 1, seed=4) + his_mother(13, (170, 392)) + draw(at_her_breast(), seed=2))
    b.append(his_aunt(8, (262, 398), eyes="down", mouth="smile"))
    b.append(water_before(r, (372, 452)) + oar(341, 366, 374, 458))
    return picture(closer(b, 1.3, 118, 396), night_paint(low="#c4a4bc") + HULL)
