"""The way into a club that has no names at its door: a language, a first name, one press, and from there into its room; the inviter's own address; a club that is full
or is none. Where whoever started it has given names: `test_page_door.py`."""

import re

import pytest

from tests.page_together_browser import browser, club, friend, friends, live, phone, press, settle, until, wait_for, words  # noqa: F401

pytestmark = pytest.mark.browser
KN = "button[data-press=language][data-value=kn]"


def heading(page):
    return page.locator("h1").inner_text()


def chosen(page):
    return page.locator("button[data-press=language][aria-pressed=true]").all_inner_texts()


def is_somebody(page, club):
    """The press at the door, and the club's page behind it."""
    live(page)
    press(page, "be")
    page.wait_for_selector("button[data-press=come_in]")
    assert club.you["place"] == "door"


def comes_in(page, club):
    is_somebody(page, club)
    live(page)
    press(page, "come_in")
    page.wait_for_selector("main.gather")


def test_a_guest_gives_a_name_and_is_somebody_of_the_club_with_one_press(club, phone):
    club.people = friends(1)
    page = phone()
    assert "Rajesh would like to read a book with you." in " ".join(heading(page).split())
    page.fill("#name", " Amma ")
    is_somebody(page, club)
    assert (club.you["name"], club.you["language"], club.you["colour"]) == ("Amma", "en", 1) and "Our family book club" in words(page)
    assert [m["t"] for m in club.heard] == ["hello", "be"]
    assert club.heard[0]["fresh"] is True and "secret" not in club.heard[0]


def test_the_phones_own_enter_key_does_the_same(club, phone):
    page = phone()
    page.fill("#name", "Amma")
    live(page)
    page.keyboard.press("Enter")
    page.wait_for_selector("button[data-press=come_in]")
    assert club.you["name"] == "Amma"


def test_whoever_gives_no_name_is_a_guest_and_is_never_asked_again(club, phone):
    page = phone()
    comes_in(page, club)
    assert club.said("be")[0]["name"] == "" and "name" not in club.said("come_in")[0]
    press(page, "leave")
    page.wait_for_selector("main.our-club")
    assert page.locator("#name").count() == 0
    live(page)
    press(page, "come_in")
    page.wait_for_selector("main.gather")
    assert "name" not in club.said("come_in")[1]
    page.reload()
    page.wait_for_selector("main.gather")
    press(page, "leave")
    page.wait_for_selector("main.our-club")
    assert page.locator("#name").count() == 0, "nor by a page that was loaded anew"


def test_who_was_here_finds_the_clubs_page_and_is_asked_nothing(club, phone):
    club.be("en", name="Amma")
    page = phone()
    page.wait_for_selector("main.our-club")
    assert page.locator("#name").count() == 0
    live(page)
    press(page, "come_in")
    page.wait_for_selector("main.gather")
    assert club.said("language") == [] and "name" not in club.said("come_in")[0]


def test_the_inviters_secret_leaves_the_address_and_one_press_leads_in(club, phone):
    page = phone(secret="only-his")
    assert "#" not in page.url
    assert club.said("hello")[0]["inviter"] == "only-his"
    assert heading(page) == "Our family book club" and "invited you" not in words(page), "nobody invites themselves"
    assert page.locator("#name").count() == 0
    live(page)
    press(page, "come_in")
    page.wait_for_selector("main.gather")
    assert club.you["inviter"] and club.you["name"] == "Rajesh" and "name" not in club.said("come_in")[0]


def test_a_browser_that_has_become_somebody_says_so_when_it_comes_again(club, phone):
    page = phone()
    comes_in(page, club)
    page.reload()
    page.wait_for_selector("main.gather")
    assert club.said("hello")[-1]["secret"] == "s3cret"


@pytest.mark.parametrize(("locale", "code", "name"), [("kn-IN", "kn", "ಕನ್ನಡ"), ("en-GB", "en", "English"), ("fr-FR", "en", "English")])
def test_the_phones_own_language_is_chosen_already(club, phone, locale, code, name):
    page = phone(locale=locale)
    assert chosen(page) == [name]
    assert page.evaluate("document.documentElement.lang") == code
    assert club.said("language") == [], "and nobody becomes a person by looking"


def test_another_language_is_one_press_away_and_goes_in_with_them(club, phone):
    page = phone()
    live(page)
    page.locator(KN).click()
    page.wait_for_selector("main:lang(kn)")
    assert chosen(page) == ["ಕನ್ನಡ"]
    is_somebody(page, club)
    assert club.said("be")[0]["code"] == "kn"
    live(page)
    press(page, "come_in")
    page.wait_for_selector("main.gather")
    assert club.you["language"] == "kn" and page.evaluate("document.documentElement.lang") == "kn"
    assert club.said("language") == []


def test_who_had_only_chosen_a_language_once_and_presses_another_comes_in_in_that_one(club, phone):
    """From before the door asked for all at once: somebody of whom the club knows nothing but a language."""
    club.be("en")
    page = phone()
    live(page)
    page.locator(KN).click()
    page.wait_for_selector("main:lang(kn)")
    page.fill("#name", "Amma")
    live(page)
    press(page, "come_in")
    page.wait_for_selector("main.gather")
    assert [said["code"] for said in club.said("language")] == ["kn"] and club.said("come_in")[0]["name"] == "Amma"
    assert club.you["language"] == "kn" and page.evaluate("document.documentElement.lang") == "kn"


def test_the_name_that_was_typed_stays_when_the_language_changes_and_when_a_press_fails(club, phone):
    page = phone()
    page.fill("#name", "Amma")
    live(page)
    page.locator(KN).click()
    page.wait_for_selector("main:lang(kn)")
    assert page.input_value("#name") == "Amma"
    club.refused.add("be")
    live(page)
    press(page, "be")
    page.wait_for_selector("text=ಆಗಲಿಲ್ಲ. ಮತ್ತೆ ಒತ್ತಿ.")
    assert page.input_value("#name") == "Amma"
    assert page.locator("main.friend-door").count() == 1


MEETS = {"meeting": False, "days": 0, "weekday": 4, "of_day": 20, "minute": 30}


def test_when_the_hour_comes_the_door_says_that_they_meet_now_before_the_server_does(club, phone):
    club.hour = {**MEETS, "left_ms": 2500}
    page = phone()
    settle(page)
    assert page.locator(".meta b").inner_text() == "Tonight at 8:30 pm"
    where = page.locator("button[data-press=be]").bounding_box()
    until(page, "document.querySelector('.meta b')?.innerText !== 'Tonight at 8:30 pm'")
    assert page.locator(".meta b").all_inner_texts() == ["We are meeting now."]
    assert page.locator("button[data-press=be]").bounding_box() == where


def test_so_does_the_board_at_the_address_of_whoever_started_the_club(club, phone):
    club.hour = {**MEETS, "left_ms": 1500}
    page = phone(secret="only-his")
    until(page, "document.querySelector('.plank')?.innerText !== 'Tonight at 8:30 pm'")
    assert page.locator(".plank").all_inner_texts() == ["We are meeting now."]


def test_three_hours_later_no_hour_stands_at_the_door(club, phone):
    club.hour = {**MEETS, "meeting": True, "left_ms": 1500}
    page = phone()
    assert page.locator(".meta b").inner_text() == "We are meeting now."
    page.wait_for_selector(".meta b", state="detached")


def test_the_door_changes_when_somebody_is_inside_and_the_press_stays_the_same_one(club, phone):
    """That of who started the club, at their own address: the only one that says it."""
    page = phone(secret="only-his")
    assert "Nobody is here yet" in words(page)
    button = page.locator("button[data-press=come_in]").element_handle()
    club.tell_state(people=friends(1))
    until(page, "!document.body.innerText.includes('Nobody is here yet')")
    assert button.evaluate("(node) => node.isConnected")


def test_a_door_never_says_who_is_here_for_it_is_not_told(club, phone):
    club.people = [friend(2)]
    page = phone()
    assert "Nikhil" not in words(page) and "here already" not in words(page)


def test_typing_is_never_disturbed_by_what_the_server_says(club, phone):
    page = phone()
    page.locator("#name").press_sequentially("Am")
    club.tell_state(people=friends(1))
    page.locator("#name").press_sequentially("ma")
    assert page.input_value("#name") == "Amma"
    assert page.evaluate("document.activeElement.id") == "name"


def leads_to_reading_alone(page):
    live(page)
    press(page, "read_alone")
    until(page, "location.pathname === '/'")


@pytest.mark.parametrize(("locale", "sentence"), [("en-IN", "No club has this address."), ("kn-IN", "ಈ ವಿಳಾಸದಲ್ಲಿ ಯಾವ ಕ್ಲಬ್ ಇಲ್ಲ.")])
def test_a_link_of_no_club_says_so_in_the_phones_language_and_leads_to_reading_alone(club, phone, locale, sentence):
    club.say_first = {"t": "no_club"}
    page = phone(locale=locale)
    page.wait_for_selector(f"text={sentence}")
    assert page.locator("button[data-press=come_in], #name").count() == 0
    leads_to_reading_alone(page)


@pytest.mark.parametrize(("code", "sentence"), [("en", "This club is full."), ("kn", "ಈ ಕ್ಲಬ್ ತುಂಬಿದೆ.")])
def test_the_thirteenth_reads_one_plain_sentence_in_the_language_they_chose(club, phone, code, sentence):
    club.whys["be"] = "full"
    page = phone()
    live(page)
    page.locator(f'button[data-value="{code}"]').click()
    live(page)
    press(page, "be")
    page.wait_for_selector(f"text={sentence}")
    assert page.evaluate("document.documentElement.lang") == code
    club.tell_state(name="Another name")
    page.wait_for_timeout(100)
    assert page.locator(f"text={sentence}").count() == 1 and page.locator("button[data-press=be]").count() == 0
    leads_to_reading_alone(page)


def test_both_scripts_come_whole_and_not_only_the_letters_of_the_languages_names(club, phone):
    """A font with a few letters only breaks the joined letters of Kannada."""
    page = phone()
    fonts = page.evaluate("[...document.querySelectorAll('link[href*=\"css2\"]')].map((link) => link.href)")
    assert len(fonts) == 1 and "text=" not in fonts[0]
    for family in ("Anek+Latin", "Anek+Kannada", "Tiro+Kannada"):
        assert re.search(rf"family={re.escape(family)}\b", fonts[0])


def test_the_keyboard_takes_the_picture_and_leaves_the_field_and_the_press(club, phone):
    page = phone()
    page.locator("#name").focus()
    page.evaluate("Object.defineProperty(visualViewport, 'height', { get: () => 544, configurable: true }); visualViewport.dispatchEvent(new Event('resize'))")
    page.wait_for_selector("main.typed")
    assert page.evaluate("document.activeElement.id") == "name", "it is still the same field, or the keyboard would close"
    for what in ("#name", "button[data-press=be]"):
        box = page.locator(what).bounding_box()
        assert box["y"] + box["height"] <= 544
    page.evaluate("Object.defineProperty(visualViewport, 'height', { get: () => innerHeight, configurable: true }); visualViewport.dispatchEvent(new Event('resize'))")
    page.wait_for_selector("main:not(.typed)")
    assert page.input_value("#name") == "" and club.you is None
