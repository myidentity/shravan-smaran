"""From the club's page back into her own book: it goes on at once, in the way she used last. And who she is at `/` when she came into a club first."""

import pytest

from tests.page_alone_browser import KEPT, Phones, alone, browser, has, tap  # noqa: F401
from tests.page_browser import until, wait_for
from tests.page_server import FIRST, LINK, a_night

pytestmark = pytest.mark.browser


@pytest.fixture
def comes(browser, alone):  # noqa: F811
    """A page that is opened with what stands after the address."""
    made = Phones(browser, alone)

    def come(after="#go-on", script=None, known=None):
        page = made.open(script=script, known=known)
        page.goto(f"{alone.address}/page/words/en.json")
        alone.heard.clear()
        page.goto(f"{alone.address}/{after}")
        page.wait_for_selector("button", state="attached")
        return page

    yield come
    problems = made.problems()
    made.close()
    assert problems == []


@pytest.mark.parametrize(("way", "place"), [("ear", "reading"), ("eye", "text")])
def test_her_book_goes_on_at_once_in_the_way_she_used_last(alone, comes, way, place):  # noqa: F811
    alone.be(line=FIRST + 5, way=way)
    page = comes()
    wait_for(page, lambda: alone.you["place"] == place)
    assert [message["way"] for message in alone.said("go_on")] == [way] and alone.you["line"] >= FIRST + 5
    assert page.evaluate("location.href").endswith("/"), "the sign is gone"
    page.reload()
    page.wait_for_selector("text=Where were we?")


def test_where_the_phone_holds_the_sound_back_one_tap_lets_it_be_heard(alone, comes):  # noqa: F811
    alone.be(line=FIRST + 5)
    held = "HTMLMediaElement.prototype.real = HTMLMediaElement.prototype.play; HTMLMediaElement.prototype.play = async () => { throw new DOMException('no', 'NotAllowedError'); };"
    page = comes(script=held)
    page.wait_for_selector('button[data-press="listen"]')
    page.evaluate("() => { HTMLMediaElement.prototype.play = HTMLMediaElement.prototype.real; }")
    tap(page, "listen")
    until(page, "!book().paused && book().currentTime >= 5")


@pytest.mark.parametrize(("way", "place"), [("ear", "reading"), ("eye", "text"), (None, "reading")])
def test_who_has_not_begun_is_in_the_book_at_once_from_its_first_line(alone, comes, way, place):  # noqa: F811
    """"Read to Milestone One" on the club's page: in the way she used last, and by ear where she has used none here."""
    alone.be(line=FIRST, furthest=FIRST - 1, way=way)
    page = comes()
    wait_for(page, lambda: alone.you["place"] == place)
    assert [message["way"] for message in alone.said("go_on")] == [way or "ear"] and alone.you["line"] <= FIRST + 2


def test_read_it_to_me_on_another_page_is_by_ear_whatever_she_used_last(alone, comes):  # noqa: F811
    alone.be(line=FIRST + 5, way="eye")
    page = comes("#read-to-me")
    wait_for(page, lambda: alone.you["place"] == "reading")
    assert alone.you["line"] >= FIRST + 5 and page.evaluate("location.href").endswith("/")


@pytest.mark.parametrize("who", ["nobody yet", "has finished"])
def test_and_something_is_read_to_her_whoever_she_is(alone, comes, who):  # noqa: F811
    alone.read(a_night(), None)
    if who == "has finished":
        alone.be(line=FIRST + 29, way="eye")
    page = comes("#read-to-me", known=who == "has finished")
    wait_for(page, lambda: alone.you and alone.you["place"] == "reading")
    assert alone.you["line"] <= FIRST + 2 and len(alone.said("begin")) == (who == "nobody yet")


def test_who_has_finished_or_is_nobody_finds_the_first_screen(alone, comes):  # noqa: F811
    """Where Night Two is not here: there is nothing after the one that she has finished."""
    alone.read(a_night(), None)
    alone.be(line=FIRST + 29)
    page = comes()
    page.wait_for_timeout(500)
    assert has(page, "restart") and alone.said("go_on") == []
    alone.you = None
    page = comes(known=False)
    page.wait_for_timeout(500)
    assert has(page, "begin") and alone.said("begin") == []


TWOS_FIRST, TWOS_LAST = 282, 301  # of the stand-in's nights


@pytest.mark.parametrize(("way", "place"), [("ear", "reading"), ("eye", "text")])
def test_who_has_finished_night_one_begins_night_two_at_once(alone, comes, way, place):  # noqa: F811
    """"Begin Night Two" on the club's page: by its number, at its first line, though her place is in Night One."""
    alone.be(line=FIRST + 29, way=way)
    page = comes()
    wait_for(page, lambda: alone.you["place"] == place)
    assert [(message["night"], message["way"]) for message in alone.said("go_on")] == [(2, way)] and TWOS_FIRST <= alone.you["line"] <= TWOS_FIRST + 3
    page.reload()
    page.wait_for_selector(".phone:not(.awaited)")
    page.wait_for_timeout(500)
    assert alone.you["place"] == "door" and len(alone.said("go_on")) == 1, "a page that is loaded anew begins at the first screen"


def test_also_in_the_middle_of_a_second_reading_of_night_one(alone, comes):  # noqa: F811
    alone.be(line=FIRST + 5, furthest=FIRST + 29, finished=False)
    page = comes()
    wait_for(page, lambda: alone.you["place"] == "reading")
    assert alone.said("go_on")[0]["night"] == 2 and alone.you["line"] >= TWOS_FIRST


@pytest.mark.parametrize("line", [FIRST + 5, FIRST + 29, TWOS_FIRST + 6])
def test_who_is_inside_night_two_goes_on_there_wherever_she_was_last(alone, comes, line):  # noqa: F811
    """Her club has heard Night One once more, or she has."""
    alone.be(line=line, furthest=TWOS_FIRST + 6, finished=False)
    page = comes()
    wait_for(page, lambda: alone.you["place"] == "reading")
    assert TWOS_FIRST + 6 <= alone.you["line"] <= TWOS_FIRST + 9 and alone.said("go_on")[0].get("night") == (2 if line < TWOS_FIRST else None)


def test_who_has_finished_both_finds_the_first_screen_or_goes_on_in_the_one_she_hears_again(alone, comes):  # noqa: F811
    alone.be(line=TWOS_LAST)
    page = comes()
    page.wait_for_timeout(500)
    assert has(page, "restart") and alone.said("go_on") == []
    alone.be(line=FIRST + 5, furthest=TWOS_LAST, finished=False)
    page = comes()
    wait_for(page, lambda: alone.you["place"] == "reading")
    assert FIRST + 5 <= alone.you["line"] <= FIRST + 8


def test_without_the_sign_nothing_goes_on_by_itself(alone, comes):  # noqa: F811
    alone.be(line=FIRST + 5)
    page = comes(after="")
    page.wait_for_timeout(500)
    assert has(page, "go_on") and alone.you["place"] == "door"


def test_who_has_only_heard_it_with_the_club_goes_on_by_ear(alone, comes):  # noqa: F811
    alone.be(line=FIRST + 5, way=None)
    page = comes()
    wait_for(page, lambda: alone.you["place"] == "reading")
    assert alone.said("go_on")[0]["way"] == "ear" and page.locator(".phone").count() == 1


KEEP = "(what) => import('/page/js/keep.js').then((keep) => { %s; return [localStorage.getItem('club:/'), localStorage.getItem('club:" + LINK + "')].map((one) => JSON.parse(one)); })"


@pytest.mark.parametrize(("before", "after"), [("", "of-the-club"), ("keep.keepFor('/').set('secret', 'own');", "own")])
def test_who_came_into_a_club_first_is_the_same_person_at_her_own_address(alone, comes, before, after):  # noqa: F811
    page = comes(after="", known=False)
    own, _ = page.evaluate(KEEP % f"{before} keep.keepFor('{LINK}').set('secret', 'of-the-club'); keep.useClub('{LINK}')")
    assert own["secret"] == after


def test_a_secret_that_opens_nothing_any_more_is_thrown_away_on_both(alone, comes):  # noqa: F811
    page = comes(after="", known=False)
    both = f"keep.keepFor('{LINK}').set('secret', 'one'); keep.useClub('{LINK}'); keep.isNobody(keep.keepFor('{LINK}'))"
    assert page.evaluate(KEEP % both) == [{}, {}]
    other = f"keep.keepFor('/').set('secret', 'own'); keep.keepFor('{LINK}').set('secret', 'one'); keep.isNobody(keep.keepFor('{LINK}'))"
    assert page.evaluate(KEEP % other) == [{"secret": "own"}, {}], "her own book is somebody else's matter"


def test_at_her_own_address_a_secret_the_server_does_not_know_is_thrown_away(alone, comes):  # noqa: F811
    alone.you = None
    page = comes(after="", known=True)
    until(page, f"JSON.parse(localStorage.getItem({KEPT!r}))?.secret === undefined")
    assert has(page, "begin")
