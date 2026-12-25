"""Starting a club on the page, and coming into one at its door, in the store: `MESSAGES.md`, "Starting a club, and coming in". One change each, made whole or not at all."""

import pytest

from server.allowance import Allowance
from server.alone import NotNow
from server.discussion_moves import ClubMoves
from server.door_moves import CLUBS_A_PERSON, CLUBS_AN_ADDRESS, DoorMoves
from server.figures import FIGURES
from server.limits import Limits
from server.moves import MOST_PEOPLE, PLACE_IS_KEPT, Full, Refused
from server.smaran.cards import Cards
from tests.made_night import FIRST, LAST
from tests.server_alone import MadeReader
from tests.server_cards import AskedAgain, asked
from tests.server_club import COUNT
from worker.smaran.own import Own

MARK = "a-mark"
MEERA, RAVI, NIKHIL = ({"name": name, "colour": colour} for name, colour in (("Meera", 1), ("Ravi", 2), ("Nikhil", 3)))


class Made(MadeReader):
    """Somebody who reads alone (`id`), and what a page can ask for at `/club` and at a club's door."""

    def __init__(self, path, night, **limits):
        super().__init__(path, night)
        self.limits = Limits(**limits)
        self.together = ClubMoves(self.store, night, self.clock, COUNT)
        self.allowance = Allowance(self.store, self.clock, self.limits)
        self.door = DoorMoves(self.store, self.together, self.allowance)

    def starts(self, by=None, mark=MARK, **other):
        """(the club, her row, her browser's new secret or None)"""
        wanted = {
            "code": "en", "kind": "together", "name": "Sunday readers", "her": {"name": "Asha", "colour": 0}, "friends": [MEERA, RAVI, NIKHIL],
            "hour": {"days": 2, "half_hour": 40}, **other,
        }  # fmt: skip
        link, person, secret = self.door.start_club(by, wanted, "her-page", mark)
        return self.store.club_of(link), self.store.person(person), secret

    def be(self, club, **said):
        person, secret = self.door.be(club.id, {"code": "en", **said}, "their-page")
        return self.store.person(person), secret

    def named(self, club, name):
        return next(one for one in self.store.people(club.id) if one.name == name)

    def everything(self):
        return [tuple(row) for table in ("clubs", "people", "browsers", "addresses") for row in self.store.db.execute(f"SELECT * FROM {table}")]


@pytest.fixture
def made(tmp_path, made_night):
    return Made(tmp_path / "club.db", made_night)


def figures(made, club):
    return [one.colour for one in made.store.people(club.id)]


# Starting


def test_a_club_is_made_in_one_change_with_its_hour_and_the_names_that_wait(made):
    club, her, secret = made.starts(kind="apart", friends=[MEERA, {"name": " Ravi  Kumar ", "colour": 7}])
    assert (club.name, club.kind, club.made_by) == ("Sunday readers", "apart", her.id)
    assert (her.name, her.inviter, her.colour, her.place, her.been, her.language) == ("Asha", 1, 0, "door", 1, "en")
    assert made.store.person_of(club.id, secret).id == her.id and made.store.reader_of(secret).id == her.id
    waiting = [one for one in made.store.people(club.id) if not one.inviter]
    assert [(one.name, one.colour, one.named, one.been, one.place, one.language) for one in waiting] == [("Meera", 1, 1, 0, "door", None), ("Ravi Kumar", 7, 1, 0, "door", None)]
    assert all((one.line, one.furthest) == (FIRST, FIRST - 1) for one in waiting)
    assert made.store.held(club.id) == {her.id}, "no browser has one of the names"


def test_she_who_reads_alone_and_starts_a_club_stays_one_person_with_all_that_is_hers(made, made_night):
    made.store.set_numbers(made.id, LAST, LAST)
    question = asked(made.store.db, made.id, "Whose key?", made.clock())
    cards = Cards(made.store, made_night, made.clock, Own(made.store.db, made_night), AskedAgain())
    cards.look(made.id)
    held = [row.number for row in made.store.all("SELECT number FROM my_cards WHERE person = ?", made.id)]
    alone = made.her.club
    club, her, secret = made.starts(by=made.id)
    assert (her.id, her.club, her.inviter, her.name) == (made.id, club.id, 1, "Asha") and secret is None
    assert made.numbers == (LAST, LAST) and made.store.person_of(club.id, made.secret).id == made.id
    assert [row.number for row in made.store.all("SELECT number FROM my_cards WHERE person = ?", made.id)] == held and len(held) == 4
    assert made.store.one("SELECT person FROM questions WHERE number = ?", question).person == made.id
    assert made.store.home_of(made.id).id == alone and made.store.people(alone) == []


def test_no_two_have_one_figure_whatever_a_page_asks_for(made):
    club, *_ = made.starts(friends=[{"name": name, "colour": colour} for name, colour in (("A", 0), ("B", 0), ("C", 11), ("D", 11), ("E", "x"), ("F", -5), ("G", None))])
    assert len(set(figures(made, club))) == 8 and set(figures(made, club)) <= set(range(FIGURES))
    assert made.named(club, "Asha").colour == 0 and made.named(club, "A").colour == 1 and made.named(club, "B").colour == 2


@pytest.mark.parametrize(
    ("wrong", "why"),
    [
        ({"name": " \u200b "}, "name"),
        ({"her": {"name": "", "colour": 0}}, "name"),
        ({"hour": {"days": 0, "half_hour": 12}}, "hour"),  # six in the morning, and it is past noon
        ({"hour": {"days": 7, "half_hour": 40}}, "hour"),
        ({"hour": {}}, "hour"),
    ],
)
def test_what_cannot_be_is_refused_with_its_reason_and_nothing_stands_in_the_store(made, wrong, why):
    before = made.everything()
    with pytest.raises(NotNow) as no:
        made.starts(**wrong)
    assert no.value.why == why and made.everything() == before


@pytest.mark.parametrize(
    "wrong",
    [
        {"code": "mr"}, {"kind": "evening"}, {"kind": None}, {"name": 5}, {"her": None}, {"her": {"colour": 1}}, {"friends": None}, {"friends": ["Meera"]},
        {"friends": [{"name": 5}]}, {"friends": [MEERA] * MOST_PEOPLE}, {"hour": 5},
    ],
)  # fmt: skip
def test_what_no_page_sends_is_refused(made, wrong):
    before = made.everything()
    with pytest.raises(Refused):
        made.starts(**wrong)
    assert made.everything() == before


def test_eleven_friends_are_the_most_and_a_name_with_nothing_to_see_in_it_is_nobodys(made):
    club, *_ = made.starts(friends=[{"name": f"Friend {n}", "colour": n} for n in range(1, MOST_PEOPLE)])
    assert sorted(figures(made, club)) == list(range(FIGURES))
    club, *_ = made.starts(friends=[MEERA, {"name": "\u200b", "colour": 3}], hour=None)
    assert [one.name for one in made.store.people(club.id)] == ["Asha", "Meera"] and club.hour is None


def test_who_is_in_a_club_already_starts_none(made):
    made.starts(by=made.id)
    before = made.everything()
    with pytest.raises(NotNow) as no:
        made.starts(by=made.id, name="Another")
    assert no.value.why == "in_club" and made.everything() == before


def test_the_same_press_that_comes_twice_makes_one_club(made):
    """The line may die between the club and the answer: she presses again."""
    club, *_ = made.starts(by=made.id)
    before = made.everything()
    again, her, secret = made.starts(by=made.id)
    assert (again.id, her.id, secret) == (club.id, made.id, None) and made.everything() == before


def test_one_person_starts_three_clubs_a_day(made):
    assert CLUBS_A_PERSON == 3

    def starts_and_leaves():
        """There is no way out of a club yet; the number holds all the same."""
        club, *_ = made.starts(by=made.id, name=f"Club {made.clock()}", mark=f"{made.clock()}")
        made.store.db.execute("UPDATE people SET club = home, home = NULL WHERE id = ?", (made.id,))
        made.clock.now += 1

    for _ in range(CLUBS_A_PERSON):
        starts_and_leaves()
    with pytest.raises(NotNow) as no:
        starts_and_leaves()
    assert no.value.why == "clubs"
    made.clock.now += 24 * 3600
    starts_and_leaves()


def test_from_one_address_ten_clubs_are_started_a_day(made):
    assert CLUBS_AN_ADDRESS == 10
    for _ in range(CLUBS_AN_ADDRESS):
        made.starts()
        made.clock.now += 61
    before = made.everything()
    with pytest.raises(NotNow) as no:
        made.starts()
    assert no.value.why == "clubs" and made.everything() == before
    made.starts(mark="another")


def test_whoever_becomes_somebody_by_it_counts_among_the_new_people_of_that_address(tmp_path, made_night):
    made = Made(tmp_path / "club.db", made_night, people_a_day=1)
    made.starts(mark="there")
    with pytest.raises(NotNow) as no:
        made.starts(mark="there")
    assert no.value.why == "clubs"


# At the door


def test_a_name_that_waits_goes_to_the_browser_that_takes_it_and_to_no_other(made):
    club, *_ = made.starts()
    meera = made.named(club, "Meera")
    her, secret = made.be(club, who=meera.id, code="kn")
    assert (her.id, her.name, her.colour, her.been, her.language, her.place) == (meera.id, "Meera", 1, 1, "kn", "door")
    assert made.store.person_of(club.id, secret).id == meera.id
    before = made.everything()
    with pytest.raises(NotNow) as no:
        made.be(club, who=meera.id)
    assert no.value.why == "taken" and made.everything() == before


def test_only_a_name_of_this_club_can_be_taken(made):
    club, her, _ = made.starts()
    other, *_ = made.starts(friends=[{"name": "Farida", "colour": 5}])
    guest, _ = made.be(club, name="Anu", colour=6)
    for who in (her.id, guest.id, made.id, made.named(other, "Farida").id, 9999, "1", True, 1.0):
        with pytest.raises(Refused):
            made.be(club, who=who)


def test_somebody_else_has_the_figure_they_chose_or_the_next_free_one(made):
    club, *_ = made.starts()
    anu, _ = made.be(club, name=" Anu ", colour=6)
    assert (anu.name, anu.colour, anu.named, anu.been) == ("Anu", 6, 0, 1)
    second, _ = made.be(club, name="Anu", colour=6)
    assert (second.name, second.colour) == ("Anu", 7), "somebody else may have the same name, and never the same figure"
    third, _ = made.be(club, name="Zoya", colour=1)
    assert third.colour == 4, "one that waits has it"
    assert len(set(figures(made, club))) == 7


def test_names_that_wait_hold_their_places(made):
    club, *_ = made.starts(friends=[{"name": f"Friend {n}", "colour": n} for n in range(1, 11)])
    made.be(club, name="Anu")
    assert made.together.is_full(club.id)
    for come in (lambda: made.be(club, name="Zoya"), lambda: made.together.new_person(club, "en", "a-page")):
        before = made.everything()
        with pytest.raises((NotNow, Full)) as no:
            come()
        assert getattr(no.value, "why", "full") == "full" and made.everything() == before
    waits = made.named(club, "Friend 3")
    assert made.be(club, who=waits.id)[0].id == waits.id, "and they come in all the same"


def test_a_name_that_was_given_keeps_its_place_however_long_they_stay_away(made):
    club, her, _ = made.starts(friends=[{"name": f"Friend {n}", "colour": n} for n in range(1, 12)])
    first = made.named(club, "Friend 1")
    made.be(club, who=first.id)
    made.clock.now += PLACE_IS_KEPT * 3
    with pytest.raises(NotNow):
        made.be(club, name="Zoya")
    for person in (first.id, her.id):
        made.together.arrive(person, "a-new-page", True)
        made.store.set_language(person, "en")
        made.together.come_in(person)
        assert made.store.person(person).place == "room"


# Who has read alone, and comes into a club of somebody else


def test_who_has_read_alone_takes_the_name_and_the_figure_and_the_row_that_waited_goes(made):
    made.store.set_numbers(made.id, 9, 9)
    club, *_ = made.starts()
    waits = made.named(club, "Meera")
    her, secret = made.be(club, who=waits.id, own=made.secret)
    assert (her.id, her.name, her.colour, her.club, her.named) == (made.id, "Meera", 1, club.id, 1) and secret is None
    assert made.numbers == (9, 9) and made.store.person(waits.id) is None
    assert made.store.person_of(club.id, made.secret).id == made.id
    with pytest.raises(NotNow) as no:
        made.be(club, who=her.id)
    assert no.value.why == "taken", "her name is taken now, like every other"


def test_a_name_that_was_let_go_and_has_talked_here_can_be_taken_over_too(made):
    """What was said keeps its person; they are in no club any more."""
    club, *_ = made.starts()
    waits = made.named(club, "Meera")
    made.store.set_been(waits.id)
    talk = made.store.db.execute("INSERT INTO discussions (number, club, asked_by, line, opened_at, ended_at) VALUES (1, ?, ?, 5, 1, 2)", (club.id, waits.id)).lastrowid
    made.store.db.execute("INSERT INTO attendances (discussion, person, came_at, left_at) VALUES (?, ?, 1, 2)", (talk, waits.id))
    her, _ = made.be(club, who=waits.id, own=made.secret)
    assert her.id == made.id and [one.name for one in made.store.people(club.id)].count("Meera") == 1
    assert made.store.club(made.store.person(waits.id).club).alone and made.store.held(made.store.person(waits.id).club) == set()


def test_somebody_else_brings_her_own_row_too(made):
    club, *_ = made.starts()
    her, secret = made.be(club, name="Anu", colour=2, own=made.secret)
    assert (her.id, her.name, her.colour, secret) == (made.id, "Anu", 4, None)


def test_who_is_in_another_club_is_told_so_and_nobody_moves(made):
    made.starts(by=made.id, name="Hers")
    club, *_ = made.starts()
    before = made.everything()
    with pytest.raises(NotNow) as no:
        made.be(club, name="Anu", own=made.secret)
    assert no.value.why == "in_club" and made.everything() == before


def test_who_is_in_this_very_club_is_who_she_was(made):
    club, *_ = made.starts(by=made.id)
    before = made.everything()
    her, secret = made.be(club, name="Anu", own=made.secret)
    assert (her.id, her.name, secret) == (made.id, "Asha", None) and len(made.everything()) == len(before)


def test_a_secret_that_nobody_has_any_more_makes_her_somebody_new(made):
    club, *_ = made.starts()
    her, secret = made.be(club, who=made.named(club, "Ravi").id, own="from-a-store-that-is-gone")
    assert her.name == "Ravi" and made.store.person_of(club.id, secret).id == her.id


def test_in_a_club_of_the_command_the_figures_go_on_as_they_did(made):
    link, _ = made.store.make_club("Sunanda", "The well readers", None, FIRST, made.clock())
    club = made.store.club_of(link)
    assert [made.store.person(made.together.new_person(club, "en", "p")[0]).colour for _ in range(3)] == [1, 2, 3]
    assert made.be(club, name="", colour=9)[0].colour == 9
    assert [made.store.person(made.together.new_person(club, "en", "p")[0]).colour for _ in range(2)] == [4, 5]
