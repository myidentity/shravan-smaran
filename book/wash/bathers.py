"""The young women at the bath of long ago: from behind and from afar, clothed, their hair let down. The seat is at 0, 0."""

from book.wash.brush import HAIR, closed, limb, mix, open_line
from book.wash.people import SHADE, at, head

FAIR = "#d9a988"
CLOTHES = (("#c8566a", "#f0c86a"), ("#3f8a94", "#f3d9a0"), ("#e0a040", "#b8434f"), ("#7a68a8", "#f0c86a"), ("#5f9a6a", "#f3d9a0"), ("#d98aa0",
    "#b8434f"))


def from_behind(which, lean=0, sitar=False):
    """On the rim, her back to us; what her feet do in the water is hidden by her. `sitar`: it lies in her lap, its neck over her shoulder."""
    coat, border = CLOTHES[which]
    dark = mix(coat, HAIR, .5)
    p = []
    if sitar:
        p += [("thing", closed("16,-20 26,-28 38,-24 42,-12 34,-3 22,-3 15,-10"), "#c98a4a"), ("fold", open_line("20,-14 -10,-50 -44,-92"), "#8a5a3a",
            5),
            ("fold", "M-26 -74l5 -4M-32 -81l5 -4M-38 -88l5 -4M-42 -86l-5 3M-36 -79l-5 3", "#5a3a2a", 1.4)]
    p += [("cloth", closed("-30,-3 -34,-13 -22,-22 0,-25 22,-22 34,-13 30,-3 14,3 -14,3"), mix(coat, "#fdf6e8", .35)),
        ("shade", closed("-30,-3 -10,-6 10,-6 30,-3 14,3 -14,3"), SHADE, .45)]
    up = [("cloth", limb("-15,-52 -24,-36 -22,-20", 10, 8), coat), ("cloth", limb("15,-52 24,-36 22,-20", 10, 8), coat),
        ("cloth", closed("-16,-12 -17,-34 -18,-50 -11,-59 0,-61 11,-59 18,-50 17,-34 16,-12 0,-8"), coat), ("edge", open_line("-16,-13 0,-9 16,-13"),
            border, 2.4),
        ("shade", closed("5,-10 9,-34 8,-57 16,-54 17,-34 16,-12"), SHADE, .4), ("fold", open_line("-10,-30 -11,-20 -9,-12"), dark, .9),
        ("skin", limb("0,-58 0,-68", 8, 7), FAIR),
        # her hair, let down: from the crown over her back to her waist
        ("hair", closed("-8,-74 -9,-62 -11,-50 -10,-40 -13,-31 -6,-33 -4,-25 1,-31 5,-24 7,-33 12,-30 10,-42 10,-52 9,-63 8,-74 0,-79"), HAIR),
        ("hair", closed("-10.5,-79 -8,-88 0,-91.5 8,-88 10.5,-79 9,-71 5,-66 -5,-66 -9,-71"), HAIR), ("fold",
            open_line("-4,-86 -6,-70 -7,-52 -8,-38"), "#7a5a82", .9),
        ("fold", open_line("1,-88 1,-68 0,-48 1,-36"), "#7a5a82", .9), ("fold", open_line("6,-84 7,-68 6,-50 8,-38"), "#7a5a82", .8),
        ("edge", open_line("-10,-80 -5,-84 0,-85 5,-84 10,-80"), border, 2.2), ("edge", "M0 -85l0 .1", "#fff3cf", 3)]
    return p + [("at", (0, 0, 1, 1, lean), up)]


def from_the_side(which):
    """Far off, looking to the right, on the rim; her feet go down into the water."""
    coat, border = CLOTHES[which]
    dark = mix(coat, HAIR, .5)
    return [("skin", limb("26,-8 27,6 29,20", 7, 5), FAIR), ("cloth", closed("-16,1 -18,-14 -6,-20 14,-19 28,-15 32,-4 26,2 4,4"), mix(coat,
        "#fdf6e8", .35)),
        ("cloth", closed("-14,-6 -17,-28 -13,-50 -4,-58 6,-55 11,-42 9,-24 12,-8 0,-3"), coat), ("edge", open_line("-14,-7 0,-4 12,-9"), border, 2.2),
        ("fold", open_line("-6,-50 -5,-30 -4,-12"), dark, .9), ("skin", limb("1,-55 3,-64", 7, 7), FAIR), ("skin", limb("8,-30 18,-24 26,-18", 5, 4),
            FAIR),
        ("cloth", limb("-1,-49 4,-36 14,-27", 9, 7), coat),
        ("hair", closed("-2,-86 -10,-80 -14,-64 -17,-44 -14,-30 -8,-28 -5,-44 -3,-62 2,-78"), HAIR), at(4, -74, .92, head("side", "krishna", "down",
            "smile", FAIR))]
