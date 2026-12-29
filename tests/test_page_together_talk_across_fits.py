"""What somebody said has room on every screen of a talk, on four phones, in every language: nothing is cut off, covered or behind the tree, and whatever has to give way, it is no word of Svaram's."""

import re

import pytest

from tests.page_alone_screens import ALOUD_ANSWER
from tests.page_browser import until
from tests.page_hindi import LANGUAGES, foreign
from tests.page_ink import cut_signs
from tests.page_talk_across import LONG, LONGEST, MIDDLE, RAJESH, SCREENS, SHORT, SIZES, across, bring
from tests.page_talk_browser import browser, club, everything, into_the_talk, opens, text  # noqa: F401
from tests.page_talk_screens import a_fact, in_two, says
from tests.test_page_together_talk_walk_through import NAMES, WRONG

pytestmark = pytest.mark.browser
both = pytest.mark.parametrize("code", LANGUAGES)

# The leaf between the names and the presses, its rows one under the other and none wider than the leaf; no name is lost; nobody stands behind the tree.
LEAF = """() => {
  const wrong = [], box = (one) => one.getBoundingClientRect(), all = (what) => [...document.querySelectorAll(what)].filter((one) => box(one).height > 0);
  const [leaf] = all(".across"), [foot] = all(".foot"), wall = box(document.querySelector(".wall")), edge = box(document.querySelector(".crown .edge")).bottom;
  if (!leaf) return ["it is not there"];
  const at = box(leaf), rows = all(".across > p"), above = all(".wall .bench li b, .wall .faces li");
  if (at.left < 6 || at.right > innerWidth - 6 || at.top < wall.top || at.bottom > box(foot).top - 8) wrong.push(`the leaf is out of its place: ${at.top} to ${at.bottom}, the presses at ${box(foot).top}`);
  for (const one of above) if (box(one).bottom > at.top + 1) wrong.push(`over a name: ${one.innerText}`);
  rows.forEach((row, k) => {
    if (k && box(row).top < box(rows[k - 1]).bottom - 1) wrong.push(`one row over the other: ${row.innerText}`);
    if (box(row).left < at.left + 8 || box(row).right > at.right - 8 || row.scrollWidth > row.clientWidth + 1) wrong.push(`wider than the leaf: ${row.innerText}`);
    if (!leaf.matches(".scrolled") && box(row).bottom > at.bottom - 6) wrong.push(`below the leaf: ${row.innerText}`);
  });
  for (const one of all(".wall .person, .riser .person")) if (!one.closest(".across") && box(one).top < edge - 8) wrong.push("somebody stands behind the tree");
  if (wall.bottom > innerHeight + 1) wrong.push("the wall hangs out of the phone");
  if (document.querySelector("#app").classList.contains("crowded")) wrong.push("the wall is so high that whoever leans there is hidden");
  return wrong;
}"""
SEEN = "(what) => document.querySelectorAll(what).length"


def _in_one_language(page, code):
    said = everything(page).replace("Shravan Smaran", "")
    for line in (LONGEST, LONG, SHORT):
        for words in line[code]:
            said = said.replace(words, "")
    assert foreign(said, code, "Our family book club", *sorted(NAMES, key=len, reverse=True)) == [], said
    assert not re.search(r"\b8812734551\b", said)


@pytest.mark.parametrize("name", [name for name in SCREENS if name != "with_a_notice"])
@both
def test_it_has_room_on_every_phone(club, opens, code, name):  # noqa: F811
    page = bring(name, club, opens, code)
    many = page.evaluate(SEEN, ".bench li, .faces li")
    for size in SIZES:
        page.set_viewport_size({"width": size[0], "height": size[1]})
        page.wait_for_timeout(150)
        wrong = page.evaluate(LEAF) + [one for one in page.evaluate(WRONG) if not one.startswith("not to be seen: face")]
        assert wrong == [], size
        assert code != "hi" or cut_signs(page) == [], size
        assert page.evaluate(SEEN, ".bench li, .faces li") == many, "everybody is still there"
    _in_one_language(page, code)


@both
@pytest.mark.parametrize(("name", "whole"), [("of_two", 3), ("of_two_long", 3), ("of_four", 3), ("of_five", 3), ("of_twelve", 3), ("with_a_fact", 3), ("with_an_answer", 3), ("with_an_answer_long", 3)])
def test_nothing_gives_way_on_a_tall_phone(club, opens, code, name, whole):  # noqa: F811
    page = bring(name, club, opens, code)
    assert page.evaluate(SEEN, ".across > p") == whole and page.locator(".wall .bench .person").first.is_visible()


@both
def test_five_stand_as_they_stood_where_there_is_room(club, opens, code):  # noqa: F811
    page = bring("of_five", club, opens, code)
    assert page.locator(".risers").count() == 1 and page.evaluate(SEEN, ".its-name") == 5


# ---- what gives way


@both
def test_a_board_and_a_line_on_the_smallest_phone_first_what_put_it_across_goes_then_her_own_words(club, opens, code):  # noqa: F811
    """Svaram's words are whole and nothing of them has to be looked for; of the line itself nothing is lost."""
    page = into_the_talk(club, opens, code, size=(320, 568))
    first, more = in_two(ALOUD_ANSWER[code])
    says(page, "answer", [first, more])
    page.wait_for_timeout(150)
    beside_the_short = ["line", "own", "by-ai"] if code == "hi" else ["line", "own"]  # what Svaram says is a row shorter in Hindi: nothing has to go
    for line, rest in ((SHORT, beside_the_short), (MIDDLE, ["line"]), (LONG, ["line"])):
        across(page, code, line, RAJESH)
        page.wait_for_timeout(150)
        assert [one for one in ("line", "own", "by-ai") if page.locator(f".across .{one}").count()] == rest, line[code][0]
        assert page.locator(".across.scrolled").count() == (line is LONG)
        assert text(page, ".across .line") == line[code][0] and (text(page, ".board h1"), text(page, ".board .answer")) == (first, more)
        assert page.evaluate("document.querySelector('.hangs').getBoundingClientRect().bottom <= document.querySelector('.wall').getBoundingClientRect().top")
        assert page.evaluate("getComputedStyle(document.querySelector('.hung')).overflowY") != "auto"


@both
def test_more_than_three_rows_are_smaller_and_leave_one_row_to_her_own_words(club, opens, code):  # noqa: F811
    page = into_the_talk(club, opens, code)
    across(page, code, SHORT, RAJESH)
    assert page.locator(".across.long").count() == 0
    across(page, code, LONG, RAJESH)
    line, own = page.evaluate("['.line', '.own'].map((one) => { const p = document.querySelector('.across ' + one), of = getComputedStyle(p); return [parseFloat(of.fontSize), Math.round(p.getBoundingClientRect().height / parseFloat(of.lineHeight))]; })")
    assert line[0] == 16 and line[1] >= 3 and own[1] == 1
    assert text(page, ".across .line") == LONG[code][0], "never a word of the line itself"
    across(page, code, SHORT, RAJESH)
    assert page.locator(".across.long").count() == 0 and page.locator(".across .by-ai").count() == 1


def test_three_rows_are_as_large_as_one_and_the_fourth_makes_them_smaller(club, opens):  # noqa: F811
    page = into_the_talk(club, opens)
    whole = []
    for many in range(6, 60):
        across(page, "en", person=RAJESH, text=" ".join(["story"] * many))
        size, rows = page.evaluate("(() => { const p = document.querySelector('.across .line'), of = getComputedStyle(p); return [of.fontSize, Math.round(p.getBoundingClientRect().height / parseFloat(of.lineHeight))]; })()")
        if size != "18px":
            break
        whole.append(rows)
    assert size == "16px" and sorted(set(whole)) == [1, 2, 3]


@both
def test_her_own_words_are_whole_where_the_line_is_short(club, opens, code):  # noqa: F811
    page = bring("of_two", club, opens, code, size=(320, 568))
    across(page, code, MIDDLE, RAJESH)
    page.wait_for_timeout(100)
    rows, cut = page.evaluate("(() => { const p = document.querySelector('.across .own'); return [Math.round(p.clientHeight / parseFloat(getComputedStyle(p).lineHeight)), p.scrollHeight > p.clientHeight + 4]; })()")
    assert rows >= 2 and not cut


def test_right_under_the_names_stands_no_word_more(club, opens):  # noqa: F811
    page = bring("of_four", club, opens, "en")
    assert page.locator(".away").count() == 1 and page.locator(".away").get_attribute("aria-label") == "Nikhil, still listening"
    names, leaf = page.locator(".points b").bounding_box(), page.locator(".across").bounding_box()
    assert 8 <= leaf["y"] - names["y"] - names["height"] <= 18


@both
def test_after_a_long_line_a_short_one_of_the_same_person_is_whole_again(club, opens, code):  # noqa: F811
    page = into_the_talk(club, opens, code, size=(320, 568))
    across(page, code, LONGEST, RAJESH)
    page.wait_for_timeout(100)
    assert page.locator(".across.scrolled").count() == 1 and page.locator(".across .by-ai").count() == 0
    across(page, code, SHORT, RAJESH)
    page.wait_for_timeout(100)
    assert page.locator(".across > p").count() == 3 and page.locator(".wall .bench .person").first.is_visible()


@both
@pytest.mark.parametrize("with_a_board", [False, True])
def test_somebody_who_speaks_for_half_a_minute_is_scrolled_and_takes_no_room_from_svaram(club, opens, code, with_a_board):  # noqa: F811
    page = into_the_talk(club, opens, code, size=(320, 568))
    if with_a_board:
        a_fact(page, code)
    across(page, code, LONGEST, RAJESH)
    page.wait_for_timeout(150)
    scrolls = page.evaluate("(() => { const one = document.querySelector('.across'); one.scrollTop = 1e4; return one.scrollTop > 0 && one.scrollHeight - one.scrollTop - one.clientHeight < 2; })()")
    assert scrolls, "its last word can be read"
    assert page.evaluate("document.querySelector('.wall').getBoundingClientRect().bottom <= innerHeight + 1")
    high = page.locator(".across").bounding_box()["height"]
    assert high < 100 if with_a_board else high > 180, "without a board there is more room for it"
    if with_a_board:
        assert page.evaluate("document.querySelector('.hangs').getBoundingClientRect().bottom <= document.querySelector('.wall').getBoundingClientRect().top")
        assert page.evaluate("document.querySelector('.hung').scrollHeight <= document.querySelector('.hung').clientHeight + 1"), "of what Svaram says nothing has to be scrolled"


def test_whoever_stands_there_stands_as_before_when_the_line_has_gone(club, opens):  # noqa: F811
    page = into_the_talk(club, opens, many=12, size=(390, 664))
    until(page, "document.querySelectorAll('.its-name').length === 12")
    across(page, "en")
    page.wait_for_timeout(100)
    assert page.locator(".wall .person").first.is_visible() and page.locator(".bench li, .faces li").count() == 12
    page.evaluate("call.part('p-3')")
    page.wait_for_selector(".across", state="detached")
    assert page.locator(".risers").count() == 1
