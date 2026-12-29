"""No sign over a Hindi letter is cut off on the pages of a club: in the club's name, on the rows of starting one, and in the fields where one writes. The ruler for what stands on the page is `page_ink.py`;
what stands in a field is measured here."""

import pytest

from tests.page_browser import LOW, browser, opener  # noqa: F401
from tests.page_clubs_browser import clubs, opens  # noqa: F401
from tests.page_clubs_screens import bring as at_the_shelf
from tests.page_ink import CUT
from tests.page_letters_screens import SCREENS as LETTERS
from tests.page_letters_server import LettersServer
from tests.page_open_club_screens import bring as of_an_open_one
from tests.page_open_club_screens import path_of, server_for
from tests.page_starting_browser import StartingServer
from tests.page_starting_screens import bring as starting
from tests.page_together_screens import bring as of_a_club

pytestmark = pytest.mark.browser
HIGH = "कीर्ति की मीठी चिट्ठी"  # nearly every letter has a sign over it
FIELD = """([which, words]) => {
  const field = document.querySelector(which), style = getComputedStyle(field), pen = document.createElement("canvas").getContext("2d");
  pen.font = `${style.fontStyle} ${style.fontWeight} ${style.fontSize} ${style.fontFamily}`;
  const { fontBoundingBoxAscent: ascent, fontBoundingBoxDescent: descent, actualBoundingBoxAscent: over } = pen.measureText(words);
  return parseFloat(style.paddingTop) + (parseFloat(style.lineHeight) - ascent - descent) / 2 + ascent - over - field.scrollTop;
}"""  # how much room is left over the first row, as she sees the field when she has typed two of them


def room(page, field):
    page.locator(field).fill(" ".join([HIGH] * 3))
    page.wait_for_timeout(100)
    return page.evaluate(FIELD, [field, HIGH])


@pytest.fixture
def phones(browser, tmp_path):  # noqa: F811
    """phones(server's class, path) gives the server, and what opens a phone on it."""
    opened, servers = [], []

    def on(kind, **path):
        servers.append(kind(tmp_path))
        return servers[-1], opener(browser, servers[-1], opened, **path)

    yield on
    for context in opened:
        context.close()
    for server in servers:
        server.stop()


@pytest.mark.parametrize("name", ["start_three", "start_seven"])
def test_on_the_rows_of_starting_a_club(phones, name):
    club, phone = phones(StartingServer, path="/club")
    assert starting(name, club, "hi", phone, size=LOW).evaluate(CUT) == []


@pytest.mark.parametrize("name", ["closed", "closed_long_names"])
def test_in_the_clubs_name_over_its_page(phones, name):
    club, phone = phones(LettersServer)
    page = of_a_club(name, club, "hi", phone, LETTERS, size=LOW)
    assert [cut for cut in page.evaluate(CUT) if cut.startswith("place")] == []


def test_in_the_clubs_name_that_leads_to_its_door(phones):
    name = "page_of_who_write"
    club, phone = phones(server_for(name), path=path_of(name))
    page = of_an_open_one(name, club, "hi", phone, size=LOW)
    assert page.locator(".its-door").count() == 1 and [cut for cut in page.evaluate(CUT) if cut.startswith("place")] == []


def test_in_the_field_that_says_what_a_club_is_for(phones):
    name = "start_the_choice_on"
    club, phone = phones(server_for(name), path=path_of(name))
    assert room(of_an_open_one(name, club, "hi", phone, size=LOW), "#what-for") >= 0


def test_in_the_field_of_the_shelf(clubs, opens):  # noqa: F811
    assert room(at_the_shelf("the_clubs", clubs, opens, "hi", size=LOW), ".mood textarea") >= 0
