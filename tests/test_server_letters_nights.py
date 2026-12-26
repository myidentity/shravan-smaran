"""Letters after each of two nights: those of Night Two for nobody who has not finished it, nor that there are any for whoever has not finished Night One; each night a part of
its own, and one day's twenty over both. Lines are written out: Night One is read from 4 to 13, Night Two from 14 to 21."""

import json

import pytest

from tests.made_night import night_in
from tests.server_letters import ASHA, MEERA, NIKHIL, last_told, told_next, told_until, words, writing
from tests.test_letters_told import all_told, nights

ONES, TWOS = "I laughed about the key.", "Quonkadoodle, the lamp!"
INSIDE_ONE, ONE_READ, INSIDE_TWO, TWO_READ = 9, 13, 17, 21


def reads_to(club, page, furthest):
    club.store.set_numbers(page.id, furthest, furthest)


async def of_three(club, asha=TWO_READ, meera=ONE_READ, nikhil=INSIDE_ONE):
    """By how far each has come. Nikhil reads in Kannada."""
    pages = await club.three(finished=False)
    for page, furthest in zip(pages, (asha, meera, nikhil), strict=True):
        reads_to(club, page, furthest)
    club.live.tell_club(club.club.id)
    for page in pages:
        await page.heard_since(0)
    return pages


async def told_now(club, page):
    club.live.tell_club(club.club.id)
    await page.heard_since(0)
    return nights(page)


def row(night, wrote=(), **more):
    return {"night": night, "open": True, "new": False, "you": False, "wrote": [{"name": name, "colour": {ASHA: 0, MEERA: 1, NIKHIL: 3}[name]} for name in wrote], **more}


# The wall


async def test_letters_after_night_two_are_closed_for_who_has_finished_night_one_and_unheard_of_for_who_has_not(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, nikhil = await of_three(club)
        before = len(nikhil.told)
        assert (await club.writes(asha, TWOS, night=2))["t"] == "ok"
        letter = club.rows("letters")[0]
        assert await told_now(club, meera) == [row(2, [ASHA], open=False, new=True)]
        assert await told_now(club, asha) == [row(2, you=True)]
        assert await nikhil.heard_since(before) == [], "not that anybody has written, nor an empty word"
        assert await told_now(club, nikhil) == []
        for page in (meera, nikhil):
            told = all_told(page)
            assert "Quonk" not in told and str(letter.number) not in told and str(int(letter.sent_at)) not in told and "letters" not in [message["t"] for message in page.told]


@pytest.mark.parametrize(("furthest", "why"), [(ONE_READ, "not_finished"), (INSIDE_TWO, "not_finished"), (20, "not_finished"), (INSIDE_ONE, None), (3, None)])
async def test_sent_by_hand_neither_opens_them_nor_writes_there(tmp_path, made_night, furthest, why):
    """Whoever is inside Night One gets the answer of a night that nobody has ever heard of."""
    async with writing(tmp_path, made_night) as club:
        asha, meera, _ = await of_three(club, meera=furthest)
        await club.writes(asha, TWOS, night=2)
        for t, what in (("letters", {}), ("send_letter", {"typed": 4, "words": "Me too"})):
            answers = [await meera.press(t, night=night, **what) for night in (2, 3)]
            assert [(answer["t"], answer.get("why")) for answer in answers] == [("sorry", why), ("sorry", None)]
        assert len(club.rows("letters")) == 1 and "Quonk" not in all_told(meera) and last_told(meera) is None


async def test_each_night_has_letters_of_its_own(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, nikhil = await of_three(club, meera=TWO_READ, nikhil=TWO_READ)
        await club.writes(asha, TWOS, night=2)
        await club.writes(meera, ONES)
        await club.writes(nikhil, "Mine.", night=2)
        assert await told_now(club, asha) == [row(1, [MEERA], new=True), row(2, [NIKHIL], new=True, you=True)]
        assert (await meera.press("letters", night=2))["t"] == "ok"
        told = await told_next(meera)
        assert told["night"] == 2 and [letter["name"] for letter in told["letters"]] == [ASHA, NIKHIL]
        assert (await meera.press("letters", night=1))["t"] == "ok"
        told = await told_until(meera, lambda told: told["night"] == 1)
        assert words(told) == [ONES] and "Quonk" not in json.dumps(told)


async def test_a_page_that_has_night_ones_open_is_told_nothing_of_one_that_comes_after_night_two(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, nikhil = await of_three(club, nikhil=ONE_READ)
        await club.writes(nikhil, ONES)
        assert words(await club.opens(meera)) and words(await club.opens(asha))
        before = len(meera.told)
        await club.writes(asha, TWOS, night=2)
        assert "letters" not in [message["t"] for message in await meera.heard_since(before)] and "Quonk" not in all_told(meera)
        assert (await told_until(asha, lambda told: told["today"]["left"] == 19))["night"] == 1, "hers says how many she has left"


async def test_who_finishes_night_two_reads_them(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, _ = await of_three(club, meera=20)
        await club.writes(asha, TWOS, night=2)
        assert (await meera.press("letters", night=2))["why"] == "not_finished"
        reads_to(club, meera, 21)
        assert (await meera.press("letters", night=2))["t"] == "ok" and words(await told_next(meera)) == [TWOS]


@pytest.mark.parametrize("furthest", [INSIDE_ONE, ONE_READ, TWO_READ])
async def test_with_one_night_here_nobody_has_ever_heard_of_letters_after_another(tmp_path, furthest):
    """Also where some stand in the store from a time when it was here."""
    async with writing(tmp_path, night_in(tmp_path / "book", nights=1)) as club:
        asha, meera, _ = await of_three(club, meera=furthest)
        await club.writes(asha, ONES)
        club.store.write("INSERT INTO letters (number, club, night, person, name, figure, language, words, typed, sent_at) SELECT 99, club, 2, person, name, figure, language, ?, 99, sent_at FROM letters", TWOS)
        for night in (2, 0, "2", 2.0, True, None):
            assert (await meera.press("letters", night=night)).get("why") is None and (await club.writes(meera, night=night))["t"] == "sorry"
        assert [one["night"] for one in await told_now(club, meera)] == [1]
        own = await club.own_book(meera)
        assert own.state["club_light"] is False, "she has seen what there is to see"


# A day


async def test_twenty_a_day_over_both_nights(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, *_ = await of_three(club)
        for number in range(20):
            assert (await club.writes(asha, f"{number}", night=1 + number % 2))["t"] == "ok"
        for night in (1, 2):
            assert (await club.writes(asha, night=night)) == {"t": "sorry", "n": asha.n, "why": "day"}
            assert (await asha.press("letters", night=night))["t"] == "ok" and (await told_next(asha))["today"] == {"left": 0}
        assert len(club.rows("letters")) == 20


# What is new


async def test_what_is_new_is_said_for_each_night_and_opening_one_leaves_the_other_new(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, _ = await of_three(club, meera=TWO_READ)
        await told_now(club, meera)
        await club.writes(asha, ONES)
        await club.writes(asha, TWOS, night=2)
        assert [one["new"] for one in await told_now(club, meera)] == [True, True]
        await club.opens(meera)
        assert [one["new"] for one in await told_now(club, meera)] == [False, True]
        await meera.press("letters", night=2)
        assert [one["new"] for one in await told_now(club, meera)] == [False, False]
        await club.writes(asha, "Once more.")
        await meera.send(t="letters_shut")
        assert [one["new"] for one in await told_now(club, meera)] == [True, False]


# The light at `/`


async def light_at_home(club, page):
    return (await club.own_book(page)).state["club_light"]


async def test_one_written_after_night_two_lights_nothing_for_who_is_inside_night_one(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, nikhil = await of_three(club)
        inside, between = await club.own_book(nikhil), await club.own_book(meera)
        before = len(inside.told)
        await club.writes(asha, TWOS, night=2)
        assert await told_next(between, "club_light") == {"t": "club_light", "on": True}
        assert await inside.heard_since(before) == [] and not await light_at_home(club, inside)


async def test_it_is_not_put_out_unseen_but_burns_when_she_has_finished_night_one(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, _, nikhil = await of_three(club)
        await club.writes(asha, ONES)
        await club.writes(asha, TWOS, night=2)
        assert await told_now(club, nikhil) == [row(1, [ASHA], open=False, new=True)], "her page shows it to her, and puts out what it shows"
        own = await club.own_book(nikhil)
        assert own.state["club_light"] is False
        assert (await own.press("go_on", way="eye"))["t"] == "ok"
        assert (await own.press("read_far", first=9, last=13))["t"] == "ok"
        assert own.state["you"]["furthest"] == 13 and own.state["club_light"] is True
        back = await club.server.browser(like=nikhil)
        await back.hello()
        assert [(one["night"], one["new"]) for one in nights(back)] == [(1, False), (2, True)]
        assert not await light_at_home(club, back), "now she has seen that there is one"


async def test_one_number_for_both_nights_so_one_that_was_closed_to_her_is_not_new_after_a_later_one_that_she_saw(tmp_path, made_night):
    """What follows from one number a person and club in the store: the letter after Night Two came before the one after Night One, and she had the page after both. When Night Two
    is told to her its row stands there, but no light leads to it."""
    async with writing(tmp_path, made_night) as club:
        asha, _, nikhil = await of_three(club)
        await club.writes(asha, TWOS, night=2)
        await club.writes(asha, ONES)
        await told_now(club, nikhil)
        reads_to(club, nikhil, 13)
        assert not await light_at_home(club, nikhil)
        back = await club.server.browser(like=nikhil)
        await back.hello()
        assert [(one["night"], one["new"]) for one in nights(back)] == [(1, False), (2, False)]


# Her language, taking back, leaving the club, a freed name


async def test_in_her_language_after_either_night_and_who_opens_them_pays_for_that_night_alone(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha = await club.started()
        reads_to(club, asha, 21)
        await club.writes(asha, ONES)
        await club.writes(asha, TWOS, night=2)
        meera = await club.comes(MEERA, "kn")
        reads_to(club, meera, 21)
        assert club.road.asked == []
        await meera.press("letters", night=2)
        told = await told_until(meera, lambda told: told["letters"][0]["own"])
        assert words(told) == [f"[kn] {TWOS}"] and club.road.pairs() == [(TWOS, "kn")]
        await meera.press("letters", night=1)
        assert words(await told_until(meera, lambda told: told["night"] == 1 and told["letters"][0]["own"])) == [f"[kn] {ONES}"]


async def test_one_after_night_two_is_taken_back_everywhere_and_night_ones_stays(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, _ = await of_three(club, meera=TWO_READ)
        await club.writes(asha, ONES)
        await club.writes(asha, TWOS, night=2)
        await meera.press("letters", night=2)
        await told_next(meera)
        assert (await asha.press("take_back", letter=club.rows("letters")[1].number))["t"] == "ok"
        assert (await told_until(meera, lambda told: not told["letters"]))["night"] == 2
        assert [one["night"] for one in await told_now(club, meera)] == [1] and "Quonk" not in "\n".join(club.store.db.iterdump())


async def test_who_leaves_leaves_what_she_wrote_after_both_nights_and_it_is_nobodys(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, _ = await of_three(club, meera=TWO_READ)
        await club.writes(meera, ONES)
        await club.writes(meera, TWOS, night=2)
        numbers = [letter.number for letter in club.rows("letters")]
        assert (await meera.press("leave_club"))["t"] == "ok"
        assert await told_now(club, asha) == [row(1, [MEERA], new=True), row(2, [MEERA], new=True)]
        assert [(letter.person, letter.words) for letter in club.rows("letters")] == [(None, ONES), (None, TWOS)]
        own = await club.own_book(meera)
        for number in numbers:
            assert (await own.press("take_back", letter=number))["t"] == "sorry"
        assert (await own.press("letters", night=2))["t"] == "sorry" and own.state["club_light"] is False


async def test_a_freed_name_keeps_night_two_and_owns_no_letter_after_either(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, _ = await of_three(club, meera=TWO_READ)
        await club.writes(meera, ONES)
        await club.writes(meera, TWOS, night=2)
        assert (await asha.press("let_in_again", person=meera.id))["t"] == "ok"
        again = await club.comes(MEERA)
        assert nights(again) == [row(1, [MEERA], new=True), row(2, [MEERA], new=True)] and again.state["page"]["night"] == 2
        assert (await again.press("letters", night=2))["t"] == "ok"
        told = await told_next(again)
        assert [(letter["words"], letter["you"]) for letter in told["letters"]] == [(TWOS, False)] and told["today"] == {"left": 20}
