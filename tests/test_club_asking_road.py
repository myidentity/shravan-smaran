"""Asking the shelf of clubs through the whole server: `ask_clubs` and `hear_shelf` at `/club`, and `clubs_found`. Over stand-ins for Sarvam. What nobody is told of who reads in a club stands here too."""

import asyncio
import json
import logging

import pytest

from tests.clubs_stand_ins import AtTheClubs
from tests.server_club_asking import KANNADA, MOTHERS, OWN, SLOW, ask, found, told_of, with_clubs_to_ask
from tests.server_club_shelf import Shelf
from tests.server_web import running
from tests.shelf_stand_ins import FIVE, Wire, beside
from tests.stand_in import refused
from worker.spending import AtTheShelf as Asker

SECRET = "zibbledorf"


def by_name(page):
    return {row["name"]: row for row in page.state["shelf"]["clubs"]}


async def test_who_is_nobody_yet_asks_and_is_told_up_to_three_clubs_of_the_shelf_and_stays_nobody(tmp_path, made_night):
    async with with_clubs_to_ask(tmp_path, made_night, AtTheClubs(SLOW, OWN, MOTHERS, KANNADA)) as shelf:
        page = await shelf.visit()
        assert page.state["shelf"]["asks"] is True
        told = await found(page, 7)
        rows = by_name(page)
        assert told["q"] == 7 and told["how"] == "found" and [club["id"] for club in told["clubs"]] == [rows[name]["id"] for name in (SLOW, OWN, MOTHERS)]
        assert all(set(club) == {"id", "why"} for club in told["clubs"]) and page.secret is None and shelf.store.all("SELECT * FROM people WHERE own_road = 1") == []


async def test_what_is_missing_is_made_when_the_server_starts_and_for_a_new_club_when_somebody_comes(tmp_path, made_night):
    async with with_clubs_to_ask(tmp_path, made_night) as shelf:
        assert shelf.wire.asked == [] and shelf.asking.held == {}, "no club stood there yet"
        await shelf.visit()
        await asyncio.sleep(0.2)
        assert [len(texts) for texts in shelf.wire.asked] == [4] and len(shelf.asking.held) == 4
        shelf.opens("Late readers")
        await shelf.visit()
        await asyncio.sleep(0.2)
        assert [len(texts) for texts in shelf.wire.asked] == [4, 1]
    async with with_clubs_to_ask(tmp_path, made_night) as again:
        await asyncio.sleep(0.2)
        assert [len(texts) for texts in again.wire.asked] == [5] and len(again.asking.held) == 5, "and nobody has come yet"


@pytest.mark.parametrize("what", ["off", "shut", "full"])
async def test_a_club_that_does_not_stand_there_is_not_found(tmp_path, made_night, what):
    async with with_clubs_to_ask(tmp_path, made_night, AtTheClubs("Late readers")) as shelf:
        club, page = shelf.opens("Late readers"), await shelf.visit()
        assert [one["id"] for one in (await found(page))["clubs"]] == [(await shelf.on_it())[0]["id"]]
        _goes(shelf, club, what)
        assert (await found(page, 2, text="Somebody who reads late"))["how"] == "none"
        assert "Late readers" not in json.dumps(shelf.sarvam.given)


def _goes(shelf, club, what):
    if what == "full":
        for k in range(11):
            shelf.joins(club, f"Friend {k}")
    else:
        shelf.store.write("UPDATE clubs SET door = ? WHERE id = ?", what, club.id)


@pytest.mark.parametrize("what", ["off", "shut", "full"])
async def test_a_club_that_has_left_while_she_waited_is_not_shown_and_the_page_is_told_the_shelf_first(tmp_path, made_night, what):
    slow = AtTheClubs("Late readers", OWN)
    usual = slow._check

    async with with_clubs_to_ask(tmp_path, made_night, slow) as shelf:
        club, page = shelf.opens("Late readers"), await shelf.visit()

        async def check(**request):
            _goes(shelf, club, what)
            return await usual(**request)

        slow.decisions.create = check
        told = await found(page)
        assert [one["id"] for one in told["clubs"]] == [by_name(page)[OWN]["id"]]
        before = page.told[-2]
        assert before["t"] == "clubs" and [row["name"] for row in before["clubs"]] == [SLOW, KANNADA, MOTHERS, OWN]


async def test_where_the_only_one_that_suits_has_left_nothing_suits(tmp_path, made_night):
    async with with_clubs_to_ask(tmp_path, made_night, AtTheClubs("Late readers")) as shelf:
        club, page = shelf.opens("Late readers"), await shelf.visit()
        await found(page)
        _goes(shelf, club, "off")
        told = await found(page, 2)  # the same words within the minute: what was found is still held
        assert (told["how"], told["clubs"]) == ("none", [])


async def test_a_club_that_has_come_meanwhile_is_told_before_it_is_found(tmp_path, made_night):
    async with with_clubs_to_ask(tmp_path, made_night, AtTheClubs("Late readers")) as shelf:
        page = await shelf.visit()
        shelf.opens("Late readers")
        told = await found(page)
        assert page.told[-2]["t"] == "clubs" and page.told[-2]["clubs"][0]["id"] == told["clubs"][0]["id"]


async def test_who_has_gone_into_the_evening_meanwhile_is_told_of_no_club(tmp_path, made_night):
    async with with_clubs_to_ask(tmp_path, made_night, wire=Wire({"query: ": beside(*FIVE)}, later=0.1)) as shelf:
        page = await shelf.visit()
        await ask(page)
        assert (await page.press("join_now", code="en"))["t"] == "ok"
        await asyncio.sleep(1.0)
        await page.press("here")
        assert not [message for message in page.told if message["t"] in ("clubs", "clubs_found")] and shelf.sarvam.asked_to_write != []


async def test_what_a_club_was_found_by_is_forgotten_when_it_goes_also_where_nobody_comes(tmp_path, made_night):
    async with with_clubs_to_ask(tmp_path, made_night) as shelf:
        club = shelf.opens("Late readers")
        await shelf.visit()
        await asyncio.sleep(0.2)
        assert len(shelf.asking.held) == 5
        _goes(shelf, club, "off")
        shelf.live.open_evening.looked_at(set())  # as the server does about once a minute
        assert len(shelf.asking.held) == 4


# Of whom nothing is told


async def test_no_message_to_the_page_holds_a_name_a_number_of_people_a_letter_or_the_address_before_come_along(tmp_path, made_night):
    async with with_clubs_to_ask(tmp_path, made_night, AtTheClubs("Late readers", SLOW)) as shelf:
        club = shelf.opens("Late readers")
        reader, _ = shelf.joins(club, "Zubeida")
        shelf.joins(club, "Meenakshi")
        shelf.store.write("INSERT INTO letters (number, club, night, person, name, figure, language, words, typed, sent_at) VALUES (7, ?, 1, ?, 'Zubeida', 1, 'en', 'My aunt had a tree like that', 1, 0)", club.id, reader)
        page = await shelf.visit()
        word = by_name(page)["Late readers"]["id"]
        await found(page)
        shelf.joins(club, "Rukmini")
        await found(page, 2, text="Another one")
        await page.press("come_along", club="no such word")
        told, sent = json.dumps(page.told, ensure_ascii=False), repr(shelf.sarvam.everything_asked) + repr(shelf.wire.asked)
        for hidden in ("Asha", "Zubeida", "Meenakshi", "Rukmini", "My aunt", club.link):
            assert hidden not in told and hidden not in sent, f"{hidden}: neither to the page nor to Sarvam"
        for row in (row for message in page.told if message["t"] in ("visit", "clubs") for row in (message.get("shelf") or message)["clubs"]):
            assert set(row) == {"id", "name", "kind", "languages", "night", "about", "ours", "empty"} and not [value for key, value in row.items() if key != "night" and type(value) is int]
        assert {key for message in page.told if message["t"] == "clubs_found" for key in message} == {"t", "q", "how", "clubs"}
        assert (await page.press("come_along", club=word))["link"] == club.link


# Who may ask, and what is refused


@pytest.mark.parametrize("more", [{"text": ""}, {"text": "  "}, {"text": "x" * 301}, {"text": 7}, {"text": "\ud800"}, {"q": None}, {"q": -1}, {"code": "ta"}, {"code": None}])
async def test_what_cannot_be_asked_is_refused_and_nothing_is_sent(tmp_path, made_night, more):
    async with with_clubs_to_ask(tmp_path, made_night) as shelf:
        page = await shelf.visit()
        await asyncio.sleep(0.2)
        before = len(shelf.wire.asked)
        assert (await page.press("ask_clubs", **{"q": 1, "text": "Somebody", "code": "en", **more}))["t"] == "sorry" and len(shelf.wire.asked) == before


async def test_three_hundred_letters_can_be_asked(tmp_path, made_night):
    async with with_clubs_to_ask(tmp_path, made_night) as shelf:
        assert (await ask(await shelf.visit(), text="x" * 300))["t"] == "ok"


async def test_whoever_is_in_a_club_or_in_an_evening_or_on_another_page_asks_for_none(tmp_path, made_night):
    async with with_clubs_to_ask(tmp_path, made_night) as shelf:
        club = shelf.opens("Late readers")
        assert (await ask(await shelf.visit(shelf.secret)))["why"] == "in_club"
        visitor = await shelf.visit()
        await visitor.press("join_now", code="en")
        assert (await ask(visitor))["t"] == "sorry" and (await visitor.press("hear_shelf", code="en"))["t"] == "sorry"
        assert (await ask(await shelf.at_the_door(club)))["t"] == "sorry"
        alone = await shelf.server.alone()
        await alone.hello()
        assert (await ask(alone))["t"] == "sorry" and shelf.sarvam.asked_to_write == []


async def test_a_server_without_a_key_asks_for_none(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        shelf = Shelf(server)
        shelf.ours()
        page = await shelf.visit()
        assert page.state["shelf"]["asks"] is False and len(page.state["shelf"]["clubs"]) == 4
        assert (await ask(page))["t"] == "sorry" == (await page.press("hear_shelf", code="en"))["t"]


async def test_what_she_says_aloud_comes_back_in_words_from_the_same_address_as_at_the_books(tmp_path, made_night):
    async with with_clubs_to_ask(tmp_path, made_night) as shelf:
        page = await shelf.visit()
        word = (await page.press("hear_shelf", code="kn"))["word"]
        for status in (200, 404):
            async with shelf.server.http.post(f"{shelf.server.address}/shelf/heard/{word}", data=b"a sound", headers={"Content-Type": "audio/webm"}) as answer:
                assert answer.status == status
                assert status == 404 or await answer.json() == {"text": "Quiet poems for a rainy evening"}
        assert len(shelf.sarvam.heard) == 1 and shelf.sarvam.heard[0]["language_code"] == "kn-IN"


# Whose it is, and what it costs


async def test_a_newer_one_of_the_same_page_takes_the_place_of_the_older(tmp_path, made_night):
    async with with_clubs_to_ask(tmp_path, made_night, wire=Wire({"query: ": beside(*FIVE)}, later=0.1)) as shelf:
        page, another = await shelf.visit(), await shelf.visit()
        for q in (1, 2, 3):
            assert (await ask(page, q, text=f"Club number {q}"))["t"] == "ok"
        assert (await told_of(page, "clubs_found"))["q"] == 3
        await asyncio.sleep(0.4)
        await page.press("here")
        assert [message["q"] for message in page.told if message["t"] == "clubs_found"] == [3]
        assert len(shelf.sarvam.asked_to_write) == 1, "the older ones went no further"
        await another.press("here")
        assert not [message for message in another.told if message["t"] == "clubs_found"]


async def test_the_same_words_within_a_minute_cost_nothing_more_however_often(tmp_path, made_night):
    async with with_clubs_to_ask(tmp_path, made_night) as shelf:
        page = await shelf.visit()
        for q in range(11):
            assert (await found(page, q))["how"] == "found"
        assert len(shelf.sarvam.asked_to_write) == 1


async def test_books_and_clubs_are_one_sum_and_past_it_she_is_told_all(tmp_path, made_night):
    async with with_clubs_to_ask(tmp_path, made_night) as shelf:
        page, books = await shelf.visit(), await shelf.server.alone()
        await books.hello()
        assert (await books.press("ask_shelf", q=1, text="Quiet poems", code="en"))["t"] == "ok"
        await books.told_of("shelf_found")
        mark = next(row["shelf_address"] for row in _ledger(tmp_path) if row["shelf_address"])
        with shelf.spending.shelf_purse(Asker(None, mark)).take("test", 0.9) as entry:
            entry.settle("so many", 0.9)
        assert (await ask(page))["why"] == "all" and (await page.press("hear_shelf", code="en"))["why"] == "all"
        assert (await books.press("ask_shelf", q=2, text="Something else", code="en"))["why"] == "all"
        assert (await shelf.visit()).state["shelf"]["asks"] is True, "another one may ask still"


async def test_without_rupees_for_anybody_the_shelf_stands_there_and_cannot_be_asked(tmp_path, made_night):
    async with with_clubs_to_ask(tmp_path, made_night, rupees_a_day=10.1) as shelf:
        page = await shelf.visit()
        assert page.state["shelf"]["asks"] is False and len(page.state["shelf"]["clubs"]) == 4 and shelf.wire.asked == []


async def test_who_reads_at_her_own_book_pays_from_the_same_rupee_as_there(tmp_path, made_night):
    async with with_clubs_to_ask(tmp_path, made_night) as shelf:
        her = await shelf.server.reader("eye")
        await found(await shelf.visit(her.secret))
        await her.press("ask_shelf", q=1, text="Quiet poems", code="en")
        await her.told_of("shelf_found")
        assert len({row["shelf_person"] for row in _ledger(tmp_path)} - {"the clubs"}) == 1


def _ledger(folder):
    return [json.loads(row) for row in (folder / "ledger.jsonl").read_text().splitlines()]


# Kept nowhere


@pytest.mark.parametrize("wrong", [None, "refused", "check", "vectors"])
async def test_her_words_reach_no_file_and_no_log(tmp_path, made_night, caplog, wrong):
    caplog.set_level(logging.DEBUG)
    sarvam = {"refused": AtTheClubs(writings=[refused(500)]), "check": AtTheClubs(SLOW, checks=[ValueError(SECRET)])}.get(wrong, AtTheClubs(SLOW))
    async with with_clubs_to_ask(tmp_path, made_night, sarvam, Wire(goes_wrong=[400] * 9) if wrong == "vectors" else None) as shelf:
        told = await found(await shelf.visit(), text=f"A club about the {SECRET}")
        assert SECRET not in repr(told)
    assert SECRET not in caplog.text and not any(SECRET in repr(vars(record)) for record in caplog.records)
    assert not [file for file in tmp_path.rglob("*") if file.is_file() and SECRET.encode() in file.read_bytes()]
