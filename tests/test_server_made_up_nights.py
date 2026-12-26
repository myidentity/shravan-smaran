"""The two made-up books that the tests read, each of two nights: files for the real server, and what the stand-in for it says. A test that leans on them sees only what
they tell apart."""

import asyncio
import json
from itertools import pairwise
from types import SimpleNamespace

import pytest

from book.cut import name_of
from book.night import times_file, write_json, write_lines
from book.one_night import called_file
from book.reading import Night
from server.nights import told as told_of_nights
from tests.made_cards import cards_of_two_in
from tests.made_night import CALLED, PART, TWO, TWO_PART
from tests.made_pictures import COLOURS, COLOURS_OF_TWO, pictures_in
from tests.page_alone_server import AloneServer
from tests.page_server import FIRST, StandInServer, a_night, the_night_after
from tests.server_web import running

LANGUAGES = ("en", "kn")


NUMBERS = (1, 2)


def as_files(first, second, folder):
    """The stand-in's book, written as `book.text` and `book.record` leave the real one, and opened. `second`: None where Night Two is not here."""
    texts, sounds = folder / "texts", folder / "sounds"
    texts.mkdir()
    _a_night_in(1, first, PART, texts, sounds)
    if second:
        _a_night_in(2, second, TWO_PART, texts, sounds.with_name(TWO))
        for name in ("mr.tsv", "who.txt", "people.txt"):
            (texts / f"{TWO}.{name}").write_text("", encoding="utf-8")
        called_file(texts, 2).write_text(json.dumps(CALLED, ensure_ascii=False), encoding="utf-8")
        cards_of_two_in(texts, sounds.with_name(TWO), TWO_PART)
    return Night(folder=texts, sounds=sounds, part=PART)


def _a_night_in(number, night, part, texts, sounds):
    for code, told in night.items():
        write_lines(texts / f"{name_of(number)}.{code}.tsv", {int(line): text for line, text in told["lines"].items()})
        times = {"language": code, "part": part, "seconds": told["seconds"], "starts": told["starts"]}
        write_json(times_file(code, part, texts, number), times)
        (sounds / code).mkdir(parents=True)
        (sounds / code / f"part-{part}.m4a").write_bytes(b"a sound")
    pictures_in(texts, part, night["en"]["first"], night["en"]["last"], night=number)


@pytest.fixture
async def both(tmp_path):
    """The real server and the stand-in, on the same book."""
    stand_in = StandInServer(tmp_path)
    async with running(tmp_path, as_files(a_night(), the_night_after(a_night()), tmp_path)) as real:
        yield real, stand_in
    await asyncio.to_thread(stand_in.stop)


async def told(http, address):
    async with http.get(address) as answer:
        return answer.status, answer.headers.get("Content-Type"), answer.headers.get("Cache-Control"), await answer.read()


@pytest.mark.parametrize("at", ["", "2/"])
@pytest.mark.parametrize("code", LANGUAGES)
async def test_the_stand_in_says_of_each_night_what_the_real_server_says(both, code, at):
    nights = []
    for server in both:
        async with both[0].http.get(f"{server.address}/night/{at}{code}.json") as answer:
            nights.append(await answer.json())
    real, stand_in = nights
    real["sound"], word = real["sound"].split("?v=")  # made of the file's bytes: the stand-in's files are never made anew, so its address has none
    assert word
    assert set(real) == set(stand_in) and set(real["pictures"]) == set(stand_in["pictures"])
    assert real == stand_in and real["pictures"]["by_ear"] and real["pictures"]["plates"]


async def test_neither_answers_for_night_one_by_its_number_or_for_a_night_that_is_not_here(both):
    for server in both:
        for address in ("/night/1/en.json", "/sound/1/en.m4a", "/night/3/en.json", "/sound/3/kn.m4a"):
            assert (await told(both[0].http, server.address + address))[0] == 404


@pytest.mark.parametrize("second", [True, None])
@pytest.mark.parametrize("code", LANGUAGES)
def test_the_stand_in_tells_of_the_nights_what_the_real_book_tells(tmp_path, code, second):
    """Of whoever has not begun, is inside, has finished: Night One, then Night Two; and of whoever hears Night One once more with a place in Night Two."""
    one = a_night()
    two = the_night_after(one) if second else None
    real, stand_in = as_files(one, two, tmp_path), AloneServer(tmp_path)
    try:
        stand_in.read(one, two)
        first, last = one["en"]["first"], one["en"]["last"]
        places = [(first, first - 1), (first, first), (first + 9, first + 12), (last, last), (first + 4, last)]
        places += [(last + 1, last), (last + 1, last + 1), (last + 5, last + 9), (last + 20, last + 20), (first + 4, last + 9), (last + 3, last + 20)] if second else []
        for line, furthest in places:
            stand_in.be(code, line=line, furthest=furthest)
            theirs = stand_in.state()["nights"]
            assert theirs == told_of_nights(real, SimpleNamespace(line=line, furthest=furthest, language=code)), (line, furthest)
            assert [night["number"] for night in theirs] == ([1, 2] if second and furthest >= last else [1])
    finally:
        stand_in.stop()


async def test_the_stand_in_hands_out_the_pictures_as_the_real_server_does(both):
    real, stand_in = both
    nights = [a_night(), the_night_after(a_night())]
    addresses = {address for night in nights for address in night["en"]["pictures"]["by_ear"].values()} | {"/picture/made-up/05.webp", "/picture/none/01.webp"}
    assert len(addresses) == len(COLOURS) + len(COLOURS_OF_TWO) + 2
    for address in addresses:
        status, kind, kept, body = await told(real.http, stand_in.address + address)
        if status == 200:
            assert (status, kind, kept, body) == await told(real.http, real.address + address) and kind == "image/webp"
        else:
            assert status == (await told(real.http, real.address + address))[0] == 404


def seconds_of(made_night):
    """{name of a night: {language: (its starts, its length)}} of all four."""
    one = a_night()
    two = the_night_after(one)
    real = {f"made_night, {n}": {code: (list(made_night.numbered(n).starts(code).values()), made_night.numbered(n).seconds(code)) for code in LANGUAGES} for n in NUMBERS}
    return real | {
        f"a_night, {n}": {code: (list(night[code]["starts"].values()), night[code]["seconds"]) for code in LANGUAGES} for n, night in zip(NUMBERS, (one, two), strict=True)
    }


@pytest.mark.parametrize("night", ["made_night, 1", "made_night, 2", "a_night, 1", "a_night, 2"])
def test_no_moment_of_the_kannada_sound_is_right_by_the_english_seconds(made_night, night):
    """Whoever takes the one for the other is a whole line wrong, or more, from the second line on. Both begin with their first line, as in the book."""
    (english, whole), (kannada, longer) = (seconds_of(made_night)[night][code] for code in LANGUAGES)
    assert english[0] == kannada[0] == 0 and len(english) == len(kannada)
    assert all(own >= after for own, after in zip(kannada[1:], english[2:], strict=False)), "the English is at least one line further"
    assert not set(kannada[1:]) & set(english) and longer > whole
    assert all(one < two for one, two in pairwise([*kannada, longer]))


@pytest.mark.parametrize("book", ["made_night", "a_night"])
def test_the_kannada_of_night_two_is_not_right_by_night_ones_either(made_night, book):
    """By line for line both start at nothing; the second line already begins at another second."""
    one, two = (seconds_of(made_night)[f"{book}, {n}"]["kn"][0] for n in NUMBERS)
    assert all(mine != other for mine, other in zip(one[1:], two[1:], strict=False))


@pytest.mark.parametrize("at", ["", "2/"])
async def test_the_stand_ins_sound_is_as_long_as_the_lines_of_its_language(both, at):
    real, stand_in = both
    english, kannada = [len((await told(real.http, f"{stand_in.address}/sound/{at}{code}.m4a"))[3]) for code in LANGUAGES]
    assert kannada > english


def test_night_two_goes_on_where_night_one_ends_and_no_line_picture_or_sentence_is_in_both(made_night):
    one = a_night()
    two = the_night_after(one)
    assert two["en"]["first"] == one["en"]["last"] + 1 and made_night.numbered(2).first == made_night.last + 1
    for code in LANGUAGES:
        assert not set(one[code]["lines"].values()) & set(two[code]["lines"].values())
        assert not set(one[code]["pictures"]["by_ear"].values()) & set(two[code]["pictures"]["by_ear"].values())
    assert made_night.pictures().folder != made_night.numbered(2).pictures().folder and not set(COLOURS.values()) & set(COLOURS_OF_TWO.values())


@pytest.mark.parametrize("lines", [1, 8, 30])
def test_the_made_up_table_holds_what_a_page_can_get_wrong(lines):
    night = a_night(lines=lines)
    by_ear, plates = (night["en"]["pictures"][way] for way in ("by_ear", "plates"))
    assert night["kn"]["pictures"] == night["en"]["pictures"] and by_ear[str(FIRST)] and all(int(line) < FIRST + lines for line in by_ear)
    if lines >= 8:
        assert len(by_ear) >= 4 and len(set(by_ear.values())) == len(by_ear) - 1, "one comes back"
        assert len(plates) == len(by_ear) - 1 and set(plates.items()) < set(by_ear.items())
