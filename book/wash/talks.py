"""The pictures of The Hungry Stones indoors where people talk: the compartment, the waiting room by night, the office of the old clerk."""

import math

from book.wash.brush import band, blob, corners, line, n, path, rng
from book.wash.lights import lamplight, lit, oil_lamp
from book.wash.paper import PAPER, grad, ink, keep_white, picture, wash
from book.wash.people import draw
from book.wash.travellers import (first_kinsman, listener_from_behind, second_kinsman, sun_hat, the_old_clerk, the_talker, the_talker_facing_us,
    the_young_man)


# ---- 02. In the compartment
def plain_outside(r, x0, x1, y0, y1):
    """What passes by: dry land, a hill, a tree or two."""
    far = y0 + (y1 - y0) * .62
    return (wash(path(corners([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), "url(#sky)"), "wall3") + wash(path(band(r,
        lambda x: far - 9 * math.sin(x / 34), y1, wob=1.4), "#b9a0b4"), "mid2", .9)
        + wash(path(band(r, far + 9, y1, wob=1), "#d9b070"), "mid3", .95) + wash("".join(path(blob(r, x, far + 8, 13, 8),
            "#8fa65a") for x in range(int(x0) + 14, int(x1), 62)), "small2", .9)
        + ink("".join(f"M{x} {n(far + 20)}L{x + .5} {n(far + 8)}" for x in range(int(x0) + 14, int(x1), 62)), w=1.2, op=.7))


def compartment(r):
    """Boards, two windows, a rack for the luggage, a bench on either side."""
    boards = corners([(-30, 20), (420, 20), (420, 446), (-30, 446)])
    b = [keep_white(boards), wash(path(boards, "url(#boards)"), "wall1"), ink("".join(f"M{x} 90L{x} 404" for x in range(8, 400, 26)), w=.6, op=.3)]
    for x0, x1 in ((66, 184), (206, 324)):
        frame, pane = corners([(x0 - 8, 214), (x1 + 8, 214), (x1 + 8, 338), (x0 - 8, 338)]), corners([(x0, 222), (x1, 222), (x1, 330), (x0, 330)])
        b.append(keep_white(frame) + wash(path(frame, "#7a4a35"),
            "cloth3") + keep_white(pane) + f'<clipPath id="pane{x0}"><path d="{pane}"/></clipPath><g clip-path="url(#pane{x0})">'
            + plain_outside(r, x0 - 4, x1 + 4, 220, 334) + "</g>" + ink(frame, pane, w=.9, op=.6))
    rack = corners([(-30, 176), (420, 176), (420, 183), (-30, 183)])
    b.append(wash(path(rack, "#6a4030"), "cloth2") + trunk(34, 175) + roll_of_bedding(226, 175))
    floor = corners([(-30, 440), (420, 440), (420, 500), (-30, 500)])
    b.append(keep_white(floor) + wash(path(floor, "#a8806a"), "wall2", .9) + ink("M-30 441L420 441M-30 456L420 456M-30 472L420 472", w=.7, op=.4))
    for side in (0, 1):
        seat, back = ((-30, 124), (-30, 26)) if not side else ((266, 420), (364, 420))
        for (a, c), y0, y1, colour in ((back, 300, 390, "#8a4a3a"), (seat, 384, 398, "#a8604a"), (seat, 398, 440, "#6a4036")):
            d = corners([(a, y0), (c, y0), (c, y1), (a, y1)])
            b.append(keep_white(d) + wash(path(d, colour), "cloth1") + ink(d, w=.8, op=.5))
    return "".join(b)


def trunk(x, y):
    """Of tin; its foot is at y, its left side at x."""
    d = corners([(x, y), (x, y - 29), (x + 70, y - 29), (x + 70, y)])
    return keep_white(d) + wash(path(d, "#5f7f8a"), "cloth1") + ink(d, f"M{x} {y - 20}L{x + 70} {y - 20}M{x + 32} {y - 20}l6 0l0 5l-6 0Z", op=.6)


def roll_of_bedding(x, y, w=92):
    """In its two straps, as one carries it on a journey."""
    d = f"M{x} {y}C{x - 12} {y - 3} {x - 12} {y - 25} {x} {y - 28}L{x + w} {y - 28}C{x + w + 12} {y - 25} {x + w + 12} {y - 3} {x + w} {y}Z"
    straps = "".join(corners([(x + at, y - 28), (x + at + 6, y - 28), (x + at + 6, y), (x + at, y)]) for at in (18, w - 24))
    return (keep_white(d) + wash(path(d, "#c9a878"), "cloth2") + wash(path(straps, "#6a4030"), "skin2") + ink(d,
        f"M{x + w} {y - 28}C{x + w - 10} {y - 25} {x + w - 10} {y - 3} {x + w} {y}",
        op=.6))


def in_the_compartment():
    r = rng(202)
    b = [compartment(r)]
    b.append(draw(second_kinsman(), 104, 380, 1.2, seed=3) + draw(first_kinsman(), 50, 384, 1.28, seed=2) + draw(the_talker(), 316, 384, 1.3, -1,
        seed=1))
    return picture("".join(b), grad("boards", (0, "#c98f62", 0), (.3, "#c98f62", .6), (1, "#b87a52", .85)) + grad("sky", (0, "#8fc4dc", .8), (1,
        "#ffe6b8", .8)))


# ---- 03. The waiting room, at half past ten at night
def station_clock(x, y, hour, minute, size=16):
    """On the wall; its hands tell the time."""
    on = lambda turn, long: f"{n(x + math.sin(turn * math.tau) * long)} {n(y - math.cos(turn * math.tau) * long)}"
    way = lambda turn, long: f"M{x} {y}L{on(turn, long)}"
    face = f"M{x - size} {y}a{size} {size} 0 1 0 {2 * size} 0a{size} {size} 0 1 0 {-2 * size} 0Z"
    ring = f"M{x - size - 4} {y}a{size + 4} {size + 4} 0 1 0 {2 * size + 8} 0a{size + 4} {size + 4} 0 1 0 {-2 * size - 8} 0Z"
    marks = "".join(f"M{on(k / 12, size * .8)}L{on(k / 12, size * .95)}" for k in range(12))
    return (keep_white(ring) + wash(path(ring, "#6a4030"), "cloth1") + keep_white(face) + wash(path(face, "#f6e8c8"), "cloth2", .8) + line(marks,
        "#3a2a3a", .9)
        + line(way((hour + minute / 60) / 12, size * .52), "#2b1033", 2.2) + line(way(minute / 60, size * .78), "#2b1033", 1.5))


STARS = ((12, 18), (30, 52), (47, 27), (68, 44), (78, 14), (56, 80), (17, 86))  # each by itself: two side by side would look like eyes


def station_window(x=22, y=214, w=86, h=104):
    """Bars, and the night behind them."""
    stars = "".join(f'<circle cx="{x + dx}" cy="{y + dy}" r="{.8 + dx % 3 * .15:.2f}" fill="{PAPER}"/>' for dx, dy in STARS)
    frame, pane = (corners([(x - k, y - k), (x + w + k, y - k), (x + w + k, y + h + k), (x - k, y + h + k)]) for k in (7, 0))
    bars = "".join(f"M{x + w * k / 5:.0f} {y}L{x + w * k / 5:.0f} {y + h}" for k in range(1, 5))
    return (keep_white(frame) + wash(path(frame, "#6a4030"), "cloth3") + keep_white(pane) + wash(path(pane, "#3a4486"), "wall3") + wash(path(pane,
        "#3a4486"), "cloth1", .7)
        + stars + ink(bars, frame, w=1.6, op=.8))


def waiting_room():
    r = rng(203)
    wall, floor = corners([(-30, 20), (420, 20), (420, 412), (-30, 412)]), corners([(-30, 410), (420, 410), (420, 500), (-30, 500)])
    b = [keep_white(wall), wash(path(wall, "url(#dim_wall)"), "wall1"), wash(path(corners([(-30, 340), (420, 340), (420, 412), (-30, 412)]),
        "#7a4a50"), "wall3", .7)]
    b.append(keep_white(floor) + wash(path(floor, "#7a6078"), "wall2", .9) + ink("M-30 341L420 341M-30 411L420 411", w=.8, op=.5))
    b.append(lit(150, 334, 136, 92, .62))
    b.append(station_window() + station_clock(318, 246, 10, 30) + trunk(338, 376) + roll_of_bedding(344, 347, 60))
    b.append(draw(the_talker_facing_us(), 218, 378, 1.22, seed=2))
    top, front = corners([(56, 372), (344, 372), (366, 398), (34, 398)]), corners([(34, 398), (366, 398), (366, 408), (34, 408)])
    b.append(keep_white(top) + wash(path(top, "#b8784a"), "cloth1") + keep_white(front) + wash(path(front, "#7a4436"), "cloth2") + ink(top, front,
        w=.9, op=.6)
        + wash(path(blob(r, 146, 386, 70, 9), "#ffd97a"), "wet3", .9))
    b.append(oil_lamp(146, 388, 1.2))
    b.append(draw(listener_from_behind("#8a5a48", "#c9a878", "#a87048", 3), 76, 446, 1.2, seed=1) + draw(listener_from_behind("#4f5f8a", None,
        "#9a6440", -4), 316, 446, 1.16, seed=3))
    return picture("".join(b), grad("dim_wall", (0, "#5a5478", 0), (.35, "#6a5a7a", .6), (1, "#8a6a70", .9)) + lamplight(16))


# ---- 08. The old clerk warns him
def shelves():
    """Ledgers, and papers tied up in red cloth."""
    r, out = rng(5), ""
    for y in (226, 274, 322):
        plank = corners([(22, y), (182, y), (182, y + 5), (22, y + 5)])
        out += keep_white(plank) + wash(path(plank, "#7a4a35"), "cloth2")
        x = 28
        while x < 154:
            if r.random() < .35:
                w, d = 26, f"M{x} {y}C{x - 3} {y - 12} {x + 2} {y - 20} {x + 13} {y - 20}C{x + 24} {y - 20} {x + 29} {y - 12} {x + 26} {y}Z"
                out += keep_white(d) + wash(path(d, "#c2503f"), "cloth3") + ink(d,
                    f"M{x + 13} {y - 20}L{x + 13} {y}M{x + 9} {y - 24}L{x + 13} {y - 20}L{x + 18} {y - 25}", w=.8, op=.6)
            else:
                w, high = r.randint(7, 11), r.randint(24, 33)
                d = corners([(x, y), (x, y - high), (x + w, y - high), (x + w, y)])
                out += keep_white(d) + wash(path(d, r.choice(["#8a5a48", "#5f7f8a", "#a8894a", "#6a5a86", "#b8705a"])), "skin1") + ink(d, w=.7,
                    op=.55)
            x += w + 2
    return out


def cotton(r, x, y, s=1):
    """A bale from the market, open at the top."""
    side = lambda k: f"{n(x + k * 40 * s)} {n(y - 30 * s)} {n(x + k * 36 * s)} {n(y - 52 * s)} {n(x + k * 28 * s)} {n(y - 56 * s)}"
    sack = (f"M{n(x - 34 * s)} {y}C{side(-1)}L{n(x + 28 * s)} {n(y - 56 * s)}"
        f"C{n(x + 36 * s)} {n(y - 52 * s)} {n(x + 40 * s)} {n(y - 30 * s)} {n(x + 34 * s)} {y}Z")
    tufts = "".join(blob(r, x + dx * s, y + dy * s, 13 * s, 9 * s, 9, .16) for dx, dy in ((-20, -60), (0, -66), (20, -60), (-8, -56), (12, -56)))
    return (keep_white(sack) + wash(path(sack, "#c9a878"), "small2", .9) + ink(sack,
        f"M{x - 36 * s} {y - 30 * s}Q{x} {y - 24 * s} {x + 36 * s} {y - 30 * s}", w=.8, op=.5) + keep_white(tufts)
        + wash(path(tufts, "#d6d3e0"), "small4", .7) + ink(tufts, w=.6, op=.4))


def the_warning():
    r = rng(208)
    wall, floor = corners([(-30, 20), (420, 20), (420, 392), (-30, 392)]), corners([(-30, 390), (420, 390), (420, 500), (-30, 500)])
    b = [keep_white(wall), wash(path(wall, "url(#sunny)"), "wall1"), keep_white(floor), wash(path(floor, "#c9a07a"), "wall2", .8),
        ink("M-30 391L420 391", w=.8, op=.5), shelves()]
    frame, pane = corners([(248, 206), (346, 206), (346, 306), (248, 306)]), corners([(256, 214), (338, 214), (338, 298), (256, 298)])
    b.append(keep_white(frame) + wash(path(frame, "#7a4a35"),
        "cloth3") + keep_white(pane) + f'<clipPath id="out"><path d="{pane}"/></clipPath>'
        + f'<g clip-path="url(#out)">{plain_outside(r, 252, 342, 212, 300)}</g>'
        + ink(frame, pane, "M297 214L297 298", w=1.1, op=.7))
    b.append(cotton(r, 214, 398, .82) + cotton(r, 372, 404, .9))
    sheet = corners([(-30, 424), (196, 424), (214, 458), (-30, 458)])
    b.append(keep_white(sheet) + wash(path(sheet, "#d9d3e2"), "cloth1", .8) + ink(sheet, w=.8, op=.45))
    b.append(draw(the_old_clerk(), 104, 442, 1.26, -1, seed=2) + writing_desk())
    b.append(wash(path(blob(r, 306, 459, 52, 5), "#6a4a58"), "mid2", .5) + armless_chair(312, 408, .9)
        + draw(the_young_man(), 312, 406, 1.14, -1, seed=1) + draw(sun_hat(), 272, 393, 1.14, -1, seed=3))
    # all of it a little higher, so that the panel does not lie over their feet
    return picture(f'<g transform="translate(0 -8)">{"".join(b)}</g>', grad("sunny", (0, "#f0d6a0", 0), (.4, "#efd09a", .5), (1, "#e0b888", .8))
        + grad("sky", (0, "#8fc4dc", .8), (1, "#ffe6b8", .8)))


def writing_desk():
    """Low, its top slanting to him; the ledger is open on it, the ink beside it."""
    top, front = corners([(52, 420), (156, 420), (164, 436), (44, 436)]), corners([(44, 436), (164, 436), (164, 460), (44, 460)])
    book = "M66 431L72 419L103 421L104 434ZM104 434L103 421L134 419L142 431Z"
    lines = "".join(f"M{x} {y}l24 1" for x, y in ((74, 422), (73, 425), (71, 428), (108, 423), (109, 426), (110, 429)))
    return (keep_white(front) + wash(path(front, "#8a5236"), "cloth1") + keep_white(top) + wash(path(top, "#a8683f"), "cloth2") + ink(top, front,
        w=.9, op=.6) + keep_white(book) + wash(path(book,
        "#efe2c4"), "cloth3", .8) + ink(book, lines, w=.7, op=.6) + draw([("thing", "M-6 0L-5 -9L5 -9L6 0Z", "#3f4c80"), ("fold", "M0 -9L9 -26",
            "#8a6a4a", 1.6)], 152, 432, 1))


def armless_chair(x, y, s=1):
    """A plain chair of wood, seen from the side; whoever sits on it looks to the left."""
    return draw([("fold", "M22 2L24 58M-22 2L-24 58M22 2L28 -58", "#7a4a35", 5), ("thing", "M-27 -2L27 -2L27 5L-27 5Z", "#9a6242"), ("fold",
        "M26 -52L24 -12M-22 36L23 36", "#7a4a35", 2.4)], x, y, s)
