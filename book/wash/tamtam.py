"""By the light of the morning he drives himself to his work; in the dusk he comes home on the same road. The horse, his light cart on two wheels, and the
road under its trees."""

import math

from book.wash.brush import HAIR, band, blob, closed, corners, leaves, limb, line, mix, n, open_line, path, rng
from book.wash.barich import after_the_sun
from book.wash.paper import PAPER, grad, ink, keep_white, picture, wash
from book.wash.people import at, draw, head
from book.wash.travellers import COAT, TROUSERS, YOUNG, sun_hat
from book.wash.white_palace import DUSK, dry_hill, dusk_paint, palace, rocks, wood

BAY, MANE, STRAP, BODY = "#a8623f", "#4a2f38", "#4a3040", "#8a3f3a"


# ---- the horse and the cart, looking to the right; the wheels and the hooves are at 0
def bay_horse():
    """Brown, at a trot, in plain harness."""
    leg = lambda t, w=10: ("skin", limb(t, w, 4.6), BAY)
    hoof = lambda x, y: ("hair", f"M{x - 3.5} {y - 3}L{x + 3.5} {y - 3}L{x + 5} {y + 2}L{x - 4} {y + 2}Z", MANE)
    body = ("M60 -101L64 -109L67 -100C72 -97 75 -90 79 -83C83 -77 87 -73 86 -69C84 -65 79 -65 75 -68C70 -71 67 -74 64 -75C61 -66 59 -58 55 -49C50 -40 42 -36 30 -35"
        "C14 -33 0 -34 -12 -39C-20 -40 -28 -42 -33 -48C-37 -58 -32 -68 -20 -70C-6 -71 6 -67 18 -69C28 -72 32 -80 40 -89C46 -96 52 -101 60 -101Z")
    far = [leg("34,-42 40,-24 34,-5"), hoof(34, -3), leg("-22,-46 -18,-26 -26,-12"), hoof(-27, -10)]
    near = [leg("46,-46 62,-37 55,-20", 12), hoof(55, -17), leg("-26,-50 -36,-28 -34,-5", 15), hoof(-34, -3)]
    return [("hair", closed("-34,-62 -46,-61 -54,-48 -53,-32 -49,-22 -45,-34 -43,-46 -34,-54"), MANE)] + far + [("skin", body, BAY), ("shade",
        closed("-33,-48 -12,-46 20,-44 46,-46 56,-52 44,-38 14,-33 -12,-38"), HAIR, .3), ("shade", closed("62,-76 52,-66 40,-70 48,-84"), HAIR, .2)] + near + [
        ("hair", closed("60,-102 50,-101 37,-88 24,-71 28,-67 36,-75 41,-73 47,-85 52,-85 57,-94"), MANE), ("edge", "M71 -96L66 -76M80 -83L74 -70M66 -84L78 -80", STRAP, 1.8),
        ("edge", open_line("56,-52 44,-60 34,-70"), STRAP, 3.2), ("edge", open_line("16,-69 12,-52 16,-35"), STRAP, 3), ("ink", "M71 -89l.3 .4", 2.4), ("ink", "M82 -72l.2 .3", 1.6)]


def big_wheel(size=30):
    a, b = size + 3, size - 1.5
    ring = f"M{a} 0A{a} {a} 0 1 1 {-a} 0A{a} {a} 0 1 1 {a} 0ZM{b} 0A{b} {b} 0 1 0 {-b} 0A{b} {b} 0 1 0 {b} 0Z"
    spokes = "".join(f"M0 0L{n(math.cos(t) * size)} {n(math.sin(t) * size)}" for t in (i * math.tau / 12 + .1 for i in range(12)))
    return [("fold", spokes, "#c98a3a", 1.7), ("thing", ring, "#7a3a34"), ("thing", "M5 0A5 5 0 1 1 -5 0A5 5 0 1 1 5 0Z", "#c98a3a")]


def driving():
    """He sits upright on its seat, the reins in both hands, his eyes on something else."""
    dark, lip = mix(COAT, HAIR, .5), [("hair", closed("4.6,4.8 9.6,4 11.6,6 8,6 5,6.6"), HAIR)]
    return [("cloth", limb("-4,-8 18,-10 30,-4 30,16", 13, 8.6), TROUSERS), ("hair", closed("25,14 33,14 41,19 41,22 25,22"), "#5a3a30"), ("skin", limb("0,-54 3,-64", 8, 7.6), YOUNG),
        ("cloth", closed("-13,0 -15,-24 -13,-46 -6,-56 4,-57 10,-49 12,-30 12,-2 0,3"), COAT), ("shade", closed("-13,0 -15,-24 -13,-46 -8,-54 -6,-28 -4,2"), HAIR, .26),
        ("edge", open_line("0,-57 6,-54 9,-47"), "#fdf6e8", 2.2), ("fold", open_line("9,-47 11,-26 11,-2"), dark, .9), at(4, -74, 1, head("side", "man", "open", "", YOUNG) + lip),
        at(3, -82, .92, sun_hat()), ("cloth", limb("-2,-46 9,-30 24,-34", 9, 6.4), COAT), ("skin", limb("24,-34 31,-36", 5, 4.6), YOUNG)]


def cart_and_man():
    """The cart leans on its horse by two shafts; its box is red."""
    behind = [("fold", "M-6 -34C30 -38 70 -46 128 -48", "#7a3a34", 3.4)]
    box = [("thing", closed("-34,-36 -36,-52 -30,-55 -4,-54 14,-50 26,-40 34,-28 30,-25 -28,-27"), BODY), ("fold", "M-31 -48L10 -47M-29 -32L28 -31", "#e0a860", 1.3),
        ("thing", "M-32 -56L2 -56L3 -52L-33 -52Z", "#4a3040"), ("fold", "M-32 -56C-40 -66 -40 -72 -38 -78", "#4a3040", 2.6)]
    lamp = [("thing", "M20 -52L27 -52L27 -43L20 -43Z", "#6a5a4a")]
    return behind + [at(-10, -54, .98, driving())] + box + lamp + [at(-6, -33, 1, big_wheel())]


def under_way(x, y, s, seed=1):
    """All of it: the wheel stands on x, y."""
    reins = [("fold", "M21 -89C70 -74 118 -72 146 -82L166 -74M21 -87C70 -70 116 -66 143 -76", "#5a3a30", 1.1)]
    whole = [at(98, 0, .94, bay_horse()), at(0, 0, 1, cart_and_man())] + reins
    return draw(whole, x, y, s, seed=seed)


def dust(r, x, y, s=1):
    return "".join(wash(path(blob(r, x - 44 * s * i, y - 5 - 4 * i, (22 + 10 * i) * s, (6 + 2 * i) * s), "#e6c48f"), f"wet{i + 1}", .8 - .18 * i) for i in range(3))


# ---- in the morning, to his work
def to_his_work():
    r = rng(306)
    b = [wash(path(blob(r, 100, 140, 190, 56), "#8fc4dc"), "wet1", .85) + wash(path(blob(r, 320, 150, 160, 54), "#a9cfe0"), "wet2", .8)
        + wash(path(blob(r, 230, 244, 240, 34), "#ffe0a0"), "wet3", .9)]
    b.append(dry_hill(r, [(-30, 270), (60, 246), (150, 280), (240, 252), (320, 282), (420, 256)], 330, "#b9a2b8", "mid1", 12))
    b.append(dry_hill(r, [(-30, 300), (70, 292), (170, 306), (280, 288), (420, 300)], 350, "url(#dry_hill)", "mid4", 14))
    b.append(wash(path(band(r, lambda x: 330 + 3 * math.sin(x / 40), 500, wob=1.6), "url(#fields)"), "mid3"))
    b.append(wood(r, [(8, 330, 30, 17), (50, 336, 22, 11), (380, 326, 34, 20), (336, 334, 22, 12), (210, 334, 20, 8), (176, 335, 14, 7)], count=70, size=(1.5, 3.4)))
    tufts = "".join(line(f"M{n(x)} {n(y)}l{n(d)} {n(-h)}M{n(x)} {n(y)}l{n(-d * .6)} {n(-h * .8)}", "#a98a3a", 1.3) for x, y, d, h in (
        (r.uniform(-5, 395), r.uniform(350, 382), r.uniform(1, 4), r.uniform(5, 9)) for _ in range(46)))
    b.append(wash(tufts, "small4", .8))
    road = "M-30 398C90 392 250 400 420 392L420 446C270 452 110 442 -30 450Z"
    b.append(keep_white(road) + wash(path(road, "url(#road)"), "mid2", .95) + ink("M-30 424C90 420 250 428 420 419", w=1, op=.3))
    b.append(dust(r, 78, 432) + wash(path(blob(r, 180, 434, 118, 5), "#7a5a6a"), "mid5", .6) + under_way(120, 434, 1.06))
    b.append(rocks(r, [(20, 462, 9), (358, 464, 12), (336, 470, 7)]))
    return picture("".join(b), grad("fields", (0, "#dcc07a", .95), (.5, "#d9b06a", .8), (1, "#e6c48f", .7)) + grad("road", (0, "#e6cba6", .9), (1, "#d9b58f", .9))
        + grad("dry_hill", (0, "#c98a5a", 1), (.6, "#c9a468", 1), (1, "#b0a460", 1)))


# ---- in the dusk, home
def trunk(r, x, y, high, w, side, colour):
    """An old tree beside the road; its boughs reach over it."""
    bough = lambda t, dx, dy, k: limb(f"{n(x)},{n(y - high * t)} {n(x + side * dx * .5)},{n(y - high * t - dy * .8)} {n(x + side * dx)},{n(y - high * t - dy)}", w * k, w * .16)
    stem = (f"M{n(x - w * 1.3)} {n(y + 2)}Q{n(x - w * .62)} {n(y - w * .4)} {n(x - w * .52)} {n(y - high * .3)}L{n(x - w * .4)} {n(y - high)}L{n(x + w * .4)} {n(y - high)}L{n(x + w * .56)} {n(y - high * .3)}"
        f"Q{n(x + w * .66)} {n(y - w * .4)} {n(x + w * 1.4)} {n(y + 3)}Q{n(x + w * .5)} {n(y - w * .1)} {n(x + w * .2)} {n(y + 4)}Q{n(x - w * .4)} {n(y - w * .1)} {n(x - w * 1.3)} {n(y + 2)}Z")
    shapes = [stem, bough(.62, w * 4.6, high * .34, .5), bough(.86, w * 3.4, high * .4, .46), bough(.8, -w * 3, high * .3, .4)]
    return "".join(keep_white(d) for d in shapes) + wash("".join(path(d, colour) for d in shapes), "small3", .95) + ink(stem, w=.8, op=.4)


def road_home():
    r = rng(307)
    b = [after_the_sun(r)]
    b.append(dry_hill(r, [(-30, 262), (60, 236), (130, 258), (196, 214), (262, 252), (340, 226), (420, 256)], 340, "url(#dry_hill)", "mid1", 18, "#2f2b55", "#8a86b0"))
    b.append(palace(196, 312, .34, DUSK))
    ground = band(r, 308, 500, wob=1.6)
    b.append(path(ground, "#6f6c9c") + wash(path(ground, "url(#bank)"), "cloth2", .8))
    road = "M190 313C186 340 176 362 128 392C76 424 30 452 -10 500L360 500C330 450 270 418 238 388C214 364 206 340 202 313Z"
    b.append(keep_white(road, .5) + wash(path(road, "url(#way)"), "small2", .95))
    ruts = "M193 316C188 352 170 372 134 402C92 436 56 466 40 496M199 316C202 352 216 376 246 408C276 440 306 468 316 496"
    b.append(ink(ruts, w=1.3, op=.3))
    b.append(wood(r, [(30, 312, 60, 20), (110, 312, 40, 13), (150, 313, 20, 8), (360, 312, 60, 20), (284, 313, 40, 13), (240, 313, 18, 7)], "#5a6a86", "#2f3a62", 70, (1.6, 3.6)))
    for x, y, high, w, side in ((146, 340, 70, 5, 1), (248, 342, 72, 5, -1), (104, 372, 118, 9, 1), (290, 374, 120, 9, -1), (34, 428, 220, 18, 1), (360, 432, 224, 18, -1)):
        b.append(trunk(r, x, y, high, w, side, mix("#6a5f94", "#2f2b55", min(1, w / 18))))
        crowns = [(x + side * dx * w, y - high * up, rx * w, ry * w) for dx, up, rx, ry in ((0, 1.12, 3.4, 1.7), (2.6, 1.2, 2.9, 1.5), (-2.6, 1.1, 2.8, 1.5), (4.6, 1.04, 2, 1))]
        b.append(wood(r, crowns, "#5a6a86", "#2f3a62", 60, (1.4 + w * .1, 3 + w * .12)))
    b.append(wash(path(blob(r, 194, 398, 38, 4), "#221e48"), "small2", .6) + seen_from_behind(194, 398, .74))
    return picture("".join(b), dusk_paint() + grad("way", (0, "#b9a9c4", .95), (.5, "#a59ac0", .9), (1, "#8d86b4", .9)))


def seen_from_behind(x, y, s):
    """The cart from behind, he to the right on its seat under his hat, the horse before it: small, on their way."""
    dark = mix(COAT, HAIR, .5)
    legs = [("skin", limb("-9,-46 -10,-26 -9,-12", 6.4, 4), BAY), ("skin", limb("5,-46 6,-28 5,-15", 6.4, 4), BAY)]
    horse = legs + [("skin", limb("-6,-74 -8,-92 -9,-108", 17, 13), BAY), ("skin", closed("-16,-106 -15,-117 -9,-121 -3,-117 -2,-106 -9,-101"), BAY), ("skin", "M-15 -116L-17 -127L-10 -120ZM-8 -120L-1 -127L-3 -115Z", BAY),
        ("hair", closed("-11,-121 -7,-121 -5,-104 -3,-78 -7,-74 -11,-80 -12,-104"), MANE), ("skin", closed("-19,-54 -20,-70 -12,-80 0,-80 8,-70 7,-54 -6,-46"), BAY), ("hair", closed("-8,-72 -4,-72 -3,-52 -6,-44 -9,-52"), MANE)]
    wheels = [("thing", closed(f"{at_x - 3.6},-31 {at_x - 2.6},-54 {at_x},-62 {at_x + 2.6},-54 {at_x + 3.6},-31 {at_x + 2.6},-8 {at_x},0 {at_x - 2.6},-8"), "#7a3a34") for at_x in (-29, 29)]
    axle = [("fold", "M-32 -31L32 -31", "#4a3040", 3.4)]
    box = [("thing", "M-22 -56L22 -56L19 -30L-19 -30Z", BODY), ("fold", "M-19 -50L19 -50M-17 -36L17 -36", "#e0a860", 1.3), ("thing", "M-25 -61L25 -61L25 -56L-25 -56Z", "#4a3040")]
    man = [("skin", limb("0,-100 0,-110", 8, 8), YOUNG), ("cloth", closed("-11,-59 -13,-80 -11,-96 -5,-102 0,-103 5,-102 11,-96 13,-80 11,-59"), COAT),
        ("shade", closed("3,-59 5,-82 4,-101 11,-96 13,-80 11,-59"), HAIR, .28), ("fold", open_line("0,-101 0,-80 0,-60"), dark, .9), at(0, -114, .84, head("back", "man", skin=YOUNG)), at(0, -121, .82, sun_hat())]
    return draw(horse + axle + wheels + [at(10, 0, 1, man)] + box, x, y, s, seed=2)
