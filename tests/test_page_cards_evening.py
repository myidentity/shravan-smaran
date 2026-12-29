"""The end of the night, alone: by ear the first card stands there as soon as the last line is over; by eye the end stays under the text. Where no cards
have come, both ends are as they are without any."""

import pytest

from tests.page_alone_browser import STILL, alone, browser, everything, has, heard_of, opens, scroll_to, tap  # noqa: F401
from tests.page_browser import settle, until, wait_for
from tests.page_cards_browser import behind, buttons, counts, head, question, wall
from tests.page_cards_server import NIGHT, OWN
from tests.page_server import FIRST, a_night
from tests.phone import of_night, words_in

pytestmark = pytest.mark.browser
NO_MORE = words_in("en")["back"]["goes_on"]  # nothing after Milestone One is here
ASKS = [card["question"]["en"] for card in NIGHT]
LAST = FIRST + 7


@pytest.fixture
def near_the_end(alone, opens):
    """She listens to the last lines; each takes 0.6 seconds."""

    def begin(*cards, line=LAST, **phone):
        alone.read(a_night(lines=8, seconds_a_line=0.6), None)  # nothing after Milestone One is here: where Two is, the book goes on and the cards wait under Cards
        alone.be("en", line=line, furthest=line - 1).gives = list(cards)
        page = opens(**phone)
        tap(page, "go_on")
        return page

    return begin


def test_after_the_last_line_the_first_card_stands_there_at_once(alone, near_the_end):
    page = near_the_end(*NIGHT)
    page.evaluate(
        "() => { window.ends = 0; new MutationObserver(() => { if (document.querySelector('.phone.the-end')) window.ends++; })"
        ".observe(document.body, { subtree: true, childList: true, attributes: true }); }"
    )  # every drawing, however short it stands: on a phone it stands until the server has answered
    page.wait_for_selector(".keep")
    assert question(page) == ASKS[0] and page.evaluate("window.ends") == 0, "the end itself was not to be seen before it"
    assert wall(page) == "You reached Milestone One. Three small cards, so that it stays with you. Show it"
    assert buttons(page) == ["back_to_it", "say", "show"] and not page.locator(".tabs").count()
    assert heard_of(alone, "ended", "cards") == ["ended", "cards"]
    assert page.evaluate("document.activeElement.dataset.press") == "show"


@pytest.mark.parametrize("many", [1, 2, 3])
@pytest.mark.parametrize(("code", "says"), [("en", "Three small cards from Milestone One. Some of it you may not have heard yet. Show it"), ("kn", None)])
def test_cards_from_an_open_evening_do_not_say_that_she_finished_the_night(alone, opens, code, says, many):
    alone.be(code, line=FIRST).hold(*NIGHT[:many], new=True)
    alone.from_evening = True
    page = opens(locale=f"{code}-IN")
    tap(page, "cards")
    page.wait_for_selector(".keep")
    words = words_in(code)["cards"]
    assert of_night(words["finished_night"], words_in(code)) not in wall(page) and words["so_that_it_stays"][many - 1] not in wall(page)
    assert wall(page).startswith(f"{of_night(words['of_the_evening'][many - 1], words_in(code))} {words['not_heard_yet']}")
    assert says is None or many < 3 or wall(page) == says


def test_one_line_before_the_end_there_is_no_card_by_ear(alone, near_the_end):
    """Also not for somebody who has cards already, new ones of this night among them: the last line has to be over."""
    alone.hold(*NIGHT, new=True)
    page = near_the_end(line=LAST - 2)
    until(page, f"document.querySelector('.now').dataset.key === '{LAST - 1}'")
    assert not has(page, "show") and heard_of(alone, "cards") == []
    until(page, f"document.querySelector('.now')?.dataset.key === '{LAST}'")
    assert not has(page, "show") and heard_of(alone, "cards") == [], "nor while the last one is being read"
    page.wait_for_selector(".keep")


def test_one_line_before_the_end_there_is_no_card_by_eye(alone, opens):
    alone.read(a_night(lines=40), None)
    alone.be("en", line=FIRST + 38, way="eye", furthest=FIRST + 39, finished=False).hold(*NIGHT, new=True)
    page = opens()
    settle(page)
    tap(page, "go_on")
    page.wait_for_selector(".page")
    settle(page)
    page.evaluate(
        """(line) => { const page = document.querySelector(".page"), next = page.querySelector(`[data-line="${line}"]`);
        page.scrollTop -= page.getBoundingClientRect().bottom - next.getBoundingClientRect().bottom + 6; }""",
        FIRST + 39,  # its lower edge is 6 px under that of the text; where the text only fades, the last line counts
    )
    page.wait_for_timeout(STILL)
    assert alone.said("view")[-1]["last"] == FIRST + 38, "the last line but one is the last on the screen"
    assert has(page, "ask") and not has(page, "cards") and "Milestone One is over" not in wall(page)
    scroll_to(page, FIRST + 39)
    page.wait_for_selector('.wall button[data-press="cards"]')


def test_the_next_the_last_and_then_the_end(alone, near_the_end):
    page = near_the_end(*NIGHT)
    page.wait_for_selector(".keep")
    seen = []
    for press in ("remembered", "forgot", "remembered"):
        seen.append((question(page), wall(page).removesuffix(" Show it"), behind(page)))
        tap(page, "show")
        tap(page, press)
    page.wait_for_selector(".phone.the-end")
    assert head(page) == "You reached Milestone One." and buttons(page) == ["leave", "read", "restart", "share_kept", "ask", "shelf"]
    sentences = ["You reached Milestone One. Three small cards, so that it stays with you.", "And the next one.", "And the last one for today."]
    assert seen == [(ASKS[0], sentences[0], 2), (ASKS[1], sentences[1], 1), (ASKS[2], sentences[2], 0)]
    counts(page, alone, ("remembered", NIGHT[0]["number"]), ("forgot", NIGHT[1]["number"]), ("remembered", NIGHT[2]["number"]))
    tap(page, "leave")
    page.wait_for_selector(".tabs")
    assert page.locator(".tabs .due").count() == 0, "nothing is left for today"


@pytest.mark.parametrize(("many", "says"), [(1, "One small card"), (2, "Two small cards")])
def test_the_sentence_goes_by_how_many_there_are(near_the_end, many, says):
    page = near_the_end(*NIGHT[:many])
    page.wait_for_selector(".keep")
    assert says in wall(page) and behind(page) == many - 1


def test_the_arrow_leads_to_the_end_and_the_cards_are_not_lost(alone, near_the_end):
    page = near_the_end(*NIGHT)
    tap(page, "show")
    tap(page, "front")
    assert question(page) == ASKS[0], "from the other side the arrow turns it back"
    tap(page, "back_to_it")
    page.wait_for_selector(".phone.the-end")
    assert head(page) == "You reached Milestone One." and alone.counted == []
    tap(page, "leave")
    page.wait_for_selector(".tabs .due")
    tap(page, "cards")
    page.wait_for_selector(".keep")
    assert question(page) == ASKS[0] and "You reached Milestone One." in wall(page), "they did not come back: they are still those of the night"
    assert not page.locator(".tabs").count()


@pytest.mark.parametrize("cards", [[], [OWN], NIGHT])
def test_without_new_cards_of_the_night_the_end_is_as_it_was(alone, near_the_end, cards):
    """None at all; what she asked, which comes on another day; the cards of a night that she has heard before."""
    alone.hold(*cards)
    page = near_the_end(line=LAST)
    page.wait_for_selector(".phone.the-end")
    page.wait_for_selector(".wall [data-press=shelf]")
    assert buttons(page) == ["leave", "read", "restart", *(["share_kept"] if cards else []), "ask", "shelf", *(["cards"] if cards else [])]
    assert head(page) == "You reached Milestone One." and page.locator(".asks .answer").inner_text() == NO_MORE
    page.wait_for_timeout(300)
    assert page.locator(".keep").count() == 0


def test_when_the_server_says_nothing_the_end_comes_all_the_same_and_the_cards_when_they_can(alone, near_the_end):
    alone.silent.add("cards")
    page = near_the_end(*NIGHT)
    wait_for(page, lambda: alone.said("cards"))
    assert page.locator(".now").count() == 1, "what was said last stands there for a moment"
    page.wait_for_selector(".phone.the-end", timeout=2000)
    alone.silent.clear()
    page.wait_for_selector(".keep", timeout=8000)


def test_who_has_pressed_something_at_the_end_is_not_taken_away_from_it(alone, near_the_end):
    alone.silent.add("cards")
    page = near_the_end(*NIGHT)
    page.wait_for_selector(".phone.the-end", timeout=3000)
    tap(page, "ask")
    alone.silent.clear()
    alone.you = {**alone.you, "place": "ended"}
    alone.say(alone.cards_message())
    page.wait_for_timeout(300)
    assert page.locator(".keep").count() == 0


def test_a_press_that_was_meant_for_the_book_does_nothing_when_the_book_is_over(alone, near_the_end):
    alone.silent.add("cards")
    page = near_the_end(*NIGHT)
    wait_for(page, lambda: alone.said("cards"))
    page.locator('button[data-press="pause"]').click()
    page.wait_for_selector(".phone.the-end")
    assert heard_of(alone, "pause") == [] and alone.you["place"] == "ended"


@pytest.fixture
def the_end_of_the_text(alone, opens):
    def begin(*cards):
        alone.read(a_night(lines=60), None)
        alone.be("en", line=FIRST + 40, way="eye", furthest=FIRST + 46).gives = list(cards)
        page = opens()
        tap(page, "go_on")
        page.wait_for_selector(".page")
        settle(page)
        page.wait_for_timeout(STILL)
        assert not has(page, "cards")
        scroll_to(page, FIRST + 49)
        return page

    return begin


def test_by_eye_the_end_stays_under_the_text_and_leads_to_the_cards_and_back(alone, the_end_of_the_text):
    page = the_end_of_the_text(*NIGHT)
    page.wait_for_selector('.wall button[data-press="cards"]')
    page.wait_for_selector(".wall [data-press=shelf]")
    assert wall(page) == f"You reached Milestone One. {NO_MORE} Share what you kept Ask the book The whole shelf See the cards"
    assert "is over" not in page.locator(".end").inner_text()
    stood = page.evaluate("document.querySelector('.page').scrollTop")
    tap(page, "cards")
    page.wait_for_selector(".keep")
    assert question(page) == ASKS[0] and "Three small cards" in wall(page)
    tap(page, "back_to_it")
    page.wait_for_selector(".page")
    assert abs(page.evaluate("document.querySelector('.page').scrollTop") - stood) < 3 and has(page, "cards")
    tap(page, "cards")
    for _ in NIGHT:
        tap(page, "show")
        tap(page, "remembered")
    page.wait_for_selector(".page")
    page.wait_for_function("() => !document.querySelector('.wall button[data-press=\"cards\"]')")
    assert wall(page) == f"You reached Milestone One. {NO_MORE} Share what you kept Ask the book The whole shelf", "nothing more for today: what she kept stays"
    assert alone.you["place"] == "text" and heard_of(alone, "leave", "ended") == []


def test_by_eye_without_cards_the_end_is_as_it_was(alone, the_end_of_the_text):
    page = the_end_of_the_text()
    page.wait_for_selector(".wall h1")
    assert wall(page) == f"You reached Milestone One. {NO_MORE} Ask the book The whole shelf" and page.locator(".wall .progress").count() == 0


def test_back_at_the_beginning_nothing_says_that_the_night_is_over(the_end_of_the_text):
    page = the_end_of_the_text(*NIGHT)
    page.wait_for_selector('.wall button[data-press="cards"]')
    page.evaluate("document.querySelector('.page').scrollTop = 1e6")
    tap(page, "restart")
    page.wait_for_timeout(100)
    assert "is over" not in wall(page) and has(page, "ask")
