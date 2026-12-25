"""The pictures inside the house: 02, 04, 06, 08, 09 and 10. What matters in each stands between 260 and 440: it is there on a low phone too."""

from book.wash.brush import blob, closed, limb, open_line, path, rng
from book.wash.children import BOY, boy_ashamed, boy_at_feet, boy_crouching, boy_kneeling
from book.wash.mother import ARM, local, mother_sitting, mother_standing
from book.wash.paper import PAPER, grad, ink, keep_white, picture, wash
from book.wash.people import at, draw, head
from book.wash.room import BRASS, lamp, mat, patchwork, room, shadow


def ill():
    r = rng(5)
    base, extra = room(r, "#b9c0c6", "#949cb0", "#b39a8c", ("#8fa3b8", "#c9d3d0"), "#9a6a70")
    b = [base]
    b.append(shadow(r, 210, 438, 170, 9) + mat(66, 392, 414, 446))
    pillow = "M300 388C318 378 362 378 374 390C380 402 374 416 358 420L312 421C296 414 290 396 300 388Z"
    b.append(keep_white(pillow) + wash(path(pillow, "#c9b8d6"), "cloth1") + ink(pillow, op=.6))
    # her hair on the pillow, her face turned up, a folded wet cloth on her brow
    b.append(draw([("skin", limb("322,398 304,402", 15, 16), ARM)]))
    cloth = [("cloth", closed("1,-12.5 6,-12 10.5,-6 10,-2.5 4,-4 -1,-7"), "#dfe6ee"),
        ("fold", open_line("2,-10 6,-7 9,-3.5"), "#8a98b4", .8)]
    b.append(draw([at(0, 0, 1.6, head("side", "mother", "shut", "sad", ARM) + cloth, -1, 74)], 338, 389, 1))
    # the quilt of old saris: her knees drawn up under it
    quilt = (
        "M310 392C294 382 272 382 254 388C236 372 212 356 190 362C172 368 160 388 142 398"
        "C126 400 116 396 108 404C98 416 98 430 104 438C164 444 256 440 312 430C322 418 320 402 310 392Z"
    )
    b.append(patchwork(r, quilt, "q", 94, 356, 9, 5, 26, 19,
            ["#a9607a", "#7f8fb8", "#c9a07a", "#6f9a9a", "#8a7aa8", "#d3b48a"]))
    b.append(wash(path("M104 438C164 444 256 440 312 430C318 424 320 418 318 412C260 428 170 430 100 420Z", "#4b4470"),
            "cloth3", .5) + wash(path("M190 362C212 356 236 372 254 388C240 396 220 410 214 428C200 410 186 384 176 372Z",
                "#4b4470"), "cloth2", .3))
    b.append(ink("M190 364C200 384 208 406 210 434M254 388C244 402 238 418 238 436M142 398C144 412 142 426 140 438",
            "M160 390L182 386M222 384L246 398M120 416L136 414M262 406L292 404M268 422L298 418", w=.8, op=.5))
    b.append(draw([("skin", limb("300,404 276,404 252,398", 11, 7), ARM),
                ("fold", "M262 395L261 405M266 396L265 406", "#2f8f5f", 1.9)]))
    # the boy by her, both hands on her
    b.append(shadow(r, 82, 446, 44, 6) + draw(boy_kneeling("58,-46", 14, "sad", "down"), 76, 446, 1.04, seed=2))
    pot = "M352 446C342 440 342 428 350 424L349 419L367 419L366 424C374 428 374 440 364 446Z"
    b.append(shadow(r, 360, 446, 16, 3) + draw([("thing", pot, BRASS)]))
    return picture("".join(b), extra)


# ---- 04. She takes his hand in hers
def hands():
    r = rng(8)
    base, extra = room(r, "#d9c3bc", "#ab9cb6", "#c79a80", ("#a9b4c9", "#efc9a9"), "#b06a5c", None, 1.45)
    b = [base, wash(path(blob(r, 232, 330, 84, 52), "#ffc27a"), "wet4", .8)]
    b.append(shadow(r, 170, 448, 150, 9) + mat(20, 290, 424, 456))
    bolster = "M34 446C22 430 24 396 40 388C58 382 74 392 76 412C78 432 72 446 60 449Z"
    b.append(keep_white(bolster) + wash(path(bolster, "#a9607a"), "cloth2")
        + ink(bolster, "M36 404C48 398 64 400 75 408M32 424C46 418 64 420 76 428", op=.55))
    jx, jy = 222, 368
    b.append(shadow(r, 306, 448, 56, 7) + draw(mother_sitting("reach", 8, "cross-legged", hand=local(jx - 10, jy + 4, 122, 446, 1.16, 1, 8),
                far=local(jx + 6, jy - 12, 122, 446, 1.16, 1, 8)), 122, 446, 1.16, seed=1))
    b.append(draw(boy_kneeling(f"{(306 - jx - 8) / 1.24:.0f},{(jy - 448) / 1.24:.0f}", 0, "", "open"), 306, 448, 1.24, -1,
            seed=3))
    # his hand lies in hers, and her other hand comes over it
    b.append(draw([("skin", closed("-20,2 -8,2 6,3 14,1 16,6 8,10 -8,11 -20,9"), ARM),
                ("skin", closed("26,-6 8,-7 -6,-4 -8,2 4,5 26,5"), BOY),
                ("skin", closed("-12,-15 0,-16 10,-11 15,-3 12,1 6,-1 -2,-6 -12,-8"), ARM),
                ("ink", "M4 -13L12 -3M-1 -14L8 -3M9 -11L14.5 -4", .8), ("ink", "M4 9L14 6", .8)], jx, jy, 1.12, seed=2))
    return picture("".join(b), extra)


# ---- 06. The piece of coconut behind the stove
def smoke():
    """It rises from the pot, turns under the shelf and thins out: paper that shows through the wall, not a colour laid on it."""
    out = ""
    for where, wide, strong in (("186,326 176,300 192,276 180,246 194,214", (9, 34), .5), ("190,322 204,296 194,262 214,226 204,180", (6, 40), .4)):
        out += f'<g filter="url(#smoke)" opacity="{strong}">{path(limb(where, *wide), PAPER)}</g>'
    return out


def stove():
    r, b = rng(31), []
    b.append(wash(path("M-30 40L420 40L420 372L-30 372Z", "url(#wall)"), "wall1")
        + wash(path(blob(r, 150, 250, 90, 60), "#9a8088"), "wet3", .3))
    # the door to the light, and she in it
    door = "M292 176L376 176L376 412L292 412Z"
    b.append(keep_white(door) + wash(path("M298 182L370 182L370 408L298 408Z", "url(#out)"), "cloth2", .9)
        + wash(path(blob(r, 316, 330, 16, 30), "#a9c48a") + path(blob(r, 360, 340, 14, 26), "#8fb07a"), "small2", .6))
    b.append(wash(path("M284 168L384 168L384 180L284 180ZM284 168L296 168L296 414L284 414ZM372 168L384 168L384 414L372 414Z",
                "#6a3f38"), "cloth3") + ink("M296 180L296 412M372 180L372 412M284 168L384 168", op=.6))
    b.append(wash(path("M-30 372L420 372L420 470L-30 470Z", "url(#floor)"), "mid3", .95) + ink("M-10 372L284 372", op=.5)
        + wash(path("M298 410L370 410L400 452L290 456Z", "#ffe2a0"), "mid2", .5))
    b.append(shadow(r, 336, 412, 26, 4) + draw(mother_standing("aside", "sad"), 336, 410, 1.24, seed=2))
    # a shelf with the vessels
    shelf = "M96 262L232 262L232 268L96 268Z"
    pots = (
        "M106 261C100 251 103 242 111 240L110 235L125 235L124 240C132 242 135 251 129 261Z"
        "M144 261L141 238L163 238L160 261ZM176 261C171 252 174 246 181 245L181 240L193 240L193 245"
        "C200 246 203 252 198 261ZM209 261L208 249L226 249L224 261Z"
    )
    b.append(keep_white(shelf) + keep_white(pots) + wash(path(shelf, "#5a3438"), "cloth3")
        + wash(path(pots, "#c98a3a"), "cloth1") + ink(pots, "M100 268L100 278M228 268L228 278", op=.6))
    # the mud stove, the fire in it, the pot on it
    b.append(wash(path(blob(r, 190, 390, 70, 44), "#ff9d3a"), "wet4", .9))
    st = "M128 440L126 382C126 370 134 366 144 366L222 366C234 366 240 372 240 384L240 440Z"
    b.append(shadow(r, 186, 442, 70, 7) + keep_white(st) + wash(path(st, "#b0705a"), "cloth2")
        + wash(path("M128 440L126 382C126 370 134 366 144 366L150 366C142 380 142 410 144 440Z", "#4b2f50"), "cloth3", .6)
        + ink(st, op=.7))
    fire = path("M170 440C166 424 176 418 178 404C186 414 186 420 190 412C192 406 191 402 194 398C202 410 210 424 206 440Z", "#ff8a2e")
    fire += path("M178 440C176 430 184 426 185 418C190 426 192 426 194 420C199 428 200 434 198 440Z", "#ffe08a")
    mouth = "M164 440L163 408C164 392 212 392 214 408L214 440Z"
    b.append(wash(path(mouth, "#3a1f38"), "cloth4")
        + f'<g filter="url(#skin2)">{fire}</g>')
    b.append(draw([("fold", "M196 440L250 450M190 442L238 456M200 437L256 442", "#7a4a35", 5),
                ("thing", closed("150,352 156,336 184,330 212,336 218,352 208,366 160,366"), "#5a4a5c"),
                ("thing", closed("152,338 184,333 216,338 212,331 184,326 156,331"), "#8a6a5a"),
                ("edge", "M160 347Q184 352 206 347", "#c9a9a9", 1.6)]))
    b.append(smoke())
    # he, behind it
    b.append(shadow(r, 82, 444, 40, 6) + draw(boy_crouching(), 88, 444, 1.34, -1, seed=3))
    nut = "M20 440C18 430 28 424 36 428C42 432 42 440 38 443Z"
    b.append(draw([("thing", nut, "#7a4a2c")]))
    thin = '''<filter id="smoke" x="-60%" y="-20%" width="220%" height="140%"><feTurbulence type="fractalNoise" baseFrequency=".018 .012"
numOctaves="4" seed="12" result="t"/><feGaussianBlur in="SourceGraphic" stdDeviation="5" result="b"/>
<feDisplacementMap in="b" in2="t" scale="46" xChannelSelector="R" yChannelSelector="G"/></filter>'''
    return picture("".join(b), thin + grad("wall", (0, "#9a7a80", 0), (.35, "#a07a78", .4), (.75, "#8a5a60", .72), (1, "#7a4a58", .9))
        + grad("floor", (0, "#a8705a", .95), (.5, "#c98f6a", .6), (1, "#d9a98a", 0))
        + grad("out", (0, "#fff3cf", .8), (1, "#f6d58a", .9)))


# ---- 08. She presses the end of her sari to her eyes
def weeping():
    r = rng(15)
    base, extra = room(r, "#a3afd0", "#7a80b4", "#a08aa0", ("#5f6fa0", "#a9b0cc"), "#7a5a80", 108, 1.2)
    b = [base]
    b.append(shadow(r, 236, 450, 130, 9) + mat(126, 392, 426, 456, "#96a596"))
    quilt = "M306 448C300 428 312 408 334 402C356 398 384 404 398 418L400 450Z"
    b.append(patchwork(r, quilt, "q", 296, 396, 5, 4, 24, 17, ["#8a5a80", "#6f7fb0", "#b0907a", "#5f8a94"]))
    b.append(draw(mother_sitting("weep", 15, "one knee up", eyes="shut", mouth="sad"), 258, 448, 1.12, -1, seed=2))
    # he stands where he said no
    b.append(shadow(r, 72, 446, 26, 5) + draw(boy_ashamed(), 70, 446, 1.22, seed=4))
    return picture("".join(b), extra)


# ---- 09. At her feet, and she has not answered yet
def at_her_feet():
    r = rng(17)
    base, extra = room(r, "#dfc3b4", "#b493a2", "#c79a78", ("#3f4f8a", "#6f6496"), "#9a5a5c", 190)
    b = [base, wash(path(blob(r, 356, 318, 70, 58), "#ffc97a"), "wet4", .8)]
    b.append(shadow(r, 150, 450, 130, 8, "#6a4a60") + mat(18, 244, 428, 457, "#b9b083"))
    b.append(shadow(r, 256, 450, 66, 6, "#6a4a60") + lamp(356, 440, 1.06))
    lap = local(143, 408, 100, 448, 1.14, 1, 9)
    body = mother_sitting("down", 9, mouth="", hand=lap, far=local(150, 406, 100, 448, 1.14, 1, 9))
    b.append(draw(body, 100, 448, 1.14, seed=1) + draw(boy_at_feet(), 256, 450, 1.24, -1, seed=3))
    b.append(draw([("skin", closed("-13,-4 -2,-6 9,-3 15,2 10,6 -2,6 -12,4"), ARM), ("ink", "M1 -5L11 1M-3 -4L8 4", .8)],
            146, 410, 1.05, seed=2))
    return picture("".join(b), extra)


# ---- 10. At her feet, and she is not angry
def hand_on_his_head():
    r = rng(17)
    base, extra = room(r, "#f3cf9c", "#cf9a82", "#d99a62", ("#3f4f8a", "#8a6a9a"), "#b8604a", 190)
    b = [base, wash(path(blob(r, 356, 306, 90, 80), "#ffc94d"), "wet4", .9)
        + wash(path(blob(r, 270, 400, 120, 30), "#ffc97a"), "wet2", .6)]
    b.append(shadow(r, 150, 450, 130, 8, "#8a4f50") + mat(18, 244, 428, 457, "#c9b478"))
    hx, hy = 203, 416
    b.append(shadow(r, 256, 450, 66, 6, "#8a4f50") + lamp(356, 440, 1.06))
    body = mother_sitting("down", 13, hand=local(hx - 6, hy - 3, 100, 448, 1.14, 1, 13))
    b.append(draw(body[:-1], 100, 448, 1.14, seed=1) + draw(boy_at_feet(), 256, 450, 1.24, -1, seed=3)
        + draw(body[-1:], 100, 448, 1.14, seed=9))
    b.append(draw([("skin", closed("-10,-7 0,-9 11,-3 17,5 14,8 7,5 -2,4 -10,3"), ARM),
                ("ink", "M9 -3L14 6M4 -5L9 4", .8)], hx, hy, 1.1, seed=2))
    return picture("".join(b), extra)
