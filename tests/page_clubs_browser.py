"""The pretend phone at the shelf of clubs."""

import pytest

from tests.page_clubs_server import ClubsServer
from tests.page_evening_browser import Phones, browser, tap  # noqa: F401
from tests.phone import words_in


@pytest.fixture
def clubs(tmp_path):
    server = ClubsServer(tmp_path)
    yield server
    server.stop()


class OnTheShelf(Phones):
    def open(self, code="en", **how):
        return super().open(code, **{"starts": True, "wait": ".its-club, .puppet, .saying-first", **how})


@pytest.fixture
def opens(browser, clubs):  # noqa: F811
    made = OnTheShelf(browser, clubs)
    yield made.open
    problems = made.problems()
    made.close()
    assert problems == []


def word(code, key, block="clubs", **values):
    found = words_in(code)[block]
    for part in key.split("."):
        found = found[part]
    return found.format(**values) if values else found


def names(page):
    """Of the clubs that stand there, from the top."""
    return page.locator(".its-club .club-name").all_inner_texts()


def shown(page):
    """[(its id, what stands under its name)] of what was found."""
    return [tuple(one) for one in page.evaluate("[...document.querySelectorAll('.three-of-them .its-club')].map((one) => [one.dataset.value, one.querySelector('.reason, .its-words')?.innerText ?? null])")]


def opens_the_sheet(page, club):
    """She moves the shelf until she sees the club, and presses it. Gives how far she had moved it."""
    board = page.locator(f'[data-press="one_club"][data-value="{club}"]')
    board.scroll_into_view_if_needed()
    page.wait_for_timeout(850)
    place = page.evaluate("document.querySelector('.rolls').scrollTop")
    board.click()
    page.wait_for_selector(".one-club")
    return place


def says(page, text):
    """She types it, and sends it."""
    page.locator(".mood textarea").fill(text)
    tap(page, "ask_shelf")
