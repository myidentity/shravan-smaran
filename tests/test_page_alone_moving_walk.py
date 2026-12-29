"""She reads by eye without ever resting: her place goes with her while the text goes by slowly, and what flies by counts for nothing."""

import pytest

from tests.finger import Finger, goes_by, stood, watch
from tests.page_alone_browser import STILL, alone, browser, has, opens, scroll_to, seen, settle, tap  # noqa: F401
from tests.page_browser import LOW, PHONE, wait_for
from tests.page_cards_server import NIGHT
from tests.page_server import FIRST, a_night

pytestmark = pytest.mark.browser

SLOWLY = (60, 500)  # px, and the milliseconds after each: never still for a second
HIGH = "Math.round(document.querySelector('.page').clientHeight)"
LINES = {FIRST + k: "He walked along the river until the evening came, and nobody saw him." for k in range(140)}  # two rows each, as most of the book's


@pytest.fixture
def text(alone, opens):  # noqa: F811
    """She reads on by eye in the middle of the night, and one screen has counted."""

    def go(size=PHONE, lines=140, from_=FIRST + 40, cards=(), rests=True, two=True):
        alone.read(a_night(lines=lines, texts={"en": LINES}), two)
        alone.be(line=from_, furthest=from_, way="eye").gives = list(cards)
        page = opens(size=size)
        settle(page)
        tap(page, "go_on")
        page.wait_for_selector(".page")
        page.wait_for_timeout(STILL if rests else 200)
        return page

    return go


def numbers(alone):  # noqa: F811
    return alone.you["line"], alone.you["furthest"]


# ---- slowly


@pytest.mark.parametrize("size", [PHONE, LOW])
def test_twelve_seconds_without_a_rest_and_her_place_has_gone_with_her(text, alone, size):  # noqa: F811
    page = text(size)
    before, said = numbers(alone), len(alone.said("view"))
    goes_by(page, *SLOWLY, times=24)
    told = len(alone.said("view")) - said
    assert 5 <= told <= 13, "about once a second, while she moves it"
    assert numbers(alone)[0] > before[1] + 1, "more than the first screen lies behind her"
    page.wait_for_timeout(STILL)
    lines = seen(page)
    assert not has(page, "read_far") and numbers(alone) == (lines[0], lines[-1])


@pytest.mark.parametrize("size", [PHONE, LOW])
@pytest.mark.parametrize(("of_a_third", "is_reading"), [(0.8, True), (1.25, False)])
def test_the_line_lies_at_a_third_of_the_window_in_a_second(text, alone, size, of_a_third, is_reading):  # noqa: F811
    """An even movement in every frame, a little slower than that and a little faster."""
    page = text(size)
    said = len(alone.said("view"))
    page.evaluate(
        """async (part) => {
          const page = document.querySelector(".page"), from = page.scrollTop, began = performance.now();
          const high = page.getBoundingClientRect().bottom - 26 - document.querySelector(".crown").getBoundingClientRect().bottom;
          for (let t = 0; t < 4.5; ) {
            await new Promise(requestAnimationFrame);
            t = (performance.now() - began) / 1000;
            page.scrollTo(0, from + (part * high * t) / 3);
          }
        }""",
        of_a_third,
    )
    told = len(alone.said("view")) - said
    assert told >= 3 if is_reading else told == 0
    page.wait_for_timeout(STILL)
    assert has(page, "read_far") != is_reading


def test_from_there_on_screen_by_screen_the_end_is_the_end(text, alone):  # noqa: F811
    page = text(lines=80, cards=NIGHT, two=None)
    goes_by(page, *SLOWLY, times=24)
    for _ in range(40):
        page.wait_for_timeout(STILL)
        if (last := seen(page)[-1]) == alone.last:
            break
        scroll_to(page, last)
    page.wait_for_selector(".wall h1")
    assert page.locator(".wall h1").inner_text() == "You reached Milestone One." and has(page, "cards")
    assert alone.you["finished"] and alone.said("read_far") == []


def test_by_her_own_finger_too_one_drag_after_the_other(text, alone):  # noqa: F811
    """What this browser makes of real touches: a drag, the little that glides after it, and at once the next."""
    page = text()
    finger, before = Finger(page), numbers(alone)
    for _ in range(6):
        finger.drags(230, 1.7)
    assert numbers(alone)[0] > before[1], "while she moves it"
    page.wait_for_timeout(STILL + 700)
    lines = seen(page)
    assert not has(page, "read_far") and numbers(alone) == (lines[0], lines[-1])


def test_nothing_is_looked_at_within_the_first_second_of_a_movement_nor_when_the_page_moves_by_itself(text, alone):  # noqa: F811
    page = text()
    said = len(alone.said("view"))
    goes_by(page, 30, 200, times=4)
    assert len(alone.said("view")) == said
    page.wait_for_timeout(STILL)
    said = len(alone.said("view"))
    page.add_style_tag(content=".page p { font-size: 25px !important; line-height: 1.7 !important }")  # as large letters would
    page.wait_for_timeout(STILL)
    goes = len(alone.said("view")) - said
    assert goes <= 1 and not has(page, "read_far"), "one look, when it stands again"


# ---- fast


def test_a_leap_of_six_screens_is_looking_ahead(text, alone):  # noqa: F811
    page = text()
    before = numbers(alone)
    page.evaluate(f"document.querySelector('.page').scrollBy(0, 6 * {HIGH})")
    page.wait_for_selector('button[data-press="read_far"]')
    page.wait_for_timeout(STILL)
    assert numbers(alone) == before and has(page, "read_far")


@pytest.mark.parametrize("size", [PHONE, LOW])
def test_six_screens_in_a_second_and_a_half_as_a_finger_makes_them_are_looking_ahead(text, alone, size):  # noqa: F811
    page = text(size)
    before = numbers(alone)
    page.evaluate(
        """async () => {
          const page = document.querySelector(".page"), from = page.scrollTop, far = 6 * page.clientHeight, began = performance.now();
          for (let part = 0; part < 1; ) {
            await new Promise(requestAnimationFrame);
            part = Math.min(1, (performance.now() - began) / 1500);
            page.scrollTo(0, from + far * (1 - (1 - part) ** 3));
          }
        }"""
    )
    assert numbers(alone) == before and not has(page, "read_far")
    page.wait_for_selector('button[data-press="read_far"]')
    page.wait_for_timeout(STILL)
    assert numbers(alone) == before


def test_a_real_flick_counts_for_nothing_in_its_flight_and_glides_to_its_end(text, alone):  # noqa: F811
    page = text()
    before, said = numbers(alone), len(alone.said("view"))
    watch(page)
    finger = Finger(page)
    finger.flicks()
    finger.flicks()
    page.wait_for_selector('button[data-press="read_far"]')
    way = stood(page)
    assert way[-1][1] - way[0][1] > 2 * page.evaluate(HIGH) and way[-1][0] > 1.0, "it glides for more than a second"
    assert numbers(alone) == before and len(alone.said("view")) == said + 1, "looked at once, when it has come to rest"
    assert page.evaluate("window.written") == []


def test_the_slow_end_of_a_flick_does_not_count_what_the_flick_has_left_out(text, alone):  # noqa: F811
    """It runs out so slowly that its last second alone would be reading, and there just a screen is left out before what she sees: the look would count it, and then also where the text stands at last, which
    is more than a screen away from what she has read."""
    page = text()
    before = numbers(alone)
    many = before[1] - before[0] + 1
    page.evaluate(
        """async (to) => {
          const page = document.querySelector(".page"), edge = document.querySelector(".crown").getBoundingClientRect().bottom, from = page.scrollTop;
          const top = (line) => page.querySelector(`[data-line="${line}"]`).getBoundingClientRect().top;
          const far = top(to) - edge - 4, slow = 2.6 * (top(to) - top(to - 1)), began = performance.now();
          const at = (t) => (t < 0.9 ? (far - slow) * (1 - (1 - t / 0.9) ** 2) : far - slow * (1 - (t - 0.9) / 2));
          for (let t = 0; t < 2.9; ) {
            await new Promise(requestAnimationFrame);
            t = Math.min(2.9, (performance.now() - began) / 1000);
            page.scrollTo(0, from + at(t));
          }
        }""",
        before[1] + many + 2,
    )
    assert numbers(alone) == before
    page.wait_for_selector('button[data-press="read_far"]')
    assert numbers(alone) == before


# ---- what waits until it stands, or until she rests


def test_the_end_counts_while_she_moves_and_its_panel_comes_when_she_rests(text, alone):  # noqa: F811
    page = text(lines=80, from_=FIRST + 72, cards=NIGHT, two=None)
    assert not alone.you["finished"]
    watch(page)
    for _ in range(60):
        goes_by(page, 20, 200, times=1)
        if alone.you["finished"]:
            break
    assert alone.you["finished"] and page.locator(".wall h1").count() == 0, "it has counted, and nothing has come under her finger"
    goes_by(page, 20, 200, times=6)
    assert page.locator(".wall h1").count() == 0 and page.evaluate("window.written") == []
    page.wait_for_selector(".wall h1")
    page.wait_for_timeout(STILL)
    assert seen(page)[-1] == alone.last, "and it stands over the panel"


def test_who_scrolls_on_as_soon_as_the_text_is_there_is_not_put_back_to_where_it_opened(text, alone):  # noqa: F811
    page = text(rests=False)
    watch(page)
    goes_by(page, *SLOWLY, times=12)
    assert numbers(alone)[0] > FIRST + 41, "the server has answered while she moved it"
    assert page.evaluate("window.written") == [] and page.evaluate("document.querySelector('.page').scrollTop") == pytest.approx(stood(page)[0][1] + 11 * SLOWLY[0], abs=2)


def test_what_changes_its_size_does_not_stop_a_text_that_glides(text):
    page = text()
    watch(page)
    written = page.evaluate(
        """async () => {
          const page = document.querySelector(".page"), style = document.head.appendChild(document.createElement("style"));
          for (let frame = 0; frame < 90; frame++) {
            await new Promise(requestAnimationFrame);
            if (frame === 40) style.textContent = ".page p { line-height: 1.7 !important } .wall { padding-top: 60px !important }";
            page.scrollBy(0, 2);
          }
          return window.written.length;
        }"""
    )
    assert written == 0


def test_what_has_changed_its_size_under_a_text_that_glides_is_made_good_when_it_stands(text):
    """Her line goes back to where it stood when she let go."""
    page = text()
    line, where = page.evaluate(
        """async () => {
          const page = document.querySelector(".page"), edge = document.querySelector(".crown").getBoundingClientRect().bottom;
          for (let frame = 0; frame < 30; frame++) {
            page.scrollBy(0, 3);
            await new Promise(requestAnimationFrame);
          }
          const one = [...page.querySelectorAll("[data-line]")].find((line) => line.getBoundingClientRect().top >= edge), { top } = one.getBoundingClientRect();
          document.head.appendChild(document.createElement("style")).textContent = ".page p { line-height: 1.7 !important }";
          return [one.dataset.line, top];
        }"""
    )
    page.wait_for_timeout(STILL)
    assert page.evaluate("line => document.querySelector(`[data-line='${line}']`).getBoundingClientRect().top", line) == pytest.approx(where, abs=1)


def test_without_a_line_nothing_is_lost_and_not_every_second_is_kept(text, alone):  # noqa: F811
    page = text()
    alone.drop(stay_away=True)
    page.wait_for_timeout(300)
    said, before = len(alone.said("view")), numbers(alone)
    goes_by(page, *SLOWLY, times=24)
    page.wait_for_timeout(STILL)
    assert numbers(alone) == before and not has(page, "read_far")
    lines = seen(page)
    alone.open = True
    wait_for(page, lambda: numbers(alone) == (lines[0], lines[-1]), seconds=12)
    assert len(alone.said("view")) - said <= 3, "as few as it takes"
