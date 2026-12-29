"""In a club: who Svaram is, until somebody has asked it; what becomes of the invitation once somebody has come, and when the phone did not copy it; the hour, where one is set; and who reads what is written there."""

import pytest

from tests.page_club_screens import FOUR, TONIGHT, WAITS, apart, apart_talk, letter, letter_not_copied, of_the_club, stands
from tests.page_hindi import LANGUAGES, speaks_the_language_of_each_test
from tests.page_letters_screens import at_the_page
from tests.page_server import FIRST
from tests.page_together_browser import browser, club, friend, phone, wait_for, words  # noqa: F401
from tests.page_together_screens import TALK, YOU
from tests.phone import words_in
from tests.test_page_club_page import tap

pytestmark = pytest.mark.browser
in_its_language = speaks_the_language_of_each_test("club")
WHO, CODES = "[data-key=who-svaram]", pytest.mark.parametrize("code", ["en", "kn"])


def there(club, phone, make, code="en", wait="main.our-club"):  # noqa: F811
    then = make(club, code)
    page = phone(locale=f"{code}-IN", wait=wait)
    if then:
        then(page)
    return page


# Who Svaram is


@CODES
@pytest.mark.parametrize("kind", ["together", "apart"])
def test_in_the_talk_it_is_said_who_svaram_is_until_this_reader_has_asked(club, phone, code, kind):  # noqa: F811
    club.be(code, "room", YOU, line=FIRST + 5).people = [friend(0), friend(2)]
    club.kind, club.discussion = kind, {**TALK, "invited_ms": 0}
    page = phone(locale=f"{code}-IN", wait=".talk")
    together = words_in(code)["together"]
    assert page.locator(WHO).inner_text() == together["who_svaram"]
    lost = page.locator("[data-key=lost]")
    assert lost.count() == 0, "one sentence, not two"
    page.evaluate("import('/page/js/keep.js').then(({ keepFor }) => keepFor(location.pathname.split('/').at(-1)).set('asked', true))")
    page.reload()
    page.wait_for_selector(".talk")
    assert page.locator(WHO).count() == 0 and lost.count() == (kind == "apart")


@pytest.mark.parametrize("speaks_up", [True, False])
@CODES
def test_in_the_room_it_is_called_the_books_helper(club, phone, code, speaks_up):  # noqa: F811
    club.be(code, "room", YOU).people = [friend(0)]
    club.speaks_up = speaks_up
    page = phone(locale=f"{code}-IN", wait=".gather")
    said, helper = page.locator(".knows").inner_text(), words_in(code)["together"]["who_svaram"].split(". ")[0]
    assert said.startswith(f"{helper}. ") and said == words_in(code)["together"]["speaks_up" if speaks_up else "speaks_when_asked"]


# The invitation


@pytest.mark.parametrize("code", LANGUAGES)
def test_when_the_phone_did_not_copy_it_the_way_on_says_what_she_did(club, phone, code):  # noqa: F811
    page = there(club, phone, letter_not_copied, code)
    starting = words_in(code)["starting"]
    assert page.locator(".foot button").all_inner_texts() == [starting["i_copied_it"], starting["copy"]]
    tap(page, "our_page")
    page.wait_for_selector(".how-far")


@pytest.mark.parametrize("code", LANGUAGES)
def test_before_anything_was_copied_nothing_says_that_it_was(club, phone, code):  # noqa: F811
    page = there(club, phone, letter, code)
    assert page.locator(".foot button").all_inner_texts() == [words_in(code)["together"]["not_now"], words_in(code)["starting"]["copy"]]


def of_her_club(kind, people):
    def make(club, code):  # noqa: F811
        at_the_page(club, code, started=True) if kind == "letters" else stands(club, code, hour=TONIGHT, kind=kind, started=True)
        club.page = {**club.page, "people": people}
    return make


WAITING = [of_the_club(2, "not_begun", **WAITS), of_the_club(3, "not_begun", **WAITS)]


@pytest.mark.parametrize("kind", ["together", "apart", "letters"])
@pytest.mark.parametrize("came", [False, True])
def test_once_somebody_has_come_the_invitation_leaves_the_row_and_stays_as_one_quiet_line(club, phone, kind, came):  # noqa: F811
    people = [of_the_club(2, "ahead"), WAITING[1]] if came else WAITING
    page = there(club, phone, of_her_club(kind, people), wait="main.our-club")
    assert page.locator(".foot [data-press=invite]").count() == (not came), "in the row"
    line = page.locator(".with-others[data-press=invite]")
    assert line.count() == came
    if came:
        assert line.inner_text() == "Send the invitation"
        page.evaluate("() => { window.shared = []; Object.defineProperty(navigator, 'share', { configurable: true, value: async (what) => void shared.push(what) }); }")
        tap(page, "invite")
        assert page.evaluate("shared.length") == 1


# The hour


@CODES
@pytest.mark.parametrize("hour", [TONIGHT, None])
def test_whoever_comes_first_is_told_the_hour_too_where_one_is_set(club, phone, code, hour):  # noqa: F811
    apart(club, code)
    club.hour = hour
    page = phone(locale=f"{code}-IN", wait="main.our-club")
    tap(page, "come_in")
    page.wait_for_selector(".only-talk")
    words = words_in(code)
    says = page.locator(".promise-box p").inner_text()
    if hour:
        clock = "8 pm" if code == "en" else "ರಾತ್ರಿ 8"
        assert says == words["club_page"]["talk_begins_before"].format(when=words["together"]["hour"]["tonight"].format(clock=clock))
    else:
        assert says == words["club_page"]["talk_begins"]
    assert page.locator("h1").inner_text().replace("\n", " ") == words["together"]["some_here"][0]


# Who reads what is written there


@pytest.mark.parametrize("code", LANGUAGES)
@pytest.mark.parametrize("door", ["invited", "open", "off", "shut", "ours"])
def test_only_in_a_club_by_invitation_it_is_said_that_its_people_alone_read_it(club, phone, code, door):  # noqa: F811
    at_the_page(club, code, people=FOUR, mine="not_begun")
    club.way_in = door
    page = phone(locale=f"{code}-IN", wait="main.our-club.writes")
    assert page.get_by_text(words_in(code)["letters"]["who_reads"]).count() == (door == "invited")


@pytest.mark.parametrize("make", [lambda club, code: stands(club, code), apart_talk])  # noqa: F811
def test_a_club_that_does_not_write_says_nothing_of_it(club, phone, make):  # noqa: F811
    page = there(club, phone, make)
    assert page.get_by_text(words_in("en")["letters"]["who_reads"]).count() == 0
