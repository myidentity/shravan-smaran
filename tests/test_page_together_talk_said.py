"""What Svaram says to all: on the board that hangs from the tree, with the book's own sentence under a fact; and who is believed."""

import pytest

from tests.page_alone_browser import has, tap
from tests.page_browser import until, wait_for
from tests.page_talk_browser import browser, club, into_the_talk, is_open, opens, svaram, text  # noqa: F401
from tests.page_talk_screens import QUOTE, THIS_WAY, a_fact, says
from tests.page_talk_server import ME, NUMBER, a_club

pytestmark = pytest.mark.browser
MEERA = 3


@pytest.fixture
def page(club, opens):  # noqa: F811
    return into_the_talk(club, opens, many=3)


def test_a_fact_hangs_there_with_the_books_own_sentence_under_it(page):
    a_fact(page, "en")
    assert text(page, ".board h1") == THIS_WAY["en"]
    assert text(page, ".rests .leaf") == QUOTE["en"]
    assert page.locator(".rests").get_attribute("aria-label") == "The book"
    sizes = page.evaluate("['.board h1', '.rests p'].map((one) => parseFloat(getComputedStyle(document.querySelector(one)).fontSize))")
    assert sizes[0] < sizes[1], "the book's sentence is what is to be read"


def test_an_answer_has_no_sentence_of_the_book_under_it(page):
    says(page, "answer", ["It is a tree."], quote=QUOTE["en"], line=253)
    assert text(page, ".board h1") == "It is a tree."
    assert page.locator(".rests").count() == 0


def test_a_fact_shows_whose_words_it_answers_and_no_other_word_of_svarams_does(page, club):  # noqa: F811
    says(page, "fact", [THIS_WAY["en"]], line=253, quote=QUOTE["en"], person=MEERA)
    window = page.locator(".board .by .face")
    assert window.get_attribute("aria-label") == "To Meera" and window.locator("svg").count() == 1
    svaram(page, "thinking")
    page.wait_for_selector("text=Svaram is thinking")
    assert window.count() == 0, "what it thinks about is not hers"
    says(page, "fact", [THIS_WAY["en"]], q=8, line=253, quote=QUOTE["en"], person=ME)
    assert window.get_attribute("aria-label") == "To you"
    says(page, "answer", ["It is a tree."], q=9, person=MEERA)
    assert window.count() == 0
    says(page, "fact", [THIS_WAY["en"]], q=10, line=253, quote=QUOTE["en"])
    assert window.count() == 0 and page.locator(".rests").count() == 1, "from a worker that does not say whose"


def test_the_words_stay_until_the_next_come(page):
    a_fact(page, "en", q=7)
    svaram(page, "spoken", q=7)
    svaram(page, "asked", person=MEERA)
    svaram(page, "thinking")
    page.wait_for_timeout(100)
    assert text(page, ".board h1") == THIS_WAY["en"]
    svaram(page, "asked", person=None)
    says(page, "answer", ["It is a tree."], q=8)
    assert text(page, ".board h1") == "It is a tree." and text(page, ".board .by") == "Svaram"


def test_what_looks_like_a_tag_stands_there_as_letters(page):
    nasty = "<img src=x onerror='window.broken = 1'>"
    says(page, "fact", [nasty, nasty], quote=f"{nasty} & so on")
    assert text(page, ".board h1") == nasty and text(page, ".board .answer") == nasty and text(page, ".rests .leaf") == f"{nasty} & so on"
    assert page.locator("#app img").count() == 0 and page.evaluate("window.broken === undefined")


@pytest.mark.parametrize("who", ["p-3", "p-1"])
def test_somebody_elses_message_that_says_it_is_svarams_changes_nothing(page, who):
    before = page.evaluate("document.getElementById('app').innerHTML")
    for message in (
        {"t": "says", "q": 9, "kind": "fact", "text": "No.", "sentences": ["No."], "quote": "No."}, {"t": "asked", "person": MEERA}, {"t": "thinking"},
        {"t": "hears", "people": [1]}, {"t": "cannot"}, {"t": "failed"}, {"t": "quiet"}, {"t": "nothing"},
    ):  # fmt: skip
        page.evaluate("([who, message]) => call.says(who, message)", [who, {"discussion": NUMBER, **message}])
    page.wait_for_timeout(150)
    assert page.evaluate("document.getElementById('app').innerHTML") == before


def test_a_message_of_an_older_talk_changes_nothing(page):
    svaram(page, "says", discussion=NUMBER - 1, q=9, kind="answer", text="No.", sentences=["No."])
    svaram(page, "cannot", discussion=NUMBER - 1)
    page.wait_for_timeout(100)
    assert page.locator(".board").count() == 0 and has(page, "ask_svaram")


def test_the_next_talk_begins_with_nothing_of_the_last(page, club):  # noqa: F811
    a_fact(page, "en")
    svaram(page, "cannot")
    club.opens(number=77).tell_state()
    page.wait_for_selector(".board", state="detached")
    page.wait_for_selector('button[data-press="ask_svaram"]')


def test_a_message_that_makes_no_sense_changes_nothing(page):
    a_fact(page, "en")
    for what in ({}, {"text": 5}, {"text": " ", "sentences": []}, {"sentences": [1, None]}, {"sentences": "No."}):
        svaram(page, "says", q=9, kind="answer", **what)
    svaram(page, "hears", people="all")
    svaram(page, "sings")
    page.wait_for_timeout(100)
    assert text(page, ".board h1") == THIS_WAY["en"]


def test_the_book_may_have_the_word_alone_when_no_sentences_came(page):
    svaram(page, "says", q=9, kind="held", text="We haven’t come to that yet.")
    assert text(page, ".board h1") == "We haven’t come to that yet."


def test_words_that_svaram_has_heard_count_like_a_press(club, opens):  # noqa: F811
    page = into_the_talk(club, opens, clock=True)
    page.clock.run_for(4 * 60_000)
    svaram(page, "heard", person=1)
    page.clock.run_for(4 * 60_000)
    assert page.evaluate("Boolean(call.room)"), "four quiet minutes after a word are not five"
    page.clock.run_for(2 * 60_000)
    assert page.evaluate("call.room") is None


def test_a_call_that_breaks_closes_the_microphone_and_what_was_so_there_is_not_so_any_more(page):
    a_fact(page, "en")
    tap(page, "talk")
    until(page, "call.published.length")
    svaram(page, "asked", person=MEERA)
    svaram(page, "hears", people=[ME])
    page.wait_for_selector("text=Meera asks Svaram")
    page.evaluate("call.breaks()")
    page.wait_for_selector("text=Looking for the connection")
    assert not is_open(page) and page.get_by_text("asks Svaram").count() == 0 and page.locator(".hears").count() == 0
    assert text(page, ".board h1") == THIS_WAY["en"], "the words stay"
    until(page, "call.rooms.length === 2 && call.room")
    page.evaluate("call.join('svaram')")
    page.wait_for_selector("text=Looking for the connection", state="detached")
    assert page.get_by_text("asks Svaram").count() == 0, "what was told in the call before is not true in this one"
    svaram(page, "says", q=8, kind="answer", text="It is a tree.", sentences=["It is a tree."])
    assert text(page, ".board h1") == "It is a tree."


def test_a_line_to_the_server_that_dies_and_comes_back_keeps_the_talk(page, club):  # noqa: F811
    a_fact(page, "en")
    tap(page, "talk")
    until(page, "call.published.length")
    club.drop()
    wait_for(page, lambda: len(club.said("hello")) == 2)
    club.tell_state(people=a_club(4))
    page.wait_for_selector(".bench li:nth-child(4)")
    assert is_open(page) and text(page, ".board h1") == THIS_WAY["en"]


def test_svaram_that_has_gone_hears_nobody(page):
    page.evaluate("call.join('p-3', true)")
    svaram(page, "hears", people=[MEERA])
    page.wait_for_selector(".hears", state="attached")
    page.evaluate("call.room.remoteParticipants.delete('svaram'); call.room.emit('ParticipantDisconnected')")
    page.wait_for_selector(".hears", state="detached")
