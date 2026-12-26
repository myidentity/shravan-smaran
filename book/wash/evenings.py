"""The two pictures of Night Two in which it is told: the ring at the ashram, later in the evening, and the room at home, years after."""

from book.wash.brush import blob, closed, limb, path, rng
from book.wash.children import boy_kneeling
from book.wash.mother import ARM, local, mother_sitting
from book.wash.others import seat_back, seat_front
from book.wash.outdoors import ACROSS, NEAR_US, SKINS, ring_lamp, village
from book.wash.paper import PAPER, grad, picture, wash
from book.wash.people import draw
from book.wash.room import lamp, mat, room, shadow
from book.wash.shore import night_paint, night_sky, stars


# ---- 01. The ring again, and it is night; one of them has asked
def ring_by_night():
    r = rng(3)
    b = [night_sky(r, 342, 7), stars(r, 60, 280), village(r)]
    for i, (x, y, s, c, sh, who) in enumerate(ACROSS):
        asks, tells = i == 0, i == 2
        b.append(shadow(r, x, y, 30 * s, 5) + draw(seat_front(c, sh, who, SKINS[i], "aside" if tells else "open" if asks else "down",
            "open" if tells or asks else ""), x, y, s, seed=i + 2))
        if asks:  # his hand is up
            b.append(draw([("skin", limb("22,-40 31,-56 29,-80", 5.4, 4), SKINS[i]), ("skin", closed("26,-80 26,-89 30,-92 33,-87 32,-79"), SKINS[i]),
                ("cloth", limb("14,-50 23,-44 28,-54", 10, 8), c)], x, y, s, seed=5))
    b.append(ring_lamp())
    for i, (x, y, s, c, sh, who) in enumerate(NEAR_US):
        b.append(shadow(r, x, y, 40 * s, 7, op=.6) + draw(seat_back(c, sh, who, SKINS[i]), x, y, s, seed=i))
    return picture("".join(b), night_paint("#3f4c90", "#a48cb8") + grad("ground", (0, "#6a5f94", .85), (.4, "#b98a72", .7), (1, "#d9b48a", .1)))


# ---- 12. At home, years later: she tells it to him
def she_tells_it():
    """The room of Night One seen from its other side: everything is mirrored. The moon stands in the window."""
    r = rng(17)
    base, extra = room(r, "#ecc9a4", "#c0929a", "#cf9a72", ("#3a4a8a", "#6a6aa8"), "#a8574a", 190)
    b = [base, f'<circle cx="290.5" cy="226" r="6" fill="{PAPER}"/>', wash(path(blob(r, 356, 312, 80, 70), "#ffc95a"), "wet4", .9)]
    b.append(shadow(r, 160, 450, 150, 8, "#7a4a58") + mat(18, 292, 428, 457, "#b9b083") + lamp(352, 440, 1.06))
    seat, on_his_shoulder = (108, 448, 1.14), (221, 366)
    body = mother_sitting("reach", 10, "one knee up", hand=local(on_his_shoulder[0] - 5, on_his_shoulder[1] - 1, *seat, 1, 10), far=local(186, 388,
        *seat, 1, 10))
    b.append(draw(body[:-1], *seat, seed=1) + draw(boy_kneeling("30,-34", 0, "smile", "open"), 236, 450, 1.24, -1, seed=3) + draw(body[-1:], *seat,
        seed=9))
    b.append(draw([("skin", closed("-9,-6 0,-8 9,-5 14,0 12,4 5,3 -2,4 -9,3"), ARM), ("ink", "M5 -5L11 1M0 -6L6 2", .8)], *on_his_shoulder, 1.05,
        seed=2))
    b.append(draw([("skin", closed("-6,-5 3,-7 12,-9 14,-6 7,-2 12,0 10,3 2,3 -6,3"), ARM)], 187, 388, 1, seed=1))
    return picture(f'<g transform="translate(390 0) scale(-1 1)">{"".join(b)}</g>', extra)
