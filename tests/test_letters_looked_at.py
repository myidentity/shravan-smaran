"""Letters in a club that anybody may find: each is looked at before anybody else can be told of it, and in a club by invitation none is. Through the whole server; `MESSAGES.md`, "Letters there"."""

import asyncio
import json
from types import SimpleNamespace

import pytest

from tests.guard_stand_ins import MadeGuard
from tests.made_night import LAST
from tests.server_letters import last_told, words, writing
from worker.guard import NO_ANSWER, NOT, OVER

WORDS = "Zibbledorf! My mother was just like this too."
DOORS = ("open", "off", "shut", "ours")


async def three(club, door="open"):
    """Asha, Meera and Nikhil in a club with this door, all of whom have finished the night; Meera and Nikhil have the letters open."""
    club.guard = club.live.guard = MadeGuard()
    asha, meera, nikhil = await club.three()
    club.store.write("UPDATE clubs SET door = ? WHERE id = ?", door, club.club.id)
    for page in (meera, nikhil):
        await club.opens(page)
    return SimpleNamespace(asha=asha, meera=meera, nikhil=nikhil)


async def over(club):
    """Until every look has come to its end."""
    club.guard.let_go()
    async with asyncio.timeout(3):
        while club.live.errands:
            await asyncio.sleep(0.005)


async def has_heard(page, of=WORDS):
    """Whether anything that this page was told until now holds these words, or says that somebody has written."""
    await page.press("here")
    return of in json.dumps(page.told, ensure_ascii=False)


def told(page):
    return [message["t"] for message in page.told]


@pytest.mark.parametrize("door", DOORS)
async def test_what_has_passed_is_kept_and_told_and_the_guard_was_given_its_words_alone(tmp_path, made_night, door):
    async with writing(tmp_path, made_night) as club:
        all_of = await three(club, door)
        assert (await club.writes(all_of.asha, f"  {WORDS}\u202e "))["t"] == "ok"
        assert await has_heard(all_of.meera) and words(last_told(all_of.meera)) == [WORDS]
        assert [texts for texts, _ in club.guard.looks] == [(WORDS,)]


@pytest.mark.parametrize("answer, why", [(NOT, "words"), (NO_ANSWER, "wait"), (OVER, "day"), (None, "wait")])
@pytest.mark.parametrize("door", DOORS)
async def test_whatever_is_not_a_pass_is_neither_kept_nor_told_nor_put_into_another_language(tmp_path, made_night, door, answer, why):
    async with writing(tmp_path, made_night) as club:
        all_of = await three(club, door)
        club.guard.answer = answer
        assert await club.writes(all_of.asha, WORDS) == {"t": "sorry", "n": all_of.asha.n, "why": why}
        assert club.rows("letters") == [] and club.road.asked == []
        assert not await has_heard(all_of.meera) and not await has_heard(all_of.nikhil)
        assert last_told(all_of.meera, "state")["page"]["nights"] == [], "nor that somebody has written"


async def test_nobody_hears_of_it_while_the_guard_looks(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        all_of = await three(club)
        club.guard.hold()
        await all_of.asha.send(t="send_letter", n=900, night=1, typed=5, words=WORDS)
        await all_of.asha.press("here")
        assert len(club.guard.looks) == 1 and club.rows("letters") == [] and not await has_heard(all_of.meera)
        assert 900 not in [message.get("n") for message in all_of.asha.told]
        await over(club)
        assert await has_heard(all_of.meera) and {"t": "ok", "n": 900} in (await told_now(all_of.asha))


async def told_now(page):
    await page.press("here")
    return page.told


async def test_without_a_guard_nothing_is_sent_there(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        all_of = await three(club)
        club.live.guard = None
        assert (await club.writes(all_of.asha, WORDS))["why"] == "wait" and club.rows("letters") == []


async def test_in_a_club_by_invitation_no_letter_goes_to_the_guard_whatever_it_would_say(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        all_of = await three(club, "invited")
        club.guard.answer = NOT
        assert (await club.writes(all_of.asha, WORDS))["t"] == "ok"
        assert club.guard.looks == [] and await has_heard(all_of.meera)
        club.live.guard = None
        assert (await club.writes(all_of.asha, "Another"))["t"] == "ok"


# What is not sent anyway is not looked at


async def test_what_cannot_be_sent_anyway_goes_to_no_guard(tmp_path, made_night):
    async with writing(tmp_path, made_night, letters_a_person=1) as club:
        all_of = await three(club)
        for wrong, why in (({"words": " \u200b "}, "nothing"), ({"words": "x" * 501}, "long"), ({"night": 2}, "not_finished"), ({"night": 9}, None), ({"typed": "x"}, None)):
            assert (await club.writes(all_of.asha, **{"words": WORDS, **wrong})).get("why") == why
        club.store.write("UPDATE people SET furthest = ? WHERE id = ?", LAST - 1, all_of.asha.id)
        assert (await club.writes(all_of.asha))["why"] == "not_finished"
        club.finishes(all_of.asha)
        assert club.guard.looks == []
        assert (await club.writes(all_of.asha))["t"] == "ok" and (await club.writes(all_of.asha, "One more"))["why"] == "day" and len(club.guard.looks) == 1


# Twice, and gone


async def test_the_same_press_twice_while_the_guard_looks_makes_one_letter(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        all_of = await three(club)
        club.guard.hold()
        for n in (900, 901):
            await all_of.asha.send(t="send_letter", n=n, night=1, typed=5, words=WORDS)
        await all_of.asha.press("here")
        await over(club)
        assert len(club.rows("letters")) == 1 and [message["n"] for message in await told_now(all_of.asha) if message["t"] == "ok"][-3:-1] == [900, 901]
        assert (await club.writes(all_of.asha, WORDS, typed=5))["t"] == "ok" and len(club.rows("letters")) == 1 and len(club.guard.looks) == 2


async def test_when_she_has_left_the_club_meanwhile_it_is_not_written(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        all_of = await three(club)
        club.guard.hold()
        await all_of.meera.send(t="send_letter", n=900, night=1, typed=5, words=WORDS)
        await all_of.meera.press("here")
        assert (await all_of.meera.press("leave_club"))["t"] == "ok"
        await over(club)
        assert club.rows("letters") == [] and not await has_heard(all_of.nikhil)


async def test_who_may_not_read_them_at_the_moment_of_writing_has_written_none(tmp_path, made_night):
    """What may be read is asked at the moment of writing, not at the press."""
    async with writing(tmp_path, made_night) as club:
        all_of = await three(club)
        club.guard.hold()
        await all_of.asha.send(t="send_letter", n=900, night=1, typed=5, words=WORDS)
        await all_of.asha.press("here")
        club.store.write("UPDATE people SET furthest = ? WHERE id = ?", LAST - 1, all_of.asha.id)
        await over(club)
        assert club.rows("letters") == [] and {"t": "sorry", "n": 900, "why": "not_finished"} in await told_now(all_of.asha)


async def test_when_her_line_was_lost_meanwhile_the_letter_is_hers_and_the_same_press_on_a_new_line_is_the_same_letter(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        all_of = await three(club)
        club.guard.hold()
        await all_of.asha.send(t="send_letter", n=900, night=1, typed=5, words=WORDS)
        await all_of.asha.press("here")
        again = await club.server.browser(like=all_of.asha, word=all_of.asha.word)
        await again.hello(fresh=False)
        await over(club)
        assert (await club.writes(again, WORDS, typed=5))["t"] == "ok"
        [letter] = club.rows("letters")
        assert letter.person == again.id and letter.words == WORDS


async def test_a_look_at_a_letter_is_paid_by_its_writer_and_their_address(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        all_of = await three(club)
        await club.writes(all_of.asha)
        await club.writes(all_of.meera)
        first, second = (asker for _, asker in club.guard.looks)
        assert first.mark and first.mark == second.mark and first.room.endswith(f"-{all_of.asha.id}") and second.room.endswith(f"-{all_of.meera.id}")
