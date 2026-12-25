"""The way in: the language, the door, the name, the inviter's own address."""

import re

import pytest

from tests.page_browser import browser, club, live, phone, press, settle, until, wait_for  # noqa: F401
from tests.page_server import somebody

pytestmark = pytest.mark.browser
RAJESH = somebody(1, "Rajesh", 0, inviter=True)


def heading(page):
    return page.locator("h1").inner_text()


def test_a_guest_walks_from_the_link_into_the_room(club, phone):
    club.people = [RAJESH]
    page = phone()
    press(page, "language")
    page.wait_for_selector(".door")
    assert "Rajesh has invited you" in heading(page)
    press(page, "come_in")
    page.fill("#name", "Amma")
    assert page.locator(".envelope .to").inner_text() == "Amma"
    live(page)
    press(page, "give_name")
    page.wait_for_selector(".room")
    assert club.you["name"] == "Amma"
    assert [m["t"] for m in club.heard if m["t"] != "pass"] == ["hello", "language", "come_in"]
    assert club.heard[0]["fresh"] is True and "secret" not in club.heard[0]


def test_the_phones_own_enter_key_gives_the_name(club, phone):
    page = phone()
    press(page, "language")
    press(page, "come_in")
    page.fill("#name", " Amma ")
    live(page)
    page.keyboard.press("Enter")
    page.wait_for_selector(".room")
    assert club.you["name"] == "Amma"


def test_an_empty_name_is_sent_empty_and_never_asked_for_again(club, phone):
    page = phone()
    press(page, "language")
    press(page, "come_in")
    live(page)
    press(page, "give_name")
    page.wait_for_selector(".room")
    assert club.said("come_in")[0]["name"] == ""
    press(page, "leave")
    page.wait_for_selector(".door")
    live(page)
    press(page, "come_in")
    page.wait_for_selector(".room")
    assert "name" not in club.said("come_in")[1]


def test_the_inviters_secret_leaves_the_address_and_one_tap_leads_into_the_room(club, phone):
    page = phone(secret="only-his")
    assert "#" not in page.url
    assert club.said("hello")[0]["inviter"] == "only-his"
    press(page, "language")
    page.wait_for_selector(".room")
    assert page.locator(".person.away").get_attribute("aria-label") == "An empty place"
    assert page.locator(".person.away").inner_text().strip() == ""


def test_a_browser_that_has_become_somebody_says_so_when_it_comes_again(club, phone):
    page = phone()
    press(page, "language")
    page.wait_for_selector(".door")
    wait_for(page, lambda: page.evaluate("localStorage.length") == 1)
    page.reload()
    page.wait_for_selector(".door")
    assert club.said("hello")[-1]["secret"] == "s3cret"


def test_the_phones_own_language_comes_first(club, phone):
    page = phone(locale="kn-IN")
    assert page.locator("button[data-press=language]").all_inner_texts() == ["ಕನ್ನಡ", "English"]
    assert page.evaluate("document.documentElement.lang") == "kn"
    page = phone(locale="en-GB")
    assert page.locator("button[data-press=language]").all_inner_texts() == ["English", "ಕನ್ನಡ"]


def test_the_door_leads_to_another_language_and_back(club, phone):
    club.be("en", name="Amma")
    page = phone()
    press(page, "open_languages")
    page.locator("button[data-value=kn]").click()
    page.wait_for_selector(".door:lang(kn)")
    assert "ನಿಮ್ಮನ್ನು ಕರೆದಿದ್ದಾರೆ" in heading(page)
    assert page.evaluate("document.documentElement.lang") == "kn"


def test_the_hour_goes_by_itself_and_its_place_stays_empty(club, phone):
    club.be("en")
    club.hour = {"text": "8:30", "left_ms": 2500}
    page = phone()
    settle(page)
    foot = page.locator(".empty").bounding_box()["y"]
    assert "Come at 8:30 tonight" in page.locator(".when").inner_text()
    until(page, "!document.querySelector('.when').innerText")
    assert page.locator(".empty .sign").count() == 0
    assert abs(page.locator(".empty").bounding_box()["y"] - foot) < 1


def test_the_door_changes_when_somebody_is_inside(club, phone):
    club.night["en"]["seconds"] = 26 * 60 + 20
    club.be("en")
    page = phone()
    assert page.locator(".empty").count() == 1
    button = page.locator("button[data-press=come_in]").element_handle()
    club.tell_state(people=[RAJESH])
    page.wait_for_selector("text=26 minutes")
    assert page.locator(".empty").count() == 0
    assert button.evaluate("(node) => node.isConnected")


def test_a_link_of_no_club_says_so(club, phone):
    page = phone()
    club.say({"t": "no_club"})
    page.wait_for_selector("text=No club has this address")


def test_typing_is_never_disturbed_by_what_the_server_says(club, phone):
    page = phone()
    press(page, "language")
    press(page, "come_in")
    page.locator("#name").press_sequentially("Am")
    club.tell_state(people=[RAJESH])
    page.locator("#name").press_sequentially("ma")
    assert page.input_value("#name") == "Amma"
    assert page.evaluate("document.activeElement.id") == "name"


@pytest.mark.parametrize(("code", "sentence"), [("en", "This club is full"), ("kn", "ಈ ಕ್ಲಬ್ ತುಂಬಿದೆ")])
def test_the_thirteenth_reads_one_plain_sentence_in_the_language_of_her_choice(club, phone, code, sentence):
    club.refused.add("language")
    club.before_sorry = {"t": "full"}
    page = phone()
    page.locator(f'button[data-value="{code}"]').click()
    page.wait_for_selector(f"text={sentence}")
    assert page.evaluate("document.getElementById('app').innerText.trim()") == sentence
    assert page.evaluate("document.documentElement.lang") == code
    fonts = page.evaluate("[...document.querySelectorAll('link[href*=fonts]')].map((link) => link.href)")
    script = {"en": "Anek+Latin", "kn": "Anek+Kannada"}[code]
    assert any(script in font and "text=" not in font for font in fonts), "whole, or its joined letters fall apart"
    club.tell_state(name="Another name")
    page.wait_for_timeout(100)
    assert page.evaluate("document.getElementById('app').innerText.trim()") == sentence


def test_after_the_languages_the_whole_font_of_the_chosen_one_is_used(club, phone):
    """Of two fonts of one name the browser takes the one whose weight fits better, and the first held seven letters only."""
    page = phone()
    settle(page)
    page.locator('button[data-value="kn"]').click()
    page.wait_for_selector(".door")
    sheets = page.evaluate("[...document.querySelectorAll('link[href*=\"Anek+Kannada\"]')].map((link) => link.href)")
    weights = {re.search(r"Anek\+Kannada:(wght@[\d.;]+)", sheet)[1] for sheet in sheets}
    assert len(sheets) == 2 and len(weights) == 1
    if page.evaluate("document.fonts.size"):  # with a network
        until(page, "[...document.fonts].some((font) => font.family.includes('Anek Kannada') && font.unicodeRange.includes('U+C80-CF3')"
                    " && font.status === 'loaded')")  # fmt: skip
