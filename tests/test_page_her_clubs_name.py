"""Her club's name on the first screen of the book and at both of its ends, which leads back to it. The server says nothing of a club at `/`: the phone knows the name from the club's own page, and shows it to nobody but
whoever is in that club."""

import json

import pytest

from tests.page_alone_browser import alone, browser, has, opens, tap  # noqa: F401
from tests.page_cards_server import NIGHT
from tests.page_goes_on_screens import stands, the_end
from tests.page_second_book import FIRST_BOOK, SECOND_BOOK
from tests.page_server import FIRST
from tests.phone import words_in

pytestmark = pytest.mark.browser
NAME = "Sunday readers"
HERS = "button[data-press=to_her_club]"


def of_a_club(way="apart", name=NAME, secret="s3cret", ours=None):
    """What the club's page keeps on the phone. At `/` this phone holds `s3cret`."""
    kept = {"secret": secret, "way": way, "name": name, "wrote": False} | ({"ours": ours} if ours else {})
    return f"localStorage.setItem('club:abc', {json.dumps(json.dumps(kept))}); localStorage.setItem('last-club', 'abc');"


def its_name(page):
    return page.locator(HERS).inner_text() if has(page, "to_her_club") else None


@pytest.mark.parametrize("way", ["apart", "letters", "together"])
@pytest.mark.parametrize("where", ["not begun", "in the middle", "finished"])
def test_on_the_first_screen_whatever_kind_of_club_it_is(alone, opens, way, where):  # noqa: F811
    alone.be(**{"not begun": {"line": FIRST, "furthest": FIRST - 1}, "in the middle": {"line": FIRST + 5}, "finished": {"line": alone.last}}[where])
    page = opens(script=of_a_club(way))
    assert its_name(page) == f"To {NAME}"
    assert NAME not in json.dumps(alone.heard) and "club" not in json.dumps(alone.state()).replace("club_light", "")
    tap(page, "to_her_club")
    page.wait_for_url(f"{alone.address}/c/abc")


@pytest.mark.parametrize("way", ["apart", "letters", "together"])
@pytest.mark.parametrize("reads", ["ear", "eye"])
@pytest.mark.parametrize("code", ["en", "kn"])
def test_at_both_ends(alone, opens, way, reads, code):  # noqa: F811
    stands(alone, FIRST_BOOK, code, way=reads, finished=False)
    page = opens(script=of_a_club(way))
    the_end(page, reads)
    assert its_name(page) == words_in(code)["starting"]["to_club"].format(club=NAME)


def test_while_the_book_is_read_nothing_of_a_club_stands_there(alone, opens):  # noqa: F811
    alone.be(line=FIRST + 5)
    page = opens(script=of_a_club())
    tap(page, "go_on")
    page.wait_for_selector("[data-press=pause]")
    assert its_name(page) is None


@pytest.mark.parametrize("script", ["", of_a_club(secret="somebody else's"), of_a_club(name="")], ids=["no club", "the other reader of this phone", "a page of before kept no name"])
def test_nobody_else_sees_it(alone, opens, script):  # noqa: F811
    alone.be(line=FIRST + 5)
    assert its_name(opens(script=script)) is None


def test_not_over_another_book_for_a_club_has_the_first(alone, opens):  # noqa: F811
    alone.be(line=FIRST + 5, book=FIRST_BOOK)
    stands(alone, SECOND_BOOK)
    assert its_name(opens(script=of_a_club())) is None


def test_one_of_the_apps_own_has_its_name_in_the_language_of_the_page(alone, opens):  # noqa: F811
    alone.be("kn", line=FIRST + 5)
    page = opens(script=of_a_club("letters", name="Slow readers", ours="slow"))
    words = words_in("kn")
    assert its_name(page) == words["starting"]["to_club"].format(club=words["clubs"]["ours"]["slow"]["name"])


def test_a_name_is_shown_as_letters(alone, opens):  # noqa: F811
    alone.be(line=FIRST + 5)
    page = opens(script=of_a_club(name="<img src=x onerror=boom()>"))
    assert its_name(page) == "To <img src=x onerror=boom()>" and page.locator("#app img[onerror]").count() == 0


def test_with_cards_today_and_her_club_every_press_of_the_end_stands_there(alone, opens):  # noqa: F811
    alone.hold(*NIGHT)
    stands(alone, FIRST_BOOK, way="eye", finished=False, two=True, cards={})
    page = opens(script=of_a_club("letters"))
    the_end(page, "eye")
    assert page.locator(".wall button").evaluate_all("all => all.map((one) => one.dataset.press)") == ["share_kept", "ask", "cards", "shelf", "to_letters", "to_her_club"]
