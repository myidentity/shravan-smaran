"""What asking the shelf may cost in a day: hers, her address's, everybody's for the shelf, and everybody's of the day but for what is kept for typed questions."""

import json

import pytest

from book.day import day_of
from book.ledger import Ledger
from server.limits import Limits
from tests.test_worker_spending import A_DAY, HERS, NOW, Till
from worker.asking import OutOfMoney
from worker.spending import AtTheShelf, Payer, Whose

MEERA, NIKHIL = AtTheShelf("entry-x-own-1", "mark-1"), AtTheShelf("entry-x-own-2", "mark-1")
NOBODY, NOBODY_ELSEWHERE = AtTheShelf(None, "mark-1"), AtTheShelf(None, "mark-2")
WITHOUT_A_MARK = AtTheShelf(None, None)


class ShelfTill(Till):
    def asked(self, asker, rupees):
        """Whether an asking of the shelf that can cost so much is paid for."""
        before = Ledger(self.path).spent()
        try:
            with self.spending.shelf_purse(asker).take("sarvam-prism", rupees) as entry:
                entry.settle("so many tokens", rupees)
        except OutOfMoney:
            assert Ledger(self.path).spent() == before
            return False
        return True


@pytest.fixture
def till(tmp_path):
    return lambda **limits: ShelfTill(tmp_path, **limits)


def test_the_tops_are_one_rupee_three_and_five():
    usual = Limits()
    assert (usual.rupees_for_shelf_a_person, usual.rupees_for_shelf_an_address, usual.rupees_for_shelf) == (1.0, 3.0, 5.0)


def test_a_row_says_the_shelf_and_whose_and_nothing_else_of_them(till):
    one = till()
    assert one.asked(MEERA, 0.5) and one.asked(NOBODY, 0.5)
    rows = [json.loads(row) for row in one.path.read_text().splitlines()]
    assert all(set(row) == {"when", "request", "command", "product", "day", "shelf", "shelf_person", "shelf_address", "amount", "rupees"} for row in rows)
    assert {(row["shelf"], row["day"], row["shelf_address"]) for row in rows} == {("shelf", day_of(NOW), "mark-1")}
    assert [row["shelf_person"] for row in rows] == ["entry-x-own-1"] * 2 + ["nobody at mark-1"] * 2


def test_one_person_has_one_rupee_a_day(till):
    one = till(rupees_for_shelf_an_address=100.0, rupees_for_shelf=100.0)
    assert one.asked(MEERA, 0.9) and not one.asked(MEERA, 0.2) and one.asked(MEERA, 0.1)
    assert one.asked(NIKHIL, 0.2), "another person has a rupee of their own"
    one.now += A_DAY
    assert one.asked(MEERA, 1.0)


def test_who_is_nobody_yet_has_one_rupee_with_all_who_are_nobody_at_her_address(till):
    one = till(rupees_for_shelf_an_address=100.0, rupees_for_shelf=100.0)
    assert one.asked(NOBODY, 0.9) and not one.asked(AtTheShelf(None, "mark-1"), 0.2)
    assert one.asked(NOBODY_ELSEWHERE, 0.2) and one.asked(MEERA, 0.2)


def test_one_address_has_three_whoever_asks_from_there(till):
    one = till(rupees_for_shelf_a_person=100.0, rupees_for_shelf=100.0)
    assert one.asked(MEERA, 2) and one.asked(NOBODY, 0.9)
    assert not one.asked(NIKHIL, 0.2) and not one.asked(NOBODY, 0.2) and one.asked(NIKHIL, 0.1)
    assert one.asked(NOBODY_ELSEWHERE, 1)


def test_everybody_together_has_five(till):
    one = till(rupees_for_shelf_a_person=100.0, rupees_for_shelf_an_address=100.0)
    assert one.asked(MEERA, 2.5) and one.asked(NOBODY_ELSEWHERE, 2.4)
    assert not one.asked(AtTheShelf("entry-x-own-9", "mark-9"), 0.2) and one.asked(AtTheShelf("entry-x-own-9", "mark-9"), 0.1)


def test_it_stops_at_thirty_of_everybodys_forty_the_last_ten_are_for_typing(till):
    one = till(rupees_a_person=100.0, rupees_an_address=100.0)
    one.spend(Whose("entry-z-own-1", None), 29.5)
    assert not one.asked(MEERA, 0.6) and one.asked(MEERA, 0.5)
    assert not one.refused(Whose("entry-z-own-2", None), 10), "all ten are still there for a typed question"


def test_it_counts_in_everybodys_forty_and_in_nobodys_sum_for_svaram(till):
    one = till(rupees_for_shelf_a_person=100.0, rupees_for_shelf_an_address=100.0, rupees_for_shelf=100.0, rupees_an_address=100.0)
    assert one.asked(AtTheShelf(HERS.room, HERS.mark), 20)
    assert not one.refused(HERS, 8), "her eight rupees for Svaram are all there"
    assert one.refused(Whose("entry-z-own-1", None), 2.1, typed=False) and not one.refused(Whose("entry-z-own-1", None), 2, typed=False)


def test_nor_does_the_address_have_less_for_svaram_nor_the_shelf_less_for_what_svaram_was_asked(till):
    one = till(rupees_for_shelf_a_person=100.0, rupees_for_shelf_an_address=100.0, rupees_for_shelf=100.0, rupees_a_person=100.0)
    assert one.asked(AtTheShelf(HERS.room, HERS.mark), 10) and not one.refused(HERS, 20)
    another = ShelfTill(one.path.parent / "other")
    another.spend(HERS, 8)
    assert another.asked(AtTheShelf(HERS.room, HERS.mark), 1)


def test_nor_are_letters_and_the_shelf_one_sum(till):
    one = till()
    with one.spending.letters_purse(Payer(MEERA.room, "entry-x-club")).take("sarvam-105b-conversations", 1.0) as entry:
        entry.settle("so many tokens", 1.0)
    assert one.asked(MEERA, 1.0)


def test_what_is_under_way_counts_at_its_most(till):
    one = till()
    with one.spending.shelf_purse(MEERA).take("sarvam-prism", 0.7) as entry:
        assert not one.asked(MEERA, 0.4)
        entry.settle("so many tokens", 0.1)
    assert one.asked(MEERA, 0.4)


def test_the_whole_limit_holds_too(tmp_path):
    one = ShelfTill(tmp_path, limit=0.5)
    assert not one.asked(MEERA, 0.6) and one.asked(MEERA, 0.5)


def test_without_a_mark_who_is_nobody_has_one_rupee_with_all_who_are_nobody_without_one(till):
    one = till()
    assert one.asked(WITHOUT_A_MARK, 0.9) and not one.asked(AtTheShelf(None, None), 0.2) and one.asked(AtTheShelf("entry-x-own-1", None), 1.0)


def test_it_is_open_while_the_day_has_an_asking_left_and_over_for_whoever_has_none(till):
    one = till()
    assert one.spending.shelf_is_open(0.13) and not one.spending.shelf_is_over(MEERA, 0.13)
    one.asked(MEERA, 0.9)
    assert one.spending.shelf_is_over(MEERA, 0.13) and not one.spending.shelf_is_over(NIKHIL, 0.13) and one.spending.shelf_is_open(0.13)
    for k in range(5):
        one.asked(AtTheShelf(f"entry-x-own-{k + 5}", f"mark-{k + 5}"), 0.8)
    assert one.spending.shelf_is_over(AtTheShelf("entry-x-own-99", "mark-99"), 0.13)
    assert one.spending.shelf_is_open(0.13), "the shelf's own top is told to whoever asks; the field stays"
    one.spend(Whose("entry-z-own-1", None), 8)
    one.spend(Whose("entry-z-own-2", None), 8)
    one.spend(Whose("entry-z-own-3", None), 8)
    one.spend(Whose("entry-z-own-4", None), 1.1)
    assert not one.spending.shelf_is_open(0.13)
