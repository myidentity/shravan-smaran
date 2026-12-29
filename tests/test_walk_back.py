"""Coming back, through the real page and the real server: she reads the night to its end by eye, comes to the first screen of whoever has finished, says when the book suits her, changes the
picture of what she kept and sends it, and stands there again on the next day. Alone and in a club that writes, in both languages, in a book of two nights of which she reads the first (into the second leads `test_walk_night_two.py`; where nothing more waits nobody is asked for an hour), every step pressed and the page never loaded again: the server's clock and the phone's turn together."""

import json
import sqlite3

import pytest

from tests.made_night import FIRST, LAST
from tests.page_alone_browser import everything, seen, tap
from tests.page_browser import browser, wait_for  # noqa: F401
from tests.page_kept_browser import PAINTS, TAKES, handed, on_it
from tests.phone import of_night, words_in
from tests.test_page_back_hour import EVERY_WORD_OUT, chosen, greets, held
from tests.test_page_reads_on import CUT
from tests.test_walk_alone import A_DAY, Alone
from tests.test_walk_cards import AtNoon
from tests.test_walk_letters import STARTS

pytestmark = pytest.mark.browser
CLUB, ASHA, MEERA = "Sunday readers", "Asha", "Meera"
HER_CLOCK = "window.ahead = {ahead}; (() => {{ const now = Date.now.bind(Date); Date.now = () => now() + window.ahead; }})();"


@pytest.fixture(params=["en", "kn"])
def alone(request, tmp_path, made_night, browser, monkeypatch):  # noqa: F811
    monkeypatch.setattr("tests.test_walk_alone.Clock", AtNoon)
    with Alone(tmp_path, made_night, browser, request.param) as app:
        app.context.add_init_script(HER_CLOCK.format(ahead=round(app.clock.ahead * 1000)))
        app.context.add_init_script(EVERY_WORD_OUT)
        app.context.add_init_script(PAINTS + TAKES)
        yield app


def one_can(page, press):
    """Whether this is what the moon of Milestone One does."""
    return page.locator(f".nights li:first-child [data-press={press}]").count() == 1


def comes_from_a_club_that_writes(app, page):
    """She has started one on this phone, and its page leads to her own book."""
    page.goto(f"{app.running.address}/club")
    wanted = {"code": app.code, "kind": "letters", "name": CLUB, "her": {"name": ASHA, "colour": 0}, "friends": [{"name": MEERA, "colour": 1}], "hour": None}
    secret, link = page.evaluate(STARTS, [f"{app.running.address.replace('http', 'ws')}/ws", wanted])
    page.evaluate("([link, secret]) => { for (const place of [link, '/']) localStorage.setItem(`club:${place}`, JSON.stringify({ secret })); }", [link, secret])
    page.goto(f"{app.running.address}/c/{link}")
    with page.expect_navigation():
        tap(page, "read_on")
    page.wait_for_selector("[data-press=read]")


def reads_to_the_end(page):
    """And stays there: its last line stands low on her screen, and the next milestone comes under it."""
    page.wait_for_selector(".page [data-line]")
    page.wait_for_timeout(1300)
    for line in range(seen(page)[-1], LAST + 1, 2):
        page.evaluate(CUT, min(line + 1, LAST))
        page.evaluate("document.querySelector('.page').scrollBy(0, 9)")
        page.wait_for_timeout(1300)


def changes_it_and_sends_it(page, app):
    """From the first screen to the picture, one card less and no name on it, to somebody she knows, and back. Returns all that went out."""
    title = app.night.cards()[0].title[app.code]
    tap(page, "share_kept")
    page.wait_for_selector(".picture img")
    assert title in " ".join(on_it(page))
    tap(page, "change_kept")
    page.wait_for_selector(".to-choose")
    page.wait_for_timeout(850)
    page.locator("[data-press=choose_card]").first.click()
    page.locator("input").fill("")
    page.locator(".main[data-press=change_done]").click()
    page.wait_for_selector(".picture img")
    page.wait_for_timeout(100)
    stands = " ".join(on_it(page))
    assert title not in stands and ASHA not in stands
    app.is_hers(page)
    tap(page, "send_kept")
    page.wait_for_selector("[data-press=to_the_book]")
    sent = handed(page)
    assert sent["same"] and sent["text"].endswith(f"\n{app.running.address}")
    app.is_hers(page)
    tap(page, "to_the_book")
    page.wait_for_selector(".phone.home")
    return [stands, sent["text"]]


def in_the_store(app):
    with sqlite3.connect(app.folder / "club.db") as db:
        tables = [name for (name,) in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'")]
        return [str(value) for table in tables for row in db.execute(f"SELECT * FROM {table}") for value in row]


def her_row(app):
    """In a club that writes she is one of its people, with a book of her own."""
    with sqlite3.connect(app.folder / "club.db") as db:
        db.row_factory = sqlite3.Row
        return db.execute("SELECT * FROM people ORDER BY furthest DESC, id LIMIT 1").fetchone()


@pytest.mark.parametrize("club", [False, True], ids=["alone", "in-a-club-that-writes"])
def test_she_finishes_says_when_it_suits_her_sends_what_she_kept_and_comes_back_the_next_day(alone, club):
    page, words = alone.open(), words_in(alone.code)
    back = words["back"]
    its_name = [CLUB] if club else []  # it leads to the letters from every one of her screens
    if club:
        comes_from_a_club_that_writes(alone, page)
    loaded = []
    page.on("domcontentloaded", lambda page: loaded.append(page.url))
    tap(page, "read") if club else tap(page, "begin", "eye")
    reads_to_the_end(page)
    page.wait_for_selector(".goes-over")
    assert page.locator(".goes-over [data-press=to_letters]").count() == club and page.locator(".wall h1").count() == 0
    alone.is_hers(page, *its_name, back["cards_wait"])  # it is her cards that wait, and nobody else

    # The arrow leads to how far she has come.
    tap(page, "leave")
    page.wait_for_selector(".phone.home")
    assert page.locator(".home h1").inner_text() == of_night(back["finished"], words) and chosen(page) == [] and greets(page) is None
    assert one_can(page, "restart") and not one_can(page, "go_on") and page.locator(".main").all_inner_texts() == [of_night(back["go_on_to"], words, 2)]
    alone.is_hers(page, *its_name)
    tap(page, "suits", "sleep")
    first = held(page)
    tap(page, "suits", "dinner")
    assert chosen(page) == ["dinner"] and held(page) == {**first, "which": "dinner"} and greets(page) is None
    sent = changes_it_and_sends_it(page, alone)
    assert chosen(page) == ["dinner"] and greets(page) is None

    # The next day, on the page that has stayed open.
    alone.clock.ahead += A_DAY
    page.evaluate("(more) => { window.ahead += more; }", A_DAY * 1000)
    page.wait_for_selector("[data-key=greets]", timeout=15_000)
    page.wait_for_selector(".tabs [data-press=cards] .due")
    assert greets(page) == f"{back['greets']['dinner']} {back['cards_here']}" and chosen(page) == ["dinner"]
    alone.is_hers(page, *its_name)

    # Once more, and she stops half way.
    tap(page, "restart")
    page.wait_for_selector(".page")
    page.wait_for_timeout(1300)
    assert seen(page)[0] == FIRST and seen(page)[-1] < LAST, "from the beginning, and by eye as she last had it"
    tap(page, "leave")
    page.wait_for_selector(".phone.home")
    wait_for(page, lambda: her_row(alone)["place"] == "door")
    line = her_row(alone)["line"]
    assert her_row(alone)["furthest"] == LAST and one_can(page, "go_on") and not one_can(page, "restart")
    shown = page.locator(".nights li:first-child").inner_text()
    assert words["alone"]["where_were_we"] not in everything(page) and words["alone"]["minutes_left"].split("}")[-1].strip() not in shown
    alone.is_hers(page, *its_name)
    tap(page, "go_on")
    page.wait_for_selector(".page")
    page.wait_for_timeout(300)
    assert seen(page)[0] == line and loaded == [], "she loses no place, and nothing was loaded anew"

    # And nobody was told when it suits her.
    out = page.evaluate("window.out") + in_the_store(alone) + alone.log.lines + sent
    assert not [one for one in sent if back["hours"]["dinner"] in one]
    assert not [one for one in out if any(word in one for word in ("dinner", "suits", '"which"', '"hour"'))]
    assert json.loads(page.evaluate("JSON.stringify(Object.keys(localStorage))"))
