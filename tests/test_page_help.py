"""The way to the help: on every screen on which the app rests, in one place, to the part that speaks of that screen, in the reader's language. None where a talk is on or a microphone is open, and none anywhere where the server
was not told of any help."""

import pytest

from tests.page_browser import PHONE, browser, words  # noqa: F401
from tests.page_help_screens import HELP, LANDS, shown

pytestmark = pytest.mark.browser

VERY_LOW = (320, 568)
NAME_ON_TWO_ROWS = ("the_clubs",)  # on a wider phone too
A_ROW = 16  # pixels by which the second row of a name is higher than the arrow beside it
IN = {"en": "", "kn": "kn/", "hi": "hi/"}
WORD = {"en": "Help", "kn": "ಸಹಾಯ", "hi": "मदद"}
WITH_ONE = [(file, name) for file, screens in LANDS.items() for name, part in screens.items() if part]
WITHOUT = [(file, name) for file, screens in LANDS.items() for name, part in screens.items() if not part]

# How it stands on the screen, and what is another one because of it: it is taken away and everything is measured once more
STANDS = """() => {
  const link = document.querySelector("a.to-help"), box = (one) => { const { left, top, right, bottom } = one.getBoundingClientRect(); return [left, top, right, bottom].map(Math.round); };
  const main = document.querySelector("#app > main"), mine = box(link);
  const over = (a, b) => Math.min(a[2], b[2]) - Math.max(a[0], b[0]) > 1 && Math.min(a[3], b[3]) - Math.max(a[1], b[1]) > 1;
  const meets = [], walk = document.createTreeWalker(link.parentElement, NodeFilter.SHOW_TEXT);
  while (walk.nextNode()) if (walk.currentNode.data.trim() && !link.contains(walk.currentNode)) {
    const range = document.createRange(); range.selectNodeContents(walk.currentNode);
    if ([...range.getClientRects()].some((one) => over(mine, [one.left, one.top, one.right, one.bottom]))) meets.push(walk.currentNode.data);
  }
  for (const one of link.parentElement.querySelectorAll("button")) if (over(mine, box(one))) meets.push(one.dataset.press);
  const word = link.querySelector(".word-on");
  const parts = () => ["crown", "field", "wall", "tabs"].flatMap((name) => { const one = main.querySelector(`.${name}`); return one ? [name, box(one)] : []; });
  const inTheFoot = [...document.querySelectorAll(".tabs :is(.word-on, .says-so)")].map(box);
  const top = document.elementFromPoint((mine[0] + mine[2]) / 2, (mine[1] + mine[3]) / 2);
  const said = { mine, meets, isOnTop: link.contains(top), cut: Boolean(word && word.scrollWidth > word.clientWidth + 1), wide: document.documentElement.scrollWidth, high: innerHeight,
    href: link.href, target: link.target, rel: link.rel, label: link.getAttribute("aria-label"), word: word?.innerText ?? null, isAtTheFoot: Boolean(link.closest(".tabs")), beside: link.closest(".tabs") ? null : box(link.previousElementSibling)[2], many: document.querySelectorAll("a:not(.lost a)").length, with: parts(), touch: inTheFoot.some((one, k) => inTheFoot.slice(k + 1).some((other) => over(one, other))) };
  link.style.display = "none";
  said.without = parts();
  link.style.display = "";
  return said;
}"""


@pytest.mark.parametrize("code", ["en", "kn", "hi"])
@pytest.mark.parametrize(("file", "name"), WITH_ONE)
def test_where_the_app_rests_one_way_leads_to_the_part_that_speaks_of_this_screen(browser, tmp_path, file, name, code):  # noqa: F811
    size = PHONE if code == "en" else VERY_LOW
    with shown(browser, tmp_path, file, name, code, size=size) as page:
        link = page.evaluate(STANDS)
        assert link["href"] == f"{HELP}{IN[code]}#{LANDS[file][name]}" and link["many"] == 1
        assert link["target"] == "_blank" and link["rel"] == "noopener", "a page of its own: this one stays as it is"
        left, top, right, bottom = link["mine"]
        assert right - left >= 44 and bottom - top >= 44 and 0 <= left and right <= size[0] and 0 <= top and bottom <= link["high"]
        assert link["meets"] == [] and link["isOnTop"] and not link["cut"] and link["wide"] == size[0]
        assert link["isAtTheFoot"] or -8 <= left - link["beside"] <= 14, "and elsewhere close behind the arrow or the app's name"
        assert not link["touch"], "no word at the foot lies on another"
        its, before = [dict(zip(parts[::2], parts[1::2], strict=True)) for parts in (link["with"], link["without"])]
        lower = its["crown"][3] - before["crown"][3]
        assert its.get("wall") == before.get("wall") and its.get("tabs") == before.get("tabs"), "nothing that can be pressed gives way to it"
        assert lower == 0 or ((code != "en" or name in NAME_ON_TWO_ROWS) and 0 < lower <= A_ROW), "on a very narrow phone a long name may take a second row beside it"
        assert link["label"].startswith(WORD[code]) and link["word"] == (WORD[code] if link["isAtTheFoot"] else None)
        assert link["isAtTheFoot"] == (page.locator(".tabs").count() == 1), "at the foot wherever the foot stands"


@pytest.mark.parametrize(("file", "name"), WITHOUT)
def test_no_way_leads_out_of_a_talk_or_away_from_an_open_microphone(browser, tmp_path, file, name):  # noqa: F811
    with shown(browser, tmp_path, file, name, "en", size=PHONE) as page:
        assert page.locator("a").count() == 0


def test_the_microphone_of_the_shelf_is_closed_by_the_press_that_leads_away(browser, tmp_path):  # noqa: F811
    with shown(browser, tmp_path, "shelf", "she_speaks", "en", size=PHONE) as page:
        page.context.route(f"{HELP}**", lambda route: route.fulfill(content_type="text/html", body="<title>The help</title>"))
        assert page.evaluate("phone.tracks.map((track) => track.readyState)") == ["live"]
        with page.expect_popup() as came:
            page.locator("a.to-help").click()
        came.value.close()
        page.wait_for_function("phone.tracks.every((track) => track.readyState === 'ended') && !document.querySelector('.is-heard')")


@pytest.mark.parametrize(("file", "name"), [("alone", "first_screen"), ("alone", "listening"), ("cards", "none_yet"), ("shelf", "the_shelf"), ("club", "together"), ("together", "book_two"), ("clubs", "the_clubs")])
def test_without_an_address_there_is_no_way_and_no_word_of_help(browser, tmp_path, file, name):  # noqa: F811
    with shown(browser, tmp_path, file, name, "en", help_site="", size=PHONE) as page:
        assert page.locator("a, .to-help").count() == 0 and "Help" not in words(page)
