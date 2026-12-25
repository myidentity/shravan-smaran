"""At most so many requests at Sarvam at one moment, whatever is asked in writing; and who comes first."""

import asyncio
from types import SimpleNamespace

import pytest

from tests.worker_stand_ins import now, play
from worker.turns import TooLate, Turns


class Busy:
    """Counts what is under way at one moment."""

    def __init__(self):
        self.under_way = self.most = 0
        self.decisions, self.chat = SimpleNamespace(create=self.ask), SimpleNamespace(completions=self.ask)

    async def ask(self, seconds=1.0):
        self.under_way += 1
        self.most = max(self.most, self.under_way)
        try:
            await asyncio.sleep(seconds)
        finally:
            self.under_way -= 1


async def question(turns, busy, seconds=(1.0, 2.0), after=(1.0,), patience=100.0):
    """Two requests at the same moment, then one after the other; gives back when its turn came."""
    turn = turns.next()
    try:
        await turn.comes(patience)
        began, client = now(), turn.client(busy)
        await asyncio.gather(client.decisions.create(seconds=seconds[0]), client.chat.completions(seconds=seconds[1]))
        for more in after:
            await client.decisions.create(seconds=more)
        return began
    finally:
        turn.end()


@pytest.mark.parametrize("most", [1, 2, 3, 5])
def test_never_more_than_so_many_are_under_way_and_everybody_gets_their_turn(most):
    async def walk():
        turns, busy = Turns(most), Busy()
        began = await asyncio.gather(*(question(turns, busy) for _ in range(12)))
        assert busy.most == most and began == sorted(began), "in the order they came"
        assert (turns.waiting, turns.free, busy.under_way) == (0, most, 0)

    play(walk())


def test_what_a_question_still_needs_waits_for_nobody():
    async def walk():
        turns, busy = Turns(5), Busy()
        many = [asyncio.create_task(question(turns, busy)) for _ in range(12)]
        ends = []
        for one in many:
            one.add_done_callback(lambda _: ends.append(now()))
        began = [await one for one in many]
        assert [end - start for start, end in zip(began, ends)] == pytest.approx([3.0] * 12), "its two together, then its last"

    play(walk())


def test_whoever_waits_too_long_is_told_so_and_leaves_the_line():
    async def walk():
        turns, busy = Turns(2), Busy()
        first = asyncio.create_task(question(turns, busy, seconds=(20.0, 20.0)))
        await asyncio.sleep(0)
        late, start = asyncio.create_task(question(turns, busy, patience=15.0)), now()
        await asyncio.sleep(1)
        assert turns.waiting == 1
        with pytest.raises(TooLate):
            await late
        assert now() - start == pytest.approx(15.0) and turns.waiting == 0
        await first
        assert turns.free == 2

    play(walk())


def test_a_request_that_nobody_waits_for_any_more_still_counts():
    async def walk():
        turns, busy = Turns(2), Busy()
        turn = turns.next()
        await turn.comes(1)
        long = asyncio.create_task(turn.client(busy).chat.completions(seconds=8.0))
        await asyncio.sleep(0.1)
        turn.end()
        assert turns.free == 1
        await long
        assert turns.free == 2

    play(walk())


def test_a_request_that_is_asked_again_after_it_gave_its_place_away_waits_for_one():
    async def walk():
        turns, busy = Turns(4), Busy()

        async def twice(client):
            await client.decisions.create(seconds=0.1)
            await asyncio.sleep(0.6)
            await client.decisions.create(seconds=0.5)

        async def refused_once():
            turn = turns.next()
            await turn.comes(100)
            client = turn.client(busy)
            await asyncio.gather(twice(client), client.chat.completions(seconds=3.0))
            turn.end()

        await asyncio.gather(*(refused_once() for _ in range(6)))
        assert busy.most <= 4 and turns.free == 4

    play(walk())


def test_a_request_that_is_given_up_gives_its_place_back():
    async def walk():
        turns, busy = Turns(2), Busy()
        turn = turns.next()
        await turn.comes(1)
        client = turn.client(busy)
        given_up = [asyncio.create_task(client.decisions.create(seconds=50)) for _ in range(3)]
        await asyncio.sleep(0.1)
        for one in given_up:
            one.cancel()
        await asyncio.gather(*given_up, return_exceptions=True)
        turn.end()
        assert (turns.free, turns.waiting) == (2, 0)

    play(walk())
