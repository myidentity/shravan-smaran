"""The pretend phone at `/club`: how a page is brought into the open evening, and what the worker says there."""

import os

import pytest

from tests.page_browser import FONTS, PHONE, WATCH, _font, browser, live, press, settle, until, wait_for  # noqa: F401
from tests.page_evening_server import EveningServer
from tests.page_talk_server import NUMBER
from tests.phone import words_in

KEPT = "club:/"  # where this browser keeps who she is: the same place as at `/`
STARTS = "**/open_evening/starts.js"


@pytest.fixture
def evening(tmp_path):
    server = EveningServer(tmp_path)
    yield server
    server.stop()


class Phones:
    def __init__(self, browser, server):  # noqa: F811
        self.browser, self.server, self.opened = browser, server, []

    def open(self, code="en", size=PHONE, look="light", clock=False, known=None, starts=False, wait="button", script=None):
        """`known`: the secret this browser keeps. `starts`: clubs can be started here."""
        context = self.browser.new_context(
            viewport={"width": size[0], "height": size[1]}, color_scheme=look, locale=f"{code}-IN", has_touch=True, is_mobile=True,
            permissions=["microphone"], reduced_motion="reduce", device_scale_factor=2 if os.environ.get("PICTURES") else 1,
        )  # fmt: skip
        self.opened.append(context)
        context.route(FONTS, _font)
        body = f"export const CLUBS_CAN_BE_STARTED = {'true' if starts else 'false'};"
        context.route(STARTS, lambda route: route.fulfill(content_type="text/javascript", body=body))
        page = context.new_page()
        page.problems = []
        page.on("pageerror", lambda problem: page.problems.append(str(problem)))
        page.add_init_script(WATCH)
        if known:
            page.add_init_script(f"localStorage.setItem('{KEPT}', JSON.stringify({{ secret: '{known}' }}))")
        if script:
            page.add_init_script(script)
        if clock:
            page.clock.install()
        page.set_default_timeout(5000)
        page.goto(f"{self.server.address}/club")
        page.wait_for_selector(wait)
        return page

    def problems(self):
        return [problem for context in self.opened for page in context.pages for problem in page.problems]

    def close(self):
        for context in self.opened:
            context.close()


@pytest.fixture
def opens(browser, evening):  # noqa: F811
    made = Phones(browser, evening)
    yield made.open
    problems = made.problems()
    made.close()
    assert problems == []


def tap(page, name):
    """Past the moment in which a button that has just come takes no press."""
    page.locator(f'button[data-press="{name}"]').first.wait_for()
    live(page)
    press(page, name)


def into_the_talk(evening, opens, code="en", turn=0, svaram_is_there=True, **phone):
    """From the first screen by her own taps, the book cut short: so the page has been touched and may sound."""
    evening.speaks(code)
    evening.count_ms = 100
    page = opens(code, **phone)
    tap(page, "join_now")
    page.wait_for_selector(".sheet")
    evening.in_the_talk(code, turn).tell_state()
    page.wait_for_selector(".evening-talk")
    until(page, "window.call?.room")
    if svaram_is_there:
        page.evaluate("call.join('svaram')")
    return page


def says(page, t, **what):
    """A message of the worker's."""
    page.evaluate("message => call.svaram(message)", {"t": t, "discussion": NUMBER, **what})


def told(page, *kinds):
    """What the page told the worker, as (what, the number in it)."""
    return page.evaluate("kinds => call.told.filter(({ t }) => kinds.includes(t)).map(({ t, number }) => [t, number])", list(kinds or ("turn_began", "turn_over", "ask", "done")))


def word(code, key, **values):
    found = words_in(code)["evening"]
    for part in key.split("."):
        found = found[part]
    return found.format(**values) if values else found
