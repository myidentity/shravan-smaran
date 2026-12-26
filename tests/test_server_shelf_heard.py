"""What somebody says to the shelf: a word for one recording, the recording at its address, and its words back to the page. Nothing of it is written anywhere."""

import asyncio
import logging
from types import SimpleNamespace

import pytest

from server import shelf as road
from tests.server_shelf import ask, nobody_at, with_a_shelf
from tests.shelf_stand_ins import AtTheShelf
from tests.stand_in import refused
from worker.shelf_ear import LONGEST_SPOKEN

SECRET = "zibbledorf"
WORDS = {"text": "Quiet poems for a rainy evening"}
A_PHONES = "audio/webm;codecs=opus"


async def a_word(page, code="en"):
    answer = await page.press("hear_shelf", code=code)
    assert answer["t"] == "ok"
    return answer["word"]


async def sent(server, word, sound=b"a sound", kind=A_PHONES):
    """(status, what came)."""
    async with server.http.post(f"{server.address}/shelf/heard/{word}", data=sound, headers={"Content-Type": kind}) as answer:
        return answer.status, await answer.json() if answer.status == 200 else None


async def test_who_is_nobody_yet_speaks_and_her_words_come_back_and_can_be_asked(tmp_path, made_night):
    async with with_a_shelf(tmp_path, made_night) as server:
        page = await nobody_at(server)
        assert await sent(server, await a_word(page, "kn")) == (200, WORDS)
        [asked] = server.sarvam.heard
        assert asked["file"] == ("said.webm", b"a sound", "audio/webm") and asked["language_code"] == "kn-IN"
        assert (await ask(page, text=WORDS["text"]))["t"] == "ok" and (await page.told_of("shelf_found"))["how"] == "found"


async def test_a_word_is_good_for_one_recording(tmp_path, made_night):
    async with with_a_shelf(tmp_path, made_night) as server:
        word = await a_word(await nobody_at(server))
        assert len(word) > 40 and await sent(server, word) == (200, WORDS)
        assert await sent(server, word) == (404, None) == await sent(server, "another-word") and len(server.sarvam.heard) == 1


async def test_and_for_a_minute(tmp_path, made_night, monkeypatch):
    assert road.GOOD_FOR == 60
    monkeypatch.setattr(road, "GOOD_FOR", 0.05)
    async with with_a_shelf(tmp_path, made_night) as server:
        word = await a_word(await nobody_at(server))
        await asyncio.sleep(0.1)
        assert await sent(server, word) == (404, None) and server.sarvam.heard == []


@pytest.mark.parametrize(("kind", "name"), [("audio/webm; codecs=opus", "said.webm"), ("audio/mp4", "said.m4a"), ("audio/mp4;codecs=mp4a.40.2", "said.m4a"), ("audio/ogg; codecs=opus", "said.ogg")])
async def test_what_the_phones_give_goes_on_under_its_own_kind(tmp_path, made_night, kind, name):
    async with with_a_shelf(tmp_path, made_night) as server:
        assert (await sent(server, await a_word(await nobody_at(server)), kind=kind))[0] == 200 and server.sarvam.heard[0]["file"][0] == name


async def test_what_is_no_sound_is_not_sent_on(tmp_path, made_night):
    async with with_a_shelf(tmp_path, made_night) as server:
        page = await nobody_at(server)
        assert (await sent(server, await a_word(page), kind="text/html"))[0] == 415
        assert await sent(server, await a_word(page), sound=b"") == (200, {"text": ""}) and server.sarvam.heard == []


async def test_one_megabyte_is_taken_and_a_longer_one_is_refused_while_it_comes_in(tmp_path, made_night):
    async with with_a_shelf(tmp_path, made_night) as server:
        page, still_to_come = await nobody_at(server), asyncio.Event()

        async def without_an_end():
            for _ in range(11):
                yield b"x" * 100_000
            await still_to_come.wait()

        assert (await sent(server, await a_word(page), b"x" * 1_000_000))[0] == 200
        async with asyncio.timeout(5):
            assert (await sent(server, await a_word(page), without_an_end()))[0] == 413, "it is not read to its end"
            assert (await sent(server, await a_word(page), b"x" * 1_000_001))[0] == 413
        assert len(server.sarvam.heard) == 1


async def test_one_that_never_ends_is_given_up(tmp_path, made_night, monkeypatch):
    monkeypatch.setattr(road, "COMES_IN_WITHIN", 0.1)

    async def slowly():
        yield b"x"
        await asyncio.sleep(1)

    async with with_a_shelf(tmp_path, made_night) as server:
        assert (await sent(server, await a_word(await nobody_at(server)), slowly()))[0] == 503 and server.sarvam.heard == []


@pytest.mark.parametrize(("came", "answer"), [(SimpleNamespace(transcript=""), (200, {"text": ""})), (refused(500), (503, None)), (ValueError(SECRET), (503, None))])
async def test_where_nobody_spoke_there_are_no_words_and_when_none_came_it_says_so(tmp_path, made_night, came, answer):
    async with with_a_shelf(tmp_path, made_night, sarvam=AtTheShelf(hearings=[came])) as server:
        assert await sent(server, await a_word(await nobody_at(server))) == answer


async def test_it_is_paid_as_twelve_seconds_by_whoever_speaks_and_stops_at_her_top(tmp_path, made_night):
    async with with_a_shelf(tmp_path, made_night, rupees_for_shelf_a_person=0.3) as server:
        page = await nobody_at(server)
        assert LONGEST_SPOKEN == 12
        await sent(server, await a_word(page))
        assert (await page.press("hear_shelf", code="en"))["why"] == "all", "to be heard and to ask can cost twenty-five paise, and twenty are left"
        assert (await ask(page))["t"] == "ok", "what she types can cost fifteen"


# One thing at a time


async def test_when_she_speaks_anew_or_types_the_older_word_is_good_no_more(tmp_path, made_night):
    async with with_a_shelf(tmp_path, made_night) as server:
        page = await nobody_at(server)
        first, second = await a_word(page), await a_word(page)
        assert await sent(server, first) == (404, None)
        await ask(page)
        assert await sent(server, second) == (404, None) and server.sarvam.heard == []


async def test_what_is_being_written_down_when_she_types_comes_to_nothing_and_is_paid(tmp_path, made_night):
    async with with_a_shelf(tmp_path, made_night, sarvam=AtTheShelf(hearings=[(0.2, SimpleNamespace(transcript="Too late"))])) as server:
        page = await nobody_at(server)
        coming = asyncio.create_task(sent(server, await a_word(page)))
        while not server.sarvam.heard:
            await asyncio.sleep(0.005)
        await ask(page)
        assert await coming == (503, None)
        await page.told_of("shelf_found")
        await asyncio.sleep(0.3)
        assert "on its way" not in [row.split('"amount": "')[1].split('"')[0] for row in (tmp_path / "ledger.jsonl").read_text().splitlines()[-1:]]
        assert server.turns.free == 5


async def test_when_she_speaks_what_she_had_typed_is_told_no_more(tmp_path, made_night):
    async with with_a_shelf(tmp_path, made_night) as server:
        page = await nobody_at(server)
        await ask(page)
        await a_word(page)
        await asyncio.sleep(0.4)
        assert "shelf_found" not in [message["t"] for message in await page.heard_since(0)]


# Kept nowhere


@pytest.mark.parametrize("came", [SimpleNamespace(transcript=f"the {SECRET}"), refused(500), ValueError(SECRET)])
async def test_neither_the_sound_nor_its_words_reach_a_file_or_a_log(tmp_path, made_night, caplog, came):
    caplog.set_level(logging.DEBUG)
    async with with_a_shelf(tmp_path, made_night, sarvam=AtTheShelf(hearings=[came])) as server:
        word = await a_word(await nobody_at(server))
        await sent(server, word, f"the sound of a {SECRET}".encode())
        assert server.sarvam.heard
    for secret in (SECRET, word):
        assert secret not in caplog.text and not any(secret in repr(vars(record)) for record in caplog.records)
        assert not [file for file in tmp_path.rglob("*") if file.is_file() and secret.encode() in file.read_bytes()]
