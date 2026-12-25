"""The invitation to a talk, over the book that reads on; and the sentence that says why a talk has ended."""

import pytest

from tests.page_alone_browser import has, tap
from tests.page_browser import until, wait_for
from tests.page_server import FIRST
from tests.page_talk_browser import browser, club, into_the_talk, opens, text  # noqa: F401
from tests.page_talk_server import a_club

pytestmark = pytest.mark.browser


def listens(club, opens, **phone):  # noqa: F811
    """The book is being read to this reader."""
    club.be("en", "paused", "Asha").people = a_club(3)
    page = opens(**phone)
    tap(page, "go_on")
    wait_for(page, lambda: club.said("go_on"))
    until(page, "book() && !book().paused")
    return page


def test_somebody_wants_to_talk_and_the_book_reads_on(club, opens):  # noqa: F811
    page = listens(club, opens)
    assert page.locator(".asks-you").count() == 0
    club.opens(by=3, invited_ms=30_000).tell_state()
    page.wait_for_selector("text=Meera wants to talk")
    assert [one for one in ("join", "not_now", "pause", "ask") if has(page, one)] == ["join", "not_now"]
    before = page.evaluate("book().currentTime")
    page.wait_for_timeout(300)
    assert page.evaluate("book().currentTime") > before and page.evaluate("phone.asked") == []
    assert page.locator(".now").is_visible()


def test_join_leads_to_the_talk_and_the_book_falls_silent(club, opens):  # noqa: F811
    page = listens(club, opens)
    club.opens(invited_ms=30_000).tell_state()
    tap(page, "join")
    page.wait_for_selector(".talk")
    assert club.said("join")[0]["line"] >= FIRST
    assert page.evaluate("book().paused")


def test_not_now_puts_it_away_and_the_book_reads_on(club, opens):  # noqa: F811
    page = listens(club, opens)
    club.opens(invited_ms=30_000).tell_state()
    tap(page, "not_now")
    page.wait_for_selector(".asks-you", state="detached")
    assert club.said("not_now") and has(page, "pause") and not page.evaluate("book().paused")


def test_after_thirty_seconds_it_goes_by_itself(club, opens):  # noqa: F811
    club.be("en", "paused", "Asha").people = a_club(3)
    page = opens(clock=True)
    club.opens(invited_ms=30_000).tell_state()
    page.wait_for_selector(".asks-you")
    for _ in range(3):
        page.clock.run_for(9_600)
        club.say({"t": "here"})  # as the server does: a line that says nothing is made anew
    assert page.locator(".asks-you").count() == 1
    page.clock.run_for(1_500)
    page.wait_for_selector(".asks-you", state="detached")
    assert has(page, "go_on") and not club.said("not_now")


@pytest.mark.parametrize(("line", "ahead"), [(FIRST + 5, False), (FIRST + 6, True)])
def test_it_says_when_the_talk_goes_further_than_this_reader_has_come(club, opens, line, ahead):  # noqa: F811
    club.be("en", "paused", "Asha", line=FIRST + 5).people = a_club(3)
    club.opens(line=line, invited_ms=30_000)
    page = opens()
    page.wait_for_selector(".asks-you")
    assert (text(page, ".asks-you .about") == "They are a little ahead of you.") is ahead


@pytest.mark.parametrize(
    ("lines", "says"),
    [((FIRST + 8, FIRST + 8), True), ((FIRST + 8, FIRST + 5), False), ((FIRST + 1, FIRST + 2), False)],
    ids=["all of them are", "one is where they are", "all of them are behind"],
)
def test_it_never_says_that_the_others_are_ahead_when_the_bar_under_it_shows_something_else(club, opens, lines, says):  # noqa: F811
    club.be("en", "paused", "Asha", line=FIRST + 5)
    asker, *others = a_club(4)
    club.people = [asker, *({**one, "place": "reading", "line": line} for one, line in zip(others, lines, strict=True))]
    club.opens(line=FIRST + 8, invited_ms=30_000)
    page = opens()
    page.wait_for_selector(".asks-you .place-of >> nth=1")
    assert text(page, ".asks-you .about") == ("They are a little ahead of you." if says else "The book waits while you talk.")


def test_how_far_the_others_are_stands_on_its_bar_too(club, opens):  # noqa: F811
    club.be("en", "paused", "Asha", line=FIRST + 5)
    whoever = [{**one, "place": place, "line": line} for one, place, line in zip(
        a_club(4), ("room", "reading", "paused"), (FIRST + 8, FIRST + 8, FIRST + 5), strict=True)]  # fmt: skip
    club.people = whoever
    club.opens(invited_ms=30_000)
    page = opens()
    page.wait_for_selector(".asks-you .place-of >> nth=1")
    assert page.locator(".asks-you .place-of").evaluate_all("(all) => all.map((one) => one.dataset.key)") == ["3", "4"]
    assert page.locator(".asks-you .progress").get_attribute("aria-label") == "How far everybody is: Meera, a little ahead; Nikhil, where you are"


def test_somebody_without_a_name_is_a_guest(club, opens):  # noqa: F811
    club.be("en", "paused", "Asha").people = [{**one, "name": ""} for one in a_club(2)]
    club.opens(invited_ms=30_000)
    page = opens()
    page.wait_for_selector("text=Guest wants to talk")


ALONE = ("one_left", "nobody_came")


@pytest.mark.parametrize("why", ALONE)
def test_nobody_is_said_to_have_gone_while_somebody_is_here(club, opens, why):  # noqa: F811
    page = into_the_talk(club, opens, many=3)
    club.ends(why)
    page.wait_for_selector(".gather")
    assert page.locator(".note").count() == 0 and page.locator(".knows").count() == 1
    club.tell_state(people=[])
    page.evaluate("['p-1', 'p-3'].forEach((id) => call.part(id))")
    page.wait_for_selector(".note")


@pytest.mark.parametrize(
    ("why", "says"),
    [("one_left", "The others have gone. The talk is over."), ("nobody_came", "Nobody came this time."),
     ("quiet", "It has gone quiet. The talk is over."), ("too_long", "That was a long talk. It is over.")],
)  # fmt: skip
def test_one_sentence_says_why_it_is_over_and_a_new_one_can_begin(club, opens, why, says):  # noqa: F811
    club.may_discuss = True
    page = into_the_talk(club, opens, many=3)
    club.you["in_book"] = False  # they came before the book had begun for them
    if why in ALONE:
        club.people = [{**one, "place": "reading"} for one in club.people]
        page.evaluate("['p-1', 'p-3'].forEach((id) => call.part(id))")
    club.ends(why)
    page.wait_for_selector(f"text={says}")
    assert page.locator(".talk").count() == 0
    tap(page, "discuss")
    page.wait_for_selector(".talk")
    assert club.said("discuss")
