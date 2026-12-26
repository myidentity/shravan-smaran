"""Night Two over the real server: its addresses, what a page is told of it and when, and that nobody who has not finished Night One gets a word of it, whatever is sent by hand."""

import json

import pytest
from yarl import URL

from tests.made_night import CALLED, LINES_OF_TWO, night_in
from tests.made_cards import CARDS_OF_TWO
from tests.server_visitor import visitor
from tests.server_web import running

# Everything by which Night Two could be known: its lines, its cards, what it is called, somebody who lives in it, the addresses of what belongs to it
ITS_OWN = [*LINES_OF_TWO["en"].values(), *LINES_OF_TWO["kn"].values(), *CALLED.values(), "Bhika", "ಭಿಕಾ", "/2/", "night-02"]
ITS_OWN += [text for card in CARDS_OF_TWO for part in (card["question"], card["title"], *card["points"]) for text in part.values()]


async def got(server, address):
    async with server.http.get(server.address + address) as answer:
        return answer.status, answer.headers.get("Content-Type"), await answer.read()


@pytest.mark.parametrize("language", ["en", "kn"])
async def test_each_night_has_its_own_address_and_says_its_own_lines_and_seconds(tmp_path, made_night, language):
    async with running(tmp_path, made_night) as server:
        one, two = [json.loads((await got(server, address))[2]) for address in (f"/night/{language}.json", f"/night/2/{language}.json")]
        assert (one["first"], one["last"], URL(one["sound"]).path) == (4, 13, f"/sound/{language}.m4a")
        assert (two["first"], two["last"], URL(two["sound"]).path, two["seconds"]) == (14, 21, f"/sound/2/{language}.m4a", {"en": 8.0, "kn": 10.5}[language])
        assert two["lines"] == {str(line): text for line, text in LINES_OF_TWO[language].items()} and set(two["starts"]) == set(two["lines"])
        assert min(map(int, two["pictures"]["by_ear"])) == 14 and set(one) == set(two)
        assert not {*one["lines"]} & {*two["lines"]}
        sound = await got(server, two["sound"])
        assert sound[:2] == (200, "audio/mp4") and sound[2] == made_night.numbered(2).sound(language).read_bytes() != (await got(server, one["sound"]))[2]


@pytest.mark.parametrize("address", ["/night/1/en.json", "/night/3/en.json", "/night/0/en.json", "/night/2/hi.json", "/night/x/en.json", "/night/٢/en.json", "/night/00002/en.json", "/sound/3/en.m4a", "/sound/1/en.m4a"])
async def test_any_other_address_is_none(tmp_path, made_night, address):
    async with running(tmp_path, made_night) as server:
        assert (await got(server, address))[0] == 404


async def test_a_page_learns_of_night_two_when_night_one_is_finished_the_same_moment(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        page = await server.alone()
        await page.hello()
        assert page.state["nights"] == []
        await page.press("begin", code="kn", way="eye")
        assert page.state["nights"] == [{"number": 1, "stage": "not_begun", "first": 4, "line": 4, "minutes": 1, "left": None, "called": None}]
        await page.view(4, 6)
        await page.press("leave")
        assert page.state["nights"] == [{"number": 1, "stage": "inside", "first": 4, "line": 4, "minutes": 1, "left": 1, "called": None}]
        await page.press("go_on", way="eye")
        await page.press("read_far", first=9, last=13)
        assert page.state["nights"][1] == {"number": 2, "stage": "not_begun", "first": 14, "line": 14, "minutes": 1, "left": None, "called": CALLED["kn"]}
        await page.press("leave")
        await page.press("language", code="en")
        assert page.state["nights"][1]["called"] == CALLED["en"]
        assert (await page.press("go_on", way="ear", night=2))["t"] == "ok"
        assert (page.you["place"], page.you["line"], page.you["furthest"], page.you["finished"]) == ("reading", 14, 13, False)


def told_of_it(page):
    everything = json.dumps(page.told, ensure_ascii=False)
    return [word for word in ITS_OWN if word in everything]


async def test_whoever_has_not_finished_night_one_gets_no_word_of_night_two_whatever_is_sent(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        page = await server.reader("eye", "en")
        await page.view(4, 12)
        for t, what in (
            ("go_on", {"way": "ear", "night": 2}), ("go_on", {"way": "eye", "night": 2}), ("restart", {"way": "ear", "night": 2}), ("restart", {"way": "eye", "night": 2}),
            ("read_far", {"first": 14, "last": 21}), ("read_far", {"first": 13, "last": 14}), ("night_cards", {"night": 2}),
        ):  # fmt: skip
            assert (await page.press(t, **what)) == {"t": "sorry", "n": page.told[-1]["n"]}, "and no word on why"
        for t, what in (("view", {"first": 14, "last": 15}), ("view", {"first": 13, "last": 14}), ("at", {"line": 14})):
            await page.send(t=t, **what)
        await page.press("go_on", way="ear")
        for line in (14, 21):
            await page.send(t="at", line=line)
        await page.press("here")
        assert page.you["furthest"] == 12 and told_of_it(page) == [] and len(page.state["nights"]) == 1


async def test_a_visitor_of_the_open_evening_has_finished_nothing_of_night_two(tmp_path, made_night):
    """The row of a visit stands at Night One's last line from the beginning. That opens no other night."""
    async with running(tmp_path, made_night) as server:
        one = await visitor(server)
        await one.talks()
        for t, what in (("go_on", {"way": "ear", "night": 2}), ("restart", {"way": "ear", "night": 2}), ("night_cards", {"night": 2}), ("at", {"line": 14})):
            assert t == "at" or (await one.press(t, **what))["t"] == "sorry"
        await one.press("enough")
        assert told_of_it(one) == []
        assert server.stored("SELECT max(line), max(furthest) FROM people") == [(13, 13)]


async def test_without_a_file_of_night_two_nothing_is_said_of_it_and_all_is_as_before(tmp_path):
    book = night_in(tmp_path / "book")
    book.numbered(2).sound("kn").unlink()
    from book.reading import Night

    book = Night(folder=book.folder, sounds=book.sounds, part=book.part)
    (tmp_path / "server").mkdir()
    async with running(tmp_path / "server", book) as server:
        page = await server.reader("eye", "en")
        await page.press("read_far", first=4, last=13)
        await page.press("leave")
        assert [row["number"] for row in page.state["nights"]] == [1] and told_of_it(page) == []
        assert (await page.press("go_on", way="eye", night=2))["t"] == "sorry" and (await got(server, "/night/2/en.json"))[0] == 404
