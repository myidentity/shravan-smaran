"""A club that meets and the open evening, for whoever reads Hindi: one walk through each on one page that is never loaded anew, and that the page promises no more than there is. What is said in Hindi stands on nobody's
page, and of a talk Svaram takes up by itself nothing that was said in Hindi (`server/state.py`, `worker/discussion/across.py`): no sentence may say otherwise."""

import pytest

from tests import page_evening_browser as at_the_tree
from tests.page_browser import live, until, wait_for
from tests.page_evening_browser import evening, opens  # noqa: F401
from tests.page_evening_screens import ANSWER as OF_THE_TREE
from tests.page_evening_server import THE_EVENING
from tests.page_hindi import foreign
from tests.page_ink import cut_signs
from tests.page_server import FIRST, a_night
from tests.page_talk_across import FROM_KANNADA, MIDDLE, across
from tests.page_talk_browser import Phones, into_the_talk, svaram
from tests.page_talk_screens import QUESTION, THIS_WAY, a_fact, in_two, says
from tests.page_talk_server import ME, TalkServer
from tests.page_texts import ANSWER
from tests.page_together_browser import browser, club, friend, friends, phone  # noqa: F401
from tests.page_together_fits import everything
from tests.page_together_screens import CLUB
from tests.phone import words_in
from tests.test_page_together_talk_walk_through import WRONG
from tests.test_page_together_walk import Walk

pytestmark = pytest.mark.browser
HI = words_in("hi")
BY_ITSELF = HI["together"]["speaks_up"]  # said only where Svaram takes up by itself what was told wrong
RAJESH = 1


def all_of(page):
    """All that can be read on this screen, and all that is read out, in one piece."""
    return " ".join(everything(page)).replace("\u00a0", " ")


class InHindi(Walk):
    """The same steps, and in a talk its own ruler."""

    def __init__(self, page, club):  # noqa: F811
        super().__init__(page, club, "hi")
        page.evaluate("window.neverLoadedAnew = true")

    def look(self, screen=None):
        said = all_of(self.page)
        assert BY_ITSELF not in said and self.page.evaluate("window.neverLoadedAnew")
        if self.page.locator(".our-club").count() == 0:  # a club's own page is measured in `test_page_club_walk_through.py`
            assert cut_signs(self.page) == [], screen
        if self.page.locator(".talk").count() == 0:
            return super().look(screen)
        assert foreign(said, "hi", *self.own, "Rajesh") == [] and self.page.evaluate(WRONG) == [], said

    def press_says(self, name):
        return self.page.locator(f'button[data-press="{name}"]').first.inner_text()

    def asks_and_is_answered(self, q):
        self.step("ask_svaram", 'button[data-press="svaram_done"]')
        svaram(self.page, "asked", person=ME)
        self.look()
        self.step("svaram_done", 'button[data-press="ask_svaram"]')
        svaram(self.page, "thinking")
        self.look()
        svaram(self.page, "asked", person=None)
        self.is_answered(q)

    def is_answered(self, q):
        says(self.page, "answer", in_two(ANSWER["hi"]), q=q)
        self.page.wait_for_selector(".board .answer")
        self.look()

    def types(self, q):
        self.step("ask_svaram", 'button[data-press="type_svaram"]')
        self.step("type_svaram", ".talk textarea.ask")
        self.page.locator("textarea").fill(QUESTION["hi"])
        self.look()
        self.page.locator("textarea").press("Enter")
        until(self.page, "call.told.some(({ t, text }) => t === 'ask' && text)")
        asked = self.page.evaluate("call.told.find(({ t, text }) => t === 'ask' && text)")
        assert asked["text"] == QUESTION["hi"]
        svaram(self.page, "taken", q=asked["q"])
        self.page.wait_for_selector("textarea", state="detached")
        self.is_answered(q)


def test_a_club_that_meets_from_its_door_through_a_talk_to_the_end_and_back(club, phone):  # noqa: F811
    club.speaks("hi")
    club.speaks_up, club.name = False, CLUB["hi"]
    club.read(a_night(8, 1.5))
    club.people, club.count_ms = friends(1), 1500
    page = phone()
    walk = InHindi(page, club)
    live(page)
    page.get_by_role("button", name="हिन्दी").click()
    page.wait_for_selector("main:lang(hi)")
    walk.look()
    page.fill("#name", "Amma")
    walk.step("be", "button[data-press=come_in]")
    walk.step("come_in", "main.gather")
    assert HI["together"]["speaks_when_asked"] in all_of(page)
    walk.step("talk", "button[data-press=stop_talking]")
    assert walk.press_says("stop_talking") == HI["together"]["mute"]
    walk.step("start", "main.counting")
    page.wait_for_selector("main.sheet")
    club.tell_state(people=[friend(0, "reading", FIRST + 1)], may_discuss=True)
    page.wait_for_selector("button[data-press=discuss]")
    walk.look("book_two")

    # the talk: what Rajesh says in English and in Kannada, a fact put right, asked aloud and in letters
    club.people = friends(1)
    walk.step("discuss", ".talk")
    until(page, "call.room && call.rooms.length === 3")
    page.evaluate("call.join('p-1', true); call.join('svaram'); call.speak('p-1')")
    walk.own = (MIDDLE["hi"][1], FROM_KANNADA["hi"][1])
    for line, language in ((MIDDLE, "en"), (FROM_KANNADA, "kn")):
        across(page, "hi", line, RAJESH, language=language)
        page.wait_for_selector(f".across .own:has-text('{line['hi'][1][:20]}')")
        walk.look()
    a_fact(page, "hi")
    page.wait_for_selector(f".board h1:has-text('{THIS_WAY['hi']}')")
    walk.look()
    walk.asks_and_is_answered(q=8)
    walk.types(q=9)

    # on with the book, to its end, and back to the door
    club.people = [friend(0, "reading", FIRST + 3)]
    walk.step("go_on", "button[data-press=pause]", "book_two")
    assert walk.closed()
    club.tell_state(people=[friend(0, "ended", FIRST + 7)], discussion=None)  # Rajesh has left the talk too
    page.wait_for_selector("button[data-press=enough]", timeout=16_000)
    walk.look("the_end_with_one")
    club.tell_state(people=friends(1), may_discuss=False)
    walk.step("come_in", "main.gather")
    walk.step("leave", "main.our-club")
    assert len(club.said("hello")) == 1
    assert [one["t"] for one in club.heard if "n" in one and one["t"] not in ("pass", "hello", "call_svaram")] == ["be", "come_in", "start", "discuss", "go_on", "ended", "come_in", "leave"]


def _of_the_evening(page):
    assert page.evaluate("window.neverLoadedAnew") and page.evaluate("document.documentElement.lang") == "hi"
    said = all_of(page)
    assert foreign(said, "hi", "Shravan Smaran") == [] and BY_ITSELF not in said, said
    assert cut_signs(page) == [] and page.evaluate(WRONG.replace(".by,", ".by span,")) == [], said


def _the_evening_begins(evening, opens):  # noqa: F811
    evening.speaks("hi")
    evening.read(a_night(23, 1.2))
    evening.count_ms = 1500
    page = opens("hi")
    page.evaluate("window.neverLoadedAnew = true")
    _of_the_evening(page)
    at_the_tree.tap(page, "join_now")
    page.wait_for_selector(".counted")
    _of_the_evening(page)
    page.wait_for_selector(".sheet p.now")
    _of_the_evening(page)
    page.wait_for_selector(".evening-talk", timeout=10_000)
    until(page, "window.call?.room")
    page.evaluate("call.join('svaram')")
    return page


def test_the_open_evening_from_its_first_screen_through_the_four_turns_to_its_end_and_back(evening, opens):  # noqa: F811
    page = _the_evening_begins(evening, opens)
    for turn in THE_EVENING.turns:
        at_the_tree.says(page, "turn", number=turn.number)
        page.wait_for_function("said => document.querySelector('.says-it')?.innerText === said", arg=turn.said["hi"])
        _of_the_evening(page)
        until(page, f"call.told.some(({{ t, number }}) => t === 'turn_over' && number === {turn.number})")
        if turn.number == 3:  # Dev's broken leg
            at_the_tree.says(page, "says", q=7, kind="fact", text=THIS_WAY["hi"], sentences=[THIS_WAY["hi"]], line=256, quote="मेरी माँ को मलेरिया था।", person=13)
            page.wait_for_selector(".rests")
            _of_the_evening(page)
    at_the_tree.says(page, "turn", number=None)
    page.wait_for_selector("h1:has-text('अब आपकी बारी')")
    _of_the_evening(page)
    at_the_tree.tap(page, "ask_svaram")
    at_the_tree.says(page, "asked", person=1)
    page.wait_for_selector("[data-press=type_svaram]")
    _of_the_evening(page)
    at_the_tree.tap(page, "type_svaram")
    page.wait_for_selector("textarea")
    page.locator("textarea").fill(QUESTION["hi"])
    _of_the_evening(page)
    page.locator("textarea").press("Enter")
    until(page, "call.told.some(({ t, text }) => t === 'ask' && text)")
    at_the_tree.says(page, "taken", q=page.evaluate("call.told.find(({ t, text }) => t === 'ask' && text).q"))
    page.wait_for_selector("textarea", state="detached")
    at_the_tree.says(page, "says", q=9, kind="answer", text=" ".join(OF_THE_TREE["hi"]), sentences=OF_THE_TREE["hi"])
    page.wait_for_selector(".board .answer")
    _of_the_evening(page)
    at_the_tree.tap(page, "end_evening")
    page.wait_for_selector("[data-press=cards]")
    _of_the_evening(page)
    at_the_tree.tap(page, "leave")
    page.wait_for_selector("[data-press=join_now]")
    _of_the_evening(page)
    wait_for(page, lambda: evening.said("leave"))
    assert len(evening.said("hello")) == 1


@pytest.fixture
def talks(browser, tmp_path):  # noqa: F811
    server = TalkServer(tmp_path)
    phones = Phones(browser, server)
    yield server, phones.open
    problems = phones.problems()
    phones.close()
    server.stop()
    assert problems == []


@pytest.mark.parametrize("code", ["en", "kn"])
def test_while_somebody_speaks_hindi_their_friends_see_and_hear_who_speaks_and_no_line_is_promised(talks, code):
    """No line is made of what is said in Hindi: the page is then as it is of any other talk, and says that Rajesh speaks."""
    server, opens_one = talks
    server.speaks("hi")
    page = into_the_talk(server, opens_one, code)
    server.tell_state(people=[{**one, "language": "hi"} for one in server.people])
    page.evaluate("call.join('p-1', true); call.speak('p-1')")
    speaks = words_in(code)["together"]["label"]["speaking"].format(name="Rajesh")
    page.wait_for_selector(f"[aria-label='{speaks}']")
    assert page.locator(".bench .lit").count() == 1 and page.locator(".across").count() == 0
    assert foreign(all_of(page), code, server.name, "Rajesh") == []


def test_the_press_that_closes_the_microphone_says_what_it_does_and_not_how_the_microphone_is():
    words = HI["together"]
    assert words["mute"] not in words["label"]["mic_off"] and words["mute"] not in words["label"]["your_mic_off"]
    assert words["mute"].split()[-1] in ("करें", "कीजिए")
