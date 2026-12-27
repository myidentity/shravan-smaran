"""The evening on the steps by the river: he sits down again, the empty river, the edge of the wood, the wind that comes at last. He hears people there
and sees nobody, and so nobody is on any of these but him: no foot, no ring on the water, no drop."""

import math

from book.wash.barich import after_the_sun, bank_in_shadow
from book.wash.brush import band, blob, corners, leaves, line, mix, n, open_line, path, rng, smooth
from book.wash.paper import PAPER, grad, ink, keep_white, picture, wash
from book.wash.people import draw
from book.wash.shore import foam
from book.wash.shusta import MEET, away, strip
from book.wash.travellers import in_the_long_chair, sun_hat
from book.wash.white_palace import DUSK, dry_hill, dusk_paint, rocks, stair, wood

LEAF, SHADE = "#5a6a86", "#2f3a62"  # the wood once the sun is gone


def lower(b, by):
    """All of a picture `by` px lower, so that its sky and its trees are seen on a low phone too."""
    return f'<g transform="translate(0 {by})">{"".join(b)}</g>'


# ---- he sits down again
def steps_in_the_dusk():
    """The stair from its side, as it was a little earlier in the light, now in one blue shadow; nobody is on it."""
    edge, inner = (276, 430), (54, 430)
    profile, x, y = [edge, inner], *inner
    for _ in range(9):
        profile += [(x, y - 25), (x - 34, y - 25)]
        x, y = x - 34, y - 25
    out = ""
    for i, (a, b) in reversed(list(enumerate(zip(profile, profile[1:])))):
        d = strip(a, b)
        edges = "M" + "L".join(f"{n(px)} {n(py)}" for px, py in (away(*a, .07), away(*a, 1.6)))
        out += keep_white(d) + path(d, "#8f8cc0", opacity=".4") + wash(path(d, "#5f5c94" if i % 2 else "#9f9ccc"), f"wall{i % 4 + 1}", .95) + ink(edges, w=.9, op=.5)
    front = strip(edge, (276, 447))
    return out + keep_white(front) + wash(path(front, "#4a4684"), "cloth2") + ink(front, w=.8, op=.5)


def he_sits_again():
    r = rng(301)
    b = [after_the_sun(r, "#ffc08a")]
    b.append(dry_hill(r, [(-30, 276), (110, 284), (210, 262), (300, 232), (370, 254), (420, 236)], 318, "url(#dry_hill)", "mid1", 12, "#2f2b55", "#8a86b0"))
    sand = band(r, lambda x: 302 + 2 * math.sin(x / 30), 500, wob=1)
    b.append(path(sand, "#8d86b0", opacity=".8") + wash(path(sand, "#8a7fae"), "mid3", .8) + wood(r, [(286, 298, 24, 10), (322, 299, 28, 13), (368, 298, 32, 15), (250, 299, 14, 6)], LEAF, SHADE,
        40, (1.2, 2.8)))
    bank = [(238, 302), (262, 314), (284, 330), (322, 352), (362, 376), (420, 404), (440, 500), (236, 500)]
    water = corners(bank)
    b.append(keep_white(water) + wash(path(water, "url(#water)"), "wall3") + f'<g opacity=".5">{foam(r, bank[1:6], 1.4)}</g>' + steps_in_the_dusk())
    b.append(wash(path(blob(r, 176, 438, 92, 6), "#221e48"), "mid2", .7) + draw(sun_hat(), 74, 438, 1.05, seed=2) + draw(in_the_long_chair(), 168, 438, 1.12, seed=1))
    return picture("".join(b), dusk_paint())


# ---- the river, and nobody
def still_water(r, top, bottom=500):
    """Smooth as glass: the last light of the sky lies on it in long level strokes, and nothing breaks it."""
    d = band(r, top, bottom, wob=.6)
    out = keep_white(d) + path(d, "#6f6ca6", opacity=".5") + wash(path(d, "url(#water)"), "wall3")
    light = ""
    for i in range(20):
        t = (i / 20) ** 1.35
        y, long = top + 5 + (bottom - top - 30) * t, (90 - 30 * t) * r.uniform(.6, 1.2)
        x = 208 + r.gauss(0, 26 + 30 * t)
        light += line(f"M{n(x - long / 2)} {n(y)}L{n(x + long / 2)} {n(y + .3)}", "#f3b39a", .8 + 1.3 * t, opacity=f"{.75 - .4 * t:.2f}")
    return out + f'<g filter="url(#dry)" opacity=".8">{light}</g>'


def the_river_and_nobody():
    r = rng(302)
    b = [after_the_sun(r, "#ffb870")]
    b.append(dry_hill(r, [(-30, 236), (60, 214), (130, 246), (208, 262), (286, 238), (350, 210), (420, 232)], 320, "url(#dry_hill)", "mid1", 18, "#2f2b55", "#8a86b0"))
    b.append(wood(r, [(16, 304, 54, 17), (92, 306, 42, 12), (156, 307, 28, 8), (210, 308, 26, 6), (264, 307, 30, 9), (326, 305, 46, 14), (388, 302, 40, 19)], LEAF, SHADE, 80, (1.4, 3)))
    sand = "M-30 312C80 306 260 308 420 311L420 328C280 322 120 322 -30 330Z"
    b.append(keep_white(sand) + wash(path(sand, "#a79cc0"), "small2", .9) + still_water(r, 323))
    top, foot = (-60, 176, 392), (-150, 256, 500)  # the last steps of the stair go down into it
    b.append(stair(r, top, foot, 5, DUSK, 1.3) + ink("M176 392L256 500", w=1, op=.5))
    b.append(rocks(r, [(330, 462, 15), (364, 446, 10), (298, 476, 9)], "#7d78a8", "#2f2b55"))
    return picture(lower(b, 30), dusk_paint())


# ---- the edge of the wood, where the crickets are
def old_tree(r, x, y, high, w, crowns, turn=0):
    """A tree of the wood at its edge: a dark stem that divides, and its crowns. `turn`: how far the wind bends it to the right."""
    top = x + turn * high
    limbs = [f"M{n(x)} {n(y)}Q{n(x)} {n(y - high * .5)} {n(top)} {n(y - high)}", f"M{n(x + turn * high * .3)} {n(y - high * .55)}Q{n(x - w * 2 + turn * high * .5)} {n(y - high * .8)} {n(top - w * 3.2)} {n(y - high * 1.1)}",
        f"M{n(x + turn * high * .4)} {n(y - high * .66)}Q{n(x + w * 2 + turn * high * .7)} {n(y - high * .85)} {n(top + w * 3.4)} {n(y - high * 1.05)}"]
    stems = "".join(line(d, "#2f2b55", w * k) for d, k in zip(limbs, (1, .5, .5)))
    crowns = [(top + dx, y - high + dy, rx, ry) for dx, dy, rx, ry in crowns]
    thick = "".join(path(blob(r, cx, cy, rx * .92, ry * .92, 12, .12), "#7a83ac") for cx, cy, rx, ry in crowns)  # so that no hill shows through the leaves
    return wash(stems, "small3", .95) + f'<g filter="url(#dry)">{thick}</g>' + wood(r, crowns, "#51608a", "#262d55", 90, (1.6, 4.2))


def edge_of_the_wood():
    r = rng(303)
    b = [wash(path(blob(r, 100, 150, 210, 60), "#5a64a8"), "wet1", .85) + wash(path(blob(r, 320, 130, 170, 52), "#7a72b4"), "wet2", .85) + wash(path(blob(r, 196, 236, 240, 34), "#c99ab4"), "wet3", .8)]
    b.append(dry_hill(r, [(-30, 252), (70, 226), (150, 250), (240, 222), (330, 246), (420, 218)], 330, "url(#dry_hill)", "mid1", 14, "#2f2b55", "#8a86b0"))
    b.append(path("M-30 296L420 296L420 380L-30 380Z", "#5f6694"))
    for y, size, light, dark in ((300, 24, "#6f7aa4", "#454f7e"), (326, 30, "#5a6892", "#333c6a")):
        b.append(wood(r, [(x, y + 5 * math.sin(x), size * r.uniform(.8, 1.2), size * .7) for x in range(-10, 410, int(size * 1.1))], light, dark, 110, (1.6, 3.6)))
    ground = band(r, lambda x: 352 + 4 * math.sin(x / 34), 500, wob=1.5)
    b.append(path(ground, "#5f5c90") + wash(path(ground, "url(#bank)"), "cloth2", .8))
    b.append(old_tree(r, 62, 398, 128, 10, [(-20, -14, 56, 30), (34, -6, 48, 27), (6, -36, 46, 26)]))
    b.append(old_tree(r, 330, 408, 142, 12, [(-34, -10, 52, 29), (26, -14, 58, 32), (-4, -42, 50, 28)]))
    b.append(old_tree(r, 204, 372, 70, 5.5, [(-10, -8, 32, 18), (18, -5, 28, 16), (4, -22, 26, 15)]))
    grass = "".join(line(open_line(f"{n(x)},{n(y)} {n(x + d * .4)},{n(y - h * .6)} {n(x + d)},{n(y - h)}"), r.choice(["#8f93c0", "#454f7e", "#2f3566", "#6f7ab0", "#454f7e", "#2f3566"]), r.uniform(.9, 1.7))
        for x, y, d, h in sorted(((r.uniform(-10, 400), r.uniform(392, 486), r.gauss(0, 7), r.uniform(14, 34)) for _ in range(230)), key=lambda one: one[1]))
    b.append(f'<g filter="url(#dry)">{grass}</g>')
    return picture(lower(b, 44), dusk_paint())


# ---- the wind on the water
def curls(r, top, bottom=484):
    """What the gust makes of the smooth water: long strands that wave together, one beside the other, like hair that has been let down."""
    crests, hollows = "", ""
    for i in range(34):
        t = (i / 34) ** 1.3
        y, high, long = top + 4 + (bottom - top) * t, .9 + 5.4 * t, 24 + 44 * t
        at = -20 + r.uniform(0, 50)
        while at < 400:
            end = at + r.uniform(90, 210)
            swell = lambda x: math.sin((x + 26 * i) / long * 2) * high + math.sin(x / 61 + i * .3) * high * .5
            fade = lambda x: math.sin(math.pi * (x - at) / (end - at)) ** .4
            d = smooth([(x, y + swell(x) * fade(x)) for x in range(int(at) + 1, int(end), 9)], False)
            crests += line(d, r.choice(["#e6dff0", "#cfc4e6", "#f0c4b8"]), .5 + 1.2 * t)
            hollows += line(d, "#2a2f66", .8 + 2.6 * t, transform=f"translate(1 {n(1.4 + 3.2 * t)})")
            at = end + r.uniform(6, 34)
    return wash(hollows, "small2", .6) + f'<g filter="url(#dry)" opacity=".8">{crests}</g>'


def the_wind_comes():
    r = rng(304)
    b = [after_the_sun(r, "#ffb088")]
    b.append(dry_hill(r, [(-30, 232), (70, 212), (150, 242), (240, 216), (330, 238), (420, 210)], 330, "url(#dry_hill)", "mid1", 16, "#2f2b55", "#8a86b0"))
    b.append(bank_in_shadow(r, 318) + wood(r, [(x, 312 + 4 * math.sin(x), 26, 15) for x in range(-10, 420, 30)], "#6a769e", "#39426e", 120, (1.5, 3.4)))
    for x, y, high, w, size in ((36, 344, 92, 7, 1), (128, 340, 70, 5, .74), (226, 341, 74, 5.4, .8), (322, 345, 98, 7.4, 1.06)):
        b.append(old_tree(r, x, y, high, w, [(8 * size, 0, 44 * size, 19 * size), (44 * size, 6 * size, 38 * size, 14 * size), (22 * size, -18 * size, 38 * size, 16 * size)], .3))
    water = band(r, lambda x: 350 + 2 * math.sin(x / 40), 500, wob=1)
    b.append(keep_white(water) + path(water, "#6f6ca6", opacity=".5") + wash(path(water, "url(#water)"), "wall3") + curls(r, 352))
    torn = leaves(r, [(110, 292, 110, 40), (280, 300, 110, 44), (200, 356, 170, 22)], ["#2f3a62", "#6f7a9e", "#c9a08a", "#454f7e"], 60, (1.6, 3.6))
    b.append(wash(torn, "small4", .95))
    return picture(lower(b, 46), dusk_paint())
