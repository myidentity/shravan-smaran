"""What somebody kept from the night, all of it at once: the cards of the book, for whoever has finished it, at her own book alone. No card of her own, nobody's name but hers."""

import json

import pytest

from tests.made_night import CALLED, FIRST, LAST, LINES, LINES_OF_TWO, TWO_FIRST, TWO_LAST, night_in
from tests.server_visitor import visitor
from tests.server_web import running

SECRET = "zibbledorf"


async def finished(server, language="en", **where):
    one = await server.reader("eye", language, **where)
    await one.press("read_far", first=FIRST, last=LAST)
    return one


async def kept(page, night=1):
    return await page.press("night_cards", night=night)


@pytest.mark.parametrize("language", ["en", "kn"])
async def test_the_nights_cards_as_the_books_file_has_them_in_her_language(tmp_path, made_night, language):
    async with running(tmp_path, made_night) as server:
        told = await kept(await finished(server, language))
        given = made_night.cards()
        assert (told["t"], told["night"], told["name"]) == ("night_cards", 1, None) and 1 <= len(given) <= 3
        assert told["cards"] == [{"number": card.number, "title": card.title[language], "quote": LINES[language][card.line], "drawing": card.drawing} for card in given]
        assert set(told) == {"t", "n", "book", "night", "called", "cards", "name"} and told["called"] is None, "of Night One the page knows it itself"


async def test_it_writes_nothing(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        one = await finished(server)
        everything = "SELECT (SELECT group_concat(due || rung || coalesce(pressed, '')) FROM my_cards), (SELECT group_concat(place || line || furthest) FROM people)"
        before, told = server.stored(everything), len(one.told)
        assert (await kept(one))["t"] == "night_cards" and server.stored(everything) == before
        assert [message["t"] for message in one.told[told:]] == ["night_cards"], "and the page is told nothing else"


async def test_from_the_door_the_end_and_the_text_and_from_nowhere_else(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        one = await finished(server)
        assert (await kept(one))["t"] == "night_cards"
        await one.press("leave")
        assert one.you["place"] == "door" and (await kept(one))["t"] == "night_cards"
        await one.press("restart", way="ear")
        assert (await kept(one))["t"] == "sorry", "the book is being read to her"
        await one.press("pause")
        assert (await kept(one))["t"] == "sorry"
        await one.press("leave")
        assert (await kept(one))["t"] == "night_cards", "also inside a second reading: she has finished it once"


async def test_whoever_has_not_finished_is_told_no_word_of_them(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        one = await server.reader("eye")
        await one.view(FIRST, LAST - 1)
        await one.press("leave")
        assert (await kept(one)) == {"t": "sorry", "n": one.told[-1]["n"]}
        nobody = await server.alone()
        assert (await kept(nobody))["t"] == "sorry"
        await nobody.hello()
        assert (await kept(nobody))["t"] == "sorry"


@pytest.mark.parametrize("night", [0, 2, 3, "1", None, True, [1], 1.0])
async def test_whoever_has_finished_night_one_is_told_of_it_and_of_no_other(tmp_path, made_night, night):
    async with running(tmp_path, made_night) as server:
        assert (await kept(await finished(server), night))["t"] == "sorry"


async def test_night_twos_are_told_from_its_last_line_on_and_night_ones_stay_as_they_were(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        one = await finished(server)
        before = await kept(one)
        await one.press("go_on", way="eye", night=2)
        await one.press("read_far", first=TWO_FIRST, last=TWO_LAST - 1)
        assert (await kept(one, 2))["t"] == "sorry", "one line is left"
        assert {card["night"] for card in await cards_of(one)} == {1}
        await one.press("read_far", first=TWO_FIRST, last=TWO_LAST)
        two = await kept(one, 2)
        assert (two["t"], two["night"], two["called"]) == ("night_cards", 2, CALLED["en"]) and [card["number"] for card in two["cards"]] == [11, 12, 13]
        assert [card["quote"] for card in two["cards"]] == [LINES_OF_TWO["en"][line] for line in (15, 16, 18)]
        assert {**await kept(one), "n": 0} == {**before, "n": 0}


async def test_who_reads_both_in_one_sitting_is_told_all_six_and_each_may_be_pressed(tmp_path, made_night):
    """By messages alone, as a page sends them: Night Two's three stand in `cards` beside Night One's, each with its night, and each has its sound."""
    async with running(tmp_path, made_night) as server:
        one = await finished(server)
        assert [(card["night"], card["given"]) for card in await cards_of(one)] == [(1, True)] * 3
        await one.press("go_on", way="eye", night=2)
        await one.press("read_far", first=TWO_FIRST, last=TWO_LAST)
        told = await cards_of(one)
        assert [(card["night"], card["given"], card["new"]) for card in told] == [(1, True, True)] * 3 + [(2, True, True)] * 3
        assert told[3]["sounds"] == {side: f"/card-sound/en/11/{side}.m4a" for side in ("front", "back")}
        for card in told:
            assert (await one.press("remembered", card=card["number"], day=one.day))["t"] == "ok"
        assert await cards_of(one) == []


async def test_without_night_two_here_nobody_is_told_of_it(tmp_path):
    async with running(tmp_path, night_in(tmp_path / "book", nights=1)) as server:
        one = await finished(server)
        assert (await kept(one, 2))["t"] == "sorry" and {card["night"] for card in await cards_of(one)} == {1}
        assert (await kept(one))["t"] == "night_cards"


async def cards_of(page):
    """What her page is told when it asks for the cards of today."""
    already = len(page.told)
    assert (await page.press("cards"))["t"] == "ok"
    message = [one for one in page.told[already:] if one["t"] == "cards"][-1]
    page.day = message["day"]
    return message["cards"]


async def test_in_a_club_and_at_an_open_evening_it_is_not_told(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        guest = await server.guest(name="Asha")
        server.stored("UPDATE people SET furthest = ? WHERE name = 'Asha'", LAST)
        assert (await kept(guest))["t"] == "sorry"
        one = await visitor(server)
        await one.hello()
        assert (await kept(one))["t"] == "sorry"
        await one.join()
        assert (await kept(one))["t"] == "sorry", "a visitor's row stands at the night's end from the beginning"


async def test_the_one_name_it_tells_is_that_of_her_own_row(tmp_path, made_night):
    """Beside her a friend, a club with a name, a letter, and a question of her own that has become a card."""
    async with running(tmp_path, made_night) as server:
        guest, friend = await server.guest(name="Asha"), await server.guest(name=f"Meera {SECRET}")
        server.stored("UPDATE clubs SET name = ? WHERE alone = 0", f"The {SECRET} club")
        page = await server.alone(like=guest)
        await page.hello()
        await page.press("go_on", way="eye")
        await page.press("read_far", first=FIRST, last=LAST)
        her = server.stored("SELECT id FROM people WHERE name = 'Asha'")[0][0]
        await page.ask_in_writing(5, f"What is a {SECRET}?")
        server.stored("UPDATE my_cards SET due = '2000-01-01' WHERE person = ?", her)
        told = await kept(page)
        assert told["name"] == "Asha" and SECRET not in json.dumps(told, ensure_ascii=False)
        assert [card["number"] for card in told["cards"]] == [card.number for card in made_night.cards()]
        assert friend is not None
