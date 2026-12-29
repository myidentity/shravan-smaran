"""Starting a club that anybody may find, on "Who comes along?": one choice, off until she turns it on; what it is for; and what the guard says of her words. `server/MESSAGES.md`, "Starting one that
anybody may find"."""

import pytest

from tests.page_hindi import LANGUAGES, speaks_the_language_of_each_test
from tests.page_starting_browser import STARTED, browser, club, live, press, starts, until, words  # noqa: F401
from tests.page_starting_screens import _keyboard
from tests.phone import words_in
from tests.test_page_starting import add, plank, ready, wanted

pytestmark = pytest.mark.browser
CODES = pytest.mark.parametrize("code", LANGUAGES)
in_its_language = speaks_the_language_of_each_test("club")
KNIT = "Hear the book, and knit."


def turned_on(page, *names, way="letters"):
    page.locator(f"[data-value={way}]").click()
    ready(page, *names)
    press(page, "anybody_finds")
    page.wait_for_selector("#what-for")


def is_on(page):
    return page.locator("[data-press=anybody_finds]").get_attribute("aria-checked") == "true"


def says(page, sentence):
    page.wait_for_selector(".notice:not(:empty)")
    assert page.locator(".notice").all_inner_texts() == [sentence]


def main_press(page):
    return page.locator(".foot .main").inner_text()


@CODES
def test_it_is_off_until_she_turns_it_on_and_then_nobody_waits_by_name(club, starts, code):
    page, say = starts(locale=f"{code}-IN"), words_in(code)
    ready(page, "Meera", "Nikhil")
    assert not is_on(page) and main_press(page) == say["starting"]["send"] and page.locator("#what-for").count() == 0
    press(page, "anybody_finds")
    assert is_on(page) and main_press(page) == say["open_club"]["start"] and page.locator("[data-press=invite], [data-press=add_name], .chip").count() == 0
    assert say["open_club"]["what_for"] in words(page) and "Meera" not in words(page)
    press(page, "anybody_finds")
    assert not is_on(page) and page.locator(".chip .its-name").all_inner_texts() == ["Meera", "Nikhil"] and main_press(page) == say["starting"]["send"]
    assert page.input_value("#her-name") == "Asha" and [message["t"] for message in club.heard] == ["hello"], "nothing has been sent"


@CODES
@pytest.mark.parametrize("way", ["together", "apart", "letters"])
def test_what_she_can_do_later_stands_there_while_it_is_on_and_only_then(club, starts, code, way):
    page, later = starts(locale=f"{code}-IN"), words_in(code)["open_club"]["later"]
    ready(page, "Meera")
    assert page.locator(".later").count() == 0
    press(page, "step_back")
    page.locator(f"[data-value={way}]").click()
    press(page, "next")
    press(page, "anybody_finds")
    assert page.locator(".finds + .later").all_inner_texts() == [later]
    press(page, "anybody_finds")
    assert page.locator(".later").count() == 0 and later not in words(page)


def test_beside_seven_names_it_stands_beside_eight_there_is_no_room_and_with_one_taken_away_it_is_there_again(club, starts):
    page = starts()
    ready(page, *(f"Friend {k}" for k in range(7)))
    assert page.locator("[data-press=anybody_finds]").count() == 1
    add(page, "Friend 7")
    assert page.locator(".chip .its-name").count() == 8 and page.locator("[data-press=anybody_finds]").count() == 0
    page.locator("[data-press=take_away]").first.click()
    assert page.locator("[data-press=anybody_finds]").count() == 1


@pytest.mark.parametrize("way", ["together", "letters"])
def test_the_club_is_started_open_without_a_name_and_the_step_after_it_is_its_page(club, starts, way):
    page = starts(sheet="sends")
    turned_on(page, "Meera", way=way)
    page.fill("#what-for", KNIT)
    page.evaluate("window.name = window.shared.length")
    press(page, "start_the_club")
    until(page, f"location.pathname === '/c/{STARTED}'")
    said = wanted(club)
    assert (said["open"], said["about"], said["friends"], said["kind"], said["her"]) == (True, KNIT, [], way, {"name": "Asha", "colour": 0})
    assert (said["hour"] is None) == (way == "letters") and page.evaluate("window.name") == "0"
    assert page.evaluate("(link) => JSON.parse(localStorage.getItem(`club:${link}`)).secret", STARTED) == "s3cret"


def test_by_invitation_nothing_is_said_of_it_also_after_she_has_tried_it(club, starts):
    page = starts()
    turned_on(page, "Meera")
    page.fill("#what-for", KNIT)
    press(page, "anybody_finds")
    press(page, "invite")
    page.wait_for_selector(".to-copy")
    said = wanted(club)
    assert "open" not in said and "about" not in said and [one["name"] for one in said["friends"]] == ["Meera"]


def test_the_sentence_may_be_left_out_and_holds_eighty_letters_on_one_line(club, starts):
    page = starts()
    turned_on(page)
    page.locator("#what-for").press_sequentially("a" * 40 + "b" * 45)
    assert page.input_value("#what-for") == "a" * 40 + "b" * 40, "80 letters"
    page.fill("#what-for", "Hear the book, \n and knit.")
    assert page.input_value("#what-for") == "Hear the book, and knit."
    page.fill("#what-for", "")
    press(page, "start_the_club")
    until(page, "location.pathname.startsWith('/c/')")
    assert wanted(club)["about"] == ""


def test_what_she_wrote_stays_while_she_goes_back_and_comes_again(club, starts):
    page = starts()
    turned_on(page)
    page.fill("#what-for", KNIT)
    press(page, "step_back")
    press(page, "next")
    assert is_on(page) and page.input_value("#what-for") == KNIT
    press(page, "our_name")
    page.fill("#our-name", "Readers who knit")
    press(page, "name_done")
    assert plank(page) == "Readers who knit" and page.input_value("#what-for") == KNIT


# The guard


@CODES
@pytest.mark.parametrize("which", ["name", "about", "her"])
def test_when_it_cannot_stand_there_it_is_said_the_right_one_is_marked_and_her_words_stay(club, starts, code, which):
    club.whys["start_club"], club.which["start_club"] = "words", which
    page = starts(locale=f"{code}-IN")
    turned_on(page)
    page.fill("#what-for", KNIT)
    press(page, "start_the_club")
    says(page, words_in(code)["open_club"]["cannot_stand"])
    assert page.input_value("#what-for") == KNIT and page.input_value("#her-name") == "Asha"
    assert page.locator(".plank.is-wrong").count() == (which == "name") and page.locator(".what-for.is-wrong").count() == (which == "about")
    assert page.locator(".my-name.is-wrong").count() == (which == "her")
    assert (page.locator("#what-for").get_attribute("aria-invalid") == "true") == (which == "about")
    if which == "her":
        page.fill("#her-name", "Usha")
    else:
        page.fill("#what-for", "For who knits.")
    assert page.locator(".is-wrong").count() == 0 and words_in(code)["open_club"]["cannot_stand"] not in words(page)
    page.fill("#what-for", "For who knits.")
    club.whys.clear()
    press(page, "start_the_club")
    until(page, "location.pathname.startsWith('/c/')")
    assert wanted(club)["about"] == "For who knits."


@CODES
def test_when_nobody_answered_the_same_press_stays(club, starts, code):
    club.whys["start_club"] = "wait"
    page = starts(locale=f"{code}-IN")
    turned_on(page)
    page.fill("#what-for", KNIT)
    press(page, "start_the_club")
    says(page, words_in(code)["open_club"]["one_moment"])
    assert page.locator(".is-wrong").count() == 0 and page.input_value("#what-for") == KNIT
    club.whys.clear()
    press(page, "start_the_club")
    until(page, "location.pathname.startsWith('/c/')")
    assert len(club.said("start_club")) == 2


@CODES
def test_when_the_looks_of_the_day_are_over_that_is_said(club, starts, code):
    club.whys["start_club"] = "day"
    page = starts(locale=f"{code}-IN")
    turned_on(page)
    press(page, "start_the_club")
    says(page, words_in(code)["letters"]["all_today"])


def test_without_her_own_first_name_nothing_is_sent_and_the_field_is_where_the_sentence_points(club, starts):
    page = starts()
    turned_on(page)
    page.fill("#her-name", "  ")
    press(page, "start_the_club")
    assert words_in("en")["starting"]["name_first"] in words(page) and page.evaluate("document.activeElement.id") == "her-name"
    assert club.said("start_club") == []


def test_two_presses_while_the_guard_looks_are_one(club, starts):
    club.silent.add("start_club")
    page = starts()
    turned_on(page)
    page.evaluate("() => { const main = document.querySelector('[data-press=start_the_club]'); main.click(); main.click(); }")
    page.wait_for_timeout(150)
    assert len(club.said("start_club")) == 1


# The keyboard


def test_with_the_keyboard_open_both_fields_stay_and_so_does_the_one_she_types_in(club, starts):
    page = starts()
    turned_on(page)
    page.locator("#what-for").focus()
    page.evaluate("window.field = document.getElementById('what-for')")
    _keyboard(page)
    page.wait_for_selector("main.typed")
    page.keyboard.type("Knit")
    assert page.evaluate("document.activeElement === window.field && window.field.isConnected") and page.input_value("#what-for") == "Knit"
    assert page.locator("#her-name").count() == 1 and page.locator(".foot").count() == 0
    page.keyboard.press("Enter")
    assert page.evaluate("document.activeElement.id") == "" and page.input_value("#what-for") == "Knit", "the keyboard's own key closes it"


