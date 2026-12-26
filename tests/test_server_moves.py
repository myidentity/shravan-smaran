"""The moves, one by one: who may make which from where, and what stands in the store after it."""

import sqlite3

import pytest

from server.moves import Full, Refused
from tests.made_night import FIRST, LAST
from tests.server_club import COUNT, INVITER, MadeClub

NONSENSE = [True, float("inf"), float("nan"), -5, "8", 8.5, 8.0, FIRST - 1, LAST + 1, {"line": 8}, [8], None, int("9" * 400)]


@pytest.fixture
def made(tmp_path, made_night):
    return MadeClub(tmp_path / "club.db", made_night)


def refused(move, *what):
    with pytest.raises(Refused):
        move(*what)


def test_a_new_club_holds_its_inviter_at_the_door(made):
    inviter = made.inviter
    assert (inviter.name, inviter.colour, inviter.place, inviter.language, inviter.line) == (INVITER, 0, "door", None, FIRST)


def test_no_secret_is_kept(made):
    _, secret = made.moves.new_person(made.club, "en", "a-page")
    made.store.close()
    kept = b"".join(path.read_bytes() for path in made.path.parent.iterdir())
    assert secret.encode() not in kept and made.key.encode() not in kept
    assert len(secret) >= 43 and len(made.key) >= 43


def test_a_secret_proves_a_person_of_its_own_club_only(made):
    guest, secret = made.moves.new_person(made.club, "en", "a-page")
    other_link, _ = made.store.make_club("Other", "Other", None, FIRST, made.clock())
    assert made.store.person_of(made.club.id, secret).id == guest
    assert made.store.person_of(made.store.club_of(other_link).id, secret) is None
    assert made.store.person_of(made.club.id, secret + "x") is None


def test_guests_get_their_colours_in_the_order_they_came(made):
    assert [made.person(made.guest()).colour for _ in range(3)] == [1, 2, 3]


def test_a_language_without_sound_or_words_is_refused(made):
    for code in ("hi", "te", "xx", None, 7, ["en"]):
        refused(made.moves.new_person, made.club, code, "a-page")
        refused(made.moves.language, made.inviter.id, code)
    assert len(made.store.people(made.club.id)) == 1


def test_nobody_comes_in_without_a_language(made):
    refused(made.moves.come_in, made.inviter.id, None)


def test_a_name_is_kept_and_stays_when_none_is_sent(made):
    guest = made.guest(name="  Meera ")
    made.moves.leave(guest)
    made.moves.come_in(guest, None)
    assert made.person(guest).name == "Meera"
    made.moves.leave(guest)
    made.moves.come_in(guest, "\u200d")
    assert made.person(guest).name == ""
    made.moves.leave(guest)
    refused(made.moves.come_in, guest, 5)


def test_two_starts_are_one_count(made):
    one, two = made.guest(), made.guest()
    made.moves.start(one)
    ends = made.club.count_ends
    made.clock.now += 1
    made.moves.start(two)
    assert (made.club.count_by, made.club.count_ends) == (one, ends)
    assert ends == made.clock.now - 1 + COUNT


def test_the_end_of_the_count_takes_whoever_is_in_the_room_then(made):
    reader = made.reader(line=9)
    starter = made.guest()
    made.moves.start(starter)
    late, gone = made.guest(), made.guest()
    made.moves.leave(gone)
    made.clock.now += COUNT
    assert sorted(made.moves.end_count(made.club.id)) == [starter, late]
    assert [made.person(who).place for who in (starter, late, gone)] == ["reading", "reading", "door"]
    assert (made.person(reader).place, made.person(reader).line) == ("reading", 9)
    assert made.club.count_ends is None and made.club.count_by is None


def test_a_count_does_not_end_before_its_time(made):
    made.moves.start(made.guest())
    made.clock.now += COUNT - 0.5
    assert made.moves.end_count(made.club.id) == []
    assert made.club.count_ends is not None


def test_wait_and_the_end_at_the_same_moment_are_one_of_the_two(made):
    one, two = made.guest(), made.guest()
    made.moves.start(one)
    made.clock.now += COUNT
    made.moves.wait(two)
    assert made.moves.end_count(made.club.id) == []
    assert {made.person(who).place for who in (one, two)} == {"room"}

    made.read()
    refused(made.moves.wait, two)
    assert {made.person(who).place for who in (one, two)} == {"reading"}


def test_a_count_ends_with_the_last_one_who_leaves_the_room(made):
    one = made.guest()
    made.moves.start(one)
    made.moves.leave(one)
    assert made.club.count_ends is None


@pytest.mark.parametrize("line", NONSENSE, ids=lambda line: str(line)[:12])
def test_a_line_that_makes_no_sense_changes_nothing(made, line):
    guest = made.reader(line=6)
    refused(made.moves.at, guest, line)
    assert made.person(guest).line == 6
    made.moves.pause(guest, line)
    assert (made.person(guest).line, made.person(guest).place) == (6, "paused")


def test_a_line_never_goes_back(made):
    guest = made.reader(line=8)
    refused(made.moves.at, guest, 7)
    made.moves.pause(guest, 7)
    assert made.person(guest).line == 8


def test_a_question_is_written_with_the_line_of_the_press(made):
    guest = made.reader(line=6)
    made.moves.ask(guest, 7)
    ask = made.store.newest_ask(guest)
    assert (ask["line"], ask["language"], ask["stop"], ask["pressed_at"]) == (7, "en", 1, made.clock())
    assert (made.person(guest).place, made.person(guest).line) == ("asking", 7)
    made.moves.ask(guest, None)
    assert made.store.newest_ask(guest)["id"] > ask["id"]
    assert made.store.newest_ask(guest)["stop"] == 1  # the book still stands where it stood


def test_each_stop_of_the_book_is_counted_once(made):
    guest = made.reader()
    made.moves.pause(guest, None)
    made.moves.ask(guest, None)
    made.moves.pause(guest, None)
    assert made.person(guest).stop == 1
    made.moves.go_on(guest)
    made.moves.ask(guest, None)
    assert made.person(guest).stop == 2
    made.moves.go_on(guest)
    assert made.person(guest).place == "reading"


def test_the_book_ends_at_its_last_line_only(made):
    guest = made.reader(line=LAST - 1)
    refused(made.moves.ended, guest)
    made.moves.at(guest, LAST)
    made.moves.ended(guest)
    assert (made.person(guest).place, made.person(guest).line) == ("ended", LAST)


@pytest.mark.parametrize("way", ["come_in", "leave"])
def test_from_the_nights_end_the_next_start_begins_at_the_first_line_again(made, way):
    guest = made.reader(line=LAST)
    made.moves.ended(guest)
    getattr(made.moves, way)(guest)
    person = made.person(guest)
    assert (person.place, person.line, person.furthest) == ({"come_in": "room", "leave": "door"}[way], FIRST, LAST)
    refused(made.moves.go_on, guest)


def test_the_furthest_line_never_goes_back(tmp_path, one_night):
    """Where one night is here they hear it once more. With two of them: `test_server_club_nights.py`."""
    made = MadeClub(tmp_path / "one.db", one_night)
    guest = made.guest()
    assert made.person(guest).furthest == FIRST - 1, "who has not begun stands before the first line"
    made.read()
    assert made.person(guest).furthest == FIRST
    made.moves.at(guest, 9)
    made.moves.pause(guest, 10)
    assert made.person(guest).furthest == 10
    made.moves.go_on(guest)
    made.moves.at(guest, LAST)
    made.moves.ended(guest)
    made.moves.come_in(guest)
    made.read()
    assert (made.person(guest).line, made.person(guest).furthest) == (FIRST, LAST)


def test_from_the_room_back_to_the_book_without_a_count(made):
    guest, new = made.reader(line=8), made.guest()
    made.moves.leave(guest)
    made.moves.come_in(guest)
    made.moves.start(new)
    made.moves.go_on(guest)
    assert (made.person(guest).place, made.person(guest).line) == ("reading", 8)
    assert made.person(new).place == "room" and made.club.count_ends is not None
    refused(made.moves.go_on, new)  # who has not begun starts the story, with a count


def test_a_count_in_a_room_that_is_left_by_the_last_one_ends(made):
    guest = made.reader(line=8)
    made.moves.leave(guest)
    made.moves.come_in(guest)
    made.moves.start(guest)
    made.moves.go_on(guest)
    assert made.club.count_ends is None


def test_who_leaves_and_comes_back_is_at_their_line(made):
    guest = made.reader(line=9)
    made.moves.leave(guest)
    assert made.person(guest).place == "door"
    made.moves.come_in(guest, None)
    made.read()
    assert (made.person(guest).place, made.person(guest).line) == ("reading", 9)


@pytest.mark.parametrize(
    ("place", "allowed"),
    [
        ("door", {"language", "come_in"}),
        ("room", {"start", "wait", "go_on", "leave"}),
        ("ended", {"come_in", "leave"}),
        ("reading", {"at", "pause", "ask", "ended", "leave"}),
        ("paused", {"go_on", "ask", "leave"}),
        ("asking", {"pause", "go_on", "ask", "leave"}),
    ],
)
def test_each_place_allows_its_own_moves_and_no_other(made, place, allowed):
    moves = {
        "language": ("kn",), "come_in": (None,), "start": (), "wait": (), "at": (LAST,), "pause": (None,),
        "go_on": (), "ask": (None,), "ended": (), "leave": (),
    }
    done = set()
    for name, what in moves.items():
        guest = made.reader(line=LAST)
        with made.store.change():
            made.store.set_place(guest, place)
        try:
            getattr(made.moves, name)(guest, *what)
            done.add(name)
        except Refused:
            assert made.person(guest).place == place
    assert done == allowed


def test_a_new_page_of_somebody_at_the_nights_end_finds_the_clubs_page_and_one_that_lost_its_line_the_end(made):
    guest = made.reader(line=LAST)
    made.moves.ended(guest)
    page = made.person(guest).page
    made.moves.arrive(guest, page, fresh=False)
    assert (made.person(guest).place, made.person(guest).line) == ("ended", LAST)
    made.moves.arrive(guest, "another-page", fresh=True)
    person = made.person(guest)
    assert (person.place, person.line, person.furthest) == ("door", FIRST, LAST), "and the next start begins at the beginning"


def test_a_new_page_finds_the_book_standing(made):
    guest = made.reader(line=7)
    made.moves.arrive(guest, "another-page", fresh=True)
    person = made.person(guest)
    assert (person.place, person.page, person.stop, person.line) == ("paused", "another-page", 1, 7)


def test_a_page_that_only_lost_its_connection_finds_everything_as_it_was(made):
    guest = made.reader(line=7)
    made.moves.arrive(guest, "a-page", fresh=False)
    assert made.person(guest).place == "reading"


def test_whoever_reads_is_not_taken_to_the_door(made):
    reader = made.reader()
    waiting = made.guest()
    made.moves.go_away(reader)
    made.moves.go_away(waiting)
    assert (made.person(reader).place, made.person(waiting).place) == ("reading", "door")


def test_after_a_restart_everybody_is_at_their_line(made):
    reader = made.reader(line=9)
    paused = made.reader(line=5)
    made.moves.pause(paused, None)
    made.again()
    assert (made.person(reader).place, made.person(reader).line) == ("reading", 9)
    assert (made.person(paused).place, made.person(paused).line) == ("paused", 5)


def test_a_move_whose_writing_fails_is_not_half_made(made):
    guest = made.reader(line=6)
    made.store.db.execute("CREATE TRIGGER full BEFORE INSERT ON asks BEGIN SELECT RAISE(ABORT, 'full'); END")
    with pytest.raises(sqlite3.Error):
        made.moves.ask(guest, 9)
    assert (made.person(guest).place, made.person(guest).line, made.person(guest).stop) == ("reading", 6, 0)


def test_the_server_never_names_the_private_table():
    from pathlib import Path

    import server.store

    private = "quest" + "ions"
    code = {path.name: path.read_text(encoding="utf-8") for path in Path(server.store.__file__).parent.rglob("*.py")}
    assert "store.py" in code
    assert [name for name, text in code.items() if private in text] == []


def crowd(made, people):
    """So many people in the club, the inviter among them."""
    return [made.guest() for _ in range(people - 1)]


def test_twelve_people_can_be_in_a_club_and_the_thirteenth_cannot(made):
    crowd(made, 11)
    waits, _ = made.moves.new_person(made.club, "en", "a-page")
    last = made.guest()
    with pytest.raises(Full):
        made.moves.new_person(made.club, "en", "a-page")
    with pytest.raises(Full):
        made.moves.come_in(waits, "Late")
    assert (made.person(waits).place, made.person(waits).name) == ("door", "")
    assert len(made.store.people(made.club.id)) == 13
    for one in (last, made.inviter.id):  # who has been in, and who invites, always comes in
        if one == last:
            made.moves.leave(one)
        else:
            made.moves.language(one, "en")
        made.moves.come_in(one)
        assert made.person(one).place == "room"


def test_a_club_is_not_full_of_people_who_only_chose_a_language(made):
    waits = [made.moves.new_person(made.club, "en", "a-page")[0] for _ in range(20)]
    assert made.person(made.guest()).place == "room"
    with pytest.raises(Full):
        for _ in range(48):
            made.moves.new_person(made.club, "en", "a-page")
    assert len(made.store.people(made.club.id)) == 48
    made.moves.come_in(waits[0])
    assert made.person(waits[0]).place == "room"
