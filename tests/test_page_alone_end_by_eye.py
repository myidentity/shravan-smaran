"""The night's end by eye, when a club that writes is hers: the way to the letters is there when the last line is before her, stays there, and stands on the screen with it.
And "Night One is over" is said to nobody whom the server has not counted as finished."""

import pytest

from tests.page_alone_browser import STILL, alone, browser, has, opens, scroll_to, seen, tap  # noqa: F401
from tests.page_alone_screens import a_book
from tests.page_browser import LOW, PHONE, settle, wait_for
from tests.page_cards_server import NIGHT
from tests.page_letters_end_screens import PUT, of_a_club
from tests.page_server import FIRST
from tests.test_page_alone_twice import twice

pytestmark = pytest.mark.browser

HIGHER = "main:has([data-key=over]) .wall { padding-top: 104px !important; }"  # a made-up end's panel, 90 px higher than it is
NOW = """() => {
  const box = (one) => one?.getBoundingClientRect(), page = box(document.querySelector(".page")), last = box([...document.querySelectorAll("[data-line]")].at(-1));
  const way = box(document.querySelector(".wall [data-press=to_letters], .wall [data-press=cards]"));
  return { way: Boolean(way), inSight: Boolean(way) && way.top >= 0 && way.bottom <= innerHeight, over: document.querySelector(".wall h1")?.innerText ?? null,
    whole: last.top >= box(document.querySelector(".crown")).bottom - 0.5 && last.bottom <= page.bottom - 25.5 }; }"""
OVER = "You reached Milestone One."


def at(page):
    return page.evaluate(NOW)


def looks(page, times=4):
    """What stands there, looked at several times over some seconds: a panel that comes and goes does it once a second."""
    found = []
    for _ in range(times):
        page.wait_for_timeout(STILL)
        found.append(at(page))
    return found


@pytest.fixture
def near(alone, opens):  # noqa: F811
    """She reads by eye, and all but the last line has stood before her. `from_`: or she is somewhere else."""

    def go(size=PHONE, script=of_a_club(), code="en", from_=None, cards=False, higher=False):
        alone.read(a_book(), None)  # nothing after Milestone One is here: else there is no end
        alone.be(code, line=alone.last - 14 if from_ is None else from_, way="eye", finished=False)
        if cards:
            alone.hold(*NIGHT)
        page = opens(size=size, script=script, locale=f"{code}-IN")
        settle(page)
        if higher:
            page.add_style_tag(content=HIGHER)
        tap(page, "go_on")
        page.wait_for_selector(".page")
        page.wait_for_timeout(STILL)
        if from_ is None:
            page.evaluate(PUT, -40)
            page.wait_for_timeout(STILL)
        assert not at(page)["way"] and not alone.you["finished"]
        return page

    return go


def to_the_bottom(page):
    page.evaluate("document.querySelector('.page').scrollTo(0, 1e6)")


@pytest.mark.parametrize("size", [PHONE, LOW])
@pytest.mark.parametrize(("script", "cards"), [(of_a_club(), False), (of_a_club(), True), (None, True)])
def test_at_the_very_bottom_there_is_the_way_on_and_it_stays(near, alone, size, script, cards):  # noqa: F811
    """The last line has gone up out of the window: what she has seen is the screen that ends with it."""
    page = near(size, script, cards=cards)
    to_the_bottom(page)
    page.wait_for_timeout(100)
    assert seen(page) == [], "no line stands there whole"
    found = looks(page)
    assert all(one["way"] and one["inSight"] and one["over"] == OVER for one in found), found
    assert alone.you["finished"] and alone.last - 12 < alone.you["line"] < alone.last, "her place is the first line of that screen"
    assert alone.said("view")[-1] == {"t": "view", "first": alone.you["line"], "last": alone.last}


@pytest.mark.parametrize("under", [1, 14, 25, 27, 31, 38])
@pytest.mark.parametrize(("size", "code", "cards"), [(PHONE, "en", False), (LOW, "en", True), (LOW, "kn", False)])
def test_wherever_the_last_line_stops_the_way_comes_and_neither_goes_again(near, alone, under, size, code, cards):  # noqa: F811
    """`under`: so many px of the page are under the last line. In the last 26 of them the text fades."""
    page = near(size, code=code, cards=cards)
    page.evaluate(PUT, under)
    found = looks(page)
    assert all(one["way"] and one["inSight"] and one["whole"] for one in found), found
    assert alone.you["finished"] and alone.you["furthest"] == alone.last


@pytest.mark.parametrize("under", [1, 27, 60, 88, 100, 125])
def test_a_panel_that_is_much_higher_comes_and_goes_no_more_than_a_low_one(near, under):
    """The rule does not rest on how high the end's panel is."""
    page = near(LOW, higher=True)
    page.evaluate(PUT, under)
    found = looks(page)
    assert all(one["way"] and one["inSight"] and one["whole"] for one in found), found


@pytest.mark.parametrize("higher", [False, True])
def test_back_up_from_the_end_the_panel_goes_once_and_stands_still_at_every_step(near, higher):
    page = near(LOW, higher=higher)
    page.evaluate(PUT, 30)
    page.wait_for_timeout(STILL)
    assert at(page)["way"]
    steps = []
    for _ in range(13):  # the panel goes when the last line is 30 px further down than the lowest panel was: the higher the panel, the later
        page.evaluate("document.querySelector('.page').scrollBy(0, -30)")
        found = {one["way"] for one in looks(page, 3)}
        assert len(found) == 1, f"it comes and goes, after {steps}"
        steps.append(found.pop())
    assert steps[0] and not steps[-1] and steps == sorted(steps, reverse=True), steps


def test_a_line_that_has_not_come_up_yet_is_not_the_end(near, alone):  # noqa: F811
    page = near(LOW)
    page.evaluate(PUT, -3)
    assert not any(one["way"] for one in looks(page, 2)) and not alone.you["finished"]


# ---- she has jumped far ahead


@pytest.mark.parametrize("size", [PHONE, LOW])
@pytest.mark.parametrize("jump", [to_the_bottom, lambda page: page.evaluate(PUT, 10)], ids=["the bottom", "the last line"])
def test_who_has_jumped_to_the_end_says_so_first_and_then_the_letters_stand_there(near, alone, size, jump):  # noqa: F811
    page = near(size, from_=FIRST)
    before = dict(alone.you)
    jump(page)
    page.wait_for_selector("[data-press=read_far]")
    found = looks(page, 3)
    assert not any(one["way"] or one["over"] for one in found) and alone.you == before, "she is not counted, and is not told that it is over"
    pair = page.locator(".pair button")
    assert pair.evaluate_all("all => all.map((one) => [one.dataset.press, one.className])") == [["read_far", "main"], ["ask", "plain"]]
    tap(page, "read_far")
    page.wait_for_selector(".wall [data-press=to_letters]")
    wait_for(page, lambda: alone.you["finished"])
    found = looks(page, 3)
    assert all(one["way"] and one["inSight"] and one["over"] == OVER for one in found), found


def test_only_the_last_line_makes_i_have_read_this_far_the_main_press(near):
    page = near(from_=FIRST)
    scroll_to(page, FIRST + 40)
    page.wait_for_selector("[data-press=read_far]")
    assert page.locator(".wall .main").get_attribute("data-press") == "ask"


@pytest.mark.parametrize("cards", [True, False])
def test_who_has_no_club_that_writes_and_has_jumped_is_not_told_either_that_it_is_over(near, alone, cards):  # noqa: F811
    page = near(script=None, from_=FIRST, cards=cards)
    to_the_bottom(page)
    page.wait_for_selector("[data-press=read_far]")
    assert not at(page)["over"] and not alone.you["finished"] and page.locator(".wall .main").get_attribute("data-press") == "ask"


@pytest.mark.parametrize(("press", "then"), [("read_far", ".wall [data-press=to_letters]"), ("ask", ".speaks")])
def test_there_a_finger_that_lands_twice_does_one_thing(near, alone, press, then):  # noqa: F811
    page = near(LOW, from_=FIRST, cards=True)
    page.evaluate(PUT, 10)
    page.wait_for_selector("[data-press=read_far]")
    twice(page, press)
    assert page.locator(then).count() == 1 and page.evaluate("location.pathname") == "/"
    assert len(alone.said("read_far")) == (press == "read_far") and alone.said("typed") == []


def test_i_have_read_this_far_that_the_server_never_heard_ends_nothing(near, alone):  # noqa: F811
    """The server's own number is the one that counts, also here."""
    page = near(from_=FIRST)
    to_the_bottom(page)
    page.wait_for_selector("[data-press=read_far]")
    alone.why = {"read_far": "here"}
    tap(page, "read_far")
    wait_for(page, lambda: alone.said("read_far"))
    alone.say(alone.state())
    page.wait_for_function("() => !document.querySelector('.wall h1')")
    assert not alone.you["finished"]
