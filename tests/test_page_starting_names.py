"""Adding the people of a club one after the other: who was added stands there by name, and when that is everybody, "Done" leads on. There is no need to go back."""

import re

import pytest

from tests.page_browser import LOW, PHONE, opener
from tests.page_hindi import LANGUAGES, speaks_the_language_of_each_test
from tests.page_starting_browser import StartingServer, browser, club, press, starts, wait_for  # noqa: F401
from tests.page_starting_screens import FRIENDS, bring, path_of
from tests.page_together_screens import LONG_NAME
from tests.test_page_starting_walk_through import FITS_HERE, NARROW
from tests.test_words_alone import words_of

pytestmark = pytest.mark.browser
in_its_language = speaks_the_language_of_each_test("club")
WORDS = {"en": ("Add", "Done", "Who comes along?", "Send the invitation"), "kn": ("ಸೇರಿಸಿ", "ಆಯಿತು", "ಜೊತೆಗೆ ಯಾರು ಬರುತ್ತಾರೆ?", "ಆಹ್ವಾನ ಕಳುಹಿಸಿ"), "hi": ("जोड़िए", "हो गया", "साथ में कौन आएगा?", "न्योता भेजिए")}
ROW = """() => {
  const row = document.querySelector(".already"), box = (one) => one.getBoundingClientRect(), shows = (one) => box(one).width > 0;
  const names = [...row.querySelectorAll(".its-name")].filter(shows), all = [...row.children].filter(shows);
  return {
    names: names.map((one) => one.innerText), more: row.querySelector(".so-many").innerText, all: row.getAttribute("aria-label"),
    out: all.filter((one) => box(one).right > box(row).right + 0.5 || box(one).left < box(row).left - 0.5).map((one) => one.innerText),
    rows: new Set(all.map((one) => Math.round(box(one).top + box(one).height / 2))).size, cut: names.filter((one) => one.scrollWidth > one.clientWidth + 1).map((one) => one.innerText),
    left: box(row).right - Math.max(...all.map((one) => box(one).right)), over: box(document.querySelector(".typing")).top - box(row).bottom,
  };
}"""


def main_press(page):
    """The one main press that is to be seen: (its word, whether it is on)."""
    seen = [one for one in page.locator(".typing .main").all() if one.is_visible()]
    assert len(seen) == 1, [one.inner_text() for one in seen]
    return seen[0].inner_text(), seen[0].get_attribute("aria-disabled") != "true"


def adding(starts, code="en"):  # noqa: F811
    page = starts(locale=f"{code}-IN")
    press(page, "next")
    press(page, "add_name")
    return page


def presses(page, how):
    if how == "the keyboard's key":
        return page.keyboard.press("Enter")
    [one] = [one for one in page.locator(".typing .main").all() if one.is_visible()]
    one.click()


def who_comes(page):
    return page.locator(".chip .its-name").all_inner_texts()


# The way on


@pytest.mark.parametrize("how", ["the press", "the keyboard's key"])
@pytest.mark.parametrize("code", LANGUAGES)
def test_three_names_done_and_the_invitation_goes_out_to_the_three(club, starts, code, how):  # noqa: F811
    add, done, who, send = WORDS[code]
    page = adding(starts, code)
    for name in FRIENDS[:3]:
        assert page.evaluate("document.activeElement.id") == "friend-name", "the keyboard stays for the next one"
        page.keyboard.type(name)
        assert main_press(page) == (add, True)
        presses(page, how)
        assert main_press(page) == (done, True) and page.input_value("#friend-name") == ""
    presses(page, how)
    page.wait_for_selector(f"h1:has-text('{who}')")
    assert who_comes(page) == FRIENDS[:3] and page.locator("[data-press=invite]").inner_text() == send
    page.fill("#her-name", "Asha")
    press(page, "invite")
    wait_for(page, lambda: club.said("start_club"))
    assert [one["name"] for one in club.said("start_club")[-1]["friends"]] == FRIENDS[:3]


@pytest.mark.parametrize("how", ["the press", "the keyboard's key"])
@pytest.mark.parametrize("typed", ["", "   "], ids=["nothing", "spaces"])
def test_where_nobody_was_added_there_is_nothing_to_be_done_with(club, starts, typed, how):  # noqa: F811
    page = adding(starts)
    page.keyboard.type(typed)
    assert main_press(page) == ("Add", False)
    if how == "the press":
        page.locator("[data-press=add]").click(force=True)
    else:
        page.keyboard.press("Enter")
    assert page.locator("#friend-name").count() == 1 and page.locator(".already").count() == 0


@pytest.mark.parametrize("how", ["the press", "the keyboard's key"])
def test_letters_in_the_field_are_added_and_never_thrown_away(club, starts, how):  # noqa: F811
    page = adding(starts)
    page.keyboard.type("Meera")
    presses(page, how)
    page.keyboard.type("R")
    assert main_press(page) == ("Add", True), "from the first letter on"
    page.keyboard.press("Backspace")
    assert main_press(page) == ("Done", True), "nothing stands there any more"
    page.keyboard.type("Rajesh")
    presses(page, how)
    assert page.locator("#friend-name").count() == 1, "she is still where names are added"
    presses(page, how)
    assert who_comes(page) == ["Meera", "Rajesh"]


def test_whoever_was_taken_away_again_leaves_nothing_to_be_done_with(club, starts):  # noqa: F811
    page = adding(starts)
    page.keyboard.type("Meera")
    page.keyboard.press("Enter")
    page.keyboard.press("Enter")
    press(page, "take_away")
    press(page, "add_name")
    assert main_press(page) == ("Add", False)


# Who was added


def test_who_was_added_stands_there_by_name_the_newest_last(club, starts):  # noqa: F811
    page = adding(starts)
    for k, name in enumerate(FRIENDS[:3]):
        page.keyboard.type(name)
        page.keyboard.press("Enter")
        row = page.evaluate(ROW)
        assert (row["names"], row["more"], row["all"]) == (FRIENDS[: k + 1], "", f"{', '.join(FRIENDS[: k + 1])} come along")
        assert row["over"] >= 5, "over the field, and clear of the ring round it"


@pytest.mark.parametrize("size", [PHONE, LOW, NARROW], ids=["high", "low", "narrow"])
@pytest.mark.parametrize("code", LANGUAGES)
def test_the_row_holds_the_newest_and_counts_the_others(club, starts, code, size):  # noqa: F811
    so_many = words_of(code)["letters"]["so_many"]
    more = words_of(code)["starting"]["and_more"]
    page = starts(locale=f"{code}-IN", size=size)
    press(page, "next")
    press(page, "add_name")
    counted = 0
    for k, name in enumerate(FRIENDS[:10]):
        page.keyboard.type(name)
        page.keyboard.press("Enter")
        row = page.evaluate(ROW)
        assert row["out"] == [] and row["rows"] == 1 and row["cut"] == [], row
        assert row["names"] and row["names"] == FRIENDS[k + 1 - len(row["names"]) : k + 1], "the name that she has just added is there"
        hidden = k + 1 - len(row["names"])
        assert row["more"] == (more.format(n=so_many[hidden]) if hidden else "")
        assert k > 1 or not hidden, "two always have room"
        counted = max(counted, hidden)
    assert counted >= 6


@pytest.mark.parametrize("many", [1, 2, 10])
@pytest.mark.parametrize("code", LANGUAGES)
def test_long_names_end_in_dots_and_stay_in_the_row(club, starts, code, many):  # noqa: F811
    page = starts(locale=f"{code}-IN", size=NARROW)
    press(page, "next")
    press(page, "add_name")
    for _ in range(many):
        page.keyboard.type(LONG_NAME)
        page.keyboard.press("Enter")
    row = page.evaluate(ROW)
    assert row["out"] == [] and row["rows"] == 1 and row["names"] and row["cut"] == row["names"], row


@pytest.mark.parametrize("size", [PHONE, LOW, NARROW], ids=["high", "low", "narrow"])
@pytest.mark.parametrize("code", LANGUAGES)
@pytest.mark.parametrize("name", ["start_one_added_with_the_keyboard", "start_a_fourth_with_the_keyboard", "start_ten_added_with_the_keyboard"])
def test_with_the_keyboard_open_the_field_and_the_press_stay_whole(browser, tmp_path, name, code, size):  # noqa: F811
    server, opened = StartingServer(tmp_path), []
    try:
        page = bring(name, server, code, opener(browser, server, opened, path=path_of(name)), size=size)
        seen = page.evaluate("visualViewport.height")
        assert seen < size[1] - 200 and page.evaluate(FITS_HERE, True) == []
        for what in ("#friend-name", ".typing .main:not([hidden])", ".already"):
            box = page.locator(what).bounding_box()
            assert box["y"] > 90 and box["y"] + box["height"] <= seen, (what, box)
    finally:
        for context in opened:
            context.close()
        server.stop()


def test_the_words_are_the_page_s_own():
    for code, said in WORDS.items():
        words = words_of(code)
        assert said == (words["starting"]["add"], words["alone"]["done"], words["starting"]["who_comes"], words["starting"]["send"])
        assert re.search(r"\{n\}", words["starting"]["and_more"])
