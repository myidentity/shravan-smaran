"""What every picture is drawn with: chance that is the same each time, colours, soft shapes, limbs, roots and leaves. Each function gives the text of
a piece of SVG, or the `d` of a path. Units are pixels of a picture 390 wide.
"""

import colorsys
import math
import random

HAIR = "#2b1033"


def rng(seed):
    """The same seed gives the same picture, on every machine."""
    return random.Random(seed)


def n(v):
    """A number as SVG needs it, no longer than that."""
    return f"{v:.1f}".rstrip("0").rstrip(".")


def rgb(c):
    return [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]


def hexa(v):
    return "#" + "".join(f"{max(0, min(255, round(x * 255))):02x}" for x in v)


def mix(a, b, t):
    return hexa([x + (y - x) * t for x, y in zip(rgb(a), rgb(b))])


def jitter(r, c, dh=.012, ds=.06, dl=.03):
    h, l, s = colorsys.rgb_to_hls(*rgb(c))
    return hexa(colorsys.hls_to_rgb((h + r.gauss(0, dh)) % 1, max(0, min(1, l + r.gauss(0, dl))),
            max(0, min(1, s + r.gauss(0, ds)))))


def smooth(points, closed=True):
    """A line through the points with no corner in it."""
    p, k = points, len(points)
    at = (lambda i: p[i % k]) if closed else (lambda i: p[max(0, min(k - 1, i))])
    out = f"M{n(p[0][0])} {n(p[0][1])}"
    for i in range(k if closed else k - 1):
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
        out += "C" + " ".join(n(v) for v in (b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6, c[0] - (d[0] - b[0]) / 6,
                c[1] - (d[1] - b[1]) / 6, c[0], c[1]))
    return out + ("Z" if closed else "")


def blob(r, x, y, rx, ry, k=11, wob=.16):
    return smooth([(x + math.cos(i / k * math.tau) * rx * (1 + r.gauss(0, wob)), y
                + math.sin(i / k * math.tau) * ry * (1 + r.gauss(0, wob))) for i in range(k)])


def band(r, top, bottom, x0=-30, x1=420, step=34, wob=5):
    """A strip of land or wall: top is a number or a function of x."""
    at = top if callable(top) else (lambda x: top)
    xs = list(range(x0, x1 + step, step))
    return smooth([(x, at(x) + r.gauss(0, wob)) for x in xs], False) + f"L{x1 + 20} {bottom}L{x0 - 20} {bottom}Z"


def path(d, fill="none", **a):
    more = "".join(f' {k.replace("_", "-")}="{v}"' for k, v in a.items())
    return f'<path d="{d}" fill="{fill}"{more}/>'


def line(d, colour, width, **a):
    return path(d, stroke=colour, stroke_width=n(width), stroke_linecap="round", stroke_linejoin="round", **a)


def corners(points):
    """A shape with straight sides."""
    return "M" + "L".join(f"{n(x)} {n(y)}" for x, y in points) + "Z"


def pts(t):
    """The points of a shape as they are written down here: "x,y x,y x,y"."""
    return [tuple(float(v) for v in p.split(",")) for p in t.split()]


def closed(t):
    """A shape with no corner in it, through the points of `t`."""
    return smooth(pts(t))


def open_line(t):
    """The same, but a line that ends."""
    return smooth(pts(t), False)


def limb(t, w0, w1):
    """An arm or a leg: a line through its joints, w0 wide at the root and w1 at the end."""
    p = pts(t)
    fine = []
    for i in range(len(p) - 1):
        a, b, c, d = p[max(0, i - 1)], p[i], p[i + 1], p[min(len(p) - 1, i + 2)]
        for k in range(5):
            u = k / 5
            fine.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * u + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * u * u
                        + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * u ** 3) for j in (0, 1)))
    fine.append(p[-1])
    left, right = [], []
    for i, (x, y) in enumerate(fine):
        (x0, y0), (x1, y1) = fine[max(0, i - 1)], fine[min(len(fine) - 1, i + 1)]
        m, w = math.hypot(x1 - x0, y1 - y0) or 1, (w0 + (w1 - w0) * i / (len(fine) - 1)) / 2
        nx, ny = -(y1 - y0) / m * w, (x1 - x0) / m * w
        left.append((x + nx, y + ny))
        right.append((x - nx, y - ny))
    ex, ey = fine[-1][0] - fine[-2][0], fine[-1][1] - fine[-2][1]
    m = math.hypot(ex, ey) or 1
    return smooth(left + [(fine[-1][0] + ex / m * w1 * .45, fine[-1][1] + ey / m * w1 * .45)] + right[::-1])


def strands(r, x, top, bottom, half_top, half, k, wide, flare=1.5):
    """The trunk of a banyan: many roots grown together, open above into branches and below into the ground."""
    out = []
    for i in range(k):
        t = i / (k - 1) * 2 - 1
        x0, x1, x2 = x + t * half_top, x + t * half + r.gauss(0, 2), x + t * half * flare + r.gauss(0, 3)
        out.append((smooth([(x0, top + abs(t) * 8), (x + t * half * 1.25, top + (bottom - top) * .28),
                        (x1, top + (bottom - top) * .6), (x2, bottom + r.uniform(-3, 4))], False), t,
                wide * r.uniform(.6, 1.3)))
    return out


def leaves(r, masses, colours, count, size=(2.2, 4.6)):
    out = ""
    for _ in range(count):
        x, y, rx, ry = r.choice(masses)
        a, m = r.uniform(0, math.tau), r.uniform(.8, 1.13)
        out += path(blob(r, x + math.cos(a) * rx * m, y + math.sin(a) * ry * m, r.uniform(*size),
                r.uniform(size[0] * .6, size[1] * .7), 6, .2), jitter(r, r.choice(colours)))
    return out
