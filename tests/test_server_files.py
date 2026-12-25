"""The addresses that a browser fetches: the page, the night, the sound."""

import pytest
from yarl import URL

from tests.made_night import FIRST, LAST, LINES
from tests.server_web import INDEX, running


@pytest.fixture
async def server(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        yield server


async def fetched(server, path, **headers):
    async with server.http.get(server.address + path, headers=headers) as answer:
        return answer, await answer.read()


async def test_a_clubs_link_gives_the_page(server):
    answer, body = await fetched(server, f"/c/{server.link}")
    assert (answer.status, body.decode()) == (200, INDEX)
    assert answer.headers["Content-Type"].startswith("text/html")


@pytest.mark.parametrize("path", ["/c/nothing", "/c/a-word-that-was-never-made-0000000000000000"])
async def test_a_link_of_no_club_gives_the_page_that_says_so(server, path):
    answer, body = await fetched(server, path)
    assert (answer.status, body.decode()) == (404, INDEX)


@pytest.mark.parametrize(
    "path",
    [
        "/c", "/c/", "/c/%FF", "/c/%E0%B2%95", "/page/none.js", "/page/../club.db", "/page/%2e%2e/club.db",
        "/night/hi.json", "/night/xx.json", "/sound/te.m4a", "/sound/..%2Fen.m4a",
    ],
)
async def test_what_is_not_there_is_not_found(server, path):
    async with server.http.get(URL(server.address + path, encoded=True)) as answer:
        assert answer.status == 404
        assert answer.headers["Referrer-Policy"] == "no-referrer"


async def test_no_answer_tells_another_site_where_it_was_read(server):
    for path in ("/", f"/c/{server.link}", "/page/app.js", "/night/en.json", "/sound/en.m4a", "/said/a-long-random-word", "/ws"):
        answer, _ = await fetched(server, path)
        assert answer.headers["Referrer-Policy"] == "no-referrer", path


async def test_the_text_is_asked_for_anew_each_time(server):
    for path in ("/", f"/c/{server.link}", "/page/app.js", "/night/kn.json"):
        answer, _ = await fetched(server, path)
        assert answer.headers["Cache-Control"] == "no-cache", path


async def test_the_night_is_the_part_that_is_read_and_nothing_else(server):
    async with server.http.get(server.address + "/night/kn.json") as answer:
        night = await answer.json()
    numbers = [str(number) for number in range(FIRST, LAST + 1)]
    assert (night["language"], night["first"], night["last"], night["seconds"]) == ("kn", FIRST, LAST, 11.5)
    assert list(night["lines"]) == list(night["starts"]) == numbers
    assert night["lines"]["5"] == LINES["kn"][5] and night["starts"]["5"] == 2.5
    assert (await fetched(server, night["sound"]))[0].status == 200


async def test_the_sound_comes_in_byte_ranges(server, made_night):
    whole = made_night.sound("en").read_bytes()
    size = len(whole)
    answer, body = await fetched(server, "/sound/en.m4a")
    assert (answer.status, answer.headers["Content-Type"], answer.headers["Accept-Ranges"]) == (200, "audio/mp4", "bytes")
    assert body == whole
    answer, body = await fetched(server, "/sound/en.m4a", Range="bytes=0-1")
    assert (answer.status, body, answer.headers["Content-Range"]) == (206, whole[:2], f"bytes 0-1/{size}")
    answer, body = await fetched(server, "/sound/en.m4a", Range="bytes=100-")
    assert (answer.status, body) == (206, whole[100:])
    answer, body = await fetched(server, "/sound/en.m4a", Range="bytes=-50")
    assert (answer.status, body, answer.headers["Content-Range"]) == (206, whole[-50:], f"bytes {size - 50}-{size - 1}/{size}")
    answer, _ = await fetched(server, "/sound/en.m4a", Range=f"bytes={size}-")
    assert (answer.status, answer.headers["Content-Range"]) == (416, f"bytes */{size}")


async def test_a_range_of_another_unit_does_not_break_the_sound(server):
    answer, _ = await fetched(server, "/sound/en.m4a", Range="lines=1-2")
    assert answer.status in (200, 416)
