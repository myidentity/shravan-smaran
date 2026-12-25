"""Leaving a club: she keeps her place, her cards and what she asked; what she wrote stays with the others; and nobody's page breaks. Through the whole server."""

import json

import pytest

from server.app import LIVE
from tests.made_night import FIRST, LAST
from tests.server_cards import asked
from tests.server_club_page import at_the_door
from tests.server_letters import ASHA, MEERA, NIKHIL, WANTED, told_until, writing
from tests.server_visitor import visitor
from tests.server_web import StandInCalls, running

WORDS = "I would have been too shy as well. Zibbledorf!"
WAYS = ("together", "apart", "letters")


def as_way(club, kind):
    """The club that stands is of this way from now on."""
    club.store.write("UPDATE clubs SET kind = ?, writes = ? WHERE id = ?", "apart" if kind == "letters" else kind, kind == "letters", club.club.id)


async def leaves(page):
    assert (await page.press("leave_club"))["t"] == "ok", page.told[-1]
    await page.told_until("left")


async def now(page):
    """What stands on it after everything that was told until now."""
    await page.press("here")
    return page.state


def names(club):
    return [one.name for one in club.store.people(club.club.id)]


# What stays hers


@pytest.mark.parametrize("kind", WAYS)
@pytest.mark.parametrize("was_at_her_own_book", [True, False])
async def test_her_place_her_cards_and_what_she_asked_stay_hers_and_at_her_own_book_she_is_who_she_was(tmp_path, made_night, kind, was_at_her_own_book):
    async with writing(tmp_path, made_night) as club:
        _, meera, _ = await club.three(finished=False)
        as_way(club, kind)
        her = meera.id
        if was_at_her_own_book:
            await club.own_book(meera)
            await meera.hello()
        club.store.set_numbers(her, LAST, LAST)
        club.live.cards.look(her)
        asked(club.store.db, her, "Whose key is it?", club.clock() - 86400)
        club.live.cards.look(her)
        club.store.set_place_in_book(her, FIRST + 3)
        before, cards = club.store.person(her), club.store.all("SELECT * FROM my_cards WHERE person = ?", her)
        assert len(cards) == 4 and bool(before.home) == was_at_her_own_book
        await leaves(meera)
        after = club.store.person(her)
        assert (after.line, after.furthest, after.language) == (FIRST + 3, LAST, before.language)
        assert (after.home, after.inviter, after.named, after.place, after.in_book) == (None, 0, 0, "door", 0)
        assert club.store.club(after.club).alone and (after.club == before.home or not was_at_her_own_book)
        assert club.store.all("SELECT * FROM my_cards WHERE person = ?", her) == cards
        assert club.server.stored("SELECT count(*) FROM questions WHERE person = ?", her) == [(1,)]
        own = await club.own_book(meera)
        assert own.numbers == (FIRST + 3, LAST) and own.state["cards"] == {"has": True, "today": True}
        assert (await own.press("go_on", way="eye"))["t"] == "ok" and own.you["place"] == "text"


async def test_in_mid_book_with_a_talk_open_she_leaves_that_first_and_then_the_club(tmp_path, made_night):
    async with at_the_door(tmp_path, made_night) as club:
        her, meera, ravi = await club.who_started_it(), await club.somebody("Meera", "room", furthest=6), await club.somebody("Ravi", "room", furthest=8)
        await ravi.press("discuss")
        assert (await meera.press("leave_club"))["t"] == "sorry", "not out of the room itself"
        await meera.press("leave")
        club.store.set_in_book(meera.id, True)
        person = meera.id
        await leaves(meera)
        await ravi.until(lambda state: state["discussion"] is None and state["over"] == "one_left")
        assert club.store.person(person).furthest == 6 and "Meera" not in await club.others(her)
        await club.server.called("put out", person)


async def test_nobody_leaves_who_is_nobody_here_or_reads_alone_or_is_at_an_open_evening(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        guest, reader, evening = await server.browser(), await server.reader(), await visitor(server)
        await guest.hello()
        await evening.join()
        people = server.stored("SELECT id, club, home, inviter FROM people")
        for page in (await server.browser(), guest, reader, evening):
            assert (await page.press("leave_club"))["t"] == "sorry"
        assert server.stored("SELECT id, club, home, inviter FROM people") == people


async def test_all_of_it_or_nothing(tmp_path, made_night):
    """The store fails at the last step: she is in the club still, and so are her letters."""
    async with writing(tmp_path, made_night) as club:
        asha, meera, _ = await club.three()
        await club.writes(meera, WORDS)
        people, letters = club.rows("people"), club.rows("letters")
        club.store.write("CREATE TRIGGER full BEFORE UPDATE OF club ON people BEGIN SELECT RAISE(ABORT, 'full'); END")
        assert (await meera.press("leave_club"))["t"] == "sorry" and "left" not in [message["t"] for message in meera.told]
        assert (club.rows("people"), club.rows("letters")) == (people, letters)
        club.store.write("DROP TRIGGER full")
        await leaves(meera)


# What she is told afterwards: nothing


async def test_her_page_is_let_go_and_neither_it_nor_her_line_come_back_is_told_anything_of_the_club(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, nikhil = await club.three()
        await club.opens(meera)
        old = await club.server.browser(like=meera, word=meera.word)
        await leaves(meera)
        assert [message["t"] for message in meera.told[-2:]] == ["ok", "left"]
        since = len(meera.told)
        await club.writes(asha, WORDS)
        for t, what in (("letters", {"night": 1}), ("send_letter", {"night": 1, "typed": 7, "words": "Me"}), ("come_in", {}), ("cards", {}), ("leave_club", {})):
            assert (await meera.press(t, **what))["t"] == "sorry", t
        heard = await meera.heard_since(since)
        assert {message["t"] for message in heard} == {"sorry"} and "Zibbledorf" not in json.dumps(meera.told)
        assert (await old.hello(fresh=False))["t"] == "sorry"
        assert [message["t"] for message in old.told] == ["left", "sorry"], "the answer was lost: she is told that she has left, not that nobody knows her"
        own = await club.own_book(meera)
        since = len(own.told)
        await club.writes(nikhil, WORDS)
        assert own.state["club_light"] is False and [message["t"] for message in await own.heard_since(since)] == []


async def test_an_old_page_of_hers_is_told_so_also_when_she_is_in_another_club_by_now(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        _, meera, _ = await club.three()
        await leaves(meera)
        page = await visitor(club.server, like=meera)
        await page.hello()
        assert (await page.press("start_club", **{**WANTED, "name": "Our street"}))["t"] == "ok"
        old = await club.server.browser(like=meera, word=meera.word)
        assert (await old.hello(fresh=False))["t"] == "sorry" and [message["t"] for message in old.told] == ["left", "sorry"]


async def test_a_secret_that_nobody_has_is_at_the_door_as_before(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        await club.three()
        page = await club.server.browser()
        assert (await page.hello(secret="nobodys"))["t"] == "ok" and page.state["door"]


async def test_her_call_at_her_own_book_ends_with_it(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        _, meera, _ = await club.three()
        her = meera.id
        club.live.her_calls.open(her)
        await leaves(meera)
        assert not club.live.her_calls.may_be_open(her)


# What she wrote


async def test_her_letters_stay_with_her_name_and_are_nobodys_also_when_she_comes_back(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, _ = await club.three()
        await club.writes(meera, WORDS)
        await club.opens(asha)
        letter, her = club.rows("letters")[0], meera.id
        await leaves(meera)
        assert club.rows("letters")[0].person is None
        told = await told_until(asha, lambda told: MEERA not in [one["name"] for one in told["readers"]])
        assert [(one["name"], one["you"], one["words"]) for one in told["letters"]] == [(MEERA, False, WORDS)]

        again = await club.server.browser()
        await again.hello()
        who = next(one["id"] for one in again.state["door"]["names"] if one["name"] == MEERA)
        assert (await again.press("be", code="en", who=who, own=meera.secret))["t"] == "ok"
        assert again.id == her and club.store.person(her).furthest == LAST
        shown = await club.opens(again)
        assert [(one["name"], one["you"]) for one in shown["letters"]] == [(MEERA, False)] and shown["today"] == {"left": 20}
        assert again.state["page"]["nights"][0]["you"] is False
        assert (await again.press("take_back", letter=letter.number))["t"] == "sorry" and club.rows("letters")[0].words == WORDS


# Her name


async def test_a_name_that_was_given_waits_at_the_door_again_for_her_or_for_somebody_else(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, _ = await club.three()
        her = meera.id
        await leaves(meera)
        state = await now(asha)
        waits = next(one for one in state["page"]["people"] if one["name"] == MEERA)
        assert waits["id"] != her and (waits["colour"], waits["far"], waits["inviter"], waits["in"]) == (1, "not_begun", False, False)
        other = await club.comes(MEERA)
        assert other.id == waits["id"] and names(club).count(MEERA) == 1 and club.store.person(her).name == MEERA


async def test_a_name_that_she_gave_herself_goes_with_her(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha = await club.started()
        anu = await club.server.browser()
        await anu.hello()
        await anu.press("be", code="en", name="Anu", colour=5)
        assert "Anu" in [one["name"] for one in (await now(asha))["page"]["people"]]
        await leaves(anu)
        assert "Anu" not in [one["name"] for one in (await now(asha))["page"]["people"]]
        assert names(club) == [ASHA, MEERA, NIKHIL]


# She who started it


@pytest.mark.parametrize("kind", WAYS)
@pytest.mark.parametrize("order", [(MEERA, NIKHIL), (NIKHIL, MEERA)])
async def test_when_she_who_started_it_leaves_whoever_came_first_takes_her_place(tmp_path, made_night, kind, order):
    async with writing(tmp_path, made_night) as club:
        asha = await club.started()
        first, second = await club.comes(order[0]), await club.comes(order[1])
        as_way(club, kind)
        made_by = club.club.made_by
        await leaves(asha)
        for page in (first, second):
            state = await page.until(lambda state: state["club"]["inviter"]["name"] == order[0])
            assert ASHA not in [one["name"] for one in state["page"]["people"]] and state["you"]["inviter"] is (page is first)
        assert [one.name for one in club.store.people(club.club.id) if one.inviter] == [order[0]] and club.club.made_by == made_by
        assert (await first.press("let_in_again", person=second.id))["t"] == "ok"
        guest = await club.server.browser()
        await guest.hello()
        assert guest.state["club"]["inviter"]["name"] == order[0]


async def test_whoever_has_only_chosen_a_language_at_the_door_does_not_go_before_somebody_of_the_club(tmp_path, made_night):
    async with at_the_door(tmp_path, made_night) as club:
        her, nobody = await club.who_started_it(), await club.server.browser()
        await nobody.hello()
        await nobody.press("language", code="en")
        ravi = await club.somebody("Ravi")
        await leaves(her)
        await ravi.until(lambda state: state["you"]["inviter"])


async def test_the_old_address_of_her_who_started_a_club_made_by_the_command_is_nobody_from_then_on(tmp_path, made_night):
    async with at_the_door(tmp_path, made_night) as club:
        her, ravi = await club.who_started_it(), await club.somebody("Ravi")
        await leaves(her)
        await ravi.until(lambda state: state["you"]["inviter"])
        old = await club.server.browser()
        await old.hello(inviter=club.server.key)
        assert old.state["you"] is None and old.secret is None and old.state["door"]
        assert (await old.press("set_hour"))["t"] == "sorry"


async def test_who_leaves_can_start_the_very_same_club_anew_at_once(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, _, _ = await club.three()
        link = club.server.link
        await leaves(asha)
        page = await visitor(club.server, like=asha)
        await page.hello()
        assert page.state["club"] is None
        assert (await page.press("start_club", **WANTED))["t"] == "ok"
        assert next(message["link"] for message in page.told if message["t"] == "started") != link


# The last one


async def test_when_nobody_with_a_browser_is_left_the_link_opens_nothing_any_more(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha = await club.started()
        guest, number, home = await club.server.browser(), club.club.id, asha.id
        await guest.hello()
        club.clock.now += 5
        await leaves(asha)
        await guest.told_until("no_club")
        assert club.club is None and club.store.club(number).empty_at == club.clock.now and club.store.person(home) is not None
        late = await club.server.browser()
        assert (await late.hello())["t"] == "sorry" and late.told[0]["t"] == "no_club"
        assert (await guest.press("be", code="en", name="Anu"))["t"] == "sorry"
        async with club.server.http.get(f"{club.server.address}/c/{club.server.link}") as answer:
            assert answer.status == 404
        club.live.tell_club(number)  # a timer of before may still come
        club.live._calls_were_looked_at()
        page = next(iter(club.live.pages))
        page.club = number  # even a page that nobody has let go is told something, and nothing breaks
        club.live.tell_club(number)
        assert page.shows["club"]["inviter"] is None


async def test_a_server_that_starts_anew_with_such_a_club_starts(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha = await club.started()
        await leaves(asha)
        link = club.server.link
    async with running(tmp_path, made_night, club=(link, None)) as server:
        late = await server.browser()
        await late.hello()
        assert late.told[0]["t"] == "no_club"
        server.app[LIVE]._calls_were_looked_at()


async def test_a_club_of_the_command_waits_for_her_who_starts_it_whoever_leaves_before_she_came(tmp_path, made_night):
    async with at_the_door(tmp_path, made_night) as club:
        ravi = await club.somebody("Ravi")
        await leaves(ravi)
        her = await club.who_started_it()
        assert her.state["you"]["inviter"] and club.store.club(1).empty_at is None


class NoCalls(StandInCalls):
    async def put_out(self, link, person):
        raise ConnectionError("no LiveKit")


async def test_without_livekit_she_leaves_all_the_same(tmp_path, made_night):
    async with writing(tmp_path, made_night, calls=NoCalls()) as club:
        asha, meera, _ = await club.three()
        assert (await now(asha))["page"]["people"][0]["in"]
        await leaves(meera)
        assert {one["name"]: one["in"] for one in (await now(asha))["page"]["people"]} == {MEERA: False, NIKHIL: True}

