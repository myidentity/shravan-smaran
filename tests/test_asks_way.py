"""Whether a question is answered aloud or in writing goes by where it is asked. On a club's page everybody hears its answer, whatever way they read in when they read alone; at `/` it is as they read there.
His find of 29 December 2026: he had read alone by eye, asked aloud in a club that reads together, was answered with the book's line alone, as in writing, and the club's page thought for ever."""

import pytest

from server.store import Store
from worker.notebook import Notebook


@pytest.fixture
def store(tmp_path):
    return Store(tmp_path / "club.db")


def reader(store, way):
    return store.add_reader("en", way, "paused", 258, "a-page", 0.0)


def in_a_club(store, person):
    """They are somebody of a club of others, on its page."""
    store.db.execute("INSERT INTO clubs (link, name, inviter_key_hash, made_at) VALUES ('a-link', 'Sunday readers', 'a-key', 0)")
    (club,) = store.db.execute("SELECT id FROM clubs WHERE link = 'a-link'").fetchone()
    store.db.execute("UPDATE people SET home = club, club = ?, own_road = 0 WHERE id = ?", (club, person))
    return person


def asked(store, person, **how):
    store.add_ask(person, 1.0, **how)
    row = store.newest_ask(person)
    return row.way, Notebook(store.db, person).ask(row.number).in_writing


@pytest.mark.parametrize("way", ["eye", "ear", None])
def test_on_a_clubs_page_every_question_is_a_spoken_one(store, way):
    person = in_a_club(store, reader(store, way or "ear"))
    if way is None:  # who has only been in clubs has used no way
        store.db.execute("UPDATE people SET way = NULL WHERE id = ?", (person,))
    assert asked(store, person) == ("ear", False)
    assert store.person(person).way == way, "and alone they read on as they did"


@pytest.mark.parametrize("way", ["eye", "ear"])
def test_whoever_has_their_own_book_open_is_answered_as_they_read(store, way):
    assert asked(store, reader(store, way)) == (way, way == "eye")
    member = in_a_club(store, reader(store, way))
    store.set_own_road(member, True)
    assert asked(store, member) == (way, way == "eye"), "somebody of a club too, on their own road"


def test_what_is_typed_is_answered_in_writing_whatever_the_way(store):
    assert asked(store, reader(store, "ear"), typed=7) == ("ear", True) and asked(store, reader(store, "eye"), typed=8) == ("eye", True)
