"""The nights of the book on her page: which are here, how far she is in each, and what leads from one into the next. What it looks like stands in `test_page_back_*.py`."""

import json

import pytest

from tests.made_night import CALLED
from tests.page_alone_browser import STILL, alone, browser, everything, opens, seen, tap  # noqa: F401
from tests.page_browser import wait_for
from tests.page_cards_server import NIGHT, NIGHT_TWO
from tests.page_server import PAGE, PLAIN, PLAIN_IN_TWO, a_night, the_night_after

pytestmark = pytest.mark.browser
LATER = {"due": 3}
WORDS = {code: json.loads((PAGE / "words" / f"{code}.json").read_text(encoding="utf-8")) for code in ("en", "kn")}


def rows(page):
    """What stands under each moon, and what its press is: [(the words, the press, the number it carries)]."""
    return page.locator(".nights > li").evaluate_all(
        """all => all.map((one) => { const press = one.querySelector("button"); const words = [...one.children].filter((part) => part !== press).map((part) => part.innerText.trim());
          return [words.filter(Boolean).join(", "), press?.dataset.press ?? null, press?.dataset.value ?? null]; })"""
    )


def finished_one(server, code="en", **more):
    return server.be(code, line=server.last, **more).hold(*NIGHT, **LATER)


def two(server):
    """(first, last) of Night Two."""
    night = server.book.numbered(2)
    return night.first, night.last


def asked_for(server):
    return {number for number, _ in server.nights_asked}


def test_who_has_finished_night_one_finds_night_two_with_its_name_and_its_minutes_and_the_main_press_goes_on_to_it(alone, opens):  # noqa: F811
    alone.read(a_night(), the_night_after(a_night(), seconds=540))
    finished_one(alone)
    page = opens(wait=".phone.home")
    assert page.locator(".phone h1").inner_text() == "You reached Milestone One."
    assert rows(page) == [
        ["One, The banyan tree", "restart", None],
        [f"Two, {CALLED['en']}, 9 minutes", "go_on", "2"],
        ["Three, is not here yet", None, None],
    ]
    assert page.locator("button.main").inner_text() == "Go on to Milestone Two" and page.locator("button.main").count() == 1
    assert "share_kept" in page.locator(".wall button").evaluate_all("all => all.map((one) => one.dataset.press)")
    assert asked_for(alone) == {1}, "nothing of Milestone Two is fetched before she opens it"


@pytest.mark.parametrize("furthest", [-1, 0, 9, -2])
def test_whoever_has_not_finished_night_one_hears_nothing_of_night_two(alone, opens, furthest):  # noqa: F811
    """Not begun, at the first line, in the middle, one line before the last."""
    first, last = alone.book.nights[0].first, alone.last
    line = last - 1 if furthest == -2 else first + furthest
    alone.be(line=max(first, line), furthest=line)
    page = opens()
    words = everything(page)
    assert not page.locator(".home").count() and "Milestone Two" not in words and CALLED["en"] not in words and asked_for(alone) == {1}


def test_where_night_two_is_not_here_everything_is_as_with_one_night(alone, opens):  # noqa: F811
    alone.read(a_night(), None)
    finished_one(alone)
    page = opens(wait=".phone.home")
    assert rows(page) == [["One, The banyan tree", "restart", None], ["Two", None, None]] and "This is as far as the book goes here, for now." in page.locator(".wall").inner_text()
    assert page.locator("button.main").inner_text() == "Share what you kept" and not page.locator('[data-press="go_on"]').count()


@pytest.mark.parametrize(("code", "way"), [("en", "ear"), ("kn", "eye")])
def test_begin_leads_into_night_two_by_ear_or_by_eye_as_she_last_had_it(alone, opens, code, way):  # noqa: F811
    first, _ = two(alone)
    finished_one(alone, code, way=way)
    page = opens(wait=".phone.home", locale=f"{code}-IN")
    tap(page, "go_on", 2)
    wait_for(page, lambda: alone.you["place"] == ("reading" if way == "ear" else "text"))
    [asked] = alone.said("go_on")
    assert (asked["way"], asked["night"]) == (way, 2) and alone.said("restart") == [] and alone.you["line"] >= first
    page.get_by_text(PLAIN_IN_TWO[code]).first.wait_for()
    assert PLAIN[code] not in everything(page) and alone.book.nights[0].last < alone.you["line"]
    assert (2, code) in alone.nights_asked
    if way == "ear":
        assert page.evaluate("performance.getEntriesByType('resource').map((one) => new URL(one.name).pathname)").count(f"/sound/2/{code}.m4a") >= 1
        wait_for(page, lambda: alone.you["line"] > first)
    else:
        page.wait_for_timeout(STILL)
        wait_for(page, lambda: alone.you["furthest"] == max(seen(page)))
        assert seen(page)[0] == first


def test_inside_night_two_she_is_asked_where_they_were_with_its_own_sentences_and_minutes(alone, opens):  # noqa: F811
    one = a_night()
    first = one["en"]["last"] + 1
    alone.read(one, the_night_after(one, seconds_a_line=30.0, texts={"en": {first + 3: "The oars were wet.", first + 4: "Nobody spoke.", first + 5: "Far off a bell rang."}}))
    alone.be(line=first + 4, furthest=first + 4)
    page = opens(wait=".in-mid-night")
    words = everything(page)
    assert "The oars were wet." in words and "Nobody spoke." in words and "Far off" not in words
    assert "Milestone Two" in page.locator(".meta").inner_text() and "8 minutes left" in page.locator(".meta").inner_text() and "Milestone One" not in words
    tap(page, "go_on")
    wait_for(page, lambda: alone.you["place"] == "reading")
    assert "night" not in alone.said("go_on")[0] and alone.you["line"] == first + 4


def test_who_has_finished_both_reads_so_and_may_hear_each_once_more(alone, opens):  # noqa: F811
    first, last = two(alone)
    alone.be(line=last).hold(*NIGHT, *NIGHT_TWO, **LATER)
    page = opens(wait=".phone.home")
    assert page.locator(".phone h1").inner_text() == "You reached Milestone Two."
    assert rows(page) == [
        ["One, The banyan tree", "restart", "1"],
        [f"Two, {CALLED['en']}", "restart", None],
        ["Three", None, None],
    ]
    assert page.locator("button.main").inner_text() == "Share what you kept" and "This is as far as the book goes here, for now." in page.locator(".wall").inner_text()
    tap(page, "restart", 1)
    wait_for(page, lambda: alone.you["place"] == "reading")
    assert alone.said("restart")[0]["night"] == 1 and alone.book.nights[0].first <= alone.you["line"] < first and alone.you["furthest"] == last


def test_half_way_in_night_two_and_in_night_one_once_more_each_goes_on_where_it_was(alone, opens):  # noqa: F811
    first, _ = two(alone)
    alone.read(a_night(seconds_a_line=20.0), the_night_after(a_night(), seconds_a_line=30.0))
    alone.be(line=alone.last - 9, furthest=first + 9, finished=False).hold(*NIGHT, **LATER)
    page = opens(wait=".phone.home")
    assert page.locator(".phone h1").inner_text() == "You reached Milestone One."
    one, two_, _ = rows(page)
    assert one == ["One, The banyan tree", "go_on", None] and two_[0].startswith(f"Two, {CALLED['en']}, ") and two_[0].endswith("minutes left") and two_[1:] == ["go_on", "2"]
    tap(page, "go_on", 2)
    wait_for(page, lambda: alone.you["place"] == "reading")
    assert alone.said("go_on")[0]["night"] == 2 and alone.you["line"] == first + 9
    page.wait_for_selector(".sheet p.now")
    page.wait_for_function("!book().paused && book().currentTime > 0")
    assert int(page.locator(".sheet p.now").get_attribute("data-key")) == first + 9 and page.evaluate("book().currentTime") >= alone.second["en"]["starts"][str(first + 9)]


def test_what_she_presses_without_a_line_is_brought_to_the_server_in_the_right_night(alone, opens):  # noqa: F811
    first, _ = two(alone)
    finished_one(alone, way="eye")
    page = opens(wait=".phone.home")
    alone.drop(stay_away=True)
    page.wait_for_timeout(300)
    tap(page, "go_on", 2)
    page.get_by_text(PLAIN_IN_TWO["en"]).first.wait_for()
    page.wait_for_timeout(STILL)
    assert alone.said("go_on") == [] and alone.you["line"] == alone.last
    alone.open = True
    wait_for(page, lambda: alone.you["place"] == "text" and alone.you["line"] == first, 12)
    assert alone.said("go_on")[0]["night"] == 2 and alone.said("restart") == []
    wait_for(page, lambda: alone.you["furthest"] > first, 12)


def test_when_night_two_ends_the_page_says_so_of_night_two(alone, opens):  # noqa: F811
    _, last = two(alone)
    alone.be(line=last - 1)
    page = opens(wait=".in-mid-night")
    tap(page, "go_on")
    page.get_by_text("You reached Milestone Two.").wait_for(timeout=12000)
    tap(page, "leave")
    page.wait_for_selector(".phone.home")
    assert page.locator(".phone h1").inner_text() == "You reached Milestone Two." and alone.you["furthest"] == last


@pytest.mark.parametrize("code", ["en", "kn"])
def test_no_sentence_of_the_apps_own_names_a_night_by_itself(code):
    """Each takes the night it speaks of. The names stand in one list; what the part of Night Two is called comes from the server."""
    said = json.dumps({**WORDS[code], "alone": {**WORDS[code]["alone"], "nights": [], "moons": []}, "svaram": {}, "evening": {}}, ensure_ascii=False)
    assert not [name for name in WORDS[code]["alone"]["nights"] if name in said] and len(WORDS[code]["alone"]["nights"]) == 3
    assert CALLED[code] not in said and "lighthouse" not in said.lower() and "ದೀಪಸ್ತಂಭ" not in said


def test_nothing_of_night_two_is_asked_for_until_she_has_pressed(alone, opens):  # noqa: F811
    finished_one(alone)
    page = opens(wait=".phone.home")
    page.wait_for_timeout(1500)
    assert asked_for(alone) == {1}
    names = page.evaluate("performance.getEntriesByType('resource').map((one) => one.name)")
    assert not [name for name in names if "/2/" in name or "made-up-two" in name]
