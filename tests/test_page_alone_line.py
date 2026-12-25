"""The line to the server dies and comes back; a newer page takes the place of an older one; what is used up; coming back."""

import pytest

from tests.page_alone_browser import STILL, alone, browser, has, heard_of, opens, scroll_to, seen, settle, tap  # noqa: F401
from tests.page_browser import until, wait_for
from tests.page_server import FIRST, a_night

pytestmark = pytest.mark.browser


def reads(page):
    until(page, "!book().paused && book().currentTime > 0.2")


def test_the_book_plays_on_and_its_line_is_told_when_the_line_is_back(alone, opens):
    page = opens()
    tap(page, "begin", "ear")
    reads(page)
    alone.drop(stay_away=True)
    until(page, "book().currentTime > 3.3")
    assert alone.you["line"] < FIRST + 3
    alone.open = True
    wait_for(page, lambda: alone.you["line"] >= FIRST + 3, seconds=8)
    assert alone.said("hello")[1]["fresh"] is False and not page.evaluate("book().paused")
    assert alone.made == 1


def test_a_book_that_begins_without_a_line_makes_her_a_person_when_it_is_back(alone, opens):
    page = opens()
    page.wait_for_timeout(300)
    alone.drop(stay_away=True)
    tap(page, "begin", "ear")
    reads(page)
    page.wait_for_timeout(3300)  # the press has given up
    assert alone.made == 0 and not page.evaluate("book().paused")
    alone.open = True
    wait_for(page, lambda: alone.you and alone.you["line"] >= FIRST + 3, seconds=8)
    assert alone.made == 1


def test_a_stop_that_the_server_did_not_hear_is_told_when_the_line_is_back(alone, opens):
    alone.be(line=FIRST + 2)
    page = opens()
    tap(page, "go_on")
    reads(page)
    alone.drop(stay_away=True)
    tap(page, "pause")
    assert page.evaluate("book().paused")
    page.wait_for_selector("text=Your place is kept.")
    alone.open = True
    wait_for(page, lambda: alone.you["place"] == "paused", seconds=8)
    assert page.evaluate("book().paused")


def test_changing_over_without_a_line_works_and_is_told(alone, opens):
    alone.read(a_night(lines=60))
    alone.be(line=FIRST + 2)
    page = opens()
    settle(page)
    tap(page, "go_on")
    reads(page)
    alone.drop(stay_away=True)
    tap(page, "read")
    page.wait_for_selector(".page")
    page.wait_for_timeout(STILL)
    many = len(seen(page))
    scroll_to(page, seen(page)[-1])  # she reads on for two screens
    page.wait_for_timeout(STILL)
    scroll_to(page, seen(page)[-1])
    page.wait_for_timeout(STILL)
    here = seen(page)
    assert here[0] > FIRST + 2 + many
    alone.open = True
    wait_for(page, lambda: alone.you["place"] == "text", seconds=8)
    wait_for(page, lambda: (alone.you["line"], alone.you["furthest"]) == (here[0], here[-1]))


def test_leaving_without_a_line_is_told_and_the_book_does_not_begin_again(alone, opens):
    alone.be(line=FIRST + 2)
    page = opens()
    tap(page, "go_on")
    reads(page)
    alone.drop(stay_away=True)
    tap(page, "leave")
    page.wait_for_selector("text=Where were we?")
    alone.open = True
    wait_for(page, lambda: alone.you["place"] == "door", seconds=8)
    assert page.evaluate("book().paused")


def test_a_newer_page_takes_over_and_this_one_comes_back_on_a_press(alone, opens):
    alone.be(line=FIRST + 2)
    page = opens()
    tap(page, "go_on")
    reads(page)
    alone.say({"t": "replaced"})
    page.wait_for_selector("text=Where were we?")
    assert page.evaluate("book().paused")
    page.wait_for_timeout(800)
    assert len(alone.said("hello")) == 1
    alone.be(line=FIRST + 9)  # the newer page has read on
    tap(page, "go_on")
    wait_for(page, lambda: alone.you["place"] == "reading" and alone.said("hello")[-1]["fresh"])
    until(page, "!book().paused && book().currentTime >= 9")


def test_a_microphone_that_is_open_when_the_line_dies_does_not_stay_open(alone, opens):
    alone.be(line=FIRST + 2)
    page = opens()
    tap(page, "go_on")
    tap(page, "ask")
    until(page, "window.call?.published.length > 0")
    alone.drop(stay_away=True)
    alone.move("paused")
    alone.open = True
    until(page, "phone.tracks.every((track) => track.readyState === 'ended')")
    page.wait_for_selector('button[data-press="go_on"]')


# Coming back


def test_where_were_we_shows_the_last_two_lines_she_had_reached(alone, opens):
    texts = {"en": {FIRST + k: f"Sentence {k}." for k in range(30)}, "kn": {FIRST + k: f"ವಾಕ್ಯ {k}." for k in range(30)}}
    alone.read(a_night(texts=texts))
    alone.be(line=FIRST + 8, furthest=FIRST + 12)
    page = opens()
    page.wait_for_selector("text=Where were we?")
    assert page.locator(".own-words").all_inner_texts() == ["Sentence 7.", "Sentence 8."]
    tap(page, "language", "kn")
    page.wait_for_selector("text=ವಾಕ್ಯ 8.")
    assert page.locator(".own-words").all_inner_texts() == ["ವಾಕ್ಯ 7.", "ವಾಕ್ಯ 8."]
    wait_for(page, lambda: alone.you["language"] == "kn")
    assert (alone.you["line"], alone.you["furthest"]) == (FIRST + 8, FIRST + 12)


def test_whoever_has_reached_nothing_sees_no_where_were_we(alone, opens):
    alone.be(line=FIRST, furthest=FIRST - 1)
    page = opens()
    page.wait_for_selector("text=Read it to me")
    assert page.locator("text=Where were we?").count() == 0
    tap(page, "begin", "eye")
    wait_for(page, lambda: alone.you["place"] == "text")
    assert alone.made == 0


@pytest.mark.parametrize(("way", "place", "other"), [("ear", "reading", "read"), ("eye", "text", "listen_on")])
def test_it_offers_the_way_she_used_last_and_the_other_beside_it(alone, opens, way, place, other):
    alone.be(line=FIRST + 5, way=way)
    page = opens()
    page.wait_for_selector("text=Where were we?")
    assert has(page, other) and has(page, "restart")
    tap(page, "go_on")
    wait_for(page, lambda: alone.you["place"] == place)
    if way == "ear":
        until(page, "!book().paused && book().currentTime >= 5")
    else:
        assert seen(page)[0] == FIRST + 5


def test_a_page_opened_again_goes_on_where_she_was(alone, opens):
    page = opens()
    tap(page, "begin", "ear")
    wait_for(page, lambda: alone.you["line"] >= FIRST + 3)
    page.reload()
    page.wait_for_selector("text=Where were we?")
    assert alone.you["place"] == "door" and page.evaluate("sounds.every((sound) => sound.paused)")
    line = alone.you["line"]
    tap(page, "go_on")
    until(page, f"!book().paused && book().currentTime >= {line - FIRST}")
    assert alone.made == 1


# What is used up


def test_talking_that_is_over_leads_to_typing_and_opens_no_microphone(alone, opens):
    alone.be(line=FIRST + 2)
    alone.over = "talk"
    page = opens()
    tap(page, "go_on")
    tap(page, "ask")
    page.wait_for_selector("text=Talking is over for today.")
    page.wait_for_selector("text=You can still type your question.")
    assert page.evaluate("phone.asked.length") == 0 and alone.said("ask") == []
    wait_for(page, lambda: alone.you["place"] == "paused")
    tap(page, "type")
    page.wait_for_selector("textarea")
    assert not has(page, "speak")


@pytest.mark.parametrize(("why", "sentence"), [("talk", "Talking is over for today."), ("calls", "Talking does not work right now.")])
def test_a_refused_call_says_why_and_the_microphone_is_off(alone, opens, why, sentence):
    alone.be(line=FIRST + 2)
    alone.why = {"ask": why}
    page = opens()
    tap(page, "go_on")
    tap(page, "ask")
    page.wait_for_selector(f"text={sentence}")
    until(page, "phone.tracks.every((track) => track.readyState === 'ended')")
    wait_for(page, lambda: alone.you["place"] == "paused")
    tap(page, "go_on")
    reads(page)


def test_no_more_questions_never_stops_the_book(alone, opens):
    alone.be(line=FIRST + 2)
    page = opens()
    tap(page, "go_on")
    reads(page)
    alone.why = {"ask": "all"}  # the page does not know it yet
    tap(page, "ask")
    page.wait_for_selector("text=No more questions today. The book reads on, and tomorrow you can ask again.")
    until(page, "!book().paused")
    alone.tell_state(over="all")
    tap(page, "ask")
    page.wait_for_selector("text=No more questions today.")
    assert not page.evaluate("book().paused") and len(alone.said("ask")) == 1
    until(page, "phone.tracks.every((track) => track.readyState === 'ended')")


@pytest.mark.parametrize(("why", "sentence"), [("all", "No more questions today."), ("busy", "One moment. Press again in a minute.")])
def test_a_question_in_writing_that_is_refused_says_why(alone, opens, why, sentence):
    alone.be(line=FIRST + 2, way="eye")
    alone.why = {"typed": why}
    page = opens()
    tap(page, "go_on")
    tap(page, "ask")
    page.locator("textarea").fill("Who?")
    tap(page, "send")
    page.wait_for_selector(f"text={sentence}")
    if why == "busy":
        assert page.locator("textarea").input_value() == "Who?"
    else:
        tap(page, "go_on")
        page.wait_for_selector(".page")


def test_money_that_ends_on_the_way_says_the_same(alone, opens):
    alone.be(line=FIRST + 2, way="eye")
    alone.answer = {"kind": "over", "text": "", "book": None, "sound": None}
    page = opens()
    tap(page, "go_on")
    tap(page, "ask")
    page.locator("textarea").fill("Who?")
    tap(page, "send")
    page.wait_for_selector("text=No more questions today.")


def test_talking_that_ends_in_mid_question_leaves_her_words_in_the_field(alone, opens):
    alone.be(line=FIRST + 2)
    page = opens()
    tap(page, "go_on")
    tap(page, "ask")
    until(page, "window.call?.published.length > 0")
    page.evaluate("ask => call.svaram({ t: 'heard', ask, text: 'What is his mother' })", alone.asks)
    page.wait_for_selector("h1:text('What is his mother')")
    alone.over = "talk"
    alone.move("paused")
    page.wait_for_selector("textarea")
    assert page.locator("textarea").input_value() == "What is his mother"
    page.wait_for_selector("text=Talking is over for today.")
    until(page, "phone.tracks.every((track) => track.readyState === 'ended')")
    tap(page, "send")
    page.wait_for_selector("text=She has malaria.")


@pytest.mark.parametrize(("why", "sentence"), [("people", "One moment. Press again in a minute."), ("people_today", "That is all for today. Come back tomorrow.")])
def test_too_many_new_people_leaves_her_at_the_first_screen(alone, opens, why, sentence):
    alone.why = {"begin": why}
    page = opens()
    tap(page, "begin", "ear")
    page.wait_for_selector(f"text={sentence}")
    assert page.evaluate("book().paused") and has(page, "begin")
    alone.why = {}
    tap(page, "begin", "ear")
    reads(page)
    wait_for(page, lambda: alone.made == 1)
    assert heard_of(alone, "begin") == ["begin", "begin"]
