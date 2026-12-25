"""The one stroke of yellow beside the sentence that is being read: a full brush set down at the top and drawn down until it runs dry.

The page stretches the middle of it to the height of the sentence (`border-image`), so that both ends stay a brush's.
"""

from book.wash.brush import path

WIDE, HIGH = 18, 150
YELLOW, DEEP = "#ffc94d", "#d98a10"
SHAPE = "M3 9C5 5 12 2.5 14.6 5C15.8 28 13.6 66 14.4 100C14.6 122 14.2 138 13 147L4.6 148C3.8 130 4.6 110 4 90C3.4 60 2 32 3 9Z"
WET = ((0, .8), (.07, 1), (.55, .94), (.86, .66), (1, .4))  # how much paint is left in the brush, from its top to its end


def bristles():
    """Where the paint gets thin the hairs of the brush part: a noise of long threads is cut away from it."""
    return f'''<filter id="bristles" x="-60%" y="-8%" width="220%" height="116%" color-interpolation-filters="sRGB">
<feTurbulence type="fractalNoise" baseFrequency=".06 .018" numOctaves="3" seed="7" result="hand"/>
<feTurbulence type="fractalNoise" baseFrequency=".62 .012" numOctaves="3" seed="23" result="noise"/>
<feColorMatrix in="noise" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 1 0 0 0 0" result="hairs"/>
<feDisplacementMap in="SourceGraphic" in2="hand" scale="5" xChannelSelector="R" yChannelSelector="G" result="paint"/>
<feComposite in="paint" in2="hairs" operator="arithmetic" k1="0" k2="1" k3="1.1" k4="-1.02" result="left"/>
<feColorMatrix in="left" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 7 0" result="threads"/>
<feColorMatrix in="paint" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 9 0" result="whole"/>
<feComposite in="threads" in2="whole" operator="in" result="mark"/>
<feFlood flood-color="{YELLOW}"/><feComposite in2="mark" operator="in" result="yellow"/>
<feColorMatrix in="hairs" values="0 0 0 0 .91 0 0 0 0 .63 0 0 0 0 .12 0 0 0 4 -1.9"/><feComposite in2="mark" operator="in"/>
<feComponentTransfer result="streaks"><feFuncA type="linear" slope=".5"/></feComponentTransfer>
<feGaussianBlur in="mark" stdDeviation=".8" result="inner"/><feComposite in="mark" in2="inner" operator="out" result="edge"/>
<feFlood flood-color="{DEEP}"/><feComposite in2="edge" operator="in" result="rim"/>
<feMerge><feMergeNode in="yellow"/><feMergeNode in="streaks"/><feMergeNode in="rim"/></feMerge></filter>'''


def stroke():
    wet = "".join(f'<stop offset="{at}" stop-opacity="{paint}"/>' for at, paint in WET)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{WIDE}" height="{HIGH}" viewBox="0 0 {WIDE} {HIGH}"><defs>{bristles()}
<linearGradient id="wet" x1="0" y1="0" x2="0" y2="1">{wet}</linearGradient></defs>
<g filter="url(#bristles)">{path(SHAPE, "url(#wet)")}</g></svg>'''
