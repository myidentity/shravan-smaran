"""Asking the shelf over the web socket: by anybody at `/`, told to the one page that asked, and nothing of it kept."""

import asyncio
import json
import logging
import sqlite3

import pytest

from tests.server_shelf import ask, found, nobody_at, with_a_shelf
from tests.server_web import running
from tests.shelf_stand_ins import QUIET, AtTheShelf, Wire
from tests.stand_in import refused, written
from worker.spending import AtTheShelf as Asker

SECRET = "zibbledorf"
FOUND = {"t": "shelf_found", "how": "found", "books": [{"id": "gitanjali", "why": QUIET}]}


def everything_stored(server):
    with sqlite3.connect(server.db_path) as db:
        return [line for line in db.iterdump()]


async def test_who_is_nobody_yet_asks_is_told_and_is_nobody_still(tmp_path, made_night):
    async with with_a_shelf(tmp_path, made_night) as server:
        page = await nobody_at(server)
        before = everything_stored(server)
        assert await found(page, q=81722) == {**FOUND, "q": 81722}
        assert everything_stored(server) == before, "nobody is made of her, and nothing is written"
        assert "who" not in [message["t"] for message in page.told]


async def test_who_reads_asks_from_wherever_she_is_and_stays_there(tmp_path, made_night):
    async with with_a_shelf(tmp_path, made_night) as server:
        page = await server.reader("eye")
        await page.view(4, 7)
        await page.press("ask")
        before = everything_stored(server)
        assert (await found(page))["how"] == "found" and everything_stored(server) == before and page.you["place"] == "asking"


@pytest.mark.parametrize(
    "wrong",
    [{"text": None}, {"text": ""}, {"text": "  \n"}, {"text": 5}, {"text": "a" * 301}, {"text": "half a letter \ud83d"}, {"code": "mr"}, {"code": None}, {"code": ["en"]}, {"q": None}, {"q": "1"}, {"q": -1}],
)  # fmt: skip
async def test_what_is_no_request_is_refused_and_not_sent(tmp_path, made_night, wrong):
    async with with_a_shelf(tmp_path, made_night) as server:
        answer = await ask(await nobody_at(server), **{"q": 1, **wrong})
        assert answer["t"] == "sorry" and "why" not in answer and server.wire.asked == [] == server.sarvam.asked_to_write


@pytest.mark.parametrize("letter", ["a", "ಕ", "\U0001f511"])
async def test_three_hundred_letters_of_any_script_are_taken(tmp_path, made_night, letter):
    async with with_a_shelf(tmp_path, made_night) as server:
        assert (await found(await nobody_at(server), text=letter * 300))["how"] == "found"


async def test_nobody_asks_it_on_the_page_of_a_club_nor_before_a_hello_nor_where_it_cannot_be_asked(tmp_path, made_night):
    async with with_a_shelf(tmp_path, made_night) as server:
        for page in (await server.guest(), await server.alone()):
            assert (await ask(page))["t"] == "sorry" and (await page.press("hear_shelf", code="en"))["t"] == "sorry"
        assert server.wire.asked == []
    async with running(tmp_path, made_night) as server:
        answer = await ask(await nobody_at(server))
        assert answer["t"] == "sorry" and "why" not in answer


# To whom it is told


async def test_it_is_told_to_the_page_that_asked_and_to_no_other(tmp_path, made_night):
    async with with_a_shelf(tmp_path, made_night) as server:
        hers, another, theirs = await server.reader("eye"), await nobody_at(server), await server.reader("ear")
        before = len(another.told), len(theirs.told)
        assert (await found(hers))["q"] == 1
        assert await another.heard_since(before[0]) == [] == await theirs.heard_since(before[1])


async def test_two_who_ask_the_same_from_one_address_are_both_told_each_by_her_number_and_it_is_paid_once(tmp_path, made_night):
    async with with_a_shelf(tmp_path, made_night) as server:
        one, other = await nobody_at(server), await nobody_at(server)
        assert (await ask(one, 11))["t"] == (await ask(other, 22))["t"] == "ok"
        assert (await one.told_of("shelf_found"))["q"] == 11 and (await other.told_of("shelf_found"))["q"] == 22
        assert len(server.wire.asked) == 1


async def test_when_she_has_gone_nobody_is_told_and_when_she_is_back_the_same_words_cost_nothing(tmp_path, made_night):
    async with with_a_shelf(tmp_path, made_night, wire=Wire(later=0.1)) as server:
        page, another = await nobody_at(server), await nobody_at(server)
        before = len(another.told)
        await ask(page)
        await page.socket.close()
        await asyncio.sleep(0.5)
        assert await another.heard_since(before) == []
        assert (await found(await nobody_at(server), q=5))["q"] == 5 and len(server.wire.asked) == 1


async def test_a_newer_one_of_the_same_page_takes_the_place_of_the_older_and_only_the_newest_is_told(tmp_path, made_night):
    async with with_a_shelf(tmp_path, made_night, wire=Wire(later=0.1)) as server:
        page = await nobody_at(server)
        for q in (1, 2, 3):
            assert (await ask(page, q, text=f"Book number {q}"))["t"] == "ok", "one under way is no reason to say busy"
        assert (await page.told_of("shelf_found"))["q"] == 3
        await asyncio.sleep(0.4)
        assert await page.heard_since(len(page.told)) == [] and [message["q"] for message in page.told if message["t"] == "shelf_found"] == [3]
        assert len(server.sarvam.asked_to_write) == 1, "the older ones went no further"


async def test_the_same_words_sent_twice_by_one_page_are_paid_once_and_told_once_by_the_newer_number(tmp_path, made_night):
    async with with_a_shelf(tmp_path, made_night) as server:
        page = await nobody_at(server)
        await ask(page, 1)
        assert (await found(page, 2))["q"] == 2 and len(server.wire.asked) == 1
        assert [message["q"] for message in page.told if message["t"] == "shelf_found"] == [2]


async def test_her_newer_one_does_not_end_what_somebody_else_waits_for_too(tmp_path, made_night):
    async with with_a_shelf(tmp_path, made_night, wire=Wire(later=0.1)) as server:
        page, another = await nobody_at(server), await nobody_at(server)
        await ask(page, 1)
        await ask(another, 9)
        await ask(page, 2, text="Something else")
        assert (await another.told_of("shelf_found"))["q"] == 9 and (await page.told_of("shelf_found"))["q"] == 2


# What it may cost


def spend(server, rupees, room=None, mark=None):
    with server.spending.shelf_purse(Asker(room, mark)).take("test", rupees) as entry:
        entry.settle("so many", rupees)


async def test_used_up_is_said_as_all_and_the_same_words_are_still_told(tmp_path, made_night):
    async with with_a_shelf(tmp_path, made_night) as server:
        page = await nobody_at(server)
        await found(page)
        spend(server, 0.9, None, _ledger(tmp_path)[0]["shelf_address"])
        assert (await ask(page, 2, text="Another one"))["why"] == "all"
        assert (await page.press("hear_shelf", code="en"))["why"] == "all"
        assert (await found(page, 3))["q"] == 3, "what was asked within the minute costs nothing"


async def test_who_begins_to_read_has_a_rupee_of_her_own_and_another_address_too(tmp_path, made_night):
    async with with_a_shelf(tmp_path, made_night, more={"behind_a_proxy": True}) as server:
        here, there = {"X-Forwarded-For": "203.0.113.7"}, {"X-Forwarded-For": "203.0.113.8"}
        page = await nobody_at(server, headers=here)
        await found(page)
        spend(server, 0.9, None, _ledger(tmp_path)[0]["shelf_address"])
        assert (await ask(await nobody_at(server, headers=here), text="Another"))["why"] == "all"
        assert (await ask(await nobody_at(server, headers=there), text="Another"))["t"] == "ok"
        assert (await page.press("begin", code="en", way="eye"))["t"] == "ok"
        assert (await ask(page, 2, text="Another one"))["t"] == "ok"


async def test_her_address_ends_her_asking_too_and_so_does_everybodys_top(tmp_path, made_night):
    async with with_a_shelf(tmp_path, made_night) as server:
        page = await server.reader("eye")
        await found(page)
        mark = _ledger(tmp_path)[0]["shelf_address"]
        for person in range(3):
            spend(server, 0.96, f"entry-another-own-{person}", mark)
        assert (await ask(page, 2, text="Another"))["why"] == "all"


async def test_everybodys_top_for_the_shelf_ends_it_for_all_and_the_field_stays_while_the_day_has_rupees(tmp_path, made_night):
    async with with_a_shelf(tmp_path, made_night) as server:
        page = await server.reader("eye")
        for k in range(5):
            spend(server, 0.99, f"entry-{k}-own-1", f"mark-{k}")
        assert (await ask(page))["why"] == "all" and await _asks(server) is True


async def _asks(server):
    async with server.http.get(f"{server.address}/shelf/en.json") as answer:
        return (await answer.json())["asks"]


async def test_there_is_a_field_while_the_day_has_rupees_beside_those_for_typing(tmp_path, made_night):
    async with with_a_shelf(tmp_path, made_night) as server:
        assert await _asks(server) is True
    async with with_a_shelf(tmp_path, made_night, rupees_a_day=10.1) as server:
        assert await _asks(server) is False


async def test_when_too_many_stand_in_line_it_is_busy(tmp_path, made_night):
    async with with_a_shelf(tmp_path, made_night, in_line=1) as server:
        turns = [server.turns.next(places=5), server.turns.next(places=1)]
        assert (await ask(await nobody_at(server)))["why"] == "busy"
        for turn in turns:
            await turn.comes(1)
            turn.end()


async def test_it_counts_in_nobodys_sum_for_svaram(tmp_path, made_night):
    async with with_a_shelf(tmp_path, made_night) as server:
        await found(await server.reader("eye"))
        assert len(_ledger(tmp_path)) == 6 and all(row["shelf"] == "shelf" and not {"whose", "mark", "club"} & set(row) for row in _ledger(tmp_path))


def _ledger(folder):
    return [json.loads(row) for row in (folder / "ledger.jsonl").read_text().splitlines()]


# Kept nowhere


@pytest.mark.parametrize(
    "wrong", [{}, {"sarvam": AtTheShelf(writings=[refused(500)])}, {"sarvam": AtTheShelf(writings=[written(SECRET)])}, {"sarvam": AtTheShelf(checks=[ValueError(SECRET)])}, {"wire": Wire(goes_wrong=[400])}]
)  # fmt: skip
async def test_her_words_reach_no_file_and_no_log_of_the_server(tmp_path, made_night, caplog, wrong):
    caplog.set_level(logging.DEBUG)
    async with with_a_shelf(tmp_path, made_night, **wrong) as server:
        told = await found(await server.reader("eye"), text=f"A book about the {SECRET}")
        assert SECRET in repr(server.wire.asked) and SECRET not in repr(told)
    assert SECRET not in caplog.text and not any(SECRET in repr(vars(record)) for record in caplog.records)
    assert not [file for file in tmp_path.rglob("*") if file.is_file() and SECRET.encode() in file.read_bytes()]
