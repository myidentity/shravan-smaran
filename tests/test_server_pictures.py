"""The pictures of the book as a browser gets them: which one at which line, and each at an address of its own."""

import os
import shutil

import pytest
from yarl import URL

from book.pictures import pictures_file
from book.reading import Night
from server.__main__ import main as start
from tests.made_night import PART
from tests.made_pictures import COLOURS, IN
from tests.server_commands_env import ENV
from tests.server_web import running

FIRST_PICTURE = f"/picture/{IN}/01.webp"


@pytest.fixture
async def server(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        yield server


def a_copy(made_night, folder):
    """The made-up night with texts and pictures of its own, for a test that changes them."""
    shutil.copytree(made_night.folder, folder)
    return Night(folder=folder, sounds=made_night.sounds, part=PART)


async def fetched(server, path, **headers):
    async with server.http.get(URL(server.address + path, encoded=True), headers=headers) as answer:
        return answer, await answer.read()


async def night_in(server, language):
    async with server.http.get(f"{server.address}/night/{language}.json") as answer:
        return await answer.json()


async def test_the_night_says_at_which_line_each_picture_comes(server):
    pictures = (await night_in(server, "en"))["pictures"]
    at = {name: f"/picture/{IN}/{name}.webp" for name in COLOURS}
    assert pictures["by_ear"] == {"4": at["01"], "6": at["02"], "8": at["03"], "9": at["02"], "11": at["04"]}
    assert pictures["plates"] == {"4": at["01"], "6": at["02"], "8": at["03"], "11": at["04"]}


async def test_the_table_is_the_same_in_every_language(server):
    assert (await night_in(server, "kn"))["pictures"] == (await night_in(server, "en"))["pictures"]


async def test_every_address_of_the_table_gives_its_picture(server, made_night):
    pictures = (await night_in(server, "en"))["pictures"]
    for address in {*pictures["by_ear"].values(), *pictures["plates"].values()}:
        answer, body = await fetched(server, address)
        assert (answer.status, answer.headers["Content-Type"]) == (200, "image/webp"), address
        assert body == (made_night.folder / "pictures" / IN / address.rpartition("/")[2]).read_bytes()


async def test_a_part_without_a_table_has_no_pictures_and_is_read_all_the_same(tmp_path, made_night):
    bare = a_copy(made_night, tmp_path / "texts")
    pictures_file(PART, bare.folder).unlink()
    async with running(tmp_path, bare) as server:
        night = await night_in(server, "en")
    assert night["pictures"] == {"by_ear": {}, "plates": {}} and night["lines"]["4"]


async def test_a_picture_that_was_mended_reaches_whoever_was_here_yesterday(tmp_path, made_night):
    """The browser keeps it, and asks each time: "not changed" is a short answer, a new file is sent whole."""
    night = a_copy(made_night, tmp_path / "texts")
    file, other = (night.folder / "pictures" / IN / f"{name}.webp" for name in ("01", "02"))
    async with running(tmp_path, night) as server:
        answer, first = await fetched(server, FIRST_PICTURE)
        mark = {"If-None-Match": answer.headers["ETag"]}
        assert (answer.headers["Cache-Control"], first) == ("no-cache", file.read_bytes())
        answer, nothing = await fetched(server, FIRST_PICTURE, **mark)
        assert (answer.status, nothing, answer.headers["Cache-Control"]) == (304, b"", "no-cache")
        file.write_bytes(other.read_bytes())
        os.utime(file, (0, file.stat().st_mtime + 5))
        answer, second = await fetched(server, FIRST_PICTURE, **mark)
        assert (answer.status, second) == (200, other.read_bytes()) and second != first


@pytest.mark.parametrize(
    "path",
    [
        f"/picture/{IN}/05.webp", "/picture/none/01.webp", "/picture/01.webp", f"/picture/{IN}/", f"/picture/{IN}", "/picture/",
        f"/picture/{IN}/1.webp", f"/picture/{IN}/001.webp", f"/picture/{IN}/cover.webp", f"/picture/{IN}/01.png", f"/picture/{IN}/01.webp%0A",
        f"/picture/{IN}/01", f"/picture/{IN}/%E0%B3%A6%E0%B3%A7.webp", f"/picture/{IN.upper()}/01.webp", f"/picture/{IN}/01%0A.webp",
        f"/picture/../pictures/{IN}/01.webp", f"/picture/%2E%2E%2F{IN}/01.webp", f"/picture/..%2Fpictures%2F{IN}/01.webp",
        f"/picture/{IN}/..%2F{IN}%2F01.webp", f"/picture/{IN}%2F01.webp", "/picture/%FF/01.webp",
    ],
)  # fmt: skip
async def test_whatever_is_no_picture_is_not_found(server, path):
    answer, _ = await fetched(server, path)
    assert answer.status == 404 and answer.headers["Referrer-Policy"] == "no-referrer"


def test_with_a_table_that_is_wrong_the_server_does_not_start(tmp_path, made_night, capsys):
    """Said in one sentence before anybody reads, and not found out by the first reader."""
    night = a_copy(made_night, tmp_path / "texts")
    file = pictures_file(PART, night.folder)
    file.write_text(file.read_text(encoding="utf-8").replace("11", "99"), encoding="utf-8")
    argv = ["--db", str(tmp_path / "club.db"), "--limit", "1"]
    assert start(argv, env=ENV, night=night, written_answers=pytest.fail) == 1
    said = capsys.readouterr().err.splitlines()
    assert len(said) == 1 and "99 is no line of the part" in said[0] and not (tmp_path / "club.db").exists()
