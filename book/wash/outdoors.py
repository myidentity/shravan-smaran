"""The pictures under the open sky: 01, 03, 05 and 07."""

import math

from book.wash.brush import band, blob, closed, leaves, line, mix, n, open_line, path, rng, smooth, strands
from book.wash.children import boy_side, mocker
from book.wash.others import chariot, horse, krishna, seat_back, seat_front, walker, women
from book.wash.paper import PAPER, grad, ink, keep_white, picture, wash
from book.wash.people import draw
from book.wash.room import shadow


# ---- 01. The ring at the ashram, night coming on
def village(r):
    """A few huts, one window of each lit, and trees; before them the ground they sit on."""
    b = [wash(path(band(r, lambda x: 296 - 14 * math.sin(x / 62 + 1), 340, wob=2), "#7a78a8"), "mid1", .6)]
    for x, y, s in ((60, 318, 1.2), (118, 322, .8), (352, 318, 1.1)):
        roof = f"M{x - 26 * s} {y}L{x - 13 * s} {y - 19 * s}L{x + 14 * s} {y - 19 * s}L{x + 26 * s} {y}Z"
        wall = f"M{x - 20 * s} {y}L{x + 20 * s} {y}L{x + 20 * s} {y + 15 * s}L{x - 20 * s} {y + 15 * s}Z"
        b.append(keep_white(roof) + keep_white(wall) + wash(path(roof, "#8a5a5a"), "cloth2")
            + wash(path(wall, "#c9a9a0"), "cloth3", .8) + ink(roof, w=.8, op=.5)
            + wash(path(f"M{x - 4 * s} {y + 3 * s}l{8 * s} 0l0 {9 * s}l{-8 * s} 0Z", "#ffb02e"), "cloth1"))
    b.append(wash("".join(path(blob(r, *m), "#4f7a72") for m in ((8, 292, 32, 28), (30, 304, 26, 18), (176, 312, 20, 12),
                    (300, 300, 24, 22), (386, 290, 26, 30))), "mid5", .8)
        + wash(leaves(r, [(8, 288, 32, 26), (386, 288, 24, 28), (300, 298, 22, 20)], ["#3f6a66", "#4f8a72"], 50), "small3", .8))
    b.append(wash(path(band(r, 336, 470, wob=2), "url(#ground)"), "big2", .95))
    b.append(wash(path(blob(r, 195, 388, 150, 40), "#ffcf6a"), "wet4", 1)
        + wash(path(blob(r, 195, 396, 80, 22), "#ffb84d"), "wet3", .7))
    return "".join(b)


WHITE = "#fdf6e8"
ACROSS = ((68, 384, .74, WHITE, "#6f8fb0", "cap"), (122, 372, .74, WHITE, None, "elder"),
    (195, 368, .86, "#fbe9c8", "#d98a3a", "man"), (268, 372, .74, WHITE, "#8aa06a", "moustache"),
    (322, 384, .74, WHITE, None, "cap"))  # Shyam is the one in the middle
NEAR_US = ((26, 424, 1.02, "#f6ead2", "#7a8ab8", "man"), (98, 448, 1.12, WHITE, None, "cap"),
    (290, 448, 1.12, "#f6ead2", "#b8604a", "man"), (364, 424, 1.02, WHITE, "#6f9a8a", "cap"))
SKINS = ("#9a6038", "#8f5634", "#a5673d", "#b9774a", "#8f5634")


def ring_lamp():
    """The lamp on the ground between them."""
    flame = path("M16 -8C10 -16 16 -23 17 -31C23 -23 25 -14 16 -8Z", "#ff9d2e")
    flame += path("M16 -9C13 -14 16 -18 17 -22C20 -17 20 -13 16 -9Z", "#fff3c4")
    return (f'<g transform="translate(195 406) scale(1.25)">'
        + draw([("thing", closed("-19,-9 -8,-7 8,-7 22,-11 18,-2 9,4 -9,4 -16,0"), "#a8503a")])
        + f'<g filter="url(#skin1)">{flame}</g></g>')


def ashram():
    r, b = rng(3), []
    b.append(wash(path(blob(r, 90, 150, 190, 62), "#7f8fc4"), "wet1", .85)
        + wash(path(blob(r, 320, 120, 150, 60), "#9a86c4"), "wet2", .8)
        + wash(path(blob(r, 200, 260, 250, 44), "#e8b48a"), "wet3", .7))
    b.append(village(r))
    for i, (x, y, s, c, sh, who) in enumerate(ACROSS):
        b.append(shadow(r, x, y, 30 * s, 5) + draw(seat_front(c, sh, who, SKINS[i], "open" if i == 2 else "down", "open"
                    if i == 2 else ""), x, y, s, seed=i + 2))
    b.append(ring_lamp())
    for i, (x, y, s, c, sh, who) in enumerate(NEAR_US):
        b.append(shadow(r, x, y, 40 * s, 7, op=.6) + draw(seat_back(c, sh, who, SKINS[i]), x, y, s, seed=i))
    return picture("".join(b), grad("ground", (0, "#8a7aa0", .75), (.4, "#c9a27a", .6), (1, "#d9b48a", 0)))


# ---- 03. The banyan and the vow
def banyan(r):
    """Its far leaves, its branches and the trunk of many roots grown together, its near leaves, the roots that hang in the air."""
    b = []
    far = [(60, 480, 84, 46), (170, 440, 100, 52), (290, 455, 100, 50), (384, 500, 96, 56), (410, 490, 60, 60)]
    b.append(wash("".join(path(blob(r, *m), "#a9c46a") for m in far), "big4", .95))
    limbs = ["M178 586C152 556 110 540 48 530", "M184 560C172 530 150 500 118 480", "M208 560C216 530 236 500 268 482",
        "M214 586C246 556 300 545 356 538"]
    trunk = strands(r, 196, 512, 656, 66, 25, 11, 9)
    b.append(wash(path(blob(r, 196, 540, 74, 26), "#4f8a58") + path(blob(r, 120, 536, 60, 14), "#5f9a5c")
            + path(blob(r, 280, 540, 60, 14), "#5f9a5c"), "mid2", .9))
    b.append('<g filter="url(#dry)">' + "".join(line(d, PAPER, w + 1) for d, t, w in trunk) + "</g>")
    branches = "".join(line(d, mix("#a98068", "#6a4b62", i / 4), w * k, stroke_dasharray=f"{q} 400")
        for i, (d, w) in enumerate(zip(limbs, (13, 9, 10, 13))) for k, q in ((1, 45), (.6, 80), (.35, 160)))
    bark = "".join(line(d, mix("#c09a78", "#6a4b62", (t + 1) / 2), w) for d, t, w in trunk)
    dark = "".join(line(d, mix("#b08a78", "#3f2850", (t + 1) / 2), w * (.2 + .14 * (t + 1))) for d, t, w in trunk)
    b.append(wash(branches + bark, "small2") + wash(dark, "small5", .75))
    mid = [(24, 505, 66, 32), (110, 500, 66, 34), (200, 486, 78, 42), (285, 500, 66, 34), (372, 520, 60, 34)]
    low = [(8, 528, 48, 18), (92, 528, 46, 15), (176, 520, 52, 17), (232, 524, 46, 17), (196, 536, 60, 15), (330, 540, 54, 17)]
    b.append(wash("".join(path(blob(r, *m, 13, .2), "#5f9a5c") for m in mid), "mid5", .85)
        + wash("".join(path(blob(r, *m, 12, .24), "#2f6660") for m in low), "mid6", .85))
    b.append(wash(leaves(r, far, ["#a9c46a", "#7fae5e"], 90), "small1", .8)
        + wash(leaves(r, mid + low, ["#3f7a55", "#2f6660", "#7fae5e"], 130), "small3", .8))
    roots = []
    for x, y, k in ((30, 540, 72), (46, 538, 46), (72, 542, 92), (104, 540, 60), (128, 536, 40), (262, 530, 48), (286, 536, 78),
        (308, 548, 52), (334, 552, 90), (364, 550, 62)):
        roots.append(smooth([(x, y), (x + r.gauss(0, 2), y + k * .4), (x + r.gauss(0, 3), y + k)], False))
    b.append(wash("".join(line(d, "#7a5a5c", r.uniform(1.6, 3.2)) for d in roots), "small4", .95)
        + ink(*roots[::2], *[smooth([(x, 578), (x - 2, 616), (x + (x - 196) * .35, 650)], False) for x in (182, 192, 203, 212)],
            w=.7, op=.6))
    return "".join(b)


def tree():
    r, b = rng(12), ['<g transform="translate(0 -350)">']
    b.append(wash(path(blob(r, 330, 424, 120, 42), "#7f9fb4"), "wet1", .7)
        + wash(path(blob(r, 60, 440, 120, 50), "#8fc0c2"), "wet3", .8)
        + wash(path(blob(r, 220, 590, 230, 34), "#a9d2c4"), "wet2", .8))
    b.append(wash(path(band(r, lambda x: 628 - 16 * math.sin(x / 70), 690, wob=3), "#8fb3b4"), "mid1", .55)
        + wash(path(band(r, lambda x: 654 - 5 * math.sin(x / 40 + 1), 712, wob=2), "url(#field)"), "mid3", .9))
    for x, y, s in ((22, 655, 1), (54, 660, .8), (352, 657, 1)):
        roof = f"M{x - 20 * s} {y}L{x - 11 * s} {y - 13 * s}L{x + 12 * s} {y - 13 * s}L{x + 20 * s} {y}Z"
        wall = f"M{x - 15 * s} {y}L{x + 15 * s} {y}L{x + 15 * s} {y + 10 * s}L{x - 15 * s} {y + 10 * s}Z"
        b.append(keep_white(roof) + keep_white(wall) + wash(path(roof, "#c4603f"), "small2")
            + wash(path(wall, "#e6cfa6"), "small3", .7) + ink(roof, w=.7, op=.5))
    b.append(wash(path(band(r, 696, 830, wob=2), "url(#earth)"), "big2", .95)
        + wash(path(blob(r, 200, 752, 180, 18), "#6f7f5a"), "mid4", .5))
    b.append('<g transform="translate(0 50)">' + banyan(r) + "</g>")
    # one behind the tree, going the other way round
    b.append(women(dict(sari="#d9a13a", border="#8a2f4a", blouse="#5a6aa8"), 272, 704, .62, -1, 2)
        + women(dict(sari="#b8604a", border="#e2a63a", blouse="#3f6a8a", holds="pot"), 126, 702, .6, -1, 3))
    seat = "M112 706C112 694 280 694 280 706L284 730C270 744 122 744 108 730Z"
    b.append(keep_white(seat) + wash(path(seat, "#b9a9a6"), "cloth2", .9)
        + wash(path("M108 722C140 736 250 736 283 722L284 730C270 744 122 744 108 730Z", "#6f6484"), "small2", .6)
        + ink(seat,
            "M112 708C130 717 262 717 280 708M110 721C140 732 250 732 282 721M140 715L139 727M172 717L172 730M206 718L206 730"
            "M240 717L241 728M156 729L155 741M190 731L190 743M224 731L225 742",
            op=.6, w=.8))
    # and round the front: young, stout, old, and one with folded hands
    ring = [(dict(sari="#4f8f92", border="#e2a63a", blouse="#8a2f4a", holds="folded"), 44, 752, .86, 1),
        (dict(sari="#c23a55", border="#efc06a", blouse="#2f6f5f", build=1.22), 118, 786, 1.08, 1),
        (dict(sari="#8f86a8", border="#7a3a5a", blouse="#c9a06a", old=True, holds="stick"), 206, 794, 1.06, 1),
        (dict(sari="#5f9a4c", border="#c23a55", blouse="#e8a24a", build=.92, holds="pot"), 284, 780, 1.04, 1),
        (dict(sari="#e0a23a", border="#a8324a", blouse="#6a3a78", holds="folded"), 350, 754, .88, 1)]
    for i, (a, x, y, s, f) in enumerate(ring):
        b.append(shadow(r, x + 10, y, 24 * s, 4) + women(a, x, y, s, f, i + 1))
    b.append(wash("".join(path(blob(r, r.uniform(0, 390), r.uniform(712, 810), r.uniform(.8, 2.2), r.uniform(.6, 1.6), 6),
                    "#6f7f5a") for _ in range(40)), "small5", .6))
    return picture("".join(b) + "</g>", grad("earth", (0, "#c9a26a", .9), (.45, "#dcb888", .6), (1, "#e9cfa6", 0))
        + grad("field", (0, "#a9cf7a", 1), (1, "#6fa86a", .8)))


# ---- 05. "Children will laugh at me"
def house():
    """The corner of a house he stands by: wall, door, step, tiled roof, the post of the veranda."""
    b = []
    wall = "M322 566L400 554L400 806L322 802Z"
    b.append(keep_white(wall) + wash(path(wall, "url(#mud)"), "wall1") + ink("M322 566L322 802", op=.5)
        + wash(path("M322 778L400 780L400 806L322 802Z", "#a8574a"), "wall2", .7))
    door = "M352 618L394 614L394 806L352 803Z"
    b.append(wash(path(door, "#5a3350"), "cloth2", .9) + ink("M348 612L396 608M352 618L352 803M373 617L373 804", op=.6))
    step = "M236 804L400 800L400 860L218 860Z"
    b.append(keep_white(step) + wash(path(step, "url(#step)"), "mid5", .85) + ink("M236 804L396 800", op=.7))
    roof = "M206 576L292 484L420 466L420 562L334 572Z"
    b.append(keep_white(roof) + wash(path(roof, "#c9583a"), "mid6", .95)
        + wash(path("M206 576L221 560L420 540L420 562L334 572Z", "#6a2f55"), "small1", .7))
    ribs = [f"M{n(292 + i * 17)} {n(484 - i * 2.4)}L{n(206 + i * 25)} {n(576 - i * 1.7)}" for i in range(9)]
    tiles = [
        smooth([(206 + 86 * t + k * 25 * (1 - .32 * t), 576 - 92 * t - (k % 2) * 1.5 - k * 1.9) for k in range(9)], False)
        for t in (.03, .22, .42, .62, .82)
    ]
    b.append(ink(*ribs, w=.8, op=.55) + ink(*tiles, w=.7, op=.5))
    post = "M300 570L312 569L313 804L299 805Z"
    b.append(keep_white(post) + wash(path(post, "#8a4f3a"), "cloth4")
        + wash(path("M307 570L312 569L313 804L308 804Z", "#4b2360"), "cloth2", .8) + ink(post, "M294 576L318 574", op=.7))
    return "".join(b)


AIR_ROOTS = ((102, 24), (110, 34), (118, 20), (158, 22), (166, 36), (176, 22))  # of the tree far off: where, how long


def laughed_at():
    r, b = rng(23), ['<g transform="translate(0 -362)">']
    b.append(wash(path(blob(r, 90, 560, 210, 70), "#f59a4a"), "wet1", .95)
        + wash(path(blob(r, 300, 490, 170, 60), "#ee8a90"), "wet2", .75)
        + wash(path(blob(r, 60, 440, 180, 40), "#c79ac4"), "wet3", .65)
        + wash(path(blob(r, 120, 610, 200, 34), "#ffc94d"), "wet4", .8))
    b.append(f'<circle cx="40" cy="596" r="20" fill="{PAPER}" filter="url(#sun)"/>'
        + wash(path(band(r, lambda x: 638 - 12 * math.sin(x / 60 + 2), 690, wob=2), "#9a86b4"), "mid1", .7))
    crown = [(96, 600, 22, 15), (122, 588, 28, 18), (150, 590, 28, 18), (178, 602, 22, 14), (136, 604, 40, 12)]
    b.append(wash("".join(path(blob(r, *m), "#8fa06a") for m in crown), "mid3", .8)
        + wash("".join(path(blob(r, x, y + 5, rx * .8, ry * .6), "#6a5a86") for x, y, rx, ry in crown), "mid5", .7)
        + wash(leaves(r, crown, ["#5f7a6a", "#4b3f6a"], 46, (1.2, 2.6)), "small2", .9))
    b.append(wash("".join(line(d, "#4b3055", w) for d, t, w in strands(r, 137, 610, 662, 9, 6, 5, 3))
            + "".join(line(f"M{x} 612L{x + .5} {612 + k}", "#4b3055", 1.2) for x, k in AIR_ROOTS), "small4"))
    b.append(wash(path(band(r, lambda x: 664 + 4 * math.sin(x / 50), 830, wob=2), "url(#field)"), "mid4", .9))
    for x, c in ((104, "#c23a55"), (117, "#e8a24a"), (160, "#6a5aa8"), (172, "#c23a55")):
        b.append(draw(walker(c, "#ffe9b0", c), x, 672, .2, 1 if x < 130 else -1, seed=x))
    lane = "M133 672C140 690 104 700 96 722C84 752 130 770 190 800L330 850L-20 850C0 800 20 760 60 722C88 700 122 692 127 672Z"
    b.append(keep_white(lane, .8) + wash(path(lane, "url(#lane)"), "mid2", .8)
        + wash(leaves(r, [(26, 716, 40, 10), (200, 706, 40, 10), (250, 736, 40, 12)], ["#6f8a5a", "#5a6a7a"], 50, (2, 5)),
            "small1", .8))
    b.append(house())
    # the children on their way to school, laughing at him
    kids = [("#8fb3c4", "hands", "#8f5634", 40, 768, .84), ("#e6b36a", "holds", "#a5673d", 86, 778, .94),
        ("#d98a8a", "points", "#8f5634", 140, 790, 1.02)]
    for i, (c, pose, sk, x, y, s) in enumerate(kids):
        b.append(shadow(r, x + 14, y, 26 * s, 4) + draw(mocker(c, pose, sk), x, y, s, seed=i))
    # and he, turned away from them, his head down
    b.append(wash(path("M262 812C292 808 342 818 400 836L398 844C340 830 296 822 262 818Z", "#4b3f78"), "mid3", .7)
        + draw(boy_side(30, "down", "sad", "shut"), 262, 814, 1.32, seed=4))
    return picture("".join(b) + "</g>",
        '<filter id="sun" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="1.6"/></filter>'
        + grad("field", (0, "#c9b45a", .95), (.6, "#a9b46a", .7), (1, "#a9b46a", 0))
        + grad("lane", (0, "#f3b27a", .9), (.6, "#e6a98a", .5), (1, "#e6b9a8", .1))
        + grad("mud", (0, "#d3a08a", 1), (1, "#dba888", 1)) + grad("step", (0, "#b98a94", .8), (1, "#d9b3a6", .1)))


# ---- 07. Krishna drives the horses
def horses():
    r, b = rng(41), []
    b.append(wash(path(blob(r, 60, 210, 120, 80), "#ffc24d"), "wet1", .95)
        + wash(path(blob(r, 340, 140, 100, 52), "#5f7fc0"), "wet2", .75)
        + wash(path(blob(r, 310, 270, 140, 40), "#f0a070"), "wet3", .8)
        + wash(path(blob(r, 120, 90, 150, 26), "#a89ad0"), "wet4", .6))
    b.append(f'<circle cx="124" cy="262" r="58" fill="{PAPER}" opacity=".75" filter="url(#sun)"/>')
    b.append(wash(path(band(r, lambda x: 366 + 6 * math.sin(x / 45), 470, wob=3), "url(#plain)"), "big2", .95)
        + wash(path(blob(r, 60, 430, 130, 20), "#d99a6a"), "wet2", .8)
        + wash(path(blob(r, 250, 444, 150, 10), "#8a5a78"), "mid4", .6))
    body, wheel = chariot()
    # the pennant and the canopy's pole
    b.append(draw([("fold", open_line("38,380 34,280 36,176"), "#7a4a35", 4),
                ("cloth", "M36 178C52 170 62 188 80 180C94 174 100 182 108 180C96 192 92 204 76 204C60 206 52 200 36 208Z",
                    "#ee7a3a"), ("shade", "M36 196C52 190 62 202 80 196L92 196C84 206 60 206 36 208Z", "#a8324a", .5)]))
    b.append(draw(horse("#d3d8ec", "#4f6fb0", True), 306, 412, .92, seed=6)
        + draw(horse("#e2e5f2", "#e0a030", False), 296, 425, 1.03, seed=4)
        + draw(horse("#f3f1ee", "#c23a4a", True), 268, 440, 1.16, seed=1))
    b.append(draw(body, 90, 432, 1.18, seed=2) + draw(krishna(), 104, 358, 1.12, seed=1) + draw(wheel, 82, 446, 1.12, seed=3))
    b.append(draw([("fold", open_line("146,298 200,318 262,330 344,362"), "#7a2f3a", 1.7),
                ("fold", open_line("148,302 210,326 280,340 350,356"), "#7a2f3a", 1.5)]))
    b.append(wash(path(blob(r, 30, 446, 60, 14), "#e6b98a") + path(blob(r, 150, 452, 60, 9), "#e6b98a"), "wet3", .9))
    return picture("".join(b),
        '<filter id="sun" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="5"/></filter>'
        + grad("plain", (0, "#e8a860", .9), (.5, "#e6b47a", .6), (1, "#ecc79a", 0)))
