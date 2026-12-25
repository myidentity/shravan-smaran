"""What may be used up besides rupees: new people, minutes and calls, each number by itself."""

import pytest

from server.addresses import Addresses
from server.alone import NotNow
from server.allowance import Allowance
from server.limits import Limits
from server.store import Store
from tests.server_club import Clock

HERE, THERE = "198.51.100.7", "203.0.113.5"
PLENTY = Limits(
    minutes_a_person=1e6, minutes_an_address=1e6, minutes_a_club=1e6, minutes_a_day=1e6, calls_a_person=1, calls_an_address=1000,
    calls_at_once=1000, people_a_minute=1000, people_a_day=1000,
)


class Made:
    def __init__(self, path, night, **limits):
        self.clock, self.night = Clock(), night
        self.store = Store(path)
        self.addresses = Addresses(self.store, self.clock)
        self.allowance = Allowance(self.store, self.clock, Limits(**{**vars(PLENTY), **limits}))

    def begins(self, address=HERE):
        """One more person from there; gives them, or why not."""
        mark = self.addresses.mark(address)
        try:
            self.allowance.must_take_somebody_new(mark)
        except NotNow as no:
            return no.why
        person = self.store.add_reader("en", "ear", "reading", self.night.first, "a-page", self.clock())
        self.store.set_seen(person, self.clock())
        self.store.set_mark(person, mark)
        self.store.add_new_person(self.allowance.day(), mark)
        self.allowance.somebody_began(mark)
        return self.store.person(person)

    def calls(self, person, *others):
        try:
            return self.allowance.must_have_a_call_for(person.id, [other.id for other in others])
        except NotNow as no:
            return no.why

    def uses(self, person, minutes):
        self.allowance.count(self.store.club(person.club), person.id, minutes)

    def is_over_for(self, person):
        return self.allowance.minutes_are_over(person.club)


@pytest.fixture
def made(tmp_path, made_night):
    return lambda **limits: Made(tmp_path / "club.db", made_night, **limits)


def test_so_many_new_people_from_one_address_in_a_minute_and_no_more(made):
    made = made(people_a_minute=10)
    assert not isinstance(made.begins(), str)
    made.clock.now += 30
    for _ in range(9):
        assert not isinstance(made.begins(), str)
    assert made.begins() == "people"
    assert not isinstance(made.begins(THERE), str), "another house is not kept waiting"
    made.clock.now += 31
    assert not isinstance(made.begins(), str), "the first of them came more than a minute ago"
    assert made.begins() == "people"


def test_so_many_in_a_day_and_the_next_day_again(made):
    made = made(people_a_day=3)
    for _ in range(3):
        assert not isinstance(made.begins(), str)
    made.clock.now += 3600
    assert made.begins() == "people_today"
    assert not isinstance(made.begins(THERE), str)
    made.clock.now += 24 * 3600
    assert not isinstance(made.begins(), str)


def test_the_minutes_of_one_person(made):
    made = made(minutes_a_person=20)
    one, other = made.begins(), made.begins()
    made.uses(one, 19.9)
    assert not made.is_over_for(one)
    made.uses(one, 0.1)
    assert made.is_over_for(one) and not made.is_over_for(other)
    made.clock.now += 24 * 3600
    assert not made.is_over_for(one)


def test_the_minutes_of_one_address(made):
    made = made(minutes_an_address=60)
    one, other, elsewhere = made.begins(), made.begins(), made.begins(THERE)
    made.uses(one, 40)
    made.uses(other, 19)
    assert not made.is_over_for(one)
    made.uses(other, 1)
    assert made.is_over_for(one) and made.is_over_for(other) and not made.is_over_for(elsewhere)
    assert made.is_over_for(made.begins()), "also for somebody who has only just come"


def test_the_minutes_of_everybody_count_the_clubs_too_and_end_for_all(made):
    made = made(minutes_a_day=300, minutes_a_club=150)
    link, _ = made.store.make_club("Asha", "Readers", None, 4, 0.0)
    club, one = made.store.club_of(link), made.begins()
    made.allowance.count(club, 1, 149)
    made.uses(one, 150)
    assert not made.is_over_for(one) and not made.allowance.minutes_are_over(club.id)
    made.allowance.count(club, 1, 1)
    assert made.is_over_for(one) and made.allowance.minutes_are_over(club.id)


def test_a_club_keeps_its_own_minutes_and_none_of_a_persons(made):
    made = made(minutes_a_club=150, minutes_a_person=1, minutes_an_address=1)
    club = made.store.club_of(made.store.make_club("Asha", "Readers", None, 4, 0.0)[0])
    made.allowance.count(club, 1, 149)
    assert not made.allowance.minutes_are_over(club.id)
    made.allowance.count(club, None, 1)
    assert made.allowance.minutes_are_over(club.id)


def test_so_many_calls_at_one_moment_for_an_address_and_for_everybody(made):
    made = made(calls_an_address=3, calls_at_once=5)
    here, there = [made.begins() for _ in range(4)], [made.begins(THERE) for _ in range(3)]
    assert made.calls(here[0]) is None and made.calls(here[3], *here[:2]) is None
    assert made.calls(here[3], *here[:3]) == "calls"
    assert made.calls(there[0], *here[:3]) is None, "another address"
    assert made.calls(there[2], *here[:3], *there[:2]) == "calls", "five are open"
    assert made.calls(there[1], *here[:3], *there[:2]) is None, "one of the five is hers"


def test_so_many_calls_of_one_person(made):
    made = made(calls_a_person=0)
    assert made.calls(made.begins()) == "calls"
