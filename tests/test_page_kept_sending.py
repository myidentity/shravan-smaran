"""Sending what she kept: with every sheet that phones have, with none, and with a clipboard that refuses. No press does nothing, and what goes out is what stands on the screen."""

import pytest

from tests.page_alone_browser import alone, browser, opens, tap  # noqa: F401
from tests.page_kept_browser import (
    CLOSES, COPIES, KEEPS, NO_CLIPBOARD, NO_SHEET, OLDER, REFUSES, REFUSES_ALL, REFUSES_TO_COPY, SAYS_NO, SENTENCE, STAYS_OPEN, TAKES, finished, handed, presses, says, the_picture, to_the_picture,
    word_of,
)  # fmt: skip

pytestmark = pytest.mark.browser
CODES = pytest.mark.parametrize("code", ["en", "kn"])
FILE = {"name": "shravan-smaran.png", "type": "image/png"}


def text(alone, code="en"):  # noqa: F811
    return f"{SENTENCE[code]}\n{alone.address}"


def handed_the_words_alone(page, alone, code="en"):  # noqa: F811
    given = handed(page)
    return given["keys"] == ["text"] and given["text"] == text(alone, code) and given["tap"]


@CODES
def test_a_sheet_that_takes_a_file_is_given_the_picture_and_one_text_in_the_tap_itself(alone, opens, code):  # noqa: F811
    page = the_picture(alone, opens, code, script=TAKES)
    assert presses(page) == ["leave_kept", "change_kept", "send_kept"] and page.locator(".notice").inner_text() == ""
    tap(page, "send_kept")
    page.wait_for_selector("[data-press=to_the_book]")
    given = handed(page)
    assert given["keys"] == ["files", "text"], "all of it in `text`, nothing in `url` or `title`"
    assert given["text"] == text(alone, code) and given["tap"]
    assert given["same"], "the file is what stood on the screen"
    assert [{"name": one["name"], "type": one["type"]} for one in given["files"]] == [FILE] and given["files"][0]["size"] < 1_000_000
    assert presses(page) == ["leave_kept", "change_kept", "send_kept", "to_the_book"] and says(page) == ""
    tap(page, "to_the_book")
    page.wait_for_selector("[data-press=share_kept]")


def test_she_closes_the_sheet_and_nothing_is_said_and_nothing_changes(alone, opens):  # noqa: F811
    page = the_picture(alone, opens, script=CLOSES)
    before = page.locator("#app").inner_html()
    for _ in range(2):
        tap(page, "send_kept")
        page.wait_for_timeout(200)
    assert page.evaluate("window.handed.length") == 2 and page.locator("#app").inner_html() == before


def test_a_second_tap_while_the_sheet_is_still_open_takes_nothing_away(alone, opens):  # noqa: F811
    page = the_picture(alone, opens, script=STAYS_OPEN)
    before = page.locator("#app").inner_html()
    for _ in range(2):
        tap(page, "send_kept")
    page.wait_for_timeout(200)
    assert page.evaluate("window.handed.length") == 2 and page.locator("#app").inner_html() == before


@CODES
@pytest.mark.parametrize("sheet", [SAYS_NO, OLDER], ids=["says no", "cannot be asked"])
def test_a_sheet_that_takes_no_file_is_given_the_words_and_the_picture_can_be_kept(alone, opens, sheet, code):  # noqa: F811
    page = the_picture(alone, opens, code, script=sheet)
    assert presses(page) == ["leave_kept", "change_kept", "send_kept", "keep_picture"]
    assert word_of(page, "send_kept") == {"en": "Send the words", "kn": "ಮಾತು ಕಳುಹಿಸಿ"}[code]
    tap(page, "send_kept")
    page.wait_for_selector("[data-press=to_the_book]")
    assert handed_the_words_alone(page, alone, code)
    it_is_kept(page)


WHERE_IS_IT = ("Can’t find the picture on your phone? Hold your finger on it here.", "ಫೋನ್‌ನಲ್ಲಿ ಚಿತ್ರ ಸಿಗಲಿಲ್ಲವೇ? ಇಲ್ಲಿ ಚಿತ್ರದ ಮೇಲೆ ಬೆರಳು ಒತ್ತಿ ಹಿಡಿಯಿರಿ.")


def it_is_kept(page):
    """The file is the one on the screen; and what to do where nothing was saved."""
    tap(page, "keep_picture")
    page.wait_for_function("window.saved.length > 0")
    assert page.evaluate("window.saved.at(-1)") == {"name": FILE["name"], "href": page.evaluate("document.querySelector('.picture img').src")}
    assert says(page) in WHERE_IS_IT, "it says what is missing, and where"
    assert "to_the_book" in presses(page)


def test_a_sheet_that_says_yes_and_then_refuses_the_file_is_given_the_words_with_the_next_press(alone, opens):  # noqa: F811
    page = the_picture(alone, opens, script=REFUSES)
    assert word_of(page, "send_kept") == "Send it"
    tap(page, "send_kept")
    page.wait_for_selector("[data-press=keep_picture]")
    assert word_of(page, "send_kept") == "Send the words" and "to_the_book" not in presses(page), "nothing has been sent yet"
    tap(page, "send_kept")
    page.wait_for_selector("[data-press=to_the_book]")
    assert handed_the_words_alone(page, alone)
    it_is_kept(page)


def test_a_sheet_that_refuses_everything_leaves_the_ways_of_a_phone_without_one(alone, opens):  # noqa: F811
    page = the_picture(alone, opens, script=REFUSES_ALL + COPIES)
    tap(page, "send_kept")
    page.wait_for_selector("[data-press=keep_picture]")
    tap(page, "send_kept")
    page.wait_for_selector("[data-press=copy_words]")
    assert presses(page) == ["leave_kept", "change_kept", "keep_picture", "copy_words", "to_the_book"]


@CODES
def test_without_a_sheet_the_picture_is_kept_and_the_words_are_copied(alone, opens, code):  # noqa: F811
    page = the_picture(alone, opens, code, script=NO_SHEET + COPIES)
    assert presses(page) == ["leave_kept", "change_kept", "keep_picture", "copy_words", "to_the_book"]
    assert page.locator(".main").get_attribute("data-press") == "keep_picture"
    it_is_kept(page)
    tap(page, "copy_words")
    page.wait_for_function("window.copied.length > 0")
    page.wait_for_timeout(50)
    assert page.evaluate("window.copied") == [text(alone, code)] and says(page) == {"en": "Copied.", "kn": "ಕಾಪಿ ಆಯಿತು."}[code]
    tap(page, "to_the_book")
    page.wait_for_selector("[data-press=share_kept]")


@pytest.mark.parametrize("clipboard", [REFUSES_TO_COPY, NO_CLIPBOARD], ids=["refuses", "is not there"])
def test_where_nothing_can_be_copied_the_words_stand_there_to_be_held(alone, opens, clipboard):  # noqa: F811
    page = the_picture(alone, opens, script=NO_SHEET + clipboard)
    tap(page, "copy_words")
    page.wait_for_selector(".the-words")
    assert page.locator(".the-words").inner_text().split() == text(alone).split()
    assert page.evaluate("getComputedStyle(document.querySelector('.the-words')).userSelect") in ("all", "text")
    assert presses(page) == ["words_done", "words_done"] and page.locator(".main").inner_text() == "Done"
    page.wait_for_timeout(850)
    page.locator(".main").click()
    page.wait_for_selector(".picture img")
    assert presses(page) == ["leave_kept", "change_kept", "keep_picture", "copy_words", "to_the_book"]


def test_a_phone_that_paints_no_picture_can_send_the_words_all_the_same(alone, opens):  # noqa: F811
    """Its memory is full: nothing stands there for ever as "One moment."."""
    none = "HTMLCanvasElement.prototype.toDataURL = () => 'data:,';"
    page = the_picture(alone, opens, script=TAKES + none, ready=".being-made:not(:has([role=status]))")
    assert word_of(page, "send_kept") == "Send the words" and "keep_picture" not in presses(page)
    tap(page, "send_kept")
    page.wait_for_selector("[data-press=to_the_book]")
    assert handed_the_words_alone(page, alone)


def test_an_address_is_given_back_when_it_is_not_needed_any_more(alone, opens):  # noqa: F811
    spy = """window.given = []; { const make = URL.createObjectURL, back = URL.revokeObjectURL;
      URL.createObjectURL = (blob) => { const url = make(blob); if (blob.type === "image/png") window.given.push(url); return url; };
      URL.revokeObjectURL = (url) => { window.given = window.given.filter((one) => one !== url); back(url); }; }"""
    finished(alone)
    page = opens(script=NO_SHEET + COPIES + KEEPS + spy, clock=True, wait="[data-press=share_kept]")
    for _ in range(2):
        page.clock.run_for(900)
        page.locator("[data-press=share_kept]").click()
        page.wait_for_selector(".picture img")
        page.clock.run_for(900)
        page.locator("[data-press=leave_kept]").click()
    assert page.evaluate("window.given.length") == 2, "a phone that saves one may still be reading it"
    page.clock.run_for(60_000)
    assert page.evaluate("window.given") == []


def test_a_second_time_it_is_all_there_again(alone, opens):  # noqa: F811
    page = the_picture(alone, opens, script=TAKES)
    tap(page, "send_kept")
    page.wait_for_selector("[data-press=to_the_book]")
    tap(page, "leave_kept")
    to_the_picture(page)
    assert presses(page) == ["leave_kept", "change_kept", "send_kept"], "what she did the last time is over"
    assert len(alone.said("night_cards")) == 2 and {one["night"] for one in alone.said("night_cards")} == {1}
