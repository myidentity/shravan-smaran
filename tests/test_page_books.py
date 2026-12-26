"""Two books on the page at `/`: which one is open, her place in each, and that nothing of a book is fetched before she opens it. The first is read from line 252, the second from 10001."""

import pytest

from tests.page_alone_browser import alone, browser, has, opens, tap  # noqa: F401
from tests.page_browser import wait_for
from tests.page_second_book import FIRST_BOOK, PLAIN, ROW, SECOND_BOOK, a_night_of_the_second
from tests.page_server import FIRST, a_sound

pytestmark = pytest.mark.browser
SECOND_FIRST = 10001


@pytest.fixture(autouse=True)
def second(alone):  # noqa: F811
    lines = {code: {n: f"{PLAIN[code]} {n - 10000}" for n in range(10001, 10021)} for code in PLAIN}
    alone.read_second(a_night_of_the_second(texts=lines), a_sound)


def from_the_shelf(page, book):
    tap(page, "shelf")
    page.wait_for_selector(".books li")
    page.wait_for_timeout(850)
    page.locator(f'[data-press=open_book][data-value="{book}"]').click()


def presses(page, name, value):
    """A press that no screen has yet, or that is not to be waited for."""
    page.evaluate("""([press, value]) => {
      const button = document.createElement("button");
      Object.assign(button.dataset, { press, value });
      document.getElementById("app").append(button);
      button.click();
      button.remove();
    }""", [name, value])


def said(alone, *kinds):  # noqa: F811
    """What the page has told, without its counting."""
    return [{name: value for name, value in message.items() if name != "n"} for message in alone.heard if message["t"] in kinds]


def is_open(page):
    """All that stands on the screen, the words on a drawn cover too."""
    return page.locator("#app").text_content()


def test_a_newcomer_begins_with_the_second_book_from_the_shelf(alone, opens):  # noqa: F811
    page = opens()
    assert alone.of_the_second_asked == [], "nothing of it is fetched before she opens it"
    from_the_shelf(page, SECOND_BOOK)
    page.wait_for_selector("[data-press=begin]")
    wait_for(page, lambda: ROW.says["en"] in is_open(page))
    assert alone.of_the_second_asked == ["en"] and alone.you is None and said(alone, "open_book") == [], "nobody is made a person by it"
    tap(page, "begin", "ear")
    wait_for(page, lambda: alone.you and alone.you["place"] == "reading" and alone.you["furthest"] >= SECOND_FIRST)
    assert said(alone, "begin") == [{"t": "begin", "code": "en", "way": "ear", "book": SECOND_BOOK}] and alone.you["book"] == SECOND_BOOK
    assert "He heard a step on the empty stair. " in page.locator("#app").inner_text()
    assert all(at["line"] >= SECOND_FIRST for at in said(alone, "at")) and FIRST_BOOK not in alone.elsewhere


def test_a_newcomer_who_thinks_better_of_it_begins_with_the_first(alone, opens):  # noqa: F811
    page = opens()
    from_the_shelf(page, SECOND_BOOK)
    wait_for(page, lambda: ROW.says["en"] in is_open(page))
    from_the_shelf(page, FIRST_BOOK)
    wait_for(page, lambda: "A boy and his mother" in is_open(page))
    tap(page, "begin", "eye")
    wait_for(page, lambda: alone.you and alone.you["furthest"] > FIRST)
    assert "book" not in said(alone, "begin")[0] and alone.you["book"] == FIRST_BOOK and alone.you["line"] == FIRST


def test_her_place_in_each_book_is_where_she_left_it(alone, opens):  # noqa: F811
    alone.be(line=258, furthest=260)
    page = opens()
    from_the_shelf(page, SECOND_BOOK)
    wait_for(page, lambda: alone.you["book"] == SECOND_BOOK and ROW.says["en"] in is_open(page))
    assert said(alone, "open_book") == [{"t": "open_book", "book": SECOND_BOOK}] and alone.you["place"] == "door"
    tap(page, "begin", "ear")
    wait_for(page, lambda: alone.you["line"] >= SECOND_FIRST + 1)
    tap(page, "pause")
    tap(page, "leave")
    there = alone.you["line"]
    from_the_shelf(page, FIRST_BOOK)
    wait_for(page, lambda: alone.you["book"] == FIRST_BOOK)
    tap(page, "go_on")
    wait_for(page, lambda: alone.you["place"] == "reading" and alone.you["line"] >= 259)
    assert alone.elsewhere[SECOND_BOOK]["line"] == there and alone.you["line"] < 262
    kinds = [(message["t"], message.get("line")) for message in alone.heard]
    after = kinds[max(k for k, (kind, _) in enumerate(kinds) if kind == "open_book") :]
    assert [line for kind, line in after if kind == "at"][0] == 258 and not any(line and line > 10000 for _, line in after), "no line of one is told in the other"


def test_she_comes_back_to_the_book_she_had_open_last_at_her_place_in_it(alone, opens):  # noqa: F811
    alone.be(line=10004, furthest=10006, way="ear", book=SECOND_BOOK).been(FIRST_BOOK, 258)
    page = opens()
    page.wait_for_selector("[data-press=go_on]")
    assert alone.nights_asked == [], "of the first book nothing is fetched while the second is open"
    wait_for(page, lambda: f"{PLAIN['en']} 4" in page.locator("#app").inner_text())
    tap(page, "go_on")
    wait_for(page, lambda: alone.you["place"] == "reading" and alone.you["line"] == 10005)


def test_straight_into_a_book_that_she_is_inside_it_goes_on_at_her_line(alone, opens):  # noqa: F811
    """By a press beside a book that was found. The page does not know her place there: the server says it, and until then nothing is read."""
    alone.be(line=258, way="ear").been(SECOND_BOOK, 10007, 10009)
    page = opens()
    presses(page, "read_book", SECOND_BOOK)
    wait_for(page, lambda: alone.you["book"] == SECOND_BOOK and alone.you["line"] == 10008)
    assert said(alone, "go_on") == [{"t": "go_on", "way": "ear", "book": SECOND_BOOK}] and said(alone, "at")[0]["line"] == 10007
    assert alone.elsewhere[FIRST_BOOK]["line"] == 258


def test_a_press_that_was_lost_with_the_line_is_made_good(alone, opens):  # noqa: F811
    alone.be(line=258)
    page = opens()
    page.wait_for_selector("[data-press=go_on]")
    alone.drop(stay_away=True)
    presses(page, "open_book", SECOND_BOOK)
    alone.open = True
    wait_for(page, lambda: alone.you["book"] == SECOND_BOOK, 9000)
    assert alone.elsewhere[FIRST_BOOK]["line"] == 258 and alone.you["place"] == "door"


@pytest.mark.parametrize("place", ["door", "reading"])
def test_a_page_that_has_a_book_open_which_is_not_here_any_more_opens_the_first_one(alone, opens, place):  # noqa: F811
    """The server was started again without it: it says so when the line comes back, and has the first one open for her."""
    alone.be(line=10004, furthest=10006, book=SECOND_BOOK).been(FIRST_BOOK, 258)
    page = opens()
    page.wait_for_selector("[data-press=go_on]")
    if place == "reading":
        tap(page, "go_on")
        wait_for(page, lambda: alone.you["place"] == "reading")
    alone.read_second(None, None)
    alone.be(line=258)
    alone.drop()
    wait_for(page, lambda: "ಶ್ಯಾಮ" in is_open(page) or "Shyam" in is_open(page), 9000)
    page.wait_for_selector("text=Where were we?")
    assert not any(word in is_open(page) for word in ("Hungry", "Tagore", PLAIN["en"])) and alone.you["line"] == 258 and alone.you["place"] == "door"


def test_the_words_of_the_open_book_are_its_own_in_both_languages(alone, opens):  # noqa: F811
    alone.be("kn", line=10004, book=SECOND_BOOK)
    page = opens(locale="kn-IN")
    page.wait_for_selector("[data-press=go_on]")
    wait_for(page, lambda: all(word in is_open(page) for word in (*ROW.name["kn"].split(), *ROW.writer["kn"].split())))
    from_the_shelf(page, FIRST_BOOK)
    wait_for(page, lambda: alone.you["book"] == FIRST_BOOK)
    wait_for(page, lambda: "ಶ್ಯಾಮನ" in is_open(page) and not any(word in is_open(page) for word in ROW.name["kn"].split()))


@pytest.mark.parametrize("sign", ["#from-club", "#go-on"])
def test_who_comes_by_a_press_in_her_club_finds_the_first_book_open(alone, opens, sign):  # noqa: F811
    alone.be(line=10004, furthest=10006, way="ear", book=SECOND_BOOK).been(FIRST_BOOK, 258)
    page = opens()
    with page.expect_navigation():
        page.evaluate("(sign) => { history.replaceState(null, '', `/${sign}`); location.reload(); }", sign)
    wait_for(page, lambda: alone.you["book"] == FIRST_BOOK)
    assert alone.said("hello")[-1]["from_club"] is True and "from_club" not in alone.said("hello")[0]
    page.wait_for_selector("[data-press=go_on], [data-press=pause], [data-press=listen]")
    assert page.evaluate("location.hash") == "" and alone.elsewhere[SECOND_BOOK]["line"] == 10004
    alone.drop()
    wait_for(page, lambda: len(alone.said("hello")) == 3)
    assert "from_club" not in alone.said("hello")[-1], "once: a line that comes again is no press"
