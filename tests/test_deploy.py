"""What `deploy/` and the README say of a machine is true of the programs, and tells nobody where the app runs or with which keys."""

import re
import shlex
from pathlib import Path

import pytest

from book.record import main as record
from run import main as run
from server.__main__ import main as server
from server.club import main as club
from worker.__main__ import main as worker

ROOT = Path(__file__).parent.parent
DEPLOY = ROOT / "deploy"
FILES = ("README.md", "server.service.example", "worker.service.example", "Caddyfile.example", "env.example")
OPTION = re.compile(r"(?<![\w-])--[a-z][\w-]*")
PROGRAMS = {
    "-m server.club": (club, []), "-m book.record": (record, []), "-m server": (server, []), "-m worker": (worker, []),
    "run.py start": (run, ["start"]), "run.py stop": (run, ["stop"]),
}  # fmt: skip
SECRETS = {
    "an address made of numbers": r"(?<!\d)(?<!\d\.)(?!127\.0\.0\.1(?!\d))\d{1,3}(?:[.-]\d{1,3}){3}(?!\d)",
    "a name made of an address": r"sslip|nip\.io",
    "a key": r"\bsk_\w+|\bAPI[A-Za-z0-9]{8,}|(?=[A-Za-z0-9_+/-]*[A-Z])(?=[A-Za-z0-9_+/-]*\d)(?=[A-Za-z0-9_+/-]*[a-z])[A-Za-z0-9_+/-]{24,}",
    "somebody's own place at LiveKit": r"[\w-]+\.livekit\.cloud",
}


def options_of(name, capsys):
    """What the program's own parser says that it takes."""
    main, first = PROGRAMS[name]
    with pytest.raises(SystemExit):
        main([*first, "--help"])
    return set(OPTION.findall(capsys.readouterr().out))


def text_of(name):
    return (DEPLOY / name).read_text(encoding="utf-8")


def on_a_machine():
    """The part of the top README that points to `deploy/`."""
    [part] = re.findall(r"^### On a machine\n(.*?)(?=^##)", (ROOT / "README.md").read_text(encoding="utf-8"), re.M | re.S)
    return part


def everything():
    return {name: text_of(name) for name in FILES} | {"On a machine": on_a_machine()}


def told(text):
    """[(program, or None where it is named alone, option)] of all that a text names."""
    for line in text.replace("\\\n", " ").splitlines():
        program = next((name for name in PROGRAMS if re.search(rf"{re.escape(name)}(?![\w.])", line)), None)
        found = OPTION.findall(line) if program else re.findall(rf"`({OPTION.pattern})", line)
        yield from ((program, option) for option in found)


def secrets_in(text):
    return {what for what, pattern in SECRETS.items() if re.search(pattern, text)}


def command_of(unit):
    [line] = re.findall(r"^ExecStart=(.*)$", unit.replace("\\\n", " "), re.M)
    return shlex.split(line)


def value(command, option):
    return command[command.index(option) + 1]


def test_every_option_that_is_named_is_one_the_program_takes(capsys):
    takes = {name: options_of(name, capsys) for name in PROGRAMS}
    either = takes["-m server"] | takes["-m worker"]
    named = [(place, *one) for place, text in everything().items() for one in told(text)]
    assert len(named) > 30
    assert [one for one in named if one[2] not in (takes[one[1]] if one[1] else either)] == []


def test_every_option_the_two_programs_take_is_explained(capsys):
    takes = options_of("-m server", capsys) | options_of("-m worker", capsys)
    assert len(takes) > 20
    assert takes - set(re.findall(rf"`({OPTION.pattern})", text_of("README.md"))) == {"--help"}


@pytest.mark.parametrize("place", [*FILES, "On a machine"])
def test_nothing_says_where_the_app_runs_or_with_which_keys(place):
    assert secrets_in(everything()[place]) == set()


@pytest.mark.parametrize(
    ("planted", "what"),
    [
        ("reverse_proxy 10.1.2.3:8810", "an address made of numbers"),
        ("app.10-1-2-3.example.org", "an address made of numbers"),
        ("app.sslip.io {", "a name made of an address"),
        ("SARVAM_API_KEY=sk_abc_123", "a key"),
        ("LIVEKIT_API_KEY=APIabcdefgh12", "a key"),
        ("LIVEKIT_API_SECRET=aB3dE5gH7jK9mN1pQ3sT5vW7yZ", "a key"),
        ("LIVEKIT_URL=wss://mine-abc.livekit.cloud", "somebody's own place at LiveKit"),
    ],
)
def test_a_place_or_a_key_that_is_put_there_would_be_found(planted, what):
    assert what in secrets_in(f"{text_of('env.example')}\n{planted}\n")


def test_the_environment_names_what_the_programs_need_and_holds_no_value():
    rows = dict(line.split("=", 1) for line in text_of("env.example").splitlines() if line and not line.startswith("#"))
    needed = re.findall(r"^(\w+)=", (ROOT / ".env.example").read_text(encoding="utf-8"), re.M)
    assert len(needed) == 6 and "KEEPERS_WORD" in needed
    assert rows == dict.fromkeys(needed, "")


def test_the_two_units_belong_together():
    """The same user, keys, store and numbers, and both come back by themselves; only the server is told of the proxy."""
    units = [text_of(f"{name}.service.example") for name in ("server", "worker")]
    for line in ("User=", "EnvironmentFile=", "WorkingDirectory=", "UMask=", "Restart="):
        first, second = (re.findall(rf"^{line}.*$", unit, re.M) for unit in units)
        assert first == second and len(first) == 1, line
    assert "UMask=0077\n" in units[0] and "Restart=always\n" in units[0]
    commands = [command_of(unit) for unit in units]
    assert [command[1:3] for command in commands] == [["-m", "server"], ["-m", "worker"]]
    for option in ("--limit", "--db"):
        assert value(commands[0], option) == value(commands[1], option)
    assert ["--behind-a-proxy" in command for command in commands] == [True, False]


def test_the_proxy_hands_on_to_the_servers_port_and_keeps_no_address_in_a_log():
    """A club's link is its key. Besides a log for the site, which there is not, two parts of Caddy write the address of a request that failed."""
    lines = [line.strip() for line in text_of("Caddyfile.example").splitlines() if line.strip() and not line.strip().startswith("#")]
    silenced = ["{", "log {", "exclude http.log.error http.handlers.reverse_proxy", "}", "}"]
    port = value(command_of(text_of("server.service.example")), "--port")
    assert lines == [*silenced, "example.org {", "encode zstd gzip", f"reverse_proxy 127.0.0.1:{port}", "}"]
