"""By eye the book goes on by itself: under the last line of a milestone the next one stands on the same page, and she scrolls on. Her place goes over with the first of its lines that counts as read, by
the rule by which every line counts, and by nothing else."""

import json

import pytest

from tests.page_alone_book import LAST, TWO, the_book
from tests.page_alone_browser import STILL, alone, browser, everything, has, opens, scroll_to, seen, tap  # noqa: F401
from tests.page_browser import wait_for
from tests.page_cards_server import NIGHT, OWN
from tests.page_hindi import foreign
from tests.page_letters_end_screens import of_a_club

pytestmark = pytest.mark.browser
CODES = pytest.mark.parametrize("code", ["en", "kn", "hi"])
SIZES = pytest.mark.parametrize("size", [(390, 844), (390, 664), (320, 568)], ids=lambda size: f"{size[0]}x{size[1]}")
FIRST_OF_TWO = TWO.first
REACHED = {"en": "You reached Milestone One. Three cards wait under Cards.", "kn": "ಮೈಲಿಗಲ್ಲು 1 ತಲುಪಿದಿರಿ. ಮೂರು ಕಾರ್ಡ್‌ಗಳು", "hi": "पड़ाव एक पूरा हुआ। तीन कार्ड"}
NAME = {"en": "Two", "kn": "ಮೈಲಿಗಲ್ಲು 2", "hi": "पड़ाव दो"}
ALL_LINES = "all => all.map((one) => Number(one.dataset.line))"
CUT = """(line) => { const page = document.querySelector(".page"), low = page.getBoundingClientRect().bottom - 26, one = page.querySelector(`[data-line="${line}"]`).getBoundingClientRect();
  page.scrollTop += one.bottom - low - 8; }"""  # she scrolls so far that this line is cut by the edge under it, by 8 px


def lines(page):
    return page.locator(".page [data-line]").evaluate_all(ALL_LINES)


def views(server):
    return [(one["first"], one["last"]) for one in server.said("view")]


def near_the_end(alone, opens, code="en", size=(390, 844), line=LAST - 8, **her):  # noqa: F811
    """The book itself, by eye, a few lines before the end of Milestone One."""
    alone.speaks(code)
    the_book(alone)
    alone.gives = list(NIGHT)
    alone.be(code, **{"line": line, "way": "eye", "finished": False, **her})
    page = opens(locale=f"{code}-IN", size=size)
    tap(page, "go_on")
    page.wait_for_selector(".page [data-line]")
    page.wait_for_timeout(STILL + 200)
    return page


def comes_to_the_end_of_one(page, server):
    """She reads on, screen by screen, until its last line has counted; and stays there."""
    while server.you["furthest"] < LAST:
        page.evaluate(CUT, min(LAST, seen(page)[-1] + 4))
        page.evaluate("document.querySelector('.page').scrollBy(0, 10)")
        page.wait_for_timeout(STILL + 200)
    page.wait_for_selector(f".page [data-line='{FIRST_OF_TWO}']")


@CODES
@SIZES
def test_at_the_end_of_one_there_is_no_sheet_and_the_lines_of_two_stand_under_it(alone, opens, code, size):  # noqa: F811
    page = near_the_end(alone, opens, code, size)
    assert max(lines(page)) == LAST, "nothing of Two before One is finished"
    comes_to_the_end_of_one(page, alone)
    assert lines(page)[lines(page).index(LAST) :][:2] == [LAST, FIRST_OF_TWO] and lines(page)[-1] == TWO.last
    assert page.locator(".wall h1").count() == 0 and page.locator(".wall button").evaluate_all("all => all.map((one) => one.dataset.press)") == ["ask"]
    over = " ".join(page.locator(".goes-over").inner_text().split())
    assert page.locator(".goes-over .reached").inner_text().startswith(REACHED[code]) and page.locator(".goes-over h2").inner_text() == NAME[code]
    minutes = alone.book.numbered(2).minutes(code)
    assert TWO.called[code] in over and str(minutes) in page.locator(".goes-over .its-name").inner_text() and foreign(everything(page), code) == []
    assert [one["t"] for one in alone.heard if one["t"] in ("go_on", "restart", "read_far", "leave", "ended")] == ["go_on"], "no press was made but the one that opened the book"


@CODES
def test_she_scrolls_on_and_her_place_goes_over_with_the_first_of_its_lines_that_counts(alone, opens, code):  # noqa: F811
    page = near_the_end(alone, opens, code)
    comes_to_the_end_of_one(page, alone)
    if seen(page)[-1] < FIRST_OF_TWO:
        scroll_to(page, LAST)
        page.wait_for_timeout(STILL + 300)
    shown = seen(page)
    assert shown[0] <= LAST and shown[-1] >= FIRST_OF_TWO
    wait_for(page, lambda: alone.you["furthest"] == shown[-1])
    assert alone.you["line"] == FIRST_OF_TWO and alone.you["place"] == "text"
    said = [one for one in alone.heard if one["t"] in ("go_on", "view") and one["t"] + str(one.get("night", "")) != "go_on"]
    over = next(k for k, one in enumerate(said) if one["t"] == "go_on")
    assert said[over]["night"] == 2 and said[over]["way"] == "eye", "One's lines are told, then the milestone is opened, then what stands there of it"
    assert said[over - 1]["last"] == LAST and said[over + 1] == {"t": "view", "first": FIRST_OF_TWO, "last": shown[-1]}
    assert not has(page, "read_far") and LAST in lines(page), "One stays above"
    scroll_to(page, FIRST_OF_TWO + 3)
    page.wait_for_timeout(STILL + 300)
    wait_for(page, lambda: alone.you["line"] == seen(page)[0] and alone.you["furthest"] == seen(page)[-1])


def asks_in_writing(page, words="Where is the wedding to take place?"):
    tap(page, "ask")
    tap(page, "type")
    page.locator("textarea").fill(words)
    tap(page, "send")
    page.wait_for_selector(".told")


def test_lines_of_two_that_stand_there_and_have_not_counted_are_not_read(alone, opens):  # noqa: F811
    """Its first line is on the screen, cut by the edge under it: whatever is asked now is answered from One alone. The server goes by her furthest line."""
    page = near_the_end(alone, opens)
    comes_to_the_end_of_one(page, alone)
    page.evaluate(CUT, FIRST_OF_TWO)
    page.wait_for_timeout(STILL + 300)
    assert seen(page)[-1] == LAST, "it is there, and not whole"
    asks_in_writing(page)
    assert alone.you["furthest"] == LAST and alone.you["line"] <= LAST and [one.get("night") for one in alone.said("go_on")] == [None]
    assert max(last for _, last in views(alone)) == LAST


def test_nor_are_those_to_which_she_has_flicked_far_ahead(alone, opens):  # noqa: F811
    page = near_the_end(alone, opens)
    comes_to_the_end_of_one(page, alone)
    page.evaluate(CUT, FIRST_OF_TWO)
    page.wait_for_timeout(STILL + 300)
    scroll_to(page, FIRST_OF_TWO + 60)
    page.wait_for_selector("[data-press=read_far]")
    page.wait_for_timeout(STILL)
    ahead = seen(page)
    assert alone.you["furthest"] == LAST and max(last for _, last in views(alone)) == LAST and [one.get("night") for one in alone.said("go_on")] == [None]
    tap(page, "read_far")
    wait_for(page, lambda: alone.you["furthest"] == ahead[-1])
    assert alone.you["line"] == ahead[0] and [one.get("night") for one in alone.said("go_on")] == [None, 2]
    assert [(one["first"], one["last"]) for one in alone.said("read_far")] == [(ahead[0], ahead[-1])] and not has(page, "read_far")


def test_the_press_that_asks_counts_what_stands_whole_on_the_screen_first_one_then_two(alone, opens):  # noqa: F811
    """One's last line and Two's first stand whole on one screen, and she presses before a second is over."""
    page = near_the_end(alone, opens, size=(390, 844))
    comes_to_the_end_of_one(page, alone)
    scroll_to(page, FIRST_OF_TWO + 30)  # another place, so that nothing of what comes has been told
    scroll_to(page, LAST)
    shown = seen(page)
    assert shown[0] == LAST and shown[-1] >= FIRST_OF_TWO
    page.locator("button[data-press=ask]").click()
    wait_for(page, lambda: alone.said("ask") or alone.said("typed") or page.locator("textarea, .speaks").count())
    assert alone.you["furthest"] == shown[-1] and alone.you["line"] == FIRST_OF_TWO
    assert len([one for one in alone.held if one["new"]]) == 3, "the cards of One, once"


def test_back_among_the_lines_of_one_her_place_stays_where_it_was_in_two(alone, opens):  # noqa: F811
    page = near_the_end(alone, opens)
    comes_to_the_end_of_one(page, alone)
    scroll_to(page, FIRST_OF_TWO)
    page.wait_for_timeout(STILL + 300)
    wait_for(page, lambda: alone.you["furthest"] >= FIRST_OF_TWO)
    before, told = dict(alone.you), len(alone.said("view"))
    scroll_to(page, LAST - 12)
    page.wait_for_timeout(STILL + 300)
    assert seen(page)[-1] < FIRST_OF_TWO and alone.you == before and len(alone.said("view")) == told and not has(page, "read_far") and page.locator(".wall h1").count() == 0
    scroll_to(page, FIRST_OF_TWO + 3)
    page.wait_for_timeout(STILL + 300)
    wait_for(page, lambda: alone.you["line"] == FIRST_OF_TWO + 3)


def test_loaded_anew_in_the_middle_of_two_she_is_where_she_was_and_one_does_not_stand_above(alone, opens):  # noqa: F811
    page = near_the_end(alone, opens)
    comes_to_the_end_of_one(page, alone)
    scroll_to(page, FIRST_OF_TWO + 1)
    page.wait_for_timeout(STILL + 300)
    scroll_to(page, FIRST_OF_TWO + 4)
    page.wait_for_timeout(STILL + 300)
    here = dict(alone.you)
    assert here["line"] == FIRST_OF_TWO + 4
    page.reload()
    page.wait_for_selector(".in-mid-night [data-press=go_on]")
    assert "You reached" not in everything(page)
    tap(page, "go_on")
    page.wait_for_selector(".page [data-line]")
    page.wait_for_timeout(STILL)
    assert seen(page)[0] == here["line"] and lines(page)[0] == FIRST_OF_TWO and page.locator(".goes-over").count() == 0
    assert alone.you["furthest"] == max(here["furthest"], seen(page)[-1]) and json.dumps(alone.you["book"]) == '"shyamchi_aai"'


def test_the_pictures_of_two_come_as_she_scrolls_to_them(alone, opens):  # noqa: F811
    page = near_the_end(alone, opens)
    comes_to_the_end_of_one(page, alone)
    scroll_to(page, LAST)
    page.wait_for_selector(".goes-over ~ .plate img", timeout=9000)
    second = page.locator(".goes-over ~ .plate").nth(1)  # the first one is the picture of the moment too, and would come by itself
    second.scroll_into_view_if_needed()
    second.locator("img").wait_for(timeout=9000)
    assert second.locator("img").evaluate("(one) => one.decode().then(() => one.naturalWidth > 0)")


def test_once_her_cards_are_turned_it_is_said_no_more_that_they_wait(alone, opens):  # noqa: F811
    """She has reached One, and has turned its cards; another card of hers is due today. She goes through One once more."""
    page = near_the_end(alone, opens)
    comes_to_the_end_of_one(page, alone)
    assert "Three cards wait" in page.locator(".goes-over .reached").inner_text()
    tap(page, "leave")
    wait_for(page, lambda: alone.you["place"] == "door")
    alone.held.clear()
    alone.hold(*NIGHT, due=3).hold(OWN)
    alone.tell_state()
    tap(page, "restart", 1) if page.locator("[data-press=restart][data-value='1']").count() else tap(page, "restart")
    page.wait_for_selector(".goes-over", state="attached")
    assert " ".join(page.locator(".goes-over .reached").inner_text().split()) == "You reached Milestone One."


# Without a line, and where something is slow


def test_what_she_reads_while_the_line_is_dead_is_told_in_its_order_when_it_is_back(alone, opens):  # noqa: F811
    """The line is cut as she goes over: the milestone is opened first, then the views of it are told, each of them, and nothing has to be said to have been read."""
    page = near_the_end(alone, opens)
    comes_to_the_end_of_one(page, alone)
    page.evaluate(CUT, FIRST_OF_TWO)
    page.wait_for_timeout(STILL + 300)
    assert alone.you["furthest"] == LAST
    alone.drop(stay_away=True)
    for line in (FIRST_OF_TWO, FIRST_OF_TWO + 2, FIRST_OF_TWO + 4, FIRST_OF_TWO + 6):
        scroll_to(page, line)
        page.wait_for_timeout(STILL + 200)
    shown = seen(page)
    assert alone.you["furthest"] == LAST and not has(page, "read_far")
    alone.open = True
    wait_for(page, lambda: alone.you["furthest"] == shown[-1], 15)
    page.wait_for_timeout(600)
    assert alone.you["line"] == shown[0] and alone.you["place"] == "text" and not has(page, "read_far") and page.locator(".goes-over").count() == 1
    order = [one["t"] + str(one.get("night", "")) for one in alone.heard if one["t"] == "go_on" or (one["t"] == "view" and one["last"] >= FIRST_OF_TWO)]
    assert order[:2] == ["go_on", "go_on2"] and set(order[2:]) == {"view"}


def test_where_the_line_dies_before_ones_last_line_two_comes_as_soon_as_it_is_back(alone, opens):  # noqa: F811
    page = near_the_end(alone, opens)
    alone.drop(stay_away=True)
    page.evaluate("document.querySelector('.page').scrollTo(0, 1e6)")
    page.wait_for_timeout(STILL + 300)
    page.wait_for_timeout(1500)
    assert max(lines(page)) == LAST and page.locator(".goes-over").count() == 0
    alone.open = True
    page.wait_for_selector(".goes-over", timeout=15000)
    assert alone.you["furthest"] >= LAST and page.locator(".wall h1").count() == 0


def test_where_its_lines_do_not_come_the_end_stands_there_with_the_press_that_goes_on(alone, opens):  # noqa: F811
    page = near_the_end(alone, opens)
    page.context.route("**/night/2/*.json", lambda route: route.fulfill(status=503))
    page.evaluate("document.querySelector('.page').scrollTo(0, 1e6)")
    page.wait_for_selector(".wall .main[data-press=go_on][data-value='2']", timeout=9000)
    assert "Next: Two, The lighthouse." in " ".join(everything(page).split()) and page.locator(".goes-over").count() == 0
    page.context.unroute("**/night/2/*.json")
    page.wait_for_selector(".goes-over", timeout=9000)
    assert page.locator(".wall h1").count() == 0


# A club that writes


@pytest.mark.parametrize(("wrote", "word"), [(False, "Write to them"), (True, "See what they wrote")])
@pytest.mark.parametrize("way", ["ear", "eye"])
def test_where_her_club_writes_one_plain_press_leads_to_the_letters_after_one_and_the_page_goes_on(alone, opens, way, wrote, word):  # noqa: F811
    the_book(alone)
    alone.be(line=LAST - (way == "eye"), way=way, finished=False)
    page = opens(script=of_a_club(wrote=wrote))
    tap(page, "go_on")
    page.wait_for_selector(".goes-over [data-press=to_letters]", timeout=15000)
    assert page.locator("[data-press=to_letters]").evaluate_all("all => all.map((one) => [one.className, one.innerText.trim(), one.dataset.value ?? null])") == [["plain", word, None]]
    if way == "eye":
        scroll_to(page, FIRST_OF_TWO)
        page.wait_for_timeout(STILL + 300)
    wait_for(page, lambda: alone.you["line"] >= FIRST_OF_TWO, 9)
    if way == "ear":
        return
    scroll_to(page, LAST)
    assert page.locator("[data-press=to_letters]").get_attribute("data-value") is None, "it is of the letters after One, also when she has gone over into Two"
    gone_to = []
    page.on("framenavigated", lambda frame: gone_to.append(frame.url.removeprefix(alone.address)))
    with page.expect_navigation():
        tap(page, "to_letters")
    assert gone_to[0] == "/c/abc#letters"
