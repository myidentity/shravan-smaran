"""The two made-up nights that the tests read: files for the real server, and what the stand-in for it says. A test that leans on them sees only what
they tell apart."""

import asyncio
from itertools import pairwise

import pytest

from book.night import NIGHT, times_file, write_json, write_lines
from book.reading import Night
from tests.made_night import PART
from tests.made_pictures import COLOURS, pictures_in
from tests.page_server import FIRST, StandInServer, a_night
from tests.server_web import running

LANGUAGES = ("en", "kn")


def as_files(night, folder):
    """The stand-in's night, written as `book.text` and `book.record` leave the real one, and opened."""
    texts, sounds = folder / "texts", folder / "sounds"
    texts.mkdir()
    for code, part in night.items():
        write_lines(texts / f"{NIGHT}.{code}.tsv", {int(number): text for number, text in part["lines"].items()})
        times = {"language": code, "part": PART, "seconds": part["seconds"], "starts": part["starts"]}
        write_json(times_file(code, PART, texts), times)
        (sounds / code).mkdir(parents=True)
        (sounds / code / f"part-{PART}.m4a").write_bytes(b"a sound")
    pictures_in(texts, PART, night["en"]["first"], night["en"]["last"])
    return Night(folder=texts, sounds=sounds, part=PART)


@pytest.fixture
async def both(tmp_path):
    """The real server and the stand-in, on the same night."""
    stand_in = StandInServer(tmp_path)
    async with running(tmp_path, as_files(a_night(), tmp_path)) as real:
        yield real, stand_in
    await asyncio.to_thread(stand_in.stop)


async def told(http, address):
    async with http.get(address) as answer:
        return answer.status, answer.headers.get("Content-Type"), answer.headers.get("Cache-Control"), await answer.read()


@pytest.mark.parametrize("code", LANGUAGES)
async def test_the_stand_in_says_of_the_night_what_the_real_server_says(both, code):
    nights = []
    for server in both:
        async with both[0].http.get(f"{server.address}/night/{code}.json") as answer:
            nights.append(await answer.json())
    real, stand_in = nights
    assert set(real) == set(stand_in) and set(real["pictures"]) == set(stand_in["pictures"])
    assert real == stand_in and real["pictures"]["by_ear"] and real["pictures"]["plates"]


async def test_the_stand_in_hands_out_the_pictures_as_the_real_server_does(both):
    real, stand_in = both
    addresses = {*a_night()["en"]["pictures"]["by_ear"].values(), "/picture/made-up/05.webp", "/picture/none/01.webp"}
    assert len(addresses) == len(COLOURS) + 2
    for address in addresses:
        status, kind, kept, body = await told(real.http, stand_in.address + address)
        if status == 200:
            assert (status, kind, kept, body) == await told(real.http, real.address + address) and kind == "image/webp"
        else:
            assert status == (await told(real.http, real.address + address))[0] == 404


def seconds_of(made_night):
    """{name of a night: {language: (its starts, its length)}} of both."""
    stand_in = a_night()
    return {
        "made_night": {code: (list(made_night.starts(code).values()), made_night.seconds(code)) for code in LANGUAGES},
        "a_night": {code: (list(stand_in[code]["starts"].values()), stand_in[code]["seconds"]) for code in LANGUAGES},
    }


@pytest.mark.parametrize("night", ["made_night", "a_night"])
def test_no_moment_of_the_kannada_sound_is_right_by_the_english_seconds(made_night, night):
    """Whoever takes the one for the other is a whole line wrong, or more, from the second line on. Both begin with their first line, as in the book."""
    (english, whole), (kannada, longer) = (seconds_of(made_night)[night][code] for code in LANGUAGES)
    assert english[0] == kannada[0] == 0 and len(english) == len(kannada)
    assert all(own >= after for own, after in zip(kannada[1:], english[2:], strict=False)), "the English is at least one line further"
    assert not set(kannada[1:]) & set(english) and longer > whole
    assert all(one < two for one, two in pairwise([*kannada, longer]))


async def test_the_stand_ins_sound_is_as_long_as_the_lines_of_its_language(both):
    real, stand_in = both
    english, kannada = [len((await told(real.http, f"{stand_in.address}/sound/{code}.m4a"))[3]) for code in LANGUAGES]
    assert kannada > english


@pytest.mark.parametrize("lines", [1, 8, 30])
def test_the_made_up_table_holds_what_a_page_can_get_wrong(lines):
    night = a_night(lines=lines)
    by_ear, plates = (night["en"]["pictures"][way] for way in ("by_ear", "plates"))
    assert night["kn"]["pictures"] == night["en"]["pictures"] and by_ear[str(FIRST)] and all(int(line) < FIRST + lines for line in by_ear)
    if lines >= 8:
        assert len(by_ear) >= 4 and len(set(by_ear.values())) == len(by_ear) - 1, "one comes back"
        assert len(plates) == len(by_ear) - 1 and set(plates.items()) < set(by_ear.items())
