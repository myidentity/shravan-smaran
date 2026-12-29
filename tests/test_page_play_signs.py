"""A play sign stands only on a press after which something is heard. Every screen is gone through, for whoever listens and for whoever reads by eye: each press that wears the sign is found, and each of them is pressed
once. The lamps on the covers of the shelf say which books can be read here; they are left out."""

import pytest

from tests import page_alone_screens, page_back_screens
from tests.page_alone_browser import asks_aloud, alone, browser, has, opens, tap  # noqa: F401
from tests.page_browser import until, wait_for
from tests.page_cards_server import NIGHT
from tests.page_server import FIRST, a_night
from tests.phone import words_in

pytestmark = pytest.mark.browser
SIGNED = """() => { const play = "M8 5.500 18.500 12 8 18.500z";
  return [...document.querySelectorAll("button")].filter((one) => [...one.querySelectorAll("path")].some((path) => path.getAttribute("d") === play && !path.closest(".lamp-on"))).map((one) => one.dataset.press); }"""
PLAYS = {"go_on", "listen", "begin"}  # by ear, at "/"; "begin" where she is asked how, and there only the press that reads to her wears it
WATCHED = "window.heardAfter = 0; const real = HTMLMediaElement.prototype.play; HTMLMediaElement.prototype.play = function () { window.heardAfter++; return real.call(this); };"


def signed(page):
    return page.evaluate(SIGNED)


def whose_way_is(server, way):
    """Every screen is brought for somebody who reads in this way, whatever it was made for."""
    be = server.be
    server.be = lambda *what, **how: be(*what, **(how | {"way": way}))


ALONE = list(page_alone_screens.SCREENS)


@pytest.mark.parametrize("name", ALONE)
def test_on_every_screen_of_the_book_only_what_plays_wears_the_sign(alone, opens, name):  # noqa: F811
    page = page_alone_screens.bring(name, alone, "en", opens)
    way = alone.you and alone.you["way"]
    found = signed(page)
    assert set(found) <= PLAYS, found
    if way == "eye" and "begin" not in found:
        assert found == [], f"{name}: it is read by eye, and nothing plays"


@pytest.mark.parametrize("name", list(page_back_screens.SCREENS))
@pytest.mark.parametrize("way", ["ear", "eye"])
def test_on_the_first_screen_too(alone, opens, name, way):  # noqa: F811
    whose_way_is(alone, way)
    found = signed(page_back_screens.bring(name, alone, "en", opens))
    assert set(found) <= ({"begin"} if name in page_back_screens.NOT_BEGUN else {"go_on"} if way == "ear" else set()), found


# Each of them, pressed


@pytest.mark.parametrize("book", ["inside", "two waits", "half way in two"])
def test_what_wears_it_is_heard_and_for_who_reads_by_eye_the_text_opens(alone, opens, book):  # noqa: F811
    for way in ("ear", "eye"):
        alone.read(a_night())
        how = {"inside": {"line": FIRST + 5}, "two waits": {"line": FIRST + 29}, "half way in two": {"line": FIRST + 5, "furthest": FIRST + 36, "finished": False}}[book]
        alone.be(way=way, **how).hold(*NIGHT, due=3) if book != "inside" else alone.be(way=way, **how)
        page = opens(script=WATCHED)
        main = page.locator('.wall .main[data-press="go_on"]')
        word = words_in("en")["alone"]["and_then"] if way == "ear" else words_in("en")["letters"]["read_on"]
        assert main.inner_text() == (word if book == "inside" else "Go on to Milestone Two")
        assert bool(signed(page)) == (way == "ear")
        tap(page, "go_on")
        if way == "ear":
            until(page, "!book().paused")
        else:
            page.wait_for_selector(".page")
            page.wait_for_timeout(300)
            assert page.evaluate("window.heardAfter") == 0


@pytest.mark.parametrize("code", ["en", "kn"])
def test_under_an_answer_by_eye_it_leads_back_to_the_text_with_her_line_in_sight(alone, opens, code):  # noqa: F811
    alone.be(code, line=FIRST + 12, way="eye")
    page = opens()
    tap(page, "go_on")
    page.wait_for_selector(".page")
    page.wait_for_timeout(1300)
    line = alone.you["line"]
    tap(page, "ask")
    tap(page, "type")
    page.locator("textarea").fill("?!")
    tap(page, "send")
    page.wait_for_selector(".quoted")
    back = page.locator('.wall [data-press="go_on"]')
    assert back.inner_text() == words_in(code)["alone"]["back_to_text"] and signed(page) == []
    tap(page, "go_on")
    page.wait_for_selector(".wall [data-press=ask]")
    page.wait_for_timeout(200)
    box = page.locator(f'[data-line="{line}"]').bounding_box()
    assert 0 < box["y"] and box["y"] + box["height"] <= page.locator(".wall").bounding_box()["y"]
    assert page.evaluate("sounds.every((sound) => sound.paused)")


@pytest.mark.parametrize("asks", ["in writing", "aloud"])
def test_under_an_answer_after_the_last_line_it_leads_back_to_the_end(alone, opens, asks):  # noqa: F811
    alone.read(a_night(lines=8), None)
    alone.be(line=alone.last, finished=False)
    page = opens()
    tap(page, "go_on")
    page.wait_for_selector(".phone.the-end")
    page.evaluate("answer => (phone.answer = answer)", "no" if asks == "in writing" else "yes")
    asks_aloud(page, opens=asks == "aloud")
    if asks == "in writing":
        page.mouse.up()
        page.locator("textarea").fill("Who?")
        tap(page, "send")
    else:
        until(page, "window.call?.room")
        page.evaluate("call.join('svaram')")
        until(page, "call.published.length > 0")
        for one in ({"t": "thinking", "q": 7, "text": "Who?"}, {"t": "answer", "q": 7, "text": "Nobody.", "kind": "answer"}, {"t": "spoken", "q": 7}):
            page.evaluate("message => call.svaram(message)", {"ask": alone.asks, **one})
    page.wait_for_selector(".quoted")
    page.mouse.up()
    assert page.locator('.wall [data-press="go_on"]').inner_text() == "Back" and signed(page) == []
    tap(page, "go_on")
    page.wait_for_selector(".phone.the-end")
    assert page.evaluate("book().paused")
    wait_for(page, lambda: alone.you["place"] == "ended")  # else no card and no picture of it could be asked for from there
    assert page.evaluate("phone.tracks.every((track) => track.readyState === 'ended')")
