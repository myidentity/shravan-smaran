"""What most pictures of The Hungry Stones stand on: the dry hills, the white palace at their foot, its great stair, the river before it."""

import math

from book.wash.brush import band, blob, corners, leaves, line, mix, n, path
from book.wash.paper import grad, ink, keep_white, wash

# White marble: `stone` its light side, `shade` the side the light does not reach, `hole` what is dark behind an arch.
DAY = dict(stone="#f0e4cc", shade="#8f8fb8", hole="#5f5a80", riser="#a79fb0", dome="#e6dcc8")
DUSK = dict(stone="#a9a6cc", shade="#5f5c94", hole="#2f2b55", riser="#5a5a92", dome="#a3a1ca")


def arch(x, y, w, h):
    """An opening with a pointed head; its foot is at x, y."""
    a, b = x - w / 2, x + w / 2
    return (f"M{n(a)} {n(y)}L{n(a)} {n(y - h * .56)}C{n(a)} {n(y - h * .84)} {n(x - w * .16)} {n(y - h * .9)} {n(x)} {n(y - h)}"
        f"C{n(x + w * .16)} {n(y - h * .9)} {n(b)} {n(y - h * .84)} {n(b)} {n(y - h * .56)}L{n(b)} {n(y)}Z")


def dome(x, y, w, h):
    """A dome that swells a little before it closes; its foot is at x, y."""
    return (f"M{n(x - w * .44)} {n(y)}C{n(x - w * .64)} {n(y - h * .42)} {n(x - w * .3)} {n(y - h * .78)} {n(x)} {n(y - h)}"
        f"C{n(x + w * .3)} {n(y - h * .78)} {n(x + w * .64)} {n(y - h * .42)} {n(x + w * .44)} {n(y)}Z")


def block(x0, x1, top, foot=0):
    return corners([(x0, foot), (x0, top), (x1, top), (x1, foot)])


def palace(x, y, s, look=DAY):
    """Seen from the front, its foot at x, y; about 220 wide and 100 high where `s` is 1. Every arch is dark: nobody is in it."""
    walls = [block(-96, -34, -46), block(34, 96, -46), block(-36, 36, -62), block(-108, -92, -54), block(92, 108, -54)]
    ledges = [block(-98, -34, -50, -45), block(34, 98, -50, -45), block(-39, 39, -67, -61), block(-110, -90, -58, -53), block(90, 110, -58, -53),
        block(-116, 116, 0, 7)]
    domes = [dome(0, -70, 44, 34), dome(-100, -68, 17, 17), dome(100, -68, 17, 17), dome(-28, -67, 11, 13), dome(28, -67, 11, 13)]
    posts = [block(c + d - 1, c + d + 1, -68, -58) for c in (-100, 100) for d in (-6, 0, 6)] + [block(-17, 17, -71, -66)]
    holes = [arch(0, 0, 30, 50)] + [arch(side * at, 0, 10, 24) for side in (-1, 1) for at in (43, 57, 71, 85)]
    holes += [arch(side * at, -30, 6, 10) for side in (-1, 1) for at in (43, 57, 71, 85)] + [arch(side * 100, -30, 6, 13) for side in (-1, 1)]
    spires = "".join(f"M{c} {t}l0 {-k}" for c, t, k in ((0, -103, 9), (-100, -84, 5), (100, -84, 5), (-28, -79, 4), (28, -79, 4)))
    shades = [block(8, 36, -62), block(74, 96, -46), block(101, 108, -54), block(-44, -34, -46), "M6 -71C24 -72 26 -92 4 -103C14 -92 14 -80 6 -71Z"]
    out = "".join(keep_white(d) for d in (*walls, *ledges, *domes, *posts))
    out += wash("".join(path(d, look["stone"]) for d in walls), "cloth1") + wash("".join(path(d, look["dome"]) for d in domes), "cloth2")
    out += wash("".join(path(d, look["shade"]) for d in shades), "cloth3", .5)
    out += wash("".join(path(d, mix(look["stone"], look["shade"], .35)) for d in ledges + posts), "skin4", .9)
    out += wash("".join(path(d, look["hole"]) for d in holes), "skin2", .92)
    lines = [*walls, *ledges, *domes[:3], *holes, spires, "M-15 0L-15 -56L15 -56L15 0"]
    return f'<g transform="translate({n(x)} {n(y)}) scale({s})">{out}{ink(*lines, w=.7 / max(.6, s), op=.5)}</g>'


def rows(top, foot, count, near=1.6):
    """Where each step of a stair lies on the picture: (left, right, y), closer together the further up. `top`, `foot`: (left, right, y)."""
    out = []
    for i in range(count + 1):
        t = (i / count) ** near
        out.append(tuple(a + (b - a) * t for a, b in zip(top, foot)))
    return out


def stair(r, top, foot, count, look=DAY, near=1.6, paint="url(#steps)"):
    """The great stair seen from below: each step a light tread and a darker riser. Nobody is on it. Needs the gradient `steps`."""
    lie = rows(top, foot, count, near)
    face = corners([(top[0], top[2]), (top[1], top[2]), (foot[1], foot[2]), (foot[0], foot[2])])
    risers = ""
    for (a, b, y), (c, d, under) in zip(lie, lie[1:]):
        half = y + (under - y) * .5 + r.gauss(0, .05)
        risers += path(corners([(a, half), (b, half), (d, under), (c, under)]), look["riser"], opacity=f"{r.uniform(.6, 1):.2f}")
    edges = "".join(f"M{n(a)} {n(y)}L{n(b)} {n(y)}" for a, b, y in lie[1:: 2 if count > 40 else 1])
    return keep_white(face) + wash(path(face, paint), "wall3") + wash(risers, "skin3", .8) + ink(edges, w=.5, op=.4)


def cheeks(top, foot, wide, look=DAY, bastions=(.36, 1)):
    """The two walls that hold the stair, with a round bastion wherever `bastions` says, 1 being the foot."""
    out = ""
    for side in (0, 1):
        sign = 1 if side else -1
        a, b = (top[side], top[2] - 2), (foot[side], foot[2] + 3)
        wall = corners([a, (a[0] + sign * wide[0], a[1]), (b[0] + sign * wide[1], b[1]), b])
        out += keep_white(wall) + wash(path(wall, look["shade"] if side else mix(look["stone"], look["shade"], .4)), "cloth2", .85) + ink(wall, w=.7,
            op=.5)
        for t in bastions:
            w = (wide[0] + (wide[1] - wide[0]) * t) * 1.7
            x, y = a[0] + (b[0] - a[0]) * t + sign * w * .3, a[1] + (b[1] - a[1]) * t
            drum = corners([(x - w * .5, y - w * .9), (x + w * .5, y - w * .9), (x + w * .56, y + w * .5), (x - w * .56, y + w * .5)])
            cap = f"M{n(x - w * .6)} {n(y - w * .86)}a{n(w * .6)} {n(w * .2)} 0 1 0 {n(w * 1.2)} 0a{n(w * .6)} {n(w * .2)} 0 1 0 {n(-w * 1.2)} 0Z"
            out += keep_white(drum) + keep_white(cap) + wash(path(drum, mix(look["stone"], look["shade"], .55)), "cloth1", .9) + wash(path(cap,
                look["stone"]), "cloth3") + ink(drum, cap, w=.7, op=.5)
    return out


# ---- the country round it
def ridge(points):
    """The outline of a hill as a function of x, through `points`; between them it falls and rises evenly."""
    def at(x):
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            if x <= x1:
                u = max(0, (x - x0) / (x1 - x0))
                return y0 + (y1 - y0) * (1 - math.cos(math.pi * u)) / 2
        return points[-1][1]
    return at


def dry_hill(r, points, foot, colour, brush="mid2", gullies=0, dark="#7a5a72", even=None):
    """A bare hill; `gullies` lines run down it where the rain has been. `even`: a colour laid under it at dusk, so that no pale spot
    draws the eye."""
    at = ridge(points)
    d = band(r, at, foot, step=26, wob=2.2)
    out = keep_white(d) + (path(d, even, opacity=".75") if even else "") + wash(path(d, colour), brush, .95)
    marks = []
    for _ in range(gullies):
        x = r.uniform(0, 390)
        y, lean = at(x) + r.uniform(6, 16), r.uniform(-9, 9)
        long = min(foot - y - 4, r.uniform(16, 44))
        if long > 8:
            marks.append(f"M{n(x)} {n(y)}Q{n(x + lean * .2)} {n(y + long * .5)} {n(x + lean)} {n(y + long)}")
    return out + (wash("".join(line(d, dark, r.uniform(1.2, 3.4)) for d in marks), "small4", .32) if marks else "")


def wood(r, masses, light="#8fa65a", dark="#3f6a55", count=80, size=(1.8, 4.2)):
    """Trees standing close, seen from outside: round crowns, a darker foot, leaves."""
    low = [(x, y + ry * .45, rx * .9, ry * .55) for x, y, rx, ry in masses]
    return (wash("".join(path(blob(r, *m, 12, .14), light) for m in masses), "mid5", .92)
        + wash("".join(path(blob(r, *m, 12, .2), dark) for m in low), "mid6", .8)
        + wash(leaves(r, masses, [dark, mix(light, dark, .5)], count, size), "small3", .8))


def rocks(r, places, colour="#b99a7a", dark="#6a5a72"):
    """Boulders on the bank: (x, y, width) each."""
    stones = [blob(r, x, y, w, w * .55, 9, .14) for x, y, w in places]
    under = "".join(path(blob(r, x + w * .15, y + w * .26, w * .8, w * .26, 9, .12), dark) for x, y, w in places)
    return "".join(keep_white(d) for d in stones) + wash("".join(path(d, colour) for d in stones), "small2") + wash(under, "small5", .5)


def day_paint():
    """The gradients of a day at the palace: `steps`, `water`, `dry_hill`, `bank`."""
    return (grad("steps", (0, "#e6d8c4", .75), (.6, "#ecdcc0", .6), (1, "#d9c4b0", .8)) + grad("water", (0, "#7fb4c4", .85), (1, "#5a94b0", .9))
        + grad("dry_hill", (0, "#c98a5a", 1), (.6, "#c9a468", 1), (1, "#b0a460", 1)) + grad("bank", (0, "#b9a865", .9), (1, "#c9a27a", .9)))


def dusk_paint():
    """The same after the sun has gone: one shadow lies on all of it."""
    return (grad("steps", (0, "#8f8cc0", .85), (.5, "#8481b6", .85), (1, "#6f6fa8", .95)) + grad("water", (0, "#7a78b0", .9), (1, "#454a86", .95))
        + grad("dry_hill", (0, "#6a5a92", 1), (1, "#4f4c80", 1)) + grad("bank", (0, "#5a5684", .95), (1, "#4a4a7a", .95)))
