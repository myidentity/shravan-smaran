"""The sound of one answer: it begins as soon as there is any, and an iPhone gets it in parts."""

import asyncio

import pytest

from tests.made_written import MadeWritten
from tests.server_web import running
from worker.asking import OutOfMoney
from worker.voice import VoiceFailed

WORD, WHOLE = "a-long-random-word", b"0123456789"


class Sounds(MadeWritten):
    """Gives a sound in pieces. `goes_wrong`: what it raises, before the first piece or in the middle."""

    def __init__(self, goes_wrong=None, pieces=0):
        super().__init__()
        self.goes_wrong, self.pieces, self.go_on = goes_wrong, pieces, asyncio.Event()
        self.asked = 0

    async def sound(self, word):
        self.asked += 1
        return ("audio/wav", self._made()) if word == WORD else None

    async def _made(self):
        for number, piece in enumerate((WHOLE[:4], WHOLE[4:])):
            if self.goes_wrong and number == self.pieces:
                raise self.goes_wrong
            if number:
                await self.go_on.wait()
            yield piece


async def fetched(server, word=WORD, **headers):
    async with server.http.get(f"{server.address}/said/{word}", headers=headers) as answer:
        return answer, await answer.read()


@pytest.mark.parametrize("headers", [{}, {"Range": "bytes=0-"}])
async def test_the_first_sound_does_not_wait_for_the_last(tmp_path, made_night, headers):
    async with running(tmp_path, made_night, written=Sounds()) as server:
        async with server.http.get(f"{server.address}/said/{WORD}", headers=headers) as answer:
            assert (answer.status, answer.headers["Content-Type"]) == (200, "audio/wav")
            assert await asyncio.wait_for(answer.content.readexactly(4), 1) == WHOLE[:4]
            server.written.go_on.set()
            assert await answer.content.read() == WHOLE[4:]


async def test_an_iphone_gets_it_in_parts_and_is_told_how_long_it_is(tmp_path, made_night):
    async with running(tmp_path, made_night, written=Sounds()) as server:
        server.written.go_on.set()
        parts = [("0-1", b"01", "0-1"), ("0-9", WHOLE, "0-9"), ("4-99", b"456789", "4-9"), ("-3", b"789", "7-9")]
        for asked, part, place in parts:
            answer, body = await fetched(server, Range=f"bytes={asked}")
            assert (answer.status, body, answer.headers["Content-Range"]) == (206, part, f"bytes {place}/10")
            assert answer.headers["Content-Type"] == "audio/wav"
        assert (await fetched(server, Range="bytes=10-"))[0].status == 416


@pytest.mark.parametrize("word", ["another-word", "%E0%B2%95", "a" * 201, ""])
async def test_a_word_that_stands_under_no_answer_is_not_found(tmp_path, made_night, word):
    async with running(tmp_path, made_night, written=Sounds()) as server:
        assert (await fetched(server, word))[0].status == 404


async def test_only_who_wants_to_hear_it_has_it_made(tmp_path, made_night):
    async with running(tmp_path, made_night, written=Sounds()) as server:
        async with server.http.head(f"{server.address}/said/{WORD}") as answer:
            assert answer.status == 405 and server.written.asked == 0


@pytest.mark.parametrize("problem", [VoiceFailed(), OutOfMoney("the limit")])
async def test_a_voice_that_does_not_come_is_an_error_and_no_silence(tmp_path, made_night, problem):
    async with running(tmp_path, made_night, written=Sounds(problem)) as server:
        assert [(await fetched(server, **headers))[0].status for headers in ({}, {"Range": "bytes=0-1"})] == [503, 503]


async def test_who_stops_listening_in_the_middle_is_no_fault(tmp_path, made_night, caplog):
    async with running(tmp_path, made_night, written=Sounds()) as server:
        async with server.http.get(f"{server.address}/said/{WORD}") as answer:
            await answer.content.readexactly(4)
        server.written.go_on.set()
        await asyncio.sleep(0.1)
        assert (await fetched(server))[1] == WHOLE
    assert [record for record in caplog.records if record.levelname == "ERROR"] == []


async def test_a_voice_that_breaks_off_does_not_pass_for_a_whole_one(tmp_path, made_night, caplog):
    from aiohttp import ClientError

    async with running(tmp_path, made_night, written=Sounds(VoiceFailed(), pieces=1)) as server:
        with pytest.raises(ClientError):
            await fetched(server)
    assert WORD not in caplog.text and "Traceback" not in caplog.text
