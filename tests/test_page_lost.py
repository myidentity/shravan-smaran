"""What somebody may ask who is lost: one quiet line, at the moments at which somebody most likely is, to the part of the help that answers it. On a very low phone, where most of them have no room, the way to the help stands there all the same."""

import pytest

from tests.page_browser import LOW, PHONE, browser  # noqa: F401
from tests.page_help_screens import HELP, LANDS, shown
from tests.test_words_alone import words_of

pytestmark = pytest.mark.browser

VERY_LOW, IN = (320, 568), {"en": "", "kn": "kn/", "hi": "hi/"}
ALWAYS = ("how_allow", "why_not", "what_now", "why_over")  # these stand on a very low phone too: it has said no, and nothing else says what then
# (the screen, what is asked, the part that answers it)
MOMENTS = [
    ("alone", "first_screen", "new_here", "start"), ("alone", "no_microphone", "how_allow", "microphone"), ("alone", "talking_is_over", "why_over", "trouble"),
    ("alone", "talking_does_not_work", "what_now", "trouble"), ("alone", "no_more_questions", "why_over", "trouble"), ("alone", "asked_on_the_page_not_yet", "why_not", "ask"), ("not_yet", "further_on_by_ear", "why_not", "ask"),
    ("goes_on", "end_by_ear", "what_milestone", "milestone"), ("goes_on", "end_by_eye", "what_milestone", "milestone"), ("goes_on", "end_by_ear_of_two_of_the_first", "what_milestone", "milestone"),
    ("cards", "none_yet", "what_cards", "cards"), ("shelf", "nothing_suits", "which_books", "shelf"), ("shelf", "a_short_sheet", "which_books", "shelf"),
    ("shelf", "did_not_come", "what_now", "trouble"), ("shelf", "mic_refused", "how_allow", "microphone"), ("shelf", "used_up", "why_over", "trouble"),
    ("clubs", "mic_refused", "how_allow", "microphone"), ("starting", "start_how", "which_way", "club"), ("starting", "door_who_are_you", "what_is_this", "invited"),
    ("starting", "door_without_names", "what_is_this", "invited"), ("together", "no_such_club", "no_club", "invited"), ("together", "club_is_full", "no_club", "invited"),
    ("together", "here_alone", "nobody", "alone"), ("talk", "over_nobody_came", "nobody_came", "alone"), ("together", "asking_no_microphone", "how_allow", "microphone"),
    ("writing", "write_without_the_keyboard", "take_back", "letters"),
]  # fmt: skip
QUIET = [  # nobody is lost there: the way to the help is enough
    ("alone", "listening"), ("alone", "stopped"), ("alone", "reading_myself"), ("alone", "typing"), ("alone", "asked_on_the_page"), ("alone", "next_day"), ("goes_on", "home_after_two_of_the_first"), ("cards", "tonight"), ("cards", "all_done"),
    ("shelf", "the_shelf"), ("shelf", "found_three"), ("clubs", "the_clubs"), ("club", "together"), ("together", "book_two"), ("starting", "start_one"), ("evening", "stopped"),
]  # fmt: skip

STANDS = """() => {
  const line = document.querySelector(".lost"), link = line.querySelector("a"), said = link.querySelector("u"), box = (one) => { const { left, top, right, bottom } = one.getBoundingClientRect(); return [left, top, right, bottom]; };
  const over = (a, b) => Math.min(a[2], b[2]) - Math.max(a[0], b[0]) > 1 && Math.min(a[3], b[3]) - Math.max(a[1], b[1]) > 1;
  if (getComputedStyle(line).display === "none") return { hidden: true };
  const mine = box(said), meets = [], main = document.querySelector("#app > main"), walk = document.createTreeWalker(main, NodeFilter.SHOW_TEXT);
  while (walk.nextNode()) if (walk.currentNode.data.trim() && !line.contains(walk.currentNode) && !walk.currentNode.parentElement.closest(".page")) { // the text runs on behind the panel
    const range = document.createRange(); range.selectNodeContents(walk.currentNode);
    if ([...range.getClientRects()].some((one) => over(mine, [one.left, one.top, one.right, one.bottom]))) meets.push(walk.currentNode.data);
  }
  for (const one of main.querySelectorAll("button")) if (over(box(link), box(one)) && !one.closest(".page")) meets.push(one.dataset.press);
  const [red, green, blue] = getComputedStyle(said).color.match(/[\\d.]+/g).map(Number);
  return { hidden: false, meets, words: said.innerText, href: link.href, target: link.target, rel: link.rel, high: box(link)[3] - box(link)[1], rows: said.getClientRects().length,
    isOnTop: link.contains(document.elementFromPoint((mine[0] + mine[2]) / 2, (mine[1] + mine[3]) / 2)), light: (red + green + blue) / 3, lines: [link, ...link.querySelectorAll("*")].filter((one) => getComputedStyle(one).textDecorationLine === "underline").length, onTheTree: Boolean(line.closest(".crown")) && !main.matches(".sheet"),
    inside: mine[0] >= 0 && mine[2] <= innerWidth && mine[1] >= 0 && mine[3] <= innerHeight, wide: document.documentElement.scrollWidth, many: document.querySelectorAll(".lost").length,
    presses: [...main.querySelectorAll(".wall button, .wall .main")].every((one) => box(one)[3] <= innerHeight + 1) };
}"""


@pytest.mark.parametrize("code", ["en", "kn", "hi"])
@pytest.mark.parametrize("size", [PHONE, LOW, VERY_LOW], ids=["high", "low", "very-low"])
@pytest.mark.parametrize(("file", "name", "ask", "part"), MOMENTS)
def test_at_that_moment_one_line_asks_it_and_leads_to_the_answer(browser, tmp_path, file, name, ask, part, size, code):  # noqa: F811
    with shown(browser, tmp_path, file, name, code, size=size) as page:
        line = page.evaluate(STANDS)
        assert page.locator("a.to-help").count() == 1, "and the way to the help stands there as ever"
        if ask not in ALWAYS and size != PHONE:
            assert line["hidden"]
            return
        assert not line["hidden"] and line["many"] == 1 and line["words"] == words_of(code)["help"]["asks"][ask]
        assert line["href"] == f"{HELP}{IN[code]}#{part}" and line["target"] == "_blank" and line["rel"] == "noopener"
        assert line["meets"] == [] and line["isOnTop"] and line["inside"] and line["presses"] and line["wide"] == size[0]
        assert line["high"] >= 40 and line["rows"] == 1, "a finger finds it, and it is one line"
        assert line["lines"] == 1, "underlined once"
        assert not line["onTheTree"] or line["light"] > 180, "light on the dark tree"


@pytest.mark.parametrize(("file", "name"), QUIET)
def test_where_nobody_is_lost_no_question_stands(browser, tmp_path, file, name):  # noqa: F811
    with shown(browser, tmp_path, file, name, "en", size=PHONE) as page:
        assert page.locator(".lost").count() == 0 and page.locator("a.to-help").count() == 1


@pytest.mark.parametrize(("file", "name", "ask", "part"), MOMENTS)
def test_without_an_address_no_question_stands_either(browser, tmp_path, file, name, ask, part):  # noqa: F811
    with shown(browser, tmp_path, file, name, "en", help_site="", size=PHONE) as page:
        assert page.locator("a, .lost").count() == 0


def test_every_question_leads_to_a_part_that_some_screen_leads_to_as_well():
    parts = {part for screens in LANDS.values() for part in screens.values() if part}
    assert {part for *_, part in MOMENTS} <= parts
    assert {ask for _, _, ask, _ in MOMENTS} == set(words_of("en")["help"]["asks"]), "every question of the words is asked somewhere"
