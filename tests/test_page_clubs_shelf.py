"""The shelf of clubs at `/club`: what stands there and in which order, in which letters, and what is not there when no club is; "Start a club of your own"; and that the page does not load itself anew
while it is used."""

import pytest
from playwright.sync_api import Error

from tests.page_browser import settle, wait_for
from tests.page_clubs_browser import browser, clubs, names, opens, opens_the_sheet, says, tap, word  # noqa: F401
from tests.page_clubs_server import A_SUNDAY, KANNADA, OWN, SLOW, SUNDAY, THE_APPS, row
from tests.page_hindi import LANGUAGES, speaks_the_language_of_each_test
from tests.page_evening_screens import HER_CLUB, holds
from tests.test_page_shelf_asking import told

pytestmark = pytest.mark.browser
in_its_language = speaks_the_language_of_each_test("clubs")
PLACE = "document.querySelector('.rolls').scrollTop"
MARKS = "all => all.map((one) => [one.getAttribute('lang'), one.textContent])"


def test_from_the_top_the_question_the_field_the_examples_the_evening_the_clubs_and_at_the_foot_one_of_her_own(clubs, opens):  # noqa: F811
    page = opens("en")
    at = "(what) => document.querySelector(what).getBoundingClientRect().top"
    order = ["h1", ".mood", ".examples", ".the-evening", ".its-club", ".at-foot"]
    assert [page.evaluate(at, one) for one in order] == sorted(page.evaluate(at, one) for one in order)
    assert page.locator("h1").inner_text() == "Nobody to read with?" and page.locator(".mood textarea").get_attribute("placeholder") == word("en", "suits")
    assert page.locator(".examples button").all_inner_texts() == ["Somebody to write to, without a fixed hour", "I read in Kannada", "We do not read in the same language"]
    assert page.locator("button.round").get_attribute("data-press") == "back" and page.locator(".the-evening [data-press=join_now]").inner_text() == "Join now"
    page.evaluate(f"{PLACE} = 99999")
    assert page.locator(".at-foot [data-press=start_a_club]").is_visible()


@pytest.mark.parametrize(("code", "order"), [("en", ["w-longest", SUNDAY, SLOW, "w-mothers", OWN, KANNADA]), ("kn", ["w-longest", KANNADA, OWN, SUNDAY, SLOW, "w-mothers"]), ("hi", ["w-longest", SUNDAY, SLOW, KANNADA, "w-mothers", OWN])])
def test_the_clubs_stand_in_the_servers_order_those_first_in_which_her_language_is_read(clubs, opens, code, order):  # noqa: F811
    page = opens(code)
    assert page.locator(".its-club").evaluate_all("all => all.map((one) => one.dataset.value)") == order


def test_a_board_says_its_name_what_it_is_for_its_way_its_languages_its_milestone_and_who_started_it_and_nothing_else(clubs, opens):  # noqa: F811
    page = opens("en")
    said = {one.get_attribute("data-value"): (one.inner_text().replace("\n", "|"), one.get_attribute("aria-label")) for one in page.locator(".its-club").all()}
    assert said[OWN][0] == "Each in their own language|Write in yours. Others read it in theirs, except between Hindi and Kannada.|Apart, and we write|English and KannadaMilestone One|Started by Shravan Smaran"
    assert said[SUNDAY] == ("Sunday readers|Together|EnglishMilestone One", "Sunday readers. Together. English. Milestone One")
    assert said["w-longest"][1] == f"{clubs.visit['shelf']['clubs'][0]['name']}. For who reads on the way home, tired, and wants to talk about it on the weekend. Apart, then we talk. English and Kannada. Milestone Two"


BOTH = "Write in yours. ನಿಮ್ಮ ಭಾಷೆಯಲ್ಲೇ ಬರೆಯಿರಿ."  # as somebody may write who starts a club


@pytest.mark.parametrize("code", LANGUAGES)
def test_a_name_and_a_sentence_stand_as_they_were_written_each_with_the_mark_of_its_letters(clubs, opens, code):  # noqa: F811
    clubs.stands([row("w-1", "ಅಪ್ಪಂದಿರ ಬಳಗ", about="We are 3 — ಅಪ್ಪಂದಿರು, ಮತ್ತು all of us read."), row("w-2", "आई", about="12."), row("w-3", "Each in theirs", about=BOTH), *THE_APPS])
    page = opens(code)
    first, second, own = (page.locator(f'.its-club[data-value="{one}"] .word-on > .own') for one in ("w-1", "w-2", "w-3"))
    assert first.evaluate_all(MARKS) == [["kn", "ಅಪ್ಪಂದಿರ ಬಳಗ"], ["kn", "We are 3 — ಅಪ್ಪಂದಿರು, ಮತ್ತು all of us read."]] and second.evaluate_all(MARKS) == [["hi", "आई"], ["en", "12."]]
    assert page.locator('.its-club[data-value="w-1"] .own .own').evaluate_all(MARKS) == [["en", "We are 3 —"], ["kn", " ಅಪ್ಪಂದಿರು, ಮತ್ತು"], ["en", " all of us read."]]
    assert own.last.evaluate("one => one.lang") == "kn" and own.first.evaluate("one => one.lang") == "en"
    assert own.last.inner_text() == BOTH, "both halves are seen, whatever language the page is in"


def test_what_a_starter_wrote_can_never_become_markup(clubs, opens):  # noqa: F811
    bad = '<img src=x onerror=alert(1)>"'
    clubs.stands([row("w-1", bad, about=f"{bad} ಕನ್ನಡ")])
    page = opens("en")
    assert names(page) == [bad] and page.locator(".clubs-hung img").count() == 0
    opens_the_sheet(page, "w-1")
    assert page.locator(".plank .own").inner_text() == bad and page.locator("#app img").count() == 0


@pytest.mark.parametrize("over", [False, True])
def test_where_no_club_stands_the_page_is_as_it_was(clubs, opens, over):  # noqa: F811
    clubs.stands([])
    clubs.visit["over"] = over
    page = opens("en")
    assert page.locator(".on-shelf, .mood, .examples").count() == 0
    assert page.locator("h1").first.inner_text().replace("\xa0", " ") == ("The evening is over for today." if over else "Nobody to read with?")
    assert page.locator(".puppets li").count() == (0 if over else 3) and page.locator("[data-press=start_a_club]").count() == 1


def test_a_server_that_tells_nothing_of_a_shelf_has_none(clubs, opens):  # noqa: F811
    del clubs.visit["shelf"]
    page = opens("en")
    assert page.locator(".on-shelf").count() == 0 and page.locator(".puppet").count() == 3


def test_whoever_is_in_a_club_has_her_own_club_and_no_shelf(clubs, opens):  # noqa: F811
    clubs.stands([])
    clubs.visit |= {"you": {"language": "en"}, "club": {"name": HER_CLUB["en"]}}
    page = opens("en", known="hers", script=holds())
    assert page.locator("[data-press=to_her_club]").count() == 1 and page.locator(".on-shelf").count() == 0


def test_where_the_shelf_cannot_be_asked_there_is_no_field_no_microphone_no_example_and_no_word_about_it(clubs, opens):  # noqa: F811
    clubs.stands(THE_APPS, asks=False)
    page = opens("en")
    assert page.locator("textarea, .mic, .sends, .examples, .told-you").count() == 0 and page.locator(".crown").inner_text() == "Nobody to read with?"
    assert len(names(page)) == 4


def test_an_example_goes_with_the_club_that_it_brings(clubs, opens):  # noqa: F811
    page = opens("en")
    clubs.stands([one for one in THE_APPS if one["id"] != KANNADA], tell=True)
    wait_for(page, lambda: len(names(page)) == 3)
    assert page.locator(".examples button").all_inner_texts() == ["Somebody to write to, without a fixed hour", "We do not read in the same language"]
    page.wait_for_timeout(850)
    page.locator('[data-press=example][data-value="2"]').click()
    wait_for(page, lambda: clubs.said("ask_clubs"))
    assert clubs.said("ask_clubs")[0]["text"] == "We do not read in the same language"


def test_when_the_last_club_goes_the_older_screen_stands_there(clubs, opens):  # noqa: F811
    page = opens("en")
    clubs.stands([], tell=True)
    page.wait_for_selector(".phone:not(.on-shelf)")
    assert page.locator(".puppet").count() == 3 and page.locator("[data-press=join_now]").count() == 1


# The evening, and a club of her own


def test_join_now_leads_into_the_evening(clubs, opens):  # noqa: F811
    page = opens("en")
    tap(page, "join_now")
    page.wait_for_selector(".counted")
    assert [message["code"] for message in clubs.said("join_now")] == ["en"]


def test_an_evening_that_is_over_says_so_in_its_row_and_the_clubs_stand_there(clubs, opens):  # noqa: F811
    clubs.visit["over"] = True
    page = opens("en")
    assert page.locator(".the-evening").inner_text() == "The evening is over for today." and page.locator("[data-press=join_now], .puppet").count() == 0 and len(names(page)) == 6
    clubs.visit["open"] = True
    clubs.drop()
    page.wait_for_selector("[data-press=join_now]")


@pytest.mark.parametrize("way", ["whole", "nothing"])
def test_start_a_club_of_your_own_opens_and_its_way_back_finds_her_place(clubs, opens, way):  # noqa: F811
    clubs.brings = {"how": "none"}
    page = opens("en")
    settle(page)
    if way == "nothing":
        says(page, "Detective stories")
        page.wait_for_selector("[data-press=ask_anew]")
        assert told(page).split("\n") == ["No club here is quite that.", "Start one of your own."] and page.locator(".at-foot .main[data-press=start_a_club]").count() == 1
    page.evaluate(f"{PLACE} = 333")
    page.wait_for_timeout(100)
    tap(page, "start_a_club")
    page.wait_for_selector(".ways")
    tap(page, "step_back")
    page.wait_for_selector(".on-shelf")
    page.wait_for_timeout(100)
    assert page.evaluate(PLACE) == 333 and page.locator("[data-press=ask_anew]").count() == (way == "nothing")


def test_the_arrow_of_the_shelf_leads_to_her_own_book(clubs, opens):  # noqa: F811
    page = opens("en")
    tap(page, "back")
    page.wait_for_url(f"{clubs.address}/")


# While it is used the page does not load itself anew


ANOTHER_WORD = {"t": "made", "word": "of-other-files"}


def _loads(page):
    """How often it has loaded itself. The word of the page's own files is given to it first, or it would not know that they are others now."""
    try:
        return page.evaluate("Number(sessionStorage.getItem('loads'))")
    except Error:  # it is on its way to itself
        return None


@pytest.fixture
def counted(clubs, opens):  # noqa: F811
    page = opens("en", script="sessionStorage.setItem('loads', Number(sessionStorage.getItem('loads') ?? -1) + 1);")
    page.evaluate("document.documentElement.dataset.made = 'of-these-files'")
    page.wait_for_timeout(850)
    return page


def test_when_nothing_of_it_is_used_the_page_loads_itself_anew(clubs, counted):  # noqa: F811
    clubs.say(ANOTHER_WORD)
    wait_for(counted, lambda: _loads(counted) == 1)


@pytest.mark.parametrize("what", ["sheet", "gone", "answer", "looking", "words", "field", "moved", "microphone"])
def test_while_shelf_sheet_or_field_is_used_it_does_not_and_afterwards_it_does(clubs, counted, what):  # noqa: F811
    page = counted
    if what in ("sheet", "gone"):
        page.locator(".its-club").first.click()
        page.wait_for_selector(".one-club")
    if what == "gone":
        clubs.whys["come_along"] = "gone"
        tap(page, "come_along")
        page.wait_for_selector(".saying-first")
    if what in ("answer", "looking"):
        clubs.brings = clubs.brings if what == "answer" else None
        says(page, "Somebody to write to")
        page.wait_for_selector(".three-of-them" if what == "answer" else ".looks")
    if what == "words":
        page.locator("textarea").fill("Some")
        page.evaluate("document.activeElement.blur()")
    if what == "field":
        page.locator("textarea").focus()
    if what == "moved":
        page.evaluate(f"{PLACE} = 200")
    if what == "microphone":
        tap(page, "speak_shelf")
        page.wait_for_selector(".is-heard")
    clubs.say(ANOTHER_WORD)
    page.wait_for_timeout(2300)
    assert _loads(page) == 0
    if what in ("sheet", "gone"):
        tap(page, "back_to_clubs")
    elif what in ("answer", "looking", "microphone"):
        tap(page, "whole_shelf")
        page.locator("textarea").fill("")
    elif what in ("words", "field"):
        page.locator("textarea").fill("")
    else:
        page.evaluate(f"{PLACE} = 0")
    page.evaluate("document.activeElement.blur()")
    wait_for(page, lambda: _loads(page) == 1)


def test_the_app_has_only_what_the_server_tells(clubs, opens):  # noqa: F811
    clubs.stands([A_SUNDAY])
    page = opens("en")
    assert names(page) == ["Sunday readers"] and page.locator(".examples button").count() == 0


def test_a_club_in_which_nobody_has_a_language_yet_says_none(clubs, opens):  # noqa: F811
    clubs.stands([row("w-1", "Early readers", languages=())])
    page = opens("en")
    assert page.locator(".of-it > span").all_inner_texts() == ["Milestone One"] and page.locator(".its-club").get_attribute("aria-label") == "Early readers. Apart, and we write. Milestone One"
