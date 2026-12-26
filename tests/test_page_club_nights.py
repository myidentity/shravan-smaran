"""The club's page where there are two nights: in which night each of them is, where that is not plain; her own place on the bar of the night she is in; the press that begins Night
Two; and the letters after each night."""

import pytest

from tests import page_club_nights_screens as screens
from tests.page_browser import LOW, PHONE
from tests.page_club_nights_screens import SCREENS, in_two, on, one_read, two_read
from tests.page_club_screens import stands
from tests.page_letters_screens import MOTHER, SHY, theirs
from tests.page_letters_server import club  # noqa: F401
from tests.page_together_browser import browser, live, phone, until, wait_for, words  # noqa: F401
from tests.page_together_screens import bring
from tests.test_page_club_page import headline, on_the_wall, presses, tap
from tests.test_page_letters_club_page import HUNG, WRITES, kept
from tests.test_page_letters_steps import STEPS

pytestmark = pytest.mark.browser
NIGHTS_NAMED = "[...document.querySelectorAll('.of-nights h2')].filter((one) => one.getBoundingClientRect().height).map((one) => one.innerText.replace(/\\s+/g, ' '))"


def opened(phone, wait="main.our-club"):  # noqa: F811
    page = phone(wait=wait)
    page.wait_for_timeout(200)  # the lines of the night have come
    return page


# ---- how far, and in which night


@pytest.mark.parametrize(("make", "wall"), [
    (one_read, {"You": "finished", "Rajesh": "on the way to Milestone Two", "Nikhil": "finished", "Meera": "a little behind you"}),
    (in_two, {"You": "6 minutes left", "Rajesh": "reached Milestone One", "Nikhil": "on the way to Milestone One", "Meera": "a little ahead of you"}),
    (two_read, {"You": "finished", "Rajesh": "reached Milestone One", "Nikhil": "on the way to Milestone One", "Meera": "a little behind you"}),
    (lambda club, code: in_two(club, code, screens.ALL_IN_TWO), {"You": "6 minutes left", "Rajesh": "a little ahead of you", "Nikhil": "finished", "Meera": "where you are"}),
    (lambda club, code: one_read(club, code, [on(0, "finished", 2), on(2, "not_begun")]), {"You": "finished", "Rajesh": "reached Milestone Two", "Nikhil": "has not begun yet"}),
], ids=["one read", "in two", "two read", "all in two", "one has finished both"])  # fmt: skip
def test_under_each_name_stands_how_far_and_in_which_night_where_it_is_another_one(club, phone, make, wall):  # noqa: F811
    make(club, "en")
    assert on_the_wall(opened(phone)) == wall


def test_in_kannada_too(club, phone):  # noqa: F811
    in_two(club, "kn")
    assert on_the_wall(opened(phone)) == {"ನೀವು": "ಇನ್ನು 6 ನಿಮಿಷ", "Rajesh": "ಮೈಲಿಗಲ್ಲು 1 ತಲುಪಿದ್ದಾರೆ", "Nikhil": "ಮೈಲಿಗಲ್ಲು 1ರ ದಾರಿಯಲ್ಲಿ", "Meera": "ನಿಮಗಿಂತ ಸ್ವಲ್ಪ ಮುಂದೆ"}


def test_the_bar_its_dots_and_the_minutes_are_of_the_night_she_is_in(club, phone):  # noqa: F811
    in_two(club, "en", screens.TWELVE, kind="together")
    page = opened(phone)
    until(page, "document.querySelectorAll('.place-of').length === 11")
    assert page.locator(".wall .meta").inner_text().split("\n") == ["Milestone Two", "6 minutes left"], "what its part is called is told at her own book alone"
    mine = page.evaluate("parseFloat(document.querySelector('.along').style.getPropertyValue('--at'))")
    where = page.evaluate("Object.fromEntries([...document.querySelectorAll('.place-of')].map((dot) => [dot.dataset.key, parseFloat(dot.style.getPropertyValue('--where'))]))")
    assert 30 < mine < 36 and where["1"] == where["3"] == 0 and where["4"] > mine and where["5"] > 90
    said = page.locator(".progress").get_attribute("aria-label")
    assert "Rajesh, reached Milestone One; Nikhil, has not begun yet; Meera, a little ahead of you; Farida, finished; Ravi, reached Milestone One; Leela, on the way to Milestone One" in said
    assert (2, "en") in club.nights_asked


@pytest.mark.parametrize(("make", "kind"), [(one_read, "apart"), (one_read, "letters"), (stands, "apart"), (stands, "letters")])
def test_who_has_not_begun_night_two_fetches_nothing_of_it(club, phone, make, kind):  # noqa: F811
    make(club, "en", kind=kind)
    page = opened(phone)
    page.wait_for_timeout(300)
    assert club.nights_asked and {number for number, _ in club.nights_asked} == {1} and "Milestone Two" not in ("" if make is one_read else words(page))


# ---- the press to her own book, where they meet


@pytest.mark.parametrize("started", [False, True])
@pytest.mark.parametrize(("make", "says"), [(one_read, "On to Milestone Two"), (in_two, "And then?"), (two_read, None)])
def test_beside_the_talk_stands_what_she_can_read_next(club, phone, make, says, started):  # noqa: F811
    make(club, "en", started=started)
    page = opened(phone)
    assert [press for press in presses(page) if press not in ("who", "when")] == [*(["invite"] if started else []), *(["read_on"] if says else []), "come_in"]
    assert page.locator("[data-press=read_on]").all_inner_texts() == ([says] if says else []) and page.locator(".main").inner_text() == "Go to the talk"


def test_it_leads_to_her_own_book_which_begins_it(club, phone):  # noqa: F811
    one_read(club, "en")
    page = opened(phone)
    page.route(f"{club.address}/", lambda route: route.fulfill(content_type="text/html", body="<title>her own book</title>"))
    tap(page, "read_on")
    page.wait_for_url("**/#go-on")


def test_while_night_two_is_not_here_who_has_finished_has_nothing_to_go_on_with(club, phone):  # noqa: F811
    stands(club, "en", kind="apart", mine="finished", begins=None)
    page = opened(phone)
    assert presses(page) == ["come_in"] and "Night" not in words(page)


def test_from_the_room_she_can_begin_it_too_and_go_on_in_it(club, phone):  # noqa: F811
    for make, says in ((one_read, "On to Milestone Two"), (in_two, "And then?")):
        make(club, "en")
        page = opened(phone)
        tap(page, "come_in")
        page.wait_for_selector(".only-talk")
        assert page.locator("[data-press=read_on]").inner_text() == says


def test_where_they_read_together_no_press_leads_past_the_others(club, phone):  # noqa: F811
    """They read Night Two together, from their room."""
    one_read(club, "en", kind="together")
    assert presses(opened(phone)) == ["come_in"]


# ---- the letters


def of(page):
    """(which step is lit, which have a tick), counted from 1."""
    steps = page.evaluate(STEPS)
    return [k + 1 for k, one in enumerate(steps) if one["lit"] == "step"], [k + 1 for k, one in enumerate(steps) if one["ticked"]]


@pytest.mark.parametrize(("name", "says", "night", "lit", "ticks", "main", "plain", "named"), [
    ("they_wait_for_her_words", "Rajesh and Nikhil have written.", "One", [3], [1], "See what they wrote", "On to Milestone Two", []),
    ("she_has_written", "Rajesh has written.", "Two", [1], [], "On to Milestone Two", "See what they wrote", []),
    ("nobody_waits", "Nobody has written yet.", "Two", [1], [], "On to Milestone Two", "Write to them", []),
    ("closed_after_two", "Rajesh has written.", "Two", [1], [], "On to Milestone Two", "Milestone One’s letters", ["After Two", "After One"]),
    ("closed_after_two_and_they_wait", "Rajesh has written.", "One", [3], [1], "Milestone One’s letters", "On to Milestone Two", ["After Two", "After One"]),
    ("reads_two_and_writes", "Rajesh has written.", "Two", [1], [], "Read on", "See what they wrote", ["After One"]),
    ("reads_two_and_it_is_closed", "Meera has written.", "Two", [1], [], "Read on", "Milestone One’s letters", ["After Two", "After One"]),
    ("two_read_nobody_has_written", "Nobody has written yet.", "Two", [2], [1], "Write to them", "Milestone One’s letters", ["After Two", "After One"]),
    ("two_read_they_have_written", "Nikhil and Meera have written.", "Two", [3], [1, 2], "See what they wrote", "Milestone One’s letters", ["After Two", "After One"]),
])  # fmt: skip
def test_the_steps_and_the_main_press_are_of_the_night_that_concerns_her(club, phone, name, says, night, lit, ticks, main, plain, named):  # noqa: F811
    SCREENS[name](club, "en")
    page = opened(phone)
    assert headline(page) == says and page.evaluate(STEPS)[0]["word"] == f"Read to Milestone {night}" and of(page) == (lit, ticks)
    assert page.locator(".main").inner_text() == main and page.locator(".wall .foot .plain").all_inner_texts() == [plain] and page.evaluate(NIGHTS_NAMED) == named


def test_when_a_friend_has_finished_night_one_too_her_words_come_before_the_next_night(club, phone):  # noqa: F811
    """He could read them at once."""
    one_read(club, "en", [on(0, "ahead", 2), on(2, "behind")], kind="letters")
    page = opened(phone)
    assert page.locator(".main").inner_text() == "Write to them" and of(page) == ([2], [1]) and page.locator(".wall .plain").all_inner_texts() == ["On to Milestone Two"]


def test_a_new_letter_after_night_one_comes_before_the_next_night_until_she_has_read_it(club, phone):  # noqa: F811
    screens.she_has_written(club, "en")
    club.new = {1}
    page = opened(phone)
    assert page.locator(".main").inner_text() == "See what they wrote"
    tap(page, "letters")
    page.wait_for_selector(".reading-letters")
    club.tell_state()
    tap(page, "letters_shut")
    page.wait_for_selector(WRITES)
    assert page.locator(".main").inner_text() == "On to Milestone Two"


def test_those_after_night_two_are_closed_and_say_who_and_those_after_night_one_open(club, phone):  # noqa: F811
    screens.closed_after_two(club, "en")
    page = opened(phone)
    assert page.evaluate(HUNG) == ["A letter of Rajesh, still closed", "A letter of Rajesh", "A letter of Nikhil", "Your letter"]
    assert "It opens when you finish" in words(page)
    tap(page, "letters")
    page.wait_for_selector(".reading-letters")
    assert page.locator(".where").inner_text() == "After Milestone One" and [message["night"] for message in club.said("letters")] == [1]


def test_each_press_opens_the_letters_of_its_own_night(club, phone):  # noqa: F811
    screens.two_read_they_have_written(club, "en")
    page = opened(phone)
    for night, name, many in ((2, "After Milestone Two", 3), (1, "After Milestone One", 2)):
        tap(page, "letters", night)
        page.wait_for_selector(".reading-letters")
        assert page.locator(".where").inner_text() == name and page.locator(".letter").count() == many
        assert ("My mother was just like this" in words(page)) is (night == 1)
        tap(page, "letters_shut")
        page.wait_for_selector(WRITES)


def test_what_she_writes_after_night_two_is_sent_for_that_night_and_stands_there(club, phone):  # noqa: F811
    screens.two_read_nobody_has_written(club, "en")
    page = opened(phone)
    tap(page, "write")
    page.wait_for_selector("#letter")
    assert page.locator(".where").inner_text() == "After Milestone Two" and "They read it when they finish." in words(page), "all have reached Milestone One, and not all this one"
    page.fill("#letter", "The lamp!")
    tap(page, "letter_send")
    page.wait_for_selector(".letter.is-hers")
    assert [message["night"] for message in club.said("send_letter")] == [2] and page.locator(".letter").count() == 1 and page.locator(".where").inner_text() == "After Milestone Two"


def test_for_who_has_finished_both_nobody_has_to_wait_to_read_what_is_written_after_night_one(club, phone):  # noqa: F811
    one_read(club, "en", [on(0, "ahead", 2), on(2, "finished", 2), on(3, "finished")], kind="letters")
    page = opened(phone)
    tap(page, "write")
    page.wait_for_selector("#letter")
    assert page.locator(".where").inner_text() == "After Milestone One" and "They read it when they finish." not in words(page)


def test_a_draft_stays_with_its_night(club, phone):  # noqa: F811
    screens.two_read_nobody_has_written(club, "en")
    page = opened(phone)
    tap(page, "write")
    page.fill("#letter", "The lamp turned red.")
    tap(page, "write_back")
    tap(page, "letters", 1)
    page.wait_for_selector(".reading-letters")
    tap(page, "write", 1)
    page.wait_for_selector("#letter")
    assert page.input_value("#letter") == "" and page.locator(".where").inner_text() == "After Milestone One"
    page.fill("#letter", "The key.")
    tap(page, "write_back")
    tap(page, "letters_shut")
    tap(page, "write")
    page.wait_for_selector("#letter")
    assert page.input_value("#letter") == "The lamp turned red."


def test_a_page_that_a_newer_one_has_replaced_says_nothing_of_the_others_nor_of_their_nights(club, phone):  # noqa: F811
    for make, main in ((screens.closed_after_two, "Write to them"), (screens.reads_two_and_it_is_closed, "Read on"), (screens.two_read_they_have_written, "Write to them")):
        make(club, "en")
        page = opened(phone)
        club.say({"t": "replaced"})
        page.wait_for_selector("h1:has-text('After Milestone')")
        number = "One" if make is screens.closed_after_two else "Two"
        assert headline(page) == f"After Milestone {number}" and page.locator(".main").inner_text() == main and page.locator(".envelope:not(.to-come)").count() == 0
        assert "Rajesh" not in words(page) and page.locator(".wall .plain").count() == 0 and page.evaluate(STEPS)[0]["word"] == f"Read to Milestone {number}"


# ---- from a night's end to the letters after that night, and what her phone keeps for it


@pytest.mark.parametrize(("make", "comes", "opens", "where"), [
    (screens.two_read_they_have_written, "letters-2", ".reading-letters", "After Milestone Two"), (screens.two_read_they_have_written, "letters", ".reading-letters", "After Milestone One"),
    (screens.two_read_nobody_has_written, "letters-2", "#letter", "After Milestone Two"), (screens.reads_two_and_writes, "letters", ".reading-letters", "After Milestone One"),
    (screens.nobody_waits, "letters", "#letter", "After Milestone One"), (screens.closed_after_two, "letters-2", WRITES, None), (screens.reads_two_and_it_is_closed, "letters-2", WRITES, None),
])  # fmt: skip
def test_she_comes_to_the_letters_after_the_night_that_has_ended(club, phone, make, comes, opens, where):  # noqa: F811
    make(club, "en")
    page = phone(wait="main", secret=comes)
    page.wait_for_selector(opens)
    page.wait_for_timeout(400)
    assert page.locator(opens).count() == 1 and page.evaluate("location.hash") == "" and "inviter" not in club.said("hello")[0]
    assert (page.locator(".where").inner_text() if where else None) == where


def test_where_the_light_that_led_her_burns_for_another_night_the_page_itself_shows_which(club, phone):  # noqa: F811
    """She has just finished Night One, after which nobody has written; the letter that lit the light came after Night Two."""
    one_read(club, "en", [on(0, "finished", 2)], kind="letters")
    theirs(club, 0, MOTHER, "en", night=2)
    club.new = {2}
    page = phone(wait="main", secret="letters")
    page.wait_for_selector(WRITES)
    page.wait_for_timeout(400)
    assert page.locator(WRITES).count() == 1 and club.said("letters") == [] and page.evaluate(NIGHTS_NAMED) == ["After Two"]


def test_the_phone_keeps_after_which_nights_somebody_had_written(club, phone):  # noqa: F811
    two_read(club, "en", kind="letters")
    club.becomes = [{"t": "who", "secret": "s3cret"}]
    page = opened(phone)
    assert (kept(page)["wrote"], kept(page)["wrote_later"]) == (False, [])
    number = theirs(club, 2, SHY, "en", night=2)
    club.tell_letters()
    page.wait_for_selector("text=Nikhil has written.")
    assert (kept(page)["wrote"], kept(page)["wrote_later"]) == (False, [2])
    club.goes(number)
    page.wait_for_selector("text=Nobody has written yet.")
    assert kept(page)["wrote_later"] == []


# ---- on the screen


def test_the_newest_night_is_seen_first_and_a_move_of_the_finger_brings_the_other(club, phone):  # noqa: F811
    for size in (PHONE, LOW):
        page = bring("two_nights_of_twelve", club, "en", phone, SCREENS, size=size)
        lefts = "[...document.querySelectorAll('.of-nights > li')].map((one) => Math.round(one.getBoundingClientRect().left))"
        first, second = page.evaluate(lefts)
        assert first == 0 and 300 < second < 380, "its edge is in view"
        page.evaluate("() => document.querySelector('.of-nights').scrollBy(200, 0)")
        until(page, f"({lefts})[1] <= 40")
        assert page.evaluate("document.scrollingElement.scrollLeft") == 0
