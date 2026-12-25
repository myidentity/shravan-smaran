"""The one room they live in, and what stands in it."""

import math

from book.wash.brush import HAIR, blob, mix, n, path
from book.wash.paper import grad, ink, keep_white, wash
from book.wash.people import draw

BRASS = "#c98a2a"


def room(r, wall, side, floor, sky, dado="#a8574a", niche=128, zoom=1):
    """The one room they live in: a mud wall and its corner, a barred window, a niche, a cow-dung floor. Only the light changes."""
    b = []
    # two walls that meet at 84, each laid on by itself with a broad brush; the red band at the foot
    b.append(wash(path("M84 40L420 40L420 366L84 366Z", "url(#wall)"), "wall1")
        + wash(path("M-30 40L84 40L84 366L-30 392Z", "url(#side)"), "wall2"))
    b.append(wash(path("M84 336L420 336L420 367L84 367Z", dado), "wall3", .75)
        + wash(path("M-30 352L84 336L84 367L-30 393Z", mix(dado, HAIR, .3)), "wall4", .75))
    b.append(ink("M84 96L84 367L420 367M84 367L-30 393M84 336L400 336", op=.55, w=1))
    # a beam over all
    if zoom < 1.3:
        b.append(wash(path("M-30 128L84 146L420 146L420 158L84 158L-30 142Z", "#6a4650"), "small2", .75)
            + ink("M-30 129L84 147L420 147M-30 143L84 159L420 159", op=.45))
    # the window: thick wall, wooden bars, the outside light
    win = "M250 204L330 204L330 288L250 288Z"
    b.append(keep_white("M243 197L337 197L337 295L243 295Z") + wash(path(win, "url(#sky)"), "cloth2"))
    b.append(wash(path(blob(r, 268, 280, 22, 13), mix(sky[1], "#2f5f4a", .6))
            + path(blob(r, 312, 276, 18, 18), mix(sky[1], "#2f5f4a", .5)), "small4", .7))
    frame = (
        "M243 197L337 197L337 204L243 204ZM243 197L250 197L250 295L243 295ZM330 197L337 197L337 295L330 295Z"
        "M238 288L342 288L342 296L238 296Z"
    )
    bars = "".join(path(f"M{x} 204L{x + 3.5} 204L{x + 3.5} 288L{x} 288Z", "#7a4a35") for x in (265, 281, 297, 313))
    b.append(wash(path(frame, "#7a4a35") + bars, "cloth3") + ink("M243 197L337 197L337 295M243 197L243 295M238 296L342 296", op=.6))
    # the niche
    if niche:
        nic = "M0 288L0 258C0 240 32 240 32 258L32 288Z"
        pot = "M8 287C4 280 7 274 12 273L11 270L21 270L20 273C25 274 28 280 24 287Z"
        b.append(f'<g transform="translate({niche} 0)">' + wash(path(nic, mix(side, HAIR, .35)), "cloth1", .8) + ink(nic, op=.5)
            + keep_white(pot) + wash(path(pot, BRASS), "cloth4") + ink(pot, op=.55) + "</g>")
    # the floor, thin at the front
    b.append(wash(path("M84 367L420 367L420 470L-30 470L-30 393Z", "url(#floor)"), "mid3", .85))
    extra = grad("wall", (0, wall, 0), (.25, wall, .3), (.6, wall, .62), (1, mix(wall, side, .5), .85))
    extra += grad("side", (0, side, 0), (.25, side, .4), (1, side, .85))
    extra += grad("floor", (0, floor, .95), (.55, floor, .6), (1, floor, 0)) + grad("sky", (0, sky[0], 1), (1, sky[1], 1))
    return f'<g transform="translate({n(200 - 200 * zoom)} {n(400 - 400 * zoom)}) scale({zoom})">' + "".join(b) + "</g>", extra


FLAMES = (
    ("M-14 -110C-21 -119 -15 -127 -13 -137C-6 -127 -4 -117 -14 -110Z", "#ee6a1e"),
    ("M-14 -112C-16 -117 -14 -121 -13 -125C-11 -120 -10 -116 -14 -112Z", "#fff3c4"),
    ("M13 -110C5 -119 11 -127 14 -137C21 -127 23 -117 13 -110Z", "#ee6a1e"),
    ("M13 -112C11 -117 13 -121 14 -125C16 -120 17 -116 13 -112Z", "#fff3c4"),
)


def lamp(x, y, s=1):
    """The standing brass lamp, both its wicks lit."""
    d = (
        "M-18 0C-15 -8 15 -8 18 0ZM-3 -5L-2 -104L2 -104L3 -5ZM-9 -34a9 4.5 0 1 0 18 0a9 4.5 0 1 0 -18 0"
        "M-7 -74a7 4 0 1 0 14 0a7 4 0 1 0 -14 0M-20 -110C-14 -97 14 -97 20 -110C8 -114 -8 -114 -20 -110Z"
    )
    flames = "".join(path(shape, colour) for shape, colour in FLAMES)
    return draw([("thing", d, BRASS)], x, y, s) + f'<g transform="translate({x} {y}) scale({s})"><g filter="url(#skin1)">{flames}</g></g>'


def shadow(r, x, y, rx, ry, c="#5b4f78", op=.5):
    return wash(path(blob(r, x, y, rx, ry, 11, .1), c), "mid2", op)


def mat(x0, x1, y0, y1, c="#a9b487"):
    """A mat of straw on the floor, a red band at each end."""
    d = f"M{x0 + 14} {y0}L{x1 - 6} {y0}L{x1} {y1}L{x0} {y1}Z"
    ends = f"M{x0 + 14} {y0}L{x0 + 20} {y0}L{x0 + 7} {y1}L{x0} {y1}ZM{x1 - 13} {y0}L{x1 - 6} {y0}L{x1} {y1}L{x1 - 9} {y1}Z"
    rows = [(x0 + 12 - i * 3.2, y0 + (y1 - y0) * (i + 1) / 5) for i in range(4)]
    straw = ink(" ".join(f"M{x:.0f} {y:.1f}L{x1 - 4} {y + .4:.1f}" for x, y in rows), w=.7, op=.4)
    return keep_white(d) + wash(path(d, c), "cloth3", .85) + straw + wash(path(ends, "#b8433f"), "cloth1", .7)


def patchwork(r, d, clip, x0, y0, cols, rows, dx, dy, colours):
    """A quilt of old saris, in the shape `d`; `clip` is a name no other quilt of the picture has."""
    def near(x, y):
        return f"{x + r.uniform(-1.8, 1.8):.1f} {y + r.uniform(-1.8, 1.8):.1f}"

    cells = ""
    for j in range(rows):
        for i in range(cols):
            x, y = x0 + i * dx, y0 + j * dy + math.sin(i * .9) * 3
            patch = f"M{near(x, y)}L{near(x + dx - 1.5, y)}L{near(x + dx - 1.5, y + dy - 1.5)}L{near(x, y + dy - 1.5)}Z"
            cells += wash(path(patch, colours[(i * 2 + j * 3) % len(colours)]), f"cloth{(i + j) % 4 + 1}", .85)
    clipped = f'<clipPath id="{clip}"><path d="{d}"/></clipPath>'
    return clipped + keep_white(d) + f'<g clip-path="url(#{clip})">{cells}</g>' + ink(d, w=1.1, op=.75)
