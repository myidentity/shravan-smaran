"""LiveKit is asked only for rooms that may be open, however many people have ever come."""

import pytest

from server.rooms import AFTER_LAST_SEEN, Rooms
from server.settings import club_room, own_room
from server.store import Store
from tests.server_club import Clock

A_DAY = 24 * 3600


@pytest.fixture
def store(tmp_path):
    return Store(tmp_path / "club.db")


def reader(store, now, asked=True):
    person = store.add_reader("en", "ear", "paused", 4, "a-page", now)
    if asked:
        store.add_ask(person, now)
    return person


def room_of(store, person):
    return own_room(store.club(store.person(person).club).link, person)


def test_of_two_thousand_people_only_those_are_looked_for_whose_room_may_be_open(store):
    clock = Clock()
    with store.change():
        people = [reader(store, clock() - 2 * A_DAY, asked=number % 2) for number in range(2000)]
    rooms = Rooms(store, clock)
    rooms.start()
    assert rooms.to_look_at() == {}
    rooms.may_open(people[7])
    assert list(rooms.to_look_at()) == [room_of(store, people[7])]
    club, person = rooms.to_look_at()[room_of(store, people[7])]
    assert (club.id, person) == (store.person(people[7]).club, people[7])


def test_a_room_is_looked_for_until_ten_minutes_after_it_was_last_seen_open(store):
    clock = Clock()
    one, two = reader(store, 0.0), reader(store, 0.0)
    rooms = Rooms(store, clock)
    for person in (one, two):
        rooms.may_open(person)
    for _ in range(30):  # half an hour of a call
        clock.now += 60
        rooms.livekit_says_open({one})
    assert list(rooms.to_look_at()) == [room_of(store, one)], "the other was never seen open"
    clock.now += AFTER_LAST_SEEN
    rooms.livekit_says_open(set())
    assert list(rooms.to_look_at()) == [room_of(store, one)]
    clock.now += 1
    rooms.livekit_says_open(set())
    assert rooms.to_look_at() == {} and AFTER_LAST_SEEN == 600


def test_a_silent_livekit_forgets_no_room(store):
    clock = Clock()
    one = reader(store, 0.0)
    rooms = Rooms(store, clock)
    rooms.may_open(one)
    clock.now += 10 * AFTER_LAST_SEEN
    assert list(rooms.to_look_at()) == [room_of(store, one)]
    rooms.livekit_says_open({one})
    assert list(rooms.to_look_at()) == [room_of(store, one)]


def test_a_new_start_knows_them_again(store):
    clock = Clock()
    asked, typed = reader(store, clock() - 3600), reader(store, 0.0, asked=False)
    store.add_ask(typed, clock(), typed=5)
    asks = reader(store, clock() - 3 * A_DAY)
    store.set_place(asks, "asking")
    rooms = Rooms(store, clock)
    rooms.start()
    assert set(rooms.to_look_at()) == {room_of(store, asked), room_of(store, asks)}, "who only typed has no room"


def test_the_rooms_of_a_club_are_looked_for_as_ever(store):
    link, _ = store.make_club("Asha", "Readers", None, 4, 0.0)
    rooms = Rooms(store, Clock())
    assert set(rooms.to_look_at()) == {club_room(link), own_room(link, 1)}
