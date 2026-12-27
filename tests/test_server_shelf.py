"""The shelf at its address, on the real server: the books in their order, which of them can be read, and nothing beside what a page shows."""

import json

import pytest

from book.shelf import load_shelf
from tests.server_web import running

async def got(server, address):
    """(status, what came) of an address of the server."""
    async with server.http.get(server.address + address) as answer:
        return answer.status, await answer.json() if answer.status == 200 else None


SHOWN = {"id", "name", "writer", "years", "language", "says", "nights"}


@pytest.mark.parametrize("code", ["en", "kn"])
async def test_a_page_is_told_the_books_and_nothing_that_it_does_not_show(tmp_path, made_night, code):
    async with running(tmp_path, made_night) as server:
        _, told = await got(server, f"/shelf/{code}.json")
        assert [book["id"] for book in told["books"]] == [book.id for book in load_shelf().books]
        assert all(set(book) - {"comes_from"} == SHOWN for book in told["books"]) and set(told) == {"books", "examples", "asks"}
        everything = json.dumps(told, ensure_ascii=False)
        assert not [book.id for book in load_shelf().books if book.moods in everything or book.source["address"] in everything or book.free["address"] in everything]


@pytest.fixture
def with_every_voice(request):
    """Gives a made-up book the voices that its cards of Night One lack, and takes them away again: all tests share it."""
    given = []

    def give(name):
        night = request.getfixturevalue(name)
        for file in night.nights[0].missing(night.ready()):
            file.touch()
            given.append(file)
        return night

    yield give
    for file in given:
        file.unlink()


@pytest.mark.parametrize(("book", "nights"), [("made_night", 2), ("one_night", 1)])
async def test_it_says_of_the_first_book_how_many_nights_are_here_and_of_no_other_that_it_can_be_read(tmp_path, with_every_voice, book, nights):
    async with running(tmp_path, with_every_voice(book)) as server:
        _, told = await got(server, "/shelf/en.json")
        assert [one["nights"] for one in told["books"]] == [nights] + [None] * (len(told["books"]) - 1)


async def test_a_first_book_that_lacks_a_voice_of_a_card_cannot_be_read(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        assert {one["nights"] for one in (await got(server, "/shelf/en.json"))[1]["books"]} == {None}


async def test_it_is_there_in_the_languages_that_can_be_chosen_alone_and_without_a_key_nobody_can_ask_it(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        assert (await got(server, "/shelf/en.json"))[1]["asks"] is False
        for code in ("mr", "xx", "EN"):
            assert (await got(server, f"/shelf/{code}.json"))[0] == 404
