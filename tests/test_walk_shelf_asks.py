"""The shelf is asked through everything that lies between her press and the books: the real page, the real server and its road, the real asking with the kept vectors, and only Sarvam is made
up. Typed and said aloud, in both languages, by somebody who is nobody yet and stays it."""

import sqlite3
from dataclasses import replace

import pytest

from book.shelf import load_shelf
from book.vectors import load_vectors
from tests.page_alone_browser import has, tap
from tests.page_browser import browser, until, wait_for  # noqa: F401
from tests.phone import words_in
from tests.shelf_stand_ins import AtTheShelf, Wire, chose
from tests.stand_in import written
from tests.test_server_shelf import with_every_voice  # noqa: F401
from tests.test_walk_alone import SECRET, TYPED, Alone
from tests.worker_stand_ins import purse_in
from worker.written import WrittenAnswers

pytestmark = pytest.mark.browser
SHELF = load_shelf()
ROWS = {book.id: book for book in SHELF.books}
WHY = {
    "en": {"gitanjali": "Quiet songs full of rain, for a still evening.", "hungry_stones": "A ghost story in an old white palace."},
    "kn": {"gitanjali": "ಶಾಂತ ಸಂಜೆಗೆ ಮಳೆ ತುಂಬಿದ ಹಾಡುಗಳು.", "hungry_stones": "ಹಳೆಯ ಬಿಳಿ ಅರಮನೆ, ಒಂದು ದೆವ್ವದ ಕಥೆ."},
}
NEAREST = {"en": ("shyamchi_aai", "A boy and his mother, in a village in India."), "kn": ("shyamchi_aai", "ಭಾರತದ ಒಂದು ಹಳ್ಳಿ, ಒಬ್ಬ ಹುಡುಗ, ಅವನ ತಾಯಿ.")}  # the one book that this server has: it stands before what cannot be read
TOO_MUCH = {"en": "An old white palace that wakes at night.", "kn": "ರಾತ್ರಿ ಎಚ್ಚರಗೊಳ್ಳುವ ಹಳೆಯ ಬಿಳಿ ಅರಮನೆ."}
SPOKEN = {"en": "Quiet poems for a rainy evening", "kn": "ಮಳೆಯ ಸಂಜೆಗೆ ಶಾಂತವಾದ ಕವಿತೆಗಳು"}
WEBM = b"\x1a\x45\xdf\xa3"


def between(*ids):
    """The numbers of a request that lies between these books as they are kept."""
    kept = load_vectors(SHELF)
    numbers = [sum(places) for places in zip(*(kept[one] for one in ids), strict=True)]
    length = sum(number**2 for number in numbers) ** 0.5
    return [number / length for number in numbers]


class RealAsking(Alone):
    """What answers in writing is the app's own, with its own shelf. `limits`: what is other than the app's."""

    def __init__(self, *what, **limits):
        super().__init__(*what)
        self.shelf_limits, self.wire = limits, Wire({"query: ": between("gitanjali", "hungry_stones")})
        self.typed = AtTheShelf()

    def _written(self, app):
        return WrittenAnswers(
            db_path=self.folder / "club.db", night=self.night, client=self.typed, purse=purse_in(self.folder), limits=replace(app.limits, **self.shelf_limits),
            clock=self.clock, way=self.wire.way(),
        )  # fmt: skip

    def chooses(self, *books, after=0.1, whys=None):
        """What the model gives back to the next request. In Kannada it is first asked for her words in English."""
        whys = whys or WHY[self.code]
        into = [] if self.code == "en" else [written("Something quiet")]
        self.typed.writings += [*into, (after, chose(*((one, whys.get(one, "?")) for one in books)))]

    def in_the_store(self):
        with sqlite3.connect(self.folder / "club.db") as db:
            return "\n".join(db.iterdump())


@pytest.fixture(params=["en", "kn"])
def open_app(request, tmp_path, with_every_voice, browser):  # noqa: F811
    opened = []

    def start(**limits):
        app = RealAsking(tmp_path, with_every_voice("made_night"), browser, request.param, **limits)
        opened.append(app.__enter__())
        return app

    yield start
    for app in opened:
        app.__exit__(None, None, None)


def to_the_shelf(app):
    page = app.open()
    tap(page, "shelf")
    page.wait_for_selector(".books li")
    return page


def types(page, text):
    page.locator(".mood textarea").fill(text)
    tap(page, "ask_shelf")


def shown(page):
    """[(id, the sentence)] of what was found."""
    page.wait_for_selector(".three-found")
    return [tuple(one) for one in page.locator(".three-found .its-book").evaluate_all("all => all.map((one) => [one.dataset.value, one.querySelector('.reason').textContent])")]


def test_what_she_presses_and_types_goes_all_the_way_and_brings_books_of_the_shelf(open_app):
    alone = open_app()
    page, words = to_the_shelf(alone), words_in(alone.code)["shelf"]
    alone.chooses("hungry_stones")
    tap(page, "example", "1")
    assert shown(page) == [NEAREST[alone.code], ("hungry_stones", WHY[alone.code]["hungry_stones"])] and page.locator(".told-you").count() == 0, "its own book, which the model left out, and it is not called the nearest"
    [its_words] = [one["says"][alone.code] for one in SHELF.examples if one["id"] == "shyamchi_aai"]
    assert its_words in alone.typed.everything_asked and page.locator("textarea").input_value() == its_words

    alone.chooses("gitanjali", "harry_potter", "hungry_stones")
    types(page, TYPED)
    page.wait_for_function("document.querySelectorAll('.three-found .its-book').length === 3")
    assert page.locator(".told-you").inner_text().split() == " ".join(words["nearest"]).split()
    assert shown(page) == [NEAREST[alone.code]] + [(one, WHY[alone.code][one]) for one in ("gitanjali", "hungry_stones")], "a book that is not there is not drawn"
    assert SECRET in alone.typed.everything_asked and page.locator("textarea").input_value() == TYPED

    alone.chooses()
    types(page, f"{TYPED} 2")
    page.wait_for_selector("[data-press=ask_anew]")
    assert page.locator(".told-you").inner_text().split() == " ".join(words["nothing"]).split() and page.locator(".books li").count() == len(SHELF.books)

    assert alone.her is None, "none of it makes her a person"
    assert SECRET not in alone.in_the_store() and not any(SECRET in line for line in alone.log.lines)
    assert SECRET not in (alone.folder / "ledger.jsonl").read_text(encoding="utf-8")


def test_a_sentence_that_says_more_of_the_ghost_story_than_may_be_said_gives_way_to_the_books_own(open_app):
    alone = open_app()
    page, too_much = to_the_shelf(alone), TOO_MUCH[alone.code]
    alone.chooses("hungry_stones", "gitanjali", whys={"hungry_stones": too_much, "gitanjali": too_much})
    types(page, TYPED)
    assert shown(page) == [NEAREST[alone.code], ("hungry_stones", ROWS["hungry_stones"].says[alone.code]), ("gitanjali", too_much)], "of every other book it stands"


def test_what_she_says_aloud_comes_into_the_field_and_brings_its_books(open_app):
    alone = open_app()
    page = to_the_shelf(alone)
    alone.typed.hearings.append(type("Heard", (), {"transcript": SPOKEN[alone.code]})())
    alone.chooses("gitanjali")
    tap(page, "speak_shelf")
    page.wait_for_selector(".is-heard [data-press=done_speaking]:not([aria-disabled])")
    page.wait_for_timeout(900)
    tap(page, "done_speaking")
    assert shown(page) == [NEAREST[alone.code], ("gitanjali", WHY[alone.code]["gitanjali"])] and page.locator("textarea").input_value() == SPOKEN[alone.code]
    [heard] = alone.typed.heard
    name, sound, kind = heard["file"]
    assert (name, kind, sound[:4]) == ("said.webm", "audio/webm", WEBM) and len(sound) > 1000 and heard["language_code"] == f"{alone.code}-IN"
    assert SPOKEN[alone.code] in alone.typed.everything_asked and alone.her is None
    assert SPOKEN[alone.code] not in alone.in_the_store() and not any(SPOKEN[alone.code] in line for line in alone.log.lines)


def test_a_newer_asking_takes_the_place_of_the_one_under_way(open_app):
    alone = open_app()
    page = to_the_shelf(alone)
    alone.chooses("hungry_stones", after=2.0)
    types(page, "the older one")
    page.wait_for_selector(".looks")
    tap(page, "whole_shelf")
    assert has(page, "example")
    alone.typed.writings.clear()
    alone.chooses("gitanjali")
    types(page, "the newer one")
    assert [one for one, _ in shown(page)] == ["shyamchi_aai", "gitanjali"]
    page.wait_for_timeout(2300)
    assert [one for one, _ in shown(page)] == ["shyamchi_aai", "gitanjali"], "what the older one brings comes to nobody"


def test_what_goes_wrong_at_sarvam_is_told_and_asked_again_it_goes_through(open_app):
    alone = open_app()
    page, words = to_the_shelf(alone), words_in(alone.code)["shelf"]
    alone.typed.writings.append(RuntimeError(SECRET))
    types(page, TYPED)
    page.wait_for_selector(".choice [data-press=ask_shelf]")
    assert page.locator(".told-you").inner_text() == words["too_long"] and page.locator("textarea").input_value() == TYPED
    alone.chooses("gitanjali")
    page.wait_for_timeout(850)
    page.locator(".choice [data-press=ask_shelf]").click()
    assert [one for one, _ in shown(page)] == ["shyamchi_aai", "gitanjali"] and not any(SECRET in line for line in alone.log.lines)


def test_past_the_top_of_her_day_the_shelf_says_so_and_stands_there(open_app):
    alone = open_app(rupees_for_shelf_a_person=0.05)
    page, words = to_the_shelf(alone), words_in(alone.code)["shelf"]
    types(page, TYPED)
    page.wait_for_selector(".told-you:not(.looks)")
    assert page.locator(".told-you").inner_text().split() == " ".join(words["enough"]).split() and page.locator(".mood").count() == 0
    assert alone.typed.asked_to_write == [] == alone.wire.asked, "nothing was sent"
    tap(page, "whole_shelf")
    wait_for(page, lambda: page.locator(".told-you").count() == 0)
    assert page.locator(".books li").count() == len(SHELF.books) and page.locator(".mood").count() == 0
