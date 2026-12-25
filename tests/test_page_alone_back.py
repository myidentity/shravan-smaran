"""Coming back: the last two lines, the way she used last, and a page that is opened again."""

import pytest

from tests.page_alone_browser import alone, browser, has, opens, seen, tap  # noqa: F401
from tests.page_browser import until, wait_for
from tests.page_server import FIRST, a_night

pytestmark = pytest.mark.browser


def test_where_were_we_shows_the_last_two_lines_she_had_reached(alone, opens):
    texts = {"en": {FIRST + k: f"Sentence {k}." for k in range(30)}, "kn": {FIRST + k: f"ವಾಕ್ಯ {k}." for k in range(30)}}
    alone.read(a_night(texts=texts))
    alone.be(line=FIRST + 8, furthest=FIRST + 12)
    page = opens()
    page.wait_for_selector("text=Where were we?")
    assert page.locator(".own-words").all_inner_texts() == ["Sentence 7.", "Sentence 8."]
    tap(page, "language", "kn")
    page.wait_for_selector("text=ವಾಕ್ಯ 8.")
    assert page.locator(".own-words").all_inner_texts() == ["ವಾಕ್ಯ 7.", "ವಾಕ್ಯ 8."]
    wait_for(page, lambda: alone.you["language"] == "kn")
    assert (alone.you["line"], alone.you["furthest"]) == (FIRST + 8, FIRST + 12)


@pytest.mark.parametrize(("phone", "code"), [("kn-IN", "kn"), ("en-US", "en"), ("fr-FR", "en")])
def test_the_phones_own_language_comes_first_and_can_be_changed_before_anything(alone, opens, phone, code):
    page = opens(locale=phone)
    assert page.evaluate("document.documentElement.lang") == code
    other = {"en": "kn", "kn": "en"}[code]
    tap(page, "language", other)
    until(page, f"document.documentElement.lang === '{other}'")
    assert alone.said("language") == [] and alone.made == 0  # nobody is made by it
    tap(page, "begin", "eye")
    wait_for(page, lambda: alone.you and alone.you["language"] == other)


def test_whoever_has_reached_nothing_sees_no_where_were_we(alone, opens):
    alone.be(line=FIRST, furthest=FIRST - 1)
    page = opens()
    page.wait_for_selector("text=Read it to me")
    assert page.locator("text=Where were we?").count() == 0
    tap(page, "begin", "eye")
    wait_for(page, lambda: alone.you["place"] == "text")
    assert alone.made == 0


@pytest.mark.parametrize(("way", "place", "other"), [("ear", "reading", "read"), ("eye", "text", "listen_on")])
def test_it_offers_the_way_she_used_last_and_the_other_beside_it(alone, opens, way, place, other):
    alone.be(line=FIRST + 5, way=way)
    page = opens()
    page.wait_for_selector("text=Where were we?")
    assert has(page, other) and has(page, "restart")
    tap(page, "go_on")
    wait_for(page, lambda: alone.you["place"] == place)
    if way == "ear":
        until(page, "!book().paused && book().currentTime >= 5")
    else:
        assert seen(page)[0] == FIRST + 5


def test_a_page_opened_again_goes_on_where_she_was(alone, opens):
    page = opens()
    tap(page, "begin", "ear")
    wait_for(page, lambda: alone.you["line"] >= FIRST + 3)
    page.reload()
    page.wait_for_selector("text=Where were we?")
    assert alone.you["place"] == "door" and page.evaluate("sounds.every((sound) => sound.paused)")
    line = alone.you["line"]
    tap(page, "go_on")
    until(page, f"!book().paused && book().currentTime >= {line - FIRST}")
    assert alone.made == 1
