"""The field in which somebody types to Svaram has room on every phone, in both languages, with the phone's keyboard open and without it: in a club's talk and at the open evening."""

import pytest

from tests.page_browser import LOW, PHONE
from tests.page_evening_browser import Phones as EveningPhones
from tests.page_evening_screens import bring as bring_to_the_evening
from tests.page_evening_server import EveningServer
from tests.page_talk_browser import browser, club, opens  # noqa: F401
from tests.page_talk_screens import bring
from tests.test_page_together_talk_walk_through import WRONG

pytestmark = pytest.mark.browser
SIZES = {PHONE: 336, LOW: 270, (360, 640): 262, (320, 568): 253}  # how high each phone's keyboard is
KEYBOARD = "(high) => { const left = innerHeight - high; Object.defineProperty(visualViewport, 'height', { get: () => left, configurable: true }); visualViewport.dispatchEvent(new Event('resize')); }"
STANDS = """() => {
  const seen = visualViewport.height, wrong = [], box = (what) => document.querySelector(what).getBoundingClientRect();
  const field = box("textarea"), send = box("[data-press=send_svaram]"), wall = box(".wall"), edge = box(".crown .edge");
  if (send.bottom > seen + 0.5) wrong.push(`the press is ${send.bottom - seen} below what is seen`);
  if (field.bottom > wall.top + 0.5) wrong.push("the field is behind the wall");
  if (field.top < edge.top) wrong.push("the field is in the tree");
  if (field.height < 40) wrong.push(`the field is only ${field.height} high`);
  for (const one of document.querySelectorAll(".no-mic")) if (one.getBoundingClientRect().bottom > wall.top + 0.5 && getComputedStyle(one.closest(".hung")).overflowY !== "auto") wrong.push("a sentence is behind the wall");
  return wrong;
}"""

all_sizes = pytest.mark.parametrize("size", SIZES, ids=lambda size: "x".join(map(str, size)))
both = pytest.mark.parametrize("code", ["en", "kn"])


@pytest.fixture
def evening_opens(browser, tmp_path):  # noqa: F811
    server = EveningServer(tmp_path)
    phones = EveningPhones(browser, server)
    yield server, phones.open
    problems = phones.problems()
    phones.close()
    server.stop()
    assert problems == []


def _has_room(page, size):
    wrong = page.evaluate(WRONG)
    if page.locator(".wall .person").first.is_hidden():  # so little room has a small phone alone; then the names go with the faces
        assert size[1] < LOW[1]
        wrong = [one for one in wrong if not one.startswith("not to be seen")]
    assert wrong == [] and page.evaluate(STANDS) == []
    page.evaluate(KEYBOARD, SIZES[size])
    page.wait_for_timeout(150)
    assert page.evaluate(STANDS) == []
    assert page.locator(".wall .person").first.is_hidden(), "the people have given their room"


@both
@all_sizes
@pytest.mark.parametrize("name", ["no_microphone_to_talk_with", "she_would_rather_type", "no_microphone_among_twelve"])
def test_in_a_clubs_talk(club, opens, name, size, code):  # noqa: F811
    _has_room(bring(name, club, opens, code, size=size), size)


@both
@all_sizes
def test_at_the_open_evening(evening_opens, size, code):
    server, open_it = evening_opens
    _has_room(bring_to_the_evening("she_types", server, open_it, code, size=size), size)


@both
@all_sizes
def test_as_much_as_can_be_typed_is_scrolled_in_the_field(club, opens, size, code):  # noqa: F811
    page = bring("she_types_much", club, opens, code, size=size)
    assert page.evaluate(STANDS) == []
    page.evaluate(KEYBOARD, SIZES[size])
    page.wait_for_timeout(150)
    assert page.evaluate(STANDS) == []
