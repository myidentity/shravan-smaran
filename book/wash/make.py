"""Which function draws which picture of Night One, and how a drawing becomes a file.

The drawing is a piece of SVG; the browser that Playwright brings lays the washes on, and Pillow writes what it shows as WebP.
"""

import io
from contextlib import contextmanager

from PIL import Image
from playwright.sync_api import sync_playwright

from book.cut import FOLDER
from book.night import NIGHT
from book.wash.indoors import at_her_feet, hand_on_his_head, hands, ill, stove, weeping
from book.wash.outdoors import ashram, horses, laughed_at, tree
from book.wash.paper import HIGH, TILE, WIDE, bare_paper
from book.wash.stroke import HIGH as LONG, WIDE as BROAD, stroke

PICTURES = {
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
PAPER, STROKE = "paper", "stroke"  # what the page itself needs: the sheet, and the stroke beside a sentence
WHERE = FOLDER / "pictures" / NIGHT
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


def file_of(name):
    """Where the app reads it."""
    return PAGE / f"{name}.webp" if name in (PAPER, STROKE) else WHERE / f"{name}.webp"


def made(browser, name):
    """The bytes of one picture's file, or of one of the two things the page needs."""
    if name == STROKE:
        return as_webp(painted(browser, stroke(), BROAD, LONG, STROKE_SHARP), PAGE_QUALITY)
    if name == PAPER:  # one tile out of the middle of nine, so that it joins itself
        sheet, edge = painted(browser, bare_paper(), 3 * TILE, 3 * TILE), TILE * SHARP
        return as_webp(sheet.crop((edge, edge, 2 * edge, 2 * edge)).convert("RGB"), PAGE_QUALITY)
    return as_webp(painted(browser, PICTURES[name][1]()).convert("RGB"))
