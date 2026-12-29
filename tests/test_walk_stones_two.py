"""From the first part of The Hungry Stones into its second, through the real page, the real server and the real Svaram, with the book's own texts, cards and pictures, a made-up sound and a made-up Sarvam: she
takes the book from the shelf, finishes the first part, turns its cards, goes on to the second, asks what it has told and what comes later, comes to its end, turns its cards, reads that the book goes on and goes to the whole
shelf. By ear in English and by eye in Kannada, every step pressed and the page never loaded again."""

import re
from unittest.mock import patch

import pytest

from tests.hand import REMEMBERED, Hand
from tests.made_night import FIRST, LINES
from tests.made_stones import KEY, NUMBER, ONES_FIRST, ONES_LAST, TWOS_FIRST, TWOS_LAST, called, two_books_with_both_parts
from tests.page_alone_browser import STILL, everything, scroll_to, tap
from tests.page_browser import browser, wait_for  # noqa: F401
from tests.page_second_browser import pictures
from tests.phone import words_in
from tests.test_walk_alone import ANSWER
from tests.test_walk_cards import AtNoon
from tests.test_walk_night_two import RestsOn, asks_in_writing, everything_given
from tests.test_walk_second_book import AtTheShelf
from tests.test_walk_shelf import Asked
from tests.test_walk_third_book import reads_down_to

pytestmark = pytest.mark.browser
TOLD = {"en": "What did he hear when he sat down again?", "kn": "ಮತ್ತೆ ಕುಳಿತಾಗ ಅವನಿಗೆ ಏನು ಕೇಳಿಸಿತು?"}
LATER = {"en": "What does he find in the great hall?", "kn": "ದೊಡ್ಡ ಸಭಾಂಗಣದಲ್ಲಿ ಅವನಿಗೆ ಏನು ಎದುರಾಗುತ್ತದೆ?"}
A_LINE = 0.15  # seconds: the first part takes some eight, the second seven


@pytest.fixture
def opens(tmp_path, browser, monkeypatch):  # noqa: F811
    monkeypatch.setattr("tests.test_walk_alone.Clock", AtNoon)
    monkeypatch.setattr("tests.test_walk_alone.Sarvams", RestsOn)
    there = []

    def begin(code):
        there.append(AtTheShelf(tmp_path, two_books_with_both_parts(tmp_path / "books", A_LINE), browser, code).__enter__())
        there[0].context.route_web_socket(re.compile(r"/ws$"), Asked(code))
        return there[0]

    yield begin
    there[0].__exit__(None, None, None)


def is_hers(app, page, book):
    """What `app.is_hers` looks for, in all words but the book's own: in line 10095 a gong strikes, and in Kannada that is the word for an hour, which no screen of the app may say."""

    def but_the_books(page):
        words = everything(page)
        for line in book.lines(app.code).values():
            words = words.replace(line, "")
        return words

    with patch("tests.test_walk_alone.everything", but_the_books):
        app.is_hers(page)


def heard_of_two(app, page, code, two):
    """What of the second part is on the screen, was told her page or was fetched by it: its lines, its cards, its pictures and its sound. That it is here and what it is called is no secret."""
    told = everything(page) + "".join(app.frames)
    said = [line for line in two.lines(code).values() if line in told] + [card.question[code] for card in two.cards() if card.question[code] in told]
    fetched = page.evaluate("performance.getEntriesByType('resource').map((one) => one.name)")
    return said + [name for name in fetched if f"{KEY}/night/2/" in name or f"{KEY}/sound/2/" in name or "night-02" in name]


@pytest.mark.parametrize(("code", "way"), [("en", "ear"), ("kn", "eye")])
def test_from_the_first_part_into_the_second_to_its_end_and_to_the_shelf(opens, code, way):
    app = opens(code)
    page, words, book = app.open(), words_in(code), app.night.book_at(ONES_FIRST)
    page.set_viewport_size({"width": 390, "height": 844})  # by eye there are a hundred lines to go through: on a high phone in fewer screens
    one, two = book.nights
    loaded = []
    page.on("domcontentloaded", lambda page: loaded.append(page.url))

    # From the shelf into the book, and through its first part.
    tap(page, "shelf")
    page.wait_for_selector(".books li")
    tap(page, "open_book", KEY)
    page.wait_for_selector("[data-press=begin]")
    assert heard_of_two(app, page, code, two) == [] and called()[code] not in everything(page)
    tap(page, "begin", way)
    wait_for(page, lambda: app.her and app.in_the_second() and app.in_the_second()[1] >= ONES_FIRST)
    app.is_hers(page)
    if way == "ear":
        wait_for(page, lambda: app.her["place"] == "ended", seconds=30)
    else:
        page.wait_for_selector(".page [data-line]")
        page.wait_for_timeout(STILL)
        scroll_to(page, ONES_LAST)  # she knows this part: she goes to its end and says that she has read so far
        tap(page, "read_far")
        wait_for(page, lambda: app.in_the_second()[1] == ONES_LAST)
        tap(page, "cards")
    assert app.in_the_second()[1] == ONES_LAST and heard_of_two(app, page, code, two) == []
    hand = Hand(page, code, book)
    hand.sees(hand.words["finished_night"].format(night=words["alone"]["nights"][0]))
    for card in one.cards():
        hand.turns_the_nights(card, 3, REMEMBERED)
    app.is_hers(page)

    # The second part waits: the end leads on into it and says nothing of what is not here; and so does her first screen.
    onward = words["back"]["go_on_to"].format(night=words["alone"]["nights"][1])
    wait_for(page, lambda: page.locator(".wall .main").all_inner_texts() == [onward])  # the end stands there again behind the cards
    assert words["back"]["goes_on"] not in everything(page) and page.locator(".phone.home").count() == 0
    tap(page, "leave")
    page.wait_for_selector(".phone.home")
    assert page.locator(".home h1").inner_text() == words["back"]["finished"].format(night=words["alone"]["nights"][0]) and called()[code] in page.locator(".nights").inner_text()
    assert page.locator(".main").inner_text() == onward and heard_of_two(app, page, code, two) == [], "she has not opened it"
    page.wait_for_timeout(1300)
    page.locator(".main").click()
    wait_for(page, lambda: app.in_the_second()[1] >= TWOS_FIRST)
    if way == "ear":
        wait_for(page, lambda: app.in_the_second()[0] >= TWOS_FIRST + 7, seconds=15)
        tap(page, "pause")
        wait_for(page, lambda: app.her["place"] == "paused")
    else:
        reads_down_to(page, TWOS_FIRST + 7)
        wait_for(page, lambda: app.in_the_second()[1] >= TWOS_FIRST + 7)
    here = app.in_the_second()[1]
    assert all(f"/book/{KEY}/picture/night-02/" in address for address in pictures(page)) and app.her["book"] == NUMBER
    is_hers(app, page, book)

    # What it has told, and what comes later.
    app.typed.line = TWOS_FIRST
    asks_in_writing(page, TOLD[code])
    page.wait_for_selector(".answer")
    assert two.lines(code)[TWOS_FIRST] in page.locator(".rests, .leaf").first.inner_text(), "the book's own sentence stands under it"
    given = everything_given(app.typed)
    assert two.lines("en")[TWOS_FIRST] in given and one.lines("en")[ONES_LAST] in given and "same stranger from its first line" in given
    assert not [n for n, line in two.lines("en").items() if n > here and line in given] and not [line for line in LINES["en"].values() if line in given and line != ANSWER["en"]], "nothing after her line, and none of the first book"
    tap(page, "go_on" if way == "eye" else "back")
    app.typed.later = True
    asks_in_writing(page, LATER[code])
    page.locator("#app").get_by_text(words["svaram"]["held"].split(".")[0]).first.wait_for()
    app.typed.later = False
    is_hers(app, page, book)

    # Its end, and its three cards.
    tap(page, "go_on")
    if way == "ear":
        wait_for(page, lambda: app.her["place"] == "ended", seconds=30)
    else:
        reads_down_to(page, TWOS_LAST)
        wait_for(page, lambda: app.in_the_second()[1] == TWOS_LAST)
        tap(page, "cards")
    hand.sees(hand.words["finished_night"].format(night=words["alone"]["nights"][1]))
    for card in two.cards():
        hand.turns_the_nights(card, 3, REMEMBERED)
    assert not any(hand.shows(card.question[code]) for card in one.cards()), "those of the first part wait for their own days"
    is_hers(app, page, book)

    # The book goes on, but what comes next is not here: the end says so, and so does the first screen, which asks no more when the book suits her. Then the whole shelf.
    if way == "ear":
        page.locator("#app").get_by_text(words["back"]["goes_on"]).first.wait_for()
    if page.locator(".phone.home").count() == 0:
        tap(page, "leave")
    page.wait_for_selector(".phone.home")
    assert page.locator(".home h1").inner_text() == words["back"]["finished"].format(night=words["alone"]["nights"][1])
    assert app.in_the_second()[1] == TWOS_LAST and app.in_the_first() == (FIRST, FIRST - 1), "she has never begun the first book"
    page.locator("#app").get_by_text(words["back"]["goes_on"]).first.wait_for()
    assert page.locator("[data-press=suits]").count() == 0 and page.locator(".main").count() == 1
    tap(page, "shelf")
    page.wait_for_selector(".books li")
    assert page.locator(f'[data-value="{KEY}"] .lamp-on.read').count() == 1 and loaded == []
