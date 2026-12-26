"""The cards of two nights: each night's three on the day it is finished, all of them, also where others are due; and nothing of Night One's is touched by Night Two."""

import pytest

from server.moves import Refused
from tests.made_night import CALLED, LAST, LINES_OF_TWO, TWO_FIRST, TWO_LAST, night_in
from tests.server_cards import NIGHT, OF_TWO, MadeCards
from tests.test_cards_today import on_day

A_DAY = 5  # cards that come back


@pytest.fixture(params=["alone", "in a club"])
def made(request, tmp_path, made_night):
    return MadeCards(tmp_path, made_night, alone=request.param == "alone")


@pytest.fixture
def finished(made):
    """Night One is behind her, and nothing of its cards was pressed yet."""
    made.finish()
    return made


def cards_in(made, person=None):
    """The numbers in the book's files, in the order in which her page is told them."""
    return [made.row(card["number"]).card for card in made.shown(person)["cards"]]


def of_one(made, person=None):
    """All that the store and the page hold of Night One's cards."""
    rows = [(row.number, row.card, row.given, row.due, row.rung, row.pressed) for row in made.rows(person) if row.card in NIGHT]
    return rows, made.cards.kept(person or made.her, 1)


# Giving


def test_a_nights_three_are_given_on_the_day_it_is_finished_also_to_who_has_cards_already(finished):
    finished.days_pass(4)
    finished.comes_to(TWO_LAST - 1)
    assert [row.card for row in finished.rows()] == NIGHT, "one line before its end nothing of it"
    finished.comes_to(TWO_LAST)
    assert [(row.card, row.given, row.due, row.rung, row.pressed) for row in finished.rows()][3:] == [(card, "2027-01-19", "2027-01-19", 0, None) for card in OF_TWO]


def test_only_once_whoever_hears_it_again_or_comes_back(finished):
    finished.finish_two()
    before = finished.rows()
    assert len(before) == 6
    for _ in range(2):
        finished.days_pass(1)
        finished.again()
        finished.store.set_place_in_book(finished.her, TWO_FIRST)
        finished.finish_two()
        finished.cards.look(finished.her)
        assert finished.rows() == before


def test_at_night_ones_end_nothing_of_night_two_is_given_or_said(finished):
    for line in (LAST, TWO_FIRST, TWO_LAST - 1):
        finished.comes_to(line)
        finished.cards.look(finished.her)
        assert [row.card for row in finished.rows()] == NIGHT == cards_in(finished)
        assert {card["night"] for card in finished.shown()["cards"]} == {1} and all(LINES_OF_TWO["en"][n] not in repr(finished.shown()) for n in LINES_OF_TWO["en"])


def test_whoever_was_not_looked_at_when_they_finished_is_given_both_at_the_next_look(made):
    """The server stopped in between, or she has come to the end of both in her club's room."""
    made.store.set_numbers(made.her, TWO_LAST, TWO_LAST)
    made.cards.look(made.her)
    assert cards_in(made) == [*NIGHT, *OF_TWO]


def test_where_night_two_is_not_here_its_last_line_gives_nothing(tmp_path):
    made = MadeCards(tmp_path, night_in(tmp_path / "book", nights=1))
    made.finish_two()
    assert cards_in(made) == NIGHT and {card["night"] for card in made.shown()["cards"]} == {1}
    with pytest.raises(Refused):
        made.cards.kept(made.her, 2)


def test_an_evening_gives_night_ones_cards_alone_and_the_end_of_two_gives_its_own(made):
    made.cards.evening_is_over(made.her)
    assert cards_in(made) == NIGHT and made.shown()["evening"] is True
    made.finish()
    assert len(made.rows()) == 3 and made.shown()["evening"] is False
    made.comes_to(TWO_FIRST)
    assert made.shown()["evening"] is False, "she has come to Night One's last line, wherever she is now"
    made.finish_two()
    assert cards_in(made) == [*NIGHT, *OF_TWO] and made.shown()["evening"] is False


# Which come today


def test_who_hears_both_nights_in_one_evening_gets_all_six(finished):
    finished.finish_two()
    told = finished.shown()["cards"]
    assert cards_in(finished) == [1, 3, 4, 11, 12, 13] and len(told) == 6
    assert [(card["night"], card["given"], card["new"]) for card in told] == [(1, True, True)] * 3 + [(2, True, True)] * 3
    for left in (5, 4, 3, 2, 1, 0):
        finished.cards.remembered(finished.her, finished.numbers()[0])
        assert len(finished.numbers()) == left


def test_who_pressed_night_ones_three_before_the_other_night_gets_all_of_its_too(finished):
    for number in finished.numbers():
        finished.cards.forgot(finished.her, number)
    assert finished.shown()["cards"] == []
    finished.finish_two()
    assert cards_in(finished) == OF_TWO


@pytest.mark.parametrize("waiting", [1, 5, 9])
def test_no_older_card_stands_before_a_finished_nights_own_and_none_of_them_is_missing(finished, waiting):
    finished.cards.not_today(finished.her)
    finished.days_pass(40)
    on_day(finished, -3, waiting)
    finished.finish_two()
    told = finished.shown()["cards"]
    assert cards_in(finished)[:3] == OF_TWO and [card.get("given", False) for card in told] == [True] * 3 + [False] * min(A_DAY, waiting + 3)


def test_a_press_on_a_card_on_the_day_it_was_given_is_not_one_of_the_five(finished):
    """And each on one that comes back is."""
    finished.cards.not_today(finished.her)
    finished.days_pass(40)
    on_day(finished, -3, 9)
    finished.finish_two()
    for number in finished.numbers()[:3]:
        finished.cards.remembered(finished.her, number)
    assert len(finished.numbers()) == 5
    for left in (4, 3, 2, 1, 0):
        finished.cards.remembered(finished.her, finished.numbers()[0])
        assert len(finished.numbers()) == left
    finished.days_pass(1)
    assert len(finished.numbers()) == 5, "what is left over comes tomorrow"


def test_the_day_after_a_nights_cards_are_among_the_five(finished):
    finished.finish_two()
    finished.cards.not_today(finished.her)
    finished.days_pass(1)
    assert cards_in(finished) == [1, 3, 4, 11, 12] and {card["given"] for card in finished.shown()["cards"]} == {False}
    finished.cards.forgot(finished.her, finished.numbers()[0])
    assert len(finished.numbers()) == 4


def test_what_she_asked_is_never_given_today_also_when_its_row_was_written_today(finished):
    finished.days_pass(3)
    asked_before = finished.ask("Where is the key?")
    finished.days_pass(2)
    finished.cards.look(finished.her)
    row = next(row for row in finished.rows() if row.question == asked_before)
    assert row.given == finished.today and row.due < finished.today
    on_day(finished, 0, 4)
    assert [card for card in finished.shown()["cards"] if card["from"] == "own" and "given" in card] == []
    assert len(finished.numbers()) == 5 and row.number in finished.numbers()
    finished.cards.remembered(finished.her, row.number)
    assert len(finished.numbers()) == 4, "it is one of the five"


# What she asked inside Night Two


def test_what_was_asked_inside_night_two_comes_the_next_day_whether_it_is_finished_or_not(finished):
    for number in finished.numbers():
        finished.cards.remembered(finished.her, number)
    finished.days_pass(1)
    finished.comes_to(16)
    finished.ask("What did the lamp do?", answer="It turned red.", line=16, at=16)
    finished.cards.look(finished.her)
    assert finished.shown()["cards"] == [] and finished.shown()["next"] == 1
    finished.days_pass(1)
    (card,) = finished.shown()["cards"]
    assert (card["question"], card["quote"], card["asked"]["days"]) == ("What did the lamp do?", LINES_OF_TWO["en"][16], 1)


# Night Two changes nothing of Night One


def test_neither_beginning_nor_finishing_two_changes_a_card_of_one(finished):
    first, second, third = finished.numbers()
    finished.cards.remembered(finished.her, first)
    finished.cards.forgot(finished.her, second)
    finished.days_pass(1)
    finished.cards.remembered(finished.her, second)
    before = of_one(finished)
    for line in (TWO_FIRST, 16, TWO_LAST):
        finished.comes_to(line)
        assert of_one(finished) == before, line
    for number in finished.numbers()[:3]:
        finished.cards.remembered(finished.her, number)
    finished.days_pass(1)
    assert of_one(finished) == before and third in finished.numbers()


# What she kept, of each night


def test_every_night_that_she_has_finished_has_what_she_kept_with_what_it_is_called(finished):
    one = finished.cards.kept(finished.her, 1)
    assert [card["number"] for card in one["cards"]] == NIGHT and one["called"] is None and one["night"] == 1
    finished.finish_two()
    assert finished.cards.kept(finished.her, 1) == one
    two = finished.cards.kept(finished.her, 2)
    assert two == {
        "book": "shyamchi_aai", "night": 2, "called": CALLED["en"], "name": one["name"],
        "cards": [
            {"number": 11, "title": "Out at dusk", "quote": LINES_OF_TWO["en"][15], "drawing": "path"}, {"number": 12, "title": "Red, then dark", "quote": LINES_OF_TWO["en"][16], "drawing": "lamp"},
            {"number": 13, "title": "In her arms", "quote": LINES_OF_TWO["en"][18], "drawing": "hands"},
        ],
    }  # fmt: skip


def test_in_her_language(made):
    other = made.somebody("kn")
    made.comes_to(TWO_LAST, other)
    two = made.cards.kept(other, 2)
    assert two["called"] == CALLED["kn"] and two["cards"][0]["quote"] == LINES_OF_TWO["kn"][15]


@pytest.mark.parametrize("line", [LAST, TWO_FIRST, TWO_LAST - 1])
@pytest.mark.parametrize("night", [2, 3, 0, -1, "2", True, 2.0, None, [2]])
def test_nobody_is_told_a_card_of_a_night_that_she_has_not_finished(finished, line, night):
    finished.comes_to(line)
    with pytest.raises(Refused):
        finished.cards.kept(finished.her, night)


@pytest.mark.parametrize("press", ["remembered", "forgot"])
def test_a_card_of_two_that_somebody_else_holds_is_pressed_by_nobody_who_has_not_finished_it(finished, press):
    other = finished.finish_two(finished.somebody())
    before = finished.rows(other)
    for row in before:
        for number in (row.number, row.card):
            with pytest.raises(Refused):
                getattr(finished.cards, press)(finished.her, number)
    assert finished.rows(other) == before
