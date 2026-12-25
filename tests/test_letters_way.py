"""The third way of a club: apart, and they write to each other. No day, no hour, no room, no call."""

import pytest

from server.ways import way_of
from tests.server_letters import ASHA, MEERA, WANTED, writing
from tests.server_visitor import visitor


async def test_it_is_started_on_the_page_and_every_page_is_told_the_way(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        her = await club.started()
        guest = await club.server.browser()
        await guest.hello()
        assert (club.club.kind, club.club.writes, way_of(club.club)) == ("apart", 1, "letters")
        assert her.state["club"]["kind"] == guest.state["club"]["kind"] == "letters"


async def test_it_has_no_hour_whatever_was_sent(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        for hour in ({"days": 2, "half_hour": 40}, {"days": -3}, "tonight"):
            her = await club.started(name=f"With {hour}", hour=hour)
            assert club.club.hour is None and her.state["club"]["hour"] is None


@pytest.mark.parametrize("second", ["letters", "apart", "together"])
async def test_the_same_press_twice_is_one_club_and_another_way_is_none(tmp_path, made_night, second):
    async with writing(tmp_path, made_night) as club:
        page = await visitor(club.server)
        await page.hello()
        assert (await page.press("start_club", **WANTED))["t"] == "ok"
        answer = await page.press("start_club", **{**WANTED, "kind": second})
        links = {message["link"] for message in page.told if message["t"] == "started"}
        made = club.server.stored("SELECT count(*) FROM clubs WHERE name = 'Sunday readers'")[0][0]
        assert (len(links), made) == (1, 1) and answer.get("why") == (None if second == "letters" else "in_club")


async def test_a_club_that_reads_apart_is_not_the_one_that_writes(tmp_path, made_night):
    """The same name a moment later, the other way round: it is not taken for the press before."""
    async with writing(tmp_path, made_night) as club:
        page = await visitor(club.server)
        await page.hello()
        await page.press("start_club", **{**WANTED, "kind": "apart"})
        assert (await page.press("start_club", **WANTED))["why"] == "in_club"


async def test_no_hour_can_be_set_later(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        her = await club.started()
        for hour in ({"days": 2, "half_hour": 40}, {}):
            assert (await her.press("set_hour", **hour))["t"] == "sorry"
        assert club.club.hour is None


async def test_nobody_comes_into_its_room_no_pass_is_given_and_no_worker_sent(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, _ = await club.three()
        for page in (asha, meera):
            for t, what in (
                ("come_in", {}), ("come_in", {"name": "Me"}), ("start", {}), ("go_on", {}), ("ask", {}), ("discuss", {}), ("join", {}), ("call_svaram", {}),
                ("pass", {"room": "club"}), ("pass", {"room": "own"}),
            ):  # fmt: skip
                assert (await page.press(t, **what))["t"] == "sorry", t
            assert page.state["you"]["place"] == "door"
        assert club.server.calls.done == [] and club.store.in_room(club.club.id) == []


async def test_its_room_is_closed_should_anybody_ever_be_in_it(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, _ = await club.three()
        for page in (asha, meera):
            club.store.set_place(page.id, "room")
        assert not club.live.club_page.may_be_open(club.club.id)
        assert (await asha.press("pass", room="club"))["t"] == "sorry" and (await asha.press("start"))["t"] == "sorry"


async def test_nobody_becomes_a_person_there_by_a_language_alone(tmp_path, made_night):
    """That way in is for a club which the command has made, and such a one never writes: whoever has said no name is a guest at the door."""
    async with writing(tmp_path, made_night) as club:
        await club.started()
        guest = await club.server.browser()
        await guest.hello()
        assert (await guest.press("language", code="en"))["t"] == "sorry" and guest.state["you"] is None


async def test_who_is_in_it_reads_on_in_her_own_book(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        meera = (await club.three(finished=False))[1]
        own = await club.own_book(meera)
        assert (await own.press("go_on", way="ear"))["t"] == "ok" and own.you["place"] == "reading"
        assert (await own.press("ask"))["t"] == "ok"


async def test_its_people_say_in_which_language_they_read(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha = await club.started()
        await club.comes(MEERA, "kn")
        await asha.until(lambda state: state["page"]["people"][0]["in"])
        assert [(one["name"], one["language"]) for one in asha.state["page"]["people"]] == [(MEERA, "kn"), ("Nikhil", None)]
        assert asha.state["you"]["name"] == ASHA
