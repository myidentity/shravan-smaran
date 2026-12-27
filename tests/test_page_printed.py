"""A piece of the printed page is opened: by ear the one under the sentence, by eye the one in the text. It stands there alone, as wide as it was made, and is moved by the finger; the arrow and the
phone's back key lead back, and nobody's line has moved by it. A watercolour is no press."""

import pytest

from tests.back_key import COUNTS, back_key
from tests.page_alone_browser import alone, browser, has, heard_of, opens, tap  # noqa: F401
from tests.page_alone_texts import a_book
from tests.page_browser import until, wait_for
from tests.page_printed import printed
from tests.page_second_book import FIRST_BOOK, SECOND_BOOK
from tests.page_second_screens import INSIDE, MANY, START, made_up
from tests.phone import words_in
from tests.test_page_alone_walk_through import KANNADA, LATIN

pytestmark = pytest.mark.browser
CODES = pytest.mark.parametrize("code", ["en", "kn"])
SIZES = [(390, 844), (390, 664), (360, 640), (320, 568)]
OPENED = """() => {
  const [its, paper, back] = [".piece img", ".piece .moved", ".piece .round"].map((one) => document.querySelector(one)), box = its.getBoundingClientRect(), of = paper.getBoundingClientRect();
  return { address: document.querySelector(".piece").dataset.of, size: [box.width, box.height], at: [paper.scrollLeft, paper.scrollTop], room: [paper.scrollWidth - paper.clientWidth, paper.scrollHeight - paper.clientHeight],
    whole: of.top >= back.getBoundingClientRect().bottom - 1 && Math.round(of.bottom) === innerHeight && Math.round(of.width) === innerWidth, beside: document.documentElement.scrollWidth > innerWidth };
}"""


@pytest.fixture(autouse=True)
def long(alone):  # noqa: F811
    alone.read(a_book())
    made_up(alone)


def stopped(alone, opens, code="en", line=INSIDE, **phone):  # noqa: F811
    """The book stands still at her line, with its picture."""
    printed(alone).be(code, line=line, book=SECOND_BOOK)
    page = opens(locale=f"{code}-IN", **phone)
    tap(page, "go_on")
    page.wait_for_selector(".pic.in img")
    tap(page, "pause")
    page.wait_for_selector("[data-press=enough]")
    wait_for(page, lambda: alone.you["place"] == "paused")
    return page


def by_eye(alone, opens, code="en", line=START, **phone):  # noqa: F811
    printed(alone).be(code, line=line, way="eye", book=SECOND_BOOK)
    page = opens(locale=f"{code}-IN", **phone)
    tap(page, "go_on")
    page.wait_for_selector(".plate img")
    page.wait_for_timeout(1200)
    return page


def pictures_of(alone):  # noqa: F811
    return alone.second_nights["en"]["pictures"]


def picture_at(alone, line):  # noqa: F811
    return next(address for first, address in reversed(pictures_of(alone)["by_ear"].items()) if int(first) <= line)


# It says that it can be opened


@CODES
@pytest.mark.parametrize("way", ["ear", "eye"])
def test_it_says_to_the_eye_and_to_a_screen_reader_that_it_can_be_opened(alone, opens, code, way):  # noqa: F811
    page, word = (stopped if way == "ear" else by_eye)(alone, opens, code), words_in(code)["alone"]["open_old_page"]
    for wide, high in SIZES:
        page.set_viewport_size({"width": wide, "height": high})
        page.wait_for_timeout(250)
        if way == "ear" and page.locator(".pic.in").evaluate("one => getComputedStyle(one).display") == "none":
            assert not page.locator(".opens").is_visible(), "where no picture has room there is nothing to open"
            continue
        assert page.get_by_role("button", name=word).count() >= 1 and page.locator(".opens .word-on").first.inner_text() == word
        sign, wall = page.locator(".opens .sign-and-word").first.bounding_box(), page.locator(".wall").bounding_box()
        assert sign["x"] >= 6 and sign["x"] + sign["width"] <= wide - 6 and sign["height"] >= 30 and sign["width"] >= 90
        assert way == "eye" or sign["y"] + sign["height"] <= wall["y"], (wide, high, sign, wall)
        press = page.locator(".opens").first.bounding_box()
        assert press["height"] >= 48 and press["width"] == wide


@pytest.mark.parametrize("way", ["ear", "eye"])
@pytest.mark.parametrize("book", [FIRST_BOOK, SECOND_BOOK])
def test_a_watercolour_is_no_press(alone, opens, way, book):  # noqa: F811
    line = {FIRST_BOOK: 258, SECOND_BOOK: START if way == "eye" else INSIDE}[book]
    alone.be(line=line, way=way, book=book)
    page = opens()
    tap(page, "go_on")
    page.wait_for_selector(".pic.in img" if way == "ear" else ".plate img")
    assert not has(page, "piece")
    page.locator(".pic.in img" if way == "ear" else ".plate img").first.click(force=True)
    page.wait_for_timeout(300)
    assert page.locator(".piece").count() == 0


@pytest.mark.parametrize("way", ["ear", "eye"])
def test_a_picture_that_does_not_come_is_no_press_to_an_empty_page(alone, opens, way):  # noqa: F811
    printed(alone).be(line=START, way=way, book=SECOND_BOOK)
    for file in (alone.folder / "second" / "pictures").rglob("*.webp"):
        file.unlink()
    page = opens()
    tap(page, "go_on")
    page.wait_for_selector(".moment" if way == "ear" else ".page [data-line]")
    page.wait_for_timeout(700)
    assert not has(page, "piece") and page.locator(".pic img, .plate img").count() == 0


# It stands there alone, as it was made


@CODES
def test_it_opens_as_wide_as_it_was_made_and_is_moved_by_the_finger(alone, opens, code):  # noqa: F811
    page = stopped(alone, opens, code)
    tap(page, "piece")
    page.wait_for_selector(".piece img")
    for wide, high in SIZES:
        page.set_viewport_size({"width": wide, "height": high})
        page.wait_for_timeout(150)
        found = page.evaluate(OPENED)
        assert found["address"] == picture_at(alone, alone.you["line"]) and found["size"] == [780, 960], "as the real ones are made (`test_koti_pictures.py`)"
        assert found["whole"] and not found["beside"] and found["room"][0] == 780 - wide and found["room"][1] > 0, (wide, high, found)
    page.set_viewport_size({"width": 390, "height": 664})
    page.wait_for_timeout(150)
    page.mouse.move(200, 400)
    page.mouse.wheel(200, -90)
    page.wait_for_timeout(250)
    after = page.evaluate(OPENED)["at"]
    assert after[0] == 200 and after[1] > 0, after
    said = page.locator(".piece").evaluate("one => one.innerText + one.getAttribute('aria-label') + one.querySelector('.round').getAttribute('aria-label') + one.querySelector('img').alt")
    assert not {"en": KANNADA, "kn": LATIN}[code].search(said) and words_in(code)["alone"]["old_page"] in said


def test_it_begins_where_the_paragraph_ends_which_is_what_was_seen_small(alone, opens):  # noqa: F811
    page = stopped(alone, opens, size=(390, 664))
    tap(page, "piece")
    page.wait_for_selector(".piece img")
    page.wait_for_timeout(100)
    found = page.evaluate(OPENED)
    assert found["at"] == [0, found["room"][1]]


def test_only_what_stands_under_a_line_can_be_opened(alone, opens):  # noqa: F811
    """There is no way to another piece than the one that she sees: what stands in no picture is nowhere shown."""
    page = by_eye(alone, opens)
    offered = page.locator("[data-press=piece]").evaluate_all("all => all.map((one) => [one.dataset.value, one.closest('.plate').dataset.key])")
    assert offered and all(key == f"plate {address}" and address in pictures_of(alone)["plates"].values() for address, key in offered)
    asked = []
    page.on("request", lambda request: asked.append(request.url))
    tap(page, "piece")
    page.wait_for_selector(".piece img")
    page.wait_for_timeout(300)
    assert page.locator(".piece img").count() == 1 and page.evaluate(OPENED)["address"] == pictures_of(alone)["plates"][str(START)] and asked == [], "it is the picture that was there already"


# Nobody's line moves


def test_while_the_book_is_read_to_her_it_is_read_on(alone, opens):  # noqa: F811
    printed(alone).be(line=START, book=SECOND_BOOK)
    page = opens()
    tap(page, "go_on")
    page.wait_for_selector(".pic.in img")
    tap(page, "piece")
    page.wait_for_selector(".piece")
    opened, line = page.evaluate(OPENED)["address"], alone.you["line"]
    assert page.evaluate("!book().paused")
    page.evaluate("book().currentTime += 9.4 * 6")  # so that another paragraph is read
    wait_for(page, lambda: alone.you["line"] >= line + 6)
    assert picture_at(alone, alone.you["line"]) != opened == page.evaluate(OPENED)["address"], "it stays the piece that she has opened"
    tap(page, "put_away")
    page.wait_for_selector("[data-press=pause]")
    assert page.evaluate("!book().paused") and alone.you["place"] == "reading" and heard_of(alone, "pause", "leave", "go_on") == ["go_on"]


def test_where_it_stands_still_it_stands_still(alone, opens):  # noqa: F811
    page = stopped(alone, opens, script=COUNTS)
    line, furthest = alone.you["line"], alone.you["furthest"]
    for out in (lambda: tap(page, "put_away"), lambda: back_key(page)):
        tap(page, "piece")
        page.wait_for_selector(".piece")
        page.wait_for_timeout(300)
        out()
        page.wait_for_selector(".piece", state="detached")
        assert page.locator("[data-press=enough]").count() == 1 and page.evaluate("book().paused")
    assert (alone.you["place"], alone.you["line"], alone.you["furthest"]) == ("paused", line, furthest)
    back_key(page)
    page.wait_for_selector("text=Where were we?")


def test_by_eye_the_text_stands_where_it_stood(alone, opens):  # noqa: F811
    page = by_eye(alone, opens, size=(390, 664))
    page.evaluate("document.querySelector('.page').scrollTop = 60")
    page.wait_for_timeout(1200)
    before = page.evaluate("document.querySelector('.page').scrollTop"), alone.you["line"], alone.you["furthest"]
    for out in (lambda: tap(page, "put_away"), lambda: back_key(page)):
        tap(page, "piece")
        page.wait_for_selector(".piece")
        page.wait_for_timeout(1300)
        out()
        page.wait_for_selector(".piece", state="detached")
        page.wait_for_timeout(1300)
        assert before == (page.evaluate("document.querySelector('.page').scrollTop"), alone.you["line"], alone.you["furthest"])
    assert before[0] == 60 and alone.you["place"] == "text"


# What is under it


def test_what_is_under_it_takes_no_press_and_the_phones_own_controls_still_do_theirs(alone, opens):  # noqa: F811
    printed(alone).be(line=INSIDE, book=SECOND_BOOK)
    page = opens(script="window.controls = {}; navigator.mediaSession.setActionHandler = (name, act) => (window.controls[name] = act);")
    tap(page, "go_on")
    page.wait_for_selector(".pic.in img")
    assert page.evaluate("!document.querySelector('main').inert")
    tap(page, "piece")
    page.wait_for_selector(".piece")
    assert page.evaluate("document.querySelector('main').inert && document.activeElement.dataset.press === 'put_away'")
    page.wait_for_timeout(700)
    assert page.evaluate("document.querySelector('main').inert"), "also after another drawing"
    page.evaluate("controls.pause()")
    wait_for(page, lambda: alone.you["place"] == "paused")
    assert page.locator(".piece").count() == 1 and page.evaluate("book().paused")
    tap(page, "put_away")
    until(page, "!document.querySelector('main').inert && document.activeElement.dataset.press === 'piece'")


def test_it_goes_when_the_screen_under_it_does(alone, opens):  # noqa: F811
    """At the end of a milestone her cards come, and they are not hidden by a page."""
    last = START + MANY - 1
    printed(alone).be(line=last - 1, book=SECOND_BOOK, furthest=last - 1).hold(*alone.its_cards, new=True)
    page = opens()
    tap(page, "go_on")
    page.wait_for_selector(".pic.in img")
    tap(page, "piece")
    page.wait_for_selector(".piece")
    page.evaluate("book().currentTime = book().duration - 0.4")
    page.wait_for_selector("[data-press=show]", timeout=9000)
    assert page.locator(".piece").count() == 0 and page.evaluate("!document.querySelector('main').inert")
