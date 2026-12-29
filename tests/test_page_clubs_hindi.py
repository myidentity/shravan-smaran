"""Hindi where it is spoken in the clubs that write and neither in a talk nor at the open evening: on the page of `/club` nothing leads to one of those, and nothing speaks of one. Whoever reads English or
Kannada finds there what they have always found."""

import pytest

from tests.page_alone_browser import everything
from tests.page_browser import opener, settle
from tests.page_clubs_browser import browser, clubs, names, opens, opens_the_sheet, says, tap, word  # noqa: F401
from tests.page_clubs_screens import longest
from tests.page_clubs_server import A_SUNDAY, LINK, OWN, SUNDAY, THE_APPS
from tests.page_hindi import foreign
from tests.page_letters_screens import MOTHER, SHY, _open, at_the_page, theirs
from tests.page_letters_server import LettersServer
from tests.page_together_browser import NAMES
from tests.page_together_screens import bring as of_a_club

pytestmark = pytest.mark.browser
MEETS = ["together", "apart"]
HERS = "localStorage.setItem('club:abc', JSON.stringify({ secret: 's3cret' })); localStorage.setItem('club:/', JSON.stringify({ secret: 's3cret' })); localStorage.setItem('last-club', 'abc');"


@pytest.fixture
def only_who_write(clubs):  # noqa: F811
    clubs.speaks("hi", ["clubs"])
    return clubs.stands([longest("kn"), A_SUNDAY, *THE_APPS])


def of_an_evening(code):
    """What a page may say of an evening or of a talk: whole sentences and the words of presses."""
    evening, ways, first = (word(code, *key) for key in (("title", "evening"), ("ways", "starting"), ("first", "starting")))
    return [evening, word(code, "join", "evening"), word(code, "about", "evening"), *word(code, "not_real", "evening"), *(ways[kind][0] for kind in MEETS), *first.values()]


def test_the_shelf_has_no_evening_and_no_club_that_meets(only_who_write, opens):  # noqa: F811
    page = opens("hi")
    assert sorted(names(page)) == sorted(word("hi", f"ours.{own['ours']}.name") for own in THE_APPS)
    assert page.locator(".the-evening, .puppet, [data-press=join_now]").count() == 0
    said = everything(page)
    assert [one for one in of_an_evening("hi") if one in said] == [] and foreign(said, "hi") == []


@pytest.mark.parametrize("code", ["en", "kn"])
def test_whoever_reads_another_language_has_all_of_it_beside_them(only_who_write, opens, code):  # noqa: F811
    page = opens(code)
    assert len(names(page)) == 2 + len(THE_APPS) and page.locator("[data-press=join_now]").count() == 1


def test_where_the_evening_and_the_talks_speak_it_they_stand_there_in_hindi_too(clubs, opens):  # noqa: F811
    clubs.speaks("hi")
    page = opens("hi")
    assert page.locator("[data-press=join_now]").count() == 1 and len(names(page)) == 2 + len(THE_APPS)


def test_no_asking_brings_a_club_that_meets(only_who_write, opens):  # noqa: F811
    only_who_write.brings = {"how": "found", "clubs": [{"id": SUNDAY, "why": None}, {"id": OWN, "why": None}]}
    page = opens("hi")
    says(page, "कोई भी")
    page.wait_for_selector(".three-of-them")
    assert names(page) == [word("hi", "ours.each.name")]
    only_who_write.brings = {"how": "found", "clubs": [{"id": SUNDAY, "why": None}]}
    tap(page, "whole_shelf")
    says(page, "कोई भी")
    page.wait_for_selector("[data-press=ask_anew]")
    assert word("hi", "nothing")[0] in everything(page)


def test_where_no_club_stands_there_she_can_start_one_and_no_evening_takes_its_place(only_who_write, opens):  # noqa: F811
    only_who_write.stands([A_SUNDAY])
    page = opens("hi", wait="[data-press=start_a_club]")
    assert page.locator(".foot .main").get_attribute("data-press") == "start_a_club" and page.locator(".puppet, .its-club, .mood, .examples").count() == 0
    assert [one for one in of_an_evening("hi") if one in everything(page)] == []


def test_whoever_is_in_a_club_already_is_led_to_it(only_who_write, opens):  # noqa: F811
    only_who_write.stands([])
    only_who_write.visit["club"] = {"name": "रविवार के पाठक", "ours": None}
    page = opens("hi", script=HERS, wait="[data-press=to_her_club]")
    assert page.locator(".foot button").count() == 1 and page.locator("[data-press=start_a_club], .puppet").count() == 0
    said = everything(page).replace("\u00a0", " ")
    assert word("hi", "in_club", "starting", club="रविवार के पाठक") in said and [one for one in of_an_evening("hi") if one in said] == []
    page.route("**/c/abc", lambda route: route.fulfill(body="<title>her club</title>", content_type="text/html"))
    tap(page, "to_her_club")
    page.wait_for_url("**/c/abc")


def test_a_club_that_is_started_in_hindi_is_one_that_writes(only_who_write, opens):  # noqa: F811
    page = opens("hi")
    settle(page)
    tap(page, "start_a_club")
    page.wait_for_selector("[data-press=way]")
    assert [(one.get_attribute("data-value"), one.get_attribute("aria-pressed")) for one in page.locator("[data-press=way]").all()] == [("letters", "true")]
    assert [one for one in of_an_evening("hi") if one in everything(page)] == []
    tap(page, "next")
    page.locator("#her-name").fill("मीरा")
    assert page.locator("[data-press=when]").count() == 0 and [one for one in of_an_evening("hi") if one in everything(page)] == []
    assert foreign(everything(page), "hi") == []


def test_where_no_club_speaks_it_the_evening_is_all_that_stands_there(clubs, opens):  # noqa: F811
    clubs.speaks("hi", ["evenings"])
    page = opens("hi", wait="[data-press=join_now]")
    assert page.locator(".its-club, .mood, [data-press=start_a_club]").count() == 0
    assert foreign(everything(page), "hi") == []


def test_a_club_that_writes_opens_from_the_shelf(only_who_write, opens):  # noqa: F811
    page = opens("hi")
    opens_the_sheet(page, OWN)
    assert foreign(everything(page), "hi") == []
    page.route(f"**/c/{LINK}", lambda route: route.fulfill(body="<title>the club</title>", content_type="text/html"))
    tap(page, "come_along")
    page.wait_for_url(f"**/c/{LINK}")




# A letter between two languages for which the app makes none


def a_letter_in_kannada(club, code):
    at_the_page(club, code)
    theirs(club, 2, SHY, code)
    club.has(0, MOTHER["kn"], "kn")  # as the server tells it: neither put into hers, nor on its way
    return _open


def test_a_letter_in_kannada_stands_there_in_the_writers_own_words_and_nothing_promises_it_in_hindi(browser, tmp_path):  # noqa: F811
    server, opened = LettersServer(tmp_path), []
    try:
        page = of_a_club("a_letter_in_kannada", server, "hi", opener(browser, server, opened), {"a_letter_in_kannada": a_letter_in_kannada})
        letter = page.locator(".letter", has_text=MOTHER["kn"])
        assert letter.locator(".own").inner_text() == MOTHER["kn"] and letter.locator(".own").get_attribute("lang") == "kn" and letter.locator(".own").is_visible()
        said = letter.inner_text()
        assert word("hi", "as_written", "letters", name="Rajesh") in said and word("hi", "in_language.hi", "letters") not in said
        assert foreign(everything(page), "hi", MOTHER["kn"], SHY["en"], *NAMES) == []
    finally:
        for context in opened:
            context.close()
        server.stop()
