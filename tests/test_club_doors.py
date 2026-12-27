"""The door of a club that anybody may find: whom it tells nobody's name, whom it lets in, and what whoever started it can make of it. Through the whole server."""

import json

import pytest

from tests.server_club_shelf import ABOUT, Shelf, running

DOORS = ("open", "off", "shut", "ours")


@pytest.fixture
async def shelf(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        yield Shelf(server)


def with_door(shelf, door, **about):
    club = shelf.opens("Late readers", **about)
    shelf.joins(club, "Zubeida")
    shelf.store.write("UPDATE clubs SET door = ? WHERE id = ?", door, club.id)
    return shelf.store.club(club.id)


# Whoever is nobody there yet


@pytest.mark.parametrize("kind", ["together", "apart", "letters"])
@pytest.mark.parametrize("door", DOORS)
async def test_whoever_is_nobody_there_yet_is_told_no_name_in_no_message(shelf, door, kind):
    club = with_door(shelf, door, kind=kind)
    page = await shelf.at_the_door(club)
    shelf.live.tell_club(club.id)
    await page.press("here")
    told = json.dumps(page.told)
    assert "Asha" not in told and "Zubeida" not in told
    assert page.state["club"] == {"name": "Late readers", "kind": kind, "hour": None, "inviter": None, "door": door, "about": ABOUT}
    assert page.state["door"]["names"] == [] and page.state["door"]["shut"] == (door == "shut")
    assert page.state["people"] == [] and page.state["page"] is None


async def test_by_invitation_the_door_tells_what_it_always_has(shelf):
    page = await shelf.at_the_door(shelf.invites("Four from school"))
    assert page.state["club"]["inviter"]["name"] == "Asha" and [one["name"] for one in page.state["door"]["names"]] == ["Nikhil"]
    assert (page.state["club"]["door"], page.state["club"]["about"], page.state["door"]["shut"]) == ("invited", None, False)


@pytest.mark.parametrize("door", ["open", "off", "ours"])
async def test_they_come_in_under_a_name_of_their_own_and_then_they_see_who_is_there(shelf, door):
    page = await shelf.at_the_door(with_door(shelf, door))
    assert (await page.press("be", code="en", name="Farida", colour=4))["t"] == "ok"
    await page.press("here")
    assert page.state["you"]["name"] == "Farida" and {one["name"] for one in page.state["page"]["people"]} == {"Asha", "Zubeida"}


async def test_nobody_new_comes_in_where_it_is_shut_and_whoever_is_in_it_still_does(shelf):
    club = shelf.opens("Late readers")
    _, secret = shelf.joins(club, "Zubeida")
    shelf.store.write("UPDATE clubs SET door = 'shut' WHERE id = ?", club.id)
    page = await shelf.at_the_door(club)
    assert await page.press("be", code="en", name="Farida", colour=4) == {"t": "sorry", "n": page.n, "why": "shut"}
    assert len(shelf.store.people(club.id)) == 2
    assert (await shelf.at_the_door(club, secret)).state["you"]["name"] == "Zubeida"


@pytest.mark.parametrize("door", DOORS)
async def test_only_a_language_makes_nobody_a_guest_there_who_would_be_told_the_names(shelf, door):
    club = with_door(shelf, door, kind="together")
    page = await shelf.at_the_door(club)
    assert (await page.press("language", code="en"))["t"] == "sorry"
    assert len(shelf.store.people(club.id)) == 2 and page.state["you"] is None


async def test_no_name_is_ever_made_to_wait_at_such_a_door(shelf):
    club = shelf.opens("Late readers")
    person, _ = shelf.joins(club, "Zubeida")
    page = await shelf.at_the_door(club, shelf.secret)
    assert (await page.press("let_in_again", person=person))["t"] == "sorry"
    assert not any(one.named for one in shelf.store.people(club.id)) and person in shelf.store.held(club.id)


# What whoever started it can make of it


async def test_who_started_it_takes_it_off_puts_it_back_shuts_it_and_opens_it_again(shelf):
    club = shelf.opens("Late readers")
    page = await shelf.at_the_door(club, shelf.secret)
    for door, offered, stands in (("off", ["open", "shut"], False), ("open", ["off", "shut"], True), ("shut", ["off"], False), ("off", ["open", "shut"], False)):
        assert (await page.press("set_door", door=door))["t"] == "ok"
        assert (page.state["club"]["door"], page.state["page"]["doors"]) == (door, offered)
        assert (await shelf.names() == ["Late readers"]) == stands
    assert (await page.press("set_door", door="off"))["t"] == "ok", "the press before, whose answer was lost"


async def test_a_club_that_is_shut_does_not_come_onto_the_shelf_by_one_press(shelf):
    page = await shelf.at_the_door(shelf.opens("Late readers"), shelf.secret)
    await page.press("set_door", door="shut")
    assert (await page.press("set_door", door="open"))["t"] == "sorry" and page.state["club"]["door"] == "shut"


@pytest.mark.parametrize("wanted", ["open", "off", "shut", "ours", "invited", None, 1])
async def test_a_club_by_invitation_never_comes_onto_the_shelf_by_anybody(shelf, wanted):
    club = shelf.invites("Four from school")
    page = await shelf.at_the_door(club, shelf.secret)
    assert page.state["you"]["inviter"] and page.state["page"]["doors"] is None
    assert (await page.press("set_door", door=wanted))["t"] == "sorry"
    assert shelf.store.club(club.id).door == "invited" and await shelf.names() == []


@pytest.mark.parametrize("wanted", ["invited", "ours", None, 1, "", ["off"]])
async def test_only_the_doors_that_are_offered_can_be_set(shelf, wanted):
    page = await shelf.at_the_door(shelf.opens("Late readers"), shelf.secret)
    assert (await page.press("set_door", door=wanted))["t"] == "sorry" and page.state["club"]["door"] == "open"


@pytest.mark.parametrize("door", ["off", "shut", "open"])
async def test_nobody_else_sets_it_and_nobody_else_is_offered_it(shelf, door):
    club = shelf.opens("Late readers")
    _, secret = shelf.joins(club, "Zubeida")
    page = await shelf.at_the_door(club, secret)
    assert page.state["page"]["doors"] is None
    assert (await page.press("set_door", door=door))["t"] == "sorry" and shelf.store.club(club.id).door == "open"


async def test_in_a_club_of_the_apps_own_nobody_can_set_anything(shelf):
    shelf.ours()
    club = shelf.store.club(shelf.store.one("SELECT id FROM clubs WHERE door = 'ours'").id)
    _, secret = shelf.joins(club, "Zubeida")
    page = await shelf.at_the_door(club, secret)
    assert page.state["club"]["inviter"] is None and page.state["page"]["doors"] is None and not page.state["you"]["inviter"]
    assert (await page.press("set_door", door="off"))["t"] == "sorry"
    assert (await page.press("leave_club"))["t"] == "ok"
    assert club.name in await shelf.names(), "it stays when everybody has left it"
