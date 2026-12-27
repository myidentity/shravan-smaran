"""The people of `store_5.sql` to `store_8.sql` after the bringing-over: every place, card and club, and what each secret opens."""

import sqlite3

import pytest

from book.reading import Night
from server.db import open_db
from server.places import Places
from server.smaran.cards import Cards
from server.store import Store
from server.ways import way_of
from tests.older_stores import Older, everything
from tests.server_cards import FRIDAY, AskedAgain
from tests.server_club import Clock
from worker.smaran.own import Own

MID, DONE, INVITER, VASANT, KAMALA = 1, 2, 3, 4, 5  # the people of all
MEERA, ASHA, RAVI, VISITOR, VISIT = 6, 7, 8, 9, 10  # those of version 6 and later
INSIDE, BOTH, USHA, MOHAN = 14, 15, 16, 17  # those of version 7 and later
STONES, ONLY_STONES, DEV, TARA = 18, 19, 20, 21  # those of version 8 only
SATURDAY = FRIDAY + 24 * 60 * 60
CALLED = {  # what the stores call the same secret
    5: {"link": "the club's link", "Sunanda": "in the club: the inviter", "Vasant": "in the club: Vasant", "Kamala": "in the club: Kamala"},
    6: {"link": "the link of the club that reads together", "Sunanda": "together: Sunanda", "Vasant": "together: Vasant", "Kamala": "together: Kamala"},
}


def brought_over(old):
    open_db(old.path, may_bring_over=True).close()
    store = Store(old.path)
    store.secrets, store.called = old.secrets, CALLED[min(old.version, 6)]
    return store


@pytest.fixture(params=[5, 6, 7, 8])
def store(request, tmp_path):
    opened = brought_over(Older(tmp_path, request.param))
    yield opened
    opened.close()


@pytest.fixture(params=[6, 7, 8])
def six(request, tmp_path):
    opened = brought_over(Older(tmp_path, request.param))
    yield opened
    opened.close()


@pytest.fixture(params=[7, 8])
def seven(request, tmp_path):
    opened = brought_over(Older(tmp_path, request.param))
    yield opened
    opened.close()


@pytest.fixture
def eight(tmp_path):
    opened = brought_over(Older(tmp_path, 8))
    yield opened
    opened.close()


def cards_of(store, person):
    """{the card's number, or "own": (how far on the ladder, the day it comes, whether it was pressed)}."""
    rows = store.all("SELECT * FROM my_cards WHERE person = ?", person)
    return {row.card or "own": (row.rung, row.due, row.pressed is not None) for row in rows}


# In all


def test_every_secret_opens_what_it_opened_before(store):
    assert store.reader_of(store.secrets["alone in mid-book"]).id == MID
    assert store.reader_of(store.secrets["alone, has finished"]).id == DONE
    club = store.club_of(store.secrets[store.called["link"]])
    assert store.inviter_of(club.id, store.secrets["the inviter's key"]).id == INVITER
    for who, person in (("Sunanda", INVITER), ("Vasant", VASANT), ("Kamala", KAMALA)):
        assert store.person_of(club.id, store.secrets[store.called[who]]).id == person


def test_a_place_a_furthest_line_and_a_club_are_as_they_were(store):
    mid, done = store.person(MID), store.person(DONE)
    assert (mid.line, mid.furthest, mid.way, mid.language, mid.in_book) == (290, 290, "ear", "en", 1)
    assert (done.line, done.furthest, done.way, done.language, done.in_book) == (344, 354, "eye", "kn", 0)
    club = store.club_of(store.secrets[store.called["link"]])
    assert way_of(club) == "together" and club.name == "The well readers"
    assert [(one.name, one.line) for one in store.people(club.id)] == [("Sunanda", 280), ("Vasant", 300), ("Kamala", 252)]
    assert not any(one.played or one.named or one.own_road for one in store.people(club.id))


def test_each_card_is_there_the_forgotten_the_remembered_and_her_own(store):
    clock, night = Clock(SATURDAY), Night()
    cards = Cards(store, night, clock, Own(store.db, night), AskedAgain())
    held = cards_of(store, DONE)
    assert len(held) == 4 and "own" in held
    assert sorted((rung, pressed) for rung, _, pressed in held.values()) == [(0, False), (0, False), (0, True), (1, True)]
    assert cards.summary(DONE)["has"] is True


# In version 6 and later


def test_a_club_that_reads_apart_still_does_with_its_day_and_whoever_started_it(six):
    club = six.club_of(six.secrets["the link of the club that reads apart"])
    assert (way_of(club), club.name, club.made_by, club.hour) == ("apart", "Rain on Sunday", MEERA, 1_800_282_600.0)
    assert [(one.name, one.colour) for one in six.people(club.id)] == [("Asha", 1), ("Ravi", 2), ("Meera", 3)]
    assert six.person_of(club.id, six.secrets["apart: Asha"]).id == ASHA


def test_who_is_on_her_own_road_still_is_with_her_home_and_one_secret_for_both(six):
    secret = six.secrets["apart: Meera, on her own road"]
    her = six.reader_of(secret)
    assert (her.id, her.own_road, her.place, her.line, her.furthest) == (MEERA, 1, "text", 262, 270)
    assert six.person_of(her.club, secret).id == MEERA
    home = six.home_of(MEERA)
    assert home.alone == 1 and home.id == her.home != her.club and six.whose_book(home.id).id == MEERA


def test_a_name_that_waits_at_a_door_still_waits_and_no_browser_has_it(six):
    ravi = six.person(RAVI)
    assert (ravi.name, ravi.named, ravi.been, ravi.place) == ("Ravi", 1, 0, "door")
    assert six.held(ravi.club) == {MEERA, ASHA}


def test_an_open_evening_that_is_over_is_over_and_its_visitor_has_the_cards(six):
    evening = six.club(six.person(VISIT).club)
    assert way_of(evening) == "evening" and evening.made_by == VISITOR and evening.over_at == 1_800_111_730.0
    assert six.club_of(evening.link) is None, "its link opens nothing"
    assert [one.played for one in six.people(evening.id)] == [0, 1, 2, 3]
    assert six.reader_of(six.secrets["has been at an open evening"]).id == VISITOR
    held = cards_of(six, VISITOR)
    assert len(held) == 3 and set(held.values()) == {(0, "2027-01-16", False)}


# In version 7 and later


def test_who_has_gone_on_into_night_two_is_where_she_was(seven):
    inside, both = seven.reader_of(seven.secrets["alone, in the middle of Night Two"]), seven.reader_of(seven.secrets["alone, has finished both and hears One again"])
    assert (inside.id, inside.line, inside.furthest, inside.in_book, inside.way) == (INSIDE, 401, 401, 1, "ear")
    assert (both.id, both.line, both.furthest, both.in_book, both.way) == (BOTH, 300, 463, 1, "ear")
    assert {row.card for row in seven.all("SELECT card FROM my_cards WHERE person = ? AND card IS NOT NULL", BOTH)} == {9, 1, 8, 11, 17, 18}


def test_what_a_club_wrote_after_both_nights_stands_in_each_language_and_as_seen(seven):
    club = seven.club_of(seven.secrets["the link of the club that writes"])
    assert way_of(club) == "letters" and club.made_by == USHA
    letters = seven.all("SELECT * FROM letters ORDER BY id")
    assert [(one.night, one.person, one.language, one.back_at is None, bool(one.words)) for one in letters] == [(1, USHA, "en", True, True), (1, USHA, "en", False, False), (2, MOHAN, "kn", True, True)]
    assert [(one.letter, one.language, one.tries) for one in seven.all("SELECT * FROM letter_words")] == [(1, "kn", 1)]
    assert {one.person: one.letter for one in seven.all("SELECT * FROM letters_seen")} == {MOHAN: 2, USHA: 3}


# In version 8 only


def test_who_reads_the_second_book_stands_in_both_where_they_stood(eight):
    places = Places(eight, Night())
    both, only = eight.reader_of(eight.secrets["in both books, the second open"]), eight.reader_of(eight.secrets["the second book alone, finished"])
    assert (both.id, both.line, both.furthest, both.book) == (STONES, 354, 354, 2) and (only.id, only.furthest, only.book) == (ONLY_STONES, 251, 2)
    in_each = {person: [(row.line, row.furthest, row.in_book) for _, row in places.in_each(person)] for person in (STONES, ONLY_STONES)}
    third = (20001, 20000, 0)  # it came later: nobody of theirs has begun it
    assert in_each == {STONES: [(354, 354, 0), (10020, 10020, 1), third], ONLY_STONES: [(252, 251, 0), (10048, 10052, 0), third]}
    assert set(cards_of(eight, STONES)) == {9, 1, 8} and len(cards_of(eight, ONLY_STONES)) == 3 and all(card > 10000 for card in cards_of(eight, ONLY_STONES))


def test_a_club_that_was_started_on_the_page_still_waits_for_its_evening_and_for_a_name(eight):
    club = eight.club_of(eight.secrets["the link of the club that was started on the page and reads together"])
    assert (way_of(club), club.name, club.made_by, club.hour) == ("together", "Two and a half", DEV, 1_800_284_400.0)
    assert [(one.id, one.name, one.colour, one.inviter, one.named) for one in eight.people(club.id)] == [(DEV, "Dev", 7, 1, 0), (TARA, "Tara", 8, 0, 1)]
    assert eight.held(club.id) == {DEV}


# In version 5 only


def test_who_reads_alone_is_in_the_middle_of_the_book_or_has_finished_it(tmp_path):
    """Version 5 kept that for a club only."""
    old = Older(tmp_path, 5)
    db = sqlite3.connect(old.path)
    db.execute("INSERT INTO clubs (id, link, name, inviter_key_hash, made_at, alone) VALUES (90, 'x', '', 'x', 0, 1), (91, 'y', '', 'y', 0, 1)")
    db.execute("INSERT INTO people (id, club, inviter, language, colour, place, line, furthest, way) VALUES (90, 90, 1, 'en', 0, 'door', 300, 354, 'ear')")
    db.execute("INSERT INTO my_cards (number, person, card, given, due) VALUES (90, 90, 1, '2027-01-15', '2027-01-15')")
    db.execute("INSERT INTO people (id, club, inviter, language, colour, place, line, furthest, way) VALUES (91, 91, 1, 'en', 0, 'door', 252, 251, 'ear')")
    db.commit()
    db.close()
    open_db(old.path, may_bring_over=True).close()
    in_book = {row["id"]: row["in_book"] for row in everything(old.path)["people"]}
    assert (in_book[MID], in_book[DONE]) == (1, 0)
    assert in_book[90] == 1, "has finished, and begun anew by ear since: her second place is kept too"
    assert in_book[91] == 0, "has not begun"
    assert (in_book[INVITER], in_book[KAMALA]) == (1, 1), "in a club it stays as it was"
