"""The twelve places of a club: whoever has been away for a day gives theirs back, and keeps their line and their name."""

import asyncio

import pytest

from server.live import Times
from server.moves import MOST_BROWSERS, MOST_PEOPLE, Full
from tests.server_club import MadeClub
from tests.server_web import running

A_DAY = 24 * 60 * 60
QUICK = Times(count=0.05, leaves_room=60, left_out=60, look_again=0.1)


@pytest.fixture
def made(tmp_path, made_night):
    return MadeClub(tmp_path / "club.db", made_night)


def newcomer(made):
    return made.moves.new_person(made.club, "en", "a-page")[0]


def fill(made):
    """Eleven who have come in, read to line 7 and left. With the inviter the club is full."""
    guests = [made.guest() for _ in range(MOST_PEOPLE - 1)]
    made.read()
    for guest in guests:
        made.moves.at(guest, 7)
        made.moves.leave(guest)
    return guests


def test_whoever_has_been_away_for_a_day_gives_the_place_back(made):
    fill(made)
    made.clock.now += A_DAY - 60
    with pytest.raises(Full):
        newcomer(made)
    made.clock.now += 120
    made.moves.come_in(newcomer(made), "Asha")


def test_links_that_were_only_opened_do_not_fill_a_club_for_good(made):
    for _ in range(MOST_BROWSERS - 1):
        newcomer(made)
    with pytest.raises(Full):
        newcomer(made)
    made.clock.now += A_DAY + 60
    newcomer(made)


def test_who_comes_back_after_days_has_a_place_again_at_their_line(made):
    first, *_ = fill(made)
    made.clock.now += 3 * A_DAY
    made.moves.arrive(first, "another-page", fresh=True)
    made.moves.come_in(first)
    person = made.person(first)
    assert (person.place, person.line) == ("room", 7)


def test_who_stopped_and_comes_back_after_days_finds_the_book_standing_there(made):
    reader = made.reader(line=7)
    made.moves.pause(reader)
    made.clock.now += 3 * A_DAY
    made.moves.arrive(reader, "another-page", fresh=True)
    person = made.person(reader)
    assert (person.place, person.line, person.been) == ("paused", 7, 1)


def test_who_comes_back_to_a_club_that_has_filled_up_finds_it_full_and_keeps_their_line(made):
    first, second, *_ = fill(made)
    made.moves.come_in(second)
    made.read()
    made.moves.pause(second)  # she never pressed "Leave"
    made.clock.now += 3 * A_DAY
    for _ in range(MOST_PEOPLE - 1):
        made.moves.come_in(newcomer(made))
    for back in (first, second):
        made.moves.arrive(back, "another-page", fresh=True)
        assert made.person(back).place == "door"
        with pytest.raises(Full):
            made.moves.come_in(back)
        assert made.person(back).line == 7
    made.clock.now += A_DAY + 60
    made.moves.arrive(second, "another-page", fresh=True)
    made.moves.come_in(second)
    assert made.person(second).line == 7, "a place is free again, and nothing of hers is lost"


def test_who_has_a_page_open_keeps_the_place_however_long(made):
    guests = fill(made)
    for _ in range(3):
        made.clock.now += A_DAY - 60
        made.moves.see([*guests])
    with pytest.raises(Full):
        newcomer(made)


def test_the_inviter_never_loses_theirs(made):
    made.clock.now += 9 * A_DAY
    for _ in range(MOST_PEOPLE - 1):
        made.moves.come_in(newcomer(made))
    with pytest.raises(Full):
        newcomer(made)
    made.moves.language(made.inviter.id, "en")
    made.moves.come_in(made.inviter.id)


async def test_the_server_sees_who_has_a_page_open_until_it_is_closed(tmp_path, made_night):
    async with running(tmp_path, made_night, times=QUICK) as server:
        one = await server.guest()

        def seen():
            ((at,),) = server.stored("SELECT at FROM seen WHERE person = ?", one.id)
            return at

        first = seen()
        async with asyncio.timeout(2):
            while seen() == first:
                await asyncio.sleep(0.02)
        await one.socket.close()
        await asyncio.sleep(0.3)
        last = seen()
        await asyncio.sleep(0.3)
        assert seen() == last
