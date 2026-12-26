"""The cards on a later day: what came back, what is behind it, when it comes again; not today, none yet, all done; and what the page does with each."""

import pytest

from tests.page_alone_browser import alone, browser, everything, has, opens, tap  # noqa: F401
from tests.page_browser import wait_for
from tests.page_cards_browser import behind, buttons, counts, head, question, wall
from tests.page_cards_server import LADDER, NIGHT, OWN, own
from tests.page_server import FIRST

pytestmark = pytest.mark.browser
IN = '.tabs [data-press="cards"][aria-current]'


@pytest.fixture
def cards(alone, opens):
    def come(*held, code="en", **more):
        alone.be(code, line=FIRST + 3).hold(*held, **more)
        page = opens(locale=f"{code}-IN")
        tap(page, "cards")
        page.wait_for_selector(IN)
        return page

    return come


def answer(page, press):
    tap(page, "show")
    tap(page, press)


@pytest.mark.parametrize(("many", "says"), list(enumerate(["A card", "Two cards", "Three cards", "Four cards", "Five cards"], 1)))
def test_as_many_came_back_as_came_back(cards, many, says):
    page = cards(*[OWN, *NIGHT, own(1)][:many])
    assert head(page) == f"{says} came back." and page.locator(".crown p").inner_text() == "It takes a minute."
    assert behind(page) == min(2, many - 1), "that something follows can be seen, how much cannot"


def test_a_press_brings_the_next_card_at_once_and_the_server_hears_of_it(alone, cards):
    page = cards(OWN, NIGHT[0], NIGHT[1])
    alone.silent |= {"forgot", "remembered"}
    answer(page, "forgot")
    page.wait_for_selector(".keep:not(.turned)", timeout=300)
    assert question(page) == NIGHT[0]["question"]["en"] and head(page) == "And the next one." and page.locator(".crown p").count() == 0
    alone.silent.clear()
    answer(page, "remembered")
    assert head(page) == "And the last one for today."
    counts(page, alone, ("forgot", OWN["number"]), ("remembered", NIGHT[0]["number"]))


def test_a_new_card_among_others_is_no_evening(alone, cards):
    """On a later day. On the day they were given the night's stand before the others: `test_page_cards_nights.py`."""
    alone.hold(*NIGHT[:2], new=True).day = 1
    page = cards(OWN, new=True)
    assert head(page) == "Three cards came back." and has(page, "not_today")


@pytest.mark.parametrize("rung", range(len(LADDER)))
def test_under_each_press_stands_when_the_card_comes_back(alone, cards, rung):
    page = cards(NIGHT[0], rung=rung)
    tap(page, "show")
    words = {3: "back in 3 days", 7: "back in a week", 16: "back in 16 days", 35: "back in 5 weeks"}
    halves = page.locator(".even button")
    assert [one.inner_text() for one in halves.all()] == ["I forgot\nback tomorrow", f"I remembered\n{words[LADDER[rung]]}"]
    one, other = (half.bounding_box() for half in halves.all())
    assert (one["width"], one["height"], one["y"]) == (other["width"], other["height"], other["y"])
    look = "one => { const { backgroundColor, color, fontSize, fontWeight } = getComputedStyle(one); return [backgroundColor, color, fontSize, fontWeight]; }"
    assert halves.nth(0).evaluate(look) == halves.nth(1).evaluate(look), "neither is the better answer"


WHEN = [
    (1, 4, "You asked this yesterday"), (2, 0, "You asked this on Monday"), (3, 4, "You asked this on Friday"), (6, 6, "You asked this on Sunday"),
    (7, 6, "You asked this last week"), (13, 0, "You asked this last week"), (14, 0, "You asked this 2 weeks ago"), (36, 0, "You asked this 5 weeks ago"),
]  # fmt: skip


@pytest.mark.parametrize(("days", "weekday", "says"), WHEN)
def test_what_she_asked_says_when(cards, days, weekday, says):
    page = cards(own(asked={"days": days, "weekday": weekday}))
    assert page.locator(".yours").inner_text() == says


def test_her_own_card_has_her_question_the_answer_and_the_books_sentence(cards):
    page = cards(OWN)
    assert question(page) == "What does Bayo mean?" and page.locator(".of-bird").count() == 1
    tap(page, "show")
    parts = page.evaluate("[...document.querySelector('.keep .text').children].map((one) => one.className)")
    assert parts == ["asked-this", "answer", "book rests"] and page.locator(".keep h1, .three").count() == 0
    assert page.evaluate("document.activeElement.className") == "asked-this", "whoever has the screen read out begins at the card"


def test_without_a_sentence_there_is_none_and_alone_it_is_the_answer(alone, cards):
    page = cards({**OWN, "quote": None}, own(1, answer=""))
    tap(page, "show")
    assert page.locator(".keep .book").count() == 0 and page.locator(".keep .answer").count() == 1
    tap(page, "remembered")
    tap(page, "show")
    assert page.locator(".keep .book.alone").count() == 1 and page.locator(".keep .answer").count() == 0


def test_a_drawing_that_nobody_knows_is_the_book_and_every_word_has_two_sides(cards):
    page = cards({**NIGHT[0], "drawing": "a word of tomorrow"})
    assert page.locator(".scene.of-book").count() == 1
    sides = page.evaluate(
        """async () => { const { WORDS, scene } = await import("/page/js/cards/drawings.js");
        return WORDS.map((word) => [word, scene(word).text, scene(word, true).text]); }"""
    )
    from book.cards import DRAWINGS

    assert {word for word, _, _ in sides} == set(DRAWINGS)
    assert len({side for _, *both in sides for side in both}) == 2 * len(DRAWINGS), "no two are the same"
    assert "undefined" not in str(sides) and "NaN" not in str(sides)


def test_when_all_is_done_it_says_when_the_next_one_comes(alone, cards):
    page = cards(OWN, NIGHT[0])
    answer(page, "remembered")
    answer(page, "forgot")
    page.wait_for_selector(".resting")
    wait_for(page, lambda: len(alone.counted) == 2)
    page.wait_for_selector("text=The next one comes tomorrow.")
    assert head(page) == "That’s all for today." and page.locator(".in-tree .scene").count() == 2
    assert buttons(page) == ["back_to_it", "book", "shelf", "club"]


@pytest.mark.parametrize(("due", "says"), [(1, "The next one comes tomorrow."), (2, "The next one comes in 2 days."), (35, "The next one comes in 35 days.")])
def test_on_a_day_without_a_card_it_says_the_same(cards, due, says):
    page = cards(*NIGHT, due=due)
    assert head(page) == "That’s all for today." and page.locator(".crown p").inner_text() == says


def test_whoever_has_none_that_comes_again_is_told_no_day(alone, cards):
    alone.has_finished = True
    page = cards()
    assert head(page) == "That’s all for today." and page.locator(".crown p").count() == 0


def test_not_today_puts_all_away_until_tomorrow(alone, cards):
    page = cards(OWN, *NIGHT[:2])
    tap(page, "not_today")
    page.wait_for_selector(".resting")
    page.wait_for_timeout(300)
    assert head(page) == "Tomorrow, then." and "Your cards stay here in the tree." in page.locator(".crown p").inner_text()
    assert page.locator(".in-tree li").count() == 2, "always the same two: nobody can tell how many wait"
    assert alone.counted == [("not_today", None)]
    tap(page, "book")
    page.wait_for_selector("text=Where were we?")
    assert page.locator(".tabs .due").count() == 0
    tap(page, "cards")
    page.wait_for_selector(IN)
    assert head(page) == "That’s all for today." and "tomorrow" in page.locator(".crown p").inner_text()


def test_before_the_night_is_over_one_sentence_says_when_they_come(alone, opens):
    alone.be("en", line=FIRST + 3)
    page = opens()
    tap(page, "cards")
    page.wait_for_selector(IN)
    assert head(page) == "When you reach Milestone One, three small cards will hang here." and page.locator(".to-come").count() == 3
    assert page.locator(".in-tree .scene").count() == 0 and buttons(page) == ["back_to_it", "book", "shelf", "club"]


def test_the_days_go_by_on_a_page_that_stays_open(alone, cards):
    """Midnight brings what comes on the new day, also over "all done" and over "Not today"; the ladder is 3, 7, 16, 35, and 35 again."""
    page = cards(NIGHT[0], OWN)
    answer(page, "remembered")
    tap(page, "not_today")
    page.wait_for_selector(".resting")
    alone.turn(1)
    page.wait_for_selector(".keep")
    assert question(page) == OWN["question"]["en"] and head(page) == "A card came back."
    answer(page, "forgot")
    page.wait_for_selector(".resting")
    alone.turn(1)
    page.wait_for_selector(".keep")
    answer(page, "remembered")
    page.wait_for_selector(".resting")
    alone.held.pop()
    days = ["back in a week", "back in 16 days", "back in 5 weeks", "back in 5 weeks"]
    for wait, then in zip((1, 7, 16, 35), days, strict=True):
        alone.turn(wait)
        page.wait_for_selector(".keep")
        tap(page, "show")
        assert page.locator('[data-press="remembered"] span').inner_text() == then
        tap(page, "remembered")
        page.wait_for_selector(".resting")
        wait_for(page, lambda: not alone._today())


def test_a_card_that_goes_away_under_her_does_not_show_the_other_side_of_the_next(alone, cards):
    page = cards(NIGHT[0], NIGHT[1])
    tap(page, "show")
    alone.held.pop(0)
    alone.tell_state()
    page.wait_for_selector(".keep:not(.turned)")
    assert question(page) == NIGHT[1]["question"]["en"]


@pytest.mark.parametrize("code", ["en", "kn"])
def test_the_cards_come_in_the_language_that_was_pressed_just_before(alone, opens, code):
    alone.be("kn" if code == "en" else "en", line=FIRST + 3).hold(NIGHT[0])
    page = opens()
    page.wait_for_timeout(850)
    page.locator(f'button[data-press="language"][data-value="{code}"]').click()
    tap(page, "cards")
    page.wait_for_selector(".keep")
    assert question(page) == NIGHT[0]["question"][code]


def test_no_word_and_no_number_that_belongs_to_the_works_is_on_a_card(cards):
    page = cards(OWN, NIGHT[0])
    said = everything(page)
    tap(page, "show")
    said += everything(page)
    assert str(OWN["number"]) not in said and str(FIRST) not in said
    assert "line" not in said.lower().split() and "card-sound" not in said and wall(page)
