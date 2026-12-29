"""Every screen of the open evening, in every language, at two heights, light and dark: wherever one of the three is to be seen it stands there, and is read out, that the app plays
them; nothing is cut off, one language, and no word of how it works."""

import re

import pytest

from tests.club_phone import NEVER
from tests.evening_phone import NOT_HERE, PLAYED
from tests.page_alone_texts import TEXTS
from tests.page_browser import LOW, PHONE
from tests.page_evening_browser import browser, evening, opens, tap, word  # noqa: F401
from tests.page_evening_screens import LONGEST, SCREENS, bring
from tests.page_hindi import LANGUAGES, foreign
from tests.page_ink import cut_signs
from tests.page_server import PAGE
from tests.page_together_fits import everything
from tests.test_page_together_talk_walk_through import WRONG
from tests.test_words_together import NEVER as NEVER_IN_A_CLUB

pytestmark = pytest.mark.browser
WITHOUT_THE_THREE = {"over_for_today", "over_for_today_and_in_a_club", "not_yet_known", "the_end", "the_end_at_a_top", "the_end_where_clubs_can_be_started", "over_where_clubs_can_be_started"}

# Each drawing of one of the three, with what is read out for it: its own label, or where it is hidden from that, nothing.
READ_OUT = """(played) => [...document.querySelectorAll(played)].map((one) => {
  const named = one.closest("[aria-label]"), hidden = one.closest("[aria-hidden=true]");
  return hidden && (!named || hidden.contains(named)) ? "hidden" : (named?.getAttribute("aria-label") ?? "nothing");
})"""


def _says_that_they_are_played(page, code, name):
    drawn = page.evaluate(READ_OUT, PLAYED)
    assert bool(drawn) == (name not in WITHOUT_THE_THREE), f"{len(drawn)} drawings of the three"
    if not drawn:
        return
    sentences = [page.get_by_text(word(code, "played"), exact=True), page.get_by_text(word(code, "not_real")[0])]
    assert any(one.count() and one.first.is_visible() for one in sentences), "no sentence says that they are played"
    names = [name for name in word(code, "names")]
    allowed = {word(code, f"label.{key}", name=name) for key in ("puppet", "speaking", "to") for name in names}
    assert set(drawn) <= allowed | {"hidden"}, "it is read out for each of them too"
    if "hidden" in drawn:
        assert sentences[0].is_visible() and not sentences[0].evaluate("node => Boolean(node.closest('[aria-hidden=true]'))")
    assert not page.locator(".of-wood .hears, .of-wood ~ b .lit, .of-wood ~ b .off").count(), "they have no microphone, so no sign of one"


def _holds(evening, opens, name, code, size, look):  # noqa: F811
    page = bring(name, evening, opens, code, size=size, look=look)
    _says_that_they_are_played(page, code, name)
    assert page.evaluate(WRONG.replace(".by,", ".by span,")) == []  # beside the word stands a small window, whose drawing is wider than what is seen of it
    said = "\n".join(everything(page)).replace("Shravan Smaran", "").replace("Allow", "").replace(LONGEST[code], "")
    for sentence in TEXTS[code]:  # the book may use any word, and numbers
        said = said.replace(sentence, "")
    assert foreign(said, code) == [], said
    assert code != "hi" or cut_signs(page) == []
    for_people = set(re.findall(r"[\w\u0900-\u0963\u0970-\u097f\u0c80-\u0cff]+", said.casefold()))
    assert not for_people & {*NEVER[code], *NOT_HERE[code], *NEVER_IN_A_CLUB[code].split()}
    if name not in ("the_count", "not_yet_known"):
        assert not re.search(r"\d", re.sub(r"(?<!\d)1(?!\d)", "", said) if code == "kn" else said), "no number stands on it"


_third = len(SCREENS) // 3
parts = [list(SCREENS)[:_third], list(SCREENS)[_third : 2 * _third], list(SCREENS)[2 * _third :]]
one, two, three = (pytest.mark.parametrize("name", names) for names in parts)
in_all = pytest.mark.parametrize("code", LANGUAGES)


@in_all
@one
def test_by_day_on_a_tall_phone(evening, opens, name, code):  # noqa: F811
    _holds(evening, opens, name, code, PHONE, "light")


@in_all
@two
def test_by_day_on_a_tall_phone_too(evening, opens, name, code):  # noqa: F811
    _holds(evening, opens, name, code, PHONE, "light")


@in_all
@three
def test_by_day_on_a_tall_phone_and_the_last_ones(evening, opens, name, code):  # noqa: F811
    _holds(evening, opens, name, code, PHONE, "light")


@in_all
@one
def test_at_night_on_a_low_phone(evening, opens, name, code):  # noqa: F811
    _holds(evening, opens, name, code, LOW, "dark")


@in_all
@two
def test_at_night_on_a_low_phone_too(evening, opens, name, code):  # noqa: F811
    _holds(evening, opens, name, code, LOW, "dark")


@in_all
@three
def test_at_night_on_a_low_phone_and_the_last_ones(evening, opens, name, code):  # noqa: F811
    _holds(evening, opens, name, code, LOW, "dark")


def test_every_screen_that_the_view_knows_is_gone_through():
    """A function of a screen that no test brings a page to would be one that nobody has counted. Those of the shelf of clubs: `test_page_clubs_fits.py`."""
    view = (PAGE / "js" / "open_evening" / "view.js").read_text(encoding="utf-8")
    assert set(re.findall(r"return ([^;]+);", view.split("function pick")[1].split("\n}")[0])) == {
        "awaited", "aClubOfHerOwn", "theClubs", "visit?.over && !visit.open ? overForToday : nobody", "ended", "noMicrophone", "state.discussion ? talk : count",
        'place === "reading" ? listening : stopped',
    }  # fmt: skip


def test_start_a_club_of_your_own_stands_only_where_the_page_is_told_that_clubs_can_be_started(evening, opens):  # noqa: F811
    for name, stands in (("nobody_to_read_with", 0), ("where_clubs_can_be_started", 1), ("the_end", 0), ("the_end_where_clubs_can_be_started", 1), ("over_for_today", 0), ("over_where_clubs_can_be_started", 1)):
        page = bring(name, evening, opens, "en")
        assert page.get_by_role("button", name=word("en", "start_own")).count() == stands, name
        evening.you, evening.discussion = None, None


def test_from_the_nights_end_and_when_it_is_over_for_today_one_press_leads_to_starting_a_club(evening, opens):  # noqa: F811
    """From the end by way of the first screen: the evening is behind her, and the server hears that she has left it."""
    for name, left in (("the_end_where_clubs_can_be_started", 1), ("over_where_clubs_can_be_started", 0)):
        page = bring(name, evening, opens, "en")
        tap(page, "start_a_club")
        page.wait_for_selector(".ways")
        assert len(evening.said("leave")) == left
        tap(page, "step_back")
        page.wait_for_selector("[data-press=start_a_club]")
        evening.you, evening.discussion, evening.heard = None, None, []


def test_whoever_is_in_a_club_already_is_not_offered_another_one(evening, opens):  # noqa: F811
    evening.visit["club"] = {"name": "Our street"}
    assert bring("where_clubs_can_be_started", evening, opens, "en").locator("[data-press=start_a_club]").count() == 0
