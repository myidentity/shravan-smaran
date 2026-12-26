"""The rowing boats, the men who row them, and the steamer."""

from book.wash.brush import HAIR, blob, closed, corners, limb, mix, open_line, path
from book.wash.children import boy_astride
from book.wash.others import seat_front
from book.wash.paper import ink, keep_white, wash
from book.wash.passengers import woman_front
from book.wash.people import SKIN, at, draw, head

SAILOR, WOOD = "#7a4a30", "#8a5236"


def headcloth(c):
    return [("cloth", closed("-13,-2 -13,-11 -4,-17 7,-14 10,-7 3,-6.5 -6,-3"), c), ("cloth", closed("-12,-5 -17,0 -18,9 -13,8 -11,1"), c),
        ("fold", open_line("8,-10 -2,-10 -12,-5"), mix(c, HAIR, .4), .9)]


def rower(c="#c8433f", hands="42,-58", bend=0, mouth="", cloth="#e6d6b4"):
    """Sitting at his oar, bare to the waist, looking to the right; both hands at `hands`. Behind his arms is room for the oar."""
    x, y = (float(v) for v in hands.split(","))
    far, near = f"6,-66 {x * .5 + 6:.0f},{y + 2:.0f} {x + 5:.0f},{y - 3:.0f}", f"-2,-65 {x * .45:.0f},{y + 8:.0f} {hands}"
    up = [("skin", limb(far, 7, 5), SAILOR), ("skin", limb("2,-74 5,-86", 9, 8), SAILOR),
        ("skin", closed("-14,-24 -17,-46 -15,-67 -5,-77 8,-75 14,-62 12,-42 10,-24"), SAILOR),
        ("shade", closed("-14,-24 -17,-46 -15,-67 -8,-75 -9,-50 -4,-24"), HAIR, .3), ("fold", open_line("9,-62 6,-52 9,-42"), "#5a3022", .9),
        at(7, -96, 1.12, head("side", "man", eyes="open", mouth=mouth, skin=SAILOR) + headcloth(c)), ("skin", limb(near, 8.5, 5.5), SAILOR)]
    return [("cloth", closed("-24,-4 -26,-20 -12,-31 12,-31 34,-24 44,-11 36,0 6,2"), cloth), ("shade",
            closed("-24,-4 -6,-10 24,-10 44,-11 36,0 6,2"), "#7a6a9a", .4), ("at", (0, -20, 1, 1, bend), [("at", (0, 20, 1, 1, 0), up)])]


def oar(x0, y0, x1, y1, w=4):
    """From the hands to the water, the blade at its end."""
    dx, dy = x1 - x0, y1 - y0
    m = (dx * dx + dy * dy) ** .5
    ux, uy = dx / m, dy / m
    neck = (x1 - ux * 34, y1 - uy * 34)
    beside = lambda at, far: (at[0] - uy * far, at[1] + ux * far)
    blade = corners([beside(neck, 2), beside((x1, y1), 6), beside((x1, y1), -6), beside(neck, -2)])
    pole = corners([beside((x0, y0), w / 2), beside(neck, w / 2), beside(neck, -w / 2), beside((x0, y0), -w / 2)])
    return keep_white(pole) + keep_white(blade) + wash(path(pole, "#a8703f"), "cloth2") + wash(path(blade, "#a8703f"), "cloth3") + ink(pole, blade,
        w=.7, op=.55)


def near_side(top="M-20 414C80 422 250 420 420 398", foot="C260 452 90 462 -20 452Z", colour=WOOD):
    """The side of the boat that is next to us: a broad gunwale, and the planks under it down to the water."""
    x, y = top.split("C")[1].split()[-2:]
    side = f"{top}L{x} {float(y) + 40:.0f}{foot}"
    lift = lambda k: f'<g transform="translate(0 {k})">{path(top, stroke="#3f2436", stroke_width=1.3)}</g>'
    rail, cover = (f'<g transform="translate(0 5)">{path(top, stroke=c, stroke_width=w)}</g>' for c, w in (("#b9805a", 11), ("#fcf7ec", 12)))
    return (keep_white(side) + wash(path(side, colour), "wall2", .95) + wash(path(side, "url(#hull)"), "mid2", .8)
        + f'<g filter="url(#dry)">{cover}</g>' + wash(rail, "small2") + f'<g filter="url(#ink)" opacity=".6">{lift(-1)}{lift(11)}{lift(24)}</g>')


def far_side(rail, inside, colour="#6f4238"):
    """The other side, seen from within, and the floor of the boat between the two."""
    return (keep_white(inside) + wash(path(inside, colour), "wall3") + f'<g filter="url(#dry)">{path(rail, stroke="#fcf7ec", stroke_width=11)}</g>'
        + wash(path(rail, stroke="#a8705a", stroke_width=9), "small4") + ink(rail, w=1, op=.5))


# ---- those who carry others through the water, and the boat they carry them to
def woman_carried(sari="#c2603f", border="#e8b85a", blouse="#3f6a6a"):
    """On one shoulder of the man who carries her, which is at 0, 0; looking to the right."""
    dark = mix(sari, HAIR, .5)
    return [("skin", limb("14,14 15,24 20,26", 5, 3.4), SKIN), ("cloth", closed("-15,0 -16,-12 -4,-18 10,-14 19,-4 20,14 14,19 8,14 6,4 -6,4"), sari),
        ("edge", open_line("20,12 14,19 8,14"), border, 2),
        ("skin", limb("1,-48 3,-57", 7, 6), SKIN), ("cloth", closed("-10,-12 -12,-30 -9,-44 -1,-50 7,-47 10,-34 9,-13 0,-10"), blouse),
        ("cloth", closed("-10,-10 -13,-30 -10,-45 -3,-51 3,-44 9,-28 11,-12 2,-8"), sari), ("edge", open_line("-2,-50 4,-42 10,-26 11,-12"), border,
        1.8),
        ("fold", open_line("-7,-44 -7,-28 -3,-12"), dark, .9), at(4, -66, .9, head("side", "woman", eyes="open", skin=SKIN)), ("skin",
        limb("2,-40 13,-32 15,-20", 5.4, 4.2), SKIN)]


def boatman(c="#c8433f", passenger=None, mouth=""):
    """Up to his waist in the water, which is at 0, 0; looking to the right. `passenger`: nobody, boy, woman."""
    body = [("skin", closed("-10,10 -11,-12 -15,-34 -8,-48 7,-49 14,-38 11,-16 9,10"), SAILOR), ("shade",
        closed("-10,10 -11,-12 -15,-34 -8,-47 -7,-24 -4,8"), HAIR, .25),
        ("fold", open_line("11,-34 5,-31 2,-34"), "#5a3022", .9), ("fold", open_line("9,-20 8,-10"), "#5a3022", .8)]
    face = [("skin", limb("2,-46 4,-57", 9, 8), SAILOR), at(6, -67, 1.06, head("side", "man", eyes="open", mouth=mouth, skin=SAILOR) + headcloth(c))]
    if not passenger:
        return [("skin", limb("6,-42 26,-44 36,-62", 7, 4.6), SAILOR)] + body + face + [("skin", limb("-3,-42 -8,-22 6,-10", 8, 5.4), SAILOR)]
    rider = at(-9, -50, .82, boy_astride()) if passenger == "boy" else at(-9, -50, .9, woman_carried())
    return body + face + [rider, ("skin", limb("-6,-41 6,-23 13,-34", 7.5, 5), SAILOR)]


def launch(x, y, s, how, r):
    """One of the rowing boats, seen from the side and whole, its bow to the right. `how`: riding, half full; rowing, packed, its men at the oars."""
    hull = "M-104 -30C-70 -22 40 -20 92 -34L112 -52C110 -30 100 -8 84 2C40 9 -50 9 -84 3C-96 -6 -102 -18 -104 -30Z"
    dark = "M-98 -14C-40 -4 50 -4 104 -22C100 -8 94 -2 84 2C40 9 -50 9 -84 3C-92 -2 -96 -8 -98 -14Z"
    folk = [(-62, .42, seat_front("#f6ead2", None, "cap")), (-38, .42, woman_front("#5f7fb0", "#e0a030", "#8a2f4a"))]
    if how == "rowing":
        folk += [(-12, .42, seat_front("#e6d3b0", "#b8604a", "elder")), (12, .42, woman_front("#2f7f80", "#e0a030", "#8a2f4a")), (34, .42,
            seat_front("#f6ead2", "#7a8ab8"))]
    out = "".join(draw(who, px, -16, k, seed=i) for i, (px, k, who) in enumerate(folk))
    out += draw(rower("#c8433f", "38,-50"), 70 if how == "rowing" else 58, -16, .5, -1, seed=4)
    if how == "rowing":
        out += draw(rower("#e0a030", "38,-50"), -84, -16, .5, 1, seed=5)
    out += keep_white(hull) + wash(path(hull, WOOD), "cloth2") + wash(path(dark, "#3f2448"), "cloth4", .7) + ink(hull,
        "M-102 -22C-50 -12 50 -12 108 -36", w=1, op=.65)
    if how == "rowing":
        out += oar(52, -40, 24, 14, 2.6) + oar(-66, -40, -44, 14, 2.6)
    return f'<g transform="translate({x} {y}) scale({s})">{out}</g>'


def steamer(r, x, y, s):
    """Far out, dark against the sky: one funnel and its smoke, two masts, and the lamp at the top."""
    hull = "M-62 -14L-54 0L50 0L64 -17L40 -15L-40 -13Z"
    house = "M-34 -14L-34 -22L26 -23L26 -15Z"
    funnel = "M-8 -22L-6 -44L6 -44L6 -22Z"
    smoke = path(blob(r, 26, -56, 26, 6, 9, .3), "#5a4a6a") + path(blob(r, 58, -66, 34, 8, 9, .3), "#6a5a7a")
    masts = "M34 -16L36 -64M-42 -14L-41 -56M36 -60L62 -17M-41 -54L-60 -14"
    lamp = '<circle cx="36" cy="-65" r="15" fill="#ffd97a" opacity=".85" filter="url(#dim)"/><circle cx="36" cy="-65" r="3.6" fill="#fff3c4"/>'
    body = "".join(keep_white(d) for d in (hull, house, funnel)) + wash(path(hull, "#4a4670"), "cloth1") + wash(path(house, "#7f7aa0"),
        "cloth2") + wash(path(funnel, "#8a4650"), "cloth3")
    return f'<g transform="translate({x} {y}) scale({s})">{wash(smoke, "small6", .7)}{ink(masts, w=1.2, op=.8)}{body}{ink(hull, funnel, w=.8,
        op=.6)}{lamp}</g>'
