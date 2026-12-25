"""The open evening in the store: whose it is, when one can be begun, what is set aside, what it leaves behind."""

import threading
from pathlib import Path

import pytest

from server.alone import NotNow
from server.allowance import Allowance
from server.evenings import EVENINGS_A_PERSON, EVENINGS_AN_ADDRESS, Evenings
from server.limits import Limits
from server.settings import club_room
from server.smaran.cards import NONE
from server.store import Store
from tests.made_evening import FROM
from tests.made_night import FIRST, LAST
from tests.server_cards import MadeCards
from worker.handover import FACT, REMARK, write_said

DAY = 24 * 60 * 60.0
ENOUGH = Limits(minutes_a_day=1e6, minutes_for_visits=1e6)


class Made(MadeCards):
    """Somebody who reads alone (`her`), and the evenings of the same store."""

    def __init__(self, folder, night, limits=ENOUGH):
        super().__init__(folder, night)
        self.limits, self.rooms, self.paid = limits, None, True
        self._begin_anew()

    def _begin_anew(self):
        self.allowance = Allowance(self.store, self.clock, self.limits)
        self.evenings = Evenings(self.store, self.night, self.clock, 5.0, self.cards, self.allowance, self._are_left)
        self.store.begin_day(self.allowance.day(), b"a key")

    def _are_left(self, rooms):
        self.rooms = rooms
        return self.paid

    def join(self, her=None, mark="a-mark", code="en"):
        return self.evenings.begin(her, code, "a-page", mark)

    def over(self, club):
        with self.store.change():
            self.evenings.over(club)

    def count(self, table):
        return self.store.one(f"SELECT count(*) AS many FROM {table}").many


@pytest.fixture
def made(tmp_path, made_night):
    return Made(tmp_path, made_night)


def test_it_is_a_club_that_names_its_visitor_with_a_row_for_this_visit_and_three_who_are_played(made):
    before = made.store.person(made.her)
    her, secret, club, visitor = made.join(made.her)
    assert (her, secret) == (made.her, None)
    evening, people = made.store.club(club), made.store.people(club)
    assert (evening.kind, evening.made_by, evening.over_at, evening.turn) == ("evening", made.her, None, 0)
    assert [(one.name, one.played, one.language) for one in people] == [("", 0, "en"), ("Leela", 1, "en"), ("Arun", 2, "en"), ("Dev", 3, "en")]
    visit = people[0]
    assert (visit.id, visit.place, visit.line, visit.furthest, visit.in_book) == (visitor, "room", FROM, LAST, 1)
    assert evening.count_by == visitor and evening.count_ends == made.clock() + 5
    assert made.store.person(made.her) == before, "her own row does not move"


def test_nobody_yet_becomes_a_person_with_a_book_that_has_not_begun(made):
    her, secret, club, _ = made.join(None, code="kn")
    row = made.store.reader_of(secret)
    assert row.id == her and (row.language, row.place, row.line, row.furthest, row.in_book) == ("kn", "door", FIRST, FIRST - 1, 0)
    assert made.store.club(club).made_by == her
    assert made.store.from_address(made.allowance.day(), "a-mark")[1] == 1, "and counts among the new people of that address"


def test_who_becomes_a_person_here_is_held_to_the_same_numbers_as_who_begins_to_read(tmp_path, made_night):
    made = Made(tmp_path, made_night, Limits(people_a_minute=1))
    made.join(None)
    with pytest.raises(NotNow):
        made.join(None)
    assert made.count("clubs") == 1 + 2, "nothing is left of the second: hers, the newcomer's, and one evening"


def test_its_link_opens_nothing_and_nobody_can_come_in(made):
    club = made.store.club(made.join(made.her)[2])
    assert made.store.club_of(club.link) is None


def test_two_visitors_never_share_one(made):
    other = made.somebody()
    one, two = made.join(made.her)[2], made.join(other)[2]
    assert one != two and made.evenings.open_of(made.her).id == one and made.evenings.open_of(other).id == two


def test_a_played_row_counts_nowhere(made):
    _, _, club, visitor = made.join(made.her)
    assert made.store.in_room(club) == [visitor]
    assert all(one.place == "door" and not one.been and not one.inviter for one in made.store.people(club) if one.played)


def test_hers_is_open_until_it_is_over_and_only_on_this_day(made):
    _, _, club, _ = made.join(made.her)
    made.clock.now += 3 * 60 * 60  # half past eleven in the evening
    assert made.evenings.open_of(made.her).id == club
    made.clock.now += 60 * 60  # past midnight: a day here begins at five
    assert made.evenings.open_of(made.her).id == club
    made.over(club)
    assert made.evenings.open_of(made.her) is None
    again = made.join(made.her)[2]
    made.clock.now += 5 * 60 * 60  # half past five
    assert again and made.evenings.open_of(made.her) is None


# The cards


def test_at_its_end_her_own_row_gets_the_nights_cards_and_her_place_stays(made):
    before = made.store.person(made.her)
    _, _, club, visitor = made.join(made.her)
    assert made.cards.summary(made.her) == NONE and made.cards.summary(visitor) == NONE
    made.over(club)
    assert made.cards.summary(made.her) == {"has": True, "today": True} and len(made.shown()["cards"]) == 3
    assert made.cards.summary(visitor) == NONE and made.store.person(made.her) == before


def test_no_other_road_gives_a_card_before_the_last_line(made):
    """The visit's row stands at the night's last line, as far as the talk may go: nobody must look at it and find somebody who has finished."""
    _, _, club, visitor = made.join(made.her)
    made.store.set_numbers(made.her, LAST - 1, LAST - 1)
    for person in (made.her, visitor):
        made.cards.look(person)
        made.cards.ask_again(person, lambda: None)
    assert made.rows() == []


def test_a_second_evening_and_the_end_of_her_own_book_give_no_card_twice(made):
    for _ in range(2):
        made.over(made.join(made.her)[2])
    made.finish()
    assert len(made.rows()) == 3


def test_what_she_asked_comes_only_when_she_has_finished_herself(made):
    made.ask("Who hid the key?")
    made.over(made.join(made.her)[2])
    made.days_pass(1)
    made.cards.look(made.her)
    assert [row.question for row in made.rows()] == [None] * 3
    made.finish()
    made.days_pass(1)
    made.cards.look(made.her)
    assert len(made.rows()) == 4


# How many, and what is left


def test_one_person_begins_two_in_a_day_and_two_the_next(made):
    assert (EVENINGS_A_PERSON, EVENINGS_AN_ADDRESS) == (2, 10)
    for _ in range(EVENINGS_A_PERSON):
        made.over(made.join(made.her)[2])
    with pytest.raises(NotNow) as no:
        made.join(made.her)
    assert no.value.why == "evening"
    made.days_pass(1)
    assert made.join(made.her)


def test_one_address_begins_ten_whoever_they_are(made):
    for _ in range(EVENINGS_AN_ADDRESS):
        made.over(made.join(made.somebody())[2])
    with pytest.raises(NotNow):
        made.join(made.somebody())
    assert made.join(made.somebody(), mark="another-mark")


def test_a_whole_visit_is_set_aside_and_what_is_not_used_is_given_back(tmp_path, made_night):
    made = Made(tmp_path, made_night, Limits(minutes_for_visits=12))
    one, two = made.join(made.her)[2], made.join(made.somebody())[2]
    third = made.somebody()
    with pytest.raises(NotNow):
        made.join(third)
    made.store.add_minutes(made.allowance.day(), one, 2.0)
    with pytest.raises(NotNow):
        made.join(third)  # of the six that were set aside for it two are used, and four are still aside
    made.over(one)
    with pytest.raises(NotNow):
        made.join(third)  # 2 used, 6 aside: 4 are left
    made.over(two)
    assert made.join(third), "2 used: 10 are left"


def test_the_minutes_of_everybodys_day_hold_too(tmp_path, made_night):
    made = Made(tmp_path, made_night, Limits(minutes_a_day=20))
    made.store.add_minutes(made.allowance.day(), made.store.person(made.her).club, 14.5)
    with pytest.raises(NotNow):
        made.join(made.her)


def test_when_the_rupees_are_not_left_none_is_begun_and_nothing_is_written(made):
    first = made.join(made.somebody())[2]
    made.paid = False
    with pytest.raises(NotNow):
        made.join(made.her)
    assert made.rooms == [club_room(made.store.club(first).link)], "asked about those that are open"
    assert made.evenings.open_of(made.her) is None and made.count("clubs") == 3


def test_of_ten_presses_at_once_only_those_pass_for_which_something_is_left(tmp_path, made_night):
    """Two servers never run on one store; but what is looked at must be looked at inside the change that writes it."""
    made = Made(tmp_path, made_night, Limits(minutes_for_visits=13))
    people, passed = [made.somebody() for _ in range(10)], []
    made.store.close()

    def press(person):
        store = Store(made.path)
        allowance = Allowance(store, made.clock, made.limits)
        evenings = Evenings(store, made.night, made.clock, 5.0, None, allowance, lambda rooms: True)
        try:
            passed.append(evenings.begin(person, "en", "a-page", f"mark-{person}")[2])
        except NotNow:
            pass
        store.close()

    presses = [threading.Thread(target=press, args=(person,)) for person in people]
    for one in presses:
        one.start()
    for one in presses:
        one.join()
    made._open()
    assert len(passed) == 2


def test_a_visit_has_its_own_most_of_minutes_and_all_visits_have_theirs(tmp_path, made_night):
    made = Made(tmp_path, made_night, Limits(minutes_a_club=1, minutes_a_visit=10, minutes_for_visits=15))
    day, one, two = made.allowance.day(), made.join(made.her)[2], made.join(made.somebody())[2]
    made.store.add_minutes(day, one, 9.9)
    assert not made.allowance.minutes_are_over(one), "and not the club's one minute"
    made.store.add_minutes(day, one, 0.1)
    assert made.allowance.minutes_are_over(one) and not made.allowance.minutes_are_over(two)
    made.store.add_minutes(day, two, 5.0)
    assert made.allowance.minutes_are_over(two)


# What it leaves behind


def test_evenings_of_an_earlier_day_are_deleted_with_all_that_was_said_and_her_cards_stay(made):
    _, _, club, visitor = made.join(made.her)
    talk = made.store.write(
        "INSERT INTO discussions (number, club, asked_by, line, opened_at) VALUES (1, ?, ?, ?, 0)", club, visitor, LAST
    ).lastrowid
    made.store.write("INSERT INTO attendances (discussion, person, came_at) VALUES (?, ?, 0)", talk, visitor)
    dev = made.store.people(club)[3].id
    row = write_said(made.store.db, talk, dev, REMARK, "Shyam hid the key in the well.")
    write_said(made.store.db, talk, None, FACT, "The book has it this way.", 5, row)
    made.store.add_minutes(made.allowance.day(), club, 3.0)
    made.over(club)
    made.evenings.forget_earlier()
    assert made.store.club(club), "not on its own day"
    made.days_pass(1)
    made.evenings.forget_earlier()
    assert made.store.club(club) is None and made.store.people(club) == []
    assert [made.count(table) for table in ("said", "discussions", "attendances", "minutes")] == [0, 0, 0, 0]
    assert len(made.rows()) == 3 and made.store.person(made.her)
    assert made.store.db.execute("PRAGMA foreign_key_check").fetchall() == []


def test_one_with_an_open_page_or_with_minutes_of_today_waits(made):
    one, two, three = (made.join(made.somebody())[2] for _ in range(3))
    made.days_pass(1)
    made.store.add_minutes(made.allowance.day(), two, 0.5)
    made.evenings.forget_earlier(in_use={one})
    assert [club.id for club in made.store.evenings()] == [one, two] and three


def test_only_the_workers_code_names_what_was_said():
    folder = Path(__file__).parent.parent / "server"
    assert not [path.name for path in folder.rglob("*.py") if "FROM said" in path.read_text(encoding="utf-8")]
