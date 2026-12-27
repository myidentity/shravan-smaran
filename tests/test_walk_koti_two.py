"""The third book from its beginning to the end of its second milestone, through the real page, the real server and the real Svaram, with a made-up Sarvam: from the shelf into the book, the first milestone
to its end and its cards, "Begin" on the second, a question that it has told and one that it tells later, its end, its cards, that the book goes on, and the shelf. By ear in English and by eye in Kannada, every step
pressed and the page never loaded again."""

import pytest

from tests.hand import REMEMBERED, Hand
from tests.made_third import KEY, NUMBER, THIRDS_FIRST, THIRDS_LAST, TWOS_FIRST, TWOS_LAST, called
from tests.page_alone_browser import everything, tap
from tests.page_browser import browser, wait_for  # noqa: F401
from tests.phone import words_in
from tests.test_walk_alone import KANNADA, LATIN, NEVER, but_for_the_third_place
from tests.test_walk_night_two import asks_in_writing, everything_given
from tests.test_walk_third_book import asks_once_more, opens, pictures_on, reads_down_to  # noqa: F401

pytestmark = pytest.mark.browser
TOLD = {"en": "What did Koti Chennaya do when he took the ball?", "kn": "ಅವನು ಚೆಂಡನ್ನು ಕಸಿದುಕೊಂಡಾಗ ಕೋಟಿ ಚೆನ್ನಯ ಏನು ಮಾಡಿದರು?"}
LATER = {"en": "What does he do to their oxen?", "kn": "ಅವನು ಅವರ ಎತ್ತುಗಳಿಗೆ ಏನು ಮಾಡುತ್ತಾನೆ?"}
STOPS_AT = 20110


@pytest.fixture
def nights():
    return 2


def to_the_end_of(app, page, way, last):
    if way == "ear":
        wait_for(page, lambda: app.her and app.her["place"] == "ended" and app.in_the_third()[1] == last, seconds=60)
    else:
        reads_down_to(page, last)
        wait_for(page, lambda: app.in_the_third()[1] == last)
        tap(page, "cards")


def is_hers(app, page):
    """As `Alone.is_hers`, but for the book's own lines: one of these tells of two rows that were ploughed, and "row" is the word for a line, which the app itself never says to her."""
    words, code = but_for_the_third_place(everything(page), app.code), app.code
    for own in (*app.night.book_numbered(NUMBER).lines(code).values(), "English", "ಕನ್ನಡ", *TOLD.values(), *LATER.values()):
        words = words.replace(own, "")
    assert not [word for word in NEVER[code] if word in words.casefold().split()] and not (LATIN if code == "kn" else KANNADA).findall(words), words


def turns_its_cards(app, page, code, night, words):
    hand = Hand(page, code, app.night.book_numbered(NUMBER))
    hand.sees(hand.words["finished_night"].format(night=words["alone"]["nights"][night.number - 1]))
    for card in night.cards():
        hand.turns_the_nights(card, 3, REMEMBERED)
    is_hers(app, page)


@pytest.mark.parametrize(("code", "way"), [("en", "ear"), ("kn", "eye")])
def test_from_the_shelf_to_the_end_of_the_second_milestone(opens, code, way):  # noqa: F811
    app = opens(code)
    page, words = app.open(), words_in(code)
    one, two = app.night.book_numbered(NUMBER).nights
    its, back, loaded = two.lines(code), words["back"], []
    page.on("domcontentloaded", lambda page: loaded.append(page.url))

    def of_the_second():
        """What of it has reached her screen or her page."""
        told = everything(page) + "".join(app.frames)
        return [line for line in its.values() if len(line) > 12 and line in told] + [name for name in [called(2)[code]] if name in told]

    # The shelf, the book, its first milestone to the end, and its three cards.
    tap(page, "shelf")
    page.wait_for_selector(".books li")
    tap(page, "open_book", KEY)
    page.wait_for_selector("[data-press=begin]")
    tap(page, "begin", way)
    to_the_end_of(app, page, way, THIRDS_LAST)
    turns_its_cards(app, page, code, one, words)
    assert app.in_the_third()[1] == THIRDS_LAST, "it does not run on by itself"
    assert not [line for line in its.values() if len(line) > 12 and line in everything(page)]
    if page.locator(".phone.home").count() == 0:  # the end leads back to the book, where the second one waits, and not away from it
        assert page.locator(".wall .main").all_inner_texts() == [words["cards"]["back_to_book"]] and back["goes_on"] not in everything(page)
        page.wait_for_timeout(1300)
        page.locator(".wall .main").click()
    page.wait_for_selector(".phone.home")

    # "Begin" on the second.
    said = everything(page)
    assert back["finished"].format(night=words["alone"]["nights"][0]) in said and called(2)[code] in said and page.locator(".main").inner_text() == back["begin"]
    fetched = page.evaluate("performance.getEntriesByType('resource').map((one) => one.name)")
    assert of_the_second() == [called(2)[code]] and not [name for name in fetched if "/night/2/" in name or "/night-02/" in name], "she has not opened it"
    page.wait_for_timeout(1300)
    page.locator(".main").click()
    wait_for(page, lambda: app.in_the_third()[1] >= TWOS_FIRST)
    if way == "ear":
        page.wait_for_selector(".pic.in img")
        wait_for(page, lambda: app.in_the_third()[0] >= STOPS_AT, seconds=20)
        tap(page, "pause")
        wait_for(page, lambda: app.her["place"] == "paused")
    else:
        reads_down_to(page, STOPS_AT)
        wait_for(page, lambda: app.in_the_third()[1] >= STOPS_AT)
    _, keys = pictures_on(page)
    assert keys and all(f"/book/{KEY}/picture/night-02/" in key for key in keys)

    # What it has told, asked by the two names that are the book's name too; and what it tells later.
    app.typed.line = 20106
    asks_in_writing(page, TOLD[code])
    page.wait_for_selector(".answer")
    assert its[20106] in page.locator(".rests, .leaf").first.inner_text(), "the book's own sentence stands under it: it was no question about the book"
    given = everything_given(app.typed)
    assert two.lines("en")[20106] in given and one.lines("en")[THIRDS_FIRST] in given and two.lines("en")[20143] not in given and two.lines("en")[TWOS_LAST] not in given
    app.typed.later = True
    asks_once_more(page, LATER[code])
    page.locator("#app").get_by_text(words["svaram"]["held"].split(".")[0]).first.wait_for()
    app.typed.later = False
    is_hers(app, page)

    # Its end, and its own three cards.
    tap(page, "go_on")
    to_the_end_of(app, page, way, TWOS_LAST)
    turns_its_cards(app, page, code, two, words)
    assert words["alone"]["the_end"][0].format(night=words["alone"]["nights"][1]) in everything(page) or way == "eye"
    if page.locator(".phone.home").count() == 0:
        assert back["goes_on"] in everything(page) and page.locator(".wall .main").get_attribute("data-press") == "shelf"
        tap(page, "leave")
    page.wait_for_selector(".phone.home")
    assert page.locator(".wall .of-the-rest").inner_text() == back["goes_on"], "a third one is not here yet"
    assert page.locator(".phone h1").inner_text() == back["finished"].format(night=words["alone"]["nights"][1])

    # The whole shelf.
    tap(page, "shelf")
    page.wait_for_selector(".books li")
    assert page.locator(f'[data-value="{KEY}"] .lamp-on.read').count() == 1 and loaded == [] and app.in_the_third()[1] == TWOS_LAST
    is_hers(app, page)
