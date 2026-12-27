""""Ask Svaram" and "Done": from the tap to the end of the question, on the page of who asks and on the others'."""

import pytest

from tests.page_alone_browser import has, tap
from tests.page_browser import until, wait_for
from tests.page_talk_browser import browser, club, into_the_talk, is_open, opens, svaram, text, told, tracks  # noqa: F401
from tests.page_talk_server import ME, NUMBER

pytestmark = pytest.mark.browser
MEERA = 3


@pytest.fixture
def page(club, opens):  # noqa: F811
    return into_the_talk(club, opens, many=3)


def asks(page):
    tap(page, "ask_svaram")
    until(page, "call.told.length")
    svaram(page, "asked", person=ME)
    page.wait_for_selector('button[data-press="svaram_done"]')


def test_it_opens_the_microphone_in_the_tap_and_tells_the_server_and_svaram(page, club):  # noqa: F811
    tap(page, "ask_svaram")
    until(page, "call.published.length && call.told.length")
    assert [one["tap"] for one in page.evaluate("phone.asked")] == [True]
    assert tracks(page) == [f"talk-{NUMBER}"]
    assert page.evaluate("call.told") == [{"t": "ask", "topic": "svaram", "to": ["svaram"]}]
    wait_for(page, lambda: club.said("call_svaram"))


def test_svaram_is_said_to_listen_only_when_it_does(page):
    asks(page)
    assert text(page, ".board .by") == "One moment."
    svaram(page, "hears", people=[ME])
    page.wait_for_selector("text=Svaram is listening to you")
    assert page.locator(".bench li").first.locator(".hears").get_attribute("aria-label") == "Svaram is listening to you"


def test_only_done_and_type_instead_stand_there_until_she_presses_one(page):
    asks(page)
    assert page.evaluate("[...document.querySelectorAll('.foot button')].map((one) => one.dataset.press)") == ["type_svaram", "svaram_done"]
    tap(page, "svaram_done")
    page.wait_for_selector("text=Svaram is thinking")
    assert told(page) == ["ask", "done"]
    assert not has(page, "svaram_done") and has(page, "go_on")
    assert is_open(page), "Svaram is still writing down the last words"
    svaram(page, "thinking")
    svaram(page, "asked", person=None)
    until(page, "phone.tracks.every((track) => track.readyState === 'ended')")
    assert text(page, ".board .by") == "Svaram is thinking"


@pytest.mark.parametrize(
    ("end", "what", "says"),
    [("nothing", {}, "Svaram did not hear that. Say it again."), ("failed", {}, "Svaram could not answer that. Ask again."),
     ("quiet", {}, "The microphone was open for long, and has closed."), ("asked", {"person": None}, "")],
)  # fmt: skip
def test_every_end_that_svaram_tells_ends_it(page, end, what, says):
    asks(page)
    svaram(page, end, **what)
    page.wait_for_selector('button[data-press="ask_svaram"]')
    assert not has(page, "svaram_done") and not is_open(page)
    assert text(page, ".notice") == says


def test_a_microphone_that_was_open_before_stays_open_after(page):
    tap(page, "talk")
    until(page, "call.published.length")
    asks(page)
    svaram(page, "asked", person=None)
    page.wait_for_selector('button[data-press="stop_talking"]')
    assert is_open(page) and len(page.evaluate("phone.asked")) == 1


def test_nobody_asks_said_of_somebody_else_does_not_end_hers(page):
    tap(page, "ask_svaram")
    until(page, "call.told.length")
    svaram(page, "asked", person=None)
    page.wait_for_timeout(150)
    assert has(page, "svaram_done") and is_open(page)


def test_the_others_see_who_asks_and_may_go_on_talking(page):
    svaram(page, "asked", person=MEERA)
    page.wait_for_selector("text=Meera asks Svaram")
    assert has(page, "talk") and not has(page, "svaram_done") and not is_open(page)
    svaram(page, "thinking")
    svaram(page, "asked", person=None)
    page.wait_for_selector("text=Svaram is thinking")
    svaram(page, "spoken", q=None)
    page.wait_for_selector(".board", state="detached")


def test_a_voice_that_has_ended_does_not_end_the_next_thought(page):
    svaram(page, "says", q=5, kind="answer", text="It is a tree.", sentences=["It is a tree."])
    svaram(page, "thinking")
    svaram(page, "spoken", q=5)
    page.wait_for_timeout(100)
    assert text(page, ".board .by") == "Svaram is thinking"


def test_a_thought_ends_with_svaram_and_does_not_come_back_with_the_next_one(page):
    svaram(page, "thinking")
    page.wait_for_selector("text=Svaram is thinking")
    page.evaluate("call.part('svaram')")
    page.wait_for_selector(".board", state="detached")
    page.evaluate("call.join('svaram')")
    svaram(page, "hears", people=[])
    page.wait_for_timeout(150)
    assert page.locator(".board").count() == 0


def test_a_question_that_svaram_leaves_after_done_is_over_at_once(page):
    asks(page)
    tap(page, "svaram_done")
    page.wait_for_selector("text=Svaram is thinking")
    page.evaluate("call.part('svaram')")
    page.wait_for_selector(".board", state="detached", timeout=1000)
    assert not is_open(page) and has(page, "ask_svaram")


def test_it_never_thinks_for_more_than_twelve_seconds(club, opens):  # noqa: F811
    page = into_the_talk(club, opens, clock=True)
    svaram(page, "thinking")
    page.clock.run_for(11_000)
    assert text(page, ".board .by") == "Svaram is thinking"
    page.clock.run_for(1_500)
    assert page.locator(".board").count() == 0


def test_when_the_phone_says_no_svaram_is_asked_nothing_before_she_has_typed_it(page):
    page.evaluate("phone.answer = 'no'")
    tap(page, "ask_svaram")
    page.wait_for_selector(".talk textarea")
    page.wait_for_timeout(300)
    assert told(page) == [] and not has(page, "svaram_done") and not is_open(page)


def test_while_the_phone_asks_nobody_is_told_and_done_does_nothing(page):
    page.evaluate("phone.answer = 'wait'")
    tap(page, "ask_svaram")
    page.wait_for_selector("text=Press “Allow”")
    assert told(page) == []
    assert page.locator('button[data-press="svaram_done"]').get_attribute("aria-disabled") == "true"
    page.evaluate("phone.decide()")
    until(page, "call.told.length === 1")


def test_svaram_that_is_not_there_yet_hears_of_it_when_it_comes(club, opens):  # noqa: F811
    page = into_the_talk(club, opens, svaram=False)
    tap(page, "ask_svaram")
    until(page, "call.published.length")
    page.wait_for_timeout(100)
    assert told(page) == [] and has(page, "svaram_done")
    page.evaluate("call.join('svaram')")
    until(page, "call.told.length")
    assert told(page) == ["ask"]


def test_svaram_that_never_answers_ends_it_and_it_is_said(club, opens):  # noqa: F811
    page = into_the_talk(club, opens, svaram=False, clock=True)
    tap(page, "ask_svaram")
    until(page, "call.published.length")
    page.clock.run_for(12_500)
    page.wait_for_selector("text=That did not work. Press again.")
    assert not has(page, "svaram_done") and not is_open(page)
    page.evaluate("call.join('svaram')")
    until(page, "call.told.length === 2")
    assert told(page) == ["ask", "done"], "what was on its way is taken back"


def test_a_microphone_that_goes_by_itself_ends_the_question(page):
    asks(page)
    page.evaluate("phone.tracks.at(-1).dispatchEvent(new Event('ended'))")
    page.wait_for_selector('button[data-press="ask_svaram"]')
    assert not has(page, "svaram_done")
    tap(page, "talk")
    page.wait_for_selector('button[data-press="stop_talking"]')
    assert not has(page, "svaram_done"), "a microphone opened to talk is not the old question"


def test_when_the_money_has_ended_people_talk_on_without_svaram(page):
    tap(page, "talk")
    page.wait_for_selector('button[data-press="stop_talking"]')
    svaram(page, "asked", person=MEERA)
    svaram(page, "cannot")
    page.wait_for_selector("text=Svaram cannot join in any more today.")
    assert not has(page, "ask_svaram") and has(page, "stop_talking") and is_open(page)
    assert page.get_by_text("asks Svaram").count() == 0
