"""What somebody at "/" is told of a club that writes: the small light at Club, and at the night's end the way to the letters."""

import pytest

from tests import page_alone_screens, page_letters_end_screens
from tests.page_alone_browser import alone, browser, everything, opens, tap  # noqa: F401
from tests.page_alone_paper import ON_PAPER
from tests.page_alone_screens import bring
from tests.page_browser import LOW, PHONE, SMALL, until
from tests.page_cards_server import NIGHT
from tests.page_hindi import LANGUAGES
from tests.page_letters_end_screens import of_a_club
from tests.page_server import FIRST

pytestmark = pytest.mark.browser
IS_LIT = "document.querySelector('.tabs [data-press=club] .due') !== null"
LABEL = "Club, somebody has written"


def test_the_light_comes_and_goes_on_an_open_page_and_is_no_number(alone, opens):  # noqa: F811
    alone.be(line=FIRST + 5)
    page = opens()
    page.wait_for_selector(".tabs")
    assert not page.evaluate(IS_LIT) and LABEL not in everything(page)
    alone.say({"t": "club_light", "on": True})
    until(page, IS_LIT)
    club = page.locator(".tabs [data-press=club]")
    assert club.get_attribute("aria-label") == LABEL and club.inner_text() == "new\nClub", "a word, and no number"
    alone.say({"t": "club_light", "on": False})
    until(page, f"!({IS_LIT})")
    assert club.get_attribute("aria-label") is None and club.inner_text() == "Club"


def test_it_stands_there_from_the_first_word_and_under_the_cards_too(alone, opens):  # noqa: F811
    alone.be(line=FIRST + 5).hold(*NIGHT)
    alone.club_light = True
    page = opens()
    until(page, IS_LIT)
    tap(page, "cards")
    page.wait_for_selector(".tabs [data-press=cards][aria-current]")
    assert page.evaluate(IS_LIT)


def test_nobody_without_a_club_has_it(alone, opens):  # noqa: F811
    page = opens()
    page.wait_for_selector(".tabs")
    assert not page.evaluate(IS_LIT)


def by_ear(alone, opens, light=False, script=None):  # noqa: F811
    """She hears the last line, and has its cards from before."""
    alone.read(page_alone_screens.a_book(), None)  # nothing after Milestone One is here
    alone.be(line=alone.last, finished=False).hold(*NIGHT, due=3)
    alone.club_light = light
    page = opens(script=script)
    tap(page, "go_on")
    page.wait_for_selector(".phone.the-end")
    page.wait_for_selector(".wall [data-press=shelf]")  # the server has said that no later one is here
    return page


def on_the_wall(page):
    return page.locator(".wall button").evaluate_all("all => all.map((one) => one.dataset.press)")


@pytest.mark.parametrize(("light", "wrote", "word"), [
    (True, False, "See what they wrote"), (False, True, "See what they wrote"), (True, True, "See what they wrote"), (False, False, "Write to them"),
])  # fmt: skip
def test_the_nights_end_leads_to_the_letters_beside_what_she_kept(alone, opens, light, wrote, word):  # noqa: F811
    page = by_ear(alone, opens, light, of_a_club(wrote=wrote))
    assert page.locator(".main").inner_text() == word and on_the_wall(page) == ["read", "restart", "share_kept", "ask", "shelf", "to_letters"]
    gone_to = []
    page.on("framenavigated", lambda frame: gone_to.append(frame.url.removeprefix(alone.address)))
    with page.expect_navigation():
        tap(page, "to_letters")
    assert gone_to[0] == "/c/abc#letters"


TWOS_LAST = 301  # of the stand-in's nights


def at_the_end_of_two(alone, opens, way, light=False, script=None):  # noqa: F811
    alone.be(line=TWOS_LAST, finished=False, way=way).hold(*NIGHT, due=3)
    alone.club_light = light
    page = opens(script=script)
    tap(page, "go_on")
    page.wait_for_selector(".phone.the-end" if way == "ear" else ".wall [data-press=to_letters]")
    return page


@pytest.mark.parametrize("way", ["ear", "eye"])
@pytest.mark.parametrize(("light", "wrote", "later", "word"), [
    (False, True, [], "Write to them"), (False, False, [2], "See what they wrote"), (False, True, [2], "See what they wrote"), (True, False, [], "See what they wrote"), (False, False, None, "Write to them"),
])  # fmt: skip
def test_the_end_of_night_two_leads_to_the_letters_after_night_two(alone, opens, way, light, wrote, later, word):  # noqa: F811
    """What her phone keeps of those after Night One says nothing of these. The last of them: it has kept nothing of later nights yet."""
    page = at_the_end_of_two(alone, opens, way, light, of_a_club(wrote=wrote, later=later))
    assert page.locator("[data-press=to_letters]").inner_text() == word
    gone_to = []
    page.on("framenavigated", lambda frame: gone_to.append(frame.url.removeprefix(alone.address)))
    with page.expect_navigation():
        tap(page, "to_letters")
    assert gone_to[0] == "/c/abc#letters-2"


def test_at_the_end_of_night_one_letters_after_night_two_are_no_reason_to_say_that_somebody_has_written(alone, opens):  # noqa: F811
    page = by_ear(alone, opens, script=of_a_club(wrote=False, later=[2]))
    assert page.locator(".main").inner_text() == "Write to them"


@pytest.mark.parametrize("script", [None, of_a_club("together", True), of_a_club("apart"), "localStorage.setItem('club:abc', JSON.stringify({ way: 'letters', wrote: true }))"])
def test_who_is_in_no_club_that_writes_finds_the_end_as_it_was(alone, opens, script):  # noqa: F811
    """The last of them: the phone was in it, and its name there was freed."""
    page = by_ear(alone, opens, script=script)
    assert page.locator(".main").inner_text() == "The whole shelf" and page.locator("[data-press=to_letters]").count() == 0


@pytest.mark.parametrize("size", [PHONE, LOW])
def test_right_after_the_last_line_that_was_read_to_her(alone, opens, size):  # noqa: F811
    """Also where the night has no card."""
    page = bring("the_end", alone, "en", lambda **more: opens(script=of_a_club(), size=size, **more))
    page.wait_for_selector(".wall [data-press=shelf]")  # the server has said that no later one is here
    assert page.locator("[data-press=to_letters]").evaluate("one => one.getBoundingClientRect().bottom < innerHeight") and alone.you["finished"]
    assert on_the_wall(page) == ["read", "restart", "ask", "shelf", "to_letters"]
    assert page.locator(".main").inner_text() == "Write to them"


@pytest.mark.parametrize("cards", [True, False])
def test_by_eye_the_last_line_before_her_leads_there_too(alone, opens, cards):  # noqa: F811
    alone.read(page_alone_screens.a_book(), None)
    alone.be(line=alone.last, way="eye", finished=False)
    if cards:
        alone.hold(*NIGHT, new=True)
    page = opens(script=of_a_club(wrote=True))
    tap(page, "go_on")
    page.wait_for_selector(".wall [data-press=to_letters]")
    page.wait_for_selector(".wall [data-press=shelf]")  # the server has said that no later one is here
    assert page.locator(".wall h1").inner_text() == "You reached Milestone One." and page.locator("h2").count() == 0
    assert on_the_wall(page) == (["share_kept", "ask", "cards"] if cards else ["ask"]) + ["shelf", "to_letters"]


@pytest.mark.parametrize("code", LANGUAGES)
@pytest.mark.parametrize("name", ["the_end_by_ear", "the_end_they_have_written", "the_end_nobody_has", "the_end_by_eye", "the_end_come_to_by_eye", "jumped_to_the_end"])
def test_the_end_on_the_books_sheet_fits_with_one_press_more(alone, opens, name, code):  # noqa: F811
    page = page_letters_end_screens.bring(name, alone, code, opens)
    for wide, high in (PHONE, LOW, SMALL):
        page.set_viewport_size({"width": wide, "height": high})
        page.wait_for_timeout(150)
        assert page.evaluate(ON_PAPER) == [], (wide, high)
