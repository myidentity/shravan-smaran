"""The book goes on after a milestone: at its end the main press leads into the next one that is here, at once and in the way she was reading, and on her first screen the same press stands over everything
that is asked of her there. In every language that the app offers, for every book by the same rule; and where no later one is here, nothing of it."""

import pytest

from tests.milestones import says_no_night
from tests.page_alone_book import LAST, TWO, the_book
from tests.page_alone_browser import alone, browser, everything, has, opens, seen, tap  # noqa: F401
from tests.page_browser import wait_for
from tests.page_cards_server import NIGHT, NIGHT_TWO
from tests.page_goes_on_screens import stands, the_end
from tests.page_hindi import foreign
from tests.page_letters_end_screens import of_a_club
from tests.page_second_book import CALLED_LATER, FIRST_BOOK, SECOND_BOOK
from tests.page_server import FIRST
from tests.phone import words_in

pytestmark = pytest.mark.browser
CODES = pytest.mark.parametrize("code", ["en", "kn", "hi"])
WAYS = pytest.mark.parametrize("way", ["ear", "eye"])
BOOKS = pytest.mark.parametrize("book", [FIRST_BOOK, SECOND_BOOK])
SIZES = pytest.mark.parametrize("size", [(390, 844), (390, 664), (360, 640), (320, 568)], ids=lambda size: f"{size[0]}x{size[1]}")
PRESSES = "all => all.map((one) => one.dataset.press)"
LATER = {"due": 3}
FEW = 8  # lines of the second book's milestones here
GO_ON = {"en": "Go on to Milestone Two", "kn": "ಮೈಲಿಗಲ್ಲು 2ಕ್ಕೆ ಮುಂದುವರಿಯಿರಿ", "hi": "पड़ाव दो की ओर चलिए"}
NEXT = {"en": "Next: Two, {part}. {minutes}.", "kn": "ಮುಂದೆ: ಮೈಲಿಗಲ್ಲು 2, {part}. {minutes}.", "hi": "आगे: पड़ाव दो, {part}। {minutes}।"}
MINUTES = {"en": "{n} minutes", "kn": "{n} ನಿಮಿಷ", "hi": "{n} मिनट"}
LEFT = {"en": "{n} minutes left", "kn": "ಇನ್ನು {n} ನಿಮಿಷ", "hi": "{n} मिनट बाक़ी"}
WATCHES = """() => { window.homes = 0; new MutationObserver(() => { homes += Boolean(document.querySelector(".phone.home, .in-mid-night, .awaited")); })
  .observe(document.getElementById("app"), { childList: true, subtree: true, attributes: true }); }"""
STANDS = """(one) => { const { top, bottom, left, right } = one.getBoundingClientRect(), at = document.elementFromPoint((left + right) / 2, (top + bottom) / 2);
  return top >= 0 && left >= 0 && right <= innerWidth && bottom <= (document.querySelector(".tabs")?.getBoundingClientRect().top ?? innerHeight) && one.contains(at) && one.scrollWidth <= one.clientWidth; }"""
ROWS = """(one) => { const words = document.createRange(); words.selectNodeContents(one.querySelector(".word-on")); return new Set([...words.getClientRects()].map((row) => Math.round(row.top))).size; }"""


def said(page):
    return " ".join(everything(page).replace("\u00a0", " ").split())


def main(page):
    """What the main press says and does, and the milestone that it names."""
    return page.locator(".wall .main").evaluate_all("all => all.map((one) => [one.innerText.trim(), one.dataset.press, one.dataset.value ?? null])")


def wall(page):
    return page.locator(".wall button").evaluate_all(PRESSES)


def at_the_end_of_one(alone, opens, code="en", way="ear", cards=LATER, size=(390, 844), script=None, **her):  # noqa: F811
    """The book itself: she stands at the last line of Milestone One, and goes on to its end."""
    alone.speaks(code)
    the_book(alone)
    alone.be(code, **{"line": LAST, "way": way, "finished": False, **her})
    if cards is not None:
        alone.hold(*NIGHT, **cards)
    page = opens(locale=f"{code}-IN", size=size, script=script)
    the_end(page, way)
    page.wait_for_selector(".wall h1, .the-end")
    return page


def presses(page):
    page.wait_for_timeout(850)
    page.locator(".wall .main").click()


def is_read_or_heard(page, server, way, line):
    """The next milestone, from this line: her place is there, and it is before her eyes, or its sound runs."""
    wait_for(page, lambda: server.you["line"] >= line and server.you["place"] == ("reading" if way == "ear" else "text"))
    if way == "ear":
        page.wait_for_selector(f".sheet:not(.paged) .now[data-key='{line}'], .sheet:not(.paged) .now[data-key='{line + 1}']")
    else:
        wait_for(page, lambda: seen(page) and seen(page)[0] == line)


# At the end


@CODES
@WAYS
def test_at_the_end_of_one_the_main_press_goes_on_to_two_and_the_line_above_says_what_comes(alone, opens, code, way):  # noqa: F811
    page = at_the_end_of_one(alone, opens, code, way)
    assert main(page) == [[GO_ON[code], "go_on", "2"]]
    comes = NEXT[code].format(part=TWO.called[code], minutes=MINUTES[code].format(n=alone.book.numbered(2).minutes(code)))
    assert comes in said(page) and words_in(code)["alone"]["the_end"][1] not in said(page) and has(page, "restart")
    assert foreign(everything(page), code) == [], "one language on a screen"
    says_no_night(everything(page).split("\n"))


@CODES
@WAYS
def test_pressed_two_opens_at_once_in_the_way_she_was_reading(alone, opens, code, way):  # noqa: F811
    page = at_the_end_of_one(alone, opens, code, way)
    page.evaluate(WATCHES)
    presses(page)
    is_read_or_heard(page, alone, way, TWO.first)
    assert page.evaluate("homes") == 0 and alone.said("leave") == [] and alone.said("restart") == []
    assert [(one["night"], one["way"]) for one in alone.said("go_on")[1:]] == [(2, way)]


@CODES
@WAYS
@pytest.mark.parametrize("cards", [LATER, {}], ids=["no_card_today", "cards_today"])
def test_so_does_the_end_of_another_book(alone, opens, code, way, cards):  # noqa: F811
    alone.speaks(code)
    _, two = stands(alone, SECOND_BOOK, code, way, two=True, at=0, finished=False, cards=cards, lines=FEW)
    page = opens(locale=f"{code}-IN")
    the_end(page, way)
    page.wait_for_selector(".wall [data-press=go_on]")
    assert main(page) == [[GO_ON[code], "go_on", "2"]] and "shelf" not in wall(page) and "leave" not in wall(page)
    assert NEXT[code].split("{")[0] + CALLED_LATER[code] in said(page) and foreign(everything(page), code) == []
    page.evaluate(WATCHES)
    presses(page)
    is_read_or_heard(page, alone, way, two.first)
    assert page.evaluate("homes") == 0 and alone.you["book"] == SECOND_BOOK


def test_by_eye_her_cards_are_a_plain_press_over_it(alone, opens):  # noqa: F811
    page = at_the_end_of_one(alone, opens, way="eye", cards={})
    assert wall(page) == ["share_kept", "ask", "cards", "go_on"] and page.locator(".wall .plain[data-press=cards]").inner_text() == "See the cards"
    tops = page.locator(".wall button").evaluate_all("all => all.map((one) => Math.round(one.getBoundingClientRect().top))")
    assert tops[0] == tops[1] < tops[2] < tops[3]


@WAYS
@pytest.mark.parametrize("cards", [LATER, {}, None], ids=["later", "today", "none"])
def test_where_her_club_writes_its_letters_stay_the_main_press_and_the_way_on_stands_beside_them(alone, opens, way, cards):  # noqa: F811
    page = at_the_end_of_one(alone, opens, way=way, cards=cards, script=of_a_club())
    assert [press for _, press, _ in main(page)] == ["to_letters"] and page.locator(".wall .plain[data-press=go_on][data-value='2']").inner_text() == GO_ON["en"]
    assert page.locator(".wall .plain[data-press=cards]").count() == (way == "eye" and cards == {})
    tap(page, "go_on", 2)
    is_read_or_heard(page, alone, way, TWO.first)


@CODES
@WAYS
def test_half_read_already_it_opens_where_she_stopped_and_the_minutes_are_those_that_are_left(alone, opens, code, way):  # noqa: F811
    stopped = TWO.first + 60
    page = at_the_end_of_one(alone, opens, code, way, furthest=stopped)
    left = alone.book.numbered(2).minutes(code, stopped)
    assert left < alone.book.numbered(2).minutes(code) and main(page) == [[GO_ON[code], "go_on", "2"]]
    assert NEXT[code].format(part=TWO.called[code], minutes=LEFT[code].format(n=left)) in said(page)
    presses(page)
    is_read_or_heard(page, alone, way, stopped)


@WAYS
def test_read_to_its_end_already_it_opens_at_its_beginning(alone, opens, way):  # noqa: F811
    """As its moon on the first screen does it."""
    page = at_the_end_of_one(alone, opens, way=way, furthest=TWO.last)
    assert main(page) == [[GO_ON["en"], "restart", "2"]] and "Next: Two, The lighthouse. " in said(page)
    presses(page)
    is_read_or_heard(page, alone, way, TWO.first)
    assert [one["night"] for one in alone.said("restart")] == [2]


# Where nothing leads on


@WAYS
@BOOKS
def test_at_the_end_of_the_newest_one_no_press_goes_on(alone, opens, way, book):  # noqa: F811
    stands(alone, book, way=way, two=True, finished=False, lines=FEW)
    page = opens()
    the_end(page, way)
    page.wait_for_selector(".wall [data-press=shelf]")
    assert not has(page, "go_on") and main(page) == [["The whole shelf", "shelf", None]] and "The book goes on. Its next milestone is not here yet." in said(page)
    assert "Go on to" not in said(page) and "Next:" not in said(page)


def test_who_has_jumped_to_the_last_line_is_led_nowhere_before_it_counts(alone, opens):  # noqa: F811
    the_book(alone)
    alone.be(line=FIRST, way="eye", finished=False)
    page = opens()
    tap(page, "go_on")
    page.wait_for_selector(".page [data-line]")
    page.wait_for_timeout(1150)
    page.evaluate("document.querySelector('.page').scrollTo(0, 1e6)")
    page.wait_for_selector("[data-press=read_far]")
    assert "Go on to" not in said(page) and "Next:" not in said(page) and "The lighthouse" not in said(page)
    tap(page, "read_far")
    page.wait_for_selector(".wall .main[data-press=go_on][data-value='2']")


# Her first screen


@CODES
@WAYS
@BOOKS
def test_on_the_first_screen_after_one_the_same_press_comes_before_the_question_of_the_hour(alone, opens, code, way, book):  # noqa: F811
    alone.speaks(code)
    _, two = stands(alone, book, code, way, two=True, at=0, lines=FEW)
    page = opens(wait=".phone.home", locale=f"{code}-IN")
    assert main(page) == [[GO_ON[code], "go_on", "2"]] and foreign(everything(page), code) == []
    assert wall(page) == ["go_on", "suits", "suits", "suits", "suits", "share_kept"]
    assert page.evaluate("Boolean(document.querySelector('.wall .main').compareDocumentPosition(document.querySelector('.wall h2')) & Node.DOCUMENT_POSITION_FOLLOWING)")
    presses(page)
    wait_for(page, lambda: alone.you["line"] == two.first and alone.you["way"] == way)


@CODES
def test_who_has_read_nothing_begins_as_before(alone, opens, code):  # noqa: F811
    alone.speaks(code)
    the_book(alone)
    page = opens(locale=f"{code}-IN", wait="[data-press=begin]")
    assert page.locator(".wall [data-press=begin]").count() == 2 and GO_ON[code] not in said(page)


# It has room


@CODES
@WAYS
@SIZES
@pytest.mark.parametrize("club", [None, "letters"])
def test_the_main_press_of_the_end_stands_on_the_screen_on_one_row(alone, opens, code, way, size, club):  # noqa: F811
    page = at_the_end_of_one(alone, opens, code, way, cards={"due": 0} if way == "eye" else LATER, size=size, script=of_a_club() if club else None)
    page.wait_for_timeout(300)
    for press in page.locator(".wall button").all():
        assert press.evaluate(STANDS), press.inner_text()
    assert page.locator(".wall [data-press=go_on]").evaluate(ROWS) == 1
    if way == "eye":
        assert seen(page)[-1:] == [LAST], "and the last line over it"


@CODES
@SIZES
@pytest.mark.parametrize("wrong", [False, True], ids=["well", "wrong"])
def test_the_first_screen_has_the_press_whole_and_nothing_lies_over_it(alone, opens, code, size, wrong):  # noqa: F811
    alone.speaks(code)
    the_book(alone)
    alone.be(code, line=LAST).hold(*NIGHT)
    page = opens(wait=".phone.home", locale=f"{code}-IN", size=size)
    if wrong:
        alone.why = {"go_on": "here"}
        page.evaluate("() => { const now = Date.now; Date.now = () => now() + 26000; }")
        page.wait_for_timeout(300)
    press = page.locator(".wall .main")
    assert press.evaluate(STANDS) and press.evaluate(ROWS) == 1
    for other in page.locator(".wall button:not(.main)").all():
        other.scroll_into_view_if_needed()
        assert other.evaluate(STANDS), other.inner_text()
        assert press.evaluate(STANDS), "what does not fit is scrolled under it"


def test_with_two_read_she_is_told_that_the_book_goes_on_as_before(alone, opens):  # noqa: F811
    the_book(alone)
    alone.be(line=TWO.last).hold(*NIGHT, *NIGHT_TWO, **LATER)
    page = opens(wait=".phone.home")
    assert wall(page) == ["shelf", "share_kept"] and main(page) == [["Share what you kept", "share_kept", None]] and "Go on to" not in said(page)
