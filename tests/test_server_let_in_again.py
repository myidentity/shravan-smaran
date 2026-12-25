"""Somebody cannot get in under her own name: a new phone, or another one pressed it. She who started the club lets her in again. The name has no browser then; place and
the night's cards stay, and what was asked under it is deleted, so that nobody who takes the name reads it."""

import pytest

from server.settings import own_room
from tests.made_night import LAST
from tests.server_cards import asked
from tests.server_club_page import at_the_door
from tests.server_web import StandInCalls

SECRET_WORDS = "Whose key is zibbledorf?"


async def meera_has_read(club, place="door"):
    """Sunanda's page, and Meera, who has finished the night, has its cards and has asked two things."""
    her, meera = await club.who_started_it(), await club.somebody("Meera", place, furthest=LAST)
    club.live.cards.look(meera.id)
    for day, words in enumerate((SECRET_WORDS, "And the well?")):
        asked(club.store.db, meera.id, words, club.live.clock() - 86400 * (day + 1))
    club.live.cards.look(meera.id)
    return her, meera


def cards_of(club, person):
    rows = club.store.all("SELECT * FROM my_cards WHERE person = ?", person)
    return sum(row.card is not None for row in rows), sum(row.question is not None for row in rows)


def rows_of(club, table, person):
    return club.server.stored(f"SELECT count(*) FROM {table} WHERE person = ?", person)[0][0]


async def freed(club, her, person):
    assert (await her.press("let_in_again", person=person))["t"] == "ok"


async def test_her_place_and_the_nights_cards_stay_and_what_she_asked_is_gone(tmp_path, made_night):
    async with at_the_door(tmp_path, made_night) as club:
        her, meera = await meera_has_read(club)
        assert cards_of(club, meera.id) == (3, 2)
        club.store.write("UPDATE my_cards SET rung = 2 WHERE person = ? AND card IS NOT NULL", meera.id)
        before = club.store.person(meera.id)
        await freed(club, her, meera.id)
        after = club.store.person(meera.id)
        assert (after.name, after.colour, after.line, after.furthest) == ("Meera", before.colour, before.line, LAST)
        assert cards_of(club, meera.id) == (3, 0) and club.store.one("SELECT min(rung) AS rung FROM my_cards WHERE person = ?", meera.id).rung == 2
        assert (rows_of(club, "asks", meera.id), rows_of(club, "questions", meera.id)) == (0, 0)


async def test_the_name_waits_at_the_door_and_the_old_browser_is_nobody_there(tmp_path, made_night):
    async with at_the_door(tmp_path, made_night) as club:
        her, meera = await meera_has_read(club)
        await freed(club, her, meera.id)
        row = club.store.person(meera.id)
        assert (row.place, row.named, row.page) == ("door", 1, None)
        assert not (await club.others(her))["Meera"]["in"]
        again = await club.server.browser(like=meera)
        await again.hello()
        assert again.state["you"] is None


async def test_her_open_page_is_let_go_at_once_and_does_nothing_more(tmp_path, made_night):
    async with at_the_door(tmp_path, made_night) as club:
        her, meera = await meera_has_read(club, place="room")
        await freed(club, her, meera.id)
        await meera.told_until("replaced")
        assert (await meera.press("come_in"))["t"] == "sorry" and (await meera.press("cards"))["t"] == "sorry"
        await club.server.called("put out", meera.id)
        assert club.store.person(meera.id).place == "door"


@pytest.mark.parametrize("way", ["eye", "ear"])
async def test_her_own_book_with_that_secret_is_gone_too_and_begins_anew_there(tmp_path, made_night, way):
    async with at_the_door(tmp_path, made_night) as club:
        her, meera = await meera_has_read(club)
        own = await club.server.alone()
        await own.hello(secret=meera.secret)
        await own.press("restart", way=way)
        await freed(club, her, meera.id)
        await own.told_until("replaced")
        assert (await own.press("pause"))["t"] == "sorry"
        again = await club.server.alone(like=meera)
        await again.hello()
        assert again.you is None
        assert (await again.press("begin", code="en", way="eye"))["t"] == "ok"
        assert again.numbers[1] < LAST and club.store.person(meera.id).furthest == LAST, "somebody else from now on"


class Rooms(StandInCalls):
    async def close_own_room(self, link, person):
        self.done.append(("closed", own_room(link, person)))


async def test_a_call_of_hers_at_her_own_address_is_closed(tmp_path, made_night):
    async with at_the_door(tmp_path, made_night, calls=Rooms()) as club:
        her, meera = await meera_has_read(club)
        own = await club.server.alone()
        await own.hello(secret=meera.secret)
        await own.press("restart", way="ear")
        await own.press("ask")
        home = club.store.home_of(meera.id)
        await freed(club, her, meera.id)
        await club.server.called("closed", own_room(home.link, meera.id))
        assert not club.live.her_calls.may_be_open(meera.id)


async def test_the_others_of_a_talk_see_her_go(tmp_path, made_night):
    async with at_the_door(tmp_path, made_night) as club:
        her, meera = await meera_has_read(club, place="room")
        ravi = await club.somebody("Ravi", "room", furthest=8)
        await ravi.press("discuss")
        await freed(club, her, meera.id)
        await ravi.until(lambda state: state["people"] == [] and state["discussion"] is None)
        assert ravi.state["over"] == "one_left"


async def test_nobody_is_freed_but_by_who_started_the_club_and_never_she_herself(tmp_path, made_night):
    async with at_the_door(tmp_path, made_night) as club:
        her, meera = await meera_has_read(club)
        ravi = await club.somebody("Ravi")
        nobody, inviter = await club.server.browser(), her.state["you"]["id"]
        await nobody.hello()
        for page, person in ((ravi, meera.id), (meera, meera.id), (nobody, meera.id), (her, inviter), (her, 999), (her, None), (her, "1"), (her, 2**70)):
            assert (await page.press("let_in_again", person=person))["t"] == "sorry", person
        assert cards_of(club, meera.id) == (3, 2) and (await club.others(her))["Meera"]["in"]


async def test_nor_somebody_of_another_club_nor_a_name_that_waits_nor_a_guest_without_a_name(tmp_path, made_night):
    async with at_the_door(tmp_path, made_night) as club:
        her, guest = await club.who_started_it(), await club.somebody("")
        other = await club.server.reader()
        club.store.write("INSERT INTO people (club, name, colour, line, furthest, named) VALUES (1, 'Anu', 5, 4, 3, 1)")
        waits = club.store.one("SELECT id FROM people WHERE name = 'Anu'").id
        for person in (guest.id, other.number, waits):
            assert (await her.press("let_in_again", person=person))["t"] == "sorry"


async def test_all_of_it_or_nothing(tmp_path, made_night):
    """The store fails at the last step: she has her browser, her questions and her page still."""
    async with at_the_door(tmp_path, made_night) as club:
        her, meera = await meera_has_read(club)
        club.store.write("CREATE TRIGGER full BEFORE UPDATE OF named ON people BEGIN SELECT RAISE(ABORT, 'full'); END")
        assert (await her.press("let_in_again", person=meera.id))["t"] == "sorry"
        assert cards_of(club, meera.id) == (3, 2) and rows_of(club, "questions", meera.id) == 2
        assert (await meera.press("come_in"))["t"] == "ok"


@pytest.mark.parametrize("long_away", [False, True])
async def test_who_has_read_alone_takes_a_name_that_was_freed_and_nobody_loses_a_place_or_a_card(tmp_path, made_night, long_away):
    """She brings a row of her own. The one that was freed has been in the club and has a history: it stands apart from then on, with all that was left to it."""
    async with at_the_door(tmp_path, made_night) as club:
        her, meera = await meera_has_read(club)
        if long_away:
            club.store.set_been(meera.id, False)  # her place was somebody else's for a while
        meera_was = club.store.person(meera.id)
        reader = await club.server.reader()
        club.store.set_numbers(reader.number, LAST - 1, LAST)
        club.live.cards.look(reader.number)
        asked(club.store.db, reader.number, "Is it her own?", club.live.clock() - 86400)
        club.live.cards.look(reader.number)
        assert cards_of(club, reader.number) == (3, 1)
        await freed(club, her, meera.id)

        door = await club.server.browser()
        await door.hello()
        assert [(one["id"], one["taken"]) for one in door.state["door"]["names"]] == [(meera.id, False)]
        assert (await door.press("be", code="en", who=meera.id, own=reader.secret))["t"] == "ok"

        row = club.store.person(reader.number)
        assert (door.id, row.name, row.colour, row.line, row.furthest) == (reader.number, "Meera", meera_was.colour, LAST - 1, LAST)
        assert cards_of(club, reader.number) == (3, 1) and rows_of(club, "questions", reader.number) == 1
        assert [one.name for one in club.store.people(row.club)].count("Meera") == 1
        apart = club.store.person(meera.id)
        assert apart is not None and (apart.line, apart.furthest) == (meera_was.line, LAST) and cards_of(club, meera.id) == (3, 0)
        assert club.store.club(apart.club).alone and club.store.held(apart.club) == set(), "no browser opens it"

        await door.press("cards")
        shown = next(message for message in reversed(door.told) if message["t"] == "cards")
        assert shown["finished"] and shown["cards"] and SECRET_WORDS not in str(door.told)
        assert rows_of(club, "questions", meera.id) == 0 and SECRET_WORDS not in "\n".join(club.store.db.iterdump())
