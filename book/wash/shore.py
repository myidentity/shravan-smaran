"""What the pictures by the sea stand on: the sky by night, the sea and its waves, the moon on the water, the palms, the
hill with the lighthouse, the fort."""

import math

from book.wash.brush import band, blob, corners, leaves, line, mix, n, path, pts, smooth
from book.wash.paper import PAPER, grad, ink, keep_white, wash

NIGHT_SKY = (("#3f4f8a", 90, 120), ("#6f6496", 300, 110), ("#4a5a9a", 200, 220))
MOONLIGHT = "#ffe9a8"
GLOW = '<filter id="glow" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="9"/></filter>'


def night_sky(r, foot, k=0):
    """An even dusk laid on with a broad brush down to the horizon at `foot`, and clouds that bleed into it; each `k` has clouds of its own.
    Needs `night_paint`."""
    d = f"M-30 20L420 20L420 {foot}L-30 {foot}Z"
    clouds = [(c, x + 90 * math.sin(k * 2.1 + i), y + 26 * math.cos(k * 1.7 + 2 * i)) for i, (c, x, y) in enumerate(NIGHT_SKY)]
    return wash(path(d, "url(#night)"), f"wall{k % 4 + 1}") + "".join(
        wash(path(blob(r, x, y, 170, 42), c), f"wet{(i + k) % 6 + 1}", .6) for i, (c, x, y) in enumerate(clouds))


def night_paint(deep="#46549a", low="#a79ac4", sea="#5a78a8", near="#2f4a78"):
    """The gradients of a night by the sea: `night` for the sky, `water` for the sea under it."""
    return GLOW + grad("night", (0, deep, .1), (.3, deep, .62), (.72, mix(deep, low, .5), .75), (1, low, .7)) + grad(
        "water", (0, sea, .8), (.4, mix(sea, near, .55), .9), (1, near, .95))


def stars(r, count, foot, among=((0, 390),)):
    """Bare paper that shows through the sky."""
    dots = ""
    for _ in range(count):
        left, right = r.choice(among)
        x, y, w = r.uniform(left, right), r.uniform(110, foot), r.uniform(.5, 1.25)
        dots += f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(w)}" fill="{PAPER}"/>'
    return f'<g opacity=".9">{dots}</g>'


def sea(r, top, bottom=500, brush="wall3"):
    """The water from its horizon down; `top` is a number or a function of x."""
    d = band(r, top, bottom, wob=.8)
    return keep_white(d) + wash(path(d, "url(#water)"), brush)


def waves(r, top, bottom, count, light=PAPER, dark="#26365f", x0=-10, x1=400, strong=.75):
    """Short strokes across the water, longer and wider apart towards us: the crests are bare paper, the hollows a second wash."""
    crests, hollows = "", ""
    for i in range(count):
        t = ((i + r.random()) / count) ** 1.5
        y, long = top + (bottom - top) * t, 9 + 40 * t * r.uniform(.6, 1.3)
        x, high = r.uniform(x0, x1), .8 + 3.4 * t
        d = smooth([(x - long / 2, y + high * .5), (x - long * .1, y - high * .5), (x + long * .2, y - high * .3), (x + long / 2, y + high * .6)],
            False)
        crests += line(d, light, .6 + 1.1 * t)
        hollows += line(d, dark, .8 + 2.8 * t, transform=f"translate({n(long * .12)} {n(1.6 + 3.2 * t)})")
    return wash(hollows, "small2", .5) + f'<g filter="url(#dry)" opacity="{strong}">{crests}</g>'


def moon(x, y, size=22, light=MOONLIGHT):
    """Full, with a ring of light round it."""
    return (f'<circle cx="{x}" cy="{y}" r="{size * 2.1:.0f}" fill="{light}" opacity=".5" filter="url(#glow)"/>'
        f'<circle cx="{x}" cy="{y}" r="{size}" fill="{PAPER}" filter="url(#dry)"/>'
        + wash(path(f"M{x - size} {y}a{size} {size} 0 1 0 {2 * size} 0a{size} {size} 0 1 0 {-2 * size} 0Z", light), "small3", .8))


def hundred_moons(r, x, top, bottom, count, wide=(26, 170), size=(1.6, 7)):
    """The moon in every wave: small and close under the horizon, larger and further apart towards us."""
    paper, gold = "", ""
    for i in range(count):
        t = ((i + r.random()) / count) ** 1.25
        rx = (size[0] + (size[1] - size[0]) * t) * r.uniform(.7, 1.2)
        at, y = x + r.gauss(0, .5) * (wide[0] + (wide[1] - wide[0]) * t), top + (bottom - top) * t
        d = blob(r, at, y, rx, rx * r.uniform(.42, .62), 9, .12)
        paper += path(d, PAPER, stroke=PAPER, stroke_width=1)
        gold += path(d, MOONLIGHT)
    return f'<g filter="url(#dry)">{paper}</g>' + wash(gold, "skin2", .95)


def spray(r, x, y, wide, high, count, size=(.7, 2.1)):
    """Drops that the wind takes from a wave or an oar: bare paper, thrown up from x, y."""
    drops = ""
    for _ in range(count):
        a, far = r.uniform(-math.pi, 0), r.random() ** .7
        w = r.uniform(*size) * (1.2 - .6 * far)
        drops += f'<circle cx="{n(x + math.cos(a) * wide * far)}" cy="{n(y + math.sin(a) * high * far)}" r="{n(w)}" fill="{PAPER}"/>'
    return drops


def foam(r, along, wide=3):
    """Broken water: a torn white line along `along`, a list of points."""
    out = ""
    for (x0, y0), (x1, y1) in zip(along, along[1:]):
        out += line(smooth([(x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2 + r.gauss(0, 2)), (x1, y1)], False), PAPER, wide * r.uniform(.5, 1.3))
    return f'<g filter="url(#dry)">{out}</g>'


# ---- the coconut palm
def frond(r, x, y, long, turn, fall):
    """One leaf: a rib that rises from the crown and falls over, and the blades that hang from it. Gives the rib and its blades."""
    a, rib = math.radians(turn), []
    for i in range(7):
        u = i / 6
        rib.append((x + math.cos(a) * long * u, y + math.sin(a) * long * u + fall * long * u * u))
    blades = []
    for i in range(1, 7):
        for k in (0, .5):
            u = min(1, (i - k) / 6)
            j = min(5, int(u * 6))
            px, py = (rib[j][m] + (rib[j + 1][m] - rib[j][m]) * (u * 6 - j) for m in (0, 1))
            hang = long * .3 * math.sin(math.pi * (.16 + .78 * u)) * r.uniform(.8, 1.15)
            lean = math.cos(a) * hang * .55
            blades.append(f"M{n(px)} {n(py)}L{n(px + lean)} {n(py + hang)}")
    return smooth(rib, False), "".join(blades)


def palm(r, x, y, high, lean, s=1, green="#5f9a5c", dark="#2f6660", bark="#8a6a62", wind=0):
    """Its foot at x, y, its crown `lean` to the side. `wind` blows the leaves over: to the right if it is more than nothing."""
    cx, cy = x + lean, y - high
    trunk = smooth([(x, y), (x + lean * .22, y - high * .35), (x + lean * .6, y - high * .7), (cx, cy)], False)
    w = 6.4 * s
    out = f'<g filter="url(#dry)">{line(trunk, PAPER, w + 1)}</g>' + wash(line(trunk, bark, w), "small2")
    rings = "".join(f"M{n(x + lean * t ** 1.4 - w * .45)} {n(y - high * t)}l{n(w * .9)} {n(-1 * s)}" for t in [i / 13 for i in range(1, 13)])
    out += ink(rings, w=.7, op=.45)
    ribs, far, near = [], "", ""
    for i, turn in enumerate((-172, -8, -150, -34, -127, -56, -141, 172, 10)):
        turn = turn + r.gauss(0, 5) + wind * (.5 if turn < 90 else -.3)
        rib, blades = frond(r, cx, cy, r.uniform(40, 48) * s, turn, r.uniform(.42, .62) + (.1 if abs(turn) > 90 and wind > 0 else 0))
        ribs.append(rib)
        both = line(blades, green if i % 2 else mix(green, dark, .55), 3 * s) + line(rib, dark, 1.8 * s)
        far, near = (far + both, near) if i % 2 else (far, near + both)
    out += wash(far, "small3", .95) + wash(near, "small5", .85) + ink(*ribs, w=.7, op=.4)
    nuts = "".join(path(blob(r, cx + dx * s, cy + dy * s, 3.4 * s, 3.8 * s, 8, .08), "#8a5a3a") for dx, dy in ((-4, 5), (3, 6), (0, 8)))
    return out + wash(nuts, "skin3")


# ---- the hill with the lighthouse
def hill(r, d, face="url(#hill)", brush="mid4"):
    return keep_white(d) + wash(path(d, face), brush)


def lighthouse(x, y, s=1, lit="#e23a2e"):
    """Short and stout, of white stone, a gallery round its lamp. Its foot is at x, y."""
    def P(t):
        return corners([(x + dx * s, y + dy * s) for dx, dy in pts(t)])

    tower, shade = P("-13,0 -8.5,-58 8.5,-58 13,0"), P("3,0 2.5,-58 8.5,-58 13,0")
    foot, gallery = P("-19,0 -18,-9 18,-9 19,0"), P("-13,-58 -13,-63 13,-63 13,-58")
    lantern, roof = P("-7,-63 -7,-79 7,-79 7,-63"), P("-10,-79 0,-91 10,-79")
    out = "".join(keep_white(d) for d in (tower, foot, gallery, lantern, roof))
    out += wash(path(tower, "#e6dccb"), "cloth1", .8) + wash(path(shade, "#6a6496"), "cloth2", .75)
    out += wash(path(foot, "#b9a9b0"), "cloth3") + wash(path(gallery, "#7a5a68"), "cloth4") + wash(path(roof, "#7a3f48"), "cloth1")
    out += f'<g filter="url(#skin1)">{path(lantern, lit)}</g>'
    bars = f"M{n(x - 2.4 * s)} {n(y - 79 * s)}l0 {n(16 * s)}M{n(x + 2.4 * s)} {n(y - 79 * s)}l0 {n(16 * s)}"
    door = P("-3.5,-9 -3.5,-22 0,-25 3.5,-22 3.5,-9")
    return out + wash(path(door, "#4b3a5a"), "cloth3") + ink(tower, foot, gallery, lantern, roof, bars, w=.8, op=.6)


def red_light(x, y, long=250, half=20, turn=(8, 184), colour="#f0604a"):
    """What the lamp sends out as it turns: two fans of red that thin out with the distance."""
    fans = ""
    for i, a in enumerate(turn):
        left, right = (f"{n(x + math.cos(math.radians(a + k)) * long)} {n(y + math.sin(math.radians(a + k)) * long)}" for k in (-half / 2, half / 2))
        fans += path(f"M{n(x)} {n(y)}L{left}L{right}Z", f"url(#ray{i})")
    halo = f'<circle cx="{n(x)}" cy="{n(y)}" r="26" fill="{colour}" opacity=".55" filter="url(#glow)"/>'
    rays = "".join(f'<radialGradient id="ray{i}" gradientUnits="userSpaceOnUse" cx="{n(x)}" cy="{n(y)}" r="{long}">'
        f'<stop offset="0" stop-color="{colour}" stop-opacity=".9"/><stop offset=".45" stop-color="{colour}" stop-opacity=".42"/>'
        f'<stop offset="1" stop-color="{colour}" stop-opacity="0"/></radialGradient>' for i in range(len(turn)))
    soft = '<filter id="soften" x="-20%" y="-60%" width="140%" height="220%"><feGaussianBlur stdDeviation="2.4"/></filter>'
    return f'<g filter="url(#soften)">{fans}</g>' + halo, rays + soft


def fort(r, x, y, s=1):
    """The old fort on its island: walls of dark stone, square towers, a few trees behind them."""
    rock = blob(r, x, y + 1, 74 * s, 8 * s, 13, .1)
    along = ((-62, 0), (-62, -20), (-20, -22), (22, -21), (62, -23), (62, 0))
    wall = corners([(x + dx * s, y + dy * s) for dx, dy in along])
    towers = "".join(corners([(x + (dx - 9) * s, y), (x + (dx - 8) * s, y - h * s), (x + (dx + 8) * s, y - h * s), (x + (dx + 9) * s, y)])
        for dx, h in ((-62, 27), (-20, 29), (22, 28), (62, 30)))
    teeth = "".join(f"M{n(x + dx * s)} {n(y - 23 * s)}l0 {n(-4 * s)}l{n(5 * s)} 0l0 {n(4 * s)}Z" for dx in range(-50, 52, 10) if dx not in (-20, 20))
    gate = f"M{n(x - 4 * s)} {y}L{n(x - 4 * s)} {n(y - 11 * s)}Q{n(x)} {n(y - 16 * s)} {n(x + 4 * s)} {n(y - 11 * s)}L{n(x + 4 * s)} {y}Z"
    trees = wash(leaves(r, [(x - 40 * s, y - 27 * s, 14 * s, 6 * s), (x + 42 * s, y - 28 * s, 14 * s, 6 * s)], ["#5f8a5c", "#3f7a55"], 26, (1.6,
        3.4)), "small3", .9)
    out = trees + "".join(keep_white(d) for d in (teeth, wall, towers)) + wash(path(teeth, "#8a6a6a") + path(wall, "#a98a80"),
        "cloth1") + wash(path(towers, "#8a6a70"), "cloth2")
    return out + wash(path(gate, "#4a3350"), "cloth3") + ink(wall, towers, w=.7, op=.45) + keep_white(rock) + wash(path(rock, "#7a7080"), "small4")
