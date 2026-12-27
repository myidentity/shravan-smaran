"""Starting a club and coming in at its door, through the server: who is told what, and which page is let go."""

import asyncio
import json

from server.app import LIVE
from server.pages import EVENING, Page
from server.starting import Starting
from tests.server_club import Clock
from tests.server_visitor import visitor as visitor_of_the_evening
from tests.server_web import running

WANTED = {
    "t": "start_club", "n": 7, "code": "en", "kind": "together", "name": "Sunday readers", "her": {"name": "Asha", "colour": 0},
    "friends": [{"name": "Meera", "colour": 1}, {"name": "Rajesh", "colour": 2}], "hour": None,
}  # fmt: skip


def told(page):
    """What has been said to this page since the last look."""
    messages = []
    while not page.out.empty():
        messages.append(json.loads(page.out.get_nowait()))
    return messages


def visitor(server, her=None):
    """A page of `/club` that has said hello. `her`: the number of her own row."""
    page = server.app[LIVE].opened("127.0.0.1")
    page.road, page.word, page.her = EVENING, "her-page", her
    return page


def start(server, her=None, **other):
    """What her page is told for the press."""
    page = visitor(server, her)
    server.app[LIVE].take(page, json.dumps({**WANTED, **other}))
    return told(page)


async def club_with_names(server, **other):
    """A club started on a page: a browser at its door, nobody there yet."""
    messages = start(server, **other)
    server.link = next(message["link"] for message in messages if message["t"] == "started")
    server.secret = next((message["secret"] for message in messages if message["t"] == "who"), None)
    return await at_the_door(server)


async def at_the_door(server):
    page = await server.browser()
    await page.hello()
    return page


def number(page, name):
    return next(one["id"] for one in page.state["door"]["names"] if one["name"] == name)


def names(page):
    return [(one["name"], one["taken"]) for one in page.state["door"]["names"]]


# Starting


async def test_nobody_yet_becomes_somebody_and_is_given_the_clubs_link(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        who, started, ok = start(server)
        assert (who["t"], started["t"], ok) == ("who", "started", {"t": "ok", "n": 7})
        page = await server.http.get(f"{server.address}/c/{started['link']}")
        assert page.status == 200
        server.link = started["link"]
        her = await server.browser()
        await her.hello(secret=who["secret"])
        you, club = her.state["you"], her.state["club"]
        assert (you["name"], you["inviter"], you["place"], club["name"], club["kind"]) == ("Asha", True, "door", "Sunday readers", "together")
        assert her.state["door"] is None


async def test_she_who_reads_alone_starts_it_with_her_own_row_and_her_other_page_is_let_go(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        reader = await server.reader()
        await reader.press("ask")
        messages = start(server, her=reader.number)
        assert [message["t"] for message in messages] == ["started", "ok"]
        assert (await reader.press("go_on", way="ear"))["t"] == "sorry" and "replaced" in [message["t"] for message in reader.told]
        await server.called("close", reader.number)
        assert server.stored("SELECT own_road, place FROM people WHERE id = ?", reader.number) == [(0, "door")]
        back = await server.alone(like=reader)
        await back.hello()
        assert back.you["place"] == "door" and server.stored("SELECT own_road FROM people WHERE id = ?", reader.number) == [(1,)]


async def test_why_none_can_be_started_is_told_and_no_word_more(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        reader = await server.reader()
        start(server, her=reader.number)
        assert start(server, her=reader.number, name="Another") == [{"t": "sorry", "n": 7, "why": "in_club"}]
        assert start(server, her={}, friends=None) == [{"t": "sorry", "n": 7}]
        assert start(server, name="") == [{"t": "sorry", "n": 7, "why": "name"}]
        assert start(server, hour={"days": 9, "half_hour": 40}) == [{"t": "sorry", "n": 7, "why": "hour"}]
        page = visitor(server)
        page.word = None
        server.app[LIVE].take(page, json.dumps(WANTED))
        assert told(page) == [{"t": "sorry", "n": 7}], "no hello yet"


async def test_the_first_screen_is_told_in_which_club_she_is_and_what_day_it_is(tmp_path, made_night):
    async with running(tmp_path, made_night, clock=Clock(1_800_000_000.0)) as server:
        reader = await server.reader()
        live = server.app[LIVE]
        assert isinstance(live.starting, Starting)
        her = lambda: live.store.person(reader.number)  # noqa: E731
        india = {"weekday": 4, "half_hours": 27}  # a Friday, half past one
        assert live.starting.told(None) == live.starting.told(her()) == {"clubs": True, "club": None, "india": india}
        start(server, her=reader.number)
        assert live.starting.told(her())["club"] == {"name": "Sunday readers", "ours": None}


# At the door


async def test_a_door_is_told_the_names_and_which_are_taken_and_nothing_else_of_anybody(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        door = await club_with_names(server)
        assert names(door) == [("Meera", False), ("Rajesh", False)]
        assert door.state["door"]["free"] == list(range(3, 12)) and door.state["door"]["full"] is False
        assert all(set(one) == {"id", "name", "colour", "taken"} for one in door.state["door"]["names"])
        assert door.state["club"]["inviter"]["name"] == "Asha" and door.state["people"] == [] and door.state["page"] is None


async def test_who_takes_a_name_is_somebody_and_every_other_door_learns_it(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        door, other = await club_with_names(server), await at_the_door(server)
        meera = number(door, "Meera")
        assert (await door.press("be", code="kn", who=meera))["t"] == "ok"
        assert [message["t"] for message in door.told][-3:] == ["who", "state", "ok"]
        you = door.state["you"]
        assert (you["id"], you["name"], you["language"], you["place"], door.state["door"]) == (meera, "Meera", "kn", "door", None)
        while names(other) != [("Meera", True), ("Rajesh", False)]:
            await other.next()
        again = await server.browser(like=door)
        await again.hello()
        assert again.state["you"]["id"] == meera
        assert (await again.press("come_in"))["t"] == "ok" and again.state["you"]["place"] == "room"


async def test_of_two_who_press_one_name_at_once_one_has_it_and_the_other_is_told_and_chooses_again(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        doors = [await club_with_names(server), await at_the_door(server)]
        rajesh = number(doors[0], "Rajesh")
        answers = await asyncio.gather(*(door.press("be", code="en", who=rajesh) for door in doors))
        assert sorted(answer["t"] for answer in answers) == ["ok", "sorry"]
        late, no = next((door, answer) for door, answer in zip(doors, answers, strict=True) if answer["t"] == "sorry")
        assert no["why"] == "taken" and late.state["you"] is None and late.secret is None
        assert (await late.press("be", code="en", who=number(late, "Meera")))["t"] == "ok" and late.state["you"]["name"] == "Meera"


async def test_two_guests_who_come_at_the_same_moment_with_one_figure_have_two(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        doors = [await club_with_names(server), await at_the_door(server)]
        await asyncio.gather(*(door.press("be", code="en", name="Anu", colour=5) for door in doors))
        assert sorted(door.state["you"]["colour"] for door in doors) == [5, 6]
        figures = [row[0] for row in server.stored("SELECT colour FROM people WHERE club = (SELECT id FROM clubs WHERE link = ?)", server.link)]
        assert len(figures) == len(set(figures)) == 5


async def test_a_guest_who_has_read_alone_brings_her_place_and_keeps_her_browsers_secret(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        door, reader = await club_with_names(server), await server.reader()
        await reader.send(t="at", line=9)
        await reader.press("here")
        meera = number(door, "Meera")
        assert (await door.press("be", code="en", who=meera, own=reader.secret))["t"] == "ok"
        assert "who" not in [message["t"] for message in door.told], "she has a secret already"
        assert (door.state["you"]["id"], door.state["you"]["line"], door.state["you"]["name"]) == (reader.number, 9, "Meera")
        assert (await reader.press("go_on", way="ear"))["t"] == "sorry", "her page at her own book is let go"
        other = await at_the_door(server)
        assert names(other) == [("Meera", True), ("Rajesh", False)]


async def test_a_phone_that_two_people_share_hands_nothing_of_the_one_to_the_other(tmp_path, made_night):
    """ "No, I am new": her page does not send the secret that it holds."""
    async with running(tmp_path, made_night) as server:
        door, reader = await club_with_names(server), await server.reader()
        await door.press("be", code="en", who=number(door, "Meera"))
        assert door.state["you"]["id"] != reader.number and door.secret != reader.secret
        assert (await reader.press("go_on", way="eye"))["t"] == "ok", "the one who reads alone reads on"


async def test_why_nobody_can_come_in_is_told(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        reader = await server.reader()
        start(server, her=reader.number)
        door = await club_with_names(server, friends=[{"name": f"Friend {n}", "colour": n} for n in range(1, 12)])
        assert door.state["door"]["full"] is True and door.state["door"]["free"] == []
        assert (await door.press("be", code="en", name="Anu", colour=1))["why"] == "full"
        assert (await door.press("be", code="en", who=number(door, "Friend 1"), own=reader.secret))["why"] == "in_club"
        assert "why" not in await door.press("be", code="en", who=1)
        assert (await door.press("be", code="en", who=number(door, "Friend 1")))["t"] == "ok"


async def test_who_is_somebody_already_cannot_become_somebody_else(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        door = await club_with_names(server)
        rajesh = number(door, "Rajesh")
        await door.press("be", code="en", who=number(door, "Meera"))
        assert (await door.press("be", code="en", who=rajesh))["t"] == "sorry" and door.state["you"]["name"] == "Meera"


async def test_everybody_is_here_only_when_the_names_that_wait_have_come_too(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        door = await club_with_names(server)
        her = await server.browser()
        await her.hello(secret=server.secret)
        for page, who in ((her, None), (door, number(door, "Meera"))):
            if who:
                await page.press("be", code="en", who=who)
            await page.press("come_in")
        assert door.state["you"]["place"] == "room" and door.state["all_here"] is False, "Rajesh has not come"
        third = await at_the_door(server)
        await third.press("be", code="en", who=number(third, "Rajesh"))
        await third.press("come_in")
        assert third.state["all_here"] is True


async def test_a_club_of_the_command_works_as_before_for_its_inviter_and_has_no_names_at_its_door(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        guest = await at_the_door(server)
        assert guest.state["door"] == {"names": [], "free": list(range(1, 12)), "full": False, "shut": False}
        his = await server.inviter()
        assert his.state["you"]["inviter"] and his.state["you"]["place"] == "room"
        assert (await guest.press("be", code="en", name="", colour=9))["t"] == "ok"
        assert (guest.state["you"]["name"], guest.state["you"]["colour"], guest.state["you"]["place"]) == ("", 9, "door")


def test_a_page_belongs_to_nobody_until_it_says_hello():
    assert Page().her is None


async def test_from_the_first_screen_of_the_open_evening_to_the_clubs_page(tmp_path, made_night):
    """The whole way of a page of `/club`: her hello, the visit, the press, and the club's address with the secret she was just given."""
    async with running(tmp_path, made_night) as server:
        page = await visitor_of_the_evening(server)
        await page.hello()
        assert page.state["clubs"] is True and page.state["club"] is None and set(page.state["india"]) == {"weekday", "half_hours"}
        assert (await page.press(**{key: value for key, value in WANTED.items() if key != "n"}))["t"] == "ok"
        server.link = next(message["link"] for message in page.told if message["t"] == "started")
        assert (await page.press("join_now", code="en"))["t"] == "ok", "the evening is there for her as before"
        her = await server.browser()
        await her.hello(secret=page.secret)
        assert her.state["you"]["name"] == "Asha" and her.state["you"]["inviter"]
        back = await visitor_of_the_evening(server, like=page)
        await back.hello()
        assert back.state["t"] == "state", "she is in her evening"
        await back.press("leave")
        assert back.state["club"] == {"name": "Sunday readers", "ours": None}
        assert (await back.press(**{**{key: value for key, value in WANTED.items() if key != "n"}, "name": "Another"}))["why"] == "in_club"


async def test_in_the_middle_of_an_evening_no_club_is_started(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        page = await (await visitor_of_the_evening(server)).join()
        assert (await page.press(**{key: value for key, value in WANTED.items() if key != "n"}))["t"] == "sorry"
