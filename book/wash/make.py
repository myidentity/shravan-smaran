"""Which function draws which picture of which night, and how a drawing becomes a file.

The drawing is a piece of SVG; the browser that Playwright brings lays the washes on, and Pillow writes what it shows as WebP.
"""

import io
from contextlib import contextmanager

from PIL import Image
from playwright.sync_api import sync_playwright

from book.cut import FOLDER, name_of
from book.wash.aboard import crying, give_him_to_me, nursing, two_mothers
from book.wash.coast import carried, carts, many_moons, palms, red_lamp, steamer_far_out
from book.wash.evenings import ring_by_night, she_tells_it
from book.wash.indoors import at_her_feet, hand_on_his_head, hands, ill, stove, weeping
from book.wash.outdoors import ashram, horses, laughed_at, tree
from book.wash.paper import HIGH, TILE, WIDE, bare_paper
from book.wash.stroke import HIGH as LONG, WIDE as BROAD, stroke

NIGHT_ONE = {
    "01": ("the ring at the ashram, Shyam speaking", ashram),
    "02": ("his mother ill, he at her side", ill),
    "03": ("the banyan, the women going round it", tree),
    "04": ("she takes his hand in hers", hands),
    "05": ("children laughing, he with his head down", laughed_at),
    "06": ("the coconut behind the stove, she in the door", stove),
    "07": ("Krishna drives the horses", horses),
    "08": ("the end of her sari at her eyes", weeping),
    "09": ("he at her feet, her hands in her lap", at_her_feet),
    "10": ("he at her feet, her hand on his head", hand_on_his_head),
}
NIGHT_TWO = {
    "01": ("the ring again, and it is night; one of them has asked", ring_by_night),
    "02": ("a row of bullock carts on the way to the harbour", carts),
    "03": ("no jetty: boatmen carry people through the water to the boat", carried),
    "04": ("the coconut palms at the shore, the sea, the old fort", palms),
    "05": ("the lighthouse on its high hill, its red lamp turning", red_lamp),
    "06": ("the moon over the sea, a hundred moons on the water", many_moons),
    "07": ("in the rowing boat, his mother and his aunt, each with her little one", two_mothers),
    "08": ("from the boat: the lights of the shore, far out the steamer", steamer_far_out),
    "09": ("the aunt's child cries, and heads turn", crying),
    "10": ("his mother holds out her arms for him", give_him_to_me),
    "11": ("she nurses the aunt's child, and he is quiet", nursing),
    "12": ("at home, years later: she tells it to Shyam", she_tells_it),
}
PICTURES = {1: NIGHT_ONE, 2: NIGHT_TWO}
PAPER, STROKE = "paper", "stroke"  # what the page itself needs: the sheet, and the stroke beside a sentence
PAGE = FOLDER.parent.parent / "page" / "css"
SHARP, STROKE_SHARP = 2, 3  # pixels of the file for each px of the drawing
QUALITY, PAGE_QUALITY = 84, 80
PATIENCE = 180_000  # milliseconds: a slow machine needs a while for the washes


@contextmanager
def a_browser():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            yield browser
        finally:
            browser.close()


def painted(browser, svg, wide=WIDE, high=HIGH, sharp=SHARP):
    """What the browser shows of a drawing, as an image; where nothing is painted one can see through it."""
    page = browser.new_page(viewport={"width": wide, "height": high}, device_scale_factor=sharp)
    page.set_default_timeout(PATIENCE)
    page.set_content(f"<style>*{{margin:0}}svg{{display:block}}</style>{svg}")
    shown = page.screenshot(omit_background=True)
    page.close()
    return Image.open(io.BytesIO(shown))


def as_webp(image, quality=QUALITY):
    out = io.BytesIO()
    image.save(out, "webp", quality=quality, method=6)
    return out.getvalue()


def where(night):
    """The folder of a night's pictures."""
    return FOLDER / "pictures" / name_of(night)


def file_of(name, night=1):
    """Where the app reads it."""
    return PAGE / f"{name}.webp" if name in (PAPER, STROKE) else where(night) / f"{name}.webp"


def made(browser, name, night=1):
    """The bytes of one picture's file, or of one of the two things the page needs."""
    if name == STROKE:
        return as_webp(painted(browser, stroke(), BROAD, LONG, STROKE_SHARP), PAGE_QUALITY)
    if name == PAPER:  # one tile out of the middle of nine, so that it joins itself
        sheet, edge = painted(browser, bare_paper(), 3 * TILE, 3 * TILE), TILE * SHARP
        return as_webp(sheet.crop((edge, edge, 2 * edge, 2 * edge)).convert("RGB"), PAGE_QUALITY)
    return as_webp(painted(browser, PICTURES[night][name][1]()).convert("RGB"))
