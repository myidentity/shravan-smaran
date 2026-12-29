"""Where somebody may be with a language that is offered beside English and Kannada, over real web sockets: at `/` once it is offered, in a club, on the page of clubs and at the open evening only once it is let
in there. And that it takes nothing from anybody else, whatever of it is missing."""

import json
import re

import pytest

from book.night import text_file
from tests.made_cards import CARDS
from tests.made_hindi import opened, with_hindi
from tests.made_night import CALLED, FIRST, LAST, LINES, TWO_FIRST
from tests.made_second import SECOND_FIRST, two_books_in
from tests.server_visitor import Visitor
from tests.server_web import running

pytestmark = pytest.mark.asyncio
BOTH, ALL = ["en", "kn"], ["en", "hi", "kn"]
ON = {"languages": "en,kn,hi"}
SECOND = "hungry_stones"


@pytest.fixture
def files(tmp_path):
    book = two_books_in(tmp_path)
    return book, with_hindi(tmp_path, book)


@pytest.fixture
def books(files):
    """As a server opens them that offers Hindi."""
    return opened(*files)


async def status_of(server, address):
    async with server.http.get(server.address + address) as answer:
        return answer.status


async def tag_of(server, address):
    """{what stands in the first tag of the page at this address: its codes}."""
    async with server.http.get(server.address + address) as answer:
        tag = re.search(r"<html[^>]*>", await answer.text())
        return {name: codes.split(",") for name, codes in re.findall(r'data-(languages|clubs|talks|evenings)="([^"]*)"', tag[0])}


def with_a_tag(server, tmp_path):
    for name in ("alone", "club", "together"):
        (tmp_path / "page" / f"{name}.html").write_text('<!doctype html>\n<html lang="en">\n<title>-</title>', encoding="utf-8")


# As it is without the option


async def test_without_the_option_nobody_is_offered_it_and_the_server_refuses_it_everywhere(tmp_path, files):
    book, words = files
    async with running(tmp_path, opened(book, words, offered=("en", "kn"))) as server:
        page = await server.alone()
        await page.hello()
        assert page.state["languages"] == BOTH and (await page.press("begin", code="hi", way="ear"))["t"] == "sorry"
        reader = await server.reader(language="kn")
        await reader.press("leave")
        assert (await reader.press("language", code="hi"))["t"] == "sorry" and reader.you["language"] == "kn"
        guest = await server.browser()
        await guest.hello()
        assert guest.state["languages"]["ready"] == BOTH and (await guest.press("language", code="hi"))["t"] == "sorry"
        for address in ("/night/hi.json", "/night/2/hi.json", "/sound/hi.m4a", f"/book/{SECOND}/night/1/hi.json", "/evening/hi.json", "/shelf/hi.json", "/card-sound/hi/1/front.m4a"):
            assert await status_of(server, address) == 404, address
        with_a_tag(server, tmp_path)
        for address in ("/", "/club", f"/c/{server.link}", "/c/nobody-has-this"):
            assert await tag_of(server, address) == {"languages": BOTH, "clubs": BOTH, "talks": BOTH, "evenings": BOTH}


# Alone


async def test_with_it_somebody_alone_begins_in_it_and_reads_both_milestones_and_the_second_book(tmp_path, books):
    async with running(tmp_path, books, **ON) as server:
        page = await server.reader(way="eye", language="hi")
        assert page.state["languages"] == ALL and page.you["language"] == "hi" and page.numbers == (FIRST, FIRST - 1)
        await page.press("read_far", first=FIRST, last=LAST)
        assert [night["called"] for night in page.state["nights"]] == [None, CALLED["hi"]]
        assert (await page.press("go_on", way="eye", night=2))["t"] == "ok" and page.you["line"] == TWO_FIRST
        assert (await page.press("go_on", way="eye", book=SECOND))["t"] == "ok" and page.you["line"] == SECOND_FIRST
        for address in ("/night/hi.json", "/night/2/hi.json", "/sound/hi.m4a", f"/book/{SECOND}/sound/1/hi.m4a", "/card-sound/hi/1/front.m4a"):
            assert await status_of(server, address) == 200, address


async def test_the_cards_come_in_it_and_are_the_same_three(tmp_path, books):
    async with running(tmp_path, books, **ON) as server:
        page = await server.reader(way="eye", language="hi")
        await page.press("read_far", first=FIRST, last=LAST)
        await page.press("cards")
        cards = (await _told(page, "cards"))["cards"]
        assert [card["question"] for card in cards] == [CARDS[k]["question"]["hi"] for k in (0, 2, 3)] and [card["quote"] for card in cards] == [LINES["hi"][line] for line in (5, 9, 12)]
        await page.press("leave")
        await page.press("language", code="en")
        assert (await page.press("cards"))["t"] == "ok"
        assert [card["number"] for card in (await _told(page, "cards"))["cards"]] == [card["number"] for card in cards], "in English they are the same rows, given once"


async def _told(page, t):
    return next(message for message in reversed(page.told) if message["t"] == t)


async def test_who_changes_to_it_inside_what_lacks_it_keeps_her_place_for_the_other_language(tmp_path, files):
    book, words = files
    text_file("hi", book.folder, 2).unlink()
    text_file("hi", book.beside[0].folder, 1).unlink()
    async with running(tmp_path, opened(book, words), **ON) as server:
        page = await server.reader(way="eye", language="en")
        await page.press("read_far", first=FIRST, last=LAST)
        await page.press("go_on", way="eye", night=2)
        await page.view(TWO_FIRST, TWO_FIRST + 2)
        await page.press("leave")
        there = page.you
        await page.press("language", code="hi")
        assert [night["number"] for night in page.state["nights"]] == [1] and page.you["line"] == LAST and [one["id"] for one in page.state["books"]] == ["shyamchi_aai"]
        assert (await page.press("open_book", book=SECOND))["t"] == "sorry" and (await page.press("go_on", way="eye", night=2))["t"] == "sorry"
        for address in ("/night/2/hi.json", f"/book/{SECOND}/night/1/hi.json"):
            assert await status_of(server, address) == 404, address
        await page.press("language", code="en")
        assert page.you == there and [night["number"] for night in page.state["nights"]] == [1, 2] and len(page.state["books"]) == 2


# In a club, on the page of clubs, at the open evening


async def test_it_is_refused_in_a_club_and_at_the_open_evening_until_it_is_let_in_there(tmp_path, books):
    async with running(tmp_path, books, **ON) as server:
        with_a_tag(server, tmp_path)
        assert await tag_of(server, "/") == {"languages": ALL, "clubs": BOTH, "talks": BOTH, "evenings": BOTH}
        assert (await tag_of(server, "/club"))["languages"] == (await tag_of(server, f"/c/{server.link}"))["languages"] == BOTH
        guest = await server.browser()
        await guest.hello()
        assert guest.state["languages"]["ready"] == BOTH and (await guest.press("language", code="hi"))["t"] == "sorry"
        visit = await _visitor(server)
        await visit.hello()
        assert visit.state["languages"] == BOTH and list(visit.state["shelf"]["examples"]) == BOTH
        assert (await visit.press("join_now", code="hi"))["t"] == "sorry"
        club = {"name": "Us", "kind": "letters", "her": {"name": "Meera", "colour": 1}, "friends": [], "hour": None, "open": False, "about": None}
        assert (await visit.press("start_club", code="hi", **club))["t"] == "sorry"


@pytest.mark.parametrize(("place", "ways"), [("clubs", ["letters"]), ("talks", ["together", "apart"])])
async def test_each_place_lets_it_in_by_its_own_option(tmp_path, books, place, ways):
    async with running(tmp_path, books, **ON, **{f"languages_of_{place}": "en,kn,hi"}) as server:
        for way in ("letters", "together", "apart"):
            visit = await _visitor(server)
            await visit.hello()
            club = {"name": f"Us {way}", "kind": way, "her": {"name": "Meera", "colour": 1}, "friends": [], "hour": None, "open": False, "about": None}
            assert (await visit.press("start_club", code="hi", **club))["t"] == ("ok" if way in ways else "sorry"), way


async def test_at_the_open_evening_too(tmp_path, books):
    async with running(tmp_path, books, **ON, languages_of_evenings="en,kn,hi") as server:
        visit = await (await _visitor(server)).join("hi")
        assert visit.state["you"]["language"] == "hi" and visit.state["languages"]["ready"] == ALL


async def test_who_reads_it_at_home_is_spoken_to_in_english_in_her_club(tmp_path, books):
    async with running(tmp_path, books, **ON) as server:
        guest = await server.guest("kn", name="Meera")
        home = await server.alone(like=guest)
        await home.hello()
        assert (await home.press("language", code="hi"))["t"] == "ok" and home.you["language"] == "hi"
        back = await server.browser(like=guest)
        await back.hello()
        assert back.state["you"]["language"] == "en" and back.state["languages"]["ready"] == BOTH
        assert (await back.press("language", code="kn"))["t"] == "ok"


async def _visitor(server):
    server.pages += 1
    return Visitor(await server.http.ws_connect(f"{server.address}/ws"), None, f"page-{server.pages}")


async def test_what_is_offered_is_said_before_the_line_is_open_and_in_no_other_page_of_files(tmp_path, books):
    async with running(tmp_path, books, **ON) as server:
        async with server.http.get(server.address + "/night/hi.json") as answer:
            told = json.loads(await answer.text())
        assert told["language"] == "hi" and told["lines"] == {str(number): LINES["hi"][number] for number in range(FIRST, LAST + 1)}
