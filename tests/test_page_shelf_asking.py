"""Asking the shelf in writing: what is sent and how often, what stands there while it looks, what may come of it, and the way out of each."""

import pytest

from tests.back_key import COUNTS, back_key, is_left_by_the_next
from tests.page_alone_browser import alone, browser, has, opens, tap  # noqa: F401
from tests.page_browser import settle, wait_for
from tests.page_shelf_screens import AT_LENGTH, books, says, to_the_shelf
from tests.page_shelf_server import GHOST, THIRD_BOOK, found

pytestmark = pytest.mark.browser
WHOLE = ".books:not(:has(.told-you))"
EXAMPLES = ["A love story with a ghost in it", "A story about a mother, to hear with mine", "An old folk tale about a healer"]
TOO_LONG = "That took too long. Ask again."


def asked(server):
    return [message["text"] for message in server.said("ask_shelf")]


def told(page):
    return page.locator(".told-you").inner_text()


def shown(page):
    return page.evaluate("[...document.querySelectorAll('.three-found .its-book')].map((one) => one.dataset.value)")


@pytest.fixture
def shelf(alone, opens):  # noqa: F811
    """The shelf is open on her phone, and all three books can be read: so there are three examples."""
    alone.here_too = {THIRD_BOOK: 2}
    page = opens(script=COUNTS)
    to_the_shelf(page)
    page.wait_for_timeout(850)
    return page


@pytest.fixture
def ticking(alone, opens):  # noqa: F811
    """The same, and the phone's clock stands still but where a test turns it."""
    page = opens(clock=True)
    page.clock.run_for(900)
    page.locator("[data-press=shelf]").click()
    page.wait_for_selector(".books li")
    page.clock.run_for(900)
    return page


def ask(page, text="a ghost"):
    """At once: for a phone whose clock the test turns."""
    page.locator(".mood textarea").fill(text)
    page.locator(".sends").click()


# What is asked


def test_the_field_the_three_examples_and_nothing_that_can_be_sent_while_it_is_empty(alone, shelf):  # noqa: F811
    assert shelf.locator("h1").inner_text() == "What are you in the mood for?"
    assert shelf.locator(".examples button").all_inner_texts() == EXAMPLES
    field, send = shelf.locator(".mood textarea"), shelf.locator(".sends")
    assert field.get_attribute("maxlength") == "300" and field.get_attribute("aria-label") == "What are you in the mood for?" and send.get_attribute("aria-label") == "Ask the shelf"
    for empty in ("", "   "):
        field.fill(empty)
        assert send.get_attribute("aria-disabled") == "true"
        field.press("Enter")
    field.fill("a")
    assert send.get_attribute("aria-disabled") is None and asked(alone) == []
    assert not shelf.evaluate("document.activeElement.matches('[data-press]')")


def test_what_she_types_is_sent_once_in_her_language_with_a_number_of_its_own(alone, shelf):  # noqa: F811
    says(shelf, "  a ghost ")
    shelf.wait_for_selector(".three-found")
    (first,) = alone.said("ask_shelf")
    assert (first["text"], first["code"]) == ("a ghost", "en") and isinstance(first["q"], int)
    says(shelf, "a deer")
    wait_for(shelf, lambda: len(asked(alone)) == 2)
    assert alone.said("ask_shelf")[1]["q"] != first["q"]


@pytest.mark.parametrize("number", [1, 2, 3])
def test_an_example_is_asked_by_one_press_and_stands_in_the_field(alone, shelf, number):  # noqa: F811
    shelf.locator(f'[data-press="example"][data-value="{number}"]').click()
    shelf.wait_for_selector(".three-found")
    assert asked(alone) == [EXAMPLES[number - 1]] and shelf.locator("textarea").input_value() == EXAMPLES[number - 1]


TWICE = {
    "send": "document.querySelector('.sends').click()",
    "example": "document.querySelector('[data-press=example]')?.click()",
    "enter": "document.querySelector('textarea').dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true, cancelable: true }))",
}


@pytest.mark.parametrize("way", TWICE)
def test_a_press_that_comes_twice_asks_once(alone, shelf, way):  # noqa: F811
    alone.brings = None
    if way != "example":
        shelf.locator("textarea").fill("a ghost")
    shelf.evaluate(f"() => {{ for (let k = 0; k < 2; k++) {TWICE[way]}; }}")
    shelf.wait_for_timeout(400)
    shelf.evaluate(f"() => {{ {TWICE[way]}; }}")
    shelf.wait_for_timeout(300)
    assert len(asked(alone)) == 1


def test_the_field_grows_to_three_rows_and_then_its_words_are_moved(alone, opens):  # noqa: F811
    page = opens()
    settle(page)
    to_the_shelf(page)
    high = "() => { const one = document.querySelector('textarea'); return Math.round(one.clientHeight / parseFloat(getComputedStyle(one).lineHeight)); }"
    area = page.locator("textarea")
    rows = []
    for words in ("a ghost", "a ghost story with a palace in it", "a ghost story with a palace in it, and a storm, and rain on the roof all night", AT_LENGTH["en"]):
        area.fill(words)
        rows.append(page.evaluate(high))
    assert rows == [1, 2, 3, 3] and area.input_value() == AT_LENGTH["en"] and len(AT_LENGTH["en"]) == 300


def test_it_grows_as_well_in_a_browser_that_cannot_do_it_by_itself(alone, opens):  # noqa: F811
    older = """CSS.supports = () => false;
      document.addEventListener("DOMContentLoaded", () => document.head.append(Object.assign(document.createElement("style"), { textContent: ".mood textarea { field-sizing: fixed !important; }" })));"""
    page = opens(script=older)
    settle(page)
    to_the_shelf(page)
    rows = []
    for words in ("a ghost", "a ghost story with a palace in it", "a ghost story with a palace in it, and a storm, and rain on the roof all night", AT_LENGTH["en"], "a"):
        page.locator("textarea").fill(words)
        rows.append(page.evaluate("Number(document.querySelector('textarea').rows)"))
    assert rows == [1, 2, 3, 3, 1]


# While it looks


def test_while_it_looks_her_words_stay_and_the_press_takes_no_second_one(alone, shelf):  # noqa: F811
    alone.brings = None
    says(shelf, "a ghost")
    shelf.wait_for_selector(".looks")
    assert told(shelf) == "Looking along the shelf" and shelf.locator("textarea").input_value() == "a ghost"
    assert shelf.locator("textarea").get_attribute("readonly") is not None and shelf.locator(".sends").get_attribute("aria-disabled") == "true"
    assert not shelf.evaluate("document.activeElement.matches('textarea')"), "the phone's keyboard goes"
    assert has(shelf, "whole_shelf") and shelf.locator("button.round").count() == 1 and not has(shelf, "example")


def test_where_the_press_goes_the_sentence_is_what_a_screen_reader_stands_at(alone, shelf):  # noqa: F811
    alone.brings = None
    shelf.locator("[data-press=example]").first.click()
    shelf.wait_for_selector(".looks")
    assert shelf.evaluate("document.activeElement.innerText.trim()") == "Looking along the shelf"


@pytest.mark.parametrize("way", ["arrow", "stop", "key"])
def test_the_arrow_the_stop_and_the_phones_key_end_it_and_what_comes_later_is_not_shown(alone, shelf, way):  # noqa: F811
    alone.brings = None
    says(shelf, "a ghost")
    shelf.wait_for_selector(".looks")
    q = alone.said("ask_shelf")[0]["q"]
    if way == "key":
        back_key(shelf)
    else:
        shelf.wait_for_timeout(850)
        shelf.locator({"arrow": "button.round", "stop": ".choice button"}[way]).click()
    shelf.wait_for_selector(".examples")
    assert shelf.locator("textarea").input_value() == "a ghost", "she may change them and ask again"
    alone.say(found(q, books=[GHOST]))
    shelf.wait_for_timeout(300)
    assert shown(shelf) == [] and shelf.locator(".books").count() == 1
    assert is_left_by_the_next(shelf)


def test_who_looks_at_a_book_meanwhile_finds_the_answer_when_she_comes_back(alone, shelf):  # noqa: F811
    alone.brings = None
    says(shelf, "a ghost")
    shelf.wait_for_selector(".looks")
    shelf.locator('[data-value="gitanjali"]').click()
    shelf.wait_for_selector(".one-book")
    alone.say(found(alone.said("ask_shelf")[0]["q"], books=[GHOST]))
    shelf.wait_for_timeout(850)
    assert shelf.locator(".one-book").count() == 1, "nothing is torn from under her eyes"
    shelf.locator("button.round").click()
    assert shown(shelf) == ["hungry_stones"]


# What comes of it


@pytest.mark.parametrize("here", [["shyamchi_aai"], ["shyamchi_aai", "hungry_stones"]], ids=["one can be read", "two can be read"])
@pytest.mark.parametrize("names", [["hungry_stones"], ["panchatantra", "gitanjali"], ["shyamchi_aai", "hungry_stones", "gitanjali"]], ids=["one", "two", "three"])
def test_the_books_that_were_found_stand_there_in_their_order_each_with_what_speaks_for_it(alone, opens, names, here):  # noqa: F811
    if len(here) == 1:
        alone.read_second(None, None)
    shelf = opens()
    to_the_shelf(shelf)
    alone.brings = {"how": "found", "books": [{"id": name, "why": f"Because of {name}."} for name in names]}
    says(shelf, "a ghost")
    shelf.wait_for_selector(".three-found")
    assert shown(shelf) == names and shelf.locator(".reason").all_inner_texts() == [f"Because of {name}." for name in names]
    presses = shelf.evaluate("[...document.querySelectorAll('.three-found .its-book')].map((one) => one.dataset.press)")
    assert presses == ["open_book" if name in here else "one_book" for name in names]
    begins = shelf.locator("[data-press=read_book]").evaluate_all("all => all.map((one) => one.dataset.value)")
    assert begins == ([name for name in names if name in here] if len(here) > 1 else []), "straight into one of two: where one alone can be read, it stands behind Book"
    assert shelf.locator(".books").count() == 0 and shelf.locator("textarea").input_value() == "a ghost"
    assert shelf.locator(".its-book").first.get_attribute("aria-label").count(f"Because of {names[0]}. Written in ") == 1
    assert shelf.locator(".choice button").inner_text() == "The whole shelf"
    tap(shelf, "whole_shelf")
    assert shelf.locator(".books li").count() == 21 and shelf.locator("textarea").input_value() == "" and has(shelf, "example")


@pytest.mark.parametrize("size", [(390, 844), (390, 664)], ids=["844", "664"])
@pytest.mark.parametrize("code", ["en", "kn"])
def test_three_of_them_are_seen_whole_at_once(alone, opens, code, size):  # noqa: F811
    """One of them can be read. With two: `test_page_second_shelf.py`."""
    alone.read_second(None, None)
    alone.brings = books(code, "shyamchi_aai", "hungry_stones", "gitanjali")
    page = opens(size=size, locale=f"{code}-IN")
    settle(page)
    to_the_shelf(page)
    says(page, "a ghost")
    page.wait_for_selector(".three-found")
    assert page.evaluate("() => { const rolls = document.querySelector('.rolls'); return rolls.scrollHeight - rolls.clientHeight; }") == 0
    lamp, edge = page.locator(".lamp-on").bounding_box(), page.locator(".bough .edge").bounding_box()
    assert lamp["y"] > edge["y"] + edge["height"] - 8, "its lamp hangs under the leaves"


def test_a_book_that_is_not_on_the_shelf_is_not_drawn(alone, shelf):  # noqa: F811
    alone.brings = {"how": "found", "books": [{"id": "war_and_peace", "why": "Long."}, GHOST, {"id": "toString", "why": "No."}]}
    says(shelf, "a ghost")
    shelf.wait_for_selector(".three-found, .told-you:not(.looks)")
    assert shown(shelf) == ["hungry_stones"] and shelf.locator(".three-found li").count() == 1 and "Long." not in shelf.locator("#app").inner_text()


def test_where_none_of_them_is_on_the_shelf_nothing_suits(alone, shelf):  # noqa: F811
    alone.brings = {"how": "found", "books": [{"id": "war_and_peace", "why": "Long."}]}
    says(shelf, "a ghost")
    shelf.wait_for_selector("[data-press=ask_anew]")


def test_what_speaks_for_a_book_can_never_become_markup(alone, shelf):  # noqa: F811
    alone.brings = {"how": "found", "books": [{"id": "hungry_stones", "why": "<img src=x onerror=alert(1)>"}]}
    says(shelf, "a ghost")
    shelf.wait_for_selector(".three-found")
    assert shelf.locator(".reason").inner_text() == "<img src=x onerror=alert(1)>" and shelf.locator(".three-found img").count() == 0


def test_an_answer_to_an_older_request_is_not_shown(alone, shelf):  # noqa: F811
    alone.brings = None
    says(shelf, "a ghost")
    shelf.wait_for_selector(".looks")
    tap(shelf, "whole_shelf")
    says(shelf, "a deer")
    shelf.wait_for_selector(".looks")
    older, newer = [message["q"] for message in alone.said("ask_shelf")]
    alone.say(found(older, books=[GHOST]))
    shelf.wait_for_timeout(300)
    assert shown(shelf) == [] and shelf.locator(".looks").count() == 1
    alone.say(found(newer, books=[{"id": "shakuntala", "why": "A deer."}]))
    shelf.wait_for_selector(".three-found")
    alone.say(found(older, books=[GHOST]))
    alone.say(found(newer, books=[GHOST]))
    shelf.wait_for_timeout(300)
    assert shown(shelf) == ["shakuntala"]


def test_where_nothing_suits_it_says_so_over_the_whole_shelf(alone, shelf):  # noqa: F811
    alone.brings = {"how": "none"}
    says(shelf, "a manual for my motorbike")
    shelf.wait_for_selector("[data-press=ask_anew]")
    assert told(shelf).split("\n") == ["Nothing here is quite that.", "This is the whole shelf."] and shelf.locator(".books li").count() == 21
    tap(shelf, "ask_anew")
    assert shelf.locator("textarea").input_value() == "" and shelf.evaluate("document.activeElement.matches('textarea')") and has(shelf, "example")


def test_an_answer_that_finds_her_far_down_is_seen(alone, shelf):  # noqa: F811
    alone.brings = None
    for how in ({"how": "none"}, {"how": "found", "books": [GHOST]}):
        says(shelf, "a ghost")
        shelf.wait_for_selector(".looks")
        shelf.evaluate("document.querySelector('.rolls').scrollTop = 700")
        shelf.wait_for_timeout(100)
        alone.say(found(alone.said("ask_shelf")[-1]["q"], **how))
        shelf.wait_for_selector(".looks", state="detached")
        assert shelf.evaluate("document.querySelector('.rolls').scrollTop") == 0
        tap(shelf, "ask_anew" if how["how"] == "none" else "whole_shelf")


def test_after_ten_seconds_it_no_longer_looks(alone, ticking):  # noqa: F811
    alone.brings = None
    ask(ticking)
    wait_for(ticking, lambda: len(asked(alone)) == 1)
    ticking.wait_for_timeout(100)
    ticking.clock.run_for(9700)
    assert told(ticking) == "Looking along the shelf"
    ticking.clock.run_for(600)
    assert told(ticking) == TOO_LONG and ticking.locator("textarea").input_value() == "a ghost"
    ticking.clock.run_for(30_000)
    assert len(asked(alone)) == 1, "nothing is asked again by itself"
    ticking.locator(".choice [data-press=ask_shelf]").click()
    wait_for(ticking, lambda: asked(alone) == ["a ghost", "a ghost"])
    assert told(ticking) == "Looking along the shelf"


@pytest.mark.parametrize("how", ["failed", "busy", "refused"])
def test_an_answer_that_did_not_come_says_that_it_took_too_long(alone, shelf, how):  # noqa: F811
    asks = alone._asked
    alone.brings = {"how": "failed"}
    if how != "failed":
        alone._asked = lambda message: ("busy" if how == "busy" else "", {})
    says(shelf, "a ghost")
    shelf.wait_for_selector(".told-you:not(.looks)")
    assert told(shelf) == TOO_LONG and len(asked(alone)) == 1
    alone._asked, alone.brings = asks, {"how": "found", "books": [GHOST]}
    tap(shelf, "ask_shelf")
    shelf.wait_for_selector(".three-found")
    assert asked(alone) == ["a ghost", "a ghost"]


def test_a_line_that_goes_ends_the_looking(alone, shelf):  # noqa: F811
    alone.brings = None
    says(shelf, "a ghost")
    shelf.wait_for_selector(".looks")
    shelf.wait_for_timeout(200)
    alone.drop()
    shelf.wait_for_selector(".told-you:not(.looks)", timeout=1500)
    assert told(shelf) == TOO_LONG
    shelf.wait_for_timeout(1500)
    assert len(asked(alone)) == 1


def test_a_line_that_says_nothing_to_it_ends_the_looking(alone, shelf):  # noqa: F811
    alone.deaf = True
    says(shelf, "a ghost")
    shelf.wait_for_selector(".told-you:not(.looks)", timeout=4500)
    assert told(shelf) == TOO_LONG


@pytest.mark.parametrize("way", ["sorry", "over"])
def test_when_all_the_asking_of_the_day_is_used_up_it_says_so_and_asks_no_more(alone, shelf, way):  # noqa: F811
    if way == "sorry":
        alone.why = {"ask_shelf": "all"}
    else:
        alone.brings = {"how": "over"}
    says(shelf, "a ghost")
    shelf.wait_for_selector(".told-you:not(.looks)")
    assert told(shelf).split("\n") == ["That is all the asking for today.", "The shelf is here."]
    assert shelf.locator("textarea, .sends, .mic, .examples").count() == 0 and shelf.locator(".books li").count() == 21
    shelf.wait_for_timeout(3500)
    assert len(asked(alone)) == 1
    tap(shelf, "whole_shelf")
    cannot_be_asked_is_what_stands_there(shelf)
    tap(shelf, "cards")
    to_the_shelf(shelf)
    cannot_be_asked_is_what_stands_there(shelf)
    assert is_left_by_the_next(shelf)


def cannot_be_asked_is_what_stands_there(page):
    """The shelf with a name over it, and no word about asking."""
    assert page.locator(".told-you, textarea, .sends, .mic, .examples, button.round").count() == 0
    assert page.locator(".crown").inner_text() == "The whole shelf" and page.locator(".books li").count() == 21


def test_a_shelf_that_cannot_be_asked_has_no_field_and_no_word_about_it(alone, opens):  # noqa: F811
    alone.shelf_asks = False
    page = opens()
    to_the_shelf(page)
    cannot_be_asked_is_what_stands_there(page)


@pytest.mark.parametrize("brings", [books("en", "gitanjali"), {"how": "none"}, {"how": "failed"}, {"how": "over"}], ids=lambda one: one["how"])
def test_every_answer_has_the_arrow_and_one_press_in_words_and_the_phones_key_leads_to_the_shelf(alone, shelf, brings):  # noqa: F811
    alone.brings = brings
    says(shelf, "a ghost")
    shelf.wait_for_selector(".looks", state="detached")
    assert shelf.locator("button.round[data-press=whole_shelf]").count() == 1 and shelf.locator(".choice button").count() == 1
    back_key(shelf)
    shelf.wait_for_selector(".books")
    assert shelf.locator(".told-you, .three-found, button.round").count() == 0
    assert shelf.evaluate("untouched") == [] and is_left_by_the_next(shelf)


def test_a_page_that_a_newer_one_has_replaced_is_hers_again_when_she_asks(alone, opens):  # noqa: F811
    alone.be()
    page = opens()
    alone.say({"t": "replaced"})
    page.wait_for_timeout(200)
    to_the_shelf(page)
    says(page, "a ghost")
    page.wait_for_selector(".three-found")
