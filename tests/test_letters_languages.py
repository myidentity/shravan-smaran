"""A letter in another language: when it is asked for, what stands there until it has come or if it never comes, and who pays. The road is a stand-in."""

import asyncio
import json

import pytest

from server.app import LIVE
from tests.made_hindi import opened, with_hindi
from tests.made_night import night_in
from tests.server_letters import (
    ASHA, FAILED, MEERA, NIKHIL, REFUSED, SPENT, Put, in_language, last_told, told_next, told_until, words, writing,
)  # fmt: skip

WORDS = "My mother was just like this too."
TEN_MINUTES, A_DAY = 600, 86400


def only(told):
    (letter,) = told["letters"]
    return letter["words"], letter["own"], letter["comes"]


IN_KANNADA = (in_language(WORDS, "kn"), {"language": "en", "words": WORDS}, False)


async def quiet():
    """Whatever was under way without waiting for anything has come."""
    for _ in range(5):
        await asyncio.sleep(0)


# When, for whom, and who pays


async def test_at_the_sending_for_every_language_that_somebody_else_reads_in_and_the_writer_pays(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha = await club.started(friends=[{"name": name, "colour": 1} for name in (MEERA, NIKHIL, "Ravi Kumar", "Lata")])
        for name, language in ((MEERA, "kn"), (NIKHIL, "en"), ("Ravi Kumar", "kn")):
            await club.comes(name, language)
        club.finishes(asha)
        await club.writes(asha, WORDS)
        assert club.road.asked == [(WORDS, "en", "kn", (ASHA, MEERA, NIKHIL, "Ravi", "Lata"), (asha.id, club.club.id))], "once for two who read it; Lata has not come"


async def test_nobody_else_is_there_and_nothing_is_asked_for(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha = await club.started()
        club.finishes(asha)
        await club.writes(asha, WORDS)
        assert club.road.asked == []


async def test_who_comes_later_opens_them_in_her_language_and_pays_and_not_for_her_own(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha = await club.started()
        club.finishes(asha)
        await club.writes(asha, WORDS)
        meera = await club.comes(MEERA, "kn")
        club.finishes(meera)
        assert only(await club.opens(meera)) == (WORDS, None, True)
        assert only(await told_next(meera)) == IN_KANNADA
        assert [(target, payer) for _, _, target, _, payer in club.road.asked] == [("kn", (meera.id, club.club.id))]
        await club.writes(asha, "ನಮಸ್ಕಾರ")
        assert club.rows("letters")[1].language == "kn" and len(club.road.asked) == 1, "written in the language of its only other reader"


async def test_her_own_letter_stands_as_she_wrote_it_whatever_she_reads_in_now(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, *_ = await club.three(nikhil="en")
        await club.writes(asha, WORDS)
        await asha.press("language", code="kn")
        assert only(await club.opens(asha)) == (WORDS, None, False) and club.road.asked == []


# For which pairs


async def test_for_a_pair_that_is_not_on_the_list_nothing_is_asked_for_and_the_writers_own_words_stand(tmp_path, made_night, monkeypatch):
    """Neither at the sending nor when it is opened, and it does not say that anything is coming. The other way round, which is on the list, goes as ever."""
    monkeypatch.setattr("worker.letter.PAIRS", (("kn", "en"),))
    async with writing(tmp_path, made_night) as club:
        asha, _, nikhil = await club.three()
        await club.writes(asha, WORDS)
        assert only(await club.opens(nikhil)) == (WORDS, None, False)
        await quiet()
        assert club.road.asked == [] and club.rows("letter_words") == []
        await club.writes(nikhil, "ನಮಸ್ಕಾರ")
        await quiet()
        assert club.road.pairs() == [("ನಮಸ್ಕಾರ", "en")]
        assert words(await club.opens(asha)) == [WORDS, in_language("ನಮಸ್ಕಾರ", "en")]


async def test_who_will_read_it_in_the_writers_own_words_is_told_to_her_so(tmp_path, made_night, monkeypatch):
    """ "Nikhil will read it in Kannada" would not be so."""
    async with writing(tmp_path, made_night) as club:
        asha, *_ = await club.three()
        assert [one["language"] for one in (await club.opens(asha))["readers"]] == ["en", "kn"]
        monkeypatch.setattr("worker.letter.PAIRS", (("kn", "en"),))
        asha = await club.server.browser(like=asha)
        await asha.hello()
        assert [one["language"] for one in (await club.opens(asha))["readers"]] == ["en", "en"]


async def test_between_english_and_hindi_they_go_and_between_hindi_and_kannada_none_does(tmp_path):
    book = night_in(tmp_path)
    async with writing(tmp_path, opened(book, with_hindi(tmp_path, book)), languages="en,kn,hi", languages_of_clubs="en,kn,hi") as club:
        asha, meera, nikhil = await club.three(asha="hi", meera="en", nikhil="kn")
        hers = "मुझे भी रोना आ गया।"
        await club.writes(asha, hers)
        await quiet()
        assert club.road.pairs() == [(hers, "en")]
        assert only(await club.opens(meera)) == (in_language(hers, "en"), {"language": "hi", "words": hers}, False)
        assert only(await club.opens(nikhil)) == (hers, None, False)
        await club.writes(nikhil, "ನನಗೂ!")
        await club.writes(meera, WORDS)
        await quiet()
        assert club.road.pairs()[1:] == [("ನನಗೂ!", "en"), (WORDS, "hi"), (WORDS, "kn")]
        assert words(await club.opens(asha)) == [hers, "ನನಗೂ!", in_language(WORDS, "hi")]
        assert [(one["name"], one["language"]) for one in (await club.opens(asha))["readers"]] == [(MEERA, "en"), (NIKHIL, "hi")]


# Until it has come


async def test_send_waits_for_no_language_and_what_comes_takes_the_place_on_the_open_page(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, nikhil = await club.three()
        await club.opens(nikhil)
        await club.opens(meera)
        club.road.hold()
        assert (await club.writes(asha, WORDS))["t"] == "ok"
        assert only(await told_next(nikhil)) == (WORDS, None, True), "at once, in the writer's own words"
        assert only(await told_next(meera)) == (WORDS, None, False)
        since = len(meera.told)
        club.road.let_go()
        assert only(await told_next(nikhil)) == IN_KANNADA
        assert "letters" not in [message["t"] for message in await meera.heard_since(since)], "nothing has changed for who reads English"


@pytest.mark.parametrize(("answer", "comes"), [(FAILED, True), (REFUSED, True), (SPENT, False), (Put("", True, False), True), (Put(" \u200d", True, False), True), ("breaks", True)])
async def test_whatever_the_road_does_the_letter_stands_there_in_the_writers_words(tmp_path, made_night, answer, comes):
    async with writing(tmp_path, made_night) as club:
        asha, _, nikhil = await club.three()
        club.road.breaks, club.road.answer = answer == "breaks", None if answer == "breaks" else answer
        await club.writes(asha, WORDS)
        await quiet()
        assert only(await club.opens(nikhil)) == (WORDS, None, comes)
        assert len(club.road.asked) == 1, "and not asked for again at once"


async def test_the_money_is_told_to_have_ended_on_the_open_page_and_is_asked_for_again_later(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, _, nikhil = await club.three()
        await club.opens(nikhil)
        club.road.hold()
        club.road.answer = SPENT
        await club.writes(asha, WORDS)
        assert only(await told_next(nikhil)) == (WORDS, None, True)
        club.road.let_go()
        assert only(await told_next(nikhil)) == (WORDS, None, False)
        club.clock.now += A_DAY
        club.road.answer = None
        assert only(await club.opens(nikhil)) == (WORDS, None, True)
        assert only(await told_next(nikhil)) == IN_KANNADA


async def test_on_another_day_it_may_come_again_before_anybody_has_opened_them_anew(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, _, nikhil = await club.three()
        club.road.answer = SPENT
        await club.writes(asha, WORDS)
        await quiet()
        assert only(await club.opens(nikhil)) == (WORDS, None, False)
        club.clock.now += A_DAY
        await club.writes(asha, "ನಮಸ್ಕಾರ")
        assert (await told_next(nikhil))["letters"][0]["comes"]


# Trying again


@pytest.mark.parametrize("breaks", [False, True])
async def test_three_tries_a_day_when_somebody_opens_them_and_never_within_ten_minutes(tmp_path, made_night, breaks):
    async with writing(tmp_path, made_night) as club:
        asha, meera, nikhil = await club.three()
        club.road.answer, club.road.breaks = FAILED, breaks
        await club.writes(asha, WORDS)
        for tried in (1, 2, 3):
            await quiet()
            club.clock.now += TEN_MINUTES - 1
            assert only(await club.opens(nikhil)) == (WORDS, None, tried < 3) and len(club.road.asked) == tried
            club.clock.now += 1
            await club.opens(meera)
            assert len(club.road.asked) == tried, "nobody who reads that language has opened them"
            await club.opens(nikhil)
        assert len(club.road.asked) == 3
        club.clock.now += A_DAY
        club.road.answer, club.road.breaks = None, False
        assert only(await club.opens(nikhil)) == (WORDS, None, True)
        assert only(await told_next(nikhil)) == IN_KANNADA and len(club.road.asked) == 4


async def test_too_many_is_no_try(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, _, nikhil = await club.three()
        club.road.answer = REFUSED
        await club.writes(asha, WORDS)
        for asked in range(2, 7):
            await quiet()
            club.clock.now += TEN_MINUTES
            assert only(await club.opens(nikhil)) == (WORDS, None, True) and len(club.road.asked) == asked


async def test_two_who_open_them_at_once_make_one_asking(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha = await club.started()
        club.finishes(asha)
        for number in range(3):
            await club.writes(asha, f"{WORDS} {number}")
        readers = [await club.comes(name, "kn") for name in (MEERA, NIKHIL)]
        club.finishes(*readers)
        club.road.hold()
        for page in readers:
            await page.send(t="letters", n=700, night=1)
        for page in readers:
            assert [letter["comes"] for letter in (await told_next(page))["letters"]] == [True] * 3
        club.road.let_go()
        for page in readers:
            await told_until(page, lambda told: all(letter["own"] for letter in told["letters"]))
        assert sorted(club.road.pairs()) == [(f"{WORDS} {number}", "kn") for number in range(3)]


# Taken back meanwhile


async def test_taken_back_while_a_language_is_under_way_it_never_stands_there(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, _, nikhil = await club.three()
        await club.opens(nikhil)
        club.road.hold()
        await club.writes(asha, WORDS)
        await told_next(nikhil)
        await asha.press("take_back", letter=club.rows("letters")[0].number)
        assert (await told_next(nikhil))["letters"] == []
        since = len(nikhil.told)
        club.road.let_go()
        await quiet()
        assert "letters" not in [message["t"] for message in await nikhil.heard_since(since)]
        assert club.rows("letter_words") == [] and (await club.opens(nikhil))["letters"] == []
        assert "mother" not in "\n".join(club.store.db.iterdump())


async def test_a_name_freed_while_a_language_is_under_way_is_told_nothing_of_it(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, _, nikhil = await club.three()
        await club.opens(nikhil)
        club.road.hold()
        await club.writes(asha, WORDS)
        await told_next(nikhil)
        assert (await asha.press("let_in_again", person=nikhil.id))["t"] == "ok"
        since = len(nikhil.told)
        club.road.let_go()
        await quiet()
        await nikhil.press("here")
        assert "mother" not in json.dumps(nikhil.told[since:])


# The server


async def test_without_a_road_every_letter_stands_in_its_writers_words(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        club.live.letters.road = None
        asha, _, nikhil = await club.three()
        await club.writes(asha, WORDS)
        assert only(await club.opens(nikhil)) == (WORDS, None, False) and club.rows("letter_words") == []


async def test_what_comes_while_the_store_cannot_be_written_is_written_a_moment_later(tmp_path, made_night, monkeypatch):
    monkeypatch.setattr("server.live.TRY_AGAIN", 0.05)
    async with writing(tmp_path, made_night) as club:
        asha, _, nikhil = await club.three()
        club.road.hold()
        await club.writes(asha, WORDS)
        await club.opens(nikhil)
        club.store.write("CREATE TRIGGER full BEFORE UPDATE ON letter_words BEGIN SELECT RAISE(ABORT, 'full'); END")
        club.road.let_go()
        await quiet()
        club.store.write("DROP TRIGGER full")
        assert only(await told_next(nikhil)) == IN_KANNADA


async def test_a_server_that_stops_waits_for_no_road(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, *_ = await club.three()
        club.road.hold()
        await club.writes(asha, WORDS)
        await quiet()
        live = club.server.app[LIVE]
        assert len(live.errands) == 1
    assert not live.errands


# The whole of it


async def test_the_walk_of_three(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, nikhil = await club.three(finished=False)
        club.finishes(asha, nikhil)
        await club.opens(nikhil)
        club.road.hold()
        await club.writes(asha, WORDS)
        await meera.heard_since(0)
        assert meera.state["page"]["nights"] == [{"night": 1, "open": False, "new": True, "you": False, "wrote": [{"name": ASHA, "colour": 0}]}]
        letter = club.rows("letters")[0]
        told = json.dumps(meera.told)
        assert "mother" not in told and str(letter.number) not in told and str(int(letter.sent_at)) not in told and last_told(meera) is None

        own = await club.own_book(meera)
        await own.press("restart", way="eye")
        await own.view(4, 13)
        await own.press("here")
        meera = await club.server.browser(like=meera)
        await meera.hello()
        assert meera.state["page"]["nights"][0]["open"] and only(await club.opens(meera)) == (WORDS, None, False)

        assert only(await told_next(nikhil)) == (WORDS, None, True)
        club.road.let_go()
        assert only(await told_next(nikhil)) == IN_KANNADA

        club.road.hold()
        await club.writes(asha, "And one more thing.")
        for page in (meera, nikhil):
            assert len(words(await told_until(page, lambda told: len(told["letters"]) == 2))) == 2
        for row in club.rows("letters"):
            await asha.press("take_back", letter=row.number)
        for page in (meera, nikhil):
            await told_until(page, lambda told: told["letters"] == [])
        club.road.let_go()
        await quiet()
        for page in (meera, nikhil):
            since = len(page.told)
            assert "letters" not in [message["t"] for message in await page.heard_since(since)]
        assert club.rows("letter_words") == []
