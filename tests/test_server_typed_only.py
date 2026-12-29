"""A book that is asked in writing only, in one language (`--only-typed-in hi:hungry_stones`), over real web sockets: her page is told so, a question aloud is refused before anything of a call is made, and one in
writing is taken as ever. And that it touches nobody who has another book open, or reads this one in another language."""

import pytest

from tests.made_hindi import opened, with_hindi
from tests.made_night import FIRST
from tests.made_second import SECOND_FIRST, two_books_in
from tests.server_web import running

pytestmark = pytest.mark.asyncio
FIRST_BOOK, SECOND = "shyamchi_aai", "hungry_stones"
HINDI = {"languages": "en,kn,hi"}
ON = HINDI | {"only_typed_in": f"hi:{SECOND}"}
WAYS = pytest.mark.parametrize("way", ["ear", "eye"])


@pytest.fixture(scope="module")
def books(tmp_path_factory):
    folder = tmp_path_factory.mktemp("books")
    book = two_books_in(folder)
    return opened(book, with_hindi(folder, book))


async def who_reads(server, language, book, way):
    page = await server.reader(way, language)
    assert (await page.press("go_on", way=way, book=book))["t"] == "ok" and page.you["book"] == book
    return page


async def is_asked_aloud(server, page):
    """She presses, is given a pass, and Svaram is sent."""
    asked, given = await page.press("ask"), await page.press("pass", room="own")
    await server.called("send", page.number)
    return (asked["t"], given["t"], page.you["place"]) == ("ok", "pass", "asking")


@WAYS
async def test_there_nothing_of_a_call_is_made_and_what_she_types_is_answered(tmp_path, books, way):
    async with running(tmp_path, books, **ON) as server:
        page = await who_reads(server, "hi", SECOND, way)
        place = page.you["place"]
        assert page.you["typed_only"] is True
        refused = await page.press("ask")
        assert (refused["t"], refused["why"]) == ("sorry", "calls"), "a page from before has an answer to this: the field"
        assert (await page.press("pass", room="own"))["t"] == "sorry"
        assert page.you["place"] == place and page.you["ask"] is None and server.stored("SELECT count(*) FROM asks") == [(0,)] and server.calls.done == []
        if way == "ear":
            await page.press("pause")
        assert (await page.ask_in_writing(1))["kind"] == "answer"
        assert server.stored("SELECT count(*) FROM asks WHERE typed IS NOT NULL") == [(1,)] and server.calls.done == []


@WAYS
@pytest.mark.parametrize(("language", "book"), [("en", SECOND), ("kn", SECOND), ("en", FIRST_BOOK), ("kn", FIRST_BOOK), ("hi", FIRST_BOOK)])
async def test_in_every_other_book_and_language_one_asks_aloud_and_is_told_what_one_was_told_without_it(tmp_path, books, language, book, way):
    told = []
    for number, limits in enumerate((HINDI, ON)):
        (folder := tmp_path / str(number)).mkdir()
        async with running(folder, books, **limits) as server:
            page = await who_reads(server, language, book, way)
            told.append(page.state)
            assert await is_asked_aloud(server, page)
    assert told[0] == told[1] and "typed_only" not in told[1]["you"]


async def test_it_comes_and_goes_with_the_book_that_is_open_and_with_the_language(tmp_path, books):
    async with running(tmp_path, books, **ON) as server:
        page = await who_reads(server, "kn", SECOND, "ear")
        found = ["typed_only" in page.you]
        await page.press("leave")
        for t, what in [("language", {"code": "hi"}), ("open_book", {"book": FIRST_BOOK}), ("open_book", {"book": SECOND}), ("language", {"code": "en"})]:
            assert (await page.press(t, **what))["t"] == "ok"
            found.append("typed_only" in page.you)
        assert found == [False, True, False, True, False]


async def test_whoever_was_asking_aloud_when_the_server_was_started_anew_with_it_is_given_no_pass(tmp_path, books):
    async with running(tmp_path, books, **HINDI) as server:
        page = await who_reads(server, "hi", SECOND, "ear")
        assert await is_asked_aloud(server, page)
    async with running(tmp_path, books, club=(server.link, server.key), **ON) as again:
        back = await again.alone(like=page, word=page.word)
        await back.hello(fresh=False)
        assert back.you["place"] == "asking" and back.you["typed_only"] is True
        refused = await back.press("pass", room="own")
        assert (refused["t"], refused.get("why")) == ("sorry", "calls")


async def test_when_nothing_more_can_be_asked_today_that_is_what_is_said(tmp_path, books):
    async with running(tmp_path, books, **ON) as server:
        page = await who_reads(server, "hi", SECOND, "ear")
        server.written.used_up = "all"
        assert (await page.press("ask"))["why"] == "all"


async def test_where_the_minutes_are_used_up_nobody_is_told_that_talking_is_over_in_a_book_that_has_none(tmp_path, books):
    async with running(tmp_path, books, **ON, minutes_a_day=0.0) as server:
        page = await who_reads(server, "hi", SECOND, "ear")
        assert page.state["over"] == "talk" and (await page.press("ask"))["why"] == "calls"
        await page.press("go_on", way="ear", book=FIRST_BOOK)
        assert page.numbers == (FIRST, FIRST - 1) and SECOND_FIRST > FIRST and (await page.press("ask"))["why"] == "talk"
