"""The door of a club that anybody may find, for whoever is nobody there yet: the club leads, nobody is named, and everybody is told once that anybody may read what is written in it."""

import json

import pytest

from tests.page_hindi import LANGUAGES, speaks_the_language_of_each_test
from tests.page_open_club_server import ABOUT, club  # noqa: F401
from tests.page_together_browser import browser, live, phone, press, until, words  # noqa: F401
from tests.phone import words_in

pytestmark = pytest.mark.browser
CODES = pytest.mark.parametrize("code", LANGUAGES)
in_its_language = speaks_the_language_of_each_test("club")


def seen(page):
    return " ".join(words(page).split())


def off(page):
    return page.locator('button[data-press="be"]').get_attribute("aria-disabled") == "true"


@CODES
@pytest.mark.parametrize("door", ["open", "off", "ours"])
def test_the_club_leads_and_nobody_is_named(club, phone, code, door):  # noqa: F811
    club.at_its_door(door, about=ABOUT[code])
    page, say = phone(locale=f"{code}-IN"), words_in(code)
    assert page.locator("h1").inner_text() == "Late readers"
    shown = seen(page)
    assert say["clubs"]["anybody_reads"] in shown and ABOUT[code] in shown and say["starting"]["who_are_you"] in shown
    assert (say["clubs"]["by_us"] in shown) == (door == "ours")
    assert "Rajesh" not in shown and page.locator("[data-press=i_am], [data-press=somebody_else]").count() == 0


@CODES
def test_with_a_name_of_their_own_they_come_in(club, phone, code):  # noqa: F811
    page = phone(locale=f"{code}-IN") if club.at_its_door() else None
    live(page)
    assert off(page), "a first name is asked for"
    press(page, "another_figure")
    page.fill("#name", "Farida")
    assert not off(page)
    press(page, "be")
    page.wait_for_selector("main.our-club")
    said = club.said("be")[0]
    assert (said["name"], said["colour"], said["code"]) == ("Farida", 5, code) and "who" not in said and "own" not in said


@pytest.mark.parametrize("which", [0, 1], ids=["the arrow", "in words"])
@pytest.mark.parametrize("door", ["open", "shut"])
def test_two_ways_lead_back_to_the_clubs(club, phone, door, which):  # noqa: F811
    club.at_its_door(door)
    page = phone(wait="main:not(.awaited)")
    live(page)
    assert page.locator("[data-press=back_to_clubs]").count() == 2
    page.locator("[data-press=back_to_clubs]").nth(which).click()
    until(page, "location.pathname === '/club'")


@CODES
def test_where_nobody_new_comes_in_there_is_nothing_to_type(club, phone, code):  # noqa: F811
    club.at_its_door("shut")
    page = phone(locale=f"{code}-IN", wait="main:not(.awaited)")
    assert " ".join(page.locator("h1").inner_text().split()) == words_in(code)["open_club"]["door_shut"]
    assert page.locator("input, [data-press=be]").count() == 0 and "Rajesh" not in seen(page)


def test_it_is_shut_while_somebody_stands_there(club, phone):  # noqa: F811
    club.at_its_door()
    page = phone()
    page.fill("#name", "Farida")
    club.tell_state(way_in="shut")
    page.wait_for_selector("input", state="detached")
    assert words_in("en")["open_club"]["door_shut"] in seen(page)


def test_a_press_that_comes_too_late_says_so_too(club, phone):  # noqa: F811
    club.at_its_door()
    club.whys["be"] = "shut"
    page = phone()
    live(page)
    page.fill("#name", "Farida")
    press(page, "be")
    page.wait_for_selector("input", state="detached")
    assert words_in("en")["open_club"]["door_shut"] in seen(page)


def test_whoever_reads_here_already_is_asked_first_whether_that_was_them(club, phone):  # noqa: F811
    club.at_its_door()
    page = phone()
    page.evaluate("localStorage.setItem('club:/', JSON.stringify({ secret: 'hers' }))")
    page.reload()
    page.wait_for_selector("[data-press=it_was_me]")
    live(page)
    press(page, "it_was_me")
    page.wait_for_selector("#name")
    page.fill("#name", "Farida")
    live(page)
    press(page, "be")
    page.wait_for_selector("main.our-club")
    assert club.said("be")[0]["own"] == "hers"


def test_a_name_in_other_letters_than_the_page_has_is_shown_as_it_was_written(club, phone):  # noqa: F811
    club.at_its_door("open", name="ಕನ್ನಡ ಓದುಗರು", about="ಕನ್ನಡದಲ್ಲಿ ಓದುತ್ತೇವೆ, ಕನ್ನಡದಲ್ಲೇ ಬರೆಯುತ್ತೇವೆ.")  # started by somebody, who called it as one of the app's own is called
    page = phone()
    name = page.locator("h1 .club-name")
    assert name.inner_text() == "ಕನ್ನಡ ಓದುಗರು" and name.get_attribute("lang") == "kn" and name.is_visible()
    assert page.locator(".crown [lang=kn]", has_text="ಓದುತ್ತೇವೆ").is_visible()


def test_by_invitation_the_door_is_the_one_it_always_was(club, phone):  # noqa: F811
    club.at_its_door("invited")
    club.door["names"] = [{"id": 5, "name": "Meera", "colour": 1, "taken": False}]
    page = phone(wait="main:not(.awaited)")
    assert "Rajesh would like to read a book with you." in seen(page) and page.locator("[data-press=i_am]").count() == 1
    assert page.locator("[data-press=back_to_clubs]").count() == 0 and words_in("en")["clubs"]["anybody_reads"] not in seen(page)


# A name that says where somebody is to be found


@CODES
def test_a_name_that_cannot_stand_there_is_said_not_to_and_stays_in_the_field(club, phone, code):  # noqa: F811
    club.at_its_door("open")
    club.whys["be"] = "words"
    page = phone(locale=f"{code}-IN", wait="main.open-door")
    live(page)
    page.fill("#name", "98860 12345")
    press(page, "be")
    page.wait_for_selector(".notice:not(:empty)")
    assert page.locator(".notice").inner_text() == words_in(code)["open_club"]["cannot_stand"] and page.input_value("#name") == "98860 12345"
    del club.whys["be"]
    page.fill("#name", "Farida")
    page.wait_for_timeout(850)
    press(page, "be")
    page.wait_for_selector("main.our-club")
    assert [said["name"] for said in club.said("be")] == ["98860 12345", "Farida"]


# Where nobody has started it


@CODES
@pytest.mark.parametrize("kind", ["letters", "together", "apart"])
def test_the_page_of_a_club_without_anybody_who_started_it_breaks_nowhere(club, phone, code, kind):  # noqa: F811
    club.on_its_page(code, "ours", started=False, kind=kind)
    page = phone(locale=f"{code}-IN", wait="main.our-club")
    shown = seen(page)
    assert "Rajesh chooses" not in shown and "null" not in shown and "undefined" not in shown
    assert page.locator(".its-door, [data-press=who], [data-press=invite], [data-press=when]").count() == 0


@CODES
@pytest.mark.parametrize(("mine", "has_written"), [("not_begun", False), ("finished", True)])
def test_whoever_is_the_only_one_in_a_club_that_nobody_started_is_told_so(club, phone, code, mine, has_written):  # noqa: F811
    """Else "write to each other", and "they read it", would be said of people who are not there."""
    club.on_its_page(code, "ours", started=False)
    others = club.page["people"]
    club.page = {**club.page, "people": [], "mine": mine}
    if has_written:
        club.has(0, "x", code, you=True)
    page = phone(locale=f"{code}-IN", wait="main.our-club")
    said = words_in(code)
    alone = said["open_club"]["only_you_are_in"]
    assert alone in seen(page) and said["letters"]["only_you"][1] not in seen(page)
    club.page = {**club.page, "people": others}
    club.tell_state()
    until(page, f"!document.body.innerText.replace(/\\s+/g, ' ').includes({json.dumps(alone)})")  # somebody has come


def test_somebody_who_was_there_and_has_no_name_finds_the_way_in_without_an_inviter(club, phone):  # noqa: F811
    club.at_its_door("ours", kind="together").be("en", name="")
    page = phone(wait="main.door")
    assert "Late readers" in seen(page) and "null" not in json.dumps(seen(page))


