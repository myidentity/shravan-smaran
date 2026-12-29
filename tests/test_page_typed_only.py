"""A book that is asked in writing only in the language she reads in (`you.typed_only`): every press that asks it opens the field at once, by ear and by eye, and no word and no sign says that a microphone is missing or
that anything is wrong. In every other book and language the press opens the microphone, as ever."""

import re

import pytest

from tests.page_alone_browser import alone, browser, everything, has, opens, tap  # noqa: F401
from tests.page_alone_texts import a_book
from tests.page_browser import LOW, until, wait_for
from tests.page_second_book import FIRST_BOOK, SECOND_BOOK
from tests.page_second_screens import INSIDE, MANY, OF_THIS_BOOK, START, made_up
from tests.page_server import FIRST
from tests.page_shelf_screens import to_the_shelf
from tests.phone import words_in

pytestmark = pytest.mark.browser
WAYS = pytest.mark.parametrize("way", ["ear", "eye"])
LAST = START + MANY - 1
MICROPHONE = "[...document.querySelectorAll('#app button:not([disabled]) .sign')].filter((one) => one.innerHTML.includes('M5.500 11.500a6.500')).length"  # what no other sign has
ITS_FAULTS = ("no_mic", "over_talk", "over_calls", "did_not_work")


@pytest.fixture(autouse=True)
def books(alone):  # noqa: F811
    alone.speaks("hi", everywhere=False)
    alone.read(a_book())
    made_up(alone)
    alone.typed_only = {("hi", SECOND_BOOK)}


def reads(alone, opens, way, line=INSIDE, code="hi", book=SECOND_BOOK, **more):  # noqa: F811
    """She is in the middle of the book, and has not asked yet."""
    other = {FIRST_BOOK: (SECOND_BOOK, INSIDE), SECOND_BOOK: (FIRST_BOOK, FIRST + 6)}[book]
    alone.be(code, line=line, way=way, book=book, **more).been(*other)
    page = opens(locale=f"{code}-IN", size=LOW)
    tap(page, "go_on")
    page.wait_for_selector("button[data-press=ask]")
    return page


def said_of(code, *keys):
    """Every sentence under these keys."""
    def flat(one):
        return [one] if isinstance(one, str) else [text for more in (one.values() if isinstance(one, dict) else one) for text in flat(more)]

    return [text for key in keys for text in flat(words_in(code)["alone"][key])]


def has_the_field(page, alone, place):  # noqa: F811
    """It stands there, ready to write in, and nothing of a microphone is on the screen, was asked of the phone, or of the server."""
    page.wait_for_selector("textarea.ask")
    until(page, "document.activeElement.nodeName === 'TEXTAREA'")
    wait_for(page, lambda: alone.you["place"] == place)
    said = everything(page)
    assert "माइक" not in said and not [text for text in said_of("hi", *ITS_FAULTS, "speak_instead", "speak_question") if text in said]
    assert not has(page, "speak") and page.locator(".no-mic").count() == 0 and page.locator(".notice").inner_text() == "" and page.evaluate(MICROPHONE) == 0
    assert page.evaluate("phone.asked") == [] and alone.said("ask") == [] == alone.said("pass")


def writes(page, alone):  # noqa: F811
    page.locator("textarea.ask").fill("वह कहाँ रहता था?")
    tap(page, "send")
    page.wait_for_selector(".quoted")


@WAYS
def test_the_press_opens_the_field_and_the_answer_comes_and_one_asks_on_in_it(alone, opens, way):  # noqa: F811
    page = reads(alone, opens, way)
    assert page.evaluate(MICROPHONE) == 0, "the press that asks carries no sign of what it does not open"
    tap(page, "ask")
    place = {"ear": "paused", "eye": "text"}[way]
    has_the_field(page, alone, place)
    writes(page, alone)
    tap(page, "type")
    has_the_field(page, alone, place)
    writes(page, alone)
    assert len(alone.said("typed")) == 2
    tap(page, "go_on")
    wait_for(page, lambda: alone.you["place"] == {"ear": "reading", "eye": "text"}[way])


def test_by_ear_the_book_falls_silent_at_the_press_and_stands_still_behind_the_field(alone, opens):  # noqa: F811
    page = reads(alone, opens, "ear")
    until(page, "!sounds[0].paused")
    tap(page, "ask")
    has_the_field(page, alone, "paused")
    until(page, "sounds.every((one) => one.paused)")
    tap(page, "back")
    page.wait_for_selector(".place-kept")
    tap(page, "ask")
    has_the_field(page, alone, "paused")


@WAYS
def test_at_the_end_of_a_milestone_too(alone, opens, way):  # noqa: F811
    page = reads(alone, opens, way, line=LAST, finished=False)
    page.wait_for_selector({"ear": ".phone.the-end", "eye": ".at-the-last-line"}[way])
    assert page.evaluate(MICROPHONE) == 0
    tap(page, "ask")
    has_the_field(page, alone, {"ear": "ended", "eye": "text"}[way])


@WAYS
def test_where_the_time_for_talking_is_used_up_nobody_is_told_so_there(alone, opens, way):  # noqa: F811
    alone.over = "talk"
    page = reads(alone, opens, way)
    tap(page, "ask")
    has_the_field(page, alone, {"ear": "paused", "eye": "text"}[way])


@WAYS
def test_where_no_question_is_left_today_that_is_said_and_no_field_opens(alone, opens, way):  # noqa: F811
    alone.over = "all"
    page = reads(alone, opens, way)
    tap(page, "ask")
    until(page, "document.querySelector('.notice').innerText !== ''")
    assert page.locator(".notice").inner_text() == " ".join(words_in("hi")["alone"]["over_all"]) and page.locator("textarea").count() == 0


@WAYS
def test_a_press_that_was_quicker_than_the_server_leads_to_the_field_and_says_nothing_of_a_fault(alone, opens, way):  # noqa: F811
    """A page learns it with the first answer after the book was opened. Whoever presses before that asks aloud, and is refused when the page has heard it."""
    alone.typed_only, takes = set(), alone._take

    async def tells_it_first(message):
        if message["t"] == "ask":
            alone.typed_only = {("hi", SECOND_BOOK)}
            await alone._push()
        await takes(message)

    alone._take = tells_it_first
    page = reads(alone, opens, way)
    tap(page, "ask")
    page.wait_for_selector("textarea.ask")
    assert page.locator(".notice").inner_text() == "" and not has(page, "speak") and page.locator("h1").count() == 0
    until(page, "phone.tracks.every((track) => track.readyState === 'ended')")


@WAYS
@pytest.mark.parametrize(("code", "book"), [("en", SECOND_BOOK), ("kn", SECOND_BOOK), ("en", FIRST_BOOK), ("kn", FIRST_BOOK), ("hi", FIRST_BOOK)])
def test_in_every_other_book_and_language_the_press_opens_the_microphone_and_one_may_speak_from_the_field(alone, opens, code, book, way):  # noqa: F811
    page = reads(alone, opens, way, code=code, book=book, line={FIRST_BOOK: FIRST + 6, SECOND_BOOK: INSIDE}[book])
    assert page.evaluate(MICROPHONE) == 1
    tap(page, "ask")
    page.wait_for_selector("button[data-press=done]:not([aria-disabled])")
    assert page.evaluate("phone.asked.map((one) => one.tap)") == [True] and len(alone.said("ask")) == 1
    tap(page, "type")
    page.wait_for_selector("textarea.ask")
    assert page.locator("button[data-press=speak]").inner_text() == words_in(code)["alone"]["speak_instead"]


def test_whoever_turns_to_english_while_there_is_no_line_asks_aloud_as_ever(alone, opens):  # noqa: F811
    """What the server last said was of the Hindi in which she read until then."""
    page = reads(alone, opens, "ear")
    tap(page, "leave")
    page.wait_for_selector("[data-press=language]")
    alone.deaf = True
    tap(page, "language", "en")
    tap(page, "go_on")
    tap(page, "ask")
    page.wait_for_selector("button[data-press=done]:not([aria-disabled])")
    assert len(page.evaluate("phone.asked")) == 1


def test_from_the_shelf_through_both_books_without_a_reload_each_is_asked_in_its_own_way(alone, opens):  # noqa: F811
    alone.be("hi", line=FIRST + 6)
    page = opens(locale="hi-IN", size=LOW)
    to_the_shelf(page)
    tap(page, "open_book", SECOND_BOOK)
    tap(page, "begin", "ear")
    tap(page, "ask")
    has_the_field(page, alone, "paused")
    page.locator("textarea.ask").fill(OF_THIS_BOOK["hi"])
    tap(page, "send")
    page.wait_for_selector(".quoted")
    tap(page, "back")
    tap(page, "read")
    page.wait_for_selector(".page")
    tap(page, "ask")
    has_the_field(page, alone, "text")
    tap(page, "back")
    tap(page, "leave")
    to_the_shelf(page)
    tap(page, "open_book", FIRST_BOOK)
    tap(page, "go_on")
    tap(page, "ask")
    page.wait_for_selector("button[data-press=done]:not([aria-disabled])")
    assert len(alone.said("ask")) == 1 and re.search("[A-Za-z\u0c80-\u0cff]", page.locator("#app").inner_text()) is None
