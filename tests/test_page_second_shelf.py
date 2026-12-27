"""The shelf with two books that can be read: how much of each is here, how far she is in it by the signs that are built, and that a shelf on which one alone can be read is as it was."""

import pytest

from tests.page_alone_browser import alone, browser, has, opens, tap  # noqa: F401
from tests.page_alone_texts import a_book
from tests.page_browser import settle
from tests.page_cards_server import NIGHT
from tests.page_second_book import FIRST_BOOK, SECOND_BOOK
from tests.page_second_screens import MANY, START, made_up
from tests.page_shelf_screens import MOOD, books, says, to_the_shelf
from tests.phone import words_in

pytestmark = pytest.mark.browser
CODES = pytest.mark.parametrize("code", ["en", "kn"])
SIZES = pytest.mark.parametrize("size", [(390, 844), (390, 664)], ids=["844", "664"])
MARK = {None: (0, 0), "inside": (1, 0), "finished": (0, 1)}  # moons that wax on its cover, ticks in its lamp
SAYS = {"en": {None: "", "inside": ". You have begun it", "finished": ". You have read what is here"}, "kn": {None: "", "inside": ". ಶುರು ಮಾಡಿದ್ದೀರಿ", "finished": ". ಇಲ್ಲಿರುವಷ್ಟು ಓದಿದ್ದೀರಿ"}}


def its(page, name):
    return page.locator(f'.its-book[data-value="{name}"]')


def marks(page, name):
    return its(page, name).locator(".how-far .moon.waxing").count(), its(page, name).locator(".lamp-on.read").count()


@CODES
@pytest.mark.parametrize("stage", [None, "inside", "finished"])
def test_how_far_she_is_in_each_stands_by_it(alone, opens, code, stage):  # noqa: F811
    alone.read(a_book())
    made_up(alone)
    alone.be(code, line=258)
    if stage:
        alone.been(SECOND_BOOK, 10024 if stage == "inside" else START + MANY - 1)
    page = opens(locale=f"{code}-IN")
    to_the_shelf(page)
    assert marks(page, SECOND_BOOK) == MARK[stage] and marks(page, FIRST_BOOK) == MARK["inside"]
    begun = words_in(code)["shelf"]["label"]["inside"]
    assert [its(page, one).get_by_text(begun, exact=True).count() for one in (SECOND_BOOK, FIRST_BOOK)] == [int(stage == "inside"), 1], "the moon has its word beside it"
    how_much = {"en": "1 milestone", "kn": "1 ಮೈಲಿಗಲ್ಲು"}[code]
    assert its(page, SECOND_BOOK).locator(".how-much").inner_text() == how_much
    assert its(page, SECOND_BOOK).get_attribute("aria-label").endswith(f"{how_much}{SAYS[code][stage]}")
    assert page.locator(".moon, .lamp-on.read").count() == 1 + (stage is not None), "and by no other"


def test_nobody_has_begun_any(alone, opens):  # noqa: F811
    page = opens()
    to_the_shelf(page)
    assert page.locator(".moon, .lamp-on.read").count() == 0 and page.locator(".lamp-on").count() == 2


@CODES
@SIZES
def test_three_found_stand_whole_and_begin_covers_no_word(alone, opens, code, size):  # noqa: F811
    """Two of them have their press beside what is said of them."""
    alone.be(code, line=258).been(SECOND_BOOK, 10004)
    alone.brings = books(code, SECOND_BOOK, FIRST_BOOK, "gitanjali")
    page = opens(size=size, locale=f"{code}-IN")
    settle(page)
    to_the_shelf(page)
    says(page, MOOD[code])
    page.wait_for_selector(".three-found")
    assert page.evaluate("() => { const rolls = document.querySelector('.rolls'); return rolls.scrollHeight - rolls.clientHeight; }") == 0
    faults = page.evaluate("""() => [...document.querySelectorAll("[data-press=read_book]")].flatMap((press) => {
      const its = press.getBoundingClientRect(), faults = its.height < 48 || its.width < 48 ? ["small"] : [];
      if (press.scrollWidth > press.clientWidth + 1 || its.left < press.parentElement.querySelector(".stands-there").getBoundingClientRect().right || its.right > innerWidth - 6) faults.push("cut off");
      for (const words of press.parentElement.querySelectorAll(".its-book .reason, .its-book .written, .its-book .how-much")) {
        const range = document.createRange();
        range.selectNodeContents(words);
        for (const one of range.getClientRects()) if (one.right > its.left && one.left < its.right && one.bottom > its.top + 1 && one.top < its.bottom - 1) faults.push(words.textContent);
      }
      return faults; })""")
    assert faults == [] and page.locator("[data-press=read_book]").count() == 2


def test_where_one_alone_can_be_read_its_row_and_its_place_are_as_they_were(alone, opens):  # noqa: F811
    """No "Begin", no sign of how far."""
    alone.read(a_book())
    alone.read_second(None, None)
    alone.be(line=258).hold(*NIGHT, due=3)
    alone.brings = books("en", FIRST_BOOK, SECOND_BOOK)
    page = opens()
    to_the_shelf(page)
    label = its(page, FIRST_BOOK).get_attribute("aria-label")
    assert page.locator(".moon, .lamp-on.read").count() == 0 and label == "Shyam’s Mother. Sane Guruji. Written in Marathi. 2 milestones"
    says(page, "a ghost")
    page.wait_for_selector(".three-found")
    assert not has(page, "read_book") and its(page, SECOND_BOOK).get_attribute("data-press") == "one_book"
    tap(page, "one_book")
    page.wait_for_selector(".one-book")
    assert "is not here yet" in page.locator(".wall").inner_text() and page.locator(".wall button").evaluate_all("all => all.map((one) => one.dataset.press)") == ["back_to_shelf"]
