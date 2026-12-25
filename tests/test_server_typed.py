"""A question in writing: the server hands it on and hands the answer back, once for each number of the page, and keeps no word of it."""

import asyncio
import logging

import pytest

from server.settings import own_room
from tests.made_written import BOOK, MadeWritten
from tests.server_web import running

SECRET = "zibbledorf"


def rows(server):
    return server.stored("SELECT number, person, line, way, typed FROM asks ORDER BY id")


async def test_taken_is_said_at_once_and_the_answer_comes_by_itself_to_the_page_that_asked(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        one, other = await server.reader("eye"), await server.reader("eye")
        await one.view(4, 7)
        told = len(other.told)
        assert (await one.press("typed", q=482913, text="ಯಾರು?"))["t"] == "ok"
        assert "written" not in [message["t"] for message in one.told], "the answer is a message of its own"
        assert await one.told_of("written") == {
            "t": "written", "q": 482913, "kind": "answer", "text": "He hid it under the mat.", "book": BOOK, "sound": "a-long-random-word",
        }
        ((number, person, line, way, typed),) = rows(server)
        assert (person, line, way, typed) == (one.number, 7, "eye", 482913)
        ((who, ask, text, whose),) = server.written.taken
        hers = "SELECT link, mark FROM clubs JOIN people ON club = clubs.id JOIN seen ON person = people.id WHERE person = ?"
        link, mark = server.stored(hers, who)[0]
        assert (who, ask, text) == (one.number, number, "ಯಾರು?") and (whose.room, whose.mark) == (own_room(link, who), mark) and mark
        assert await other.heard_since(told) == []


@pytest.mark.parametrize("text", [None, "", "  \n", 5, ["a"], "a" * 301, "half a letter \ud83d"])
async def test_what_is_no_question_is_not_taken(tmp_path, made_night, text):
    async with running(tmp_path, made_night) as server:
        one = await server.reader("eye")
        answer = await one.press("typed", q=1, text=text)
        assert answer["t"] == "sorry" and "why" not in answer
        assert rows(server) == [] and server.written.taken == []


@pytest.mark.parametrize("letter", ["a", "ಕ", "\U0001f511", "<"])
async def test_three_hundred_letters_of_any_script_are_taken(tmp_path, made_night, letter):
    async with running(tmp_path, made_night) as server:
        one = await server.reader("eye")
        assert (await one.press("typed", q=1, text=letter * 300))["t"] == "ok"
        assert server.written.taken[0][2] == letter * 300


async def test_it_is_not_taken_from_the_first_screen_nor_while_the_book_is_read(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        one = await server.reader("ear")
        for leave in (False, True):
            if leave:
                await one.press("leave")
            answer = await one.press("typed", q=1, text="Who?")
            assert answer["t"] == "sorry" and "why" not in answer
        assert rows(server) == [] == server.written.taken


@pytest.mark.parametrize("why", ["all", "busy"])
async def test_what_is_refused_leaves_nothing_behind_and_the_same_number_may_come_again(tmp_path, made_night, why):
    async with running(tmp_path, made_night) as server:
        one = await server.reader("eye")
        await one.press("ask")
        server.written.no = why
        answer = await one.press("typed", q=1, text="Who?")
        assert (answer["t"], answer["why"], one.you["place"]) == ("sorry", why, "asking")
        assert [typed for *_, typed in rows(server)] == [None] and server.written.taken == []
        server.written.no = None
        assert (await one.ask_in_writing(1))["kind"] == "answer"


async def test_the_same_number_again_is_the_same_question_also_when_no_new_one_would_be_taken(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        one, other = await server.reader("eye"), await server.reader("eye")
        first = await one.ask_in_writing(7)
        server.written.no = "busy"  # with this very question
        assert await one.ask_in_writing(7) == first
        assert len({ask for _, ask, *_ in server.written.taken}) == 1 and len(rows(server)) == 1
        server.written.no = None
        await other.ask_in_writing(7)
        assert len(rows(server)) == 2, "another person's same number is another question"


async def test_a_line_that_died_brings_the_answer_to_the_page_that_is_hers_then(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        server.written.later = 0.2
        one = await server.reader("eye")
        await one.press("typed", q=7, text="Who?")
        await one.socket.close()
        same = await server.alone(like=one, word=one.word)
        await same.hello(fresh=False)
        assert (await same.told_of("written"))["q"] == 7
        await same.press("typed", q=8, text="Who?")
        await same.socket.close()
        await asyncio.sleep(0.3)  # the answer finds no page of hers
        same = await server.alone(like=one, word=one.word)
        await same.hello(fresh=False)
        assert "written" not in [message["t"] for message in same.told]
        assert (await same.ask_in_writing(8))["q"] == 8 and len(rows(server)) == 2


async def test_what_an_answer_has_cost_shows_on_her_page(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        one = await server.reader("eye")
        await one.press("typed", q=7, text="Who?")
        server.written.used_up = "all"
        await one.told_of("written")
        assert (await one.told_of("reader"))["over"] == "all"


@pytest.mark.parametrize("goes_wrong", [False, True])
async def test_a_word_of_hers_is_in_no_log_no_table_of_the_servers_and_on_no_other_page(tmp_path, made_night, caplog, goes_wrong):
    class Broken(MadeWritten):
        def take(self, person, ask, text, whose, tell):
            if goes_wrong:
                raise ValueError(f"no idea what to do with {text}")
            super().take(person, ask, text, whose, tell)

    caplog.set_level(logging.DEBUG)
    async with running(tmp_path, made_night, written=Broken()) as server:
        one, other = await server.reader("eye"), await server.reader("eye")
        server.written.answer["text"] = f"The {SECRET} is a well."
        answer = await one.press("typed", q=7, text=f"What is the {SECRET}?")
        assert answer["t"] == ("sorry" if goes_wrong else "ok")
        if not goes_wrong:
            assert SECRET in (await one.told_of("written"))["text"]
        for page in (one, other):
            await page.press("pause")
            await page.press("go_on", way="eye")
        assert SECRET not in str([message for message in one.told if message["t"] != "written"]) + str(other.told)
        assert (await one.press("here"))["t"] == "ok", "the line is still there"
    assert SECRET not in caplog.text and not any(SECRET in repr(vars(record)) for record in caplog.records)
    assert not any(SECRET.encode() in path.read_bytes() for path in tmp_path.glob("club.db*"))


async def test_the_answers_in_writing_are_closed_with_the_server(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        assert not server.written.closed
    assert server.written.closed
