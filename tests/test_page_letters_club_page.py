"""The club's page of a club whose people write to each other: who has written, closed until she has finished, and one thing to do."""

import json

import pytest

from tests import page_letters_screens
from tests.page_browser import LOW, PHONE
from tests.page_club_screens import FOUR, TWELVE, of_the_club, stands
from tests.page_hindi import LANGUAGES
from tests.page_letters_screens import MOTHER, SHY, TREE, at_the_page, closed, theirs
from tests.page_letters_server import club  # noqa: F401
from tests.page_server import LINK
from tests.page_together_browser import browser, live, phone, until, wait_for, words  # noqa: F401
from tests.page_together_screens import bring
from tests.test_page_club_page import headline, presses, tap

pytestmark = pytest.mark.browser
HUNG = "[...document.querySelectorAll('.hang-letters li')].map((one) => one.getAttribute('aria-label'))"
WRITES = "main.our-club.writes"


def opened(phone, **more):
    return phone(wait=WRITES, **more)


def leads_to(page, press):
    with page.expect_navigation():
        tap(page, press)
    return page.evaluate("location.pathname + location.hash")


def test_who_has_not_finished_sees_who_has_written_and_nothing_of_what(club, phone):  # noqa: F811
    """The stand-in sends a word of it, as no server may: the page shows it nowhere."""
    closed(club, "en")
    real = club.nights
    club.nights = lambda: [{**real()[0], "wrote": [{**one, "words": "My mother", "number": 5551234, "sent_at": "20:15"} for one in real()[0]["wrote"]]}]
    page = opened(phone)
    assert headline(page) == "Rajesh and Nikhil have written." and page.evaluate(HUNG) == ["A letter of Rajesh, still closed", "A letter of Nikhil, still closed"]
    assert "It opens when you finish, so that nobody spoils it for you." in words(page)
    assert page.locator(".hang-letters .is-open").count() == 0 and page.locator(".hang-letters .envelope").count() == 2
    whole = page.locator("#app").inner_html()
    assert not [one for one in ("My mother", "5551234", "20:15") if one in whole]
    assert presses(page) == ["read_on"] and club.said("letters") == []


def test_read_on_leads_to_her_own_book(club, phone):  # noqa: F811
    closed(club, "en")
    assert leads_to(opened(phone), "read_on").startswith("/")


def test_there_is_no_day_no_hour_and_nowhere_to_come_in(club, phone):  # noqa: F811
    at_the_page(club, "en", started=True)
    said = words(opened(phone)).replace("Sunday readers", "")
    assert not [one for one in ("evening", "talk", "Come in", "day", "Choose", "meet") if one in said], said


def test_when_she_has_finished_they_are_open_and_the_main_press_leads_to_them(club, phone):  # noqa: F811
    at_the_page(club, "en")
    theirs(club, 0, MOTHER, "en")
    page = opened(phone)
    assert page.evaluate(HUNG) == ["A letter of Rajesh"] and page.locator(".hang-letters .is-open").count() == 1 and "It opens when" not in words(page)
    assert page.locator(".main").inner_text() == "See what they wrote" and "just like this" not in words(page)
    tap(page, "letters")
    page.wait_for_selector("text=just like this too")
    tap(page, "letters_shut")
    page.wait_for_selector(WRITES)
    assert len(club.said("letters_shut")) == 1


def test_only_she_has_written(club, phone):  # noqa: F811
    at_the_page(club, "en")
    club.has(1, TREE["en"], you=True)
    page = opened(phone)
    assert headline(page) == "You have written." and "They read it when they finish." in words(page) and page.evaluate(HUNG) == ["Your letter"]
    assert page.locator(".main").inner_text() == "See what you wrote" and presses(page) == ["letters"]


def test_nobody_has_written_and_she_has_finished(club, phone):  # noqa: F811
    at_the_page(club, "en")
    page = opened(phone)
    assert headline(page) == "Nobody has written yet." and "Will you be the first?" in words(page) and presses(page) == ["write"]
    assert page.locator(".main").inner_text() == "Write to them"


@pytest.mark.parametrize("mine", ["begun", "not_begun"])
def test_nobody_has_written_and_she_has_not_finished(club, phone, mine):  # noqa: F811
    at_the_page(club, "en", mine=mine)
    page = opened(phone)
    assert headline(page) == "Reach the milestone, then write to each other." and presses(page) == ["read_on"]


def test_an_open_page_is_told_when_somebody_writes_and_when_it_is_taken_back(club, phone):  # noqa: F811
    at_the_page(club, "en")
    page = opened(phone)
    number = theirs(club, 0, MOTHER, "en")
    club.tell_letters()
    page.wait_for_selector("text=Rajesh has written.")
    club.goes(number)
    page.wait_for_selector("text=Nobody has written yet.")
    assert page.locator(".hang-letters .is-open").count() == 0


@pytest.mark.parametrize(("many", "says"), [
    (1, "Rajesh has written."), (3, "Rajesh, Nikhil and Meera have written."), (4, "Rajesh, Nikhil and two others have written."),
    (11, "Rajesh, Nikhil and nine others have written."), (15, "Rajesh, Nikhil and many others have written."),
])  # fmt: skip
def test_how_many_have_written_is_said_in_words(club, phone, many, says):  # noqa: F811
    """More than twelve: some of them have left the club since, and others came."""
    at_the_page(club, "en", TWELVE)
    for k in range(many):
        k < 11 and theirs(club, TWELVE[k]["colour"], MOTHER, "en")
        k >= 11 and theirs(club, k - 11, MOTHER, "en", name=f"Friend {'abcd'[k - 11]}")
    page = opened(phone)
    assert headline(page) == says and len(page.evaluate(HUNG)) == min(many, 12)


def test_how_far_each_is_stands_as_dots_and_is_read_out(club, phone):  # noqa: F811
    at_the_page(club, "en", [of_the_club(0, "finished"), of_the_club(2, "finished"), of_the_club(3, "not_begun")], mine="begun")
    page = opened(phone)
    until(page, "document.querySelectorAll('.place-of').length === 3")
    assert page.locator(".progress").get_attribute("aria-label") == "How far everybody is: Rajesh, finished; Nikhil, finished; Meera, has not begun yet"
    assert page.locator(".progress").evaluate("one => one.style.getPropertyValue('--high')") == "2" and page.locator(".everybody.one-row li").count() == 4


def test_only_who_started_it_can_send_the_invitation_and_free_a_name(club, phone):  # noqa: F811
    at_the_page(club, "en", mine="begun", started=True)
    page = opened(phone)
    assert presses(page) == ["who", "who", "who", "read_on", "invite"]
    tap(page, "who", 3)
    page.wait_for_selector("text=Nikhil cannot get in?")
    tap(page, "our_page")
    page.wait_for_selector(WRITES)


def test_without_a_connection_it_says_so_in_a_row_under_the_steps(club, phone):  # noqa: F811
    closed(club, "en")
    page = opened(phone)
    club.drop(stay_away=True)
    page.evaluate("() => { const now = Date.now; Date.now = () => now() + 26000; }")
    page.wait_for_selector(".way-of-it + .meta .seeking")
    assert page.locator(".seeking").count() == 1 and "Rajesh and Nikhil have written." in headline(page)


def test_letters_that_cannot_be_opened_say_so_and_she_stays_on_the_page(club, phone):  # noqa: F811
    at_the_page(club, "en")
    theirs(club, 0, MOTHER, "en")
    club.refused.add("letters")
    page = opened(phone)
    tap(page, "letters")
    page.wait_for_selector(".notice:not(:empty)")
    assert page.locator(WRITES).count() == 1


def test_a_replaced_page_says_nothing_of_the_others_and_comes_back_by_a_press(club, phone):  # noqa: F811
    at_the_page(club, "en")
    theirs(club, 0, MOTHER, "en")
    page = opened(phone)
    tap(page, "letters")
    page.wait_for_selector("text=just like this too")
    club.say({"t": "replaced"})
    page.wait_for_selector(WRITES)
    assert "Rajesh" not in words(page) and "just like" not in words(page)
    tap(page, "write")
    wait_for(page, lambda: len(club.said("hello")) == 2)
    page.wait_for_selector(".a-letter, .writing-one")


# ---- "Leave this club", on the page of every way


@pytest.mark.parametrize("kind", ["together", "apart", "letters"])
@pytest.mark.parametrize("started", [False, True])
def test_the_clubs_name_stands_in_the_crown_beside_the_small_press_to_leave(club, phone, kind, started):  # noqa: F811
    stands(club, "en", kind=kind, started=started)
    page = phone(wait="main.our-club")
    assert page.locator(".crown .place").inner_text() == "Sunday readers" and page.locator(".plank").count() == 0
    assert page.locator(".crown [data-press=leave_club]").inner_text() == "Leave this club" and page.locator("[data-press=leave_club]").count() == 1
    tap(page, "leave_club")
    page.wait_for_selector("main.leaving")
    assert club.said("leave_club") == []


# ---- what her own page at "/" has to know


def kept(page):
    return json.loads(page.evaluate(f"localStorage.getItem('club:{LINK}')"))


def test_the_phone_keeps_that_this_club_writes_and_whether_somebody_had(club, phone):  # noqa: F811
    at_the_page(club, "en")
    club.becomes = [{"t": "who", "secret": "s3cret"}]
    page = opened(phone)
    club.has(1, TREE["en"], you=True)
    club.tell_letters()
    page.wait_for_selector("text=You have written.")
    assert kept(page)["way"] == "letters" and not kept(page)["wrote"], "she herself is nobody whose letters she can see there"
    number = theirs(club, 2, SHY, "en")
    club.tell_letters()
    page.wait_for_selector("text=Nikhil has written.")
    assert kept(page)["wrote"] is True and "Nikhil" not in json.dumps(kept(page)), "no name"
    club.goes(number)
    page.wait_for_selector("text=You have written.")
    assert kept(page)["wrote"] is False


@pytest.mark.parametrize(("wrote", "mine", "comes"), [
    (True, "finished", ".reading-letters"), (False, "finished", ".a-letter, .writing-one"), (True, "begun", WRITES), (False, "begun", WRITES),
])  # fmt: skip
def test_from_the_nights_end_the_page_opens_the_letters_or_the_writing_or_neither(club, phone, wrote, mine, comes):  # noqa: F811
    at_the_page(club, "en", FOUR, mine=mine)
    if wrote:
        theirs(club, 0, MOTHER, "en")
    page = phone(wait="main", secret="letters")
    page.wait_for_selector(comes)
    page.wait_for_timeout(500)
    assert page.locator(comes).count() == 1 and page.evaluate("location.hash") == ""
    assert "inviter" not in club.said("hello")[0], "the word is no secret of hers"
    if mine == "begun":
        assert club.said("letters") == [] and page.locator(".notice:not(:empty)").count() == 0


BEHIND = """() => {
  const wall = document.querySelector(".wall").getBoundingClientRect().top;
  return [...document.querySelectorAll(".hang-letters .its-name")].filter((one) => one.getClientRects().length).map((one) => one.getBoundingClientRect()).filter((one) => one.bottom > wall).map((one) => Math.round(one.bottom - wall));
}"""


@pytest.mark.parametrize("size", [PHONE, LOW], ids=["phone", "low"])
@pytest.mark.parametrize("code", LANGUAGES)
@pytest.mark.parametrize("name", list(page_letters_screens.SCREENS))
def test_whose_letter_it_is_can_be_read_under_it(club, phone, name, code, size):  # noqa: F811
    page = bring(name, club, code, phone, page_letters_screens.SCREENS, size=size)
    assert page.evaluate(BEHIND) == [], "the lower half of a name stands behind the wall"
