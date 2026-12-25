"""The call of somebody who reads alone is open only while she asks aloud, by the server's own clock."""

import asyncio
import math
import time

import pytest

from server.her_call import HerCalls
from server.live import Times
from tests.server_web import StandInCalls

HER, OTHER = 7, 8
SHORT = Times(after_microphone=0.4, longest_question=60)
A_MINUTE = 0.55  # what `SHORT` calls one, and a little for a busy machine


class Room(StandInCalls):
    """Her room, in which a microphone is open or not; LiveKit may be silent for a while."""

    def __init__(self):
        super().__init__()
        self.open_microphone, self.silent = False, 0

    async def is_used(self, link, person=None):
        self._speak()
        return self.open_microphone

    async def close_own_room(self, link, person):
        self._speak()
        await super().close_own_room(link, person)

    def _speak(self):
        if self.silent:
            self.silent -= 1
            raise TimeoutError


@pytest.fixture
async def made():
    def make(times=SHORT, since_words=lambda person: math.inf):
        calls.room = Room()
        calls.hers = HerCalls(calls.room, lambda person: "a-link", since_words, times)
        return calls.hers, calls.room

    class calls:
        hers = None

    yield make
    if calls.hers:
        calls.hers.stop()


async def closes_after(room, person=HER, most=2.0):
    began = time.monotonic()
    async with asyncio.timeout(most):
        while ("close", person) not in room.done:
            await asyncio.sleep(0.005)
    return time.monotonic() - began


async def test_an_open_microphone_keeps_it_and_a_closed_one_for_a_minute_at_most(made):
    hers, room = made()
    room.open_microphone = True
    hers.open(HER)
    await asyncio.sleep(0.8)
    assert room.done == [] and hers.is_awake(HER) and hers.open_now() == {HER}
    room.open_microphone = False
    assert 0.15 < await closes_after(room) <= A_MINUTE
    await asyncio.sleep(0)
    assert not hers.is_awake(HER) and hers.open_now() == set()


async def test_one_that_never_had_a_microphone_ends_too(made):
    hers, room = made()
    hers.open(HER)
    assert await closes_after(room) <= A_MINUTE


async def test_back_at_the_book_it_ends_in_a_minute_whatever_a_microphone_does(made):
    hers, room = made()
    room.open_microphone = True
    hers.open(HER)
    hers.ends_soon(HER)
    assert hers.is_awake(HER) is False, "no pass is given for it any more"
    assert 0.2 < await closes_after(room) <= A_MINUTE


async def test_asking_again_in_that_minute_keeps_it(made):
    hers, room = made()
    room.open_microphone = True
    hers.open(HER)
    hers.ends_soon(HER)
    await asyncio.sleep(0.1)
    hers.open(HER)
    await asyncio.sleep(0.7)
    assert room.done == [] and hers.is_awake(HER)


async def test_when_the_book_goes_on_it_ends_at_once_and_only_hers(made):
    hers, room = made()
    room.open_microphone = True
    hers.open(HER)
    hers.open(OTHER)
    hers.close(HER)
    assert not hers.is_awake(HER)
    assert await closes_after(room) < 0.1
    await asyncio.sleep(0.6)
    assert room.done == [("close", HER)] and hers.open_now() == {OTHER}
    hers.close(HER)
    await asyncio.sleep(0.05)
    assert room.done == [("close", HER)], "there is nothing to close"


async def test_a_silent_livekit_is_asked_again_and_the_call_counts_as_open_until_then(made):
    hers, room = made()
    hers.open(HER)
    room.silent = 2
    hers.close(HER)
    await asyncio.sleep(0.05)
    assert hers.open_now() == {HER} and not hers.is_awake(HER)
    await closes_after(room)
    await asyncio.sleep(0)
    assert hers.open_now() == set()


async def test_a_call_that_is_opened_again_is_not_closed_by_what_was_left_to_do(made):
    hers, room = made()
    room.open_microphone = True
    hers.open(HER)
    room.silent = 1
    hers.close(HER)
    await asyncio.sleep(0.02)
    hers.open(HER)
    await asyncio.sleep(0.6)
    assert room.done == [] and hers.open_now() == {HER}


async def test_a_livekit_that_does_not_say_whether_a_microphone_is_open_ends_no_call(made):
    hers, room = made()
    room.open_microphone = True
    hers.open(HER)
    room.silent = 5
    await asyncio.sleep(0.45)
    assert room.done == [] and hers.is_awake(HER)


async def test_an_open_microphone_without_a_word_or_a_press_ends_after_the_longest_time(made):
    hers, room = made(Times(after_microphone=0.2, longest_question=0.5))
    room.open_microphone = True
    hers.open(HER)
    await asyncio.sleep(0.3)
    hers.pressed(HER)
    assert 0.45 < await closes_after(room) < 0.75


async def test_words_that_svaram_hears_count_like_a_press(made):
    words = [math.inf]
    hers, room = made(Times(after_microphone=0.2, longest_question=0.4), lambda person: time.monotonic() - words[0])
    room.open_microphone = True
    hers.open(HER)
    for _ in range(14):
        words[0] = time.monotonic()
        await asyncio.sleep(0.05)
    assert room.done == []
    assert 0.35 < await closes_after(room) < 0.65


async def test_a_press_does_not_keep_a_call_without_a_microphone(made):
    hers, room = made()
    hers.open(HER)
    began = time.monotonic()
    while room.done == [] and time.monotonic() - began < 1:
        hers.pressed(HER)
        await asyncio.sleep(0.02)
    assert time.monotonic() - began <= A_MINUTE
