"""Two books at `/`, over real web sockets and at their addresses: which one a page has open, what it is told of the other, and that whoever asks for one is never given a line, a sound or a picture of
the other."""

import json
import re

import pytest

from book.shelf import load_shelf
from tests.made_night import CALLED, LINES
from tests.made_second import SECOND_CALLED, SECOND_FIRST, SECOND_LAST, SECOND_LINES, SECOND_SHEET, SECOND_WHO
from tests.server_web import running

FIRST, SECOND = "shyamchi_aai", "hungry_stones"
NOTHING_OF_THE_SECOND = [*SECOND_LINES["en"].values(), *SECOND_LINES["kn"].values(), *SECOND_CALLED.values(), "Karim", SECOND_WHO, SECOND_SHEET.strip(), "10001", "10006"]


def stages(page):
    return [(book["id"], book["stage"]) for book in page.state["books"]]


def nights(page):
    return [(night["number"], night["stage"], night["first"], night["line"], night["called"]) for night in page.state["nights"]]


async def got(server, address):
    """(status, what came, its kind)."""
    async with server.http.get(server.address + address) as answer:
        return answer.status, await answer.read(), answer.content_type


# At the addresses


@pytest.mark.parametrize("code", ["en", "kn"])
async def test_a_night_of_the_second_book_stands_at_an_address_that_says_the_book(tmp_path, two_books, code):
    async with running(tmp_path, two_books) as server:
        status, body, _ = await got(server, f"/book/{SECOND}/night/1/{code}.json")
        told = json.loads(body)
        assert status == 200 and (told["book"], told["called"], told["language"]) == (SECOND, SECOND_CALLED[code], code)
        row = next(book for book in load_shelf().books if book.id == SECOND)
        assert (told["name"], told["writer"], told["says"]) == (row.name[code], row.writer[code], row.says[code])
        assert (told["first"], told["last"], told["seconds"]) == (SECOND_FIRST, SECOND_LAST, {"en": 6.0, "kn": 9.5}[code])
        assert told["lines"] == {str(n): text for n, text in SECOND_LINES[code].items()} and list(told["starts"]) == [str(n) for n in range(10001, 10007)]
        assert re.fullmatch(rf"/book/{SECOND}/sound/1/{code}\.m4a\?v=[0-9a-f]{{12}}", told["sound"])
        assert set(told["pictures"]["by_ear"].values()) == {f"/book/{SECOND}/picture/made-up/{name}.webp" for name in ("01", "02", "03")}


async def test_its_sound_and_its_pictures_are_not_those_that_the_first_book_has_under_the_same_names(tmp_path, two_books):
    second = two_books.books[1]
    async with running(tmp_path, two_books) as server:
        for ours, file in (("sound/1/kn.m4a", second.sounds / "kn" / "part-1.m4a"), ("picture/made-up/01.webp", second.folder / "pictures" / "made-up" / "01.webp")):
            status, body, _ = await got(server, f"/book/{SECOND}/{ours}")
            assert status == 200 and body == file.read_bytes()
        assert (await got(server, "/picture/made-up/01.webp"))[1] == (two_books.folder / "pictures" / "made-up" / "01.webp").read_bytes()
        assert (await got(server, "/sound/kn.m4a"))[1] == (two_books.sounds / "kn" / "part-2.m4a").read_bytes()
        _, _, kind = await got(server, f"/book/{SECOND}/sound/1/en.m4a")
        assert kind == "audio/mp4", "an iPhone plays it under this kind only"


async def test_what_is_no_book_no_night_or_no_language_that_is_here_is_not_found(tmp_path, two_books, made_night):
    wrong = [
        f"/book/{FIRST}/night/1/en.json", f"/book/{FIRST}/sound/1/en.m4a", f"/book/{FIRST}/picture/made-up/01.webp", "/book/godaan/night/1/en.json", "/book/godaan/picture/made-up/01.webp", f"/book/{SECOND}/night/2/en.json",
        f"/book/{SECOND}/night/0/en.json", f"/book/{SECOND}/night/x/en.json", f"/book/{SECOND}/night/1/te.json", f"/book/{SECOND}/night/1/xx.json", f"/book/{SECOND}/picture/made-up/04.webp",
        f"/book/{SECOND}/picture/made-up-two/01.webp", f"/book/{SECOND}/night/en.json",
    ]  # fmt: skip
    async with running(tmp_path, two_books) as server:
        assert {address: (await got(server, address))[0] for address in wrong} == dict.fromkeys(wrong, 404)
    async with running(tmp_path / "alone", made_night) as server:
        assert (await got(server, f"/book/{SECOND}/night/1/en.json"))[0] == 404, "where it is not here no address answers for it"


async def test_the_shelf_says_that_it_can_be_read(tmp_path, two_books):
    async with running(tmp_path, two_books) as server:
        told = json.loads((await got(server, "/shelf/en.json"))[1])
        assert {book["id"]: book["nights"] for book in told["books"]}[SECOND] == 1


# On her page


async def test_a_newcomer_is_told_of_no_book_and_can_begin_with_the_second(tmp_path, two_books):
    async with running(tmp_path, two_books) as server:
        page = await server.alone()
        await page.hello()
        assert page.state["books"] == [] and page.you is None
        assert (await page.press("begin", code="kn", way="ear", book="godaan"))["t"] == "sorry" and page.secret is None
        assert (await page.press("begin", code="kn", way="ear", book=SECOND))["t"] == "ok"
        assert (page.you["book"], page.you["line"], page.you["furthest"], page.you["place"]) == (SECOND, 10001, 10000, "reading")
        assert stages(page) == [(FIRST, "not_begun"), (SECOND, "not_begun")]
        assert nights(page) == [(1, "not_begun", 10001, 10001, SECOND_CALLED["kn"])]
        await page.send(t="at", line=10002)
        await page.until(lambda state: state["you"]["line"] == 10002)
        assert stages(page) == [(FIRST, "not_begun"), (SECOND, "inside")]


async def test_her_page_is_told_the_open_book_and_of_the_other_one_word(tmp_path, two_books):
    async with running(tmp_path, two_books) as server:
        page = await server.reader("ear")
        await page.send(t="at", line=6)
        assert (await page.press("leave"))["t"] == "ok"
        assert (page.you["book"], page.you["line"]) == (FIRST, 6) and stages(page) == [(FIRST, "inside"), (SECOND, "not_begun")]
        everything = json.dumps(page.told, ensure_ascii=False)
        assert not [one for one in NOTHING_OF_THE_SECOND if one in everything], "nothing of it before she opens it"

        assert (await page.press("open_book", book=SECOND))["t"] == "ok"
        assert (page.you["book"], page.you["line"], page.you["furthest"], page.you["finished"], page.you["place"]) == (SECOND, 10001, 10000, False, "door")
        assert nights(page) == [(1, "not_begun", 10001, 10001, SECOND_CALLED["en"])]
        first = json.dumps(page.state, ensure_ascii=False)
        assert CALLED["en"] not in first and LINES["en"][6] not in first

        assert (await page.press("go_on", way="eye", book=SECOND))["t"] == "ok"
        await page.view(10001, 10006)
        await page.until(lambda state: state["you"]["furthest"] == 10006)
        assert page.you["finished"] and stages(page) == [(FIRST, "inside"), (SECOND, "finished")]
        assert (await page.press("go_on", way="ear", book=FIRST))["t"] == "ok"
        assert (page.you["book"], page.you["line"], page.you["furthest"], page.you["finished"]) == (FIRST, 6, 6, False)


async def test_open_book_is_no_press_from_within_a_book_nor_in_a_club(tmp_path, two_books):
    async with running(tmp_path, two_books) as server:
        page = await server.reader("eye")
        assert (await page.press("open_book", book=SECOND))["t"] == "sorry" and page.you["book"] == FIRST
        guest = await server.guest()
        assert (await guest.press("open_book", book=SECOND))["t"] == "sorry"


async def test_she_comes_back_to_the_book_she_had_open_and_from_a_club_to_the_first(tmp_path, two_books):
    async with running(tmp_path, two_books) as server:
        page = await server.reader("eye")
        await page.press("go_on", way="eye", book=SECOND)
        await page.view(10001, 10003)
        again = await server.alone(like=page)
        await again.hello()
        assert (again.you["book"], again.you["furthest"], again.you["place"]) == (SECOND, 10003, "door")
        for from_club, book in ((False, SECOND), ("yes", SECOND), (True, FIRST)):
            again = await server.alone(like=page)
            await again.hello(from_club=from_club)
            assert again.you["book"] == book, from_club
        assert stages(again) == [(FIRST, "not_begun"), (SECOND, "inside")]


async def test_where_the_second_book_is_not_here_no_message_speaks_of_it(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        page = await server.reader("ear")
        await page.press("leave")
        assert (await page.press("open_book", book=SECOND))["t"] == "sorry"
        assert stages(page) == [(FIRST, "not_begun")] and SECOND not in json.dumps(page.told)
