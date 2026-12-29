"""The pretend phone on the page where a club is started, and a server that starts one."""

import pytest
from aiohttp import web

from tests.page_browser import browser, live, opener, press, until, wait_for, words  # noqa: F401
from tests.page_server import PAGE
from tests.page_together_browser import TogetherServer

STARTED = "n3wCl-ub_" + "x7Qm" * 8  # as long as a real one
FRIDAY = {"weekday": 4, "half_hours": 41}  # half past eight in the evening
VISIT = {"t": "visit", "languages": ["en", "kn"], "you": None, "open": False, "over": False, "clubs": True, "club": None, "india": FRIDAY}

class StartingServer(TogetherServer):
    """`visit`: what the page is told first."""

    def __init__(self, folder, night=None):
        self.visit = dict(VISIT)
        super().__init__(folder, night)

    def _more_addresses(self, app):
        app.router.add_get("/club", self._where_clubs_are_started)
        app.router.add_get("/page/js/guard.js", self._guard)

    async def _where_clubs_are_started(self, _):
        return self.a_page("club.html")

    async def _guard(self, _):
        """A button that has just come takes a press at once: these tests press many, one after the other. The walks have the real one."""
        text = (PAGE / "js" / "guard.js").read_text(encoding="utf-8")
        assert "MOMENT = 800" in text
        return web.Response(text=text.replace("MOMENT = 800", "MOMENT = 0"), content_type="text/javascript")

    async def _push(self):
        await self._send({**self.visit, "languages": sorted(self.languages)})

    def _on_start_club(self, message):
        self.becomes = [{"t": "who", "secret": "s3cret"}] * ("secret" not in self.said("hello")[-1]) + [{"t": "started", "link": STARTED}]


# The phone's own sheet for sending, by what it does then; and what is copied
SHEET = """(does) => {
  window.shared = [];
  const answers = {
    sends: () => Promise.resolve(),
    closed: () => Promise.reject(new DOMException("closed", "AbortError")),
    refuses: () => Promise.reject(new DOMException("too late", "NotAllowedError")),
    "never says": () => new Promise(() => {}),
  };
  Object.defineProperty(navigator, "share", { configurable: true, value: does in answers ? (what) => (shared.push(what), answers[does]()) : undefined });
}"""


@pytest.fixture
def club(tmp_path):
    server = StartingServer(tmp_path)
    yield server
    server.stop()


@pytest.fixture
def starts(browser, club):  # noqa: F811
    """starts(...) opens the page and presses "Start a club of your own". `sheet`: what the phone's own way of sending does."""
    opened = []
    open_page = opener(browser, club, opened, path="/club")

    def begin(sheet="none", **how):
        page = open_page(**how)
        page.evaluate(SHEET, sheet)
        live(page)
        press(page, "start_a_club")
        page.wait_for_selector(".ways")
        live(page)
        return page

    yield begin
    problems = [problem for context in opened for page in context.pages for problem in page.problems]
    for context in opened:
        context.close()
    assert problems == []
