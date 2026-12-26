"""The stand-in's second book against the real server's: what its address gives, and what a page is told after each of many presses, made on both in the same order, those that are refused among them."""

import asyncio
import json
import random
from dataclasses import replace

import pytest

from book.about import SHEET
from book.books import BOOKS
from book.night import NIGHT, times_file, write_json, write_lines
from book.one_night import called_file
from book.reading import Night
from server.moves import Refused
from server.nights import told as told_of_nights
from tests.made_night import PART
from tests.made_second import KEY, SECOND_CALLED, SECOND_FIRST, SECOND_PART, _cards_in, colours_in
from tests.made_pictures import pictures_file, table_for
from tests.page_alone_server import AloneServer
from tests.page_second_book import FIRST_BOOK, SECOND_BOOK, a_night_of_the_second
from tests.page_server import a_night, the_night_after
from tests.server_alone import MadeReader
from tests.server_web import running
from tests.test_server_made_up_nights import as_files

LINES = 20


def second_as_files(told, folder):
    """The stand-in's second book, written as the commands of the book leave the real one, and opened."""
    texts, sounds, real = folder / "second-texts", folder / "second-sounds" / NIGHT, BOOKS[KEY]
    texts.mkdir()
    for code, part in told.items():
        write_lines(texts / f"{NIGHT}.{code}.tsv", {int(line): text for line, text in part["lines"].items()})
        write_json(times_file(code, SECOND_PART, texts), {"language": code, "part": SECOND_PART, "seconds": part["seconds"], "starts": part["starts"]})
        (sounds / code).mkdir(parents=True)
        (sounds / code / f"part-{SECOND_PART}.m4a").write_bytes(b"a sound")
    for name in ("bn.tsv", "who.txt", "people.txt"):
        (texts / f"{NIGHT}.{name}").write_text("", encoding="utf-8")
    (texts / SHEET).write_text("", encoding="utf-8")
    (texts / "names.json").write_bytes((real.folder / "names.json").read_bytes())
    called_file(texts, 1).write_text(json.dumps(SECOND_CALLED, ensure_ascii=False), encoding="utf-8")
    _cards_in(texts, sounds)
    write_json(pictures_file(SECOND_PART, texts), table_for(SECOND_FIRST, SECOND_FIRST + LINES - 1))
    colours_in(texts / "pictures")
    return Night(folder=texts, sounds=sounds, part=SECOND_PART, book=replace(real, folder=texts))


@pytest.fixture
def real_books(tmp_path):
    first = as_files(a_night(), the_night_after(a_night()), tmp_path)
    return Night(folder=first.folder, sounds=first.sounds, part=PART, beside=(second_as_files(a_night_of_the_second(LINES), tmp_path),))


@pytest.fixture
def stand_in(tmp_path):
    server = AloneServer(tmp_path)
    yield server
    server.stop()


async def test_its_night_and_its_pictures_stand_at_the_same_addresses_and_say_the_same(tmp_path, real_books, stand_in):
    async with running(tmp_path, real_books) as real:
        for code in ("en", "kn"):
            both = []
            for address in (real.address, stand_in.address):
                async with real.http.get(f"{address}/book/{SECOND_BOOK}/night/1/{code}.json") as answer:
                    both.append(await answer.json())
            both[0]["sound"], word = both[0]["sound"].split("?v=")  # made of the file's bytes: the stand-in's files are never made anew, so its address has none
            assert word and both[0] == both[1] and len(both[0]["lines"]) == LINES
        picture = both[0]["pictures"]["by_ear"]["10001"]
        bodies = []
        for address in (real.address, stand_in.address):
            async with real.http.get(address + picture) as answer:
                bodies.append((answer.status, answer.content_type, await answer.read()))
        assert bodies[0] == bodies[1]
        for wrong in (f"/book/{FIRST_BOOK}/night/1/en.json", f"/book/{SECOND_BOOK}/night/2/en.json", "/book/godaan/night/1/en.json", f"/book/{SECOND_BOOK}/night/1/hi.json"):
            for address in (real.address, stand_in.address):
                async with real.http.get(address + wrong) as answer:
                    assert answer.status == 404, (address, wrong)
    await asyncio.sleep(0)


def presses(by):
    """One press or another, many of them such as no page would send."""
    lines = [by.choice([*range(252, 302), *range(10001, 10021), 251, 10000, 10021]) for _ in range(2)]
    first, last = sorted(lines)
    way, night, book = by.choice(["ear", "eye"]), by.choice([None, None, 1, 2, 3]), by.choice([None, None, FIRST_BOOK, SECOND_BOOK, SECOND_BOOK, "godaan"])
    return by.choice([
        ("go_on", {"way": way, "line": by.choice([None, first]), "night": night, "book": book}), ("go_on", {"way": way, "line": None, "night": None, "book": None}),
        ("restart", {"way": way, "night": night, "book": book}), ("open_book", {"book": book}), ("leave", {}), ("pause", {"line": first}), ("ended", {}),
        ("at", {"line": first}), ("at", {"line": by.choice([281, 301, 10020])}), ("view", {"first": first, "last": last}), ("read_far", {"first": max(first, last - 8), "last": last}),
        ("read_far", {"first": 270, "last": 281}), ("read_far", {"first": 10005, "last": 10020}), ("language", {"code": by.choice(["en", "kn"])}),
    ])  # fmt: skip


@pytest.mark.parametrize("seed", range(12))
def test_whatever_she_presses_both_tell_the_same_of_every_book(tmp_path, real_books, stand_in, seed):
    by = random.Random(seed)
    made = MadeReader(tmp_path / "club.db", real_books, way="ear")
    stand_in.be("en", place="reading", way="ear", line=252, furthest=251)
    taken = 0
    for step in range(150):
        t, what = presses(by)
        if t == "read_far" and stand_in.you["place"] == "text" and not (stand_in._is_line(what["first"]) and stand_in._is_line(what["last"])):
            continue  # no page sends it, and the stand-in does not look
        try:
            getattr(made.moves, t)(made.id, *what.values())
            real = True
        except Refused:
            real = False
        theirs = getattr(stand_in, f"_on_{t}")(what) is not False
        her = made.moves.her(made.id)
        told = {
            "book": real_books.book_at(her.line).book.key, "line": her.line, "furthest": her.furthest, "place": her.place, "way": her.way, "language": her.language, "finished": made.moves.has_finished(her),
        }  # fmt: skip
        state = stand_in.state()
        assert {name: state["you"][name] for name in told} == told, (step, t, what)
        assert state["books"] == made.moves.places.stages(made.id) and state["nights"] == told_of_nights(real_books.book_at(her.line), her), (step, t, what)
        assert t in ("at", "view") or real == theirs, (step, t, what, "one took it, the other did not")
        taken += real
    assert taken > 30 and {one["stage"] for one in state["books"]} != {"not_begun"}
