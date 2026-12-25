"""What the tests of the cards do with the pretend phone, alone and in a club."""

from tests.page_browser import wait_for

# An iPhone: a sound begins only in a tap. After that the same element may play another file by itself; a new element may not.
AN_IPHONE = """
(() => {
  let tap = false;
  const may = new WeakSet(), real = HTMLMediaElement.prototype.play;
  addEventListener("click", () => (tap = true), true);
  addEventListener("click", () => (tap = false));
  window.refused = 0;
  HTMLMediaElement.prototype.play = function () {
    if (tap) may.add(this);
    if (!may.has(this)) { window.refused++; return Promise.reject(new DOMException("no", "NotAllowedError")); }
    return real.call(this);
  };
})();
"""

# Every sound of a card that is heard: [when it began, when it ended, its address], by the page's clock.
LISTENS = """
(() => {
  window.spoken = [];
  window.spokenBy = new Set();
  const Real = window.Audio;
  window.Audio = function () {
    const audio = new Real(), ofACard = () => /card-sound|\\/said\\//.test(audio.src), path = () => new URL(audio.src).pathname;
    audio.addEventListener("playing", () => { if (ofACard()) { window.spokenBy.add(audio); window.spoken.push([performance.now(), null, path()]); } });
    for (const over of ["ended", "pause"]) audio.addEventListener(over, () => { const last = window.spoken.at(-1); if (ofACard() && last && last[1] === null) last[1] = performance.now(); });
    return audio;
  };
})();
"""


def question(page):
    """What the card on the screen asks, or None when none stands there with its question."""
    return page.evaluate("document.querySelector('.keep:not(.turned) h1')?.textContent ?? null")


def head(page):
    """The headline of the screen itself, not that of a card."""
    return page.evaluate("(document.querySelector('.crown h1') ?? document.querySelector('.asks h1') ?? document.querySelector('.wall h1'))?.innerText.replace(/\\s+/g, ' ') ?? null")


def wall(page):
    return page.evaluate("document.querySelector('.wall').innerText.replace(/\\s+/g, ' ').trim()")


def buttons(page):
    """What can be pressed, by its name, from the top to the foot."""
    return page.evaluate("[...document.querySelectorAll('button[data-press]')].filter((one) => one.getAttribute('aria-disabled') !== 'true').map((one) => one.dataset.press)")


def behind(page):
    """How many edges show behind the card."""
    return page.evaluate("Number(document.querySelector('.keep').className.match(/behind-(\\d)/)?.[1] ?? 0)")


def counts(page, server, *presses):
    """The server has counted these presses on cards, and no other."""
    wait_for(page, lambda: len(server.counted) >= len(presses))
    page.wait_for_timeout(100)
    assert server.counted == list(presses)
