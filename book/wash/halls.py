"""The rooms of the white palace: the bath as it was and as it is, and the rooms one behind the other by night."""

import math

from book.wash.bathers import from_behind, from_the_side
from book.wash.brush import blob, corners, line, mix, n, path, rng
from book.wash.lights import lamplight, lit, oil_lamp
from book.wash.paper import PAPER, grad, ink, keep_white, picture, wash
from book.wash.people import draw
from book.wash.shore import spray
from book.wash.white_palace import arch

FAR = (195, 250)  # where all lines that go away from us meet
LONG_AGO = dict(wall="#f3dcc0", side="#e6bfae", floor="#ecd6bc", line="#b08a7a", band="#3f9a9a", edge="#c8566a", beyond="#cfe0b0", rim="#f3e4cc")
TODAY = dict(wall="#a9a8c0", side="#8582a8", floor="#b0aabb", line="#6a6488", band="#7a8a9a", edge="#8a7488", beyond="#2f2b4f", rim="#c0bccb")


def towards(x, y, t):
    """The point that lies `t` of the way from FAR through x, y."""
    return FAR[0] + (x - FAR[0]) * t, FAR[1] + (y - FAR[1]) * t


def tiles(look, back, front=490):
    """The marble floor from the far wall at y `back` to us, its joints drawn."""
    d = corners([(-30, front), (-30, back), (420, back), (420, front)])
    away = "".join(f"M{n(FAR[0] + k * 24)} {back}L{n(FAR[0] + k * 24 * (front - FAR[1]) / (back - FAR[1]))} {front}" for k in range(-18, 19))
    across = "".join(f"M-30 {n(FAR[1] + (back - FAR[1]) * k)}L420 {n(FAR[1] + (back - FAR[1]) * k)}" for k in (1.12, 1.27, 1.45, 1.68, 1.98, 2.36,
        2.86))
    return keep_white(d) + wash(path(d, "url(#floor)"), "wall3") + ink(away + across, w=.6, op=.28)


def cusped(x, y, w, h, lobes=4):
    """An arch with a scalloped head, as the court had them: `lobes` on each side of its point."""
    a, b, spring, top = x - w / 2, x + w / 2, y - h * .58, y - h
    left = []
    for i in range(lobes + 1):
        u = i / lobes * math.pi / 2
        left.append((x - w / 2 * math.cos(u) ** .8, spring + (top - spring) * math.sin(u) ** 1.25))
    points = left + [(2 * x - px, py) for px, py in left[-2::-1]]
    d = f"M{n(a)} {n(y)}L{n(points[0][0])} {n(points[0][1])}"
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        size = math.hypot(x1 - x0, y1 - y0) * .58
        d += f"A{n(size)} {n(size)} 0 0 1 {n(x1)} {n(y1)}"
    return d + f"L{n(b)} {n(y)}Z"


def far_wall(look, foot, behind):
    """Three arches in the wall across from us; `behind` is what is seen through them."""
    wall = corners([(66, foot), (66, 20), (324, 20), (324, foot)])
    doors = [cusped(195, foot, 74, 122), cusped(111, foot, 54, 100), cusped(279, foot, 54, 100)]
    bands = "".join(corners([(66, y), (324, y), (324, y + h), (66, y + h)]) for y, h in ((190, 4), (199, 2)))
    clip = f'<clipPath id="doors"><path d="{"".join(doors)}"/></clipPath>'
    out = keep_white(wall) + wash(path(wall, "url(#wall)"), "wall1") + "".join(keep_white(d) for d in doors)
    out += clip + f'<g clip-path="url(#doors)">{behind}</g>' + wash(path(bands, look["band"]), "skin1", .8)
    frames = "".join(line(d, look["edge"], 2.4) for d in doors)
    return out + f'<g filter="url(#dry)" opacity=".75">{frames}</g>' + ink(*doors, w=.8, op=.5)


def side_walls(look, foot):
    """The walls to our left and right, each with two arches that grow towards us."""
    out = ""
    for sign in (-1, 1):
        x = 195 + sign * 129
        near = (195 + sign * 129 * 2.1, FAR[1] + (foot - FAR[1]) * 2.1)
        wall = corners([(x, foot), (x, 20), (near[0], 20), near])
        out += keep_white(wall) + wash(path(wall, "url(#side)"), "wall2" if sign < 0 else "wall4")
        for t0, t1 in ((1.08, 1.27), (1.38, 1.66)):
            (a, foot_a), (b, foot_b) = (towards(x, foot, t) for t in (t0, t1))
            high = [(foot - 150 - FAR[1]) * t + FAR[1] for t in (t0, t1)]
            mid = (a + b) / 2
            top = f"{n(mid)} {n((high[0] + high[1]) / 2 - 4)}"
            d = (f"M{n(a)} {n(foot_a)}L{n(a)} {n(high[0] + 40)}Q{n(a)} {n(high[0] + 10)} {top}"
                f"Q{n(b)} {n(high[1] + 14)} {n(b)} {n(high[1] + 52)}L{n(b)} {n(foot_b)}Z")
            out += wash(path(d, mix(look["side"], look["beyond"], .7)), "cloth2", .9) + ink(d, w=.8, op=.45)
        out += ink(f"M{x} {foot}L{x} 40M{x} {foot}L{n(near[0])} {n(near[1])}", w=.9, op=.5)
    return out


BASIN = ((114, 350), (276, 350), (346, 424), (44, 424))  # its rim from inside: far left, far right, near right, near left
FOUNTAIN = (195, 384)


def basin(look, inside, wash_of="wall3"):
    """The sunk bath and the marble rim round it; `inside` is the paint of what is in it."""
    (a, b), (c, _), (e, f), (g, _) = BASIN
    hole = corners(BASIN)
    rim = corners([(a - 12, b - 7), (c + 12, b - 7), (e + 20, f + 11), (g - 20, f + 11)])
    front = corners([(g - 20, f + 11), (e + 20, f + 11), (e + 20, f + 19), (g - 20, f + 19)])
    return (keep_white(rim) + wash(path(rim, look["rim"]), "cloth1") + keep_white(front) + wash(path(front, look["line"]), "cloth3",
        .55) + keep_white(hole)
        + wash(path(hole, inside), wash_of) + ink(rim, hole, front, w=.8, op=.5))


def fountain(look, x=FOUNTAIN[0], y=FOUNTAIN[1]):
    """A lotus of marble on a stem, in the middle of the bath."""
    stem = f"M{x - 5} {y}L{x - 3} {y - 24}L{x + 3} {y - 24}L{x + 5} {y}Z"
    petals = "".join(f"L{x + dx} {y - up}" for dx, up in ((15, 29), (8, 34), (0, 29), (-8, 34), (-15, 29)))
    bowl = f"M{x - 24} {y - 32}Q{x - 16} {y - 22} {x} {y - 21}Q{x + 16} {y - 22} {x + 24} {y - 32}{petals}Z"
    foot = f"M{x - 12} {y + 3}L{x - 9} {y - 4}L{x + 9} {y - 4}L{x + 12} {y + 3}Z"
    return "".join(keep_white(d) + wash(path(d, look["rim"]), "cloth2") + ink(d, w=.8, op=.6) for d in (stem, bowl, foot))


def a_hall(r, look, behind, inside):
    """All of the hall but who and what is in it."""
    return "".join((tiles(look, 326), side_walls(look, 326), far_wall(look, 326, behind), basin(look, inside), fountain(look)))


def hall_paint(look):
    return (grad("wall", (0, look["wall"], 0), (.4, look["wall"], .6), (1, look["wall"], .95)) + grad("side", (0, look["side"], 0), (.4, look["side"],
        .6), (1, look["side"],
        .95)) + grad("floor", (0, look["floor"], .95), (.6, look["floor"], .8), (1, look["floor"], .5)) + grad("water", (0, "#8fd0cc", .9), (1,
            "#5fb0b8", .95))
        + grad("empty", (0, "#6f6a8c", .95), (1, "#938ea6", .95)))


# ---- 06. The bath, some two hundred and fifty years ago
def play_of_water(r, x=FOUNTAIN[0], y=FOUNTAIN[1] - 34):
    """The jet and its fall: paper that shows through, never a colour laid on."""
    fall = lambda d: (f"M{x} {y}Q{n(x + d * .4)} {y - 78} {n(x + d)} {y - 34}Q{n(x + d * 1.3)} {y - 8} {n(x + d * 1.45)} {y + 40 - abs(d) * .2:.0f}")
    jets = "".join(line(fall(d), PAPER, w) for d, w in ((-30, 1.6), (-17, 2), (-6, 2.4), (6, 2.4), (17, 2), (30, 1.6)))
    mist = f'<ellipse cx="{x}" cy="{y - 20}" rx="40" ry="42" fill="{PAPER}" opacity=".5" filter="url(#mist)"/>'
    return mist + f'<g filter="url(#dry)" opacity=".95">{jets}{line(f"M{x} {y + 2}L{x + .5} {y - 66}", PAPER, 3)}</g>' + spray(r, x, y - 4, 50, 72,
        60, (.6, 1.6))


def bath_long_ago():
    r = rng(206)
    garden = (wash(path("M60 60L330 60L330 330L60 330Z", "#ffe6a8"), "wall3", .8) + wash("".join(path(blob(r, *m), c) for *m, c in ((96, 306, 30, 26,
        "#8fb86a"), (128, 312, 22, 18,
        "#6f9a5a"), (172, 304, 24, 26, "#8fb86a"), (216, 310, 26, 20, "#6f9a5a"), (264, 306, 24, 26, "#8fb86a"), (296, 312, 22, 18, "#6f9a5a"))),
            "mid5", .8))
    b = [a_hall(r, LONG_AGO, garden, "url(#water)")]
    rings = "".join(f"M{195 - w} {y}Q195 {y + h} {195 + w} {y}" for w, y, h in ((34, 390, 7), (54, 396, 10), (76, 402, 13), (30, 382, -5)))
    b.append(f'<g filter="url(#dry)" opacity=".8">{line(rings, PAPER, 1.5)}</g>')
    b.append(wash("".join(path(blob(r, r.uniform(96, 296), r.uniform(362, 412), 2.6, 1.3, 6), "#d9607a") for _ in range(16)), "skin2", .9))
    b.append(play_of_water(r))
    for which, x, y, s, flip in ((4, 98, 362, .48, 1), (5, 78, 384, .54, 1), (2, 304, 372, .5, -1)):
        b.append(draw(from_the_side(which), x, y, s, flip, seed=which + 1))
    for which, x, s, lean, sitar in ((0, 104, .84, 3, False), (1, 170, .88, -3, True), (3, 244, .86, 3, False), (2, 298, .82, -5, False)):
        b.append(draw(from_behind(which, lean, sitar), x, 434, s, seed=which + 2))
    return picture("".join(b), hall_paint(LONG_AGO) + MIST)


MIST = '<filter id="mist" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="9"/></filter>'


# ---- 07. The same hall now
def bath_today():
    r = rng(206)
    dark = wash(path("M60 60L330 60L330 330L60 330Z", TODAY["beyond"]), "wall3")
    for x, w, h in ((195, 38, 80), (111, 28, 66), (279, 28, 66)):  # the next room, and its own doors
        dark += wash(path(arch(x, 316, w, h), "#15122e"), "cloth3", .8) + f'<g opacity=".35">{line(arch(x, 316, w, h), "#a9a8c0", 1.4)}</g>'
    b = [a_hall(r, TODAY, dark, "url(#empty)")]
    cracks = "M92 408L120 398L132 402L150 392M250 366L262 376L258 386L276 398L300 402M160 414L172 408L190 412M214 360L222 368L236 366"
    b.append(ink(cracks, "M60 470L96 456L110 462M318 452L340 462L362 458M150 452L170 460", w=.9, op=.6))
    b.append(wash("".join(path(blob(r, r.uniform(80, 310), r.uniform(392, 418), r.uniform(2, 4), r.uniform(1, 2), 6, .3),
        "#9a7a5a") for _ in range(26)), "skin3", .8))
    return picture("".join(b), hall_paint(TODAY))


# ---- 10. The rooms by night
def wall_with_a_door(k, colour, brush, edge):
    """One wall of the row, `k` its size: the nearer the larger. What lies behind is seen through its arch."""
    x, foot = 176, 322 + 122 * k
    door = arch(x, foot, 196 * k, 216 * k)
    d = f"M-60 {n(foot)}L-60 -40L450 -40L450 {n(foot)}Z{door}"
    even = f'<g filter="url(#dry)" opacity=".55">{path(d, colour, fill_rule="evenodd")}</g>'  # a wall is calmer than a sky
    return (f'<g filter="url(#dry)">{path(d, PAPER, fill_rule="evenodd")}</g>' + even + wash(path(d, colour, fill_rule="evenodd"),
        brush) + f'<g filter="url(#dry)" opacity=".5">'
        f'{line(door, edge, 3.4 * k + .6)}</g>' + ink(door, w=.5 + .7 * k, op=.6))


def rooms_in_the_dark():
    r = rng(210)
    floor = "M-30 322L420 322L420 500L-30 500Z"
    # the last door leads into the dark, and nothing at all is in it
    b = [path("M-30 0L420 0L420 345L-30 345Z", "#28244a"), keep_white(floor), wash(path(floor, "url(#floor)"), "wall3"),
        path("M140 280L212 280L212 338L140 338Z", "#17142f")]
    b.append(ink("".join(f"M{176 + k * 8} 334L{176 + k * 100} 490" for k in range(-8, 9)), w=.7, op=.4))
    for k, colour, brush, edge in ((.13, "#2a2650", "cloth1", "#5f5a86"), (.26, "#332e5c", "wall2", "#7a749e"), (.5, "#45406f", "wall1", "#958eb4"),
        (1,
        "url(#lit_wall)", "wall2", "#ead9c4")):
        b.append(wall_with_a_door(k, colour, brush, edge))
    b.append(lit(318, 368, 92, 74, .55) + wash(path(blob(r, 316, 440, 80, 16),
        "#ffc95a"), "wet4", .8))
    b.append(camp_table(r, 318, 446))
    return picture("".join(b), grad("floor", (0, "#2a2650", .95), (.4, "#57507e", .9), (1, "#8a7c96", .8)) + grad("lit_wall", (0, "#4f4a7e", .95),
        (.62, "#5f5888", .95), (1, "#8a7290",
        .95), d="0 0 1 .4") + lamplight(18))


def camp_table(r, x, y):
    """A folding table with what he has laid down on it: a ledger, his pen, the lamp."""
    legs = [("fold", "M-34 -40L30 0M34 -40L-30 0", "#6a4636", 4), ("thing", "M-44 -46L44 -46L46 -40L-46 -40Z", "#9a6a48")]
    book = [("thing", "M-36 -53L-4 -53L-2 -46L-38 -46Z", "#a8404a"), ("edge", "M-36 -48L-3 -48", "#f3e6cc", 2), ("fold", "M-28 -55L-8 -56", "#3a2a3a",
        1.2)]
    return wash(path(blob(r, x, y, 44, 5), "#2f2b4f"), "small2", .6) + draw(legs + book, x, y, 1, seed=2) + oil_lamp(x + 18, y - 46, .95)
