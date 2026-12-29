"""A question to Svaram in letters, in a club's talk: where the phone gives no microphone the field stands there at once, what she types goes to Svaram's own place in the call and
nowhere else, and it stays in the field until Svaram has taken it."""

import json

import pytest

from tests.page_alone_browser import has, tap
from tests.page_browser import until, wait_for
from tests.page_hindi import LANGUAGES
from tests.page_talk_browser import browser, club, into_the_talk, is_open, opens, svaram, text, told  # noqa: F401
from tests.page_talk_server import ME
from tests.phone import words_in

pytestmark = pytest.mark.browser
FIELD = ".talk textarea.ask"
WHY = "Why was the zyxomma ashamed?"


@pytest.fixture
def page(club, opens):  # noqa: F811
    return no_microphone(into_the_talk(club, opens, many=3))


def no_microphone(page, press="ask_svaram", answer="no"):
    page.evaluate("answer => (phone.answer = answer)", answer)
    tap(page, press)
    page.wait_for_selector(FIELD)
    return page


def sends(page, words=WHY):
    page.locator(FIELD).fill(words)
    tap(page, "send_svaram")


def asked(page):
    """The typed questions that left this page, each with whom it was addressed to."""
    return page.evaluate("call.told.filter(({ t }) => t === 'ask')")


def is_taken(page):
    until(page, "call.told.some(({ t }) => t === 'ask')")
    svaram(page, "taken", q=asked(page)[-1]["q"])
    page.wait_for_selector(FIELD, state="detached")


def in_the_field(page):
    return page.locator(FIELD).input_value()


# The phone says no


@pytest.mark.parametrize("press", ["ask_svaram", "talk"])
@pytest.mark.parametrize("code", LANGUAGES)
def test_the_field_stands_there_at_once_and_no_headline_over_it(club, opens, code, press):  # noqa: F811
    page = no_microphone(into_the_talk(club, opens, code), press)
    words = words_in(code)
    assert page.evaluate(f"document.activeElement === document.querySelector('{FIELD}')")
    assert page.locator("h1").count() == 0 and has(page, "back_to_talk") and has(page, "mic_again")
    assert page.locator(".no-mic").first.inner_text() == " ".join(words["alone"]["no_mic"]["refused"])
    assert page.get_by_text(words["together"]["only_svaram_reads"]).count() == (press == "talk")
    assert told(page) == [], "nobody has asked yet"


@pytest.mark.parametrize(("answer", "why"), [("no", "refused"), ("none", "none"), ("busy", "failed")])
def test_why_it_is_not_heard_is_said_as_the_phone_has_it(club, opens, answer, why):  # noqa: F811
    page = no_microphone(into_the_talk(club, opens), answer=answer)
    assert text(page, ".no-mic") == " ".join(words_in("en")["alone"]["no_mic"][why])


@pytest.mark.parametrize(("press", "open_now"), [("ask_svaram", "svaram_done"), ("talk", "stop_talking")])
def test_again_asks_the_phone_once_more_for_what_was_pressed(club, opens, press, open_now):  # noqa: F811
    page = no_microphone(into_the_talk(club, opens), press)
    page.locator(FIELD).fill("Why?")
    page.evaluate("phone.answer = 'yes'")
    tap(page, "mic_again")
    page.wait_for_selector(f'button[data-press="{open_now}"]')
    wait_for(page, lambda: is_open(page))  # the press stands there while the phone is still asked
    assert page.locator(FIELD).count() == 0
    assert [one["tap"] for one in page.evaluate("phone.asked")] == [True, True]


def test_the_arrow_leads_back_to_the_talk_and_what_she_wrote_waits_for_her(page):
    page.locator(FIELD).fill(WHY)
    tap(page, "back_to_talk")
    page.wait_for_selector('button[data-press="ask_svaram"]')
    assert page.locator(FIELD).count() == 0 and has(page, "go_on") and has(page, "leave")
    no_microphone(page)
    assert in_the_field(page) == WHY


# Where it goes


def test_it_goes_to_svarams_own_place_alone_and_no_word_of_it_to_the_server(page, club):  # noqa: F811
    sends(page)
    is_taken(page)
    ((question),) = asked(page)
    assert (question["text"], question["to"], question["topic"]) == (WHY, ["svaram"], "svaram") and isinstance(question["q"], int)
    assert "zyxomma" not in json.dumps(club.heard) and "zyxomma" not in json.dumps(club.state())
    assert all(one["to"] == ["svaram"] for one in page.evaluate("call.told"))
    assert "zyxomma" not in page.evaluate("JSON.stringify([localStorage, sessionStorage, location.href])")
    wait_for(page, lambda: club.said("call_svaram"))


def test_her_answer_comes_where_a_spoken_one_does_and_the_field_is_empty_after_it(page):
    sends(page)
    is_taken(page)
    page.wait_for_selector("text=Svaram is thinking")
    svaram(page, "asked", person=ME)
    svaram(page, "thinking")
    svaram(page, "asked", person=None)
    svaram(page, "says", q=5, kind="answer", text="Others might laugh.", sentences=["Others might laugh."])
    page.wait_for_selector(".board h1")
    assert text(page, ".board h1") == "Others might laugh." and page.locator(FIELD).count() == 0
    no_microphone(page)
    assert in_the_field(page) == ""


def test_three_hundred_letters_and_no_more_and_nothing_is_sent_that_is_empty(page):
    tap(page, "send_svaram")
    page.locator(FIELD).press("Enter")
    assert told(page) == []
    page.locator(FIELD).focus()
    page.keyboard.insert_text("ಕ" * 310)
    page.locator(FIELD).press("Enter")
    until(page, "call.told.length")
    assert len(asked(page)[0]["text"]) == 300


# Until it is taken


def test_it_stays_in_the_field_until_svaram_has_taken_it_and_is_sent_once(page):
    sends(page)
    until(page, "call.told.length")
    page.evaluate("document.querySelector('[data-press=send_svaram]').click()")
    svaram(page, "taken", q=1)
    page.wait_for_timeout(200)
    assert in_the_field(page) == WHY and len(asked(page)) == 1
    is_taken(page)


def test_when_svaram_is_not_there_her_words_wait_in_the_field_and_go_when_it_comes(club, opens):  # noqa: F811
    page = no_microphone(into_the_talk(club, opens, svaram=False))
    sends(page)
    page.wait_for_timeout(300)
    assert told(page) == [] and in_the_field(page) == WHY
    page.evaluate("call.join('svaram')")
    is_taken(page)
    assert [one["text"] for one in asked(page)] == [WHY]


def test_when_svaram_never_comes_it_is_said_and_her_words_are_still_there(club, opens):  # noqa: F811
    page = no_microphone(into_the_talk(club, opens, svaram=False, clock=True))
    page.locator(FIELD).fill(WHY)
    page.clock.run_for(900)
    page.locator('button[data-press="send_svaram"]').click()
    page.clock.run_for(12_500)
    page.wait_for_selector("text=That did not work. Press again.")
    assert in_the_field(page) == WHY
    page.evaluate("call.join('svaram')")
    page.clock.run_for(500)
    assert told(page) == [], "what she may be changing now is not sent behind her back"
    page.locator('button[data-press="send_svaram"]').click()
    page.clock.run_for(500)
    assert [one["text"] for one in asked(page)] == [WHY]


def test_when_svaram_takes_it_and_never_answers_her_words_come_back(club, opens):  # noqa: F811
    page = no_microphone(into_the_talk(club, opens, clock=True))
    page.locator(FIELD).fill(WHY)
    page.clock.run_for(900)
    page.locator('button[data-press="send_svaram"]').click()
    is_taken(page)
    page.clock.run_for(30_500)
    page.wait_for_selector("text=That did not work. Press again.")
    assert in_the_field(page) == WHY


def test_a_worker_of_before_does_not_know_typed_questions_and_her_words_are_not_lost(club, opens):  # noqa: F811
    """It takes the message for "Ask Svaram", waits ten seconds for a microphone, and says that it heard nothing. It never says that it has taken it."""
    page = no_microphone(into_the_talk(club, opens, clock=True))
    page.locator(FIELD).fill(WHY)
    page.clock.run_for(900)
    page.locator('button[data-press="send_svaram"]').click()
    svaram(page, "asked", person=ME)
    page.clock.run_for(10_000)
    svaram(page, "asked", person=None)
    svaram(page, "nothing")
    page.clock.run_for(2_500)
    page.wait_for_selector("text=That did not work. Press again.")
    assert in_the_field(page) == WHY


def test_a_question_that_failed_stands_in_the_field_again(page):
    sends(page)
    is_taken(page)
    svaram(page, "failed")
    page.wait_for_selector("text=Svaram could not answer that. Ask again.")
    assert in_the_field(page) == WHY


def test_a_fact_that_is_put_right_meanwhile_does_not_take_her_words(page):
    page.locator(FIELD).fill(WHY)
    svaram(page, "says", q=6, kind="fact", text="The book has it this way:", sentences=["The book has it this way:"], line=256, quote="My mother was ill.", person=3)
    page.wait_for_timeout(200)
    assert in_the_field(page) == WHY


# While it listens, and what ends the field


def test_while_svaram_listens_she_can_type_instead_and_the_microphone_closes(club, opens):  # noqa: F811
    page = into_the_talk(club, opens, many=3)
    tap(page, "ask_svaram")
    until(page, "call.published.length")
    svaram(page, "asked", person=ME)
    tap(page, "type_svaram")
    page.wait_for_selector(FIELD)
    assert not is_open(page) and not has(page, "mic_again") and page.locator(".no-mic").count() == 0
    svaram(page, "asked", person=None)
    sends(page)
    is_taken(page)
    assert [("text" in one) for one in asked(page)] == [False, True]


def test_type_instead_before_svaram_is_there_takes_the_spoken_question_back(club, opens):  # noqa: F811
    page = into_the_talk(club, opens, svaram=False)
    tap(page, "ask_svaram")
    until(page, "call.published.length")
    tap(page, "type_svaram")
    page.wait_for_selector(FIELD)
    page.evaluate("call.join('svaram')")
    page.wait_for_timeout(200)
    assert told(page) == []


def test_where_svaram_can_no_more_there_is_no_field(page):
    svaram(page, "cannot")
    page.wait_for_selector("text=Svaram cannot join in any more today.")
    assert page.locator(FIELD).count() == 0
    tap(page, "talk")
    page.wait_for_selector("h1:has-text('The microphone is off.')")
    assert page.locator(FIELD).count() == 0 and has(page, "listen_only")


def test_where_the_talking_of_the_day_is_over_there_is_no_field(page, club):  # noqa: F811
    club.tell_state(enough=True)
    page.wait_for_selector(FIELD, state="detached")


# A sign of life


def test_while_she_types_the_server_hears_every_twenty_seconds_that_she_is_there(club, opens):  # noqa: F811
    page = no_microphone(into_the_talk(club, opens, clock=True))
    before = club.stirs
    for _ in range(60):  # two minutes, a letter every two seconds
        page.locator(FIELD).press("a")
        page.clock.run_for(2000)
        club.say({"t": "here"})  # as the server does every ten seconds
        page.wait_for_timeout(20)
    wait_for(page, lambda: club.stirs - before >= 5)
    assert club.stirs - before <= 6


def test_somebody_else_who_asks_sees_as_ever_that_they_ask_and_not_what(club, opens):  # noqa: F811
    page = into_the_talk(club, opens, many=3)
    svaram(page, "asked", person=3)
    page.wait_for_selector("text=Meera asks Svaram")
    assert page.locator(FIELD).count() == 0


def test_the_arrow_while_her_words_are_on_their_way_leads_back_and_no_field_opens_by_itself_later(club, opens):  # noqa: F811
    page = no_microphone(into_the_talk(club, opens, clock=True))
    page.locator(FIELD).fill(WHY)
    page.clock.run_for(900)
    page.locator('button[data-press="send_svaram"]').click()
    page.clock.run_for(900)
    page.locator('button[data-press="back_to_talk"]').click()
    page.wait_for_selector('button[data-press="ask_svaram"]')
    page.clock.run_for(40_000)
    assert page.locator(FIELD).count() == 0 and page.get_by_text("That did not work").count() == 0
    page.locator('button[data-press="ask_svaram"]').click()
    page.wait_for_selector(FIELD)
    assert in_the_field(page) == WHY and page.locator(FIELD).get_attribute("readonly") is None


UNSETTLED = """() => { let times = 0; Object.defineProperty(HTMLTextAreaElement.prototype, "scrollHeight", { configurable: true, get: () => (times++ % 2 ? 41 : 57) }); }"""


def test_a_field_that_measures_differently_after_each_drawing_does_not_stop_the_page(club, opens):  # noqa: F811
    """On a low phone a drawing may set the words smaller, and then the field is lower, and then they have room again as they were: it settles at the higher one."""
    page = no_microphone(into_the_talk(club, opens))
    page.evaluate(UNSETTLED)
    page.locator(FIELD).fill("Why did he not go round the tree?")
    page.wait_for_timeout(200)
    page.locator(FIELD).press("End")
    page.keyboard.type(" And then?")
    assert in_the_field(page) == "Why did he not go round the tree? And then?" and page.locator(FIELD).evaluate("one => one.style.height") == "59px", "the higher one, and the line under it"
    sends(page, WHY)
    is_taken(page)
