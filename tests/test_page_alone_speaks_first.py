""" "Ask the book" is to speak, however she reads; to type is a press beside it. And nobody loses the field: wherever speaking cannot be had it stands there for whoever reads by eye, with what is wrong in one sentence."""

import pytest

from tests.page_alone_browser import STILL, alone, browser, has, opens, scroll_to, seen, tap  # noqa: F401
from tests.page_browser import LOW, PHONE, until, wait_for
from tests.page_server import FIRST, a_night
from tests.phone import words_in
from tests.test_page_alone_aloud import ANSWER, in_the_call, open_mics, svaram

pytestmark = pytest.mark.browser

CODES = pytest.mark.parametrize("code", ["en", "kn"])
LOOKS = pytest.mark.parametrize("look", ["light", "dark"])
WAYS = pytest.mark.parametrize("way", ["eye", "ear"])
SIZES = [PHONE, LOW, (360, 640), (320, 568)]
LISTENS = "button[data-press=done]:not([aria-disabled])"  # her microphone is open
COLOUR = "getComputedStyle(document.querySelector('.large-mic')).backgroundColor"
STANDS = """() => {
  const box = (what) => { const one = document.querySelector(what)?.getBoundingClientRect(); return one && { left: one.left, right: one.right, top: one.top, bottom: one.bottom, width: one.width, height: one.height }; };
  const words = [...document.querySelectorAll(".speaks :is(h1, p)")].filter((one) => one.innerText.trim()).map((one) => ({ says: one.innerText, top: one.getBoundingClientRect().top, bottom: one.getBoundingClientRect().bottom }));
  const picture = box(".moment .pic"), moment = box(".moment");
  return { mic: box(".large-mic"), crown: box(".crown"), wall: box(".wall"), words, picture: picture?.height ? Math.max(picture.top, moment.top) : null, wide: innerWidth, isPress: Boolean(document.querySelector(".large-mic").closest("button")) };
}"""


def says(code, key):
    words = words_in(code)["alone"]
    for part in key.split("."):
        words = words[part]
    return words if isinstance(words, str) else " ".join(words)


def on_screen(page):
    return " ".join(page.locator("#app").inner_text().split())


def reads(alone, opens, way="eye", code="en", **phone):  # noqa: F811
    """She has the book open, by eye or by ear, and has not asked yet."""
    alone.be(code, line=FIRST + 3, way=way)
    page = opens(locale=f"{code}-IN", **phone)
    tap(page, "go_on")
    page.wait_for_selector("button[data-press=ask]")
    return page


def has_the_field(page, alone, note=None):  # noqa: F811
    page.wait_for_selector("textarea.ask")
    until(page, "document.activeElement.nodeName === 'TEXTAREA'")
    wait_for(page, lambda: alone.you["place"] == "text")
    until(page, "phone.tracks.every((track) => track.readyState === 'ended')")
    assert page.locator("h1").count() == 0, "no screen that only says no"
    if note:
        assert page.locator(".notice").inner_text() == note


# ---- the press


@CODES
def test_by_eye_too_the_press_opens_the_microphone_in_that_very_tap(alone, opens, code):  # noqa: F811
    page = reads(alone, opens, code=code)
    tap(page, "ask")
    page.wait_for_selector(LISTENS)
    assert page.evaluate("phone.asked.map((one) => one.tap)") == [True] and page.locator("textarea").count() == 0
    in_the_call(page, alone)
    assert len(alone.said("ask")) == 1 and alone.you["place"] == "asking" and alone.you["way"] == "eye"


# ---- what the listening screen says


@CODES
@LOOKS
@WAYS
def test_until_the_microphone_is_open_nothing_says_that_anybody_hears_her(alone, opens, code, look, way):  # noqa: F811
    page = reads(alone, opens, way, code, look=look)
    page.evaluate("phone.answer = 'wait'")
    tap(page, "ask")
    page.wait_for_selector(".large-mic")
    page.get_by_text(says(code, "press_allow")).wait_for()
    unlit = page.evaluate(COLOUR)
    assert page.locator(".open-now").count() == 0 and page.locator(".speaks h1").count() == 0
    assert page.locator("button[data-press=done]").count() == 1 and page.locator(LISTENS).count() == 0, "there is nothing yet that could be done with"
    assert says(code, "hears_you") not in on_screen(page) and says(code, "speak_question") not in on_screen(page)
    page.evaluate("phone.decide()")
    page.wait_for_selector(LISTENS)
    assert page.locator(".speaks h1").inner_text() == says(code, "speak_question")
    assert says(code, "hears_you") in on_screen(page) and says(code, "press_allow") not in on_screen(page)
    assert page.locator(".large-mic.open-now").count() == 1 and page.evaluate(COLOUR) != unlit


@CODES
@WAYS
def test_the_microphone_is_large_in_the_middle_and_no_press(alone, opens, code, way):  # noqa: F811
    page = reads(alone, opens, way, code)
    tap(page, "ask")
    page.wait_for_selector(LISTENS)
    at = page.evaluate(STANDS)
    assert 108 <= at["mic"]["width"] <= 124 and at["mic"]["width"] == at["mic"]["height"] and not at["isPress"]
    assert abs((at["mic"]["left"] + at["mic"]["right"]) / 2 - at["wide"] / 2) <= 1
    assert [one["says"] for one in at["words"]] == [says(code, "speak_question"), says(code, "hears_you")]


@CODES
@pytest.mark.parametrize("ahead", [False, True], ids=["", "ahead"])
@pytest.mark.parametrize("heard", ["", "nothing", "short", "long"])
def test_it_all_has_room_on_every_phone(alone, opens, code, ahead, heard):  # noqa: F811
    alone.read(a_night(lines=100))
    page = reads(alone, opens, code=code)
    if ahead:
        page.wait_for_timeout(STILL)
        scroll_to(page, FIRST + 70)
        page.wait_for_selector("button[data-press=read_far]")
    tap(page, "ask")
    in_the_call(page, alone)
    word = {"en": "grandmother ", "kn": "ಅಜ್ಜಿಯವರು "}[code]
    if heard:
        message = {"t": "nothing"} if heard == "nothing" else {"t": "heard", "text": (word * (2 if heard == "short" else 25)).strip()}
        svaram(page, alone, **message)
        page.wait_for_timeout(100)
    for wide, high in SIZES:
        page.set_viewport_size({"width": wide, "height": high})
        page.wait_for_timeout(150)
        at = page.evaluate(STANDS)
        end = min(at["wall"]["top"], at["picture"] or at["wall"]["top"])
        assert has(page, "read_far") == ahead and at["mic"]["width"] >= 72
        assert at["crown"]["bottom"] <= at["mic"]["top"] and at["mic"]["bottom"] <= at["words"][0]["top"], (wide, high)
        assert all(one["bottom"] <= two["top"] + 1 for one, two in zip(at["words"], at["words"][1:])), (wide, high)
        assert at["words"][-1]["bottom"] <= end + 0.5, f"on the picture or behind the panel at {wide} x {high}: {at}"
        assert at["wall"]["bottom"] <= high + 0.5 and page.evaluate("document.documentElement.scrollWidth") <= wide


@CODES
def test_her_words_take_the_place_of_the_headline_and_the_microphone_stays(alone, opens, code):  # noqa: F811
    page = reads(alone, opens, code=code)
    tap(page, "ask")
    in_the_call(page, alone)
    svaram(page, alone, t="nothing")
    page.get_by_text(says(code, "not_heard_you")).wait_for()
    assert page.locator(".speaks h1").all_inner_texts() == [says(code, "not_heard_you")] and page.locator(".large-mic.open-now").count() == 1
    svaram(page, alone, t="heard", text="Who was ill")
    page.wait_for_selector("h1:text('Who was ill')")
    assert page.locator(".speaks h1").count() == 1 and page.locator(".large-mic.open-now").count() == 1
    assert says(code, "hears_you") in on_screen(page)


# ---- between the two


@CODES
@WAYS
def test_to_speak_instead_stands_beside_the_field_in_words_and_each_leads_to_the_other(alone, opens, code, way):  # noqa: F811
    page = reads(alone, opens, way, code)
    tap(page, "ask")
    page.wait_for_selector(LISTENS)
    tap(page, "type")
    page.wait_for_selector("textarea.ask")
    until(page, "phone.tracks.every((track) => track.readyState === 'ended')")
    wait_for(page, lambda: alone.you["place"] == {"eye": "text", "ear": "paused"}[way])
    until(page, "!window.call?.room")
    speaks = page.locator("button[data-press=speak]")
    assert speaks.inner_text().strip() == says(code, "speak_instead") and speaks.locator(".lit").count() == 1
    for wide, high in SIZES:
        page.set_viewport_size({"width": wide, "height": high})
        one, two = speaks.bounding_box(), page.locator("button[data-press=send]").bounding_box()
        assert abs(one["y"] - two["y"]) < 1 and one["x"] + one["width"] <= two["x"], "in one row with the press that sends"
        assert speaks.evaluate("(one) => one.scrollWidth <= one.clientWidth + 1")
    tap(page, "speak")
    page.wait_for_selector(LISTENS)
    assert open_mics(page) == 1 and len(alone.said("ask")) == 2 and page.locator("textarea").count() == 0
    tap(page, "type")
    page.wait_for_selector("textarea.ask")


@WAYS
@pytest.mark.parametrize("how", ["aloud", "typed"])
def test_something_else_is_asked_in_the_way_in_which_she_asked(alone, opens, way, how):  # noqa: F811
    page = reads(alone, opens, way)
    tap(page, "ask")
    in_the_call(page, alone)
    if how == "typed":
        tap(page, "type")
        page.locator("textarea").fill("Who?")
        tap(page, "send")
        page.wait_for_selector("text=She has malaria.")
    else:
        svaram(page, alone, t="thinking", q=7, text="Who was ill?")
        svaram(page, alone, **ANSWER, **({"book": "Shyam looked for the key.", "sound": None} if way == "eye" else {}))
        page.wait_for_selector("text=He was ill.")
    page.wait_for_timeout(850)
    page.get_by_role("button", name="Ask something else").click()
    page.wait_for_selector(LISTENS if how == "aloud" else "textarea.ask")
    assert page.locator("textarea").count() == (how == "typed")
    assert len(alone.said("ask")) == (2 if how == "aloud" else 1)


def test_by_eye_the_press_under_an_answer_to_what_she_said_leads_back_to_her_line(alone, opens):  # noqa: F811
    alone.read(a_night(lines=60))
    page = reads(alone, opens)
    page.wait_for_timeout(STILL)
    scroll_to(page, FIRST + 7)
    page.wait_for_timeout(STILL)
    stood, line = seen(page)[0], alone.you["line"]
    tap(page, "ask")
    in_the_call(page, alone)
    svaram(page, alone, t="thinking", q=7, text="Who was ill?")
    svaram(page, alone, **ANSWER, book="Shyam looked for the key.", sound=None)
    page.wait_for_selector("text=He was ill.")
    tap(page, "go_on")
    page.wait_for_selector("button[data-press=ask]")
    assert seen(page)[0] == stood == line == FIRST + 7 and alone.said("go_on")[-1]["way"] == "eye"


# ---- she has jumped ahead, and says so while she is listened to


@CODES
def test_i_have_read_this_far_stands_there_quietly_and_counts_for_what_she_then_asks(alone, opens, code):  # noqa: F811
    """How far a question may be told is read once, at the press, and the server takes the other one from the text alone: so she is out of the question for that moment, and asks anew."""
    alone.read(a_night(lines=100))
    page = reads(alone, opens, code=code)
    page.wait_for_timeout(STILL)
    before = alone.you["furthest"]
    scroll_to(page, FIRST + 70)
    page.wait_for_selector("button[data-press=read_far]")
    lines = seen(page)
    tap(page, "ask")
    in_the_call(page, alone)
    assert page.locator("button[data-press=read_far]").get_attribute("class") == "quiet" and alone.you["furthest"] == before
    tap(page, "read_far")
    wait_for(page, lambda: alone.you["furthest"] == lines[-1] and alone.you["line"] == lines[0])
    wait_for(page, lambda: len(alone.said("ask")) == 2 and alone.you["place"] == "asking")
    until(page, f"call.published.at(-1)?.name === 'ask-{alone.asks}' || (call.room && !call.room.remoteParticipants.size && (call.join('svaram'), false))")
    page.wait_for_selector(LISTENS)
    assert [one["t"] for one in alone.heard if one["t"] in ("ask", "pause", "read_far")] == ["ask", "pause", "read_far", "ask"]
    assert open_mics(page) == 1 and not has(page, "read_far") and all(one["tap"] for one in page.evaluate("phone.asked"))
    tap(page, "back")
    page.wait_for_selector(".page")
    assert not has(page, "read_far")


# ---- it cannot be had: the field


@CODES
@pytest.mark.parametrize(("answer", "why"), [("no", "refused"), ("none", "none"), ("busy", "failed")])
def test_by_eye_too_a_phone_that_gives_no_microphone_has_the_field_at_once_with_its_line(alone, opens, code, answer, why):  # noqa: F811
    """By ear: `test_page_alone_aloud.py`."""
    page = reads(alone, opens, code=code)
    page.evaluate("answer => (phone.answer = answer)", answer)
    tap(page, "ask")
    has_the_field(page, alone)
    assert page.locator(".no-mic").inner_text() == says(code, f"no_mic.{why}")
    assert page.locator("button[data-press=speak]").inner_text().strip() == says(code, "again"), "no press says that she can speak"


@CODES
def test_by_eye_talking_that_is_used_up_leaves_the_field_with_its_notice(alone, opens, code):  # noqa: F811
    alone.over = "talk"
    page = reads(alone, opens, code=code)
    tap(page, "ask")
    has_the_field(page, alone, says(code, "over_talk"))
    assert page.evaluate("phone.asked.length") == 0 and alone.said("ask") == [] and not has(page, "speak")


@CODES
@pytest.mark.parametrize("press", ["ask", "pass"])
@pytest.mark.parametrize(("why", "note"), [("calls", "over_calls"), ("talk", "over_talk")])
def test_by_eye_a_call_that_is_refused_leaves_the_field_with_its_notice(alone, opens, code, press, why, note):  # noqa: F811
    alone.why = {press: why}
    page = reads(alone, opens, code=code)
    tap(page, "ask")
    has_the_field(page, alone, says(code, note))
    page.locator("textarea").fill("Who?")
    tap(page, "send")
    page.wait_for_selector(".quoted")
    assert alone.paid == 1


def test_by_eye_a_press_that_no_server_hears_leaves_the_field(alone, opens):  # noqa: F811
    page = reads(alone, opens)
    alone.silent = {"ask"}
    tap(page, "ask")
    page.wait_for_selector("textarea.ask", timeout=6000)
    has_the_field(page, alone, says("en", "did_not_work"))


def test_by_eye_without_a_connection_she_is_not_asked_to_speak(alone, opens):  # noqa: F811
    page = reads(alone, opens)
    alone.drop(stay_away=True)
    page.wait_for_timeout(300)
    page.evaluate("() => { const now = Date.now; Date.now = () => now() + 26000; }")
    page.wait_for_selector(".seeking")
    tap(page, "ask")
    page.wait_for_selector("textarea.ask")
    assert page.evaluate("phone.asked.length") == 0 and page.locator(".notice").inner_text() == says("en", "searching")


def test_by_eye_a_call_that_breaks_before_a_word_leaves_the_field(alone, opens):  # noqa: F811
    page = reads(alone, opens)
    tap(page, "ask")
    in_the_call(page, alone)
    page.evaluate("call.breaks()")
    has_the_field(page, alone, says("en", "did_not_work"))


def test_what_she_had_typed_is_there_again_where_the_call_is_refused(alone, opens):  # noqa: F811
    page = reads(alone, opens)
    tap(page, "ask")
    page.wait_for_selector(LISTENS)
    tap(page, "type")
    page.locator("textarea").fill("Why does she")
    alone.why = {"ask": "calls"}
    tap(page, "speak")
    page.wait_for_selector(".notice:not(:empty)")
    has_the_field(page, alone, says("en", "over_calls"))
    assert page.locator("textarea").input_value() == "Why does she"


@pytest.mark.parametrize("known", [True, False], ids=["the page knows it", "it hears it now"])
def test_by_eye_no_more_questions_at_all_is_said_and_the_text_is_a_press_away(alone, opens, known):  # noqa: F811
    """Then neither can be had: a field would only take a question that nobody answers."""
    alone.over, alone.why = ("all", {}) if known else (None, {"ask": "all"})
    page = reads(alone, opens)
    tap(page, "ask")
    page.wait_for_selector("text=No more questions today.")
    assert page.locator("textarea").count() == 0 and page.evaluate("phone.asked.length") == (0 if known else 1)
    if not known:
        until(page, "phone.tracks.every((track) => track.readyState === 'ended')")
        tap(page, "go_on")
    page.wait_for_selector(".page")
