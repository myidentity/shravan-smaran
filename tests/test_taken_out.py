"""Whoever started a club takes somebody out of it, wherever that person is: what leaving does, by another's press. Through the whole server; `MESSAGES.md`, "Taking somebody out"."""

import pytest

from tests.made_night import FIRST, LAST
from tests.server_club_page import at_the_door
from tests.server_club_shelf import Shelf, running
from tests.server_letters import ASHA, MEERA, NIKHIL, last_told, told_until, writing

WAYS = ("together", "apart", "letters")
WORDS = "I would have been too shy as well. Zibbledorf!"


def as_way(club, kind):
    """The club that stands is of this way from now on."""
    club.store.write("UPDATE clubs SET kind = ?, writes = ? WHERE id = ?", "apart" if kind == "letters" else kind, kind == "letters", club.club.id)


async def takes_out(page, person):
    return (await page.press("take_out", person=person))["t"]


async def now(page):
    await page.press("here")
    return page.state


def everybody(club, number=1):
    return [(one.id, one.name, one.named) for one in club.store.people(number)]


# Who, and whom


@pytest.mark.parametrize("kind", WAYS)
async def test_who_started_a_club_of_any_way_takes_somebody_out_and_their_page_is_told_left(tmp_path, made_night, kind):
    async with writing(tmp_path, made_night) as club:
        asha, meera, nikhil = await club.three()
        as_way(club, kind)
        her = meera.id
        assert await takes_out(asha, her) == "ok"
        await meera.told_until("left")
        assert "replaced" not in [message["t"] for message in meera.told]
        for page in (asha, nikhil):
            assert MEERA not in [one["name"] for one in (await now(page))["page"]["people"]]
        after = club.store.person(her)
        assert club.store.club(after.club).alone and (after.home, after.inviter, after.named, after.furthest) == (None, 0, 0, LAST)


async def test_nobody_else_takes_anybody_out(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, nikhil = await club.three()
        before = club.rows("people")
        for person in (nikhil.id, meera.id, asha.id):
            assert await takes_out(meera, person) == "sorry"
        guest = await club.server.browser()
        await guest.hello()
        assert await takes_out(guest, nikhil.id) == "sorry" and club.rows("people") == before


async def test_she_does_not_take_herself_out_nor_anybody_of_another_club_nor_nobody(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, _ = await club.three()
        elsewhere = await club.server.reader()
        other = next(one.id for one in club.store.people(1))
        before = club.rows("people")
        for person in (asha.id, elsewhere.number, other, 999, None, "x", [meera.id], True, -1):
            assert await takes_out(asha, person) == "sorry", person
        assert club.rows("people") == before


async def test_she_does_it_at_the_clubs_door_and_not_from_the_room(tmp_path, made_night):
    async with at_the_door(tmp_path, made_night) as club:
        her, ravi = await club.who_started_it(), await club.somebody("Ravi")
        await her.press("come_in")
        assert await takes_out(her, ravi.id) == "sorry" and ravi.id in [one.id for one in club.store.people(1)]


async def test_a_name_that_waits_stays_as_it_is(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha = await club.started()
        before = everybody(club, club.club.id)
        waits = next(person for person, name, _ in before if name == MEERA)
        assert await takes_out(asha, waits) == "sorry" and everybody(club, club.club.id) == before


async def test_a_name_that_was_freed_waits_and_is_nobody_to_take_out(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, _ = await club.three()
        await asha.press("let_in_again", person=meera.id)
        assert await takes_out(asha, meera.id) == "sorry"


async def test_whoever_has_no_name_can_be_taken_out_too(tmp_path, made_night):
    async with at_the_door(tmp_path, made_night) as club:
        her, guest = await club.who_started_it(), await club.somebody("")
        assert await takes_out(her, guest.id) == "ok" and [one.name for one in club.store.people(1)] == ["Sunanda"]


async def test_in_a_club_of_the_apps_own_nobody_can(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        shelf = Shelf(server)
        shelf.ours()
        club = shelf.store.club(shelf.store.one("SELECT id FROM clubs WHERE door = 'ours'").id)
        zubeida, secret = shelf.joins(club, "Zubeida")
        farida, _ = shelf.joins(club, "Farida")
        page = await shelf.at_the_door(club, secret)
        assert await takes_out(page, farida) == "sorry" and len(shelf.store.people(club.id)) == 2


async def test_whoever_takes_her_place_takes_people_out_in_her_stead(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, nikhil = await club.three()
        await asha.press("leave_club")
        await meera.until(lambda state: state["you"]["inviter"])
        assert await takes_out(meera, nikhil.id) == "ok"


# Their name


@pytest.mark.parametrize("door", ["invited", "open", "shut"])
async def test_no_name_of_theirs_waits_at_the_door_again_also_not_one_that_was_given(tmp_path, made_night, door):
    async with writing(tmp_path, made_night) as club:
        asha, meera, _ = await club.three()
        club.store.write("UPDATE clubs SET door = ? WHERE id = ?", door, club.club.id)
        await takes_out(asha, meera.id)
        assert [name for _, name, _ in everybody(club, club.club.id)] == [ASHA, NIKHIL]


async def test_what_they_wrote_stays_with_their_name_and_is_nobodys_and_they_are_told_no_more_of_it(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, nikhil = await club.three(nikhil="en")
        await club.writes(meera, WORDS)
        await club.opens(meera)
        await club.opens(nikhil)
        await takes_out(asha, meera.id)
        assert club.rows("letters")[0].person is None and club.rows("letters_seen") and MEERA not in repr(club.rows("letters_seen"))
        told = await told_until(nikhil, lambda told: MEERA not in [one["name"] for one in told["readers"]])
        assert [(one["name"], one["words"]) for one in told["letters"]] == [(MEERA, WORDS)]
        since = len(meera.told)
        await club.writes(asha, "Another")
        assert {message["t"] for message in await meera.heard_since(since)} <= {"left", "sorry"} and "Another" not in repr(meera.told)


async def test_they_still_have_the_address_and_come_again_while_the_club_lets_anybody_in(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        shelf = Shelf(server)
        club = shelf.opens()
        person, secret = shelf.joins(club, "Zubeida")
        her, theirs = await shelf.at_the_door(club, shelf.secret), await shelf.at_the_door(club, secret)
        assert await takes_out(her, person) == "ok"
        await theirs.told_until("left")
        again = await shelf.at_the_door(club)
        assert (await again.press("be", code="en", name="Zubeida", own=secret))["t"] == "ok" and again.id == person
        await takes_out(her, person)
        assert (await her.press("set_door", door="shut"))["t"] == "ok"
        late = await shelf.at_the_door(club)
        assert late.state["door"]["shut"] and (await late.press("be", code="en", name="Zubeida", own=secret))["why"] == "shut"


# Wherever they are


async def test_from_the_middle_of_the_book_and_it_reads_on_for_the_others(tmp_path, made_night):
    async with at_the_door(tmp_path, made_night) as club:
        her, meera, ravi = await club.who_started_it(), await club.somebody("Meera", "room"), await club.somebody("Ravi", "room")
        await meera.press("start")
        await meera.until_place("reading")
        await ravi.until_place("reading")
        await meera.send(t="at", line=FIRST + 1)
        person = meera.id
        assert await takes_out(her, person) == "ok"
        await meera.told_until("left")
        assert await club.server.called("close", person) is None
        state = await ravi.until(lambda state: state["people"] == [])
        assert state["you"]["place"] == "reading"
        after = club.store.person(person)
        assert (after.place, after.in_book, after.furthest) == ("door", 0, FIRST + 1)


async def test_from_the_room_while_it_counts_and_the_count_goes_on_without_them(tmp_path, made_night):
    async with at_the_door(tmp_path, made_night) as club:
        her, meera, ravi = await club.who_started_it(), await club.somebody("Meera", "room"), await club.somebody("Ravi", "room")
        await meera.press("start")
        person = meera.id
        assert await takes_out(her, person) == "ok"
        await meera.told_until("left")
        await club.server.called("put out", person)
        await ravi.until_place("reading")
        assert club.store.person(person).place == "door" and club.store.person(ravi.id).place == "reading"


async def test_the_last_one_in_the_room_takes_the_count_along(tmp_path, made_night):
    async with at_the_door(tmp_path, made_night) as club:
        her, meera = await club.who_started_it(), await club.somebody("Meera", "room")
        await meera.press("start")
        await takes_out(her, meera.id)
        await meera.told_until("left")
        await now(her)
        assert club.store.club(1).count_ends is None


async def test_from_a_talk_which_goes_on_for_two_and_ends_for_one(tmp_path, made_night):
    async with at_the_door(tmp_path, made_night) as club:
        her = await club.who_started_it()
        meera, ravi, nikhil = [await club.somebody(name, "room", furthest=8) for name in ("Meera", "Ravi", "Nikhil")]
        await ravi.press("discuss")
        await takes_out(her, meera.id)
        await meera.told_until("left")
        state = await ravi.until(lambda state: [one["name"] for one in state["people"]] == ["Nikhil"])
        assert state["discussion"]
        await takes_out(her, nikhil.id)
        assert (await ravi.until(lambda state: state["discussion"] is None))["over"] == "one_left"


async def test_from_her_own_book_which_she_reads_on_undisturbed_and_no_light_burns_there(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, nikhil = await club.three()
        own = await club.own_book(meera)
        her = club.store.reader_of(meera.secret).id
        await own.press("restart", way="ear")
        await own.send(t="at", line=FIRST + 2)
        await club.writes(nikhil, WORDS)
        await own.told_until("club_light")
        assert (await takes_out(asha, her)) == "ok"
        await own.told_until("left")
        await now(own)
        assert own.you["place"] == "reading" and own.you["line"] == FIRST + 2 and "replaced" not in [message["t"] for message in own.told]
        assert last_told(own, "club_light")["on"] is False or own.state["club_light"] is False
        assert (await own.press("pause"))["t"] == "ok" and (await own.press("go_on", way="ear"))["t"] == "ok"
        assert club.store.club(club.store.person(her).club).alone and club.store.person(her).own_road == 0
        assert MEERA not in [one["name"] for one in (await now(asha))["page"]["people"]]


async def test_what_she_asks_aloud_at_her_own_book_goes_on(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, _ = await club.three()
        own = await club.own_book(meera)
        her = club.store.reader_of(meera.secret).id
        await own.press("go_on", way="ear", night=2)
        assert (await own.press("ask"))["t"] == "ok"
        await takes_out(asha, her)
        await own.told_until("left")
        assert club.live.her_calls.is_awake(her) and (await own.press("pass", room="own"))["t"] == "pass"


async def test_whoever_has_no_page_open_is_taken_out_and_is_told_so_when_they_come_back(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, _ = await club.three()
        her = meera.id
        await meera.socket.close()
        await asha.press("here")
        assert await takes_out(asha, her) == "ok"
        back = await club.server.browser(like=meera)
        assert (await back.hello())["t"] == "sorry" and [message["t"] for message in back.told] == ["left", "sorry"]


async def test_all_of_it_or_nothing(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, _ = await club.three()
        await club.writes(meera, WORDS)
        people, letters = club.rows("people"), club.rows("letters")
        club.store.write("CREATE TRIGGER full BEFORE UPDATE OF club ON people BEGIN SELECT RAISE(ABORT, 'full'); END")
        assert await takes_out(asha, meera.id) == "sorry" and "left" not in [message["t"] for message in meera.told]
        assert (club.rows("people"), club.rows("letters")) == (people, letters)
