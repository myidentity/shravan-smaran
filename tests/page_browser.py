"""The pretend phone: Chromium in a window of a phone's size, with a made-up microphone, and what the tests do with it."""

import contextlib
import os
import re

import pytest
from playwright.sync_api import Error, TimeoutError, sync_playwright

from tests.page_server import LINK, StandInServer

PHONE, LOW, SMALL = (390, 844), (390, 664), (320, 640)
FONTS = re.compile(r"https://fonts\.(googleapis|gstatic)\.com/")
_fonts = {}

# Watches the microphone. `window.phone` answers for the person: "yes", "no", or "wait" until `phone.decide()`; "none": it has no microphone, "busy": it does not open.
WATCH = """
(() => {
  const phone = (window.phone = { answer: "yes", asked: [], tracks: [], decide: null });
  let tap = false;
  addEventListener("click", () => (tap = true), true);
  addEventListener("click", () => (tap = false));
  const real = navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices);
  navigator.mediaDevices.getUserMedia = async (wanted) => {
    phone.asked.push({ tap, wanted });
    if (phone.answer === "wait") await new Promise((resolve) => (phone.decide = resolve));
    if (phone.answer === "no") throw new DOMException("no", "NotAllowedError");
    if (phone.answer === "none") throw new DOMException("none", "NotFoundError");
    if (phone.answer === "busy") throw new DOMException("another app has it", "NotReadableError");
    const stream = await real(wanted);
    phone.tracks.push(...stream.getTracks());
    return stream;
  };
  const sounds = (window.sounds = []);
  const Real = window.Audio;
  window.Audio = function () { const audio = new Real(); sounds.push(audio); return audio; };
  window.book = () => sounds[0];
})();
"""


@pytest.fixture(scope="module")
def browser():
    with sync_playwright() as play:
        flags = ["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream"]
        chromium = play.chromium.launch(args=flags)
        yield chromium
        chromium.close()


@pytest.fixture
def club(tmp_path):
    server = StandInServer(tmp_path)
    yield server
    server.stop()


def opener(browser, club, opened, path=f"/c/{LINK}"):  # noqa: F811
    """opener(...)(...) opens the club's page on a new phone, or another one of the same server; `opened` keeps what has to be closed again."""

    def open_page(size=PHONE, look="light", locale="en-IN", secret="", clock=False, wait="button, .awaited"):
        context = browser.new_context(
            viewport={"width": size[0], "height": size[1]}, color_scheme=look, locale=locale, has_touch=True,
            is_mobile=True, permissions=["microphone"], reduced_motion="reduce",
            device_scale_factor=2 if os.environ.get("PICTURES") else 1,
        )  # fmt: skip
        opened.append(context)
        context.route(FONTS, _font)
        page = context.new_page()
        page.problems = []
        page.on("pageerror", lambda problem: page.problems.append(str(problem)))
        page.add_init_script(WATCH)
        if clock:
            page.clock.install()
        page.set_default_timeout(5000)
        page.goto(f"{club.address}{path}{'#' + secret if secret else ''}")
        page.wait_for_selector(wait, state="attached")
        return page

    return open_page


@pytest.fixture
def phone(browser, club):
    """phone(...) opens the club's page on a new phone."""
    opened = []
    yield opener(browser, club, opened)
    problems = [problem for context in opened for page in context.pages for problem in page.problems]
    for context in opened:
        context.close()
    assert problems == []


def _font(route):
    """Each font is fetched once for all tests, and asked for again when it does not come in time: in the phone's own letters, which are wider, a full screen on a small phone does not
    fit. Without a network the page is drawn in those."""
    address = route.request.url
    try:
        for last in (False, False, True):
            if address in _fonts:
                break
            try:
                answer = route.fetch(timeout=4000)
                _fonts[address] = {"status": answer.status, "headers": answer.headers, "body": answer.body()}
            except TimeoutError:
                if last:
                    raise
        route.fulfill(**_fonts[address])
    except Error:
        with contextlib.suppress(Error):  # the page may be gone already
            route.abort()


def settle(page):
    """The fonts are there and the screen has been drawn with them."""
    try:
        page.wait_for_function("document.fonts.size > 0", timeout=3000)
    except TimeoutError:
        return  # without a network the page has only the phone's own letters
    faces = ['700 20px "Anek Latin"', '700 20px "Anek Kannada"', '400 26px "Tiro Kannada"', '400 26px "Tiro Devanagari Marathi"']
    page.evaluate("(faces) => Promise.allSettled(faces.map((face) => document.fonts.load(face, 'aಕ')))", faces)
    page.wait_for_timeout(150)


def live(page):
    """Past the moment in which a button that has just appeared takes no press."""
    page.wait_for_timeout(850)


def press(page, name):
    page.locator(f'button[data-press="{name}"]').first.click()


def box(page, name):
    return page.locator(f'button[data-press="{name}"]').first.bounding_box()


def words(page):
    """Everything a person can see or be told on this screen, title and labels included."""
    return page.evaluate(
        """() => {
          const said = [document.title, document.getElementById("app").innerText];
          for (const node of document.querySelectorAll("#app [aria-label], #app [placeholder], #app [alt]"))
            said.push(node.getAttribute("aria-label"), node.getAttribute("placeholder"), node.getAttribute("alt"));
          return said.filter(Boolean).join("\\n");
        }"""
    )


def until(page, true):
    """Waits for a condition in the page."""
    page.wait_for_function(true)


def wait_for(page, true, seconds=5):
    """Waits for a condition on the server's side."""
    for _ in range(int(seconds * 50)):
        if true():
            return
        page.wait_for_timeout(20)
    raise AssertionError("it did not happen")
