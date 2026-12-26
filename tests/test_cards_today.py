"""Who gets the cards of the night, which of them come today, and what a press does to their days. Alone and in a club."""

import pytest

from book.one_night import OneNight
from server.moves import Refused
from server.smaran.days import A_DAY
from tests.made_night import LAST, LINES
from tests.server_cards import NIGHT, MadeCards, moment

NOTHING = {"finished": False, "next": None, "aloud": True, "cards": []}


@pytest.fixture(params=["alone", "in a club"])
def made(request, tmp_path, made_night):
    return MadeCards(tmp_path, made_night, alone=request.param == "alone")


@pytest.fixture
def finished(made):
    made.finish()
    return made


def stands(made, number):
    """(how far on the ladder, in how many days it comes) of one card."""
    row = made.row(number)
    return row.rung, next(days for days in range(-60, 60) if made.day(days) == row.due)


# Giving


def test_one_line_before_the_end_there_is_no_card_and_no_word_of_one(made):
    made.store.set_numbers(made.her, LAST - 1, LAST - 1)
    made.cards.look(made.her)
    assert made.rows() == [] and made.shown() == NOTHING | {"day": made.today} and made.cards.summary(made.her) == {"has": False, "today": False}


def test_whoever_has_come_to_the_last_line_gets_three_cards_that_are_due_the_same_day(finished):
    rows = finished.rows()
    assert [row.card for row in rows] == NIGHT and len(rows) == 3
    assert {(row.given, row.due, row.rung, row.pressed, row.question) for row in rows} == {("2027-01-15", "2027-01-15", 0, None, None)}
    assert finished.cards.summary(finished.her) == {"has": True, "today": True}


def test_a_second_hearing_gives_nothing_new_also_after_the_cards_have_gone_away(finished):
    for number in finished.numbers():
        finished.cards.remembered(finished.her, number)
    before = finished.rows()
    finished.days_pass(1)
    finished.finish()
    finished.again()
    finished.finish()
    assert finished.rows() == before


def test_a_night_without_cards_gives_nothing_and_says_no_word_of_them(made, monkeypatch):
    monkeypatch.setattr(OneNight, "cards", lambda night: [])
    made.finish()
    made.ask("Who hid the key?")
    made.finish()
    assert made.rows() == [] and made.shown() == NOTHING | {"day": made.today} and made.cards.summary(made.her) == {"has": False, "today": False}


def test_a_card_is_told_whole_and_in_the_language_of_whoever_reads(made):
    other = made.finish(made.somebody("kn"))
    made.finish()
    told, kannada = made.shown()["cards"][0], made.shown(other)["cards"][0]
    number = told.pop("number")
    assert told == {
        "from": "night", "book": "shyamchi_aai", "night": 1, "given": True, "new": True, "drawing": "lamp", "question": "Where did Shyam hide the key?", "title": "A hidden key",
        "points": ["Shyam hid the key under the mat.", "Shyam’s mother saw that the mat had moved."], "quote": LINES["en"][5], "back_in": 3,
        "sounds": {"front": "/card-sound/en/1/front.m4a", "back": None},
    }  # fmt: skip
    assert kannada["title"] == "ಬಚ್ಚಿಟ್ಟ ಕೀಲಿ" and kannada["quote"] == LINES["kn"][5] and kannada["sounds"] == {"front": None, "back": None}
    assert kannada["number"] != number and min(number, kannada["number"]) > 1000, "it tells nothing of the store"
    assert {key: made.shown()[key] for key in ("finished", "next", "aloud")} == {"finished": True, "next": None, "aloud": True}


def test_two_who_hold_the_same_card_have_each_their_own_days(finished):
    other = finished.finish(finished.somebody())
    mine, theirs = finished.numbers()[0], finished.numbers(other)[0]
    finished.cards.remembered(finished.her, mine)
    assert stands(finished, mine) == (1, 3) and stands(finished, theirs) == (0, 0)
    assert finished.row(mine).card == finished.row(theirs).card and theirs in finished.numbers(other)


# The presses


def test_who_remembers_sees_it_again_after_3_7_16_35_and_35_days_and_is_told_so_before(finished):
    number, away = finished.numbers()[0], []
    for _ in range(6):
        card = next(card for card in finished.shown()["cards"] if card["number"] == number)
        finished.cards.remembered(finished.her, number)
        away.append(card["back_in"])
        assert stands(finished, number)[1] == card["back_in"] and finished.row(number).pressed == finished.today
        finished.days_pass(card["back_in"] - 1)
        assert number not in finished.numbers(), "not one day early"
        finished.days_pass(1)
        finished.again()
    assert away == [3, 7, 16, 35, 35, 35] and card["new"] is False


def test_who_forgot_sees_it_tomorrow_and_the_ladder_begins_anew(finished):
    number = finished.numbers()[0]
    for days in (3, 7):
        finished.cards.remembered(finished.her, number)
        finished.days_pass(days)
    finished.cards.forgot(finished.her, number)
    assert stands(finished, number) == (0, 1) and finished.row(number).pressed == finished.today
    finished.days_pass(1)
    assert next(card["back_in"] for card in finished.shown()["cards"] if card["number"] == number) == 3


def test_not_today_moves_all_that_is_due_to_tomorrow_and_counts_as_neither(finished):
    first, *others = finished.numbers()
    finished.cards.remembered(finished.her, first)
    finished.days_pass(3)
    before = {number: (finished.row(number).rung, finished.row(number).pressed) for number in (first, *others)}
    finished.cards.not_today(finished.her)
    assert finished.shown() == {"finished": True, "evening": False, "next": 1, "aloud": True, "day": finished.today, "cards": []}
    assert {number: stands(finished, number)[1] for number in (first, *others)} == dict.fromkeys((first, *others), 1)
    assert {number: (finished.row(number).rung, finished.row(number).pressed) for number in (first, *others)} == before


def test_not_today_leaves_alone_what_is_not_due(finished):
    number = finished.numbers()[0]
    finished.cards.remembered(finished.her, number)
    for _ in range(2):
        finished.cards.not_today(finished.her)
        assert stands(finished, number) == (1, 3)


@pytest.mark.parametrize("press", ["remembered", "forgot"])
def test_a_press_that_is_sent_twice_counts_once(finished, press):
    number = finished.numbers()[0]
    getattr(finished.cards, press)(finished.her, number)
    before = finished.rows()
    for second in ("remembered", "forgot"):
        with pytest.raises(Refused):
            getattr(finished.cards, second)(finished.her, number)
    assert finished.rows() == before


@pytest.mark.parametrize("press", ["remembered", "forgot"])
def test_a_card_that_does_not_come_today_can_be_neither_remembered_nor_forgotten(finished, press):
    number = finished.numbers()[0]
    finished.cards.not_today(finished.her)
    before = finished.rows()
    with pytest.raises(Refused):
        getattr(finished.cards, press)(finished.her, number)
    assert finished.rows() == before


@pytest.mark.parametrize("press", ["remembered", "forgot"])
@pytest.mark.parametrize("number", [None, "1", True, -1, 1.5, 2**53, [1], 7])
def test_a_card_that_is_no_number_of_hers_is_refused(finished, press, number):
    before = finished.rows()
    with pytest.raises(Refused):
        getattr(finished.cards, press)(finished.her, number)
    assert finished.rows() == before


@pytest.mark.parametrize("press", ["remembered", "forgot"])
def test_nobody_touches_the_card_of_another(finished, press):
    other = finished.finish(finished.somebody())
    before = finished.rows()
    with pytest.raises(Refused):
        getattr(finished.cards, press)(other, finished.numbers()[0])
    assert finished.rows() == before


def test_a_number_is_looked_for_among_her_own_cards_only(finished):
    """The wall itself: that a card must come today is looked at after it, and hides here what this alone must hold."""
    other = finished.finish(finished.somebody())
    number = finished.numbers()[0]
    assert finished.cards._held(finished.her, number).number == number
    with pytest.raises(Refused):
        finished.cards._held(other, number)


@pytest.mark.parametrize("place", ["room", "reading", "paused", "asking"])
def test_cards_are_not_pressed_where_the_book_or_a_call_is_open(finished, place):
    number = finished.numbers()[0]
    finished.store.set_place(finished.her, place)
    for press, about in (("cards", ()), ("remembered", (number,)), ("forgot", (number,)), ("not_today", ())):
        with pytest.raises(Refused):
            getattr(finished.cards, press)(finished.her, *about)


@pytest.mark.parametrize("place", ["door", "ended", "text"])
def test_they_are_pressed_from_the_door_the_nights_end_and_the_text(finished, place):
    finished.store.set_place(finished.her, place)
    finished.cards.cards(finished.her)
    finished.cards.remembered(finished.her, finished.numbers()[0])
    finished.cards.not_today(finished.her)


# How many, and in which order


def on_day(made, days, count):
    """So many made-up cards of the night more, that came so many days ago."""
    for _ in range(count):
        made.store.write(
            "INSERT INTO my_cards (number, person, question, given, due) VALUES (abs(random()) % 1000000, ?, ?, ?, ?)",
            made.her, made.ask(f"Question {len(made.rows())}?"), made.day(-30), made.day(days),
        )  # fmt: skip


def test_five_come_in_a_day_at_most_and_there_is_no_sixth_also_after_a_press(finished):
    finished.days_pass(40)
    on_day(finished, -2, 1)
    on_day(finished, -1, 4)
    assert A_DAY == 5 and len(finished.numbers()) == 5
    for left in (4, 3, 2, 1, 0):
        finished.cards.remembered(finished.her, finished.numbers()[0])
        assert len(finished.numbers()) == left
    assert finished.shown()["next"] == 1, "some are left over: they come tomorrow"
    waiting = [row for row in finished.rows() if row.due <= finished.today]
    assert len(waiting) == 3
    with pytest.raises(Refused):
        finished.cards.remembered(finished.her, waiting[0].number)
    assert finished.cards.summary(finished.her) == {"has": True, "today": False}
    finished.days_pass(1)
    assert len(finished.numbers()) == 3


def test_one_that_was_forgotten_counts_for_the_day_too(finished):
    finished.days_pass(40)
    on_day(finished, -2, 5)
    for left in (4, 3):
        finished.cards.forgot(finished.her, finished.numbers()[0])
        assert len(finished.numbers()) == left


def test_the_one_that_has_waited_longest_comes_first_and_on_the_same_day_the_nights_before_her_own(finished):
    finished.days_pass(40)
    finished.store.write("UPDATE my_cards SET due = ?", finished.day(-3))
    finished.store.write("UPDATE my_cards SET due = ? WHERE card = 1", finished.day(-1))
    on_day(finished, -4, 1)
    on_day(finished, -3, 1)
    assert [(card["from"], card["question"][:8]) for card in finished.shown()["cards"]] == [
        ("own", "Question"), ("night", "What did"), ("night", "What was"), ("own", "Question"), ("night", "Where di"),
    ]  # fmt: skip


def test_the_next_one_is_told_in_days_and_not_while_some_are_left(finished):
    first, second, third = finished.numbers()
    finished.cards.remembered(finished.her, first)
    finished.cards.remembered(finished.her, second)
    assert finished.shown()["next"] is None
    finished.cards.remembered(finished.her, third)
    assert finished.shown()["next"] == 3
    finished.days_pass(2)
    assert finished.shown()["next"] == 1
    finished.days_pass(1)
    assert finished.shown()["next"] is None and len(finished.numbers()) == 3


@pytest.mark.parametrize(("pressed", "there", "gone"), [("T23:59:59", "T00:00:00", "T23:59:59"), ("T00:00:00", "T00:00:00", "T23:59:59")])
def test_a_day_turns_at_midnight_in_india(made, pressed, there, gone):
    made.clock.now = moment("2027-01-15" + pressed)
    made.finish()
    number = made.numbers()[0]
    made.cards.forgot(made.her, number)
    made.clock.now = moment("2027-01-15" + gone)
    assert number not in made.numbers()
    made.clock.now = moment("2027-01-16" + there)
    assert number in made.numbers()


def test_nothing_is_lost_when_the_server_stops_between_two_presses(finished):
    first, second, _ = finished.numbers()
    finished.cards.remembered(finished.her, first)
    finished.again()
    assert stands(finished, first) == (1, 3) and first not in finished.numbers()
    finished.cards.forgot(finished.her, second)
    finished.again()
    assert stands(finished, second) == (0, 1) and len(finished.numbers()) == 1


def test_a_card_that_the_book_holds_no_more_is_not_shown(finished, monkeypatch):
    monkeypatch.setattr(type(finished.night), "card", lambda night, number: next((c for c in night.cards() if c.number == number != 3), None))
    assert finished.questions() == ["Where did Shyam hide the key?", "What was the key for?"]
