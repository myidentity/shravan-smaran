"""Somebody who reads Hindi, in a book that is asked in writing only there and answers with its own line alone (`--only-typed-in`, `--only-the-book-in`), through the real page, the real server and the real Svaram, with a
made-up Sarvam: from the first screen over the shelf into that book, a question by the press and one more, its end and its three cards, the card of what was asked on the next day; and then into the first book, which is
asked aloud as ever. Every step is pressed, and the page is loaded again only for the day that has gone by."""

import pytest

from server.limits import Limits
from server.live import Times
from tests.hand import REMEMBERED, Hand
from tests.made_call import LIBRARY, running
from tests.made_hindi import opened, with_hindi
from tests.made_night import LINES
from tests.made_second import KEY, SECOND_FIRST, SECOND_LINES, two_books_in
from tests.page_alone_browser import everything, tap
from tests.page_browser import FONTS, _font, browser, until, wait_for  # noqa: F401
from tests.page_hindi import foreign
from tests.page_shelf_screens import to_the_shelf
from tests.phone import words_in
from tests.test_walk_alone import A_DAY, ANSWER, WATCH_BOOK, Sarvams, a_voice
from tests.test_walk_cards import AtNoon
from tests.test_walk_night_two import RestsOn
from tests.worker_stand_ins import purse_in
from worker.written import WrittenAnswers

pytestmark = pytest.mark.browser
LIMITS = Limits(languages="en,kn,hi", only_typed_in=f"hi:{KEY}", only_the_book_in=f"hi:{KEY}")
RESTS_ON = SECOND_FIRST + 1
ASKED, ASKED_TOO = "वह कहाँ रहता था?", "और अकेला क्यों?"
LISTENS = "button[data-press=done]:not([aria-disabled])"


class Phone:
    def __init__(self, folder, browser):  # noqa: F811
        book = two_books_in(folder / "books")
        self.night, self.clock, self.typed, self.problems = opened(book, with_hindi(folder / "books", book)), AtNoon(), RestsOn("hi"), []
        self.typed.line = RESTS_ON

        def written(app):
            return WrittenAnswers(db_path=folder / "club.db", night=self.night, client=self.typed, purse=purse_in(folder), limits=app.limits, clock=self.clock, synthesize=a_voice)

        self.app = running(folder, self.night, lambda person: Sarvams("hi"), times=Times(count=0.1), clock=self.clock, limits=LIMITS, make_written=written)
        self.running = self.app.__enter__()
        self.context = browser.new_context(viewport={"width": 390, "height": 664}, locale="hi-IN", has_touch=True, is_mobile=True, permissions=["microphone"], reduced_motion="reduce")
        self.context.route("**/page/js/livekit.js", lambda route: route.fulfill(content_type="text/javascript", body=LIBRARY.read_text()))
        self.context.route(FONTS, _font)

    def open(self):
        page = self.context.new_page()
        page.on("pageerror", lambda problem: self.problems.append(str(problem)))
        page.add_init_script(WATCH_BOOK)
        page.set_default_timeout(8000)
        page.goto(self.running.address)
        page.wait_for_selector("button")
        return page

    def close(self):
        self.context.close()
        self.app.__exit__(None, None, None)


@pytest.fixture
def phone(tmp_path, browser):  # noqa: F811
    (tmp_path / "books").mkdir()
    phone = Phone(tmp_path, browser)
    yield phone
    phone.close()
    assert phone.problems == []


def is_answered_by_the_book(page, words):
    """She writes; the line of the book is all that comes, and nothing on the screen speaks of a microphone."""
    page.wait_for_selector("textarea.ask")
    assert "माइक" not in everything(page) and page.locator("[data-press=speak]").count() == 0
    page.locator("textarea.ask").fill(words)
    tap(page, "send")
    page.wait_for_selector(".rests")
    assert page.locator(".rests").inner_text().strip() == SECOND_LINES["hi"][RESTS_ON] and page.locator(".answer").count() == 0 and page.locator("[data-press=hear_it]").count() == 0
    assert not any(answer in everything(page) for answer in ANSWER.values()) and foreign(everything(page), "hi") == []


def test_from_the_first_screen_to_the_card_of_the_next_day_and_into_the_book_that_is_asked_aloud(phone):
    page, second = phone.open(), phone.night.beside[0]
    assert page.evaluate("document.documentElement.lang") == "hi"
    to_the_shelf(page)
    tap(page, "open_book", KEY)
    tap(page, "begin", "ear")
    until(page, "book().currentTime > 1.2")
    tap(page, "ask")
    is_answered_by_the_book(page, ASKED)
    tap(page, "type")
    is_answered_by_the_book(page, ASKED_TOO)
    assert phone.running.call.svarams == {} == phone.running.call.rooms, "nothing of a call was made"
    assert not any("translate from English" in repr(request) for request in phone.typed.asked_to_write), "and no model was asked for Hindi"

    # Its end, and the three cards that are part of the book.
    tap(page, "go_on")
    hand = Hand(page, "hi", second)
    hand.sees(hand.words["finished_night"].format(night=words_in("hi")["alone"]["nights"][0]))
    for card in second.nights[0].cards():
        hand.turns_the_nights(card, 3, REMEMBERED)

    # The next day: what was asked, with the book's own line behind it and nothing else.
    page.close()
    phone.running.stop()
    phone.clock.ahead += A_DAY
    phone.running.start()
    page = phone.open()
    hand = Hand(page, "hi", second)
    hand.opens_the_cards(2)
    for asked in (ASKED, ASKED_TOO):
        hand.sees(asked)
        hand.press("show_it")
        hand.sees(SECOND_LINES["hi"][RESTS_ON])
        assert not any(answer in everything(page) for answer in ANSWER.values()) and foreign(everything(page), "hi") == []
        hand.press(REMEMBERED)

    # The first book, which is asked aloud.
    to_the_shelf(page)
    tap(page, "open_book", "shyamchi_aai")
    tap(page, "begin", "ear")
    wait_for(page, lambda: any(LINES["hi"][line] in everything(page) for line in (5, 6)))
    tap(page, "ask")
    page.wait_for_selector(LISTENS)
    until(page, "window.madeCall?.rooms.size === 1")
    assert len(phone.running.call.svarams) == 1, "Svaram was sent"
