"""One person on two roads: her own book at `/`, and a club. One row of the store walks both, so her place, her questions and her cards are hers on each."""

import pytest

from server.allowance import Allowance
from server.discussion_moves import ClubMoves
from server.limits import Limits
from server.moves import Refused
from server.settings import club_room, own_room
from server.smaran.cards import Cards
from tests.made_night import FIRST, LAST
from tests.server_alone import MadeReader
from tests.server_cards import AskedAgain, asked
from tests.server_club import COUNT
from worker.notebook import Notebook
from worker.smaran.own import Own

DAY = "2027-01-15"


class Made(MadeReader):
    """Somebody who has read alone (`id`), and a club that she can come into."""

    def __init__(self, path, night, **about):
        super().__init__(path, night, **about)
        self.link, self.key = self.store.make_club("Sunanda", "The well readers", None, FIRST, self.clock())
        self.club = self.store.club_of(self.link)
        self.together = ClubMoves(self.store, night, self.clock, COUNT)
        self.alone_club = self.her.club
        self.store.set_seen(self.id, self.clock())

    def comes_into_the_club(self):
        with self.store.change():
            self.store.move_to_club(self.id, self.club.id, "Meera", 3)

    def opens(self, road, word="a-new-page"):
        if road == "own":
            self.moves.arrive(self.id, word, True, "a-mark")
        else:
            self.together.arrive(self.id, word, True)

    def friend(self, line=None):
        """Somebody else who is in the room."""
        person, _ = self.together.new_person(self.club, "en", "their-page")
        self.together.come_in(person)
        if line:
            self.store.set_numbers(person, line, line)
        return person

    def everybody_reads(self):
        self.together.start(next(iter(self.store.in_room(self.club.id))))
        self.clock.now += COUNT
        return self.together.end_count(self.club.id)

    def stands(self, line, furthest=None):
        self.store.set_numbers(self.id, line, furthest or line)


@pytest.fixture
def made(tmp_path, made_night):
    return Made(tmp_path / "club.db", made_night)


# Coming into a club


def test_her_row_comes_along_with_her_place_her_questions_her_cards_and_her_secret(made, made_night):
    made.stands(LAST, LAST)
    question = asked(made.store.db, made.id, "Whose key?", made.clock())
    cards = Cards(made.store, made_night, made.clock, Own(made.store.db, made_night), AskedAgain())
    cards.look(made.id)
    held = [(row.number, row.card) for row in made.store.all("SELECT * FROM my_cards WHERE person = ?", made.id)]
    made.comes_into_the_club()
    her = made.her
    assert (her.club, her.name, her.colour, her.inviter, her.place) == (made.club.id, "Meera", 3, 0, "door")
    assert made.numbers == (LAST, LAST) and made.store.person_of(made.club.id, made.secret).id == made.id
    assert [(row.number, row.card) for row in made.store.all("SELECT * FROM my_cards WHERE person = ?", made.id)] == held and len(held) == 4
    assert made.store.one("SELECT person FROM questions WHERE number = ?", question).person == made.id
    assert made.store.people(made.alone_club) == [], "the club of one stays behind, empty"


def test_at_her_own_address_her_book_is_where_it_was(made):
    made.stands(9)
    made.comes_into_the_club()
    made.opens("own")
    assert made.store.reader_of(made.secret).id == made.id and made.numbers == (9, 9)
    made.moves.go_on(made.id, "ear")
    made.moves.at(made.id, 10)
    assert made.numbers == (10, 10)


def test_each_road_finds_her_at_the_door_when_she_comes_from_the_other(made):
    made.comes_into_the_club()
    made.opens("club")
    made.together.come_in(made.id)
    stop = made.her.stop
    made.opens("own")
    assert (made.her.place, made.her.own_road, made.her.in_book) == ("door", 1, 0) and made.her.stop == stop + 1
    made.moves.go_on(made.id, "eye")
    made.opens("own", "a-page-again")
    assert made.her.stop == stop + 2, "on the same road nothing is begun anew but the pause of the text"
    made.moves.go_on(made.id, "eye")
    made.opens("club")
    assert (made.her.place, made.her.own_road) == ("door", 0)


def test_who_came_into_a_club_first_has_a_book_of_her_own_once_she_opens_it(made):
    guest = made.friend()
    assert made.store.home_of(guest) is None
    made.moves.arrive(guest, "a-page", True, "a-mark")
    home = made.store.home_of(guest)
    assert home.alone and home.id != made.club.id and made.store.person(guest).club == made.club.id
    made.moves.arrive(guest, "another", True, "a-mark")
    assert made.store.home_of(guest).id == home.id, "one, and not one for each page"


# The evening does not know who has their own book open


def test_who_reads_on_her_own_road_is_not_in_the_evening(made):
    made.comes_into_the_club()
    other = made.friend(line=8)
    made.opens("own")
    made.moves.go_on(made.id, "ear")
    assert made.everybody_reads() == [other]
    made.together.pause(other)
    made.together.discuss(other, 8, {other, made.store.people(made.club.id)[0].id})
    talk = made.store.one("SELECT * FROM discussions WHERE club = ?", made.club.id)
    assert made.store.all("SELECT * FROM invitations WHERE discussion = ?", talk.id) == [], "and is not invited"
    assert talk.line == 8


# One line for all


@pytest.mark.parametrize(
    ("places", "line"),
    [
        ([(8, 8), (6, 6), (11, 11)], 6),  # with whoever is least far
        ([(8, 8), (LAST, LAST)], 8),  # who has finished is left out
        ([(8, 8), (FIRST, FIRST - 1)], 8),  # and who has not begun
        ([(LAST, LAST), (FIRST, FIRST - 1)], FIRST),  # nobody in the middle: the beginning
        ([(FIRST, FIRST - 1), (FIRST, FIRST - 1)], FIRST),
    ],
)
def test_together_begins_at_one_line_for_all_and_nobodys_furthest_goes_back(made, places, line):
    people = [made.friend() for _ in places]
    for person, (place, furthest) in zip(people, places, strict=True):
        made.store.db.execute("UPDATE people SET line = ?, furthest = ? WHERE id = ?", (place, furthest, person))
    assert made.everybody_reads() == people
    for person, (_, furthest) in zip(people, places, strict=True):
        row = made.store.person(person)
        assert (row.place, row.line, row.furthest) == ("reading", line, max(furthest, line))


def test_who_hears_a_part_once_more_with_the_others_counts_as_in_the_middle_when_they_begin_again(tmp_path, one_night):
    """Where one night is here. With two of them: `test_server_club_nights.py`."""
    made = Made(tmp_path / "one.db", one_night)
    one, two = made.friend(), made.friend()
    for person in (one, two):
        made.store.set_numbers(person, FIRST, LAST)
    made.everybody_reads()
    for person in (one, two):
        made.together.at(person, 7)
        made.together.pause(person)
        made.together.join(person)
    made.everybody_reads()
    assert [made.store.person(person).line for person in (one, two)] == [7, 7]


# What is hers and what is the club's


def notebook(made):
    return Notebook(made.store.db, made.id)


def test_a_question_on_her_own_road_goes_by_her_furthest_line_and_in_the_club_by_the_one_being_read(made):
    made.stands(6, 10)
    made.comes_into_the_club()
    made.opens("own")
    made.moves.go_on(made.id, "eye")
    made.moves.ask(made.id)
    made.opens("club")
    made.store.set_place(made.id, "paused")
    made.together.ask(made.id)
    assert [line for line, *_ in made.asks()] == [10, 6]


def test_her_room_her_rupees_and_her_minutes_of_the_day_are_the_same_before_and_after(made):
    before = notebook(made).whose()
    room = own_room(made.store.club(made.alone_club).link, made.id)
    assert before.room == room and before.own and before.club is None
    made.comes_into_the_club()
    in_the_club = notebook(made).whose()
    assert (in_the_club.room, in_the_club.club, in_the_club.own) == (own_room(made.link, made.id), club_room(made.link), False)
    made.opens("own")
    after = notebook(made).whose()
    assert (after.room, after.club, after.own) == (room, club_room(made.link), True), "hers, and it counts for the club too"
    assert notebook(made).reads_alone() and notebook(made).link() == made.store.club(made.alone_club).link


def test_a_member_has_her_own_most_of_minutes_and_uses_up_the_clubs(made):
    allowance = Allowance(made.store, made.clock, Limits(minutes_a_person=20, minutes_a_club=30, minutes_an_address=1000))
    made.store.add_minutes(allowance.day(), made.alone_club, 15)
    made.comes_into_the_club()
    made.opens("own")
    home = made.store.home_of(made.id)
    assert home.id == made.alone_club and not allowance.minutes_are_over(home.id) and not allowance.minutes_are_over(made.club.id)
    allowance.count(home, made.id, 5)
    assert allowance.minutes_are_over(home.id), "twenty, those from before the club among them"
    made.store.add_minutes(allowance.day(), made.club.id, 10)
    assert allowance.minutes_are_over(made.club.id), "her twenty and its ten"
    assert made.store.minutes(allowance.day()) == 30, "and everybody's day counts each once"


def test_when_the_clubs_most_is_used_up_her_own_asking_ends_with_it(made):
    allowance = Allowance(made.store, made.clock, Limits(minutes_a_person=20, minutes_a_club=30))
    made.comes_into_the_club()
    made.opens("own")
    made.store.add_minutes(allowance.day(), made.club.id, 30)
    assert allowance.minutes_are_over(made.store.home_of(made.id).id)


def test_a_page_of_the_club_cannot_do_what_belongs_to_her_own_book(made):
    made.comes_into_the_club()
    made.opens("own")
    made.moves.go_on(made.id, "eye")
    with pytest.raises(Refused):
        made.together.go_on(made.id)
