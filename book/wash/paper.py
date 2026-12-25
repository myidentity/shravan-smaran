"""The paper and the paint. A wash is a flat shape that a filter of the browser turns into watercolour: its edge wanders, the pigment gathers at
the rim and settles unevenly in the grain. Washes are multiplied one over another, a little ink on top, and much of the sheet stays bare.
"""

from book.wash.brush import line, path

WIDE, HIGH = 390, 480  # one picture; its foot goes 24 px down behind the panel
PAPER, INK = "#fcf7ec", "#2b1033"
TILE = 260  # the bare paper repeats after so many px

GRAIN = '''<filter id="paper" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
<feTurbulence type="fractalNoise"{more} baseFrequency=".42" numOctaves="4" seed="8"/>
<feColorMatrix values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 1 0 0 0 0"/>
<feDiffuseLighting surfaceScale=".48" diffuseConstant="1.12" lighting-color="#fffdf6"><feDistantLight azimuth="225" elevation="62"/>
</feDiffuseLighting></filter>'''


def only_alpha(red, blue, shift):
    """The matrix that makes a strength out of a noise: from its red or its blue."""
    return f'values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 {red} 0 {blue} 0 {shift}"'


def a_wash(name, seed, wander, freq, rim, body, soft=.35, pool=(2.9, -.72), under=.42):
    """`wander`: how far the edge strays; `rim`: how wide the pigment gathers at it; `pool`: how unevenly it lies within."""
    return f'''<filter id="{name}" x="-25%" y="-25%" width="150%" height="150%" color-interpolation-filters="sRGB">
<feTurbulence type="fractalNoise" baseFrequency="{freq}" numOctaves="5" seed="{seed}" result="big"/>
<feTurbulence type="fractalNoise" baseFrequency=".5" numOctaves="2" seed="{seed + 40}" result="fine"/>
<feDisplacementMap in="SourceGraphic" in2="big" scale="{wander}" xChannelSelector="R" yChannelSelector="G" result="a"/>
<feDisplacementMap in="a" in2="fine" scale="2.2" xChannelSelector="G" yChannelSelector="R" result="b"/>
<feGaussianBlur in="b" stdDeviation="{soft}" result="shape"/>
<feColorMatrix in="big" {only_alpha(0, *pool)} result="pool"/>
<feColorMatrix in="fine" {only_alpha(1.5, 0, .18)} result="grain"/>
<feComposite in="shape" in2="pool" operator="in" result="p"/><feComposite in="p" in2="grain" operator="in" result="p2"/>
<feComponentTransfer in="p2" result="wash"><feFuncA type="linear" slope="{body}"/></feComponentTransfer>
<feComponentTransfer in="shape" result="under"><feFuncA type="linear" slope="{under}"/></feComponentTransfer>
<feGaussianBlur in="shape" stdDeviation="{rim}" result="in"/><feComposite in="shape" in2="in" operator="out" result="edge"/>
<feComponentTransfer in="edge" result="rim"><feFuncA type="linear" slope=".95"/></feComponentTransfer>
<feMerge><feMergeNode in="under"/><feMergeNode in="wash"/><feMergeNode in="rim"/></feMerge></filter>'''


def wet_in_wet(i):
    """A sky: nothing but bleeding."""
    return f'''<filter id="wet{i}" x="-60%" y="-60%" width="220%" height="220%" color-interpolation-filters="sRGB">
<feTurbulence type="fractalNoise" baseFrequency=".009 .013" numOctaves="5" seed="{i * 5}" result="t"/>
<feGaussianBlur in="SourceGraphic" stdDeviation="13" result="b"/>
<feDisplacementMap in="b" in2="t" scale="95" xChannelSelector="R" yChannelSelector="G" result="d"/>
<feColorMatrix in="t" {only_alpha(0, 2.6, -.5)} result="g"/>
<feComposite in="d" in2="g" operator="in" result="x"/><feMerge><feMergeNode in="x"/></feMerge></filter>'''


def a_wall(i):
    """Even, laid on with a broad brush from side to side."""
    return f'''<filter id="wall{i}" x="-10%" y="-10%" width="120%" height="120%" color-interpolation-filters="sRGB">
<feTurbulence type="fractalNoise" baseFrequency=".008 .022" numOctaves="5" seed="{i * 3 + 1}" result="t"/>
<feTurbulence type="fractalNoise" baseFrequency=".5" numOctaves="2" seed="{i}" result="fine"/>
<feDisplacementMap in="SourceGraphic" in2="t" scale="7" xChannelSelector="R" yChannelSelector="G" result="shape"/>
<feColorMatrix in="t" {only_alpha(0, 1.1, .32)} result="pool"/><feColorMatrix in="fine" {only_alpha(.9, 0, .5)} result="grain"/>
<feComposite in="shape" in2="pool" operator="in" result="p"/><feComposite in="p" in2="grain" operator="in" result="a"/>
<feGaussianBlur in="shape" stdDeviation="1.6" result="in"/><feComposite in="shape" in2="in" operator="out" result="edge"/>
<feMerge><feMergeNode in="a"/><feMergeNode in="edge"/></feMerge></filter>'''


INK_AND_DRY = f'''<filter id="ink" x="-20%" y="-20%" width="140%" height="140%">
<feTurbulence type="fractalNoise" baseFrequency=".045" numOctaves="3" seed="9" result="t"/>
<feDisplacementMap in="SourceGraphic" in2="t" scale="3.4" xChannelSelector="R" yChannelSelector="G" result="d"/>
<feTurbulence type="fractalNoise" baseFrequency=".09" numOctaves="3" seed="21"/>
<feColorMatrix {only_alpha(5, 0, -1.7)} result="a"/><feComposite in="d" in2="a" operator="in"/></filter>
<filter id="dry" x="-20%" y="-20%" width="140%" height="140%">
<feTurbulence type="fractalNoise" baseFrequency=".05" numOctaves="3" seed="3" result="t"/>
<feDisplacementMap in="SourceGraphic" in2="t" scale="4"/></filter>'''


def filters():
    """Every brush there is: big, mid and small washes and the wet ones, six of each; cloth, skin and wall, four of each; ink; the dry brush; the paper."""
    out = []
    for i in range(1, 7):
        out.append(a_wash(f"big{i}", i * 7, 34, .011, 5, .8))
        out.append(a_wash(f"mid{i}", i * 11, 13, .025, 2.6, .85))
        out.append(a_wash(f"small{i}", i * 13, 3.4, .06, 1.2, .8, .25))
        out.append(wet_in_wet(i))
    out.append(INK_AND_DRY + GRAIN.format(more=""))
    # people have a calmer edge than a tree has
    for i in range(1, 5):
        out.append(a_wash(f"cloth{i}", i * 17, 2.2, .05, 1.1, .85, .25))
        out.append(a_wash(f"skin{i}", i * 19, 1.1, .05, .8, .95, .2, pool=(1.7, .1), under=.6))
        out.append(a_wall(i))
    return "".join(out)


def wash(shape, brush, op=1):
    return f'<g filter="url(#{brush})" style="mix-blend-mode:multiply" opacity="{op}">{shape}</g>'


def keep_white(d, op=1):
    """Bare paper where something will stand: a wash laid over another would show it."""
    return f'<g filter="url(#dry)" opacity="{op}">{path(d, PAPER, stroke=PAPER, stroke_width=1.5)}</g>'


def ink(*ds, w=.9, op=.8):
    return f'<g filter="url(#ink)" opacity="{op}">' + "".join(line(d, INK, w) for d in ds) + "</g>"


def picture(body, extra=""):
    """One flat picture. Its upper edge runs out into the bare paper, so that text can stand above it."""
    size = f'width="{WIDE}" height="{HIGH}"'
    fade = "".join(f'<stop offset="{at}" stop-color="{c}"/>' for at, c in ((0, "#000"), (.04, "#000"), (.3, "#fff")))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" {size} viewBox="0 0 {WIDE} {HIGH}"><defs>{filters()}{extra}
<linearGradient id="soft" x1="0" y1="0" x2="0" y2="1">{fade}</linearGradient>
<mask id="top"><rect {size} fill="url(#soft)"/></mask></defs>
<rect {size} fill="{PAPER}"/><g mask="url(#top)"><g>{body}</g></g>
<rect {size} filter="url(#paper)" style="mix-blend-mode:multiply" opacity=".5"/></svg>'''


def bare_paper():
    """Nine tiles of the sheet with nothing on it; the one in the middle joins itself on every side."""
    grain = '<rect width="260" height="260" filter="url(#paper)" style="mix-blend-mode:multiply" opacity=".5"/>'
    tiles = "".join(f'<svg x="{x}" y="{y}" width="{TILE}" height="{TILE}">{grain}</svg>' for x in (0, 260, 520)
        for y in (0, 260, 520))
    return f'''<svg width="780" height="780" viewBox="0 0 780 780"><defs>{GRAIN.format(more=' stitchTiles="stitch"')}</defs>
<rect width="780" height="780" fill="{PAPER}"/>{tiles}</svg>'''


def grad(i, *stops, d="0 0 0 1"):
    """A gradient by the name `i`; each stop is (where, colour, strength), from above to below unless `d` says otherwise."""
    x1, y1, x2, y2 = d.split()
    inside = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
    return f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{inside}</linearGradient>'
