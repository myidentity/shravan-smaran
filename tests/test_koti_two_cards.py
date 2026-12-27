"""The cards of the third book's two milestones: the end of each gives its own three, on that day; finishing the second moves none of the first's; and no number stands twice. What is on them was read against
the lines, and rests on none that tells of a death, a spell or an insult."""

import re

import pytest

from book.books import BOOKS
from book.cards import LONGEST, TOGETHER, load_cards
from book.night import lines_in
from server.places import Places
from tests.made_third import NUMBER, THIRDS_LAST, TWOS_FIRST, TWOS_LAST, three_books_in, together
from tests.server_cards import MadeCards

BOOK = BOOKS["koti_chennaya"]
OF_ONE, OF_TWO = ([card for card in load_cards(BOOK.folder / f"night-0{night}.part-1.cards.json")] for night in (1, 2))
GIVEN = {1: [20002, 20005, 20003], 2: [card.number for card in OF_TWO if not card.dropped]}


class InTheThird(MadeCards):
    def reads(self, line, person=None):
        """They come to this line of the third book, which is the one they have open."""
        person = person or self.her
        places = Places(self.store, self.night)
        places.open(person, self.night.book_numbered(NUMBER))
        before = places.her(person)
        places.write(person, line, line)
        self.cards.reached(before, person)

    def has(self):
        return [row.card for row in self.rows()]


@pytest.fixture(scope="module")
def books(tmp_path_factory):
    return together(*three_books_in(tmp_path_factory.mktemp("both"), nights=2))


@pytest.fixture
def made(tmp_path, books):
    return InTheThird(tmp_path, books)


def test_each_end_gives_its_own_three_and_not_a_line_earlier(made):
    made.reads(THIRDS_LAST)
    assert made.has() == GIVEN[1] and {(card["book"], card["night"]) for card in made.shown()["cards"]} == {(BOOK.key, 1)}
    made.reads(TWOS_FIRST)
    made.reads(TWOS_LAST - 1)
    made.cards.look(made.her)  # as the server looks when she comes back
    assert made.has() == GIVEN[1]
    made.reads(TWOS_LAST)
    assert made.has() == [*GIVEN[1], *GIVEN[2]]


def test_the_firsts_cards_and_their_days_stay_when_the_second_is_finished(made):
    made.reads(THIRDS_LAST)
    before = [tuple(row.values()) for row in made.rows()]
    made.days_pass(1)
    made.reads(TWOS_LAST)
    assert [tuple(row.values()) for row in made.rows()][:3] == before and len(made.rows()) == 6


def test_the_numbers_go_on_after_the_highest_of_the_first_also_a_dropped_one():
    assert sorted(card.number for card in OF_ONE) == [20001, 20002, 20003, 20004, 20005]
    numbers = [card.number for card in OF_TWO]
    assert len(set(numbers)) == len(numbers) and min(numbers) == 20006 and len(GIVEN[2]) == 3 and max(numbers) < 30000


def test_each_fits_and_stands_on_a_short_line_of_its_own_milestone():
    texts = {code: lines_in(code, night=2, book=BOOK) for code in ("en", "kn")}
    given = [card for card in OF_TWO if not card.dropped]
    assert len({card.line for card in given}) == 3 == len({card.drawing for card in given})
    for card in given:
        for code in ("en", "kn"):
            assert len(card.question[code]) <= LONGEST["question"] and len(card.title[code]) <= LONGEST["title"] and len(texts[code][card.line]) <= LONGEST["line"], card.number
            assert 2 <= len(card.points) <= 3 and all(len(point[code]) <= LONGEST["point"] for point in card.points) and sum(len(point[code]) for point in card.points) <= TOGETHER


def test_none_is_made_of_a_death_a_spell_or_an_insult_nor_makes_somebody_the_readers_own():
    for card in OF_TWO:
        if not card.dropped:
            written = "\n".join([card.question["en"], card.title["en"], *(point["en"] for point in card.points)])
            assert card.line not in (20089, 20090) and not re.search(r"\b(?:die[ds]?|dead|death|spell|orphans?|insult\w*|Billavas?|Okkaligas?|I|me|my|you|your)\b", written), written
