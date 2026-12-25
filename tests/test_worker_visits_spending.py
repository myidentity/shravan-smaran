"""What an open evening may cost: one visit, all visits of a day, and everybody's day."""

import pytest

from server.limits import Limits
from tests.worker_stand_ins import purse_in
from worker.asking import OutOfMoney
from worker.spending import A_VISIT_TAKES, VISITS, Spending, of_a_talk

ROOM, OTHER, CLUB = "entry-one-club", "entry-two-club", "entry-three-club"
NOW = 1_800_000_000.0


def spending(folder, limit=1000.0, **limits):
    return Spending(purse_in(folder, limit), Limits(**limits), lambda: NOW)


def spend(made, whose, rupees):
    with made.hold("prism", rupees, whose, typed=False, alone=False) as entry:
        entry.settle("made up", rupees)


def test_a_visit_ends_at_its_own_most_and_not_at_a_clubs(tmp_path):
    made = spending(tmp_path, rupees_a_visit=3, rupees_a_club=1)
    spend(made, of_a_talk(ROOM, True), 2.9)
    with pytest.raises(OutOfMoney):
        spend(made, of_a_talk(ROOM, True), 0.2)
    assert made.over(of_a_talk(ROOM, True)) is None
    spend(made, of_a_talk(ROOM, True), 0.1)
    spend(made, of_a_talk(OTHER, True), 1.5)


def test_all_visits_of_a_day_have_theirs(tmp_path):
    made = spending(tmp_path, rupees_for_visits=4)
    spend(made, of_a_talk(ROOM, True), 2.5)
    spend(made, of_a_talk(OTHER, True), 1.5)
    with pytest.raises(OutOfMoney):
        spend(made, of_a_talk(OTHER, True), 0.01)


def test_a_club_does_not_spend_what_is_there_for_visits_nor_a_visit_a_clubs(tmp_path):
    made = spending(tmp_path, rupees_for_visits=2, rupees_a_club=5)
    spend(made, of_a_talk(CLUB), 4.0)
    assert made._purse.sums().of("2027-01-15", visits=VISITS) == 0
    spend(made, of_a_talk(ROOM, True), 2.0)


def test_everybodys_day_counts_a_visit_too(tmp_path):
    made = spending(tmp_path, rupees_a_day=12, rupees_for_typing=10)
    spend(made, of_a_talk(ROOM, True), 1.9)
    with pytest.raises(OutOfMoney):
        spend(made, of_a_talk(CLUB), 0.2)


def test_whether_a_whole_visit_is_left_looks_at_what_is_set_aside_for_the_open_ones(tmp_path):
    made = spending(tmp_path, rupees_for_visits=4)
    assert made.a_visit_is_left([]) and made.a_visit_is_left([ROOM])
    assert not made.a_visit_is_left([ROOM, OTHER])
    spend(made, of_a_talk(ROOM, True), 1.0)
    assert not made.a_visit_is_left([ROOM, OTHER]), "what it has used is no longer aside, and is spent"
    assert made.a_visit_is_left([ROOM]) and made.a_visit_is_left([OTHER])
    spend(made, of_a_talk(ROOM, True), 1.6)
    assert not made.a_visit_is_left([ROOM]), "1.4 are left"


@pytest.mark.parametrize("limits", [{"rupees_a_day": 10 + A_VISIT_TAKES - 0.01}, {"limit": A_VISIT_TAKES - 0.01}])
def test_nor_past_the_day_or_the_whole_ledger(tmp_path, limits):
    assert not spending(tmp_path, **limits).a_visit_is_left([])
