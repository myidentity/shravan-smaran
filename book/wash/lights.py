"""What gives light in The Hungry Stones: the lamp of brass, the lanterns, and the light round them. There is no other after the sun is gone."""

from book.wash.brush import closed, n, path
from book.wash.people import at, draw


def lamplight(spread):
    """The filter that `lit` and `oil_lamp` need: how softly the light ends."""
    return f'<filter id="lit" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="{spread}"/></filter>'


def lit(x, y, rx, ry, strong):
    """A warm patch on whatever stands round a flame."""
    return f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(rx)}" ry="{n(ry)}" fill="#ffc95a" opacity="{strong}" filter="url(#lit)"/>'


def oil_lamp(x, y, s=1):
    """Of brass, with a chimney of glass; the light stands round it."""
    foot = "M-11 0C-10 -4 -4 -4 -3 -8L3 -8C4 -4 10 -4 11 0Z"
    bowl = "M-3 -8C-12 -10 -13 -19 -4 -21L4 -21C13 -19 12 -10 3 -8Z"
    glass = "M-5 -23C-9 -31 -4 -36 -3.4 -50L3.4 -50C4 -36 9 -31 5 -23Z"
    collar = "M-6 -20.5L6 -20.5L5 -24L-5 -24Z"
    parts = [("thing", foot, "#b87a2a"), ("thing", bowl, "#d09a3a"), ("cloth", glass, "#ffe28a"), ("thing", collar, "#a86a2a")]
    flame = path("M0 -24C-5 -29 -1 -34 0 -41C2 -34 5 -29 0 -24Z", "#f0801e") + path("M0 -25C-2 -28 0 -31 .4 -34C1.6 -30 2 -28 0 -25Z", "#fff3c4")
    light = f'<circle cx="0" cy="-33" r="24" fill="#fff0b4" opacity=".75" filter="url(#lit)"/>'
    return (f'<g transform="translate({x} {y}) scale({s})">{light}</g>' + draw(parts, x, y, s)
        + f'<g transform="translate({x} {y}) scale({s})"><g filter="url(#skin1)">{flame}</g></g>')


def lantern(s=1):
    """Of tin and glass, an oil flame in it; it hangs from 0, 0."""
    return at(0, 0, s, [("fold", "M0 0L-4 6M0 0L4 6", "#3a2a3a", 1.2), ("thing", "M-5 6L5 6L6 9L-6 9ZM-6 22L6 22L6 25L-6 25Z", "#5a4a4a"),
        ("cloth", "M-5 9L5 9L5 22L-5 22Z", "#ffd052"), ("thing", closed("-2.4,20 -2,15 0,11 2,15 2.4,20"), "#f08a2a"), ("fold",
            "M-5 9L-5 22M5 9L5 22",
            "#5a4a4a", 1)])
