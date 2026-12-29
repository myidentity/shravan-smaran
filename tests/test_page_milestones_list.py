"""Back to an earlier milestone, from the middle of a later one: on "Where were we?" the milestone's name is a press, and behind it stands a plain list of the milestones of this book, each by its name, with
what a press on it does. Nothing of hers is lost by going back, and the list closes without a choice."""

import pytest

from tests.back_key import back_key
from tests.made_night import CALLED
from tests.page_alone_browser import alone, browser, everything, has, opens, scroll_to, tap  # noqa: F401
from tests.page_alone_screens import LINE
from tests.page_browser import until, wait_for
from tests.page_hindi import LANGUAGES, foreign
from tests.page_second_book import SECOND_BOOK, a_night_of_the_second
from tests.page_second_browser import covers
from tests.page_server import a_sound
from tests.phone import words_in
from tests.test_page_back_nights import moons, stands, two

pytestmark = pytest.mark.browser
IN_TWO = 20  # lines after the first of it
NAME = "button[data-press=milestones]"
LIST = ".milestones"
ROWS = """all => all.map((one) => { const press = one.querySelector("button");
  return [one.innerText.replace(/\\s+/g, " ").trim(), press?.dataset.press ?? null, press?.dataset.value ?? null]; })"""
SIZES = [(390, 844), (390, 664), (360, 640), (320, 568), (430, 932)]
STEPS = ("begin", "go_on", "restart", "read_far", "open_book", "leave", "language", "pause")


def in_the_middle_of_two(server, code="en", way="ear", back_by=0):
    """She has come so far in Milestone Two; `back_by`: and stands so many lines before that."""
    return stands(server, lambda first, last: first + IN_TWO - back_by, lambda first, last: first + IN_TWO, code=code, way=way)


def rows(page):
    return page.locator(f"{LIST} li").evaluate_all(ROWS)


def the_list(page):
    page.wait_for_selector(".in-mid-night")
    tap(page, "milestones")
    page.wait_for_selector(LIST)


def told(server):
    return [message for message in server.heard if message["t"] in STEPS]


@pytest.mark.parametrize(("code", "way"), [("en", "ear"), ("kn", "eye"), ("hi", "ear"), ("en", "eye")])
def test_from_the_middle_of_two_back_to_one_and_two_waits_where_she_was(alone, opens, code, way):  # noqa: F811
    """The reason for all of it (his words): "I am on Milestone Two and I am stuck there"."""
    alone.speaks(code)
    in_the_middle_of_two(alone, code, way)
    words, (first, _) = words_in(code), two(alone)
    page = opens(locale=f"{code}-IN")
    the_list(page)
    tap(page, "restart", 1)
    page.wait_for_selector(".phone.sheet" if way == "ear" else ".page")
    wait_for(page, lambda: alone.you["place"] == ("reading" if way == "ear" else "text"))
    opened = alone.said("restart")
    assert [(one["way"], one["night"]) for one in opened] == [(way, 1)] and told(alone) == opened, "one press, and one message"
    line = page.locator(".sheet .now" if way == "ear" else ".page [data-line]").first
    assert line.inner_text().strip() == alone.night[code]["lines"][str(alone.book.nights[0].first)], "it begins at its first line"
    assert alone.you["line"] <= alone.last and alone.you["furthest"] == first + IN_TWO, "how far she has come stays"
    tap(page, "leave")
    page.wait_for_selector(".phone.home")
    on = words["alone"]["and_then"] if way == "ear" else words["letters"]["read_on"]
    assert moons(page)[1]["does"] == on and page.locator(".was-read").count() == 1
    tap(page, "go_on", 2)
    wait_for(page, lambda: alone.you["line"] >= first)
    assert alone.said("go_on")[-1]["night"] == 2 and alone.you["furthest"] >= first + IN_TWO and alone.you["line"] >= first + IN_TWO - (0 if way == "ear" else 1)


@pytest.mark.parametrize("code", LANGUAGES)
def test_each_stands_there_by_its_name_with_what_a_press_on_it_does_and_no_moon(alone, opens, code):  # noqa: F811
    alone.speaks(code)
    in_the_middle_of_two(alone, code)
    words = words_in(code)
    (one, second, third), back = words["alone"]["nights"][:3], words["back"]
    page = opens(locale=f"{code}-IN")
    page.wait_for_selector(".in-mid-night")
    name, left = page.locator(NAME), page.locator("[data-key=left]").inner_text()
    assert name.inner_text().strip() == second and page.locator(".meta").inner_text().count(second) == 1
    assert name.get_attribute("aria-label") == f"{second}. {back['label']['nights']}"
    called = CALLED[code]
    the_list(page)
    assert page.locator(f"{LIST} h1").inner_text() == back["label"]["nights"]
    said = rows(page)
    assert [(press, value) for _, press, value in said] == [("restart", "1"), ("go_on", None), (None, None)]
    assert said[0][0] == f"{one} {words['alone']['part']} {back['once_more']}"
    assert said[1][0].startswith(second) and left in said[1][0] and said[1][0].endswith(words["alone"]["and_then"]) and called in said[1][0]
    assert said[2][0] == f"{third} {back['not_here_yet']}"
    assert [label.split(".")[0] for label in page.locator(f"{LIST} li button").evaluate_all("all => all.map((one) => one.getAttribute('aria-label'))")] == [said[0][0].removesuffix(f" {back['once_more']}").replace(f"{one} ", f"{one}, "), f"{second}, {called}"]
    assert page.locator(f"{LIST} li [aria-current]").count() == 1 and page.locator(f"{LIST} li button[aria-current]").get_attribute("data-press") == "go_on"
    assert page.locator(".moon, .its-moon, .nights").count() == 0 and not page.locator(".sun").is_visible(), "nothing round that could be taken for one"
    assert not foreign(everything(page), code)


@pytest.mark.parametrize("way", ["ear", "eye"])
def test_the_one_she_is_in_goes_on_where_she_was(alone, opens, way):  # noqa: F811
    """At her place, and not at the furthest line she has come to."""
    in_the_middle_of_two(alone, way=way, back_by=6)
    page, first = opens(), two(alone)[0]
    the_list(page)
    page.wait_for_timeout(850)
    page.locator(f"{LIST} [data-press=go_on]").click()
    wait_for(page, lambda: alone.you["place"] == ("reading" if way == "ear" else "text"))
    assert "night" not in alone.said("go_on")[0] and alone.said("restart") == []
    if way == "ear":
        assert first + IN_TWO - 6 <= alone.you["line"] <= first + IN_TWO - 4
    else:
        page.wait_for_selector(f'.page [data-line="{first + IN_TWO - 6}"]')
        assert alone.you["line"] == first + IN_TWO - 6


@pytest.mark.parametrize("out", ["the arrow", "the back key"])
def test_it_closes_without_a_choice_and_nothing_has_changed(alone, opens, out):  # noqa: F811
    in_the_middle_of_two(alone, back_by=3)
    page = opens()
    page.wait_for_selector(".in-mid-night")
    before, she = everything(page), dict(alone.you)
    for _ in range(2):  # and it opens again
        the_list(page)
        assert everything(page) != before and page.locator(".round").get_attribute("data-press") == "put_away"
        (tap(page, "put_away") if out == "the arrow" else back_key(page))
        page.wait_for_selector(".in-mid-night")
        assert everything(page) == before and page.locator(LIST).count() == 0
    assert alone.you == she and told(alone) == [], "the server has heard of nothing"


def test_whoever_is_in_the_first_one_finds_its_name_and_no_press(alone, opens):  # noqa: F811
    """A list of the one she is in would lead nowhere; and nobody is told of a later one before it is hers."""
    stands(alone)
    alone.be(line=LINE)
    page = opens(wait=".in-mid-night")
    assert page.locator(".meta b").inner_text() == "Milestone One" and not has(page, "milestones") and "Milestone Two" not in everything(page)


def test_nor_is_it_a_press_for_whoever_has_never_been_here(alone, opens):  # noqa: F811
    page = opens(wait="[data-press=begin]")
    wait_for(page, lambda: "Milestone One" in page.locator(".meta").inner_text())
    assert not has(page, "milestones")


@pytest.mark.parametrize("way", ["ear", "eye"])
def test_without_a_line_it_leads_to_one_and_back_to_the_line_where_she_was(alone, opens, way):  # noqa: F811
    """What the server last said of Two is older than what she has read since: her place there is what this page knows."""
    in_the_middle_of_two(alone, way=way)
    first, _ = two(alone)
    page = opens(wait=".in-mid-night")
    alone.drop(stay_away=True)
    tap(page, "go_on")
    if way == "ear":
        starts = alone.second["en"]["starts"]
        until(page, f"!book().paused && book().currentTime > {starts[str(first + IN_TWO)] + 0.4}")
        page.evaluate(f"book().currentTime = {starts[str(first + IN_TWO + 2)] + 0.1}")
        page.wait_for_function(f"Number(document.querySelector('.sheet p.now')?.dataset.key) >= {first + IN_TWO + 2}")
    else:
        page.wait_for_selector(".page [data-line]")
        page.wait_for_timeout(1300)
        scroll_to(page, first + IN_TWO + 3)
        page.wait_for_timeout(1300)
    tap(page, "leave")
    the_list(page)
    tap(page, "restart", 1)
    page.wait_for_selector(".phone.sheet" if way == "ear" else ".page")
    tap(page, "leave")
    page.wait_for_selector(".phone.home")
    tap(page, "go_on", 2)
    if way == "ear":
        page.wait_for_selector(".sheet .now")
        assert int(page.locator(".sheet p.now").get_attribute("data-key")) >= first + IN_TWO + 2
    else:
        page.wait_for_selector(".page [data-line]")
        page.wait_for_timeout(300)
        top = page.evaluate("(() => { const page = document.querySelector('.page'), edge = document.querySelector('.crown').getBoundingClientRect().bottom; return Number([...page.querySelectorAll('[data-line]')].find((one) => one.getBoundingClientRect().bottom > edge).dataset.line); })()")
        assert top >= first + IN_TWO + 2


def test_it_does_not_stay_over_another_screen(alone, opens):  # noqa: F811
    """Her other phone comes to the end of Two while the list stands here: then the first screen is another one, and the list is gone."""
    in_the_middle_of_two(alone)
    page = opens()
    the_list(page)
    alone.be(line=two(alone)[1])
    alone.tell_state()
    page.wait_for_selector(".phone.home")
    assert page.locator(LIST).count() == 0


def test_whoever_moves_by_keys_or_hears_the_screen_is_brought_to_its_head(alone, opens):  # noqa: F811
    in_the_middle_of_two(alone)
    page = opens(wait=".in-mid-night")
    page.wait_for_timeout(850)
    page.locator(NAME).focus()
    page.keyboard.press("Enter")
    page.wait_for_selector(LIST)
    assert page.evaluate("document.activeElement.tagName + document.activeElement.innerText") == "H1The milestones"


FAULTS = """() => {
  const faults = [], wide = innerWidth, high = innerHeight, box = (one) => one.getBoundingClientRect(), says = (one) => one.dataset?.press ?? one.innerText;
  if (document.documentElement.scrollWidth > wide) faults.push("wider than the phone");
  const presses = [...document.querySelectorAll("button, .to-help")].filter((one) => box(one).height), edge = box(document.querySelector(".crown .near")).bottom;
  for (const press of presses) {
    const { left, right, top, bottom, width, height } = box(press);
    if (width < 47.9 || height < 47.9) faults.push(`${says(press)} is small: ${width} x ${height}`);
    if (left < 5 || right > wide - 5 || top < 0 || bottom > high) faults.push(`${says(press)} is cut off`);
    if (press.scrollWidth > press.clientWidth + 1) faults.push(`${says(press)} is too narrow for its words`);
    for (const other of presses) if (other !== press && box(other).top < bottom - 0.5 && top < box(other).bottom - 0.5 && box(other).left < right && left < box(other).right) faults.push(`${says(press)} lies over ${says(other)}`);
  }
  const words = [...document.querySelectorAll(".wall h1, .wall li b, .wall li span, .meta b, .meta span, .own-words")].filter((one) => box(one).height && !one.querySelector("b, span"));
  for (const one of words) {
    if (box(one).left < 5 || box(one).right > wide - 5 || box(one).bottom > high || box(one).top < edge - 9) faults.push(`cut off: ${says(one)}`);
    if (one.scrollWidth > one.clientWidth + 1 && getComputedStyle(one).display !== "inline") faults.push(`runs over: ${says(one)}`);
    for (const other of words) if (other !== one && box(other).top < box(one).bottom - 3 && box(one).top < box(other).bottom - 3 && box(other).left < box(one).right - 1 && box(one).left < box(other).right - 1) faults.push(`${says(one)} lies over ${says(other)}`);
  }
  return faults;
}"""


@pytest.mark.parametrize("code", LANGUAGES)
@pytest.mark.parametrize("way", ["ear", "eye"])
def test_the_name_and_the_list_have_room_on_every_phone(alone, opens, code, way):  # noqa: F811
    alone.speaks(code)
    in_the_middle_of_two(alone, code, way)
    page = opens(locale=f"{code}-IN", wait=".in-mid-night")

    def faults():
        found = {}
        for size in SIZES:
            page.set_viewport_size({"width": size[0], "height": size[1]})
            page.wait_for_timeout(150)
            assert page.locator(f"{NAME}, {LIST} h1").first.is_visible()
            found[size] = page.evaluate(FAULTS)
        return {size: some for size, some in found.items() if some}

    assert faults() == {}
    the_list(page)
    assert faults() == {}


def test_in_another_book_it_is_that_books_own_milestones(alone, opens):  # noqa: F811
    one = a_night_of_the_second(lines=8)
    alone.read_second(one, a_sound, a_night_of_the_second(lines=8, number=2, first=one["en"]["last"] + 1, called=CALLED))
    first = alone.books_here()[SECOND_BOOK].nights[1].first
    alone.be(line=first + 2, book=SECOND_BOOK)
    page = opens()
    the_list(page)
    assert covers(page) == ["second"] and [press for _, press, _ in rows(page)] == ["restart", "go_on", None] and "banyan" not in everything(page)
    tap(page, "restart", 1)
    wait_for(page, lambda: alone.you["place"] == "reading")
    assert alone.you["book"] == SECOND_BOOK and alone.you["line"] <= alone.books_here()[SECOND_BOOK].nights[0].last and alone.you["furthest"] == first + 2
