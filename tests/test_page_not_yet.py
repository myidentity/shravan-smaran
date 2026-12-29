"""Under an answer that says "We haven't come to that yet" one press leads on, and says so: "Read on", or at the end of a milestone "Open Milestone Two". How long it is until the book tells it is said by the page, from where she
is, to whoever listens. And nothing goes on by itself."""

import pytest

from tests.page_alone_browser import alone, asks_aloud, browser, has, hold, opens, seen, tap  # noqa: F401
from tests.page_alone_screens import LINE
from tests.page_alone_texts import AHEAD, TYPED_ANSWER
from tests.page_browser import LOW, PHONE, settle, until, wait_for
from tests.page_goes_on_screens import stands, the_end
from tests.page_letters_end_screens import of_a_club
from tests.page_not_yet_screens import SCREENS, answers, bring, sentence, types
from tests.page_second_book import FIRST_BOOK, SECOND_BOOK
from tests.page_server import FIRST
from tests.phone import words_in

pytestmark = pytest.mark.browser
CODES = pytest.mark.parametrize("code", ["en", "kn"])
WAYS = pytest.mark.parametrize("way", ["ear", "eye"])
PRESSES = "all => all.map((one) => [one.dataset.press, one.innerText.trim()])"
SIGNS = {"play": "M8 5.500", "book": "M12 6.500C10"}  # how the drawing begins


def wall(page):
    return page.locator(".wall .foot button").evaluate_all(PRESSES)


def main(page):
    (one,) = page.locator(".wall .main").evaluate_all(PRESSES)
    return tuple(one)


def has_sign(page, name):
    return SIGNS[name] in page.locator(".wall .main svg.sign").inner_html()


def told(page):
    """What stands under the question, sentence by sentence."""
    return [one.strip() for one in page.locator(".told").inner_text().split("\n") if one.strip()]


def asked_inside(alone, opens, code="en", way="ear", which="held", tells_at=None, line=LINE, two=True, answer=None, **phone):  # noqa: F811
    stands(alone, FIRST_BOOK, code, way, two=two, at=0, line=line)
    if answer:
        alone.answer = answer
    else:
        answers(alone, code, which, tells_at)
    page = opens(locale=f"{code}-IN", **phone)
    tap(page, "go_on")
    types(page, AHEAD[code])
    return page


# In the middle of a milestone


READ_ON = {"ear": {"en": "Read on", "kn": "ಮುಂದೆ ಓದಿ ಹೇಳಿ"}, "eye": {"en": "Read on", "kn": "ಮುಂದೆ ಓದಿ"}}


@CODES
@WAYS
@pytest.mark.parametrize("which", ["held", "held_here", "held_in", "held_nowhere"])
def test_under_not_yet_the_main_press_says_read_on_and_something_else_can_be_asked(alone, opens, code, way, which):  # noqa: F811
    page = asked_inside(alone, opens, code, way, which)
    assert sentence(code, which) in told(page)
    assert wall(page) == [["type", words_in(code)["alone"]["ask_more"]], ["go_on", READ_ON[way][code]]] and main(page) == ("go_on", READ_ON[way][code])
    assert has_sign(page, "play" if way == "ear" else "book")


def test_by_ear_it_reads_on_from_her_line(alone, opens):  # noqa: F811
    page = asked_inside(alone, opens)
    line = alone.you["line"]
    tap(page, "go_on")
    until(page, "!book().paused")
    wait_for(page, lambda: alone.you["place"] == "reading")
    assert alone.you["line"] == line and not has(page, "type") and page.locator(".now").count() == 1


def test_by_eye_she_is_back_at_her_text_where_it_stood(alone, opens):  # noqa: F811
    stands(alone, FIRST_BOOK, way="eye", two=True, at=0, line=LINE)
    answers(alone, "en", "held")
    page = opens()
    tap(page, "go_on")
    page.wait_for_selector(".page")
    settle(page)
    page.wait_for_timeout(300)
    before = seen(page)[0]
    types(page, AHEAD["en"])
    tap(page, "go_on")
    page.wait_for_selector(".told", state="detached")
    page.wait_for_timeout(300)
    assert seen(page)[0] == before and alone.you["place"] == "text" and page.evaluate("book().paused")


@CODES
@WAYS
def test_under_an_answer_that_tells_the_presses_are_as_they_were(alone, opens, code, way):  # noqa: F811
    answer = {"kind": "answer", "text": TYPED_ANSWER[code], "book": None, "sound": "Vq0w"}
    page, words = asked_inside(alone, opens, code, way, answer=answer), words_in(code)["alone"]
    assert main(page) == ("go_on", words["and_then" if way == "ear" else "back_to_text"]) and told(page) == [TYPED_ANSWER[code]]


@pytest.mark.parametrize("kind", ["not_told", "not_known", "no_check", "not_heard"])
def test_nor_do_they_change_under_any_other_fixed_sentence(alone, opens, kind):  # noqa: F811
    page = asked_inside(alone, opens, answer={"kind": kind, "text": words_in("en")["svaram"][kind], "book": None, "sound": None})
    assert main(page) == ("go_on", "And then?") and len(told(page)) == 1


def test_where_the_book_stands_still_the_press_is_as_it_was(alone, opens):  # noqa: F811
    page = asked_inside(alone, opens)
    tap(page, "back")
    page.wait_for_selector(".place-kept")
    assert main(page) == ("go_on", "And then?")


# At the end of a milestone


@CODES
@pytest.mark.parametrize("book", [FIRST_BOOK, SECOND_BOOK])
def test_by_eye_the_next_milestone_stands_under_the_text_and_the_press_reads_on(alone, opens, code, book):  # noqa: F811
    nights = stands(alone, book, code, "eye", two=True, at=0, finished=False)
    answers(alone, code, "held_in", nights[1].last)
    page = opens(locale=f"{code}-IN")
    the_end(page, "eye")
    types(page, AHEAD[code])
    assert main(page) == ("go_on", words_in(code)["letters"]["read_on"]) and has_sign(page, "book") and told(page) == [sentence(code, "held_in")]
    tap(page, "go_on")
    page.wait_for_selector(".told", state="detached")
    assert page.locator(f'.page [data-line="{nights[1].last}"]').count() == 1 and page.locator(".goes-over").count() == 1


@CODES
@pytest.mark.parametrize("book", [FIRST_BOOK, SECOND_BOOK])
def test_at_the_end_the_press_is_called_by_the_next_milestone_and_opens_it(alone, opens, code, book):  # noqa: F811
    """By ear, where she has stopped the book from going on by itself."""
    way = "ear"
    nights = stands(alone, book, code, way, two=True, at=0, finished=False)
    answers(alone, code, "held_in", nights[1].first + 3)
    page, words = opens(locale=f"{code}-IN"), words_in(code)["alone"]
    the_end(page, way)
    types(page, AHEAD[code])
    name = {"en": "Open Milestone Two", "kn": "ಮೈಲಿಗಲ್ಲು 2 ತೆರೆಯಿರಿ"}[code]
    assert main(page) == ("go_on", name) and has_sign(page, "play")
    assert told(page) == [sentence(code, "held_in")], "nothing is left of the first one, and nothing is said of the rest of the book"
    assert words["nights"][1] in name
    tap(page, "go_on", 2)
    wait_for(page, lambda: alone.you["place"] == "reading" and alone.you["line"] == nights[1].first)
    until(page, "!book().paused")
    assert not page.locator(".told").count() and [one.get("night") for one in alone.said("go_on")][-1] == 2


@CODES
@WAYS
@pytest.mark.parametrize("which", ["held_nowhere", "held"])
def test_where_no_further_one_is_here_it_says_of_the_rest_what_the_end_says_and_leads_where_the_end_leads(alone, opens, code, way, which):  # noqa: F811
    stands(alone, FIRST_BOOK, code, way, finished=False)
    answers(alone, code, which)
    page, words = opens(locale=f"{code}-IN"), words_in(code)
    the_end(page, way)
    types(page, AHEAD[code])
    assert told(page) == [sentence(code, which), words["back"]["goes_on"]] and main(page)[0] == "shelf"
    tap(page, "shelf")
    page.wait_for_selector(".books li")
    tap(page, "book")
    page.wait_for_selector(".books li", state="detached")
    assert not page.locator(".told, .quoted").count(), "the question is over, and the end stands there"


@WAYS
def test_of_a_book_that_is_over_it_says_that(alone, opens, way):  # noqa: F811
    alone.goes_on = False
    stands(alone, SECOND_BOOK, way=way, finished=False)
    answers(alone, "en", "held_nowhere")
    page = opens()
    the_end(page, way)
    types(page, AHEAD["en"])
    assert told(page) == [sentence("en", "held_nowhere"), "This is the end of the book."]


@WAYS
def test_on_a_day_with_cards_the_end_leads_to_them_from_here_too(alone, opens, way):  # noqa: F811
    stands(alone, FIRST_BOOK, way=way, finished=False, cards={})
    answers(alone, "en", "held_nowhere")
    page = opens()
    the_end(page, way)
    types(page, AHEAD["en"])
    assert main(page) == ("cards", "See the cards")
    tap(page, "cards")
    page.wait_for_selector(".cards")
    assert not page.locator(".quoted").count()


@WAYS
@pytest.mark.parametrize(("two", "press"), [(False, "to_letters"), (True, "go_on")])
def test_where_her_club_writes_it_leads_to_the_letters_unless_the_next_milestone_is_here(alone, opens, way, two, press):  # noqa: F811
    stands(alone, FIRST_BOOK, way=way, two=two, at=0, finished=False)
    answers(alone, "en", "held_nowhere")
    page = opens(script=of_a_club())
    the_end(page, way)
    types(page, AHEAD["en"])
    assert main(page)[0] == press


@WAYS
def test_who_has_finished_it_and_is_in_its_middle_again_reads_on(alone, opens, way):  # noqa: F811
    """"At its end" is where she stands, not how far she has ever come."""
    nights = stands(alone, FIRST_BOOK, way=way, two=True, at=0, line=LINE, furthest=None, finished=False)
    alone.you["furthest"] = nights[0].last
    answers(alone, "en", "held_in", nights[1].first + 3)
    page = opens()
    tap(page, "go_on", None)
    types(page, AHEAD["en"])
    assert main(page) == ("go_on", "Read on")
    assert told(page)[1:] == (["5 minutes of this milestone are left."] if way == "ear" else [])


# How long it is from where she is. A line of this book takes 6.3 seconds, and it has sixty


@pytest.mark.parametrize(("further", "text"), [
    (1, "Less than a minute from here."), (4, "Less than a minute from here."), (5, "About a minute from here."), (14, "About a minute from here."), (15, "About 2 minutes from here."),
    (38, "About 4 minutes from here."), (0, None), (-3, None),
])  # fmt: skip
def test_the_minutes_are_those_of_the_sound_from_her_line_to_that_line(alone, opens, further, text):  # noqa: F811
    page = asked_inside(alone, opens, which="held_here", tells_at=LINE + further)
    assert told(page) == [sentence("en", "held_here"), *([text] if text else [])]


@pytest.mark.parametrize(("line", "text"), [
    (FIRST, "6 minutes of this milestone are left."), (FIRST + 30, "3 minutes of this milestone are left."), (FIRST + 50, "1 minute of this milestone is left."),
    (FIRST + 57, "Less than a minute of this milestone is left."),
])  # fmt: skip
def test_where_another_milestone_tells_it_what_is_left_of_this_one_is_said(alone, opens, line, text):  # noqa: F811
    page = asked_inside(alone, opens, which="held_in", tells_at=FIRST + 63, line=line)
    assert told(page) == [sentence("en", "held_in"), *([text] if text else [])]


STOPS_AT_THE_LAST = """(last) => new Promise((done) => {
  book().currentTime = 59 * 6.3 + 0.05;
  const looks = setInterval(() => {
    if (Number(document.querySelector(".now")?.dataset.key) !== last) return;
    clearInterval(looks);
    document.querySelector("[data-press=pause]").click();
    done();
  }, 20);
})"""


def test_at_its_last_line_nothing_of_it_is_left(alone, opens):  # noqa: F811
    stands(alone, FIRST_BOOK, two=True, at=0, line=FIRST + 58)
    answers(alone, "en", "held_in", FIRST + 63)
    page = opens()
    tap(page, "go_on")
    until(page, "!book().paused")
    page.wait_for_timeout(600)
    page.evaluate(STOPS_AT_THE_LAST, alone.last)
    wait_for(page, lambda: alone.you["place"] == "paused" and alone.you["line"] == alone.last)
    types(page, AHEAD["en"])
    assert told(page) == [sentence("en", "held_in")] and main(page) == ("go_on", "Read on"), "it has not come to its end"


@pytest.mark.parametrize(("which", "tells_at", "where", "minutes"), [("held_here", LINE + 38, "here", 4), ("held_in", FIRST + 63, "left", 5)])
def test_in_kannada_too(alone, opens, which, tells_at, where, minutes):  # noqa: F811
    assert told(asked_inside(alone, opens, "kn", which=which, tells_at=tells_at))[1] == words_in("kn")["alone"]["not_yet"][where][2].format(n=minutes)


@pytest.mark.parametrize("which", ["held_here", "held_in"])
def test_whoever_reads_by_eye_is_told_no_minutes(alone, opens, which):  # noqa: F811
    """Those of the sound say nothing of how somebody reads."""
    page = asked_inside(alone, opens, way="eye", which=which, tells_at=LINE + 38 if which == "held_here" else FIRST + 63)
    assert told(page) == [sentence("en", which)]


@pytest.mark.parametrize("which", ["held", "held_nowhere"])
def test_where_no_place_is_named_there_are_no_minutes(alone, opens, which):  # noqa: F811
    assert len(told(asked_inside(alone, opens, which=which))) == 1


# Asked aloud


def aloud(alone, page, *messages):  # noqa: F811
    asks_aloud(page)
    until(page, "window.call?.room")
    page.evaluate("call.join('svaram')")
    until(page, "call.published.length > 0")
    for message in ({"t": "thinking", "q": 7, "text": AHEAD["en"]}, *messages):
        page.evaluate("message => call.svaram(message)", {"ask": alone.asks, "q": 7, **message})
    page.wait_for_selector(".quoted")
    page.mouse.up()


HELD = {"t": "answer", "kind": "held", "text": sentence("en", "held_here"), "tells_at": LINE + 38}


def test_asked_aloud_it_is_the_same_and_said_once_more_it_stays(alone, opens):  # noqa: F811
    stands(alone, FIRST_BOOK, two=True, at=0, line=LINE)
    page = opens()
    tap(page, "go_on")
    aloud(alone, page, HELD)
    assert told(page) == [sentence("en", "held_here"), "About 4 minutes from here."]
    assert wall(page) == [["go_on", "Read on"], ["hold", "Hold to speak"]]
    page.evaluate("message => call.svaram(message)", {"ask": alone.asks, "t": "answer", "q": 7, "kind": "held", "text": HELD["text"]})  # "Again": the worker does not send the line a second time
    page.wait_for_timeout(200)
    assert told(page) == [sentence("en", "held_here"), "About 4 minutes from here."]
    page.evaluate("message => call.svaram(message)", {"ask": alone.asks, "t": "answer", "q": 8, "kind": "held", "text": HELD["text"]})  # and another question has no place of the one before
    page.wait_for_timeout(200)
    assert told(page) == [sentence("en", "held_here")]


@pytest.mark.parametrize(("cards", "press"), [({"due": 3}, "shelf"), ({}, "cards")])
def test_away_from_the_end_svaram_falls_silent(alone, opens, cards, press):  # noqa: F811
    """No microphone is open under an answer that Svaram says aloud."""
    stands(alone, FIRST_BOOK, finished=False, cards=cards)
    page = opens()
    the_end(page, "ear")
    aloud(alone, page, {**HELD, "text": sentence("en", "held_nowhere"), "tells_at": None})
    live = "phone.tracks.filter((track) => track.readyState === 'live').length"
    assert page.evaluate(live) == 0 and page.locator(f".wall [data-press={press}]").count() == 1
    tap(page, press)
    page.wait_for_timeout(300)
    assert page.evaluate(live) == 0 and alone.you["place"] != "asking" and page.evaluate("call.told.at(-1).t") == "hush"


@CODES
@pytest.mark.parametrize("where", ["in its middle", "at its end"])
def test_by_eye_what_she_said_aloud_is_asked_on_aloud_and_read_on_by_eye(alone, opens, code, where):  # noqa: F811
    """The first press goes by how she asked, the second one by what was answered. By eye her microphone is closed by then, and no minutes are counted."""
    stands(alone, FIRST_BOOK, code, "eye", two=True, at=0, finished=False, **({"line": LINE} if where == "in its middle" else {}))
    page = opens(locale=f"{code}-IN")
    the_end(page, "eye") if where == "at its end" else tap(page, "go_on")
    aloud(alone, page, {**HELD, "text": sentence(code, "held_in"), "tells_at": FIRST + 63, "book": None, "sound": None})
    page.wait_for_selector(".told")
    words, live = words_in(code)["alone"], "phone.tracks.filter((track) => track.readyState === 'live').length"
    assert wall(page) == [["speak", words["ask_more"]], ["go_on", READ_ON["eye"][code]]] and has_sign(page, "book")
    assert told(page) == [sentence(code, "held_in")] and page.evaluate(live) == 0
    tap(page, "speak")
    hold(page)
    assert page.evaluate(live) == 1 and page.locator("textarea").count() == 0


# Nothing goes on by itself


@WAYS
def test_after_not_yet_nothing_goes_on_by_itself(alone, opens, way):  # noqa: F811
    page = asked_inside(alone, opens, way=way, which="held_here", tells_at=LINE + 5, clock=True)
    line, place, presses = alone.you["line"], alone.you["place"], len(alone.said("go_on"))
    page.clock.run_for(30000)
    page.wait_for_timeout(300)
    assert page.evaluate("book().paused") and main(page)[0] == "go_on" and page.locator(".quoted").count() == 1
    assert (alone.you["line"], alone.you["place"], len(alone.said("go_on"))) == (line, place, presses)


# Room for it


ROOM = """() => {
  const box = (one) => one.getBoundingClientRect(), all = [...document.querySelectorAll(".wall .foot button")].map(box), words = [...document.querySelectorAll(".told p, .quoted")].map(box);
  const told = document.querySelector(".told");
  return { inside: all.every((b) => b.left >= 0 && b.right <= innerWidth && b.bottom <= innerHeight), rows: new Set(all.map((b) => Math.round(b.top))).size, cut: told.scrollHeight - told.clientHeight,
    wide: words.every((b) => b.left >= 0 && b.right <= innerWidth), presses: [...document.querySelectorAll(".wall .foot button")].every((b) => b.scrollWidth <= b.clientWidth + 1) }; }"""


@CODES
@pytest.mark.parametrize("size", [PHONE, LOW, (360, 640), (320, 568)], ids=lambda size: f"{size[0]}x{size[1]}")
@pytest.mark.parametrize("name", SCREENS)
def test_everything_has_room(alone, opens, name, code, size):  # noqa: F811
    found = bring(name, alone, code, opens, size=size).evaluate(ROOM)
    assert found["inside"] and found["wide"] and found["presses"] and found["rows"] <= 2 and found["cut"] <= 1
    if size in (PHONE, LOW) and "the_end" not in name:
        assert found["rows"] == 1, "as drawn: both presses in one row"
