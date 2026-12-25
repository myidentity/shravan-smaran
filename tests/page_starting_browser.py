"""The pretend phone on the page where a club is started, and a server that starts one."""

import pytest
from aiohttp import web

from tests.page_browser import browser, live, opener, press, until, wait_for, words  # noqa: F401
from tests.page_together_browser import TogetherServer

STARTED = "n3wCl-ub_" + "x7Qm" * 8  # as long as a real one
FRIDAY = {"weekday": 4, "half_hours": 41}  # half past eight in the evening
VISIT = {"t": "visit", "languages": ["en", "kn"], "you": None, "open": False, "over": False, "clubs": True, "club": None, "india": FRIDAY}

HOST = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<script type="module">
import { Line } from "/page/js/alone/line.js";
import { clear } from "/page/js/alone/fits.js";
import { put } from "/page/js/html.js";
import { room } from "/page/js/keyboard.js";
import { keepFor } from "/page/js/keep.js";
import { phoneLanguage } from "/page/js/languages.js";
import { Starting } from "/page/js/starting/model.js";
import { fillFields, hearFields, PRESSES } from "/page/js/starting/presses.js";
import { screen } from "/page/js/starting/screens.js";
import { loadWords, speaker } from "/page/js/words.js";
const app = document.getElementById("app"), code = phoneLanguage(["en", "kn"]);
document.documentElement.lang = code;
await loadWords(code);
const words = speaker(code);
const say = (key, values) => words(`${key.split(".").reduce((part, name) => part?.[name], words("together")) !== undefined ? "together" : "alone"}.${key}`, values);
say.starting = (key, values) => words(`starting.${key}`, values);
let typing = false;
const line = new Line({ address: `ws://${location.host}/ws`, hello: () => ({ evening: true, page: "a-page", ...(keepFor("/").get("secret") && { secret: keepFor("/").get("secret") }) }), hear });
const starting = new Starting({ line, draw, language: () => code });
function hear(message) {
  if (message.t === "visit") (starting.takes(message), line.greet());
  if (message.t === "who") keepFor("/").set("secret", message.secret);
  if (message.t === "started") starting.link = message.link;
  draw();
}
function draw() {
  starting.say = say;
  if (starting.step) put(app, screen(starting, say, "Shravan Smaran", { line, typing }));
  else app.innerHTML = '<main class="phone first"><button data-press="start_a_club">+</button></main>';
  clear(app);
  fillFields(app, starting);
}
hearFields(app, starting);
app.addEventListener("click", ({ target }) => {
  const button = target.closest("button[data-press]");
  if (button && button.getAttribute("aria-disabled") !== "true") PRESSES[button.dataset.press]({ starting }, button.dataset.value);
});
window.visualViewport.addEventListener("resize", () => { typing = room(); draw(); });
draw();
line.open();
</script>SHEETS</head><body><div id="app"></div></body></html>"""


class StartingServer(TogetherServer):
    """`visit`: what the page is told first."""

    def __init__(self, folder, night=None):
        self.visit = dict(VISIT)
        super().__init__(folder, night)

    def _more_addresses(self, app):
        app.router.add_get("/club", self._where_clubs_are_started)

    async def _where_clubs_are_started(self, _):
        sheets = "".join(f'<link rel="stylesheet" href="/page/css/{one}.css">' for one in ("bench", "older", "alone", "evening", "talk", "cards", "sheet", "starting"))
        return web.Response(text=HOST.replace("SHEETS", sheets), content_type="text/html")

    async def _push(self):
        await self._send(self.visit)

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
