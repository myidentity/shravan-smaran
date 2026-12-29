"""His find of 29 December 2026 on his iPhone: from a club's page into his own book, which stood in Milestone Two: "Tap to listen", the book is heard, and the press comes back at every tap.
A phone that has loaded nothing of the sound before a finger forgets where the sound was sent; then it is heard from another place, and nothing "moves" where the page looks for it."""

import pytest

from tests.page_alone_browser import STILL, Phones, alone, browser, has, scroll_to, tap  # noqa: F401
from tests.page_browser import wait_for
from tests.page_server import FIRST, a_night
from tests.test_page_alone_go_on import TWOS_FIRST, comes  # noqa: F401

pytestmark = pytest.mark.browser
HELD = "HTMLMediaElement.prototype.real = HTMLMediaElement.prototype.play; HTMLMediaElement.prototype.play = async () => { throw new DOMException('no', 'NotAllowedError'); };"
HER_SECOND = 5  # where the stand-in's sound stands for each of these places
PLACES = [(FIRST + 27, TWOS_FIRST + 5), (FIRST + 5, FIRST + 5), (TWOS_FIRST + 5, TWOS_FIRST + 5), (FIRST + 5, TWOS_FIRST + 5)]


@pytest.mark.parametrize("forgets", [False, True], ids=["the phone keeps the place", "the phone forgets the place"])
@pytest.mark.parametrize(("line", "furthest"), PLACES, ids=["near the end of one, inside two", "inside one", "inside two", "early in one, inside two"])
def test_one_tap_lets_it_be_heard_from_her_place_and_the_press_does_not_come_back(alone, comes, line, furthest, forgets):  # noqa: F811
    alone.be(line=line, furthest=furthest, finished=None if line == furthest else False)
    page = comes(script=HELD)
    page.wait_for_selector('button[data-press="listen"]')
    page.evaluate("() => { HTMLMediaElement.prototype.play = HTMLMediaElement.prototype.real; }")
    if forgets:
        page.evaluate("() => { book().currentTime = 0; }")
    tap(page, "listen")
    page.wait_for_timeout(2500)
    heard = page.evaluate("() => [book().paused, book().currentTime]")
    assert not has(page, "listen"), ("the press came back though the book is heard", heard)
    assert not heard[0] and heard[1] >= HER_SECOND, ("it is heard, and from her place", heard)


# A phone may also land a hair before the second it was sent to. From there the sound comes to her line by itself; whoever sends it back each time never lets it get there.
LANDS_SHORT = """(() => {
  const own = Object.getOwnPropertyDescriptor(HTMLMediaElement.prototype, "currentTime");
  window.sent = [];
  Object.defineProperty(HTMLMediaElement.prototype, "currentTime", { get: own.get, set(second) { sent.push(second); own.set.call(this, Math.max(0, second - 0.2)); } });
})();"""


@pytest.mark.parametrize("line", [FIRST + 5, TWOS_FIRST + 5], ids=["inside one", "inside two"])
def test_a_phone_that_lands_a_little_before_her_line_is_not_sent_there_again_and_again(alone, comes, line):  # noqa: F811
    alone.be(line=line)
    page = comes("", script=LANDS_SHORT)
    tap(page, "go_on")  # a finger, or the browser holds the sound back
    page.wait_for_timeout(2500)
    heard = page.evaluate("[book().currentTime, book().paused, book().readyState, sent]")
    assert heard[0] > HER_SECOND + 1 and len(heard[3]) <= 4 and not has(page, "listen"), heard


# His second find of that evening, on the same iPhone: he left by the arrow and went on, or read a little and listened again, and the press came back while the voice was heard. A phone takes its time to
# land where the sound was sent to: it tells the old second meanwhile, and plays on from there. Whoever sends it again at every look begins that time anew, and it never lands.
LANDS_LATE = """(() => {
  const own = Object.getOwnPropertyDescriptor(HTMLMediaElement.prototype, "currentTime");
  window.sent = [];
  window.stands = (second) => own.set.call(book(), second);
  Object.defineProperty(HTMLMediaElement.prototype, "currentTime", { get: own.get, set(second) {
    sent.push(second);
    if (%s && this.paused) return; // it forgets what it was told before it played
    clearTimeout(this.lands);
    this.lands = setTimeout(() => own.set.call(this, second), 500);
  } });
})();"""
PHONES = pytest.mark.parametrize("forgets", ["false", "true"], ids=["it lands late", "it forgets what it was told while it stood, and lands late"])
MOST = 3  # so often may the sound be sent for one press, where it comes to her line at all


def heard_after(page, seconds=3.5):
    page.evaluate("sent.length = 0")
    return lambda: (page.wait_for_timeout(int(seconds * 1000)), page.evaluate("[book().paused, book().currentTime, sent.length, Number(document.querySelector('.sheet p.now')?.dataset.key)]"))[1]


@PHONES
def test_from_the_text_back_to_an_earlier_line_the_sound_comes_there_and_the_press_stays_away(alone, comes, forgets):  # noqa: F811
    """Far from where the sound stood: she listened further on, went up in the text, and listens from there."""
    alone.read(a_night(lines=40, seconds_a_line=1.0), None)
    alone.be(line=FIRST + 20)
    page = comes("", script=LANDS_LATE % forgets)
    tap(page, "go_on")
    page.wait_for_function("book().currentTime > 21 && !book().paused")
    tap(page, "read")
    page.wait_for_selector(".page [data-line]")
    page.wait_for_timeout(STILL)
    scroll_to(page, FIRST)
    wait_for(page, lambda: alone.you["line"] == FIRST)
    heard = heard_after(page)
    tap(page, "listen_on")
    paused, second, sent, line = heard()
    assert not has(page, "listen") and not paused, (second, sent)
    assert 0 < second < 5 and line <= FIRST + 4 and sent <= MOST, (second, sent, line)


@PHONES
def test_after_the_arrow_in_a_long_line_it_goes_on_in_that_line_and_the_press_stays_away(alone, comes, forgets):  # noqa: F811
    """More than five seconds into her line she leaves; what sounds there at first is her own line, wherever in it."""
    alone.read(a_night(lines=8, seconds_a_line=12.0), None)
    alone.be(line=FIRST + 2)
    page = comes("", script=LANDS_LATE % forgets)
    tap(page, "go_on")
    page.wait_for_function("book().currentTime > 24.1 && !book().paused")
    page.evaluate("stands(24 + 7)")
    page.wait_for_timeout(300)
    tap(page, "leave")
    page.wait_for_selector(".in-mid-night")
    heard = heard_after(page)
    tap(page, "go_on")
    paused, second, sent, line = heard()
    assert not has(page, "listen") and not paused, (second, sent)
    assert 24 < second < 36 and line == FIRST + 2 and sent <= MOST, (second, sent, line)


def test_a_phone_that_never_comes_to_her_line_is_not_sent_for_ever(alone, comes):  # noqa: F811
    """Then the press stands there, and the next tap tries it anew."""
    alone.read(a_night(lines=40, seconds_a_line=1.0), None)
    alone.be(line=FIRST + 20)
    page = comes("", script=(LANDS_LATE % "false").replace("this.lands = setTimeout", "0 && setTimeout"))
    tap(page, "go_on")
    page.wait_for_selector('button[data-press="listen"]')
    page.wait_for_timeout(2500)
    assert has(page, "listen") and 2 <= page.evaluate("sent.length") <= 4, page.evaluate("sent")
    was = page.evaluate("sent.length")
    tap(page, "listen")
    assert page.evaluate("sent.length") > was
