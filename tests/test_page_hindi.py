"""Hindi on the page of somebody who reads alone, where it is offered beside English and Kannada: a phone set to it begins in it, and no press leads to a place in which it is not spoken."""

import json
import re

import pytest

from tests.page_alone_browser import alone, browser, everything, has, opens, tap  # noqa: F401
from tests.page_alone_screens import bring
from tests.page_alone_texts import LINE, a_book
from tests.page_browser import LOW, settle
from tests.page_hindi import foreign
from tests.page_ink import CUT
from tests.phone import words_in

pytestmark = pytest.mark.browser

ORDER = "[...document.querySelectorAll('[data-press=language]')].map((one) => one.dataset.value)"
AT_THE_FOOT = "[...document.querySelectorAll('.tabs button')].map((one) => one.dataset.press)"
A_CLUB = f"localStorage.setItem('club:abc', {json.dumps(json.dumps({'secret': 's3cret', 'way': 'apart', 'name': 'रविवार के पाठक', 'wrote': False}))}); localStorage.setItem('last-club', 'abc');"
HINDI = "hi-IN"


@pytest.fixture
def offers(alone):  # noqa: F811
    """offers(everywhere): the server that offers Hindi, also in the clubs or for whoever reads alone only."""

    def offer(everywhere):
        alone.speaks("hi", everywhere)
        alone.read(a_book())
        return alone

    return offer


def test_a_phone_set_to_hindi_begins_in_it_where_it_is_offered_and_in_english_where_it_is_not(offers, opens):  # noqa: F811
    page = opens(locale=HINDI)
    assert page.evaluate("document.documentElement.lang") == "en" and page.evaluate(ORDER) == ["en", "kn"]
    offers(False)
    page = opens(locale=HINDI)
    assert page.evaluate("document.documentElement.lang") == "hi" and foreign(everything(page), "hi") == []


def test_the_three_languages_do_not_change_places_when_the_server_says_them_in_an_order_of_its_own(offers, opens):  # noqa: F811
    server = offers(False)
    page = opens(locale=HINDI)
    assert server.state()["languages"] == ["en", "hi", "kn"] and page.evaluate(ORDER) == ["en", "kn", "hi"]
    tap(page, "language", "kn")
    page.wait_for_function("document.documentElement.lang === 'kn'")
    assert page.evaluate(ORDER) == ["en", "kn", "hi"]


def test_where_the_clubs_do_not_speak_it_nothing_on_a_page_in_hindi_leads_to_them(offers, opens):  # noqa: F811
    offers(False)
    page = opens(locale=HINDI)
    settle(page)
    assert page.evaluate(AT_THE_FOOT) == ["book", "shelf", "cards"] and not has(page, "club")
    others = words_in("hi")["back"]["with_others"]
    assert not any(one in everything(page) for one in (*others, words_in("hi")["cards"]["tab_club"]))
    tap(page, "language", "kn")
    page.wait_for_function("document.documentElement.lang === 'kn'")
    assert page.evaluate(AT_THE_FOOT) == ["book", "shelf", "cards", "club"] and page.locator(".with-others").count() == 1, "whoever reads Kannada has them as ever"


@pytest.mark.parametrize("everywhere", [False, True])
def test_the_way_to_her_own_club_stands_there_only_where_it_speaks_hindi(offers, opens, everywhere):  # noqa: F811
    offers(everywhere).be("hi", line=LINE)
    page = opens(locale=HINDI, script=A_CLUB)
    page.locator('[data-press="go_on"]').wait_for()
    assert has(page, "to_her_club") is everywhere and ("club" in page.evaluate(AT_THE_FOOT)) is everywhere


def test_no_letter_in_hindi_is_fetched_for_whoever_reads_english_or_kannada(alone, opens):  # noqa: F811
    asked = []
    page = opens(locale="kn-IN")
    page.context.on("request", lambda request: asked.append(request.url))
    page.reload()
    settle(page)
    assert not [address for address in asked if re.search("devanagari", address.split("/s/")[-1]) and "gstatic" in address], asked


@pytest.mark.parametrize("name", ["answered_aloud", "not_yet", "asked_on_the_page", "asked_on_the_page_not_yet", "a_long_answer_on_the_page", "a_long_answer_aloud"])
def test_no_sign_over_a_letter_is_cut_where_the_words_of_an_answer_scroll(name, alone, opens):  # noqa: F811
    assert bring(name, alone, "hi", opens, size=LOW).evaluate(CUT) == []
