"""The rupees for letters: two sums of their own and everybody's, never a club's for its talks and never what is kept for typing. The prices here are made up:
at a third of a paisa a letter nobody comes to the end of any of these sums by hand."""

import json

import pytest

from book.ledger import Ledger
from tests.test_worker_spending import A_DAY, Till
from worker.asking import OutOfMoney
from worker.spending import Payer, Whose

CLUB, OTHER_CLUB = "entry-x-club", "entry-y-club"
MEERA, NIKHIL, ASHA = Payer("entry-x-own-1", CLUB), Payer("entry-x-own-2", CLUB), Payer("entry-y-own-3", OTHER_CLUB)
IN_THE_TALK = {"typed": False, "alone": False}
THE_TALK = Whose(CLUB, None, CLUB)


class LetterTill(Till):
    def letter(self, payer, rupees):
        """Whether a letter that can cost so much is paid for."""
        before = Ledger(self.path).spent()
        try:
            with self.spending.letters_purse(payer).take("sarvam-105b-conversations", rupees) as entry:
                entry.settle("so many tokens", rupees)
        except OutOfMoney:
            assert Ledger(self.path).spent() == before
            return False
        return True


@pytest.fixture
def till(tmp_path):
    return lambda **limits: LetterTill(tmp_path, **limits)


def test_a_row_says_who_pays_and_which_club_and_nothing_else_of_them(till):
    one = till()
    assert one.letter(MEERA, 0.5)
    for row in map(json.loads, one.path.read_text().splitlines()):
        assert set(row) == {"when", "request", "command", "product", "day", "letters", "letters_club", "club", "amount", "rupees"}
        assert (row["letters"], row["letters_club"], row["club"]) == (MEERA.person, CLUB, CLUB)


def test_one_person_has_one_rupee_a_day_for_letters(till):
    one = till()
    assert one.letter(MEERA, 0.9) and not one.letter(MEERA, 0.2) and one.letter(MEERA, 0.1)
    assert one.letter(NIKHIL, 0.2), "another of the same club has her own"
    one.now += A_DAY
    assert one.letter(MEERA, 1.0)


def test_one_club_has_three(till):
    one = till()
    for person in range(3):
        assert one.letter(Payer(f"entry-x-own-{person}", CLUB), 0.9)
    assert not one.letter(Payer("entry-x-own-9", CLUB), 0.4) and one.letter(ASHA, 0.4)
    assert one.letter(Payer("entry-x-own-9", CLUB), 0.3)


def test_a_letter_that_is_under_way_counts_at_its_most(till):
    one = till()
    with one.spending.letters_purse(MEERA).take("sarvam-105b-conversations", 0.7) as entry:
        assert not one.letter(MEERA, 0.4)
        entry.settle("so many tokens", 0.1)
    assert one.letter(MEERA, 0.4)


def test_letters_stop_at_thirty_of_everybodys_forty_the_last_ten_are_for_typing(till):
    one = till(rupees_a_person=100.0, rupees_an_address=100.0)
    one.spend(Whose("entry-z-own-1", None), 29.5)
    assert not one.letter(MEERA, 0.6) and one.letter(MEERA, 0.5)
    assert one.spending.over(Whose("entry-z-own-2", None)) == "talk"
    assert not one.refused(Whose("entry-z-own-2", None), 10), "all ten are still there for a typed question"


def test_letters_count_in_everybodys_forty(till):
    one = till(rupees_for_letters_a_person=100.0, rupees_for_letters_a_club=100.0, rupees_a_person=100.0, rupees_an_address=100.0)
    assert one.letter(MEERA, 30)
    whoever = Whose("entry-z-own-1", None)
    assert one.refused(whoever, 0.1, typed=False) and one.refused(whoever, 10.1) and not one.refused(whoever, 10)


def test_letters_do_not_count_in_the_clubs_fifteen_for_its_talks(till):
    one = till()
    for person in range(3):
        assert one.letter(Payer(f"entry-x-own-{person}", CLUB), 1.0)
    assert not one.refused(THE_TALK, 15, **IN_THE_TALK)


def test_nor_what_a_club_says_in_what_it_has_for_letters(till):
    one = till()
    one.spend(THE_TALK, 14, **IN_THE_TALK)
    one.spend(Whose(MEERA.person, None), 7)
    assert one.letter(MEERA, 1.0)


def test_the_whole_limit_holds_for_letters_too(tmp_path):
    one = LetterTill(tmp_path, limit=0.5)
    assert not one.letter(MEERA, 0.6) and one.letter(MEERA, 0.5)
