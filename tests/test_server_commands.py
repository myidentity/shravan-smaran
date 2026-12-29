"""The two commands, `python -m server.club` and `python -m server`, the second as a program of its own."""

import asyncio
import os
import re
import signal
import socket
import sys
import time
from contextlib import asynccontextmanager
from datetime import datetime

import pytest
from aiohttp import ClientSession

from server.__main__ import main as start
from server.app import LIVE
from server.club import main as make_club
from server.hour import INDIA
from server.store import Store
from tests.made_night import night_in
from tests.made_written import MadeWritten
from tests.server_commands_env import ENV, KEY, SECRET
from tests.server_web import Running

SIX = datetime(2027, 3, 14, 18, 0, tzinfo=INDIA).timestamp()


def club(tmp_path, night, *more, inviter="Sunanda", name="The well readers"):
    argv = ["--inviter", inviter, "--club", name, "--db", str(tmp_path / "club.db"), *more]
    return make_club(argv, night=night, clock=lambda: SIX)


def test_a_club_is_made_and_its_two_addresses_are_all_that_is_printed(tmp_path, made_night, capsys):
    assert club(tmp_path, made_night, "--hour", "20:30", "--address", "https://a.test/") == 0
    printed = capsys.readouterr()
    plain, own = printed.out.splitlines()
    link, key = re.fullmatch(r"https://a\.test/c/([\w-]{43})#([\w-]{43})", own).groups()
    assert plain == f"https://a.test/c/{link}"
    store = Store(tmp_path / "club.db")
    made = store.club_of(link)
    inviter = store.inviter_of(made.id, key)
    assert (made.name, inviter.name, inviter.line) == ("The well readers", "Sunanda", made_night.first)
    assert datetime.fromtimestamp(made.hour, INDIA).strftime("%d %H:%M") == "14 20:30"


def test_without_an_hour_there_is_none(tmp_path, made_night, capsys):
    assert club(tmp_path, made_night) == 0
    link = capsys.readouterr().out.splitlines()[0].removeprefix("http://127.0.0.1:8810/c/")
    assert Store(tmp_path / "club.db").club_of(link).hour is None


@pytest.mark.parametrize(
    "wrong",
    [
        {"more": ("--hour", "17:00")},
        {"more": ("--hour", "18:30")},
        {"more": ("--address", "a.test")},
        {"inviter": " "},
        {"name": "\u200d"},
    ],
)
def test_a_club_that_cannot_be_is_refused_in_one_sentence(tmp_path, made_night, capsys, wrong):
    assert club(tmp_path, made_night, *wrong.pop("more", ()), **wrong) == 1
    printed = capsys.readouterr()
    assert printed.out == "" and len(printed.err.splitlines()) == 1
    assert not (tmp_path / "club.db").exists()


def free_port():
    with socket.socket() as somewhere:
        somewhere.bind(("127.0.0.1", 0))
        return somewhere.getsockname()[1]


@asynccontextmanager
async def program(tmp_path, night, port, env=ENV, more=("--limit", "1")):
    """The server as a program; its log goes to a file. It is always killed at the end."""
    argv = [str(night.folder.parent), "--port", str(port), "--db", str(tmp_path / "club.db"), *more]
    clean = {name: value for name, value in os.environ.items() if name not in ENV}
    with open(tmp_path / "log", "ab") as log:
        process = await asyncio.create_subprocess_exec(
            sys.executable, "-m", "tests.server_process", *argv, env={**clean, **env}, stdout=log, stderr=log
        )
    try:
        yield process
    finally:
        if process.returncode is None:
            process.kill()
        await process.wait()


async def answers(port):
    async with asyncio.timeout(20):
        while True:
            try:
                _, writer = await asyncio.open_connection("127.0.0.1", port)
                return writer.close()
            except OSError:
                await asyncio.sleep(0.05)


async def test_killed_in_mid_reading_then_stopped_with_open_pages_and_no_private_thing_in_the_log(tmp_path, made_night):
    store, port = Store(tmp_path / "club.db"), free_port()
    link, key = store.make_club("Sunanda", "The well readers", None, made_night.first, time.time())
    server = Running(f"http://127.0.0.1:{port}", link, key, None, tmp_path / "club.db")
    async with program(tmp_path, made_night, port) as process:
        await answers(port)
        await server.http.get(f"{server.address}/c/{link}")
        inviter, one = await server.inviter(), await server.guest("kn", name="Ravindra")
        club_pass = await one.press("pass", room="club")
        await one.press("start")
        await one.until_place("reading")
        await one.send(t="at", line=9)
        own_pass = await one.press("pass", room="own")
        await one.press("ask")
        await one.press("go_on")
        await one.socket.send_str('{"t": "at", "line": "Ravindra"}')
        await one.press("pause", line="Ravindra")
        await one.press("go_on")
        process.send_signal(signal.SIGKILL)
        await process.wait()
    async with program(tmp_path, made_night, port) as process:
        await answers(port)
        back = await server.browser(like=one, word=one.word)
        await back.hello(fresh=False)
        assert (back.state["you"]["place"], back.state["you"]["line"]) == ("reading", 9)
        asked = time.monotonic()
        process.send_signal(signal.SIGTERM)
        assert await asyncio.wait_for(process.wait(), 5) == 0
        assert time.monotonic() - asked < 3
    await server.http.close()
    log = (tmp_path / "log").read_text()
    assert f"person {one.id}: reading" in log and "send_worker" in log
    tokens = [club_pass["token"], own_pass["token"]]
    private = [link, key, inviter.secret, one.secret, *tokens, SECRET, "Ravindra", "Sunanda", "The well"]
    assert [word for word in private if word in log] == []
    assert "Traceback" not in log


async def test_who_reads_alone_is_where_she_was_after_a_kill_and_the_log_holds_nothing_of_hers(tmp_path, made_night):
    port, options = free_port(), ("--limit", "1", "--behind-a-proxy", "--people-a-minute", "1")
    server = Running(f"http://127.0.0.1:{port}", None, None, None, tmp_path / "club.db")
    here, there = ({"X-Forwarded-For": address} for address in ("198.51.100.7", "203.0.113.5"))
    async with program(tmp_path, made_night, port, more=options) as process:
        await answers(port)
        one = await server.reader("eye", "kn", headers=here)
        await one.view(4, 7)
        assert (await one.ask_in_writing(1, "Ravindra?"))["kind"] == "answer"
        await one.press("ask")
        own_pass = await one.press("pass", room="own")
        late = await server.alone(headers=here)
        await late.hello()
        assert (await late.press("begin", code="en", way="ear"))["why"] == "people"
        await server.reader("ear", headers=there)
        process.send_signal(signal.SIGKILL)
        await process.wait()
    async with program(tmp_path, made_night, port, more=options):
        await answers(port)
        back = await server.alone(like=one, headers=there)
        await back.hello()
        assert back.you == {"language": "kn", "way": "eye", "place": "door", "book": "shyamchi_aai", "line": 4, "furthest": 7, "finished": False, "ask": None}
        await back.press("go_on", way="ear")
        await back.press("pause")
        assert (await back.ask_in_writing(1, "Ravindra?"))["q"] == 1
        assert server.stored("SELECT count(*) FROM asks WHERE typed = 1") == [(1,)]
    await server.http.close()
    log = (tmp_path / "log").read_text()
    assert f"person {one.number}: asking" in log and "Traceback" not in log
    private = [one.secret, own_pass["token"], SECRET, KEY, "Ravindra", "198.51", "203.0", "mat"]
    assert [word for word in private if word in log] == []


@pytest.mark.parametrize("option", [(), ("--help-site", "https://help.example/reader/")])
async def test_only_whoever_starts_it_with_the_address_of_a_help_has_pages_that_lead_to_one(tmp_path, made_night, option):
    port = free_port()
    async with program(tmp_path, made_night, port, more=("--limit", "1", *option)), ClientSession() as http:
        await answers(port)
        for path in ("/", "/club", "/c/nobody-has-this-one"):
            async with http.get(f"http://127.0.0.1:{port}{path}") as page:
                assert re.findall(r'data-help="([^"]*)"', await page.text()) == list(option[1:])


@pytest.mark.parametrize("missing", ["LIVEKIT_URL", "LIVEKIT_API_SECRET", "AGENT_NAME", "SARVAM_API_KEY"])
async def test_without_its_settings_it_does_not_start(tmp_path, made_night, missing):
    env = {name: value for name, value in ENV.items() if name != missing}
    async with program(tmp_path, made_night, free_port(), env) as process:
        assert await asyncio.wait_for(process.wait(), 20) == 1
    log = (tmp_path / "log").read_text()
    said = [line for line in log.splitlines() if not line.startswith("DEBUG:")]
    assert len(said) == 1 and missing in said[0]


@pytest.mark.parametrize("limit", [(), ("--limit", "0"), ("--limit", "much"), ("--limit", "nan")])
def test_without_a_limit_for_what_it_may_spend_it_does_not_start(tmp_path, made_night, capsys, limit):
    never = pytest.fail  # what answers in writing is not even made
    assert start(["--db", str(tmp_path / "club.db"), *limit], env=ENV, night=made_night, written_answers=never) == 1
    said = capsys.readouterr().err.splitlines()
    assert len(said) == 1 and "--limit" in said[0] and not (tmp_path / "club.db").exists()


@pytest.mark.parametrize(("option", "wrong"), [("--put-across", "kn"), ("--only-typed-in", "hi:koti")])
def test_with_a_direction_or_a_book_that_there_is_not_it_does_not_start(tmp_path, made_night, capsys, option, wrong):
    argv = ["--db", str(tmp_path / "club.db"), "--limit", "1", option, wrong]
    assert start(argv, env=ENV, night=made_night, written_answers=pytest.fail) == 1
    said = capsys.readouterr().err.splitlines()
    assert len(said) == 1 and option in said[0] and not (tmp_path / "club.db").exists()


def test_whoever_starts_it_can_hand_it_a_clock_and_every_part_goes_by_that_one(tmp_path, made_night, monkeypatch):
    clocks = []

    async def made(app):
        app = await app
        clocks.append(app[LIVE].clock)
        clocks.append(app[LIVE].cards.clock)

    def written_answers(env, *, clock, **about):
        clocks.append(clock)
        return MadeWritten()

    def a_day_ahead():
        return time.time() + 24 * 60 * 60

    monkeypatch.setattr("server.__main__.web.run_app", lambda app, **about: asyncio.run(made(app)))
    argv = ["--db", str(tmp_path / "club.db"), "--limit", "1"]
    assert start(argv, env=ENV, night=made_night, written_answers=written_answers, clock=a_day_ahead) == 0
    assert clocks == [a_day_ahead] * 3


@pytest.mark.parametrize("gone", [False, True])
def test_it_says_which_nights_are_here_and_which_file_one_lacks_that_is_not(tmp_path, capsys, monkeypatch, gone):
    """Nobody else would ever say so: to every reader a night of which one file is missing is as if there were none."""
    night = night_in(tmp_path / "book")
    if gone:
        (tmp_path / "book" / "night-02" / "kn" / "card-12-back.m4a").unlink()
    monkeypatch.setattr("server.__main__.web.run_app", lambda app, **about: app.close())
    assert start(["--db", str(tmp_path / "club.db"), "--limit", "1"], env=ENV, night=night, written_answers=lambda env, **about: MadeWritten()) == 0
    said = capsys.readouterr().err
    assert ("Night 2 is not here: 1 of its files is missing" in said and "kn/card-12-back.m4a" in said) == gone
    assert ("The nights that are here: 1 and 2." in said) != gone and ("The nights that are here: 1." in said) == gone


async def test_a_port_that_is_taken_is_said_in_one_sentence(tmp_path, made_night):
    with socket.socket() as taken:
        taken.bind(("127.0.0.1", 0))
        taken.listen()
        port = taken.getsockname()[1]
        async with program(tmp_path, made_night, port) as process:
            assert await asyncio.wait_for(process.wait(), 20) == 1
    log = (tmp_path / "log").read_text()
    assert str(port) in log and "Traceback" not in log
