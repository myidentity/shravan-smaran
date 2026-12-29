"""The pretend phone in a club's talk: how a page is brought into it, and what stands there."""

import os

import pytest

from tests.page_alone_browser import everything, tap
from tests.page_browser import FONTS, PHONE, WATCH, _font, browser, settle, until, wait_for  # noqa: F401
from tests.page_server import LINK
from tests.page_talk_server import NUMBER, TalkServer, a_club


@pytest.fixture
def club(tmp_path):
    server = TalkServer(tmp_path)
    yield server
    server.stop()


class Phones:
    def __init__(self, browser, server):  # noqa: F811
        self.browser, self.server, self.opened = browser, server, []

    def open(self, code="en", size=PHONE, look="light", clock=False):
        context = self.browser.new_context(
            viewport={"width": size[0], "height": size[1]}, color_scheme=look, locale=f"{code}-IN", has_touch=True, is_mobile=True,
            permissions=["microphone"], reduced_motion="reduce", device_scale_factor=2 if os.environ.get("PICTURES") else 1,
        )  # fmt: skip
        self.opened.append(context)
        context.route(FONTS, _font)
        page = context.new_page()
        page.problems = []
        page.on("pageerror", lambda problem: page.problems.append(str(problem)))
        page.add_init_script(WATCH)
        if clock:
            page.clock.install()
        page.set_default_timeout(5000)
        page.goto(f"{self.server.address}/c/{LINK}")
        page.wait_for_selector("button")
        return page

    def problems(self):
        return [problem for context in self.opened for page in context.pages for problem in page.problems]

    def close(self):
        for context in self.opened:
            context.close()


@pytest.fixture
def opens(browser, club):  # noqa: F811
    made = Phones(browser, club)
    yield made.open
    problems = made.problems()
    made.close()
    assert problems == []


def into_the_talk(club, opens, code="en", many=2, away=0, svaram=True, name="Asha", **phone):
    """A reader who has stopped the book, is asked, and joins."""
    club.speaks(code)
    club.be(code, "paused", name).people = a_club(many, away)
    club.opens(invited_ms=30_000)
    page = opens(code, **phone)
    tap(page, "join")
    page.wait_for_selector(".talk")
    until(page, "window.call?.room")
    page.evaluate("ids => ids.forEach((id) => call.join(`p-${id}`))", [one["id"] for one in club.people if one["place"] == "room"])
    if svaram:
        page.evaluate("call.join('svaram')")
    return page


def svaram(page, t, **what):
    """A message of Svaram's to this page, of the open talk."""
    page.evaluate("message => call.svaram(message)", {"t": t, "discussion": NUMBER, **what})


def told(page):
    """What the page told Svaram."""
    return page.evaluate("call.told.map(({ t }) => t)")


def tracks(page):
    return page.evaluate("call.published.map(({ name }) => name)")


def is_open(page):
    return page.evaluate("phone.tracks.some((track) => track.readyState === 'live')")


def passes(page, seconds):
    """So long, in steps between which the line to the server can answer that it is alive."""
    for step in [4] * (seconds // 4) + [seconds % 4]:
        page.clock.run_for(step * 1000)
        page.wait_for_timeout(30)


def text(page, where):
    return page.locator(where).first.inner_text()


__all__ = ["everything", "settle", "wait_for"]
