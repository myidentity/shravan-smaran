"""Every screen of the talk, in every language, at two heights, light and dark: nothing is cut off, one language, no word of how it works."""

import re

import pytest

from tests.page_browser import LOW, PHONE
from tests.page_hindi import LANGUAGES, foreign
from tests.page_ink import cut_signs
from tests.page_talk_browser import browser, club, everything, opens  # noqa: F401
from tests.page_talk_screens import LONGEST, SCREENS, bring
from tests.test_words_together import NEVER

pytestmark = pytest.mark.browser
NAMES = {"Rajesh", "Meera", "Nikhil", "Kavya", "Ramesh", "Sana", "Dev", "Venkatalakshmi", "Subramaniam", "Joseph", "Tara", "Allow", "Asha"}

# What is wrong with what stands there: outside of the phone, cut off, too small to press, or a button under something else.
WRONG = """() => {
  const wrong = [], wide = innerWidth, high = innerHeight;
  const say = (what, node) => wrong.push(`${what}: ${node.getAttribute("class") || node.tagName} "${node.textContent.slice(0, 30)}"`);
  for (const node of document.querySelectorAll("button, h1, .answer, .about, .notice:not(:empty), .leaf p, .by, .bench li b, .faces li, .where, .knows span, .now")) {
    const { left, right, top, bottom, width, height } = node.getBoundingClientRect();
    if (!width || !height) { say("not to be seen", node); continue; }
    const hung = node.closest(".hung");
    const scrolled = hung && getComputedStyle(hung).overflowY === "auto";
    if (left < -0.5 || right > wide + 0.5) say("beside the phone", node);
    if (!scrolled && (top < -0.5 || bottom > high + 0.5)) say("above or below the phone", node);
    if (node.matches("button")) {
      if (height < 44 || width < 44) say("too small", node);
      const on = document.elementFromPoint((left + right) / 2, (top + bottom) / 2);
      if (!node.contains(on)) say("under something else", node);
    } else if (node.scrollWidth > node.clientWidth + 1 && !node.matches("b, .where, .faces li")) say("wider than its place", node);
  }
  const box = (where) => document.querySelector(where)?.getBoundingClientRect();
  const wall = box(".wall"), end = box(".hangs")?.bottom ?? 0;
  if (box(".board")?.top < box(".crown .edge")?.top + 34 && document.querySelector(".hung").scrollTop === 0) wrong.push("the board begins in the tree");
  if (end > wall.top) wrong.push(`the board ends ${end - wall.top} below the wall's edge`);
  for (const face of document.querySelectorAll(".wall .bench .person")) if (face.getBoundingClientRect().height && end > face.getBoundingClientRect().top + 10) say("a face behind the board", face);
  const steps = box(".risers"), tree = box(".crown");
  if (steps && steps.top - 40 < tree.bottom) wrong.push("the highest step reaches into the tree");
  return wrong;
}"""


@pytest.mark.parametrize(
    ("name", "size", "most"),
    [("fact", PHONE, 0), ("fact", LOW, 1), ("answer", PHONE, 0), ("answer", LOW, 1), ("asking", LOW, 0), ("fact_among_twelve", LOW, 2), ("fact_with_the_longest_line", PHONE, 2)],
)  # fmt: skip
@pytest.mark.parametrize("code", LANGUAGES)
def test_what_is_not_long_gives_way_no_more_than_it_must(club, opens, name, code, size, most):  # noqa: F811
    page = bring(name, club, opens, code, size=size)
    assert int(page.locator(".talk").get_attribute("class").split("gives-")[1][0]) <= most
    assert page.locator(".bench .person").first.is_visible()


def _holds(club, opens, name, code, size, look):  # noqa: F811
    page = bring(name, club, opens, code, size=size, look=look)
    assert page.evaluate(WRONG) == []
    said = everything(page).replace("Shravan Smaran", "").replace(club.name, "").replace(LONGEST[code], "")  # the book may use any word
    assert foreign(said, code, *sorted(NAMES, key=len, reverse=True)) == [], said
    assert not set(re.findall(r"[\w\u0900-\u0963\u0970-\u097f\u0c80-\u0cff]+", said.casefold())) & set(NEVER[code].split())
    assert code != "hi" or cut_signs(page) == []
    assert not re.search(r"\b(25[2-9]|2[6-9]\d|8812734551)\b", said), "a number of a line or of the talk"


# Two functions for each language and size, so that they can be run side by side.
_half = len(SCREENS) // 2
some, others = (pytest.mark.parametrize("name", names) for names in (list(SCREENS)[:_half], list(SCREENS)[_half:]))


@pytest.mark.parametrize("code", LANGUAGES)
def test_the_longest_line_of_the_book_is_seen_whole_on_a_low_phone(club, opens, code):  # noqa: F811
    page = bring("fact_with_the_longest_line", club, opens, code, size=LOW)
    assert page.evaluate("document.querySelector('.rests').getBoundingClientRect().bottom <= document.querySelector('.wall').getBoundingClientRect().top")
    assert page.evaluate("parseFloat(getComputedStyle(document.querySelector('.rests p')).fontSize)") >= 17


@pytest.mark.parametrize("code", LANGUAGES)
@pytest.mark.parametrize("name", ["asking", "meera_asks", "thinking", "answer", "fact_among_five"])
def test_on_the_smallest_phone_a_board_hangs_below_the_tree_and_above_the_names(club, opens, name, code):  # noqa: F811
    page = bring(name, club, opens, code, size=(320, 568))
    assert [one for one in page.evaluate(WRONG) if not one.startswith("not to be seen: face")] == []


@some
def test_english_by_day_on_a_tall_phone(club, opens, name):  # noqa: F811
    _holds(club, opens, name, "en", PHONE, "light")


@others
def test_english_by_day_on_a_tall_phone_too(club, opens, name):  # noqa: F811
    _holds(club, opens, name, "en", PHONE, "light")


@some
def test_kannada_by_day_on_a_tall_phone(club, opens, name):  # noqa: F811
    _holds(club, opens, name, "kn", PHONE, "light")


@others
def test_kannada_by_day_on_a_tall_phone_too(club, opens, name):  # noqa: F811
    _holds(club, opens, name, "kn", PHONE, "light")


@some
def test_hindi_by_day_on_a_tall_phone(club, opens, name):  # noqa: F811
    _holds(club, opens, name, "hi", PHONE, "light")


@others
def test_hindi_by_day_on_a_tall_phone_too(club, opens, name):  # noqa: F811
    _holds(club, opens, name, "hi", PHONE, "light")


@some
def test_english_at_night_on_a_low_phone(club, opens, name):  # noqa: F811
    _holds(club, opens, name, "en", LOW, "dark")


@others
def test_english_at_night_on_a_low_phone_too(club, opens, name):  # noqa: F811
    _holds(club, opens, name, "en", LOW, "dark")


@some
def test_kannada_at_night_on_a_low_phone(club, opens, name):  # noqa: F811
    _holds(club, opens, name, "kn", LOW, "dark")


@others
def test_kannada_at_night_on_a_low_phone_too(club, opens, name):  # noqa: F811
    _holds(club, opens, name, "kn", LOW, "dark")


@some
def test_hindi_at_night_on_a_low_phone(club, opens, name):  # noqa: F811
    _holds(club, opens, name, "hi", LOW, "dark")


@others
def test_hindi_at_night_on_a_low_phone_too(club, opens, name):  # noqa: F811
    _holds(club, opens, name, "hi", LOW, "dark")
