"""A finger on the pretend phone, by real touches: it drags the text, and a text that it lets go of at speed glides on by itself, as this browser makes it."""

import time

STEPS = 60  # a second

# Every place at which the text has stood since, with its time, and every time that the page itself has moved it.
WATCHED = """() => {
  const page = document.querySelector(".page"), real = Object.getOwnPropertyDescriptor(Element.prototype, "scrollTop");
  window.stood = []; window.written = [];
  if (window.watched) return;
  window.watched = true;
  page.addEventListener("scroll", () => stood.push([performance.now(), page.scrollTop]));
  Object.defineProperty(page, "scrollTop", { get() { return real.get.call(this); }, set(to) { written.push([performance.now(), to - this.scrollTop]); real.set.call(this, to); } });
}"""


class Finger:
    def __init__(self, page, low=560):
        """`low`: how far down the phone it sets on."""
        self.page, self.low, self.tell = page, low, page.context.new_cdp_session(page).send

    def _touch(self, kind, *down):
        self.tell("Input.dispatchTouchEvent", {"type": kind, "touchPoints": [{"x": 195, "y": y} for y in down]})

    def drags(self, by, seconds, held=0.0):
        """The text goes up by so many px in this time. `held`: so long it lies still before it lets go, and nothing glides."""
        steps, began = max(2, round(STEPS * seconds)), time.monotonic()
        self._touch("touchStart", self.low)
        for step in range(1, steps + 1):
            time.sleep(max(0, began + step * seconds / steps - time.monotonic()))
            self._touch("touchMove", self.low - by * step / steps)
        time.sleep(held)
        self._touch("touchEnd")

    def flicks(self, by=480):
        """A tenth of a second, and it lets go: the text glides on over several screens."""
        self.drags(by, 0.1)


def watch(page):
    page.evaluate(WATCHED)


def stood(page):
    """[seconds since the first movement, where] for each movement since `watch`."""
    rows = page.evaluate("window.stood")
    return [((at - rows[0][0]) / 1000, where) for at, where in rows]


def goes_by(page, by, every, times):
    """The text goes on by so many px at a time, and stands still for so many milliseconds in between."""
    for _ in range(times):
        page.evaluate("by => document.querySelector('.page').scrollBy(0, by)", by)
        page.wait_for_timeout(every)
