"""Which function draws which picture of which night of which book, and how a drawing becomes a file.

The drawing is a piece of SVG; the browser that Playwright brings lays the washes on, and Pillow writes what it shows as WebP.
"""

import io
from contextlib import contextmanager

from PIL import Image
from playwright.sync_api import sync_playwright

from book.books import FIRST, name_of
from book.wash.aboard import crying, give_him_to_me, nursing, two_mothers
from book.wash.barich import alone_at_the_foot_of_the_hills, nobody_on_the_stair, servants_leave
from book.wash.coast import carried, carts, many_moons, palms, red_lamp, steamer_far_out
from book.wash.evenings import ring_by_night, she_tells_it
from book.wash.evening_river import edge_of_the_wood, he_sits_again, the_river_and_nobody, the_wind_comes
from book.wash.great_hall import all_its_doors, alone_among_the_pillars, he_laughs, the_great_hall
from book.wash.halls import bath_long_ago, bath_today, rooms_in_the_dark
from book.wash.indoors import at_her_feet, hand_on_his_head, hands, ill, stove, weeping
from book.wash.kitchen import for_a_good_dinner
from book.wash.outdoors import ashram, horses, laughed_at, tree
from book.wash.paper import HIGH, TILE, WIDE, bare_paper
from book.wash.shusta import on_the_lowest_step, river_through_the_wood, the_train
from book.wash.stroke import HIGH as LONG, WIDE as BROAD, stroke
from book.wash.talks import in_the_compartment, the_warning, waiting_room
from book.wash.tamtam import road_home, to_his_work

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
THE_WHITE_PALACE = {
    "01": ("the train on the plain, by day", the_train),
    "02": ("in the train: the stranger talks, two listen", in_the_compartment),
    "03": ("the waiting room at half past ten at night", waiting_room),
    "04": ("the river Shusta winds down through a great wood", river_through_the_wood),
    "05": ("the white palace, alone over its stair", alone_at_the_foot_of_the_hills),
    "06": ("the bath as it was, two hundred and fifty years ago", bath_long_ago),
    "07": ("the same bath now, dry and empty", bath_today),
    "08": ("the old clerk of the office warns him", the_warning),
    "09": ("the servants go down the stair before it is night", servants_leave),
    "10": ("empty rooms one behind the other, and his lamp", rooms_in_the_dark),
    "11": ("he sits in a long chair on the lowest step", on_the_lowest_step),
    "12": ("the whole stair, and nobody", nobody_on_the_stair),
}
THE_GREAT_HALL = {
    "01": ("he sits again on the lowest step, in the dusk", he_sits_again),
    "02": ("the river in the evening, and nobody", the_river_and_nobody),
    "03": ("the edge of the wood, where the crickets are", edge_of_the_wood),
    "04": ("the wind on the water and in the trees", the_wind_comes),
    "05": ("the pot, the ghee and the spices for a good dinner", for_a_good_dinner),
    "06": ("in the morning he drives himself to his work", to_his_work),
    "07": ("home in the dusk, on the road under the trees", road_home),
    "08": ("the great hall, its three rows of pillars", the_great_hall),
    "09": ("all its doors, and nobody", all_its_doors),
    "10": ("he stands small between the pillars, in the dark", alone_among_the_pillars),
    "11": ("he laughs aloud in the dark hall", he_laughs),
}
PICTURES = {1: NIGHT_ONE, 2: NIGHT_TWO}  # the first book's, by night
OF_EVERY_BOOK = {FIRST.key: PICTURES, "hungry_stones": {1: THE_WHITE_PALACE, 2: THE_GREAT_HALL}}
PAPER, STROKE = "paper", "stroke"  # what the page itself needs: the sheet, and the stroke beside a sentence
PAGE = FIRST.folder.parent.parent / "page" / "css"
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


def where(night, book=FIRST):
    """The folder of a night's pictures."""
    return book.folder / "pictures" / name_of(night)


def file_of(name, night=1, book=FIRST):
    """Where the app reads it."""
    return PAGE / f"{name}.webp" if name in (PAPER, STROKE) else where(night, book) / f"{name}.webp"


def made(browser, name, night=1, book=FIRST):
    """The bytes of one picture's file, or of one of the two things the page needs."""
    if name == STROKE:
        return as_webp(painted(browser, stroke(), BROAD, LONG, STROKE_SHARP), PAGE_QUALITY)
    if name == PAPER:  # one tile out of the middle of nine, so that it joins itself
        sheet, edge = painted(browser, bare_paper(), 3 * TILE, 3 * TILE), TILE * SHARP
        return as_webp(sheet.crop((edge, edge, 2 * edge, 2 * edge)).convert("RGB"), PAGE_QUALITY)
    return as_webp(painted(browser, OF_EVERY_BOOK[book.key][night][name][1]()).convert("RGB"))
