"""The great hall of the white palace: three rows of pillars that carry its roof on carved arches. By day, at dusk with all its doors open, and in the
dark, where he stands alone. Whatever he hears there, nobody else is ever on these."""

import math

from book.wash.brush import blob, corners, line, mix, n, path, rng
from book.wash.paper import PAPER, grad, ink, keep_white, picture, wash
from book.wash.people import draw
from book.wash.stranger_alone import from_behind, laughing

EYE = (195, 262)  # where all lines that go away from us meet
# `near` and `far`: the stone of the first row and of the last wall; `dark`: its side away from the light; `out`: what is seen through a door.
BY_DAY = dict(near="#ecd9c0", far="#d9c0b4", dark="#9a84a4", floor="#e3cdb4", out="#ffe9b4", carve="#a8604f")
AT_DUSK = dict(near="#a9a4c8", far="#8a86b4", dark="#5a568c", floor="#8d89b4", out="#e9a890", carve="#6a5f94")
IN_THE_DARK = dict(near="#6d6a9c", far="#3a3768", dark="#2f2b58", floor="#57548a", out="#7f86b8", carve="#8f8cb8")


def head_of_an_arch(x, spring, w, h, lobes=4):
    """The scalloped head of an arch between two pillars, as the court had them: `w` wide, `h` high over the height at which it springs."""
    left = [(x - w / 2 * math.cos(u) ** .8, spring - h * math.sin(u) ** 1.25) for u in (i / lobes * math.pi / 2 for i in range(lobes + 1))]
    points = left + [(2 * x - px, py) for px, py in left[-2::-1]]
    d = f"M{n(points[0][0])} {n(points[0][1])}"
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        size = n(math.hypot(x1 - x0, y1 - y0) * .58)
        d += f"A{size} {size} 0 0 1 {n(x1)} {n(y1)}"
    return d + "Z"


def pillar(x, foot, spring, w, look, colour, brush, light=-1):
    """A pillar of the court: a square foot, a lotus over it, a shaft that swells a little, a lotus that opens under the arch. `light`: from which side."""
    high = foot - spring
    base = corners([(x - w * .86, foot), (x - w * .86, foot - high * .075), (x + w * .86, foot - high * .075), (x + w * .86, foot)])
    at = lambda t: foot - high * t
    half = ((.075, .62), (.12, .8), (.17, .44), (.21, .5), (.4, .5), (.7, .42), (.86, .36), (.885, .5), (.91, .36), (.96, .74), (1, .92))
    shaft = "M" + "L".join(f"{n(x - w * k)} {n(at(t))}" for t, k in half) + "L" + "L".join(f"{n(x + w * k)} {n(at(t))}" for t, k in reversed(half)) + "Z"
    shade = "M" + "L".join(f"{n(x - light * w * k)} {n(at(t))}" for t, k in half) + "L" + "L".join(
        f"{n(x - light * w * k * .1)} {n(at(t))}" for t, k in reversed(half)) + "Z"
    flutes = "".join(f"M{n(x + w * k)} {n(at(.21))}L{n(x + w * k * .74)} {n(at(.86))}" for k in (-.26, 0, .26))
    petals = "".join(f"M{n(x + w * k)} {n(at(t0))}Q{n(x + w * k * 1.2)} {n(at((t0 + t1) / 2))} {n(x + w * k * .7)} {n(at(t1))}" for t0, t1 in ((.08, .165),
        (.99, .915)) for k in (-.5, -.18, .18, .5))
    thin = .45 + w / 60
    return (keep_white(shaft) + keep_white(base) + wash(path(shaft, colour) + path(base, colour), brush) + wash(path(shade, look["dark"]), "cloth3", .6)
        + ink(shaft, base, w=thin, op=.5) + ink(flutes, petals, w=thin * .8, op=.34))


def row(size, look, colour, brush, pillars, spacing=300, shift=0):
    """One row of pillars right across the hall, and the arches it carries; the further away the smaller its `size`. What is behind it shows through."""
    foot, spring, step = EYE[1] + 188 * size, EYE[1] - 96 * size, spacing * size
    places = [EYE[0] + shift * size + (k - (pillars - 1) / 2) * step for k in range(pillars)]
    middles = [places[0] - step / 2] + [x + step / 2 for x in places]
    edges = "".join(head_of_an_arch(x, spring, step - 26 * size, 92 * size)[:-1] for x in middles)  # where an arch opens downwards there is no edge
    wall = f"M-700 -160L-700 {n(spring)}{edges.replace('M', 'L')}L1100 {n(spring)}L1100 -160Z"
    out = (f'<g filter="url(#dry)">{path(wall, PAPER)}</g><g filter="url(#dry)" opacity=".5">{path(wall, colour)}</g>'
        + wash(path(wall, colour), "wall" + str(int(size * 10) % 4 + 1)))
    out += f'<g filter="url(#dry)" opacity=".7">{line(edges, look["carve"], 2.6 * size + .5)}</g>' + ink(edges, w=.4 + .6 * size, op=.5)
    out += carving(places, spring, size, look)
    return out + "".join(pillar(x, foot, spring, 27 * size, look, colour, brush, -1 if x < EYE[0] else 1) for x in places)


def carving(places, spring, size, look):
    """Over each pillar an open lotus, cut into the stone between two arches; without a stem and leaves, which in the dark would be a head and two arms."""
    out = ""
    for x in places:
        y, s = spring - 46 * size, size * 1.25
        petals = "".join(f"M{n(x)} {n(y)}q{n(math.cos(a - .5) * 7 * s)} {n(math.sin(a - .5) * 7 * s)} {n(math.cos(a) * 11 * s)} {n(math.sin(a) * 11 * s)}"
            f"q{n(-math.cos(a + .5) * 4 * s)} {n(-math.sin(a + .5) * 4 * s)} {n(-math.cos(a) * 11 * s)} {n(-math.sin(a) * 11 * s)}"
            for a in (k * math.tau / 8 for k in range(8)))
        out += line(petals, look["carve"], .5 + .8 * s)
    return f'<g filter="url(#dry)" opacity=".62">{out}</g>'


def floor(look, back):
    """Of marble, from the last wall at `back` to us, its joints drawn."""
    d = corners([(-40, 500), (-40, back), (430, back), (430, 500)])
    away = "".join(f"M{n(EYE[0] + k * 22)} {n(back)}L{n(EYE[0] + k * 22 * (490 - EYE[1]) / (back - EYE[1]))} 490" for k in range(-20, 21))
    across = "".join(f"M-30 {n(EYE[1] + (back - EYE[1]) * k)}L420 {n(EYE[1] + (back - EYE[1]) * k)}" for k in (1.14, 1.33, 1.6, 1.95, 2.4, 3, 3.8))
    return keep_white(d) + wash(path(d, "url(#floor)"), "wall3") + ink(away, across, w=.6, op=.26)


def opening(x, foot, w, high, bow):
    """A door or a window: `high` to where its arch springs, `bow` the arch over it. Gives its shape and its edge."""
    a, b, spring = x - w / 2, x + w / 2, foot - high
    top = head_of_an_arch(x, spring, w, bow)
    return corners([(a, foot), (a, spring - .5), (b, spring - .5), (b, foot)]) + top, f"M{n(a)} {n(foot)}L{n(a)} {n(spring)}M{n(b)} {n(foot)}L{n(b)} {n(spring)}" + top[:-1]


def last_wall(look, foot, doors=7, wide=58, size=.27):
    """The far side of the hall: a row of broad doors with panes in them. What is outside shows through, and nobody. **No door has a light of its own over it, and none is narrow under a round head:** small and in the dark
    such a door is somebody in a hood, and there is nobody."""
    d = corners([(-40, foot), (-40, -160), (430, -160), (430, foot)])
    out = f'<g filter="url(#dry)">{path(d, look["far"], opacity=".6")}</g>' + wash(path(d, look["far"]), "wall2")
    for k in range(doors):
        x = EYE[0] + (k - (doors - 1) / 2) * wide
        w, high = wide * .68, 178 * size
        door, edge = opening(x, foot, w, high, 24 * size)
        bars = f"M{n(x)} {n(foot)}L{n(x)} {n(foot - high - 14 * size)}" + "".join(f"M{n(x - w / 2)} {n(foot - high * t)}L{n(x + w / 2)} {n(foot - high * t)}" for t in (.3, .65, 1))
        out += keep_white(door) + wash(path(door, look["out"]), "skin2", .95) + ink(edge, w=.6, op=.5) + f'<g filter="url(#dry)" opacity=".8">{line(bars, look["far"], 9 * size)}</g>'
    return out


def hall_paint(look):
    return grad("floor", (0, mix(look["floor"], look["dark"], .35), .95), (.5, look["floor"], .85), (1, mix(look["floor"], PAPER, .15), .75))


def three_rows(r, look, near=1, brushes=("cloth1", "cloth2", "cloth4")):
    """All of the hall as it is seen from its entrance: the floor, the last wall, and the three rows, the furthest one first."""
    b = [floor(look, EYE[1] + 188 * .27), last_wall(look, EYE[1] + 188 * .27)]
    for size, count, blend in ((.36, 6, .75), (.56, 4, .4), (near, 2, 0)):
        b.append(row(size, look, mix(look["near"], look["far"], blend), brushes[int(blend * 2)], count))
    return "".join(b)


# ---- the great hall by day
def the_great_hall():
    r = rng(308)
    b = [three_rows(r, BY_DAY)]
    light = "".join(corners([(x, 330), (x + 22, 330), (x - 60 + 40, 470), (x - 120, 470)]) for x in (150, 238, 326))  # from the doors, across the floor
    b.append(f'<g filter="url(#dry)" opacity=".4">{path(light, "#fff3cf")}</g>')
    # all of it lower, so that the carved arches are seen on a low phone too
    return picture(f'<g transform="translate(0 84)">{"".join(b)}</g>', hall_paint(BY_DAY))


# ---- all its doors, at dusk, and nobody
def leaf(x, foot, w, high, side, look):
    """One wing of a door that stands open into the hall: a narrow board of old wood, nearer to us below."""
    far, lean = x + side * w, foot + w * .5
    d = corners([(x, foot), (x, foot - high), (far, foot - high - w * .34), (far, lean)])
    bars = "".join(f"M{n(x + side * w * .14)} {n(foot - high * t)}L{n(far - side * w * .14)} {n(lean - (high + w * .84) * t)}" for t in (.1, .48, .54, .92))
    return keep_white(d) + wash(path(d, mix(look["dark"], "#6a3a2a", .45)), "cloth2") + ink(d, bars, w=.8, op=.5)


def far_side(look, foot):
    """Three great doors with their wings open. The windows are in the walls beside us: two small ones over these wings were heads over shoulders, and two broad ones a pair of eyes."""
    wall = corners([(58, foot), (58, 10), (332, 10), (332, foot)])
    out = f'<g filter="url(#dry)">{path(wall, look["near"], opacity=".5")}</g>' + wash(path(wall, look["near"]), "wall1")
    band = corners([(58, 170), (332, 170), (332, 174), (58, 174)]) + corners([(58, 180), (332, 180), (332, 182), (58, 182)])
    out += f'<g filter="url(#dry)" opacity=".6">{path(band, look["carve"])}</g>'
    for x, w, high, bow in ((195, 58, 74, 30), (103, 42, 60, 22), (287, 42, 60, 22)):
        shape, edge = opening(x, foot, w, high, bow)
        out += keep_white(shape) + wash(path(shape, "url(#evening)"), "skin2") + outside(x, w, foot)
        out += ink(edge, w=.9, op=.6)
        out += "".join(leaf(x + side * w / 2, foot, w * .42, high, side, look) for side in (-1, 1))
    return out


def outside(x, w, foot):
    """What is seen of the evening through a door: the hills, and before it the rail of the veranda."""
    a, b = x - w / 2 + .6, x + w / 2 - .6
    hills = f"M{n(a)} {foot - 34}Q{n(x)} {n(foot - 44 + 6 * math.sin(x))} {n(b)} {foot - 32}L{n(b)} {foot}L{n(a)} {foot}Z"
    rail = f"M{n(a)} {foot - 17}L{n(b)} {foot - 17}" + "".join(f"M{n(a + k * 5)} {foot - 17}L{n(a + k * 5)} {foot - 1}" for k in range(1, int(w / 5)))
    return wash(path(hills, "#5a5490"), "skin3", .9) + f'<g filter="url(#dry)" opacity=".85">{line(rail, "#cdc6de", 1.5)}</g>'


def side_of_the_hall(look, foot, side):
    """The wall to our left or right: a door and a window that grow towards us, open too."""
    at = lambda t, y: (EYE[0] + side * 137 * t, EYE[1] + (y - EYE[1]) * t)
    wall = corners([at(1, foot), at(1, 10), at(2.4, 10), at(2.4, foot)])
    out = f'<g filter="url(#dry)">{path(wall, mix(look["near"], look["dark"], .4), opacity=".6")}</g>' + wash(path(wall, mix(look["near"], look["dark"], .5)), "wall3")
    for t0, t1, low, top in ((1.1, 1.36, foot, foot - 104), (1.5, 1.68, foot - 40, foot - 96)):
        (ax, ay), (bx, by), (ax, at_top), (bx, bt_top) = at(t0, low), at(t1, low), at(t0, top), at(t1, top)
        crown = f"Q{n(ax)} {n(at_top - 16)} {n((ax + bx) / 2)} {n((at_top + bt_top) / 2 - 20)}Q{n(bx)} {n(bt_top - 14)} {n(bx)} {n(bt_top)}"
        d = f"M{n(ax)} {n(ay)}L{n(ax)} {n(at_top)}{crown}L{n(bx)} {n(by)}Z"
        out += keep_white(d) + wash(path(d, "url(#evening)"), "skin1") + ink(d, w=.9, op=.55)
    return out + ink(f"M{n(at(1, foot)[0])} {foot}L{n(at(1, 10)[0])} 40", w=.9, op=.4)


def all_its_doors():
    r = rng(309)
    foot = 336
    b = [floor(AT_DUSK, foot), side_of_the_hall(AT_DUSK, foot, -1), side_of_the_hall(AT_DUSK, foot, 1), far_side(AT_DUSK, foot)]
    glow = "".join(corners([(x - w, foot + 3), (x + w, foot + 3), (EYE[0] + (x + w - EYE[0]) * 2.1, 440), (EYE[0] + (x - w - EYE[0]) * 2.1, 440)]) for x, w in ((195, 25), (103,
        17), (287, 17)))
    b.append(f'<g filter="url(#dry)" opacity=".6">{path(glow, "url(#last_light)")}</g>')
    b += [pillar(x, 456, 150, 30, AT_DUSK, AT_DUSK["near"], "cloth1", side) for x, side in ((34, 1), (356, -1))]
    return picture("".join(b), hall_paint(AT_DUSK) + grad("evening", (0, "#8a80bc", .9), (.55, "#d99aa8", .9), (1, "#f0b48a", .95)) + grad("last_light", (0, "#f3b8a0", .8),
            (1, "#f3b8a0", 0)))


# ---- he stands between the pillars in the dark
def alone_among_the_pillars():
    r = rng(310)
    look, back = IN_THE_DARK, EYE[1] + 188 * .15
    b = [floor(look, back), last_wall(look, back, 9, 44, .15)]
    for i, size in enumerate((.2, .27, .37, .5)):
        b.append(row(size, look, mix(look["near"], look["far"], .8 - .2 * i), f"cloth{i + 1}", 6))
    b.append(wash(path(blob(r, 195, 372, 22, 3.4), "#221e48"), "small2", .8) + draw(from_behind(), 195, 371, .56, seed=3))
    b.append(row(1, look, look["near"], "cloth1", 2))
    return picture("".join(b), hall_paint(look))


# ---- he laughs
def he_laughs():
    r = rng(311)
    b = [three_rows(r, IN_THE_DARK)]
    b.append(wash(path(blob(r, 196, 446, 40, 6), "#221e48"), "small2", .8) + draw(laughing(), 195, 444, 1.02, seed=2))
    return picture("".join(b), hall_paint(IN_THE_DARK))
