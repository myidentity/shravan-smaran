"""A club that reads apart: each at home when it suits, and here they only talk. The talk opens by itself when the second one has come; nobody waits in a call alone."""

import pytest

from server.settings import club_room, identity
from tests.server_club_page import at_the_door
from tests.test_server_minutes import Rooms, until


def apart(tmp_path, night, **about):
    return at_the_door(tmp_path, night, kind="apart", **about)


def talks(club):
    return club.server.stored("SELECT line, asked_by, ended_at IS NULL FROM discussions ORDER BY id")


async def test_the_talk_opens_by_itself_when_the_second_one_comes_as_far_as_the_one_less_far(tmp_path, made_night):
    async with apart(tmp_path, made_night) as club:
        meera, ravi = await club.somebody("Meera", furthest=9), await club.somebody("Ravi", furthest=6)
        await meera.press("come_in")
        assert meera.state["discussion"] is None and meera.state["may_discuss"] is False
        await ravi.press("come_in")
        assert ravi.state["discussion"]["line"] == 6
        await meera.until(lambda state: state["discussion"])
        assert talks(club) == [(6, ravi.id, 1)]
        await club.server.called("send to", meera.state["discussion"]["number"])


@pytest.mark.parametrize("furthest", [(None, 7), (7, None)])
async def test_it_is_enough_that_one_of_them_has_begun(tmp_path, made_night, furthest):
    async with apart(tmp_path, made_night) as club:
        for one in [await club.somebody(name, furthest=far) for name, far in zip(("Meera", "Ravi"), furthest, strict=True)]:
            await one.press("come_in")
        assert one.state["discussion"] is not None


async def test_nobody_has_begun_and_no_talk_opens(tmp_path, made_night):
    async with apart(tmp_path, made_night) as club:
        await club.somebody("Meera", "room")
        ravi = await club.somebody("Ravi", "room")
        assert talks(club) == [] and ravi.state["may_discuss"] is False


async def test_who_only_looks_at_the_clubs_page_is_no_second_one(tmp_path, made_night):
    async with apart(tmp_path, made_night) as club:
        await club.somebody("Ravi", furthest=9)
        meera = await club.somebody("Meera", furthest=9)
        await meera.press("come_in")
        assert meera.state["may_discuss"] is False and (await meera.press("discuss"))["t"] == "sorry"
        assert talks(club) == []


async def in_a_talk(club):
    meera, ravi = await club.somebody("Meera", furthest=9), await club.somebody("Ravi", furthest=6)
    await meera.press("come_in")
    await ravi.press("come_in")
    return meera, ravi


async def test_once_for_each_visit_of_a_page_and_then_by_a_press(tmp_path, made_night):
    async with apart(tmp_path, made_night) as club:
        meera, ravi = await in_a_talk(club)
        await ravi.press("leave")
        await meera.until(lambda state: state["over"] == "one_left")
        await ravi.press("come_in")
        assert ravi.state["discussion"] is None and ravi.state["may_discuss"], "the same page: it is over for them until somebody presses"
        await meera.press("leave")
        await meera.press("come_in")
        assert meera.state["discussion"] is None
        assert (await meera.press("discuss"))["t"] == "ok" and meera.state["discussion"]
        assert len(talks(club)) == 2


async def test_a_new_page_is_a_new_visit(tmp_path, made_night):
    async with apart(tmp_path, made_night) as club:
        meera, ravi = await in_a_talk(club)
        await ravi.press("leave")
        again = await club.server.browser(like=ravi)
        await again.hello()
        await again.press("come_in")
        assert again.state["discussion"] and len(talks(club)) == 2


async def test_a_third_one_who_came_to_an_open_talk_has_had_theirs(tmp_path, made_night):
    async with apart(tmp_path, made_night) as club:
        meera, ravi = await in_a_talk(club)
        asha = await club.somebody("Asha", furthest=8)
        await asha.press("come_in")
        assert asha.state["discussion"]
        for one in (asha, ravi):
            await one.press("leave")
        await asha.press("come_in")
        assert asha.state["discussion"] is None


async def test_one_alone_gets_no_pass_and_two_do(tmp_path, made_night):
    async with apart(tmp_path, made_night) as club:
        meera = await club.somebody("Meera", "room", furthest=9)
        assert (await meera.press("pass", room="club"))["t"] == "sorry"
        ravi = await club.somebody("Ravi", "room")
        for one in (meera, ravi):
            assert (await one.press("pass", room="club"))["t"] == "pass"
        await ravi.press("leave")
        assert (await meera.press("pass", room="club"))["t"] == "sorry"


async def test_who_stays_behind_in_the_call_is_put_out_whatever_their_page_does(tmp_path, made_night):
    calls = Rooms()
    async with apart(tmp_path, made_night, calls=calls) as club:
        meera, ravi = await in_a_talk(club)
        room = club_room(club.server.link)
        calls.enter(room, identity(meera.id), identity(ravi.id))
        await club.live.minutes._look(1.0)
        assert room in calls.there, "two may talk"
        await ravi.press("leave")
        await until(lambda: identity(ravi.id) not in calls.there[room])
        await club.live.minutes._look(1.0)
        assert room not in calls.there


async def test_nobody_starts_the_book_there(tmp_path, made_night):
    async with apart(tmp_path, made_night) as club:
        _, ravi = await in_a_talk(club)
        club.live.moves.end_discussion(1, "quiet")
        assert (await ravi.press("start"))["t"] == "sorry" and club.store.club(1).count_ends is None


async def test_together_nothing_opens_by_itself_and_one_alone_has_the_call(tmp_path, made_night):
    async with at_the_door(tmp_path, made_night) as club:
        meera, ravi = await in_a_talk(club)
        assert talks(club) == [] and (await ravi.press("start"))["t"] == "ok"
        await ravi.press("leave")
        assert (await meera.press("pass", room="club"))["t"] == "pass"


async def test_a_day_whose_talking_is_used_up_opens_none(tmp_path, made_night):
    async with apart(tmp_path, made_night, minutes_a_club=0) as club:
        _, ravi = await in_a_talk(club)
        assert ravi.state["enough"] and talks(club) == []
