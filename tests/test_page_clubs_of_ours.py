"""The clubs of the app's own, wherever one is shown: with the name and the sentence that the app has for it in the language that the page is in, and with no letter of another script. What somebody wrote
who started a club stays as it was written."""

import pytest

from server.ours import OURS
from tests.page_clubs_browser import clubs, opens, opens_the_sheet, says, shown, word  # noqa: F401
from tests.page_clubs_server import SUNDAY, THE_APPS
from tests.page_evening_browser import browser  # noqa: F401
from tests.page_evening_screens import holds
from tests.page_hindi import FOREIGN, LANGUAGES, foreign, speaks_the_language_of_each_test
from tests.page_open_club_server import club  # noqa: F401
from tests.page_together_browser import phone, press, words  # noqa: F401
from tests.phone import words_in

CODES = pytest.mark.parametrize("code", LANGUAGES)
in_its_language, there_too = speaks_the_language_of_each_test("club"), speaks_the_language_of_each_test("clubs")
EACH = pytest.mark.parametrize("own", OURS, ids=[own.word for own in OURS])


def said_of(code, own):
    return word(code, f"ours.{own.word}.name"), word(code, f"ours.{own.word}.about")


def test_the_app_has_a_name_and_a_sentence_for_each_in_each_language_and_in_that_one_alone():
    for code, other in FOREIGN.items():
        ours = words_in(code)["clubs"]["ours"]
        assert list(ours) == [own.word for own in OURS] and all(set(one) == {"name", "about"} for one in ours.values())
        assert not [text for one in ours.values() for text in one.values() if other.search(text)]
        assert all(len(one["name"]) <= 40 and len(one["about"]) <= 80 for one in ours.values()), "as long as what anybody else may write there"


@pytest.mark.browser
@CODES
def test_on_the_shelf_and_on_its_sheet_each_speaks_the_language_of_the_page(clubs, opens, code):  # noqa: F811
    page = opens(code)
    for row, own in zip(THE_APPS, OURS):
        board = page.locator(f'.its-club[data-value="{row["id"]}"]')
        name, about = said_of(code, own)
        assert board.locator(".club-name").inner_text() == name and board.locator(".its-words").inner_text() == about
        assert not FOREIGN[code].search(board.inner_text() + board.get_attribute("aria-label"))
        opens_the_sheet(page, row["id"])
        assert page.locator(".plank .club-name").inner_text() == name and page.locator(".wall > .its-words").inner_text() == about
        assert not FOREIGN[code].search(page.locator(".one-club").inner_text().replace("Sane Guruji", "").replace("Shyam’s Mother", ""))
        page.wait_for_timeout(850)
        page.locator("button.round").click()
        page.wait_for_selector(".the-evening")
    assert page.locator(f'.its-club[data-value="{SUNDAY}"] .club-name').inner_text() == "Sunday readers", "somebody called it so"


@pytest.mark.browser
@CODES
def test_where_its_own_sentence_is_the_reason_that_is_said_in_the_language_of_the_page_too(clubs, opens, code):  # noqa: F811
    """The server sends the sentence that lies in the store, in whichever language that is."""
    clubs.brings = {"how": "found", "clubs": [{"id": row["id"], "why": row["about"]} for row in THE_APPS[1:]]}
    page = opens(code)
    says(page, "Somebody to write to")
    page.locator(".three-of-them").wait_for()
    assert [why for _, why in shown(page)] == [said_of(code, own)[1] for own in OURS[1:]]


@pytest.mark.browser
@CODES
@EACH
def test_so_does_its_door(club, phone, code, own):  # noqa: F811
    club.at_its_door("ours", name=own.name, about=own.about)
    page = phone(locale=f"{code}-IN", wait="main.open-door")
    crown = page.locator(".promise-box").inner_text().split("\n")
    assert [line for line in crown if line.strip()] == [*said_of(code, own), word(code, "by_us")]
    assert foreign(page.locator("main.open-door").inner_text(), code) == []


@pytest.mark.browser
@CODES
@EACH
def test_and_its_page_what_stands_behind_it_and_the_place_where_one_writes(club, phone, code, own):  # noqa: F811
    club.on_its_page(code, "ours", started=False)
    club.name, club.about, club.page = own.name, own.about, {**club.page, "mine": "finished"}
    page = phone(locale=f"{code}-IN", wait="main.our-club")
    name, _ = said_of(code, own)
    assert page.locator(".place").inner_text() == name
    page.wait_for_timeout(850)
    page.locator("[data-press=leave_club]").click()
    page.wait_for_selector(".where")
    assert page.locator(".where").inner_text() == name


@pytest.mark.browser
@CODES
def test_the_line_that_leads_her_to_her_club_says_it_too(clubs, opens, code):  # noqa: F811
    clubs.stands([])
    clubs.visit |= {"you": {"language": code}, "club": {"name": OURS[0].name, "ours": OURS[0].word}}
    page = opens(code, known="hers", script=holds())
    assert page.locator("[data-press=to_her_club]").inner_text() == words_in(code)["starting"]["to_club"].format(club=said_of(code, OURS[0])[0])
