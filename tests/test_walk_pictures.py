"""The pictures of the night, through all three parts: the real page, the real server and what answers in writing, with a made-up LiveKit, a made-up
Sarvam and a made-up sound. The lines and the table are the book's own: each of its sixteen changes is seen at its line, by one person alone and in a
club of two who read in two languages, with a stop, a question and "And then?" between. No page is loaded again."""

import json

import pytest

from book.pictures import pictures_file
from tests.made_call import LIBRARY
from tests.page_alone_browser import tap
from tests.page_browser import FONTS, _font, browser, wait_for  # noqa: F401
from tests.phone import of_night, words_in
from tests.real_night import PART, the_books_night
from tests.test_walk_alone import TYPED, WATCH_BOOK, Alone
from tests.test_walk_cards import GUEST, Together

pytestmark = pytest.mark.browser

WATCH = """
  window.seen = [];
  setInterval(() => {
    const line = Number(document.querySelector(".sheet p.now")?.dataset.key ?? 0);
    const comes = document.querySelector(".moment .pic.in")?.dataset.key.slice(-7, -5) ?? null;
    if (line) seen.push({ line, comes });
  }, 40);
"""
SHOWN = "document.querySelector('.moment .pic.in')?.dataset.key.slice(-7, -5) ?? null"


@pytest.fixture(scope="module")
def night(tmp_path_factory):
    return the_books_night(tmp_path_factory.mktemp("book"))


@pytest.fixture(scope="module")
def table(night):
    """{line: name}, the sixteen rows."""
    rows = dict(map(tuple, json.loads(pictures_file(PART, night.folder).read_text(encoding="utf-8"))["by_ear"]))
    assert len(rows) == 16
    return rows


def moment_of(table, line):
    return table[max(at for at in table if at <= line)]


def each_came_at_its_line_and_none_before(seen, table, begun=None):
    """`begun`: the first line that this page read; the rows before it were never its own."""
    early = [one for one in seen if one["comes"] not in (None, moment_of(table, one["line"]))]
    assert early == [], "a picture of another moment stood under her line"
    came = {one["line"]: one["comes"] for one in seen if one["comes"]}
    missing = {line: name for line, name in table.items() if line >= (begun or 0) and came.get(line) != name}
    assert missing == {}, "these did not come at their line"


@pytest.fixture(params=["en", "kn"])
def alone(request, tmp_path, night, browser):  # noqa: F811
    with Alone(tmp_path, night, browser, request.param) as app:
        yield app


def test_alone_each_of_the_sixteen_comes_at_its_line_with_a_stop_and_a_question_between(alone, table):
    page = alone.context.new_page()
    page.on("pageerror", lambda problem: alone.problems.append(str(problem)))
    page.add_init_script(WATCH_BOOK + WATCH)
    page.set_default_timeout(6000)
    page.goto(alone.running.address)
    tap(page, "begin", "ear")
    wait_for(page, lambda: alone.her and alone.her["line"] >= 262, seconds=15)

    tap(page, "pause")
    wait_for(page, lambda: alone.her["place"] == "paused")
    page.wait_for_timeout(1200)  # the fade is over
    stopped_at = alone.her["line"]
    assert page.evaluate(SHOWN) == moment_of(table, stopped_at), "a stop keeps the picture of her line"

    tap(page, "ask")
    tap(page, "type")
    page.locator("textarea").fill(TYPED)
    tap(page, "send")
    page.wait_for_selector(".answer")
    assert alone.her["line"] == stopped_at and page.evaluate(SHOWN) == moment_of(table, stopped_at), "a question and its answer too"
    alone.is_hers(page)

    tap(page, "go_on")
    wait_for(page, lambda: alone.her["furthest"] == alone.night.last, seconds=50)
    page.locator("#app").get_by_text(of_night(words_in(alone.code)["cards"]["finished_night"], words_in(alone.code))).wait_for()  # the evening's cards come first, on the bench
    page.wait_for_timeout(850)
    page.get_by_role("button", name=words_in(alone.code)["alone"]["label"]["back"]).click()
    page.locator("#app").get_by_text(of_night(words_in(alone.code)["alone"]["the_end"][0], words_in(alone.code))).wait_for()
    assert page.evaluate(SHOWN) == moment_of(table, alone.night.last), "the end is the sheet with the last picture"
    each_came_at_its_line_and_none_before(page.evaluate("seen"), table)


@pytest.fixture(params=["en", "kn"])
def together(request, tmp_path, night, browser, capsys):  # noqa: F811
    club = Together(tmp_path, night, browser, request.param, capsys)
    for phone in (club.host, club.friend):
        phone.page.add_init_script(WATCH)
    yield club
    club.close()


def test_in_a_club_each_sees_the_picture_of_their_own_line_also_the_one_who_is_behind(together, table):
    host, friend = together.host, together.friend
    host.open(together.own)
    host.tap("come_in")
    friend.open(together.link)
    friend.comes_to_the_door(GUEST)
    friend.tap("come_in")
    host.sees(GUEST)
    host.tap("start_book")
    friend.wait_until(lambda: friend.place() == "reading" and friend.state()["you"]["line"] >= 262, 20, "the book has begun for both")

    friend.tap("label.stop_for_me")
    friend.wait_until(lambda: friend.place() == "paused", why="the other stops, just for themselves")
    behind = friend.state()["you"]["line"]
    host.wait_until(lambda: moment_of(table, host.state()["you"]["line"]) != moment_of(table, behind), 20, "the first reads on, into another moment")
    host.page.wait_for_timeout(1200)
    assert friend.ask_js(f"() => {SHOWN}") == moment_of(table, behind), "who is behind keeps the picture of their own line"
    assert host.ask_js(f"() => {SHOWN}") == moment_of(table, host.state()["you"]["line"])
    together.clean()

    friend.tap("and_then")
    friend.wait_until(lambda: friend.place() == "reading", why="And then?")
    host.wait_until(lambda: host.place() == "ended", 60, "the night's end")
    each_came_at_its_line_and_none_before(host.ask_js("() => seen"), table)
    friend.wait_until(lambda: friend.place() == "ended", 30, "the other's end")
    each_came_at_its_line_and_none_before(friend.ask_js("() => seen"), table)
    together.clean()
