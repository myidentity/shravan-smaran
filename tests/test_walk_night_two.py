"""From one night into the next, through the real page, the real server and the real Svaram, with a made-up Sarvam: she finishes Night One, finds Night Two in the row of nights, goes on to it, asks one thing
that only Night Two tells and one that only a later night tells, finishes it, turns its cards, looks at the picture of what she kept, and reads that she has finished Night Two. By ear in English and by eye in
Kannada, every step pressed and the page never loaded again. And from the last line of the one straight into the other."""

import json

import pytest

from tests.hand import REMEMBERED, Hand
from tests.made_night import CALLED, FIRST, LAST, LINES, LINES_OF_TWO, TWO_FIRST, TWO_LAST, WHO_IN_TWO
from tests.page_alone_browser import everything, scroll_to, seen, tap
from tests.page_browser import browser, until, wait_for  # noqa: F401
from tests.phone import words_in
from tests.test_walk_alone import ANSWER, Alone, Sarvams
from tests.test_walk_cards import AtNoon
from tests.worker_stand_ins import looks, proof, same, stands_on

pytestmark = pytest.mark.browser
NIGHTS = {"en": ("Milestone One", "Milestone Two", "Milestone Three"), "kn": ("ಮೈಲಿಗಲ್ಲು 1", "ಮೈಲಿಗಲ್ಲು 2", "ಮೈಲಿಗಲ್ಲು 3")}
BHIKA = {"en": "Bhika", "kn": "ಭಿಕಾ"}  # he is in Night Two alone
STOPS_AT = TWO_FIRST + 2  # where she asks


class RestsOn(Sarvams):
    """Every answer rests on `line`: the made-up check offers it, as the real one can only choose what it was given."""

    line = 5

    async def _check(self, **request):
        if "line" not in request["questions"]:
            return await super()._check(**request)
        self.asked_to_check.append(request)
        kinds = {"tells": proof(), "same": same(), "line": stands_on({self.line: 0.9})}
        return await self._next([], next((kinds[name] for name in request["questions"] if name in kinds), looks()))


@pytest.fixture
def opens(tmp_path, made_night, browser, monkeypatch):  # noqa: F811
    monkeypatch.setattr("tests.test_walk_alone.Clock", AtNoon)
    monkeypatch.setattr("tests.test_walk_alone.Sarvams", RestsOn)
    there = []

    def begin(code):
        there.append(Alone(tmp_path, made_night, browser, code))
        return there[0].__enter__()

    yield begin
    there[0].__exit__(None, None, None)


def everything_given(sarvam):
    """All that a model has been given so far."""
    return json.dumps([*sarvam.asked_to_write, *sarvam.asked_to_check], ensure_ascii=False, default=str)


def hears_nothing_of_two(app, page, code):
    """On the screen, in what the server has told her page, and in what was fetched."""
    told = everything(page) + "".join(app.frames)
    assert BHIKA[code] not in told and CALLED[code] not in told and NIGHTS[code][1] not in everything(page)
    fetched = page.evaluate("performance.getEntriesByType('resource').map((one) => one.name)")
    assert not [name for name in fetched if "/2/" in name or "made-up-two" in name]


def reads_on_to(page, last):
    page.wait_for_selector(".page [data-line]")
    page.wait_for_timeout(1300)
    while seen(page)[-1] < last:
        scroll_to(page, seen(page)[-1])
        page.wait_for_timeout(1300)


def finishes_one(app, page, way):
    tap(page, "begin", way)
    if way == "ear":
        wait_for(page, lambda: app.her and app.her["place"] == "ended", seconds=20)
        page.locator("#app").get_by_text(app.night.cards()[0].question[app.code]).first.wait_for()
        page.wait_for_timeout(850)  # a button that has just come takes no press at first
        page.get_by_role("button", name=words_in(app.code)["alone"]["label"]["back"]).click()
    else:
        reads_on_to(page, LAST)
        wait_for(page, lambda: app.her["furthest"] == LAST)


def asks_in_writing(page, words):
    tap(page, "ask")
    tap(page, "type")
    page.locator("textarea").fill(words)
    tap(page, "send")


@pytest.mark.parametrize(("code", "way"), [("en", "ear"), ("kn", "eye")])
def test_from_the_end_of_night_one_to_the_end_of_night_two(opens, code, way):
    app = opens(code)
    page, words, (one, two, three) = app.open(), words_in(code), NIGHTS[code]
    loaded = []
    page.on("domcontentloaded", lambda page: loaded.append(page.url))
    hears_nothing_of_two(app, page, code)
    finishes_one(app, page, way)
    tap(page, "leave")

    # The row of nights.
    page.wait_for_selector(".phone.home")
    assert page.locator(".home h1").inner_text() == words["back"]["finished"].format(night=one)
    row = page.locator(".nights").inner_text()
    assert [one.inner_text() for one in page.locator(".nights b").all()] == words["alone"]["moons"] and CALLED[code] in row
    assert app.her["furthest"] == LAST and page.locator(".main").inner_text() == words["back"]["go_on_to"].format(night=two)
    app.is_hers(page)
    fetched = page.evaluate("performance.getEntriesByType('resource').map((one) => one.name)")
    assert not [name for name in fetched if "/2/" in name], "she has not opened it"

    # On to it, and one question that only Night Two tells.
    before = everything_given(app.typed)
    assert LINES_OF_TWO["en"][TWO_FIRST] not in before and WHO_IN_TWO not in before
    page.locator(".main").wait_for()
    page.wait_for_timeout(850)
    page.locator(".main").click()
    if way == "ear":
        wait_for(page, lambda: app.her["line"] >= STOPS_AT, seconds=20)
        tap(page, "pause")
        wait_for(page, lambda: app.her["place"] == "paused")
    else:
        page.wait_for_selector(".page [data-line]")
        page.wait_for_timeout(1300)
        wait_for(page, lambda: app.her["furthest"] == seen(page)[-1])
        assert seen(page)[0] == TWO_FIRST
    here = app.her["furthest"]
    assert TWO_FIRST <= here and (app.her["line"] >= TWO_FIRST)
    app.typed.line = TWO_FIRST + 1
    asks_in_writing(page, {"en": "Who rowed the boat?", "kn": "ದೋಣಿ ನಡೆಸಿದ್ದು ಯಾರು?"}[code])
    page.wait_for_selector(".answer")
    assert ANSWER[code] in page.locator(".answer").first.inner_text()
    assert LINES_OF_TWO[code][TWO_FIRST + 1] in page.locator(".rests, .leaf").first.inner_text(), "the book's own line, of Milestone Two"
    given = everything_given(app.typed)
    assert LINES_OF_TWO["en"][TWO_FIRST + 1] in given and LINES["en"][FIRST] in given and WHO_IN_TWO in given
    assert all(LINES_OF_TWO["en"][line] not in given for line in range(here + 1, TWO_LAST + 1)), "nothing after her line"
    app.is_hers(page)

    # And one that only a later night tells.
    tap(page, "go_on" if way == "eye" else "back")
    app.typed.later = True
    asks_in_writing(page, {"en": "Does the lamp burn again?", "kn": "ದೀಪ ಮತ್ತೆ ಉರಿಯುತ್ತದೆಯೇ?"}[code])
    page.wait_for_selector(".answer")
    said = page.locator(".answer").first.inner_text()
    assert ANSWER[code] not in said and words["svaram"]["held_nowhere"] in said, "the made-up check finds it in no line after hers"
    app.typed.later = False

    # To its end, and its three cards.
    tap(page, "go_on")
    if way == "ear":
        wait_for(page, lambda: app.her["place"] == "ended", seconds=25)
    else:
        reads_on_to(page, TWO_LAST)
        wait_for(page, lambda: app.her["furthest"] == TWO_LAST)
        tap(page, "cards")
    hand, cards = Hand(page, code, app.night), app.night.numbered(2).cards()
    hand.sees(hand.words["finished_night"].format(night=two))
    for card in cards:
        hand.turns_the_nights(card, 3, REMEMBERED)
    assert not any(hand.shows(card.question[code]) for card in app.night.cards()), "Milestone One's wait for their own days"
    app.is_hers(page)

    # What she kept, and how far she has come.
    if page.locator(".phone.home").count() == 0:
        tap(page, "leave")
    page.wait_for_selector(".phone.home")
    assert page.locator(".home h1").inner_text() == words["back"]["finished"].format(night=two)
    assert app.her["furthest"] == TWO_LAST and page.locator(".main").all_inner_texts() == [words["cards"]["see"]], "those of Milestone One have not been looked at"
    assert page.locator(".wall .of-the-rest").inner_text() == words["back"]["goes_on"]
    tap(page, "share_kept")
    page.wait_for_selector(".picture img")
    assert loaded == []


WATCHES = """() => { window.homes = 0; new MutationObserver(() => { homes += Boolean(document.querySelector(".phone.home, .in-mid-night, .awaited")); })
  .observe(document.getElementById("app"), { childList: true, subtree: true, attributes: true }); }"""


@pytest.mark.parametrize(("code", "way"), [("en", "ear"), ("kn", "eye"), ("kn", "ear"), ("en", "eye")])
def test_from_the_last_line_of_one_straight_into_two_and_all_six_cards_are_hers(opens, code, way):
    """One press at the end, and the next one is heard or read, with no first screen between. The server has One as finished before that: its cards are made, and wait. Five a day is for those that come back:
    three of Night One, left where they are, and three of Night Two."""
    app = opens(code)
    page, words, (one, two, _) = app.open(), words_in(code), NIGHTS[code]
    loaded = []
    page.on("domcontentloaded", lambda page: loaded.append(page.url))
    finishes_one(app, page, way)
    page.evaluate(WATCHES)
    onward = words["back"]["go_on_to"].format(night=two)
    page.wait_for_selector(".wall .main[data-press=go_on][data-value='2']")
    said = " ".join(everything(page).split())
    assert page.locator(".wall .main").inner_text() == onward and words["alone"]["the_end"][0].format(night=one) in said and CALLED[code] in said
    assert words["alone"]["the_end"][1] not in said and words["back"]["goes_on"] not in said and app.her["furthest"] == LAST
    app.is_hers(page)
    fetched = page.evaluate("performance.getEntriesByType('resource').map((one) => one.name)")
    assert not [name for name in fetched if "/2/" in name], "she has not opened it"

    page.wait_for_timeout(850)
    page.locator(".wall .main").click()
    if way == "ear":
        wait_for(page, lambda: app.her["line"] >= TWO_FIRST and app.her["place"] == "reading")
        until(page, "!book().paused")
    else:
        page.wait_for_selector(f".page [data-line='{TWO_FIRST}']")
        page.wait_for_timeout(1300)
        assert seen(page)[0] == TWO_FIRST
        wait_for(page, lambda: app.her["furthest"] >= TWO_FIRST)
    assert page.evaluate("homes") == 0, "no first screen between"

    if way == "ear":
        wait_for(page, lambda: app.her["place"] == "ended" and app.her["line"] == TWO_LAST, seconds=25)
    else:
        reads_on_to(page, TWO_LAST)
        wait_for(page, lambda: app.her["furthest"] == TWO_LAST)
        tap(page, "cards")
    hand = Hand(page, code, app.night)
    for card in app.night.numbered(2).cards():
        hand.turns_the_nights(card, 3, REMEMBERED)
    if page.locator(".phone.home").count() == 0:
        tap(page, "leave")
    page.wait_for_selector(".phone.home")
    hand.press("tab_cards")
    for card in app.night.cards():
        hand.turns_the_nights(card, 3, REMEMBERED)
    hand.sees(hand.words["all_done"])
    assert loaded == []
