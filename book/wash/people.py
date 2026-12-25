"""How a person is drawn: a list of parts, each (kind, shape, colour, more), one laid over the other. The feet, or the seat, are at 0, 0, and
somebody who stands is about 100 units tall. The kinds: cloth, skin, hair and thing are a wash with a touch of ink; shade is one more wash over it;
fold, edge and white a thin brush; ink is ink.
"""

import re

from book.wash.brush import HAIR, closed, line, n, open_line, path
from book.wash.paper import INK, PAPER, ink, wash

SKIN, OLD = "#8f5634", "#8f8798"
SHADE = "#7a6a9a"  # the shadow in white cloth


def draw(parts, x=0, y=0, s=1, flip=1, turn=0, seed=1, op=1):
    """Each part covers what lies behind it: paper first, then its wash. ('at', (x, y, s, flip, turn), parts) nests.
    cloth, skin, hair: a wash with a touch of ink; shade: one more wash; fold, edge, white: a thin brush."""
    out = [f'<g transform="translate({n(x)} {n(y)}) rotate({n(turn)}) scale({s * flip:.3f} {s:.3f})"'
        + (f' opacity="{op}">' if op < 1 else ">")]
    for i, (k, d, *more) in enumerate(parts):
        q = (i + seed) % 4 + 1
        if k == "at":
            out.append(draw(more[0], *d, seed=seed + i))
        elif k in ("cloth", "skin", "hair", "thing"):
            c = more[0]
            out.append(f'<g filter="url(#skin{q})">{path(d, PAPER, stroke=PAPER, stroke_width=n(1.3 / max(.5, s)))}</g>')
            out.append(wash(path(d, c), ("cloth" if k in ("cloth", "thing") else "skin") + str(q)))
            if k != "hair":
                out.append(ink(d, w=.75 / max(.55, s), op=.62))
        elif k == "shade":
            out.append(wash(path(d, more[0]), f"cloth{q}", more[1] if len(more) > 1 else .4))
        elif re.search(r"l[\d.]+ \.\d+$", d):  # nothing but dots: a line of no length is lost in a filter
            w = (more[1] if k != "ink" else more[0]) / 2
            out.append("".join(path(f"M{float(x) - w:.2f} {y}a{w} {w} 0 1 0 {2 * w} 0a{w} {w} 0 1 0 {-2 * w} 0Z", INK
                        if k == "ink" else more[0], opacity=".9") for x, y in re.findall(r"M([-\d.]+) ([-\d.]+)l", d)))
        elif k == "ink":
            out.append(ink(d, w=more[0] if more else 1, op=.85))
        else:
            out.append(f'<g filter="url(#skin{q})" opacity=".92">{line(d, more[0], more[1])}</g>')
    return "".join(out) + "</g>"


def at(x, y, s, parts, flip=1, turn=0):
    """These parts at another place, in another size, mirrored or turned: as one part."""
    return ("at", (x, y, s, flip, turn), parts)


# ---- heads. The chin is near 0, 12; the neck goes down from 0, 8; a head is about 22 wide
def head(view="side", who="mother", eyes="down", mouth="", skin=SKIN):
    """`view`: side (looking to the right), front, back. `who`: mother, woman, old, boy, man, cap, krishna; from the front also
    elder and moustache."""
    if view == "back":
        return head_from_behind(who, skin)
    return head_from_the_front(who, eyes, mouth, skin) if view == "front" else head_from_the_side(who, eyes, mouth, skin)


def head_from_behind(who, skin):
    grey = OLD if who == "old" else HAIR
    p = []
    if who == "boy":
        p += [("skin", closed("-13,0 -11,-2 -10.5,3 -12.5,4"), skin), ("skin", closed("13,0 11,-2 10.5,3 12.5,4"), skin),
            ("skin", closed("-10,-3 -7,-11 0,-13.5 7,-11 10,-3 10,5 6,11 -6,11 -10,5"), skin),
            ("hair", closed("-10.5,-2 -8,-11 0,-14 8,-11 10.5,-2 7,3 0,5 -7,3"), HAIR),
            ("fold", open_line("0,2 2.5,6 1.5,12 2.5,16"), HAIR, 2.8)]
    elif who == "cap":
        p += [("skin", closed("-10,-2 0,-8 10,-2 9,6 5,11 -5,11 -9,6"), skin),
            ("hair", closed("-10,-3 10,-3 9,4 4,7 -4,7 -9,4"), HAIR),
            ("cloth", closed("-11,-3 -9,-13 0,-15 9,-13 11,-3 0,-1.5"), "#fbf3e2")]
    elif who == "man":
        p += [("skin", closed("-10,-3 0,-10 10,-3 9,6 5,11 -5,11 -9,6"), skin),
            ("hair", closed("-11,-2 -8,-12 0,-14 8,-12 11,-2 8,6 0,8 -8,6"), HAIR)]
    else:
        p += [("hair", closed("-10.5,-2 -8,-11 0,-14 8,-11 10.5,-2 8,7 0,10 -8,7"), grey),
            ("hair", closed("-7,6 -4,1 4,1 7,6 4,12 -4,12"), grey), ("white", open_line("-7,3 0,-.5 7,3"), "#fff4dc", 2.2)]
    return p


def head_from_the_front(who, eyes, mouth, skin):
    grey = OLD if who in ("old", "elder") else HAIR
    p = []
    if who in ("mother", "woman", "old"):
        p.append(("hair", closed("-11.5,1 -10,-9 0,-14 10,-9 11.5,1 9,8 -9,8"), grey))
    p.append(("skin", closed("-9.5,-3 -7,-10 0,-12 7,-10 9.5,-3 8.5,5 4,11.5 0,12.8 -4,11.5 -8.5,5"), skin))
    if who in ("mother", "woman", "old"):
        p.append(("hair", "M0 -12.5C-9 -13 -12 -4 -9.5 3C-9 -4 -5 -8 0 -9.5C5 -8 9 -4 9.5 3C12 -4 9 -13 0 -12.5Z", grey))
        p.append(("edge", "M0 -5.5l0 .1", "#cc2b56", 2.6))
    elif who == "cap":
        p += [("cloth", closed("-10.5,-4 -9,-13 0,-15 9,-13 10.5,-4 0,-6"), "#fbf3e2")]
    else:
        p.append(("hair", "M-9.8 -2C-12 -13 -4 -15.5 1 -15C9 -14.5 11.5 -9 9.8 -1C8.5 -6 6 -8.5 2 -9C-3 -9 -8 -8 -9.8 -2Z",
                grey))
    if eyes == "down":
        p.append(("ink", "M-6 -.6q2 1.7 4 0M2 -.6q2 1.7 4 0", 1.1))
    elif eyes == "aside":  # to the left, where something is going on
        p.append(("ink", "M-5.4 -.4l0 .3M2.6 -.4l0 .3", 2.4))
    else:
        p.append(("ink", "M-4 -.5l0 .3M4 -.5l0 .3", 2))
    p.append(("ink", "M-6.5 -4q2.5 -1.5 4.5 -.4M2 -4.4q2 -1.1 4.5 .4M0 0q1.2 3 -.6 3.6" if eyes != "aside"
            else "M-7.4 -2.8q2.4 -2 5 -2.1M1.6 -4.9q2.8 -.1 5 2.1M0 0q-1.4 3 .4 3.6", .9))
    p.append(("ink", {"open": "M-3 6.5q3 4 6 0z", "sad": "M-2.4 7.7q2.4 -.9 4.6 .2"}.get(mouth, "M-2.5 7q2.5 1.5 5 0"), .9))
    if who in ("elder", "moustache"):
        p.append(("edge", "M-4.6 6Q-2.4 3.8 0 5Q2.4 3.8 4.6 6", grey, 1.9))
    return p


def head_from_the_side(who, eyes, mouth, skin):
    grey = OLD if who == "old" else HAIR
    p = []
    if who in ("mother", "woman", "old"):
        p.append(("hair", closed("-15,1 -12,-4 -7,-2 -7,5 -11,8 -15,6"), grey))
    face = (
        "M2 -11.5C6 -11 8.6 -7.5 8.8 -3.5L9 -1.2C10.3 .6 12 2.4 11.8 3.3C11.5 4 10.2 4 9.9 4.5"
        "C10.6 5.2 10.7 6 10 6.5C10.5 7.2 10.2 8 9.5 8.4C9.7 10.6 8 12.4 5.8 12.3C2.5 12.2 -1 10 -3 8L-8 4"
        "C-9 -4 -5 -11.5 2 -11.5Z"
    )
    child = (  # a rounder forehead and cheek, a small nose, a small chin
        "M1.5 -11.5C6 -11.3 9 -8 9.2 -4C9.2 -2.6 8.9 -1.6 9.2 -.8C10 .2 10.9 1.6 10.6 2.5C10.3 3.1 9.5 3.1 9.3 3.6"
        "C9.9 4.4 9.9 5.2 9.3 5.7C9.6 6.4 9.3 7.1 8.7 7.5C8.6 9.8 6.6 11.4 4 11.2C1.2 11 -1.6 9.6 -3 8L-8 4C-9 -4 -5 -11.5 1.5 -11.5Z"
    )
    p.append(("skin", child if who == "boy" else face, skin))
    if who == "boy":
        p += [("hair",
                "M6.5 -10C1 -15.5 -10 -13.5 -12 -4C-12.8 1 -11 6 -7.5 7.5C-4.5 7 -4.5 3 -4 1C-3 -2 0 -3 1.5 -5.5C4 -6 6 -8 6.5 -10Z",
                HAIR), ("fold", open_line("-10,-4 -14,0 -13,6"), HAIR, 2.4), ("skin", closed("-4,-1.6 -1.6,-2.4 -.4,.2 -1.4,3.4 -3.6,3.6"), skin)]
    elif who == "krishna":
        p += [("hair", "M6 -10C0 -14 -10 -13 -12 -4C-14 4 -12 12 -15 17C-9 17 -5 12 -4 4C-3 -1 0 -3 2 -5.5C4 -6 5.5 -8 6 -10Z",
                HAIR)]
    elif who in ("man", "cap"):
        p += [("hair",
                "M6.5 -10C1 -15 -10 -13.5 -12 -4C-12.5 2 -11 7 -7 8C-4.5 7 -4.5 3 -4 1C-3 -2 0 -3 1.5 -5.5C4 -6 6 -8 6.5 -10Z",
                HAIR)]
        if who == "cap":
            p.append(("cloth", closed("-12.5,-5 -9,-14 3,-15.5 9,-9 8,-6.5 -3,-5"), "#fbf3e2"))
    else:
        p += [("hair", "M7 -9.5C2 -15.5 -10 -13.5 -12 -4C-13 2 -11 7 -7 8C-4 7 -4 4 -3.5 2C-3 -3 3 -5 7 -9.5Z", grey),
            ("edge", "M7.6 -5.5l0 .1", "#cc2b56", 2.2), ("edge", "M-2 5.6l0 .1", "#e0a030", 2)]
    p.append(("ink", {"down": "M4.2 -.2q2 1.6 4 .6", "shut": "M4 .2q2 1.3 4 0", "open": "M6.5 -.6l0 .5"}[eyes], 2
            if eyes == "open" else 1.1))
    p.append(("ink", "M4 -4q2 -1.3 4.2 -.3", .7))
    p.append(("ink", {"": "M9.8 6.7L7 7", "sad": "M9.8 6.8Q8 6.4 6.8 7.8", "smile": "M9.9 6.5Q8 8 6 6.4",
                "laugh": "M10.3 5.5Q9 11 4.5 6Z"}[mouth], .9))
    if mouth == "laugh":
        p += [("edge", "M9.4 6.3Q7.5 7 6 6.6", "#fffdf6", 1.5)]
    return p
