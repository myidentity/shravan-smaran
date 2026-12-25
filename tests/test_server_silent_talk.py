"""How long a talk holds a call in which nobody speaks, with the server's own numbers and a turned clock: LiveKit counts the minutes of everybody in it."""

import asyncio
import sqlite3
from dataclasses import replace

import pytest

from server.limits import Limits
from server.live import Times
from server.settings import club_room, identity, own_room
from tests.server_web import running
from tests.test_server_minutes import Rooms
from tests.turned_clock import STEP, pass_by, turned

OWN = replace(Times(), count=0.05)  # but for the count of five before the book
SLACK = 1.5 * OWN.look_again / 60  # minutes: the server looks who is in a call about once a minute, and counts from look to look
AWAY = STEP + 1


async def talk_of(server, calls, many, comes=True):
    """So many people with the book, all in one talk and in its call, Svaram too."""
    pages = [await server.inviter(), *[await server.guest() for _ in range(many - 1)]]
    await pages[0].press("start")
    for page in pages:
        await page.until_place("reading")
    answer = await pages[0].press("discuss")
    assert answer["t"] == "ok", answer
    for page in pages[1:] if comes else ():
        answer = await page.press("join")
        assert answer["t"] == "ok", answer
    calls.enter(club_room(server.link), *(identity(page.id) for page in (pages if comes else pages[:1])), "agent-1")
    return pages


def why(server):
    return server.stored("SELECT why FROM discussions ORDER BY id DESC LIMIT 1")[0][0]


def used(server):
    return server.stored("SELECT coalesce(sum(used), 0) FROM minutes")[0][0]


def words_are_heard(server, now):
    with sqlite3.connect(server.db_path) as db:
        db.execute("UPDATE discussions SET heard_at = ?", (now(),))


@pytest.mark.parametrize("many, most", [(4, 30), (12, 78)])
def test_a_talk_in_which_nobody_speaks_is_over_after_six_minutes_also_with_pages_that_never_let_go(tmp_path, made_night, many, most):
    async def walk(now):
        calls = Rooms()
        async with running(tmp_path, made_night, times=OWN, calls=calls, clock=now) as server:
            pages = await talk_of(server, calls, many)
            passed = await pass_by(1200, *pages, until=lambda: club_room(server.link) not in calls.there)
            assert 360 <= passed <= 360 + AWAY and why(server) == "quiet"
            assert not calls.there, "Svaram too is out of it"
            assert pages[1].state["over"] == "quiet" and pages[1].state["discussion"] is None
            await pass_by(120, *pages)
            assert (many + 1) * (6 - SLACK) <= used(server) <= most + (many + 1) * SLACK

    turned(walk)


def test_a_talk_to_which_nobody_comes_is_over_after_two_minutes(tmp_path, made_night):
    async def walk(now):
        calls = Rooms()
        async with running(tmp_path, made_night, times=OWN, calls=calls, clock=now) as server:
            pages = await talk_of(server, calls, 2, comes=False)
            assert 120 <= await pass_by(600, *pages, until=lambda: why(server)) <= 120 + AWAY
            assert why(server) == "nobody_came"

    turned(walk)


def test_an_invitation_stands_for_thirty_seconds(tmp_path, made_night):
    async def walk(now):
        calls = Rooms()
        async with running(tmp_path, made_night, times=OWN, calls=calls, clock=now) as server:
            _, other = await talk_of(server, calls, 2, comes=False)
            await other.until(lambda state: state["discussion"])
            assert 29_000 < other.state["discussion"]["invited_ms"] <= 30_000
            await pass_by(25, other)
            await other.hello()
            assert 0 < other.state["discussion"]["invited_ms"] < 6_000
            await pass_by(6, other)
            await other.hello()
            assert other.state["discussion"]["invited_ms"] == 0

    turned(walk)


@pytest.mark.parametrize("held_by", ["words", "a microphone that nobody closes"])
def test_a_talk_ends_an_hour_after_the_last_press_whoever_speaks(tmp_path, made_night, held_by):
    async def walk(now):
        calls = Rooms()
        if held_by != "words":
            calls.is_used = lambda link, person: _yes(person is None)
        async with running(tmp_path, made_night, times=OWN, calls=calls, clock=now, minutes_a_club=1000, minutes_a_day=1000) as server:
            pages = await talk_of(server, calls, 2)

            def over():
                if held_by == "words" and not why(server):
                    words_are_heard(server, now)
                return why(server)

            assert 3600 <= await pass_by(5000, *pages, until=over) <= 3600 + AWAY
            assert why(server) == "too_long" and club_room(server.link) not in calls.there

    turned(walk)


async def _yes(so):
    return so


def test_a_clubs_day_has_a_hundred_and_fifty_minutes(tmp_path, made_night):
    async def walk(now):
        calls = Rooms()
        calls.is_used = lambda link, person: _yes(True)  # they talk on and on
        async with running(tmp_path, made_night, times=OWN, calls=calls, clock=now) as server:
            began = asyncio.get_running_loop().time()  # the minutes count from the first moment of the talk, and not from when all are in it
            pages = await talk_of(server, calls, 12)
            await pass_by(3000, *pages, until=lambda: club_room(server.link) not in calls.there)
            assert 150 / 13 * 60 <= asyncio.get_running_loop().time() - began <= (150 / 13 + 2) * 60
            assert 150 <= used(server) <= 150 + 13 * SLACK
            assert pages[0].state["enough"] and why(server) == "too_long"
            assert (await pages[0].press("discuss"))["t"] == "sorry"

    assert Limits().minutes_a_club == 150
    turned(walk)


def test_an_evening_of_four_with_the_book_and_a_talk_that_falls_silent_fits_into_the_day(tmp_path, made_night):
    """Six minutes of the book, each with Svaram in a call of their own, then a talk in which nobody says a word."""

    async def walk(now):
        calls = Rooms()
        async with running(tmp_path, made_night, times=OWN, calls=calls, clock=now) as server:
            pages = [await server.guest() for _ in range(4)]
            await pages[0].press("start")
            for page in pages:
                await page.until_place("reading")
                calls.enter(own_room(server.link, page.id), identity(page.id), "agent-1")
            await pass_by(330, *pages)
            read = used(server)
            assert 8 * (5.5 - SLACK) <= read <= 8 * 5.5
            assert (await pages[0].press("discuss"))["t"] == "ok"
            for page in pages[1:]:
                await page.press("join")
            calls.enter(club_room(server.link), *(identity(page.id) for page in pages), "agent-1")
            await pass_by(600, *pages)
            assert not calls.there and why(server) == "quiet"
            assert used(server) <= read + 30 + 13 * SLACK < 150

    turned(walk)
