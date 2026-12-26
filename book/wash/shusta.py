"""The pictures of The Hungry Stones in the open country: the train on the plain, the river Shusta, and he who sits at its edge."""

import math

from book.wash.brush import band, blob, corners, leaves, line, mix, n, path, rng, smooth
from book.wash.paper import PAPER, grad, ink, keep_white, picture, wash
from book.wash.people import draw
from book.wash.shore import foam
from book.wash.travellers import in_the_long_chair, sun_hat
from book.wash.white_palace import dry_hill, rocks, wood


# ---- 01. The train on the plain
def wheel(x, y, size, spokes=8):
    ring = f"M{x - size} {y}a{size} {size} 0 1 0 {2 * size} 0a{size} {size} 0 1 0 {-2 * size} 0Z"
    turn = "".join(f"M{x} {y}L{n(x + math.cos(k / spokes * math.tau) * size)} {n(y + math.sin(k / spokes * math.tau) * size)}" for k in range(spokes))
    return keep_white(ring) + wash(path(ring, "#6a4a52"), "skin1") + ink(ring, turn, w=.9, op=.75)


def engine():
    """Its rails are at y 0, its front is to the right; about 150 long."""
    boiler, smoke_box = "M44 -40L112 -40L112 -15L44 -15Z", "M110 -42L128 -42L128 -13L110 -13Z"
    cab = "M16 -12L16 -56L46 -56L46 -12Z"
    roof, frame = "M11 -61L51 -61L51 -55L11 -55Z", "M14 -15L134 -15L134 -8L14 -8Z"
    chimney = "M114 -42L112 -62L108 -67L130 -67L126 -62L124 -42Z"
    domes = "M66 -40C66 -52 80 -52 80 -40ZM90 -40C90 -48 98 -48 98 -40Z"
    tender = "M-40 -12L-40 -40L8 -40L8 -12Z"
    coal = "M-37 -40C-30 -50 -20 -46 -14 -49C-6 -50 0 -46 5 -40Z"
    out = "".join(keep_white(d) + wash(path(d, c), "cloth" + str(i % 4 + 1)) + ink(d, w=.9, op=.6) for i, (d, c) in enumerate(((coal, "#3a3248"),
        (tender, "#3f6a5a"), (boiler, "#3f6a5a"),
        (smoke_box, "#4a4458"), (chimney, "#4a4458"), (domes, "#c98a2a"), (cab, "#3f6a5a"), (roof, "#6a3a3a"), (frame, "#b8433f"))))
    window = "M23 -48L38 -48L38 -33L23 -33Z"
    out += wash(path(window, "#3a3248"), "skin2") + ink("M60 -40L60 -15M86 -40L86 -15M-40 -32L8 -32", w=.8, op=.6)
    out += "".join(wheel(x, y, size) for x, y, size in ((36, -12, 12), (66, -12, 12), (94, -7, 7), (116, -7, 7), (-28, -7, 7), (-4, -7, 7)))
    return out + line("M36 -9L66 -9L90 -14", "#4a3a48", 2.6)


def carriage(x, colour="#a8584a"):
    """Of wood, eight windows; nobody can be made out in it from here."""
    body, band_of, roof = (f"M{x} {a}L{x} {b}L{x + 100} {b}L{x + 100} {a}Z" for a, b in ((-10, -30), (-30, -50), (-50, -55)))
    panes = "".join(corners([(x + 6 + k * 11.6, -46), (x + 13 + k * 11.6, -46), (x + 13 + k * 11.6, -33), (x + 6 + k * 11.6, -33)]) for k in range(8))
    out = "".join(keep_white(d) + wash(path(d, c), b) for d, c, b in ((body, colour, "cloth1"), (band_of, "#ead9b4", "cloth2"), (roof, "#7a6a78",
        "cloth3")))
    out += wash(path(panes, "#5a5478"), "skin3") + ink(body, band_of, roof,
        f"M{x + 33} -50L{x + 33} -10M{x + 67} -50L{x + 67} -10M{x - 8} -14L{x} -14", w=.8, op=.55)
    return out + "".join(wheel(x + at, -7, 7, 6) for at in (15, 31, 69, 85))


def smoke(r, x, y):
    """It lies back over the carriages and thins out: wet in wet, with no edge anywhere."""
    out = f'<g filter="url(#haze)" opacity=".8">{path(blob(r, x - 60, y - 30, 70, 13), PAPER)}</g>'
    for i, (dx, dy, rx, ry) in enumerate(((-6, -14, 13, 11), (-34, -28, 34, 14), (-92, -38, 58, 16), (-178, -46, 76, 16), (-268, -52, 80, 15))):
        out += f'<g filter="url(#haze)" opacity="{.8 - .11 * i:.2f}">{path(blob(r, x + dx, y + dy, rx, ry, 11, .22), "#8d86a6")}</g>'
    return out


HAZE = '''<filter id="haze" x="-40%" y="-80%" width="180%" height="260%">
<feTurbulence type="fractalNoise" baseFrequency=".03 .05" numOctaves="4" seed="4" result="t"/>
<feGaussianBlur in="SourceGraphic" stdDeviation="3.4" result="b"/>
<feDisplacementMap in="b" in2="t" scale="26" xChannelSelector="R" yChannelSelector="G"/></filter>'''


def poles(xs, y=398, high=74):
    """Of the telegraph, along the line, and the wire between them."""
    d = "".join(f"M{x} {y}L{x} {y - high}M{x - 8} {y - high + 7}L{x + 8} {y - high + 7}" for x in xs)
    wires = "".join(f"M{a + side} {y - high + 6}Q{(a + b) / 2 + side} {y - high + 17} {b + side} {y - high + 6}" for a, b in zip(xs,
        xs[1:]) for side in (-7, 7))
    return wash(line(d, "#7a5a52", 2.6), "small2") + ink(wires, w=.6, op=.55)


def the_train():
    r = rng(201)
    b = [wash(path(blob(r, 80, 140, 180, 56), "#8fc4dc"), "wet1", .85) + wash(path(blob(r, 320, 170, 160, 54), "#a9cfe0"), "wet2",
        .8) + wash(path(blob(r, 210, 262, 240, 34), "#ffe0a0"), "wet3", .85)]
    b.append(dry_hill(r, [(-30, 316), (40, 290), (110, 312), (190, 298), (270, 318), (350, 282), (420, 304)], 350, "#b9a2b8", "mid1", 10))
    b.append(wash(path(band(r, lambda x: 338 + 3 * math.sin(x / 40), 500, wob=1.6), "url(#plain)"), "mid3"))
    b.append(wood(r, [(30, 336, 24, 11), (74, 340, 15, 8), (300, 338, 28, 12), (352, 342, 17, 8)], count=40, size=(1.4, 3)))
    b.append(wash("".join(path(blob(r, x, y, w, 2.4), "#b98a4a") for x, y, w in ((60, 362, 60), (250, 356, 80), (180, 372, 90), (350, 370, 50))),
        "small4", .5))
    bank = "M-30 402L420 402L420 414L-30 416Z"
    b.append(poles((22, 142, 262, 382)) + keep_white(bank) + wash(path(bank, "#a98a80"), "mid2", .9) + ink("M-30 402L420 402", w=1.6, op=.7))
    b.append(smoke(r, 336, 334))
    train = "".join(carriage(x, c) for x, c in ((-374, "#a8584a"), (-262, "#8a5a48"), (-150, "#a8584a"))) + engine()
    b.append(f'<g transform="translate(212 402)">{train}</g>')
    b.append(wash(leaves(r, [(60, 436, 60, 12), (190, 446, 70, 10), (330, 438, 60, 12)], ["#b0954a", "#8f8a4a", "#c9a45a"], 90, (2, 5)), "small3",
        .85))
    b.append(rocks(r, [(38, 448, 11), (352, 452, 13), (336, 460, 8)]))
    return picture("".join(b), HAZE + grad("plain", (0, "#dcb872", .95), (.5, "#d9ac6a", .8), (1, "#e6c48f", .6)))


# ---- 04. The river winds down through the wood
WAY = ((214, 262, 1.5), (240, 276, 3), (252, 288, 4.5), (222, 303, 7), (176, 319, 10), (160, 335, 13), (204, 352, 18), (272, 372, 25), (292, 394, 33),
    (232, 418, 44), (150, 446, 60),
    (118, 490, 86))  # the middle of the river and half its width, from the hills down to us


def along(y):
    """The middle of the river and half its width where it crosses the height y."""
    for (x0, y0, w0), (x1, y1, w1) in zip(WAY, WAY[1:]):
        if y <= y1:
            u = max(0, (y - y0) / (y1 - y0))
            bend = (1 - math.cos(math.pi * u)) / 2
            return x0 + (x1 - x0) * bend, w0 + (w1 - w0) * u
    return WAY[-1][0], WAY[-1][2]


def water_way(wider=0):
    left, right = [], []
    for y in range(262, 491, 8):
        x, w = along(y)
        w += wider * (y - 250) / 100
        left.append((x - w, y))
        right.append((x + w, y))
    return smooth(left + right[::-1])


def trees_beside(r):
    """The wood on both sides, from the hills to us: crowns that grow, none of them on the water."""
    out = ""
    for row, y in enumerate((284, 296, 309, 323, 339, 357, 378, 402, 430, 462)):
        size = 7 + (y - 280) * .15
        x, crowns = -14 + r.uniform(-8, 8), []
        while x < 410:
            rx = size * r.uniform(.8, 1.25)
            free = lambda at: abs(x - along(at)[0]) > along(at)[1] + rx * 1.05 + 3
            if free(min(488, y + size * .4)) and free(max(262, y - size * .7)):
                crowns.append((x, y + r.uniform(-3, 3), rx, rx * r.uniform(.7, .9)))
            x += rx * r.uniform(1.15, 1.6)
        t = row / 9
        light, dark = mix("#9fb08a", "#7f9f4e", t), mix("#6f8f86", "#2f5f4c", t)
        out += "".join(keep_white(blob(r, cx, cy, rx * .9, ry * .9, 10, .08), .8) for cx, cy, rx, ry in crowns) + wood(r, crowns, light, dark,
            26 + 5 * row, (1 + t * 1.2, 2 + t * 3))
    return out


def river_through_the_wood():
    r = rng(204)
    b = [wash(path(blob(r, 90, 130, 190, 56), "#8fc0dc"), "wet1", .85) + wash(path(blob(r, 320, 150, 150, 50), "#a9cce0"), "wet2",
        .8) + wash(path(blob(r, 220, 206, 220, 30), "#ffe0a4"), "wet3", .8)]
    b.append(dry_hill(r, [(-30, 214), (70, 184), (150, 222), (240, 196), (320, 176), (420, 214)], 300, "#b9a6bc", "mid1", 12))
    b.append(dry_hill(r, [(-30, 240), (60, 226), (140, 258), (214, 268), (290, 244), (360, 216), (420, 236)], 330, "url(#dry_hill)", "mid4", 24))
    b.append(wash(path(band(r, 276, 500, wob=2), "#9aa86a"), "mid3", .95))
    sand, water = water_way(9), water_way()
    b.append(keep_white(sand) + wash(path(sand, "#e6cf9a"), "small2", .95) + keep_white(water) + wash(path(water, "url(#water)"),
        "small4") + wash(path(water, "url(#water)"), "wall3", .7))
    b.append(trees_beside(r))
    crests = ""
    for y in range(300, 474, 7):  # it runs fast over its stones
        x, w = along(y)
        for _ in range(2):
            at, long = x + r.uniform(-.55, .55) * w, w * r.uniform(.25, .5)
            crests += line(f"M{n(at - long / 2)} {n(y + .8)}Q{n(at)} {n(y - 1.6 - w * .03)} {n(at + long / 2)} {n(y + .8)}", PAPER, .6 + w * .03)
    b.append(f'<g filter="url(#dry)" opacity=".9">{crests}</g>')
    b.append(rocks(r, [(262, 386, 5), (300, 398, 6), (228, 424, 8), (176, 440, 9), (256, 412, 6), (120, 462, 11), (200, 456, 8)], "#c9bcae"))
    # all of it a little lower, so that the hills are seen on a low phone too
    return picture(f'<g transform="translate(0 20)">{"".join(b)}</g>', grad("water", (0, "#9fd0d4", .9), (1, "#5fa4b4", .95))
        + grad("dry_hill", (0, "#c98a5a", 1), (.6, "#c9a468", 1), (1, "#b0a460", 1)))


# ---- 11. A little before the sun goes down he sits on the lowest step
MEET = (236, 300)  # where the steps, the water and the sand run together


def away(x, y, t):
    return MEET[0] + (x - MEET[0]) * t, MEET[1] + (y - MEET[1]) * t


def strip(a, b, near=1.6, far=.07):
    """What lies between two lines that both run away from us; each is given by the point where it crosses the height at which he sits."""
    return corners([away(*a, far), away(*b, far), away(*b, near), away(*a, near)])


def lowest_steps():
    """The stair from its side: the broad lowest step, and those that rise to our left."""
    edge, inner = (276, 430), (54, 430)
    profile, x, y = [edge, inner], *inner
    for _ in range(9):
        profile += [(x, y - 25), (x - 34, y - 25)]
        x, y = x - 34, y - 25
    out = ""
    for i, (a, b) in reversed(list(enumerate(zip(profile, profile[1:])))):
        d = strip(a, b)
        rises = i % 2
        out += keep_white(d) + wash(path(d, "#b08aa0" if rises else "#f3d6b0"), "wall" + str(i % 4 + 1),
            .95) + ink("M" + "L".join(f"{n(px)} {n(py)}" for px, py in (away(*a, .07), away(*a, 1.6))), w=.9, op=.5)
    front = strip(edge, (276, 447))
    return out + keep_white(front) + wash(path(front, "#8f7a9a"), "cloth2") + ink(front, w=.8, op=.5)


def pebbles(r, count=120):
    """Under the clear shallow water at the foot of the steps."""
    out, shine = "", ""
    for _ in range(count):
        y = 330 + 150 * r.random() ** .6
        t = (y - MEET[1]) / 147
        left = MEET[0] + (276 - MEET[0]) * t + 5
        x = left + r.uniform(0, 96 * t)
        w = r.uniform(2.2, 5.4) * t + .8
        out += path(blob(r, x, y, w, w * .58, 8, .12), r.choice(["#c98a6a", "#a9a0a8", "#e6cfa6", "#8a7a86", "#d9b48a", "#b8705a"]))
        if r.random() < .4:
            shine += line(f"M{n(x - w * .6)} {n(y - w * .7)}l{n(w)} -.4", PAPER, .9 + .5 * t)
    return wash(out, "skin2", .9) + f'<g filter="url(#dry)" opacity=".95">{shine}</g>'


def on_the_lowest_step():
    r = rng(211)
    b = [wash(path(blob(r, 90, 130, 200, 54), "#a9b4dc"), "wet1", .8) + wash(path(blob(r, 320, 170, 170, 50), "#f0b8a0"), "wet2",
        .85) + wash(path(blob(r, 220, 240, 240, 44), "#ffcf80"), "wet3", .95)]
    b.append(dry_hill(r, [(-30, 282), (150, 286), (230, 272), (310, 250), (380, 270), (420, 256)], 318, "#c99a92", "mid1", 10))
    sand = band(r, lambda x: 302 + 2 * math.sin(x / 30), 500, wob=1)
    b.append(keep_white(sand) + wash(path(sand, "url(#evening_sand)"), "mid3") + wood(r, [(286, 298, 22, 9), (322, 300, 26, 11), (366, 299, 30, 13),
        (250, 299, 14, 6)], "#a9a060", "#6a6a5a", 36, (1.2, 2.8)))
    b.append(wash("".join(path(blob(r, x, y, w, 2), "#c9805a") for x, y, w in ((330, 326, 34), (372, 340, 30), (306, 318, 22), (380, 356, 26))),
        "small4", .5))
    far_bank = [(238, 302), (262, 314), (284, 330), (322, 352), (362, 376), (420, 404), (440, 500), (236, 500)]
    water = "M" + "L".join(f"{x} {y}" for x, y in far_bank) + "Z"
    b.append(keep_white(water) + wash(path(water, "url(#shallow)"), "wall3") + pebbles(r) + foam(r, far_bank[1:6], 1.8))
    b.append(lowest_steps())
    b.append(wash(path(blob(r, 176, 438, 92, 6), "#6a4a78"), "mid2", .6) + draw(sun_hat(), 74, 438, 1.05, seed=2) + draw(in_the_long_chair(), 168,
        438, 1.12, seed=1))
    return picture("".join(b), grad("evening_sand", (0, "#f3b070", .95), (.3, "#f0b878", .9), (1, "#eac08a", .8)) + grad("shallow", (0, "#a9d0cc",
        .85), (.5, "#9fcdc8", .6), (1, "#7fb8bc", .6)))
