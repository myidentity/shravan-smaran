"""What she kept from the night, through the real page and the real server: she reads to its end by eye, and from there it goes to the picture, what she changes on it, and to somebody
she knows; back at the end, and from the first screen the same picture as she left it. Alone and in a club that writes, in both languages, every step pressed and the page never loaded
again."""

import pytest

from tests.made_night import LAST
from tests.page_alone_browser import scroll_to, seen, tap
from tests.page_browser import browser  # noqa: F401
from tests.page_kept_browser import PAINTS, TAKES, handed, holds, on_it
from tests.phone import words_in
from tests.test_walk_alone import Alone
from tests.test_walk_letters import STARTS

pytestmark = pytest.mark.browser
CLUB, ASHA, MEERA = "Sunday readers", "Asha", "Quillan"
ANOTHER = {"en": "Asha of the hill", "kn": "ಬೆಟ್ಟದ ಆಶಾ"}


@pytest.fixture(params=["en", "kn"])
def alone(request, tmp_path, one_night, browser):  # noqa: F811
    with Alone(tmp_path, one_night, browser, request.param) as app:
        app.context.add_init_script(PAINTS + TAKES)
        yield app


def comes_from_a_club_that_writes(app, page):
    """She has started one on this phone, with a friend in it, and goes from its page to her own book."""
    page.goto(f"{app.running.address}/club")
    wanted = {"code": app.code, "kind": "letters", "name": CLUB, "her": {"name": ASHA, "colour": 0}, "friends": [{"name": MEERA, "colour": 1}], "hour": None}
    secret, link = page.evaluate(STARTS, [f"{app.running.address.replace('http', 'ws')}/ws", wanted])
    page.evaluate("([link, secret]) => { for (const place of [link, '/']) localStorage.setItem(`club:${place}`, JSON.stringify({ secret })); }", [link, secret])
    page.goto(f"{app.running.address}/c/{link}")
    with page.expect_navigation():
        tap(page, "read_on")
    tap(page, "read")  # it has been opened by ear
    return link


def reads_to_the_end(page, is_open=False):
    if not is_open:
        tap(page, "begin", "eye")
    page.wait_for_selector(".page")
    page.wait_for_timeout(1300)
    while seen(page)[-1] < LAST:
        scroll_to(page, seen(page)[-1])
        page.wait_for_timeout(1300)
    page.wait_for_selector(".wall [data-press=share_kept]")


def the_picture(page):
    tap(page, "share_kept")
    page.wait_for_selector(".picture img")
    page.wait_for_timeout(100)
    return on_it(page)


@pytest.mark.parametrize("club", [False, True], ids=["alone", "in-a-club-that-writes"])
def test_from_the_nights_end_to_somebody_she_knows_and_back(alone, club):
    page, words = alone.open(), words_in(alone.code)
    link = comes_from_a_club_that_writes(alone, page) if club else "/c/"
    loaded = []
    page.on("domcontentloaded", lambda page: loaded.append(page.url))
    reads_to_the_end(page, is_open=club)
    at_the_end = seen(page)
    lines, given = alone.night.lines(alone.code), alone.night.cards()
    titles = [card.title[alone.code] for card in given]

    # The picture, as the server tells it: every card of the night, and the name of her own row.
    first = " ".join(the_picture(page))
    for card in given:
        assert f"{card.title[alone.code]} {lines[card.line]}" in first
    assert first.endswith(ASHA if club else words["app"])
    alone.is_hers(page)

    # She takes one away, and writes another name.
    tap(page, "change_kept")
    page.wait_for_selector(".to-choose")
    page.wait_for_timeout(850)
    page.locator("[data-press=choose_card]").nth(1).click()
    assert page.locator("input").input_value() == (ASHA if club else "")
    page.locator("input").fill(ANOTHER[alone.code])
    page.locator(".main[data-press=change_done]").click()
    page.wait_for_selector(".picture img")
    page.wait_for_timeout(100)
    hers = on_it(page)
    assert titles[0] in " ".join(hers) and titles[1] not in " ".join(hers) and hers[-1] == ANOTHER[alone.code]
    alone.is_hers(page)

    # She sends it: the picture that stands there, one sentence, and the bare address.
    tap(page, "send_kept")
    page.wait_for_selector("[data-press=to_the_book]")
    sent, sentence = handed(page), words["kept"]["sentence"].format(night=words["alone"]["nights"][0], book=words["alone"]["book"])
    assert sent["same"] and sent["tap"] and sent["keys"] == ["files", "text"] and sent["text"] == f"{sentence}\n{alone.running.address}"
    for never in (CLUB, MEERA, link):
        assert never not in sent["text"] and never not in " ".join(hers)

    # The arrow, and she is back at the end, where she was.
    tap(page, "leave_kept")
    page.wait_for_selector(".page")
    page.wait_for_selector(".wall [data-press=share_kept]")
    assert seen(page) == at_the_end
    tap(page, "leave")
    page.wait_for_selector(".tabs [data-press=book]")
    page.evaluate("window.painted.length = 0")
    assert the_picture(page) == hers and page.evaluate("window.handed.length") == 1, "the same as she left it"
    tap(page, "leave_kept")
    page.wait_for_selector(".tabs [data-press=book]")
    kept = holds(page)
    assert (kept["chosen"], kept["signed"]) == ({"1": [given[0].number, *(card.number for card in given[2:])]}, ANOTHER[alone.code])
    assert loaded == [], "never loaded again"
    assert not [line for line in alone.log.lines if ANOTHER[alone.code] in line or titles[0] in line], "nobody's words in a log"
