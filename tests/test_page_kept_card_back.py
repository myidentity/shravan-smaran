""" "Send it" on a card's back, at both addresses: the headline, the book's sentence and the bare address of the app, as plain words. Only on a card of the book, and only where this
phone has a way to send."""

import pytest

from tests import page_alone_screens, page_cards_screens
from tests.page_alone_browser import alone, browser, opens, tap  # noqa: F401
from tests.page_browser import opener
from tests.page_cards_server import NIGHT, OWN, HasCards
from tests.page_club_screens import of_the_club, stands
from tests.page_kept_browser import CLOSES, NO_SHEET, REFUSES_ALL, TAKES, handed, presses
from tests.page_letters_server import LettersServer
from tests.page_server import LINK
from tests.test_page_kept_wall import CLUB, FRIEND, LETTER, everything_else

pytestmark = pytest.mark.browser
CODES = pytest.mark.parametrize("code", ["en", "kn"])


def the_back(page):
    tap(page, "show")
    page.wait_for_selector(".keep.turned")
    page.wait_for_timeout(100)


@CODES
def test_a_card_of_the_night_is_sent_from_its_back_as_plain_words(alone, opens, code):  # noqa: F811
    alone.read(page_alone_screens.a_book())
    alone.be(code, line=alone.last).hold(NIGHT[0])
    page = opens(script=TAKES, locale=f"{code}-IN", wait="[data-press=cards]")
    tap(page, "cards")
    page.wait_for_selector(".keep")
    assert "send_card" not in presses(page), "only on its back"
    the_back(page)
    page.evaluate("history.replaceState(null, '', '/?from=zibbledorf#of-the-club')")
    assert page.locator("[data-press=send_card]").inner_text() == {"en": "Send it", "kn": "ಕಳುಹಿಸಿ"}[code]
    tap(page, "send_card")
    given = handed(page)
    assert given["keys"] == ["text"] and given["tap"] and given["text"] == f"{NIGHT[0]['title'][code]}\n{NIGHT[0]['quote'][code]}\n{alone.address}"
    assert "remembered" in presses(page), "the card stays where it was"


def test_by_the_end_of_the_night_it_stands_on_the_back_too_and_not_on_the_question(alone, opens):  # noqa: F811
    then = page_cards_screens.tonight(alone, "en")
    page = opens(script=TAKES)
    then(page)
    assert "say" in presses(page) and "send_card" not in presses(page)
    the_back(page)
    assert "send_card" in presses(page)


def test_a_card_of_her_own_question_is_never_sent(alone, opens):  # noqa: F811
    alone.read(page_alone_screens.a_book())
    alone.be(line=alone.last).hold(OWN, NIGHT[0])
    page = opens(script=TAKES, wait="[data-press=cards]")
    tap(page, "cards")
    page.wait_for_selector(".keep")
    the_back(page)
    assert "Bayo" in page.locator(".keep").inner_text() and "remembered" in presses(page)
    assert "send_card" not in presses(page) and "send_kept" not in presses(page)
    tap(page, "remembered")
    page.wait_for_selector(".keep:not(.turned)")
    the_back(page)
    assert "send_card" in presses(page), "the next one is the book's"


def test_without_a_sheet_there_is_no_press_on_a_cards_back(alone, opens):  # noqa: F811
    alone.read(page_alone_screens.a_book())
    alone.be(line=alone.last).hold(NIGHT[0])
    page = opens(script=NO_SHEET, wait="[data-press=cards]")
    tap(page, "cards")
    page.wait_for_selector(".keep")
    the_back(page)
    assert "send_card" not in presses(page) and "remembered" in presses(page)


class WithCards(LettersServer):
    """Its letters and its cards are told by functions of one name."""

    def _as_told(self, one, *code):
        return super()._as_told(one, *code) if code else HasCards._as_told(self, one)


@pytest.fixture
def of_a_club(browser, tmp_path):  # noqa: F811
    """of_a_club(script) opens the club's page: a club with a name, a friend in it, a letter of theirs, and one card of the book's and one of her own."""
    server, contexts = WithCards(tmp_path), []

    def make(script):
        stands(server, "en", [of_the_club(2, "finished", name=FRIEND)], mine="finished", hour=None, kind="letters")
        server.name = CLUB
        server.has(2, LETTER, "en", name=FRIEND)
        server.hold(NIGHT[0], OWN)
        real = browser.new_context

        def with_script(**more):
            context = real(**more)
            context.add_init_script(script)
            return context

        browser.new_context = with_script
        try:
            return server, opener(browser, server, contexts)(wait="main.our-club")
        finally:
            browser.new_context = real

    yield make
    problems = [problem for context in contexts for page in context.pages for problem in page.problems]
    for context in contexts:
        context.close()
    server.stop()
    assert problems == []


def test_a_cards_back_that_is_opened_at_the_clubs_address_sends_neither_the_club_nor_its_key(of_a_club):
    server, page = of_a_club(TAKES)
    assert f"/c/{LINK}" in page.url
    tap(page, "cards")
    page.wait_for_selector(".keep")
    the_back(page)
    tap(page, "send_card")
    given = handed(page)
    assert given["text"] == f"{NIGHT[0]['title']['en']}\n{NIGHT[0]['quote']['en']}\n{server.address}" and given["keys"] == ["text"]
    assert everything_else(given["text"]) == []


def test_after_a_refusal_the_press_on_a_cards_back_is_not_offered_again(alone, opens):  # noqa: F811
    alone.read(page_alone_screens.a_book())
    alone.be(line=alone.last).hold(NIGHT[0])
    page = opens(script=REFUSES_ALL, wait="[data-press=cards]")
    tap(page, "cards")
    page.wait_for_selector(".keep")
    the_back(page)
    tap(page, "send_card")
    page.wait_for_timeout(100)
    assert "send_card" not in presses(page) and "remembered" in presses(page), "it goes at once: a press that does nothing is not left standing"
    tap(page, "front")
    the_back(page)
    assert "send_card" not in presses(page) and "remembered" in presses(page)


def test_when_she_closes_the_sheet_the_press_stays(alone, opens):  # noqa: F811
    alone.read(page_alone_screens.a_book())
    alone.be(line=alone.last).hold(NIGHT[0])
    page = opens(script=CLOSES, wait="[data-press=cards]")
    tap(page, "cards")
    page.wait_for_selector(".keep")
    the_back(page)
    tap(page, "send_card")
    tap(page, "front")
    the_back(page)
    assert "send_card" in presses(page)
