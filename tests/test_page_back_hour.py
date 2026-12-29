"""When in her day the book suits her: none before she presses, one of the four at most, the same press takes it off. It is kept on her phone with the day in India on which she first
chose, and told to nobody. From the day after on, one sentence greets her with it. The question stands where something of the book waits for her: here Milestone Two does. Where nothing does,
`test_page_goes_on.py`."""

import json
from datetime import datetime, timedelta

import pytest

from book.day import INDIA
from tests.back_key import entries
from tests.page_alone_browser import KEPT, alone, browser, everything, opens, tap  # noqa: F401
from tests.page_alone_server import SECRET
from tests.page_back_screens import LATER, bring, chose, day_in_india, on_this_phone
from tests.page_browser import wait_for
from tests.page_cards_server import NIGHT
from tests.phone import words_in

pytestmark = pytest.mark.browser
FOUR = ["way", "dinner", "sleep", "any"]
ON_THE_LATER_DAY = {"way": "On your way to work?", "dinner": "After dinner?", "sleep": "Before you sleep?", "any": "Any time is good."}
CHOSEN = "all => all.filter((one) => one.getAttribute('aria-pressed') === 'true').map((one) => one.dataset.value)"
TURNS = "window.ahead = 0; (() => { const now = Date.now.bind(Date); Date.now = () => now() + window.ahead; })();"


def chosen(page):
    """What stands there as chosen: to be seen, and for whoever has it read out."""
    said = page.locator("[data-press=suits]").evaluate_all(CHOSEN)
    assert page.locator("[data-press=suits]:has(.chosen)").evaluate_all("all => all.map((one) => one.dataset.value)") == said
    return said


def held(page):
    return json.loads(page.evaluate("(place) => localStorage.getItem(place)", KEPT)).get("hour")


def greets(page):
    said = page.locator(".home .promise-box p")
    return said.inner_text() if said.count() else None


def india_is(page, day, hour, minute):
    """The phone's clock is turned to this time of day in India, so many days from today."""
    wanted = (datetime.now(INDIA) + timedelta(days=day)).replace(hour=hour, minute=minute, second=0, microsecond=0)
    page.evaluate("(at) => { window.ahead = 0; window.ahead = at - Date.now(); }", wanted.timestamp() * 1000)


def drawn_again(page, server):
    """Something shows that has nothing to do with it."""
    server.club_light = not server.club_light
    server.say({"t": "club_light", "on": server.club_light})
    page.wait_for_function(f"(document.querySelector('.tabs [data-press=club] .due') !== null) === {json.dumps(server.club_light)}")


def test_none_before_she_presses_one_at_most_and_the_same_press_takes_it_off(alone, opens):  # noqa: F811
    page = bring("two_waits", alone, "en", opens)
    assert page.locator("[data-press=suits]").evaluate_all("all => all.map((one) => one.dataset.value)") == FOUR
    assert page.locator("[data-press=suits]").all_inner_texts() == ["Going to work", "After dinner", "Before sleep", "Any time"]
    assert chosen(page) == [] and held(page) is None
    for which in ("sleep", "way", "any", "dinner"):
        tap(page, "suits", which)
        assert chosen(page) == [which] and held(page) == {"which": which, "day": day_in_india()}
    tap(page, "suits", "dinner")
    assert chosen(page) == [] and held(page) is None and greets(page) is None
    assert page.locator(".times[data-one][role=group]").get_attribute("aria-label") == "One a day: when suits you?"


def test_it_stands_chosen_when_she_comes_back(alone, opens):  # noqa: F811
    page = bring("two_waits", alone, "en", opens)
    tap(page, "suits", "sleep")
    page.reload()
    page.wait_for_selector(".phone.home")
    assert chosen(page) == ["sleep"]


def test_on_a_phone_that_keeps_nothing_it_stands_as_long_as_the_page_is_open(alone, opens):  # noqa: F811
    alone.be(line=alone.last).hold(*NIGHT, **LATER)
    page = opens(wait=".phone.home", script="Storage.prototype.setItem = () => { throw new DOMException('no', 'QuotaExceededError'); };")
    tap(page, "suits", "way")
    assert chosen(page) == ["way"] and json.loads(page.evaluate("(place) => localStorage.getItem(place)", KEPT)) == {"secret": SECRET}
    tap(page, "suits", "way")
    assert chosen(page) == []


# The day


def test_the_day_is_that_of_her_first_choice_in_india_and_changing_keeps_it(alone, opens):  # noqa: F811
    alone.be(line=alone.last).hold(*NIGHT, **LATER)
    page = opens(wait=".phone.home", script=TURNS)
    india_is(page, 0, 23, 58)
    tap(page, "suits", "sleep")
    first = held(page)["day"]
    assert first == day_in_india(datetime.now(INDIA).replace(hour=12).timestamp()) and greets(page) is None
    india_is(page, 1, 0, 1)  # midnight in India, and early in the evening in Greenwich
    drawn_again(page, alone)
    assert greets(page) == "Before you sleep? The book is here.", "an open page says it at its next drawing"
    tap(page, "suits", "way")
    assert held(page) == {"which": "way", "day": first} and greets(page) == "On your way to work? The book is here.", "changing does not begin the day anew"
    tap(page, "suits", "way")
    assert held(page) is None and greets(page) is None
    tap(page, "suits", "any")
    assert held(page) == {"which": "any", "day": first + 1} and greets(page) is None, "taken off and chosen again it is a first choice"


def test_the_day_does_not_turn_at_midnight_in_greenwich(alone, opens):  # noqa: F811
    alone.be(line=alone.last).hold(*NIGHT, **LATER)
    page = opens(wait=".phone.home", script=TURNS)
    india_is(page, 1, 5, 20)
    tap(page, "suits", "sleep")
    india_is(page, 1, 5, 40)
    drawn_again(page, alone)
    assert greets(page) is None


@pytest.mark.parametrize("days", [1, 40])
@pytest.mark.parametrize("which", FOUR)
def test_from_the_day_after_on_its_own_sentence_greets_her(alone, opens, which, days):  # noqa: F811
    alone.be(line=alone.last).hold(*NIGHT, due=0 if days == 1 else 3)
    page = opens(known=False, wait=".phone.home", script=on_this_phone(hour=chose(which, days)))
    here = "Your cards are here." if days == 1 else "The book is here."
    assert greets(page) == f"{ON_THE_LATER_DAY[which]} {here}" and chosen(page) == [which]


@pytest.mark.parametrize("which", FOUR)
def test_on_the_day_she_chose_it_no_sentence_stands_there(alone, opens, which):  # noqa: F811
    alone.be(line=alone.last).hold(*NIGHT)
    page = opens(known=False, wait=".phone.home", script=on_this_phone(hour=chose(which)))
    assert greets(page) is None and chosen(page) == [which]


def test_with_the_last_card_of_the_day_the_sentence_speaks_of_the_book(alone, opens):  # noqa: F811
    page = bring("two_waits_the_day_after", alone, "en", opens)
    assert greets(page) == "Before you sleep? Your cards are here."
    alone.held = [{**one, "due": 3} for one in alone.held]
    alone.tell_state()
    page.wait_for_selector(".tabs .due", state="detached")
    assert greets(page) == "Before you sleep? The book is here."


# Told to nobody

EVERY_WORD_OUT = """(() => {
  window.out = [];
  const say = (how) => (...what) => window.out.push([how, ...what.map((one) => (typeof one === "string" ? one : JSON.stringify(one) ?? String(one)))].join(" "));
  const send = WebSocket.prototype.send, wire = say("line");
  WebSocket.prototype.send = function (what) { wire(what); return send.call(this, what); };
  for (const name of ["log", "info", "warn", "error", "debug"]) { const real = console[name], wire = say("log"); console[name] = (...what) => { wire(...what); real(...what); }; }
  for (const name of ["pushState", "replaceState"]) { const real = history[name], wire = say("address"); history[name] = function (...what) { wire(...what); return real.apply(this, what); }; }
  const beacon = navigator.sendBeacon.bind(navigator), called = say("beacon");
  navigator.sendBeacon = (...what) => { called(...what); return beacon(...what); };
})();"""


@pytest.mark.parametrize("club", [None, "letters"])
def test_it_is_told_to_nobody(alone, opens, club):  # noqa: F811
    """She chooses, changes, takes it off, chooses once more; reads, comes back, opens the page again on a later day. All that leaves the page is looked at."""
    alone.be(line=alone.last).hold(*NIGHT, **LATER)
    page = opens(known=False, wait=".phone.home", script=EVERY_WORD_OUT + TURNS + on_this_phone(club=club))
    asked = []
    page.on("request", lambda request: asked.append(f"{request.method} {request.url} {request.post_data or ''} {request.headers}"))
    before = (page.evaluate("window.out.length"), len(alone.heard))
    for which in ("sleep", "way", "dinner", "dinner", "sleep"):
        tap(page, "suits", which)
    page.wait_for_timeout(400)
    assert (page.evaluate("window.out.length"), len(alone.heard)) == before and asked == [], "a press on it says nothing at all"
    india_is(page, 1, 12, 0)
    drawn_again(page, alone)
    assert greets(page)
    tap(page, "restart")
    page.wait_for_selector(".phone.sheet")
    tap(page, "leave")
    page.wait_for_selector(".phone.home")
    out, hellos = page.evaluate("window.out"), len(alone.said("hello"))  # two already, where the page looked at its line after a day in which nothing had come
    page.reload()
    page.wait_for_selector(".phone.home")
    wait_for(page, lambda: len(alone.said("hello")) > hellos)
    out += [*page.evaluate("window.out"), *asked, page.url, page.evaluate("document.title + document.cookie + JSON.stringify(sessionStorage) + JSON.stringify(history.state)")]
    said = [value for message in alone.heard for pair in message.items() for value in pair]
    assert chosen(page) == ["sleep"] and len(out) > 5
    assert not {"hour", "which", "suits", "sleep", "dinner"} & {one for one in said if isinstance(one, str)}
    found = [one for one in out for word in ("suits", "sleep", "dinner", '"hour"', '"which"', str(day_in_india())) if word in one]
    assert not found, found
    assert set(entries(page)[1:]) == {page.url} == {f"{alone.address}/"}


# Whoever reads on this phone after her


def test_it_does_not_stand_there_for_the_next_reader_of_the_phone(alone, opens):  # noqa: F811
    """Two read on it: she has chosen, and he has not."""
    alone.be(line=alone.last).hold(*NIGHT, **LATER)
    page = opens(known=False, wait=".phone.home", script=on_this_phone(beside={"secret": SECRET, "signed": "Ravi"}, hour=chose("sleep", 1)))
    assert chosen(page) == ["sleep"] and greets(page)
    with page.expect_navigation():
        tap(page, "not_you")
    page.wait_for_selector(".phone.home")
    assert chosen(page) == [] and greets(page) is None
    tap(page, "suits", "way")
    with page.expect_navigation():
        tap(page, "not_you")
    page.wait_for_selector(".phone.home")
    assert chosen(page) == ["sleep"], "and hers is hers when she takes it up again"


def test_when_the_server_knows_her_no_more_whoever_begins_and_finishes_here_finds_none_chosen(alone, opens):  # noqa: F811
    page = opens(known=False, wait="[data-press=begin]", script=on_this_phone(hour=chose("sleep", 1)))
    assert held_by_this_phone(page) == {}
    tap(page, "begin", "ear")
    wait_for(page, lambda: alone.you)
    alone.be(place="reading", line=alone.last)
    alone.tell_state()
    tap(page, "leave")
    page.wait_for_selector(".phone.home")
    assert chosen(page) == []


def held_by_this_phone(page):
    return json.loads(page.evaluate("(place) => localStorage.getItem(place)", KEPT) or "{}")


@pytest.mark.parametrize("code", ["en", "kn"])
def test_the_words_of_the_four_and_of_what_is_under_them(alone, opens, code):  # noqa: F811
    page = bring("two_waits", alone, code, opens)
    back = words_in(code)["back"]
    assert page.locator(".home h2").inner_text() == back["when"] and page.locator(".waits").inner_text() == back["waits"]
    assert page.locator("[data-press=suits]").all_inner_texts() == list(back["hours"].values())
    assert "2" not in page.locator(".wall .under").inner_text(), "no number of days"
    assert everything(page).count(back["when"]) == 2, "once to be seen, once as the name of the four"
