"""One word for all the files under `page/`: it stands in each page the server hands out, and every connection is told it first, so that a page made by
other files can load itself anew."""

import re

import pytest

from server.made import word_of, written_into
from tests.server_web import running

pytestmark = pytest.mark.asyncio


def test_the_word_changes_with_any_file_of_the_page_and_with_nothing_else(tmp_path):
    (tmp_path / "js").mkdir()
    (tmp_path / "a.html").write_text("<html>a</html>")
    (tmp_path / "js" / "b.js").write_text("let b")
    first = word_of(tmp_path)
    assert re.fullmatch(r"[0-9a-f]{16}", first) and word_of(tmp_path) == first
    (tmp_path / "js" / "b.js").write_text("let c")
    second = word_of(tmp_path)
    (tmp_path / "js" / "b.js").rename(tmp_path / "js" / "d.js")
    assert len({first, second, word_of(tmp_path)}) == 3, "a file's words and a file's name both count"


def test_it_is_written_into_the_first_tag_of_a_page_and_nowhere_else():
    assert written_into('<!doctype html>\n<html lang="en">\n<p>html</p>', "abc") == '<!doctype html>\n<html lang="en" data-made="abc">\n<p>html</p>'
    assert written_into("<!doctype html><title>no such tag</title>", "abc") == "<!doctype html><title>no such tag</title>"


OFFERED = 'data-languages="en,kn" data-clubs="en,kn" data-talks="en,kn" data-evenings="en,kn"'  # `tests/test_server_offered.py`


@pytest.mark.parametrize(("path", "file"), [("/", "alone.html"), ("/club", "club.html"), ("/c/{link}", "together.html")])
async def test_every_page_the_server_hands_out_holds_the_word_of_its_start(tmp_path, made_night, path, file):
    async with running(tmp_path, made_night) as server:
        word = word_of(tmp_path / "page")
        (tmp_path / "page" / file).write_text('<!doctype html>\n<html lang="en">\n<title>a page with its first tag</title>', encoding="utf-8")
        async with server.http.get(server.address + path.format(link=server.link)) as answer:
            body = await answer.text()
        assert answer.status == 200 and answer.headers["Cache-Control"] == "no-cache" and answer.content_type == "text/html"
        assert body == f'<!doctype html>\n<html lang="en" data-made="{word}" {OFFERED}>\n<title>a page with its first tag</title>'


async def test_every_connection_is_told_the_word_before_anything_else(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        word = word_of(tmp_path / "page")
        for page in (await server.browser(), await server.browser()):
            await page.hello()
            assert page.made == word, "also the second line of the same server"
        (tmp_path / "page" / "app.js").write_text("let b", encoding="utf-8")
        later = await server.browser()
        await later.hello()
        assert later.made == word, "it is the word of the start: files that change under a running server are not what its pages were made of"
