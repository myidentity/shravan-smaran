"""The pictures of Night Two under the open sky: on the way, at the shore, on the water."""

import math

from book.wash.aboard import HULL, water_before
from book.wash.boats import boatman, launch, oar, rower, steamer
from book.wash.brush import blob, leaves, path, rng
from book.wash.children import boy_from_behind
from book.wash.carts import bullock, cart, porter
from book.wash.mother import mother_from_behind
from book.wash.others import women
from book.wash.paper import grad, ink, keep_white, picture, wash
from book.wash.people import draw
from book.wash.room import shadow
from book.wash.shore import foam, fort, hill, hundred_moons, lighthouse, moon, night_paint, night_sky, palm, red_light, sea, spray, stars, waves


# ---- 02. A row of carts on the way to the harbour
def a_cart(x, y, s, flip=1, aboard=False, seed=1):
    """The cart and its two bullocks, one behind the other."""
    at_x = lambda v: x + v * s * flip
    ropes = ink(f"M{at_x(90):.1f} {y - 87 * s:.1f}Q{at_x(140):.1f} {y - 70 * s:.1f} {at_x(212):.1f} {y - 50 * s:.1f}", w=max(.5, 1.3 * s), op=.8)
    far, near = draw(bullock("#e2dcd6", "#e0a030", 1), x + 152 * s * flip, y - 7 * s, s * .98, flip, seed=seed), draw(bullock(), x + 142 * s * flip,
        y, s, flip, seed=seed + 1)
    return far + draw(cart(aboard), x, y, s, flip, seed=seed) + near + ropes


def carts():
    r = rng(71)
    b = [wash(path(blob(r, 90, 190, 180, 60), "#8fc0d8"), "wet1", .8) + wash(path(blob(r, 320, 150, 150, 50), "#a9c4e0"), "wet2", .8)
        + wash(path(blob(r, 260, 262, 200, 36), "#ffd98a"), "wet3", .85)]
    b.append(sea(r, 296, 340) + waves(r, 300, 322, 10, x0=160, x1=290))
    b.append(hill(r, "M420 262C370 268 330 286 290 292C262 298 244 304 226 306L226 344L420 344Z", "#7f9aa8", "mid2"))
    b.append(hill(r, "M-30 312C40 300 100 318 170 316C250 312 330 292 420 300L420 500L-30 500Z", "url(#green)", "mid4"))
    b.append(wash("".join(path(blob(r, *m), c) for *m, c in ((22, 304, 40, 24, "#5f9a5c"), (60, 312, 26, 15, "#7fae5e"), (372, 298, 36, 26,
        "#5f9a5c"), (340, 308, 22, 14, "#7fae5e"))), "mid5", .85)
        + wash(leaves(r, [(20, 302, 40, 24), (372, 296, 36, 26)], ["#3f7a55", "#7fae5e", "#2f6660"], 70), "small3", .8))
    road = ("M196 318C240 322 330 328 344 340C356 354 250 362 120 384C40 398 -10 410 -40 424L-40 500L430 500L430 440C340 430 250 420 252 404"
            "C262 384 420 372 398 340C384 322 260 316 208 314Z")
    b.append(keep_white(road, .9) + wash(path(road, "url(#red)"), "mid2", .95))
    b.append(a_cart(262, 326, .2, -1, seed=5) + a_cart(332, 344, .3, -1, seed=3))
    for x, y, s, c in ((226, 326, .2, "#c23a55"), (292, 332, .22, "#e8a24a"), (302, 344, .26, "#5f7fb0")):
        b.append(women(dict(sari=c, border="#ffe9b0", blouse=c), x, y, s, -1))
    for x, y, s in ((318, 330, .22), (358, 346, .3), (314, 343, .27), (244, 330, .21)):
        b.append(draw(porter(bundle="#a9607a" if x % 4 else "#5f7fb0"), x, y, s, -1, seed=x))
    b.append(wash(leaves(r, [(200, 366, 60, 8), (330, 392, 50, 10), (40, 384, 50, 8)], ["#6f8a4a", "#4f7a4a"], 60, (2, 5)), "small1", .8))
    b.append(shadow(r, 150, 440, 60, 7, "#6a3f58") + shadow(r, 300, 440, 70, 6, "#6a3f58") + shadow(r, 34, 442, 26, 5, "#6a3f58"))
    b.append(draw(porter(), 34, 440, .98, seed=4) + a_cart(136, 438, 1.06, 1, True, seed=2))
    return picture("".join(b), grad("water", (0, "#6fa8c4", .9), (1, "#5f94b8", .9)) + grad("green", (0, "#a9c46a", .95), (1, "#c4c47a", .8))
        + grad("red", (0, "#d98a5a", .8), (.4, "#cf7a50", .9), (1, "#dba07a", .55)))


# ---- 03. No jetty: whoever wants to go aboard is carried through the water
def in_the_water(r, who, x, y, s, flip=1, seed=1):
    """Whoever stands in it, cut off by the water at y, a ring of foam round him."""
    cut = f'<clipPath id="w{seed}"><path d="M-40 -40L430 -40L430 {y}L-40 {y}Z"/></clipPath>'
    before = [(x + math.cos(a) * 17 * s, y - 1 + math.sin(a) * 4 * s) for a in [i * math.pi / 5 for i in range(6)]]
    under = wash(path(blob(r, x, y + 9 * s, 11 * s, 8 * s, 9, .2), "#5a3a4a"), "small2", .5)
    return under + cut + f'<g clip-path="url(#w{seed})">{draw(who, x, y, s, flip, seed=seed)}</g>' + foam(r, before, 1.5) + foam(r, [(x + 14 * s,
        y + 6 * s), (x + 34 * s, y + 5 * s)], 1.2)


def carried():
    r = rng(83)
    b = [wash(path(blob(r, 80, 180, 180, 56), "#7f8fc4"), "wet1", .85) + wash(path(blob(r, 320, 160, 150, 56), "#9a86c4"), "wet2", .8)
        + wash(path(blob(r, 250, 256, 230, 40), "#f0a070"), "wet3", .85) + wash(path(blob(r, 120, 282, 150, 18), "#ffc97a"), "wet4", .8)]
    b.append(sea(r, 298) + wash(path(blob(r, 210, 316, 130, 12), "#ffb98a"), "wet2", .7) + waves(r, 304, 440, 52))
    b.append(hill(r, "M420 280C380 284 350 292 318 300L420 302Z", "#8a86b0", "mid2"))
    b.append(launch(278, 362, .95, "riding", r) + foam(r, [(190, 368), (230, 372), (284, 374), (330, 371), (366, 364)], 2))
    b.append(in_the_water(r, boatman(passenger="woman"), 182, 386, .84, 1, 5))
    b.append(in_the_water(r, boatman("#e0a030", mouth="laugh"), 262, 404, .9, -1, 7))
    b.append(in_the_water(r, boatman(passenger="boy"), 112, 420, 1.24, 1, 3))
    sand = "M-30 404C20 408 60 424 92 442C130 458 220 466 420 474L420 500L-30 500Z"
    b.append(keep_white(sand) + wash(path(sand, "url(#sand)"), "mid3", .95) + foam(r, [(-10, 404), (30, 411), (64, 427), (96, 444), (150, 457), (220,
        464), (310, 469), (410, 474)], 3.2))
    b.append(shadow(r, 34, 446, 24, 4) + draw(porter("#dfe3e6", "#c8433f", "#5f7fb0"), 30, 446, .92, seed=6))
    return picture("".join(b), grad("water", (0, "#a9a0c4", .8), (.35, "#6f8ab4", .9), (1, "#4a6a9a", .95)) + grad("sand", (0, "#d9b48a", .95), (1,
        "#c9a08a", .8)))


# ---- 04. The palms at the shore, the sea before them, the old fort
def palms():
    r = rng(91)
    b = [wash(path(blob(r, 110, 170, 190, 60), "#8fc4dc"), "wet1", .85) + wash(path(blob(r, 330, 200, 140, 60), "#a9d0e0"), "wet2", .85)
        + wash(path(blob(r, 260, 278, 200, 24), "#ffe2a8"), "wet3", .8)]
    b.append(sea(r, 312) + fort(r, 300, 318))
    b.append(waves(r, 322, 430, 60, dark="#2f6f94", x0=60))
    for y, x0, k in ((356, 250, 2.4), (384, 196, 3.4), (414, 150, 4.6)):
        b.append(foam(r, [(x, y + 5 * math.sin(x / 26 + y) - 5) for x in range(x0, 420, 18)], k))
        b.append(spray(r, x0 + 110, y - 4, 50, 16, 26))
    sand = "M-30 372C60 372 130 384 160 404C190 424 250 440 420 446L420 500L-30 500Z"
    b.append(keep_white(sand) + wash(path(sand, "url(#sand)"), "mid3", .95) + foam(r, [(126, 384), (158, 402), (190, 422), (240, 436), (320, 443),
        (410, 446)], 4))
    b.append(wash(leaves(r, [(40, 372, 70, 14), (110, 386, 34, 8)], ["#5f9a5c", "#3f7a55", "#7fae5e"], 90, (2, 5)), "small3", .85))
    b.append(wash("".join(path(blob(r, *m), "#7fae7a") for m in ((6, 326, 40, 22), (44, 336, 40, 18), (86, 350, 30, 14))), "mid5", .6))
    b += [palm(r, x, 372 + x / 9, high, 22, .62, "#8fb88a", "#5f8f7a", "#a98f86", 16) for x, high in ((-4, 84), (16, 66), (38, 92), (60, 70), (84,
        82), (104, 58))]
    grove = ((-8, 386, 150, 16, .92), (22, 380, 196, 34, 1), (44, 392, 118, 34, .9), (78, 388, 172, 44, 1.05), (66, 398, 92, 40, .84), (112, 400, 132,
        56, 1.05), (20, 414, 128, 26, 1.1), (138, 414, 96, 52, .95))
    b += [palm(r, x, y, high, lean, s, wind=16) for x, y, high, lean, s in grove]
    b.append(wash(path(blob(r, 90, 424, 90, 7), "#7a6a8a"), "mid2", .4))
    return picture("".join(b), grad("water", (0, "#6fb4c4", .9), (.4, "#4f9ab4", .95), (1, "#5fa8b8", .9)) + grad("sand", (0, "#e6c48a", .95), (1,
        "#e9cfa6", .6)))


# ---- 05. The lighthouse on its high hill
def red_lamp():
    r = rng(52)
    rays, paint = red_light(258, 262, 280, 24, (10, 188))
    b = [night_sky(r, 384), stars(r, 46, 300), sea(r, 378), waves(r, 388, 474, 46), rays]
    far = "M-30 386C10 368 44 364 84 370C110 374 128 380 144 386Z"
    b.append(hill(r, far, "#7f7aa8", "mid2"))
    high = ("M104 462C126 440 142 414 158 398C172 384 176 364 196 354C212 346 228 338 242 336L278 336C298 340 314 356 330 362"
        "C352 370 372 390 420 398L420 462C330 472 192 472 104 462Z")
    b.append(hill(r, high))
    bushes = [(206, 370, 24, 9), (306, 366, 30, 9), (346, 394, 40, 12), (246, 350, 26, 5), (180, 404, 20, 12)]
    b.append(wash(leaves(r, bushes, ["#3f5a5a", "#4a4f7a"], 64, (2, 5)), "small3", .8))
    b.append(ink("M178 392C192 386 202 386 212 380M228 412C246 404 266 406 284 398M154 424C172 418 186 420 200 414"
            "M296 422C316 416 336 418 352 412M258 440C280 434 302 436 318 430M212 436C222 432 230 433 238 430", w=.9, op=.5))
    b.append(lighthouse(258, 339, 1.1))
    return picture("".join(b), night_paint() + paint + grad("hill", (0, "#7a7a78", .95), (.45, "#5a5a7a", .95), (1, "#3f4470", 1)))


# ---- 06. The moon over the sea, and a hundred moons on the water
def many_moons():
    r = rng(103)
    rays, paint = red_light(52, 291, 120, 20, (6, 190))
    b = [night_sky(r, 336, 4), stars(r, 60, 300), moon(256, 276, 26), sea(r, 328), waves(r, 334, 474, 44, strong=.45)]
    b.append(rays + hill(r, "M-30 346C-6 336 14 322 34 318L70 318C92 324 112 338 142 346Z", "#5a5a86", "mid2") + lighthouse(52, 320, .4))
    b.append(hundred_moons(r, 256, 333, 470, 150, (18, 120), (1.5, 7.4)))
    b.append(launch(104, 392, .62, "rowing", r) + foam(r, [(42, 396), (80, 399), (120, 400), (164, 396)], 1.8))
    return picture("".join(b), night_paint("#3f4f94", "#8f8cc0", "#5a78b0", "#2f4684") + paint)


# ---- 08. From the boat: the lights of the shore, and far out the steamer with its lamp
def lamps(r, dots):
    """Oil lamps far off: a warm dot, a little of its light round it and on the water."""
    out = ""
    for x, y, w in dots:
        out += f'<circle cx="{x}" cy="{y}" r="{w * 3.4}" fill="#ffb84d" opacity=".55" filter="url(#dim)"/>'
        out += f'<circle cx="{x}" cy="{y}" r="{w}" fill="#ffe08a"/>'
        out += wash(path(blob(r, x, y + 16, w * .9, 7, 8, .2), "#ffc96a"), "small2", .8)
    return out


def steamer_far_out():
    r = rng(117)
    b = [night_sky(r, 330, 6), stars(r, 50, 296), sea(r, 326), waves(r, 332, 420, 40, strong=.55)]
    shore = "M-30 318C10 312 60 316 100 322C126 326 146 330 168 334L168 338L-30 344Z"
    b += [palm(r, x, y, high, lean, .3, "#4a6a78", "#33506a", "#4a4a6a") for x, y, high, lean in ((8, 320, 44, 6), (24, 321, 54, 9), (44, 322, 40, 8),
        (62, 322, 50, 10))]
    b.append(hill(r, shore, "#5a5478", "small4"))
    b.append(a_cart(78, 332, .19, 1, seed=3) + a_cart(20, 337, .21, 1, seed=6))
    b.append(lamps(r, ((8, 330, 1.8), (66, 322, 2), (116, 326, 1.7), (150, 331, 1.8))))
    b.append(steamer(r, 292, 329, .68))
    b.append(draw(boy_from_behind(), 196, 446, 1.12, seed=2))
    b.append(draw(rower(hands="40,-46"), 352, 444, .94, -1, seed=3) + draw(mother_from_behind(), 96, 448, 1.12, seed=4))
    b.append(water_before(r, (300, 448), 8) + oar(312, 398, 290, 464))
    dim = '<filter id="dim" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="2.6"/></filter>'
    return picture("".join(b), night_paint() + HULL + dim)
