"""The door of a friend: who invites, "Who are you?", a figure of one's own, and the two things that this phone may know already."""

import json

import pytest

from tests.page_server import LINK
from tests.page_together_browser import browser, club, live, phone, press, until, wait_for, words  # noqa: F401
from tests.phone import words_in

pytestmark = pytest.mark.browser
NAMES = [{"id": 5, "name": "Meera", "colour": 1, "taken": False}, {"id": 6, "name": "Rajesh", "colour": 2, "taken": True}, {"id": 7, "name": "Nikhil", "colour": 3, "taken": False}]


@pytest.fixture
def door(club, phone):  # noqa: F811
    """A phone at the door of a club that Asha has started. `kept`: what this browser holds, by the place of it."""
    club.inviter, club.name = {"id": 1, "name": "Asha", "colour": 0}, "Sunday readers"
    club.door = {"names": NAMES, "free": [4, 5, 6, 7, 8, 9, 10, 11], "full": False}

    def opened(kept=None, last=None, **how):
        page = phone(**how)
        if kept is not None:
            page.evaluate("(kept) => Object.entries(kept).forEach(([place, held]) => localStorage.setItem(`club:${place}`, JSON.stringify(held)))", kept)
            if last:
                page.evaluate("(last) => localStorage.setItem('last-club', last)", last)
            page.reload()
            page.wait_for_selector("button")
        live(page)
        return page

    return opened


def seen(page):
    """Everything on the screen, on one row."""
    return " ".join(words(page).split())


def person(page, name):
    return page.locator('button[data-press="i_am"]', has_text=name)


def held(page, place):
    return json.loads(page.evaluate("(place) => localStorage.getItem(`club:${place}`)", place) or "{}")


def is_in(page):
    """They are somebody of the club now, and the page has kept what it has to keep."""
    page.wait_for_selector("main.our-club")
    page.wait_for_function("(link) => JSON.parse(localStorage.getItem(`club:${link}`) ?? '{}').been", arg=LINK)


def off(page):
    return page.locator('button[data-press="be"]').get_attribute("aria-disabled") == "true"


def test_it_says_who_invites_to_what_and_when_and_asks_one_thing(club, door):
    club.hour = {"meeting": False, "days": 2, "weekday": 6, "of_day": 20, "minute": 0, "left_ms": 9_000_000}
    page = door()
    said = seen(page)
    for sentence in ("Asha would like to read a book with you.", "A boy and his mother, in a village in India.", "Sunday at 8 pm", "Who are you?", "Milestone One, read to you in 1 minute."):
        assert sentence in said, sentence
    assert page.locator('button[data-press="i_am"]').all_inner_texts() == ["Meera", "Nikhil"]
    assert page.locator(".taken").inner_text().split("\n") == ["Rajesh", "is in already"] and page.locator(".taken").evaluate("(node) => node.tagName") == "P"
    assert page.locator("#name").count() == 0 and off(page)


def test_whoever_presses_a_name_comes_in_under_it_and_with_its_figure(club, door):
    page = door()
    page.locator('button[data-press="be"]').evaluate("(node) => node.click()")
    assert club.said("be") == [], "it waits until one is chosen"
    person(page, "Meera").click()
    assert person(page, "Meera").get_attribute("aria-pressed") == "true" and not off(page)
    person(page, "Nikhil").click()
    assert [one.get_attribute("aria-pressed") for one in page.locator('button[data-press="i_am"]').all()] == ["false", "true"]
    press(page, "be")
    wait_for(page, lambda: club.you)
    assert [{key: value for key, value in club.said("be")[0].items() if key != "n"}] == [{"t": "be", "code": "en", "who": 7}]
    assert (club.you["name"], club.you["colour"]) == ("Nikhil", 3)
    is_in(page)
    assert held(page, LINK)["secret"] == held(page, "/")["secret"] == "s3cret", "at her own book she is the same one"
    assert (held(page, LINK)["name"], held(page, LINK)["colour"]) == ("Sunday readers", 3), "for the door of another club"


def test_a_name_that_somebody_takes_meanwhile_is_let_go_and_said(club, door):
    page = door()
    person(page, "Meera").click()
    club.tell_state(door={**club.door, "names": [{**NAMES[0], "taken": True}, *NAMES[1:]]})
    page.wait_for_selector("text=That name is in already. Choose again.")
    assert off(page) and page.locator('button[data-press="i_am"]').all_inner_texts() == ["Nikhil"]
    person(page, "Nikhil").click()
    assert "Choose again" not in words(page) and not off(page)


def test_of_two_who_press_at_once_the_other_is_told_and_chooses_again(club, door):
    page = door()
    person(page, "Meera").click()
    club.door = {**club.door, "names": [{**NAMES[0], "taken": True}, *NAMES[1:]]}
    club.whys["be"] = "taken"
    press(page, "be")
    page.wait_for_selector("text=That name is in already. Choose again.")
    club.whys.clear()
    person(page, "Nikhil").click()
    live(page)
    press(page, "be")
    wait_for(page, lambda: club.you and club.you["name"] == "Nikhil")


def test_somebody_else_gives_a_first_name_and_has_the_next_free_figure(club, door):
    page = door()
    person(page, "Meera").click()
    press(page, "somebody_else")
    page.wait_for_selector("#name")
    assert page.evaluate("document.activeElement.id") == "name" and off(page)
    live(page)
    for _ in range(2):
        press(page, "another_figure")
    page.fill("#name", " Anu ")
    assert not off(page)
    page.keyboard.press("Enter")
    wait_for(page, lambda: club.you)
    said = club.said("be")[0]
    assert (said["name"], said["colour"], "who" in said) == ("Anu", 6, False)


def test_back_from_somebody_else_leads_to_the_names_and_what_was_typed_stays(club, door):
    page = door()
    press(page, "somebody_else")
    page.fill("#name", "Anu")
    live(page)
    press(page, "to_names")
    page.wait_for_selector('button[data-press="i_am"]')
    assert off(page), "nobody is chosen"
    live(page)
    press(page, "somebody_else")
    assert page.input_value("#name") == "Anu"


def test_a_figure_that_is_taken_while_they_type_becomes_the_next_free_one(club, door):
    page = door()
    press(page, "somebody_else")
    page.fill("#name", "Anu")
    club.tell_state(door={**club.door, "free": [5, 6]})
    wait_for(page, lambda: page.evaluate("document.querySelector('.lean').innerHTML.includes('--figure-5')"))
    live(page)
    for expected in (6, 5):
        press(page, "another_figure")
        assert page.evaluate(f"document.querySelector('.lean').innerHTML.includes('--figure-{expected}')")
    press(page, "be")
    wait_for(page, lambda: club.said("be"))
    assert club.said("be")[0]["colour"] == 5


def test_when_twelve_places_are_given_there_is_no_somebody_else(club, door):
    club.door = {**club.door, "full": True}
    assert door().locator('[data-press="somebody_else"]').count() == 0


def test_whoever_has_no_place_any_more_reads_that_the_club_is_full(club, door):
    page = door()
    press(page, "somebody_else")
    page.fill("#name", "Anu")
    club.whys["be"] = "full"
    live(page)
    press(page, "be")
    page.wait_for_selector("text=This club is full.")


# Who has read alone on this phone

HERS = {"/": {"secret": "her-secret"}}


@pytest.mark.parametrize(("answer", "own"), [("it_was_me", "her-secret"), ("i_am_new", None)])
def test_a_phone_on_which_somebody_has_read_alone_asks_first_and_once_who_that_was(club, door, answer, own):
    page = door(kept=HERS)
    assert "Were you reading here before?" in seen(page) and page.locator('button[data-press="i_am"]').count() == 0
    assert all("her-secret" not in json.dumps(message) for message in club.heard), "the door asks before it sends anything"
    press(page, answer)
    person(page, "Meera").click()
    live(page)
    press(page, "be")
    wait_for(page, lambda: club.you)
    assert club.said("be")[0].get("own") == own
    is_in(page)
    if own:
        assert held(page, LINK)["secret"] == held(page, "/")["secret"] == own, "she is one person on two roads"
    else:
        assert held(page, LINK)["secret"] == "s3cret" and held(page, "/")["secret"] == "her-secret", "what the other one reads here stays hers"


def test_a_phone_on_which_nobody_has_read_asks_nothing_of_it(club, door):
    assert "reading here before" not in seen(door())


def test_a_secret_that_the_server_does_not_know_any_more_is_let_go_for_the_new_one(club, door):
    club.knows_own = False
    page = door(kept=HERS)
    press(page, "it_was_me")
    person(page, "Meera").click()
    live(page)
    press(page, "be")
    is_in(page)
    assert held(page, LINK)["secret"] == held(page, "/")["secret"] == "s3cret"


# This phone is in another club


def test_who_is_in_another_club_reads_so_without_a_press_and_one_press_leads_there(club, door):
    page = door(kept={"other": {"secret": "x", "name": "Well readers"}, **HERS}, last="other")
    assert "You are in “Well readers” already." in seen(page)
    assert page.locator("#app button.main").inner_text() == "To Well readers"
    assert page.locator('[data-press="be"], [data-press="i_am"], #name').count() == 0
    press(page, "to_the_club")
    until(page, "location.pathname === '/c/other'")


def test_one_of_the_apps_own_is_called_as_this_page_would_call_it(club, door):
    """The phone keeps which one it is, for she may have read in another language there."""
    page = door(kept={"other": {"secret": "x", "name": "ಅಮ್ಮಂದಿರು ಮತ್ತು ಮಕ್ಕಳು", "ours": "mothers"}, **HERS}, last="other")
    assert "You are in “Mothers and children” already." in seen(page) and "ಅಮ್ಮಂದಿರು" not in seen(page)


def test_a_club_from_before_whose_name_nobody_kept_is_said_without_it(club, door):
    page = door(kept={"other": {"secret": "x"}})
    assert "You are in a club already." in seen(page) and "undefined" not in words(page)
    assert page.locator("#app button.main").inner_text() == "To our club"


def test_a_club_that_is_no_more_holds_nobody_back(club, door):
    """Its address opens nothing: this phone forgets it, and the next invitation opens."""
    club.say_first = {"t": "no_club"}
    page = door(kept={LINK: {"secret": "x", "name": "Gone"}, "/": {"secret": "her-secret"}})
    page.wait_for_selector("text=No club has this address.")
    assert held(page, LINK) == {} and held(page, "/") == {"secret": "her-secret"}


@pytest.mark.parametrize("code", ["en", "kn"])
def test_it_is_said_in_the_readers_language_alone(club, door, code):
    page = door(locale=f"{code}-IN")
    sentence = words_in(code)["starting"]["would_like"].format(name="Asha")
    assert sentence in seen(page) and page.evaluate("document.documentElement.lang") == code
    person(page, "Meera").click()
    press(page, "be")
    wait_for(page, lambda: club.said("be"))
    assert club.said("be")[0]["code"] == code
