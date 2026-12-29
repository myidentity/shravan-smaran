"""The first screen of whoever has finished a night: how far she has come. Who sees it and who does not, alone and in a club of each way; the nights from a list; and the press of a
finished night, which begins it once more or goes on where she stopped inside a second reading. Most of it on a book of one night: what Night Two adds stands in `test_page_back_nights.py`."""

import pytest

from tests import page_alone_screens
from tests.page_alone_browser import alone, browser, everything, has, opens, tap  # noqa: F401
from tests.page_back_screens import LATER, bring
from tests.page_cards_server import NIGHT
from tests.page_letters_end_screens import of_a_club
from tests.page_server import FIRST
from tests.phone import words_in

pytestmark = pytest.mark.browser
LINE = page_alone_screens.LINE
PRESSES = "all => all.map((one) => one.dataset.press)"
BOOKS = pytest.mark.parametrize("second", [None, True], ids=["one_night", "two"])
CLUBS = pytest.mark.parametrize("club", [None, "together", "apart", "letters"])
ONE_A_DAY = "One a day: when suits you?"
AFTER_THE_BOOK = ("You reached Milestone One.", "Milestone Two", "This is as far as the book goes here, for now.", ONE_A_DAY, "Once more", "Share what you kept")


def of_the_club(club):
    return of_a_club(club) if club else None


def nobody(server):
    server.you = None


def has_begun(server):
    server.be(line=LINE)


def has_finished(server):
    server.be(line=server.last).hold(*NIGHT, **LATER)


def reads_again(server):
    server.be(line=LINE, furthest=server.last, finished=False).hold(*NIGHT, **LATER)


def _from_the_evening(server):
    """The night's cards came from there, and her own book has not come to its end."""
    server.hold(*NIGHT)
    server.from_evening = True


def came_from_the_evening(server):
    server.be(line=FIRST, furthest=FIRST - 1)
    _from_the_evening(server)


def has_begun_after_the_evening(server):
    server.be(line=LINE)
    _from_the_evening(server)


@CLUBS
@pytest.mark.parametrize(("who", "presses", "says", "never"), [
    (nobody, ["begin", "begin"], "Let the book read to you.", (*AFTER_THE_BOOK, "Where were we?")),
    (came_from_the_evening, ["begin", "begin"], "Let the book read to you.", (*AFTER_THE_BOOK, "Where were we?")),
    (has_begun, ["read", "restart", "go_on"], "Where were we?", AFTER_THE_BOOK),
    (has_begun_after_the_evening, ["read", "restart", "go_on"], "Where were we?", AFTER_THE_BOOK),
    (has_finished, ["restart", "shelf", "share_kept"], "You reached Milestone One.", (ONE_A_DAY, "Where were we?", "minute", "And then?", "From the beginning")),
    (reads_again, ["go_on", "shelf", "share_kept"], "You reached Milestone One.", (ONE_A_DAY, "Where were we?", "minute", "Once more", "From the beginning")),
])  # fmt: skip
def test_who_sees_what(alone, opens, club, who, presses, says, never):  # noqa: F811
    alone.read(page_alone_screens.a_book(), None)
    who(alone)
    page = opens(script=of_the_club(club))
    page.wait_for_selector(f"[data-press={presses[0]}]")
    words = everything(page).replace("\u00a0", " ")
    assert says in " ".join(words.split()), words
    assert not [one for one in never if one in words]
    assert page.locator(":is(.field, .wall) [data-press]:not(.with-others)").evaluate_all(PRESSES) == presses
    assert page.locator(".crown [data-press=language]").all_inner_texts() == ["English", "ಕನ್ನಡ"]


def test_a_visitor_of_the_evening_who_then_finishes_her_own_book_has_finished(alone, opens):  # noqa: F811
    alone.be(line=alone.last).hold(*NIGHT, **LATER)
    alone.from_evening = True
    page = opens(wait=".phone.home")
    assert page.locator(".home h1").inner_text() == "You reached Milestone One."


# The nights


@pytest.mark.parametrize("code", ["en", "kn"])
def test_the_night_she_has_read_is_a_press_with_a_tick_and_the_next_one_is_none(alone, opens, code):  # noqa: F811
    page = bring("none_chosen", alone, code, opens)
    words, back = words_in(code)["alone"], words_in(code)["back"]
    one, two = page.locator(".nights li").all()
    assert one.locator("b").inner_text() == words["moons"][0] and one.locator("button .moon").count() == 1 and one.locator("button .was-read .sign").count() == 1
    press = one.locator("button")
    assert (press.get_attribute("data-press"), press.inner_text()) == ("restart", back["once_more"])
    assert press.get_attribute("aria-label") == f"{words['nights'][0]}, {words['part']}. {back['once_more']}"
    assert (two.locator("b").inner_text(), two.locator("span").inner_text()) == (words["moons"][1], "") and page.locator(".wall .of-the-rest").inner_text() == back["goes_on"] and two.locator("b").get_attribute("aria-label") == words["nights"][1]
    assert two.locator(".moon").count() == 1 and two.locator(".was-read").count() == 0
    assert two.locator("button, a, [data-press], [role=button], [tabindex]").count() == 0


def test_a_finger_on_the_night_that_is_not_here_does_nothing(alone, opens):  # noqa: F811
    page = bring("none_chosen", alone, "en", opens)
    before, heard = everything(page), len(alone.heard)
    page.wait_for_timeout(850)
    for part in (".moon", "b"):
        page.locator(f".nights li:nth-child(2) {part}").click()
    page.wait_for_timeout(200)
    assert everything(page) == before and len(alone.heard) == heard and page.url == f"{alone.address}/"


# The press of a finished night, also with another one beside it


def one_can(page, press):
    """Whether this is what the moon of Night One does."""
    return page.locator(f".nights li:first-child [data-press={press}]").count() == 1


@BOOKS
@pytest.mark.parametrize("way", ["ear", "eye"])
def test_once_more_is_by_ear_or_by_eye_as_she_last_had_it_and_what_she_left_goes_on(alone, opens, way, second):  # noqa: F811
    alone.read(page_alone_screens.a_book(), second)
    alone.be(line=alone.last - (way == "eye") * 3, furthest=alone.last, way=way).hold(*NIGHT, **LATER)
    page = opens(wait=".phone.home")
    tap(page, "restart")
    page.wait_for_selector(".page" if way == "eye" else ".phone.sheet:not(.paged)")
    assert [one["way"] for one in alone.said("restart")] == [way]
    page.wait_for_timeout(1300)
    tap(page, "leave")
    page.wait_for_selector(".phone.home")
    line = alone.you["line"]
    assert (alone.you["furthest"], alone.you["finished"]) == (alone.last, False) and line < alone.last
    assert one_can(page, "go_on") and not one_can(page, "restart")
    assert "minute" not in page.locator(".nights li:first-child").inner_text() and "Where were we?" not in everything(page)
    tap(page, "go_on")
    page.wait_for_selector(".page" if way == "eye" else ".phone.sheet:not(.paged)")
    assert line <= alone.you["line"] <= line + 1 and len(alone.said("restart")) == 1


@pytest.mark.parametrize(("way", "second"), [("ear", None), ("ear", True), ("eye", None)], ids=["ear-one_night", "ear-two", "eye-one_night"])  # by eye she reads on into the second one
def test_when_she_has_come_to_the_end_again_it_can_be_begun_once_more(alone, opens, way, second):  # noqa: F811
    """Also before the server has said so: the line is dead while she reads."""
    alone.read(page_alone_screens.a_book(), second)
    alone.be(line=alone.last, furthest=alone.last, way=way, finished=False).hold(*NIGHT, **LATER)
    page = opens(wait=".phone.home")
    assert one_can(page, "go_on")
    alone.drop(stay_away=True)
    tap(page, "go_on")
    if second:  # it would go on into the second one: she stops it at the end
        page.wait_for_selector(".the-turn", timeout=15000)
        page.wait_for_timeout(850)
        page.locator("button[data-press=pause]").click()
    page.wait_for_selector(".page" if way == "eye" else ".phone.the-end")
    page.wait_for_timeout(1300)
    tap(page, "leave")
    page.wait_for_selector(".phone.home")
    assert one_can(page, "restart") and not one_can(page, "go_on") and not alone.you["finished"]


def test_who_changes_her_language_here_reads_it_all_in_the_other(alone, opens):  # noqa: F811
    page = bring("later_cards", alone, "en", opens)
    tap(page, "language", "kn")
    page.wait_for_selector(":root[lang=kn] .phone.home")
    back = words_in("kn")["back"]
    assert page.locator(".home h1").inner_text() == back["finished"].format(night=words_in("kn")["alone"]["nights"][0]) == "ಮೈಲಿಗಲ್ಲು 1 ತಲುಪಿದಿರಿ."
    assert page.locator(".home .promise-box p").inner_text() == f"{back['greets']['sleep']} {back['cards_here']}"
    assert alone.said("language")[-1]["code"] == "kn"


# What she kept, and the foot


def test_without_a_card_there_is_nothing_to_share(alone, opens):  # noqa: F811
    page = bring("no_card", alone, "en", opens)
    assert page.locator(".wall [data-press]").evaluate_all(PRESSES) == ["shelf"] and page.locator(".main").count() == 1 and has(page, "restart")
    assert "Share" not in everything(page)


def test_what_she_kept_is_the_main_press_and_the_arrow_there_leads_back(alone, opens):  # noqa: F811
    page = bring("none_chosen", alone, "en", opens)
    assert page.locator(".main").all_inner_texts() == ["Share what you kept"]
    tap(page, "share_kept")
    page.wait_for_selector(".sending")
    tap(page, "leave_kept")
    page.wait_for_selector(".phone.home")


@pytest.mark.parametrize(("name", "lit"), [("none_chosen", []), ("later_cards", ["cards"]), ("both_lights", ["cards", "club"])])
def test_the_foot_has_its_lights(alone, opens, name, lit):  # noqa: F811
    page = bring(name, alone, "en", opens)
    assert page.locator(".tabs [data-press]:has(.due)").evaluate_all(PRESSES) == lit
    assert page.locator(".tabs [aria-current]").evaluate_all(PRESSES) == ["book"]
    tap(page, "cards")
    page.wait_for_selector(".tabs [data-press=cards][aria-current]")
    tap(page, "book")
    page.wait_for_selector(".phone.home")
