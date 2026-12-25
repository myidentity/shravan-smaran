"""The addresses of the open evening: its page, what the three say, and their sounds."""

import shutil

import pytest

from book.evening import evening_file, turn_sound
from book.reading import Night
from tests.made_evening import FROM, TURNS
from tests.made_night import PART
from tests.server_web import NO_CLUB_YET, running


@pytest.fixture
def night(tmp_path, made_night):
    """The made-up night with files of its own, and a sound for one turn in one language."""
    texts, sounds = tmp_path / "own" / "texts", tmp_path / "own" / "sounds"
    shutil.copytree(made_night.folder, texts)
    shutil.copytree(made_night.sounds, sounds)
    turn_sound(sounds, "en", 2).write_bytes(b"0123456789")
    return Night(folder=texts, sounds=sounds, part=PART)


async def get(server, path, **headers):
    async with server.http.get(server.address + path, headers=headers) as answer:
        return answer, await answer.read()


async def test_the_page_stands_at_an_address_that_names_nobody(tmp_path, night):
    async with running(tmp_path, night) as server:
        answer, body = await get(server, "/club")
        assert answer.status == 200 and body.decode() == NO_CLUB_YET
        assert answer.headers["Referrer-Policy"] == "no-referrer"


async def test_what_the_three_say_comes_in_the_readers_language_and_says_nothing_of_how_right_it_is(tmp_path, night):
    async with running(tmp_path, night) as server:
        async with server.http.get(f"{server.address}/evening/kn.json") as answer:
            told = await answer.json()
        assert told["from"] == FROM and [turn["text"] for turn in told["turns"]] == [turn["said"]["kn"] for turn in TURNS]
        assert [turn["who"] for turn in told["turns"]] == [1, 3, 2]
        assert all(set(turn) == {"number", "who", "text", "sound", "seconds"} for turn in told["turns"])
        assert [turn["sound"] for turn in told["turns"]] == [None] * 3 and all(turn["seconds"] > 0 for turn in told["turns"])


async def test_a_sound_that_is_there_comes_in_byte_ranges_and_one_that_is_not_is_not_found(tmp_path, night):
    async with running(tmp_path, night) as server:
        answer, body = await get(server, "/evening-sound/en/2.m4a", Range="bytes=2-4")
        assert (answer.status, answer.headers["Content-Type"], body) == (206, "audio/mp4", b"234")
        for nothing in ("en/1", "kn/2", "xx/2", "en/9", "en/0002", "en/..%2Fpart-2", "en/%C2%B2"):
            assert (await get(server, f"/evening-sound/{nothing}.m4a"))[0].status == 404, nothing


async def test_a_part_without_an_evening_has_none(tmp_path, night):
    evening_file(PART, night.folder).unlink()
    async with running(tmp_path, Night(night.folder, night.sounds, PART)) as server:
        assert (await get(server, "/evening/en.json"))[0].status == 404
