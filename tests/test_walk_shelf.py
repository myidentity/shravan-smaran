"""The shelf of books through the real page and the real server, in both languages, every step pressed and the page never loaded again: the first screen, the shelf, one of its examples, the
book that it brings, back, "Shyam's Mother", and into the book. The asking itself is a stand-in, which sits on the line between the two: everything else that the page says goes on to the
server."""

import json
import re
from types import SimpleNamespace

import pytest

from book.shelf import load_shelf
from tests.page_alone_browser import has, tap
from tests.page_browser import browser, wait_for  # noqa: F401
from tests.phone import words_in
from tests.test_server_shelf import with_every_voice  # noqa: F401
from tests.test_walk_alone import Alone

pytestmark = pytest.mark.browser


class Asked:
    """On the line between page and server: it takes what is asked of the shelf, and brings the book that the example must bring, with the book's own sentence."""

    def __init__(self, code):
        self.code, self.texts, self.passed = code, [], []

    def __call__(self, line):
        server = line.connect_to_server()
        line.on_message(lambda text: self.take(line, server, text))

    def take(self, line, server, text):
        message = json.loads(text)
        if message["t"] != "ask_shelf":
            self.passed.append(message["t"])
            return server.send(text)
        self.texts.append((message["code"], message["text"]))
        shelf = load_shelf()
        name = next(one["id"] for one in shelf.examples if one["says"][self.code] == message["text"])
        why = next(book.says[self.code] for book in shelf.books if book.id == name)
        line.send(json.dumps({"t": "ok", "n": message["n"]}))
        line.send(json.dumps({"t": "shelf_found", "q": message["q"], "how": "found", "books": [{"id": name, "why": why}]}))


class WithAKey(Alone):
    """The shelf can be asked."""

    def _written(self, app):
        written = super()._written(app)
        written.shelf = SimpleNamespace(is_open=lambda: True)
        return written


@pytest.fixture(params=["en", "kn"])
def alone(request, tmp_path, with_every_voice, browser):  # noqa: F811
    with WithAKey(tmp_path, with_every_voice("made_night"), browser, request.param) as app:
        app.asked = Asked(request.param)
        app.context.route_web_socket(re.compile(r"/ws$"), app.asked)
        yield app


def test_from_the_first_screen_along_the_shelf_and_into_the_book(alone):
    code, words = alone.code, words_in(alone.code)
    page, shelf = alone.open(), load_shelf()
    loaded = []
    page.on("domcontentloaded", lambda page: loaded.append(page.url))
    page.wait_for_timeout(500)  # its minutes come with the lines
    first_screen = page.locator("#app").inner_text()
    assert has(page, "begin")

    tap(page, "shelf")
    page.wait_for_selector(".books li")
    assert page.locator(".books li").count() == len(shelf.books) and page.locator(".its-book[data-press=open_book] .how-much").all_inner_texts() == [words["shelf"]["nights"].format(n=2)]
    alone.is_hers(page)

    tap(page, "example", "1")
    page.wait_for_selector(".three-found")
    [its] = [one for one in shelf.examples if one["id"] == "shyamchi_aai"]  # the only book that this server has, so the only example
    assert alone.asked.texts == [(code, its["says"][code])] and page.locator("[data-press=example]").count() == 0
    assert page.locator(".three-found .its-book").evaluate_all("all => all.map((one) => one.dataset.value)") == ["shyamchi_aai"]
    alone.is_hers(page)
    tap(page, "whole_shelf")
    page.wait_for_selector(".books li")
    assert page.locator("[data-press=example]").count() == 1
    tap(page, "one_book", "hungry_stones")
    page.wait_for_selector(".one-book")
    brought = next(book for book in shelf.books if book.id == "hungry_stones")
    assert page.locator(".wall h1").inner_text() == brought.name[code] and words["back"]["not_here_yet"] in page.locator(".wall").inner_text()
    alone.is_hers(page)

    page.wait_for_timeout(850)
    page.locator(".wall .main").click()
    page.wait_for_selector(".books li")
    page.wait_for_timeout(850)
    page.locator(".its-book[data-press=open_book]").click()
    page.wait_for_selector("[data-press=begin]")
    assert page.locator("#app").inner_text() == first_screen
    assert alone.her is None and "begin" not in alone.asked.passed, "none of it makes her a person"

    tap(page, "begin", "ear")
    wait_for(page, lambda: alone.her and alone.her["place"] == "reading")
    assert loaded == []
