"""The shelf of clubs: which stand there, what is told of one, and "Come along". `MESSAGES.md`, "The shelf of clubs". Through the whole server."""

import json

import pytest

from server.club import main as make_club
from server.moves import MOST_PEOPLE
from server.names import clean_about, clean_name
from server.ours import OURS
from server.store import Store
from server.ways import way_of
from tests.made_hindi import opened, with_hindi
from tests.made_night import FIRST, LAST, night_in
from tests.server_club_shelf import ABOUT, Shelf, running

A_ROW = {"id", "name", "kind", "languages", "night", "about", "ours", "empty"}


@pytest.fixture
async def shelf(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        yield Shelf(server)


# Which stand there


async def test_only_a_club_that_was_started_open_stands_there(shelf):
    shelf.opens("Late readers")
    shelf.invites("Four from school")
    assert await shelf.names() == ["Late readers"], "nor does the one that the command has made with an inviter"


@pytest.mark.parametrize("door, stands", [("open", True), ("ours", True), ("off", False), ("shut", False), ("invited", False)])
async def test_a_club_stands_there_by_its_door_alone(shelf, door, stands):
    club = shelf.opens("Late readers")
    shelf.store.write("UPDATE clubs SET door = ? WHERE id = ?", door, club.id)
    assert await shelf.names() == (["Late readers"] if stands else [])


async def test_a_full_club_does_not_stand_there_and_does_again_when_a_place_is_free(shelf):
    club = shelf.opens("Late readers")
    people = [shelf.joins(club, f"Friend {k}")[0] for k in range(11)]
    assert MOST_PEOPLE == 12 and await shelf.names() == []
    shelf.store.write("DELETE FROM browsers WHERE person = ?", people[0])
    shelf.store.write("DELETE FROM seen WHERE person = ?", people[0])
    shelf.store.write("DELETE FROM people WHERE id = ?", people[0])
    assert await shelf.names() == ["Late readers"]


async def test_a_club_that_everybody_has_left_does_not_stand_there(shelf):
    club = shelf.opens("Late readers")
    page = await shelf.at_the_door(club, shelf.secret)
    assert (await page.press("leave_club"))["t"] == "ok"
    assert await shelf.names() == [] and shelf.store.club(club.id).empty_at is not None


async def test_when_who_started_it_leaves_it_goes_off_the_shelf_and_whoever_starts_things_there_now_cannot_put_it_back(shelf):
    club = shelf.opens("Late readers")
    _, secret = shelf.joins(club, "Zubeida")
    page = await shelf.at_the_door(club, shelf.secret)
    await page.press("leave_club")
    assert await shelf.names() == [] and shelf.store.club(club.id).door == "off"
    hers = await shelf.at_the_door(club, secret)
    assert hers.state["you"]["inviter"] and hers.state["page"]["doors"] == ["shut"]
    assert (await hers.press("set_door", door="open"))["t"] == "sorry" and await shelf.names() == []


async def test_a_club_that_is_shut_stays_shut_when_who_started_it_leaves(shelf):
    club = shelf.opens("Late readers")
    shelf.joins(club, "Zubeida")
    page = await shelf.at_the_door(club, shelf.secret)
    await page.press("set_door", door="shut")
    await page.press("leave_club")
    assert shelf.store.club(club.id).door == "shut"


async def test_those_of_readers_come_first_the_newest_first_and_then_the_apps_own_in_their_order(shelf):
    shelf.ours()
    shelf.opens("Late readers")
    shelf.store.write("UPDATE clubs SET made_at = made_at - 60 WHERE name = 'Late readers'")
    shelf.opens("Early readers")
    names = await shelf.names()
    assert names[:2] == ["Early readers", "Late readers"] and len(names) == 6
    assert names[2:] == [row.name for row in shelf.store.all("SELECT name FROM clubs WHERE door = 'ours' ORDER BY id")]


# What is told of one


async def test_a_row_says_what_it_must_and_nothing_of_who_reads_there(shelf):
    club = shelf.opens("Late readers", kind="apart", about=ABOUT)
    shelf.joins(club, "Zubeida", code="kn")
    page = await shelf.visit()
    (row,) = page.state["shelf"]["clubs"]
    assert set(row) == A_ROW
    assert {**row, "id": None} == {"id": None, "name": "Late readers", "kind": "apart", "languages": ["en", "kn"], "night": 1, "about": ABOUT, "ours": None, "empty": False}
    told = json.dumps(page.told)
    assert not any(secret in told for secret in ("Asha", "Zubeida", club.link)), "no reader's name, and not the address"
    assert not {"people", "many", "count", "letters", "link", "hour"} & {key for one in page.state["shelf"]["clubs"] for key in one}


async def test_a_row_is_called_by_a_random_word_and_not_by_its_number(shelf):
    club = shelf.opens("Late readers")
    (first,), (second,) = await shelf.on_it(), await shelf.on_it()
    assert first["id"] == second["id"] and len(first["id"]) >= 10 and first["id"] not in (club.link, str(club.id))


async def test_the_milestone_is_the_first_that_not_everybody_there_has_finished(shelf):
    club = shelf.opens("Late readers")
    shelf.store.set_numbers(shelf.starter, LAST, LAST)
    second = shelf.night.nights[1]
    assert [row["night"] for row in await shelf.on_it()] == [2]
    slow, _ = shelf.joins(club, "Zubeida", furthest=FIRST + 1)
    assert [row["night"] for row in await shelf.on_it()] == [1]
    for one in (slow, shelf.starter):
        shelf.store.set_numbers(one, second.last, second.last)
    assert [row["night"] for row in await shelf.on_it()] == [2], "they have finished all that is here: it is the last"


async def test_a_club_of_ours_has_the_languages_it_was_made_for_until_somebody_reads_there(shelf):
    shelf.ours()
    rows = {row["name"]: row for row in await shelf.on_it()}
    assert all(row["ours"] and row["night"] == 1 and row["kind"] == "letters" for row in rows.values())
    assert {row["ours"] for row in rows.values()} == {"slow", "kannada", "mothers", "each"}, "by this word the page has its name and its sentence in its own language"
    assert sorted(len(row["languages"]) for row in rows.values()) == [1, 1, 1, 2]
    club = next(shelf.store.club(one.id) for one in shelf.store.all("SELECT id FROM clubs WHERE language = 'en,kn'"))
    shelf.joins(club, "Zubeida", code="kn")
    assert {row["name"]: row["languages"] for row in await shelf.on_it()}[club.name] == ["kn"]


async def test_where_hindi_is_let_in_the_club_of_every_language_has_it_too_and_its_examples_stand_there(tmp_path):
    book = night_in(tmp_path)
    async with running(tmp_path, opened(book, with_hindi(tmp_path, book)), languages="en,kn,hi", languages_of_clubs="en,kn,hi") as server:
        shelf = Shelf(server)
        shelf.ours()
        rows = {row["ours"]: row["languages"] for row in await shelf.on_it()}
        assert rows == {"slow": ["en"], "kannada": ["kn"], "mothers": ["en"], "each": ["en", "hi", "kn"]}, "no club was made anew for it"
        examples = (await shelf.visit()).state["shelf"]["examples"]
        assert {code: len(some) for code, some in examples.items()} == {"en": 3, "hi": 3, "kn": 3}
        club = shelf.opens("रविवार के पाठक", about="कोई जल्दी नहीं।", code="hi")
        row = (await shelf.on_it())[0]
        assert (row["name"], row["about"], row["languages"]) == ("रविवार के पाठक", "कोई जल्दी नहीं।", ["hi"]) and shelf.store.club(club.id).name == "रविवार के पाठक"


async def is_empty(shelf):
    """{the name of a club: what its row says of whether anybody is in it}"""
    return {row["name"]: row["empty"] for row in await shelf.on_it()}


async def test_a_club_in_which_nobody_is_says_so_until_somebody_comes_in_and_again_when_everybody_has_left(shelf):
    """Yes or no, and never how many: nothing on a row changes when a second one comes."""
    shelf.ours()
    shelf.opens("Late readers")
    ours = {own.name for own in OURS}
    assert await is_empty(shelf) == {**dict.fromkeys(ours, True), "Late readers": False}, "she who started one is in it"
    club = next(shelf.store.club(one.id) for one in shelf.store.all("SELECT id FROM clubs WHERE door = 'ours'"))
    _, secret = shelf.joins(club, "Zubeida")
    [one] = [row for row in await shelf.on_it() if row["name"] == club.name]
    assert one["empty"] is False
    _, other = shelf.joins(club, "Meera")
    assert [row for row in await shelf.on_it() if row["name"] == club.name] == [one]
    for left, whose in ((False, secret), (True, other)):
        page = await shelf.at_the_door(club, whose)
        assert (await page.press("leave_club"))["t"] == "ok" and (await is_empty(shelf))[club.name] is left


async def test_a_page_that_was_told_so_before_is_told_at_its_next_press_that_somebody_is_there_now(shelf):
    shelf.ours()
    page = await shelf.visit()
    row = page.state["shelf"]["clubs"][0]
    club = next(shelf.store.club(one.id) for one in shelf.store.all("SELECT id, name FROM clubs") if one.name == row["name"])
    shelf.joins(club, "Zubeida")
    assert row["empty"] and "clubs" not in {message["t"] for message in page.told}
    await page.press("come_along", club="no such word")
    [now] = [message for message in page.told if message["t"] == "clubs"]
    assert [one["empty"] for one in now["clubs"]] == [False, True, True, True]


async def test_each_example_stands_there_only_while_the_club_that_it_brings_does(shelf):
    assert (await shelf.visit()).state["shelf"]["examples"] == {"en": [], "kn": []}
    shelf.ours()
    examples = (await shelf.visit()).state["shelf"]["examples"]
    assert [len(examples[code]) for code in ("en", "kn")] == [3, 3] and "I read in Kannada" in examples["en"]
    shelf.store.write("UPDATE clubs SET empty_at = 1 WHERE language = 'kn'")
    left = (await shelf.visit()).state["shelf"]["examples"]
    assert [len(left[code]) for code in ("en", "kn")] == [2, 2] and "I read in Kannada" not in left["en"]


async def test_whoever_is_in_a_club_already_is_told_an_empty_shelf(shelf):
    shelf.ours()
    shelf.opens("Late readers")
    page = await shelf.visit(shelf.secret)
    assert page.state["club"] == {"name": "Late readers", "ours": None} and page.state["shelf"] == {"clubs": [], "examples": {"en": [], "kn": []}, "asks": False}


async def test_a_club_of_somebodys_that_is_called_as_one_of_the_apps_own_is_none_of_them(shelf):
    """What its starter wrote stands there as it was written, in whatever language the page is."""
    club = shelf.opens("Slow readers")
    (row,) = await shelf.on_it()
    assert (row["name"], row["about"], row["ours"]) == ("Slow readers", ABOUT, None)
    assert (await shelf.at_the_door(club)).state["club"]["ours"] is None


# "Come along"


async def test_come_along_gives_the_address_and_only_that_does(shelf):
    club = shelf.opens("Late readers")
    page = await shelf.visit()
    assert club.link not in json.dumps(page.told)
    answer = await page.press("come_along", club=page.state["shelf"]["clubs"][0]["id"])
    assert answer == {"t": "ok", "n": page.n, "link": club.link}


@pytest.mark.parametrize("what", ["off", "shut", "full"])
async def test_a_club_that_has_gone_meanwhile_is_not_there_any_more_and_the_page_is_told_the_shelf_as_it_is_now(shelf, what):
    club = shelf.opens("Late readers")
    page = await shelf.visit()
    word = page.state["shelf"]["clubs"][0]["id"]
    if what == "full":
        for k in range(11):
            shelf.joins(club, f"Friend {k}")
    else:
        shelf.store.write("UPDATE clubs SET door = ? WHERE id = ?", what, club.id)
    assert await page.press("come_along", club=word) == {"t": "sorry", "n": page.n, "why": "gone"}
    assert page.told[-2] == {"t": "clubs", "clubs": [], "examples": {"en": [], "kn": []}, "asks": False}
    assert club.link not in json.dumps(page.told)


@pytest.mark.parametrize("word", [None, 1, "", "nothing-such", ["x"], {"a": 1}])
async def test_a_word_that_is_none_leads_nowhere(shelf, word):
    shelf.opens("Late readers")
    page = await shelf.visit()
    assert (await page.press("come_along", club=word))["t"] == "sorry"


async def test_ten_a_day_from_one_address_and_on_the_next_day_again(shelf):
    shelf.opens("Late readers")
    now = shelf.live.clock()
    shelf.live.club_shelf._clock = lambda: now
    page = await shelf.visit()
    word = page.state["shelf"]["clubs"][0]["id"]
    assert [(await page.press("come_along", club=word))["t"] for _ in range(10)] == ["ok"] * 10
    assert await page.press("come_along", club=word) == {"t": "sorry", "n": page.n, "why": "day"}
    now += 24 * 60 * 60
    assert (await page.press("come_along", club=word))["t"] == "ok"


async def test_whoever_is_in_a_club_comes_along_to_no_other(shelf):
    shelf.opens("Late readers")
    hers = shelf.secret
    shelf.opens("Early readers")
    word = (await shelf.on_it())[0]["id"]
    page = await shelf.visit(hers)
    assert await page.press("come_along", club=word) == {"t": "sorry", "n": page.n, "why": "in_club"}


# The command


def made(path):
    store = Store(path)
    rows = [(one.name, way_of(one), one.door, one.about, one.language, one.made_by, one.hour) for one in store.all("SELECT * FROM clubs ORDER BY id")]
    people = store.all("SELECT * FROM people")
    store.close()
    return rows, people


def test_the_command_makes_the_apps_own_once_with_nobody_in_them(tmp_path, made_night, capsys):
    path = str(tmp_path / "club.db")
    assert make_club(["--ours", "--db", path], night=made_night) == 0
    said = capsys.readouterr().out
    clubs, people = made(path)
    assert len(clubs) == 4 and people == [], "no starter, no made-up reader"
    assert {(way, door, by, hour) for _, way, door, _, _, by, hour in clubs} == {("letters", "ours", None, None)}
    assert sorted(language for *_, language, _, _ in clubs) == ["en", "en", "en,kn", "kn"] and all(len(about) <= 80 and len(name) <= 40 for name, _, _, about, *_ in clubs)
    assert "Made 4" in said and all(name in said for name, *_ in clubs) and "/c/" not in said
    assert make_club(["--ours", "--db", path], night=made_night) == 0
    assert "nothing was made" in capsys.readouterr().out and made(path) == (clubs, [])


def test_the_command_still_wants_an_inviter_and_a_club_for_one_by_invitation(tmp_path, made_night, capsys):
    for args in ([], ["--inviter", "Asha"], ["--club", "Late readers"], ["--ours", "--club", "Late readers"]):
        with pytest.raises(SystemExit) as end:
            make_club([*args, "--db", str(tmp_path / "club.db")], night=made_night)
        assert end.value.code == 2
    assert not (tmp_path / "club.db").exists() and "--inviter" in capsys.readouterr().err


def test_what_the_apps_own_say_passes_as_it_is_and_each_example_is_of_one(made_night):
    for own in OURS:
        assert clean_name(own.name) == own.name and clean_about(own.about) == own.about
        assert set(own.languages) <= {"en", "kn"} and (own.asked is None or set(own.asked) == {"en", "kn", "hi"})
    assert len(OURS) == 4 and sum(own.asked is not None for own in OURS) == 3
