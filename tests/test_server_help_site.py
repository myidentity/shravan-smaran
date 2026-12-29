"""The address of the help, a site of its own: an option carries it into the first tag of every page. Without it no page has a word of it, and is the page that it was before there was any help."""

import shutil

import pytest

from book.sarvam import Plain
from server.app import PAGE
from server.help_site import checked
from server.made import word_of, written_into
from tests.server_web import running
from tests.test_server_made import OFFERED

HELP = "https://help.example/reader/"
PAGES = {"/": "alone.html", "/club": "club.html", "/c/{link}": "together.html", "/c/nobody-has-this-one": "together.html"}


async def _page(folder, night, path, **more):
    """One of the app's own pages as the server hands it out, and the word of the files of that server; its address, another one each time, is taken out."""
    folder.mkdir(exist_ok=True)
    async with running(folder, night, **more) as server:
        word = word_of(folder / "page")
        shutil.copy(PAGE / PAGES[path], folder / "page" / PAGES[path])
        async with server.http.get(server.address + path.format(link=server.link)) as answer:
            return (await answer.text()).replace(server.address, "HERE"), word


@pytest.mark.parametrize("path", PAGES)
@pytest.mark.asyncio
async def test_the_address_stands_in_the_first_tag_and_without_one_the_page_is_letter_for_letter_what_it_was(tmp_path, made_night, path):
    without, word = await _page(tmp_path / "a", made_night, path)
    with_it, _ = await _page(tmp_path / "b", made_night, path, help_site=HELP)
    first = f'<html lang="en" data-made="{word}" {OFFERED}'
    assert f"{first}>" in without and "data-help" not in without
    assert f'{first} data-help="{HELP}">' in with_it
    assert with_it.replace(f' data-help="{HELP}"', "") == without, "nothing else is different"


def test_nothing_that_is_written_in_the_option_gets_out_of_the_tag():
    page = written_into('<html lang="en">', "abc", {}, 'https://a.example/"><script>')
    assert page == '<html lang="en" data-made="abc" data-help="https://a.example/&quot;&gt;&lt;script&gt;">'


@pytest.mark.parametrize("given", [None, "", "   "])
def test_an_empty_option_is_none(given):
    assert checked(given) == ""


def test_the_address_ends_with_a_stroke_for_the_languages_are_folders_in_it():
    assert checked(" https://help.example/reader ") == checked(HELP) == HELP


@pytest.mark.parametrize("wrong", ["help.example", "javascript:alert(1)", "http://", "https://help.example/#start", "https://help.example/?a=1", "https://help.example/a b/", "ftp://help.example/"])
def test_what_is_no_address_is_said_before_the_server_starts(wrong):
    with pytest.raises(Plain, match="--help-site"):
        checked(wrong)
