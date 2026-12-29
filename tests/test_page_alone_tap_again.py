"""His find of 29 December 2026 on his iPhone: from a club's page into his own book, which stood in Milestone Two: "Tap to listen", the book is heard, and the press comes back at every tap.
A phone that has loaded nothing of the sound before a finger forgets where the sound was sent; then it is heard from another place, and nothing "moves" where the page looks for it."""

import pytest

from tests.page_alone_browser import Phones, alone, browser, has, tap  # noqa: F401
from tests.page_server import FIRST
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
