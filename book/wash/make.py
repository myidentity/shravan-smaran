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
PAPER = "paper"
WHERE = FOLDER / "pictures" / NIGHT
PAPER_FILE = FOLDER.parent.parent / "page" / "css" / "paper.webp"
SHARP = 2  # pixels of the file for each px of the drawing
QUALITY, PAPER_QUALITY = 84, 80
PATIENCE = 180_000  # milliseconds: a slow machine needs a while for the washes


@contextmanager
def a_browser():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            yield browser
        finally:
            browser.close()


def painted(browser, svg, wide=WIDE, high=HIGH):
    """What the browser shows of a drawing, as an image."""
    page = browser.new_page(viewport={"width": wide, "height": high}, device_scale_factor=SHARP)
    page.set_default_timeout(PATIENCE)
    page.set_content(f"<style>*{{margin:0}}svg{{display:block}}</style>{svg}")
    shown = page.screenshot()
    page.close()
    return Image.open(io.BytesIO(shown)).convert("RGB")


def as_webp(image, quality=QUALITY):
    out = io.BytesIO()
    image.save(out, "webp", quality=quality, method=6)
    return out.getvalue()


def file_of(name):
    """Where the app reads it."""
    return PAPER_FILE if name == PAPER else WHERE / f"{name}.webp"


def made(browser, name):
    """The bytes of one picture's file, or of the bare paper's: one tile out of the middle of nine, so that it joins itself."""
    if name != PAPER:
        return as_webp(painted(browser, PICTURES[name][1]()))
    sheet, edge = painted(browser, bare_paper(), 3 * TILE, 3 * TILE), TILE * SHARP
    return as_webp(sheet.crop((edge, edge, 2 * edge, 2 * edge)), PAPER_QUALITY)
