"""The evening's pages on two phones with the real server between them, one in English and one in Kannada: nothing the stand-in server is kinder about."""

import re

import pytest
from aiohttp import web

from tests.made_night import FIRST, LINES
from tests.walk import CLUB, GUEST, INVITER, KANNADA, LATIN, answered
from tests.walk import browser, walk  # noqa: F401

pytestmark = pytest.mark.browser
SECRET = "zibbledorf"
ON_THE_SCREEN = """() => {
  const seen = [document.title, document.body.innerText];
  for (const node of document.querySelectorAll("body *"))
    for (const name of ["aria-label", "placeholder", "alt", "title"]) seen.push(node.getAttribute(name));
  return [document.documentElement.lang, seen.filter(Boolean).join("\\n")];
}"""


@pytest.fixture
def new_page(monkeypatch):
    """The server gives out the new page at a club's address."""
    real = web.FileResponse

    def instead(path, **more):
        return real(path.with_name("together.html") if path.name == "index.html" else path, **more)

    monkeypatch.setattr(web, "FileResponse", instead)


@pytest.fixture
def two(new_page, walk):  # noqa: F811
    """Rajesh, who made the club, and a guest."""
    phones = walk.phone("en"), walk.phone("kn")
    phones[0].open(walk.own)
    phones[1].open(walk.link)
    return phones


def tap(phone, name):
    button = phone.page.locator(f'button[data-press="{name}"]').first
    button.wait_for()
    phone.page.wait_for_timeout(850)
    button.click()


def is_at(phone, place, seconds=10):
    phone.wait_until(lambda: phone.place() == place, seconds, place)


def one_language(phone):
    language, seen = phone.ask_js(ON_THE_SCREEN)
    assert language == phone.language
    for typed in (INVITER, GUEST, CLUB, "Allow", "English", "ಕನ್ನಡ"):
        seen = seen.replace(typed, "")
    if language == "kn":
        assert not LATIN.search(seen), seen
    else:
        assert not KANNADA.search(seen), seen


def label(phone):
    return phone.page.locator(".progress").get_attribute("aria-label")


def test_an_evening_of_two_with_the_real_server(walk, two):  # noqa: F811
    raj, amma = two
    tap(raj, "come_in")
    is_at(raj, "room")
    raj.sees("You are the first.")
    amma.page.fill("#name", GUEST)
    tap(amma, "come_in")
    is_at(amma, "room")
    raj.sees("Both of you are here.")
    assert raj.page.locator(".bench li").nth(1).get_attribute("aria-label").startswith(f"{GUEST}, microphone off")
    for phone in two:
        one_language(phone)
    tap(amma, "talk")
    raj.wait_until(lambda: "microphone on" in raj.page.locator(".bench li").nth(1).get_attribute("aria-label"), why="he sees her microphone")
    tap(raj, "start")
    amma.sees(f"{INVITER} ಪುಸ್ತಕ ಶುರು ಮಾಡುತ್ತಿದ್ದಾರೆ")
    for phone in two:
        is_at(phone, "reading")
        phone.wait_until(lambda phone=phone: phone.book()["playing"], why="the book is heard, on another's press too")
        assert phone.open_microphones() == 0, "the move has closed every microphone"
    amma.wait_until(lambda: phone_line(amma, INVITER) > FIRST, why="his place moves on her page")
    assert re.fullmatch(rf"How far everybody is: {GUEST}, (where you are|a little ahead|a little behind)", label(raj))
    one_language(amma)
    tap(amma, "pause")
    is_at(amma, "paused")
    assert amma.page.locator(".leaf p").inner_text() == LINES["kn"][amma.state()["you"]["line"]]
    raj.wait_until(lambda: "a little behind" in label(raj), why="he sees that he is ahead of her, and his own book goes on")
    asks_in_private(walk, raj, amma)
    for phone in two:
        if phone.place() == "paused":
            tap(phone, "go_on")
        is_at(phone, "ended", 25)
        one_language(phone)
    tap(raj, "come_in")  # "Talk with the others"
    raj.wait_until(lambda: raj.place() == "room" and raj.state()["discussion"], why="a talk is open")
    tap(amma, "come_in")
    amma.wait_until(lambda: amma.place() == "room" and amma.state()["discussion"], why="and the other is in the same one")
    assert raj.state()["discussion"]["number"] == amma.state()["discussion"]["number"]


def phone_line(phone, name):
    return next((person["line"] for person in phone.state()["people"] if person["name"] == name), 0)


def asks_in_private(walk, raj, amma):  # noqa: F811
    """His question and its answer stand on his screen, with the padlock, and on nobody else's."""
    tap(raj, "ask")
    raj.page.locator(".lock").wait_for()
    raj.wait_until(lambda: raj.ask_js("() => window.madeCall.rooms.size") == 1, why="he is in his own room")
    check, writing = answered(f"A {SECRET} is a brass key.")
    walk.sarvams[1].checks.append(check)
    walk.sarvams[1].writings.append(writing)
    raj.wait_until(lambda: raj.ask_js("text => window.madeCall.say(text)", f"What is a {SECRET}?") == 1, why="somebody hears him")
    raj.sees(f"A {SECRET} is a brass key.", timeout=9000)
    one_language(raj)
    assert SECRET not in amma.ask_js("() => document.body.innerText") and not any(SECRET in text for text in amma.told)
    tap(raj, "go_on")
    is_at(raj, "reading")
    assert raj.open_microphones() == 0
