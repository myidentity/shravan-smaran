"""The pretend phone at the entry's bare address: somebody who reads alone."""

import json
import os

import pytest

from tests.milestones import says_no_night
from tests.page_alone_server import PAGE, SECRET, AloneServer
from tests.page_browser import FONTS, PHONE, WATCH, _font, browser, press, settle, until  # noqa: F401

STILL = 1150  # milliseconds after which a text that has not moved counts as read
KEPT = "club:/"  # where this browser keeps who she is

LINES_SEEN = """() => {
  const page = document.querySelector(".page"), edge = document.querySelector(".crown").getBoundingClientRect().bottom;
  const low = page.getBoundingClientRect().bottom - 26;
  return [...page.querySelectorAll("[data-line]")].filter((p) => {
    const { top, bottom } = p.getBoundingClientRect();
    return top >= edge - 0.5 && bottom <= low + 0.5;
  }).map((p) => Number(p.dataset.line));
}"""


@pytest.fixture
def alone(tmp_path):
    server = AloneServer(tmp_path)
    yield server
    server.stop()


class Phones:
    """Phones that open the bare address. `known`: this browser has been here."""

    def __init__(self, browser, server):  # noqa: F811
        self.browser, self.server, self.opened = browser, server, []

    def open(self, size=PHONE, look="light", locale="en-IN", known=None, clock=False, wait="button", script=None, late_fonts=None):
        context = self.browser.new_context(
            viewport={"width": size[0], "height": size[1]}, color_scheme=look, locale=locale, has_touch=True, is_mobile=True,
            permissions=["microphone"], reduced_motion="reduce", device_scale_factor=2 if os.environ.get("PICTURES") else 1,
        )  # fmt: skip
        self.opened.append(context)
        context.route(FONTS, late_fonts or _font)
        page = context.new_page()
        page.problems = []
        page.on("pageerror", lambda problem: page.problems.append(str(problem)))
        page.add_init_script(WATCH)
        if known if known is not None else self.server.you:
            page.add_init_script(f"localStorage.setItem({KEPT!r}, JSON.stringify({{secret: {SECRET!r}}}))")
        if script:
            page.add_init_script(script)
        if clock:
            page.clock.install()
        page.set_default_timeout(5000)
        page.goto(f"{self.server.address}/")
        page.wait_for_selector(wait, state="attached")
        return page

    def problems(self):
        return [problem for context in self.opened for page in context.pages for problem in page.problems]

    def close(self):
        for context in self.opened:
            context.close()


@pytest.fixture
def opens(browser, alone):  # noqa: F811
    made = Phones(browser, alone)
    yield made.open
    problems = made.problems()
    made.close()
    assert problems == []


def tap(page, name, value=None):
    """Press a button as a person does: after it has stood there for a moment."""
    more = f'[data-value="{value}"]' if value else ""
    button = page.locator(f'button[data-press="{name}"]{more}').first
    button.wait_for()
    page.wait_for_timeout(850)
    button.click()


HELD = "button[data-hold]"


def hold(page, opens=True):
    """A finger comes to rest on the press that is held while she speaks, and stays there; `opens`: and the phone gives its microphone."""
    page.locator(HELD).wait_for()
    box = page.locator(HELD).bounding_box()
    page.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
    page.mouse.down()
    if opens:
        page.wait_for_selector(".large-mic.open-now")


def let_go(page):
    """After she has spoken: a hold shorter than a blink asks nothing."""
    page.wait_for_timeout(400)
    page.mouse.up()


def asks_aloud(page, opens=True):
    """ "Ask the book", and on the screen to which it leads the press that is held."""
    tap(page, "ask")
    hold(page, opens)


def has(page, name):
    return page.locator(f'button[data-press="{name}"]').count() > 0


def seen(page):
    """The lines that stand wholly on the screen, measured from outside of the page's own code."""
    return page.evaluate(LINES_SEEN)


def scroll_to(page, line, down=0):
    """She scrolls until this line stands at the top."""
    page.evaluate(
        """([line, down]) => {
          const page = document.querySelector(".page"), edge = document.querySelector(".crown").getBoundingClientRect().bottom;
          page.scrollTop += page.querySelector(`[data-line="${line}"]`).getBoundingClientRect().top - edge - 4 + down;
        }""",
        [line, down],
    )


def heard_of(server, *kinds):
    return [message["t"] for message in server.heard if message["t"] in kinds]


def but_for_the_third_place(said, code):
    """What `everything` gives, without what somebody who reads alone is told of others: the name of the third place at the foot, and a newcomer's one line over it."""
    words = json.loads((PAGE / "words" / f"{code}.json").read_text(encoding="utf-8"))
    foot = words["cards"]
    for one in (foot["label"]["tabs"], foot["tab_club"], " ".join(words["back"]["with_others"])):
        said = "\n".join(line for line in said.split("\n") if line.strip() != one)
    return said


def everything(page):
    """All that a person can see or be told: title, words, labels, and what stands in a field that is still empty."""
    found = page.evaluate(
        """() => {
          const said = [document.title, document.getElementById("app").innerText];
          for (const node of document.querySelectorAll("#app [aria-label], #app [placeholder]"))
            said.push(node.getAttribute("aria-label"), node.getAttribute("placeholder"));
          for (const node of document.querySelectorAll("#app svg text")) said.push(node.textContent);
          return said.filter(Boolean).join("\\n");
        }"""
    )
    says_no_night(found.split("\n"))
    return found