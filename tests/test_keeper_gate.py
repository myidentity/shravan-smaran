"""Whoever does not have the keeper's word learns from no address that there is a keeper's page: each answers, for every method, what an address answers that does not exist."""

import re

import pytest
from aiohttp import ClientSession
from yarl import URL

from book.sarvam import Plain
from server.__main__ import main as start
from server.keeper import FILES
from server.settings import keepers_word
from tests.keeper_server import THE_WORD, a_keeper, let_in
from tests.server_commands_env import ENV
from tests.server_web import running
from tests.test_server_commands import answers, free_port, program

METHODS = ("GET", "HEAD", "POST", "PUT", "DELETE")
SCAN = "50d8abf351c0"
OF_THE_PAGE = ["/keeper", "/keeper/", "/keeper/rights", "/keeper/file", "/keeper/file?row=x", f"/keeper/scan/{SCAN}", f"/keeper/scan/{SCAN}/read", f"/keeper/scan/{SCAN}/job",
               f"/keeper/scan/{SCAN}/page/1.webp", *(f"/keeper/files/{file.relative_to(FILES)}" for file in sorted(FILES.rglob("*")) if file.is_file())]  # fmt: skip
WRONG = [f"/keeper/{THE_WORD[:-1]}", f"/keeper/{THE_WORD}x", f"/keeper/{THE_WORD}/", f"/keeper/{THE_WORD.upper()}", "/keeper/%E0%B2%95%E0%B3%80", "/keeper/%FF", "/keeper/%2e%2e"]
NOT_THERE = "/no-such-address"


async def asked(server, method, address, **more):
    """Everything that comes back, but for the second at which it came."""
    async with server.http.request(method, URL(server.address + address, encoded=True), allow_redirects=False, **more) as answer:
        return answer.status, answer.reason, {name: value for name, value in answer.headers.items() if name != "Date"}, await answer.read()


@pytest.fixture(params=["a wrong word or none", "no word in the environment"])
async def shut(request, tmp_path, made_night):
    keeper = a_keeper(tmp_path) if request.param == "a wrong word or none" else None
    async with running(tmp_path, made_night, keeper=keeper) as server:
        yield server


def test_the_addresses_that_are_asked_for_are_all_there_are():
    assert len([one for one in OF_THE_PAGE if "/files/" in one]) >= 3 and "/keeper/files/keeper.html" in OF_THE_PAGE


@pytest.mark.parametrize("method", METHODS)
async def test_without_the_cookie_every_address_answers_as_if_it_were_not_there(shut, method):
    body = {"data": b'{"name": "a book"}'} if method in ("POST", "PUT") else {}
    nothing = await asked(shut, method, NOT_THERE, **body)
    assert nothing[0] == 404
    for address in (*OF_THE_PAGE, *WRONG):
        assert await asked(shut, method, address, **body) == nothing, f"{method} {address}"


@pytest.mark.parametrize("cookie", ["keeper=", "keeper=a-wrong-one", "keeper=\u00e9", 'keeper="; keeper', f"keeper={THE_WORD}", ";;;=;"])
async def test_a_cookie_that_was_never_given_opens_nothing(shut, cookie):
    more = {"headers": {"Cookie": cookie}}
    for method in METHODS:
        nothing = await asked(shut, method, NOT_THERE, **more)
        for address in ("/keeper", f"/keeper/scan/{SCAN}", "/keeper/files/keeper.html"):
            assert await asked(shut, method, address, **more) == nothing, f"{method} {address}"


async def test_without_a_word_in_the_environment_the_right_one_opens_nothing_either(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        assert await asked(server, "GET", f"/keeper/{THE_WORD}") == await asked(server, "GET", NOT_THERE)


async def test_the_word_opens_it_once_and_leads_on_to_an_address_without_it(tmp_path, made_night):
    async with running(tmp_path, made_night, keeper=a_keeper(tmp_path)) as server:
        status, _, headers, body = await asked(server, "GET", f"/keeper/{THE_WORD}")
        assert (status, headers["Location"]) == (303, "/keeper") and THE_WORD.encode() not in body
        cookie = headers["Set-Cookie"]
        assert re.match(r"keeper=[\w-]{43};", cookie) and THE_WORD not in cookie
        assert {"HttpOnly", "SameSite=Lax", "Path=/keeper"} <= {one.strip() for one in cookie.split(";")} and "Secure" not in cookie
        there = await asked(server, "GET", "/keeper", headers={"Cookie": cookie.split(";")[0]})
        assert there[0] == 200 and b"<title>" in there[3] and THE_WORD.encode() not in there[3]


async def test_only_a_link_that_is_pressed_opens_it(tmp_path, made_night):
    async with running(tmp_path, made_night, keeper=a_keeper(tmp_path)) as server:
        for method in METHODS[1:]:
            assert await asked(server, method, f"/keeper/{THE_WORD}") == await asked(server, method, NOT_THERE), method


async def test_behind_the_proxy_the_cookie_goes_over_https_alone(tmp_path, made_night):
    async with running(tmp_path, made_night, keeper=a_keeper(tmp_path, behind_a_proxy=True)) as server:
        assert "Secure" in (await asked(server, "GET", f"/keeper/{THE_WORD}"))[2]["Set-Cookie"]


async def test_after_a_restart_the_word_is_asked_for_anew(tmp_path, made_night):
    async with running(tmp_path, made_night, keeper=a_keeper(tmp_path)) as server:
        with_it = await let_in(server)
        assert (await asked(server, "GET", "/keeper", headers=with_it))[0] == 200
        club = server.link, server.key
    async with running(tmp_path, made_night, keeper=a_keeper(tmp_path), club=club) as again:
        assert (await asked(again, "GET", "/keeper", headers=with_it))[0] == 404


async def test_for_the_keeper_too_nothing_else_is_there(tmp_path, made_night):
    async with running(tmp_path, made_night, keeper=a_keeper(tmp_path)) as server:
        with_it = {"headers": await let_in(server)}
        nothing = await asked(server, "GET", NOT_THERE)
        for address in ("/keeper/none", "/keeper/files/none.js", "/keeper/files/../server/app.py", "/keeper/files/%2e%2e/README.md", "/keeper/files/", f"/keeper/scan/{SCAN}", "/keeper/scan/../../x"):
            assert await asked(server, "GET", address, **with_it) == nothing, address


def test_a_word_of_twenty_letters_is_enough_and_one_of_nineteen_is_refused():
    assert keepers_word({"KEEPERS_WORD": " " + "a" * 20 + "\n"}) == "a" * 20
    with pytest.raises(Plain, match="at least 20"):
        keepers_word({"KEEPERS_WORD": "a" * 19})


@pytest.mark.parametrize("env", [{}, {"KEEPERS_WORD": ""}, {"KEEPERS_WORD": "  "}])
def test_without_a_word_there_is_none(env):
    assert keepers_word(env) is None


@pytest.mark.parametrize("word", ["a word with a space in it", "a/word/with/strokes/in/it", "ಒಂದು-ಕನ್ನಡ-ಪದ-ಇಲ್ಲಿದೆ-ನೋಡಿ", "what-is-this-word?-it-asks"])
def test_a_word_that_would_not_stand_in_an_address_is_refused_and_not_said(word):
    with pytest.raises(Plain) as refusal:
        keepers_word({"KEEPERS_WORD": word})
    assert word not in str(refusal.value)


# The program


async def test_the_program_opens_the_page_with_the_word_of_its_environment_and_says_it_nowhere(tmp_path, made_night):
    for env, opens in ((ENV | {"KEEPERS_WORD": THE_WORD}, True), (ENV, False)):
        port, folder = free_port(), tmp_path / str(opens)
        folder.mkdir()
        async with program(folder, made_night, port, env=env), ClientSession() as http:
            await answers(port)
            async with http.get(f"http://127.0.0.1:{port}/keeper/{THE_WORD}", allow_redirects=False) as answer:
                assert answer.status == (303 if opens else 404)
        log = (folder / "log").read_text()
        assert ("The keeper's page is here" in log) == opens and ("There is no keeper's page" in log) != opens and THE_WORD not in log


def test_with_a_word_that_is_too_short_the_program_does_not_start(tmp_path, made_night, capsys):
    assert start(["--limit", "1", "--db", str(tmp_path / "club.db")], env=ENV | {"KEEPERS_WORD": "a-short-word"}, night=made_night) == 1
    said = capsys.readouterr().err
    assert "KEEPERS_WORD must have at least 20 letters" in said and "a-short-word" not in said and not (tmp_path / "club.db").exists()
