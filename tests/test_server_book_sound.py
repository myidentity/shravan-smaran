"""The sound of a part and its times belong together: the address of the sound carries a word made of its bytes, and only the present one is answered."""

import pytest
from yarl import URL

from tests.made_second import two_books_in
from tests.server_web import running

SECOND = "/book/hungry_stones"
NIGHTS = [("/night/en.json", "/sound/en.m4a", (0, 1)), ("/night/2/en.json", "/sound/2/en.m4a", (0, 2)), (f"{SECOND}/night/1/en.json", f"{SECOND}/sound/1/en.m4a", (1, 1))]


@pytest.fixture(scope="module")
def made_night(tmp_path_factory):
    """Of this file alone: its sound is written over."""
    return two_books_in(tmp_path_factory.mktemp("night"))


@pytest.fixture
async def server(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        yield server


async def told(server, address):
    async with server.http.get(server.address + address) as answer:
        return (await answer.json())["sound"]


async def got(server, address, **headers):
    async with server.http.get(server.address + address, headers=headers) as answer:
        return answer, await answer.read()


def made_anew(made_night, which):
    """The same length in other bytes: a line said by another voice need not change how long the file is."""
    book, number = which
    path = made_night.books[book].numbered(number).sound("en")
    was = path.read_bytes()
    path.write_bytes(was[:-1] + bytes([was[-1] ^ 1]))
    return path.read_bytes()


@pytest.mark.parametrize(("night", "sound", "number"), NIGHTS)
async def test_a_new_file_gives_a_new_address(server, made_night, night, sound, number):
    before = await told(server, night)
    assert URL(before).path == sound and len(URL(before).query["v"]) == 12 and await told(server, night) == before
    made_anew(made_night, number)
    after = await told(server, night)
    assert URL(after).path == sound and URL(after).query["v"] != URL(before).query["v"]
    others = [URL(await told(server, one)).query["v"] for one, _, _ in NIGHTS if one != night]
    assert not {*others} & {URL(before).query["v"], URL(after).query["v"]} and len({*others}) == 2, "each other night has a word of its own"


@pytest.mark.parametrize(("night", "sound", "number"), NIGHTS)
async def test_the_word_of_an_old_sound_is_refused_and_nobody_keeps_the_refusal(server, made_night, night, sound, number):
    before, new = await told(server, night), made_anew(made_night, number)
    for headers in ({}, {"Range": "bytes=0-1"}, {"Range": "bytes=100-"}):
        answer, body = await got(server, before, **headers)
        assert answer.status == 410 and answer.headers["Cache-Control"] == "no-store" and new[:20] not in body
    answer, body = await got(server, await told(server, night))
    assert (answer.status, body) == (200, new)


@pytest.mark.parametrize("word", ["", "x", "%FF", "0" * 12])
async def test_any_other_word_is_none(server, word):
    async with server.http.get(URL(f"{server.address}/sound/en.m4a?v={word}", encoded=True)) as answer:
        assert answer.status == 410


async def test_a_phone_may_keep_what_came_under_a_word_and_must_ask_for_what_came_without_one(server):
    address = await told(server, "/night/en.json")
    for headers in ({}, {"Range": "bytes=0-1"}):
        answer, _ = await got(server, address, **headers)
        assert answer.status in (200, 206) and answer.headers["Content-Type"] == "audio/mp4"
        assert answer.headers["Cache-Control"] == "public, max-age=31536000, immutable" and answer.headers["Referrer-Policy"] == "no-referrer"
    answer, _ = await got(server, "/sound/en.m4a")
    assert answer.status == 200 and answer.headers["Cache-Control"] == "no-cache", "a page of before there was a word"
