"""The first screen of whoever has finished a night, in a book of two: what stands on each moon, what each press does, and that a night's moon is full only when she has heard its end."""

import re

import pytest

from tests.made_night import CALLED
from tests.page_alone_browser import alone, browser, everything, opens, tap  # noqa: F401
from tests.page_alone_screens import LINE, a_book
from tests.page_alone_texts import a_second
from tests.page_back_screens import LATER
from tests.page_browser import wait_for
from tests.page_cards_server import NIGHT, NIGHT_TWO
from tests.page_letters_end_screens import of_a_club
from tests.phone import words_in

pytestmark = pytest.mark.browser
CLUBS = pytest.mark.parametrize("club", [None, "together", "apart", "letters"])
MOONS = """all => all.map((one) => { const says = (what) => [...one.querySelectorAll(what)].map((part) => part.innerText.trim());
  return { name: says("b")[0], part: says(".part")[0] ?? null, time: says(".time")[0] ?? null, moon: one.querySelector(".moon").classList[1], ticked: Boolean(one.querySelector(".was-read")),
    press: one.querySelector("button")?.dataset.press ?? null, does: says(".does")[0] ?? null, newest: one.classList.contains("newest") }; })"""


def moons(page):
    return page.locator(".nights > li").evaluate_all(MOONS)


def two(server):
    night = server.book.numbered(2)
    return night.first, night.last


def stands(server, line=None, furthest=None, code="en", way="ear"):
    """In a book of two nights, at these lines; her cards come another day."""
    server.read(a_book(), a_second())
    line = server.last if line is None else line(*two(server))
    furthest = line if furthest is None else furthest(*two(server))
    return server.be(code, line=line, furthest=furthest, finished=None if line == furthest else False, way=way).hold(*NIGHT, *(NIGHT_TWO if furthest >= two(server)[1] else ()), **LATER)


GO_ON = "Go on to Milestone Two"
ONE = {"name": "One", "part": "The banyan tree", "time": None, "moon": "full", "ticked": True, "newest": False}
TWO = {"name": "Two", "part": CALLED["en"], "newest": True}
THREE = {"name": "Three", "time": None, "moon": "to-come", "ticked": False, "press": None, "does": None, "newest": False}
AGAIN, ON = {"press": "restart", "does": "Once more"}, {"press": "go_on", "does": "And then?"}
WAITS = {**TWO, "time": "9 minutes", "moon": "young", "ticked": False, "press": "go_on", "does": None}


@CLUBS
@pytest.mark.parametrize(("line", "furthest", "says", "one", "second", "main"), [
    (None, None, "You reached Milestone One.", AGAIN, WAITS, GO_ON),
    (lambda first, last: LINE, lambda first, last: first - 1, "You reached Milestone One.", ON, WAITS, GO_ON),
    (lambda first, last: LINE, lambda first, last: first + 20, "You reached Milestone One.", ON, {**TWO, **ON, "time": "6 minutes left", "moon": "waxing", "ticked": False}, GO_ON),
    (lambda first, last: last, None, "You reached Milestone Two.", AGAIN, {**TWO, **AGAIN, "time": None, "moon": "full", "ticked": True}, "Share what you kept"),
    (lambda first, last: first + 8, lambda first, last: last, "You reached Milestone Two.", AGAIN, {**TWO, **ON, "time": None, "moon": "full", "ticked": True}, "Share what you kept"),
    (lambda first, last: LINE, lambda first, last: last, "You reached Milestone Two.", ON, {**TWO, **AGAIN, "time": None, "moon": "full", "ticked": True}, "Share what you kept"),
], ids=["two_waits", "two_waits_and_one_again", "in_two_and_one_again", "both", "both_and_two_again", "both_and_one_again"])  # fmt: skip
def test_each_night_says_how_far_she_is_and_what_its_press_does(alone, opens, club, line, furthest, says, one, second, main):  # noqa: F811
    stands(alone, line, furthest)
    page = opens(wait=".phone.home", script=of_a_club(club) if club else None)
    assert page.locator(".phone h1").all_inner_texts() == [says]
    assert [{key: row[key] for key in row if key != "part" or row["part"]} for row in moons(page)] == [{**ONE, **one}, second, {key: THREE[key] for key in THREE if key != "part"}]
    assert page.locator(".main").all_inner_texts() == [main]
    is_all = main == "Share what you kept"  # nothing that is here waits: then it is said in one sentence under the moons
    assert "Where were we?" not in everything(page) and ("is not here yet" in page.locator(".nights li:last-child").inner_text()) == (not is_all)
    assert page.locator(".wall .of-the-rest").all_inner_texts() == ([words_in("en")["back"]["goes_on"]] if is_all else [])


@pytest.mark.parametrize("way", ["ear", "eye"])
def test_who_left_two_before_its_first_line_had_counted_has_not_begun_it(alone, opens, way):  # noqa: F811
    """Her place is its first line already, and it is the night she has open; she has heard nothing of it."""
    first, _ = (stands(alone, lambda first, last: first, lambda first, last: first - 1, way=way), two(alone))[1]
    page = opens(wait=".phone.home")
    one, second, _ = moons(page)
    assert (one["does"], second["does"], second["moon"], second["time"]) == ("Once more", None, "young", "9 minutes")
    assert page.locator(".phone h1").inner_text() == "You reached Milestone One." and page.locator(".main").inner_text() == GO_ON
    page.wait_for_timeout(850)
    page.locator(".main").click()
    wait_for(page, lambda: alone.you["furthest"] >= first)
    assert alone.said("restart") == [] and alone.you["place"] == ("reading" if way == "ear" else "text")


def test_the_minutes_are_those_of_her_own_language(alone, opens):  # noqa: F811
    stands(alone, code="kn")
    page = opens(wait=".phone.home", locale="kn-IN")
    english, kannada = (alone.book.numbered(2).minutes(code) for code in ("en", "kn"))
    assert (english, kannada) == (9, 10) and moons(page)[1]["time"] == "10 ನಿಮಿಷ" and moons(page)[1]["part"] == CALLED["kn"]


def test_what_night_two_tells_stands_in_no_moon_before_she_has_heard_its_end(alone, opens):  # noqa: F811
    """The lighthouse: its red lamp is a colour that nothing else on a moon has."""
    lamp = ".nights .moon [fill='var(--cover)']"
    for line, furthest, there in ((None, None, 0), (lambda first, last: LINE, lambda first, last: last - 1, 0), (lambda first, last: last, None, 1)):
        stands(alone, line, furthest)
        page = opens(wait=".phone.home")
        assert page.locator(lamp).count() == there
        page.context.close()


def test_the_moon_that_waits_begins_too_and_night_three_is_no_press(alone, opens):  # noqa: F811
    stands(alone)
    page = opens(wait=".phone.home")
    before, heard = everything(page), len(alone.heard)
    page.wait_for_timeout(850)
    for part in (".moon", "b", "span"):
        page.locator(f".nights li:last-child {part}").click()
    page.wait_for_timeout(200)
    assert everything(page) == before and len(alone.heard) == heard
    assert page.locator(".nights li:last-child").locator("button, a, [data-press], [role=button], [tabindex]").count() == 0
    moon = page.locator(".nights button[data-value='2']")
    assert moon.get_attribute("aria-label") == f"Milestone Two, {CALLED['en']}. Begin"
    moon.click()
    wait_for(page, lambda: alone.you["place"] == "reading")
    assert alone.said("go_on")[0]["night"] == 2 and alone.you["line"] == two(alone)[0]


@pytest.mark.parametrize("way", ["ear", "eye"])
def test_beginning_two_leaves_one_as_it_was_finished(alone, opens, way):  # noqa: F811
    first, _ = (stands(alone, way=way), two(alone))[1]
    page = opens(wait=".phone.home")
    tap(page, "go_on", 2)
    wait_for(page, lambda: alone.you["furthest"] >= first)
    tap(page, "leave")
    page.wait_for_selector(".in-mid-night")
    assert "You reached" not in everything(page) and "Milestone Two" in page.locator(".meta").inner_text()
    assert not [one for one in alone.held if one["new"]] and alone.you["furthest"] >= first > alone.last


def test_once_more_of_night_one_while_two_is_half_way_keeps_the_place_in_two(alone, opens):  # noqa: F811
    """From the first screen of whoever has finished One; what leads there from "Where were we?" of Night Two stands in `test_page_milestones_list.py`."""
    first, _ = (stands(alone, lambda first, last: LINE, lambda first, last: first + 20), two(alone))[1]
    page = opens(wait=".phone.home")
    tap(page, "go_on")  # that of Night One: the first of them
    wait_for(page, lambda: alone.you["place"] == "reading")
    assert "night" not in alone.said("go_on")[0] and alone.you["line"] < first
    tap(page, "leave")
    page.wait_for_selector(".phone.home")
    assert moons(page)[1]["time"] == "6 minutes left" and alone.you["furthest"] == first + 20


def test_half_way_in_two_the_main_press_goes_on_there_also_while_one_is_heard_once_more(alone, opens):  # noqa: F811
    """What she has never heard comes before what she hears again; and it says which night it goes on with."""
    stands(alone, lambda first, last: LINE, lambda first, last: first + 20)
    page = opens(wait=".phone.home")
    main = page.locator(".main")
    assert main.inner_text() == GO_ON and main.get_attribute("aria-label") is None and page.locator(".wall [data-press=share_kept]").count() == 1
    page.wait_for_timeout(850)
    main.click()
    wait_for(page, lambda: alone.you["place"] == "reading")
    assert alone.said("go_on")[0]["night"] == 2 and alone.you["line"] == two(alone)[0] + 20


@pytest.mark.parametrize("way", ["ear", "eye"])
def test_without_a_line_each_night_still_does_what_it_says(alone, opens, way):  # noqa: F811
    """The page knows by itself which one she has begun anew."""
    stands(alone, lambda first, last: last, way=way)
    page = opens(wait=".phone.home")
    alone.drop(stay_away=True)
    tap(page, "restart", 1)
    page.wait_for_selector(".page" if way == "eye" else ".phone.sheet")
    page.wait_for_timeout(1300)
    tap(page, "leave")
    page.wait_for_selector(".phone.home")
    assert [row["does"] for row in moons(page)] == ["Read on" if way == "eye" else "And then?", "Once more", None] and alone.said("restart") == []
    assert page.locator(".phone h1").inner_text() == "You reached Milestone Two."


def test_where_the_next_night_has_come_while_she_was_away_it_stands_there(alone, opens):  # noqa: F811
    """The page of whoever finished Night One before Night Two was here."""
    alone.read(a_book(), None)
    alone.be(line=alone.last).hold(*NIGHT, **LATER)
    page = opens(wait=".phone.home")
    assert [row["name"] for row in moons(page)] == ["One", "Two"] and page.locator(".nights.many").count() == 0
    alone.read(a_book(), a_second())
    alone.tell_state()
    page.wait_for_selector(".nights.many")
    assert [row["name"] for row in moons(page)] == ["One", "Two", "Three"] and page.locator(".main").inner_text() == GO_ON


def test_the_way_back_says_nothing_of_a_later_night_than_the_one_that_is_not_here(alone, opens):  # noqa: F811
    stands(alone, lambda first, last: last)
    said = everything(opens(wait=".phone.home"))
    assert set(re.findall(r"Milestone (\w+)", said)) == {"One", "Two", "Three"} and "lighthouse" not in said
