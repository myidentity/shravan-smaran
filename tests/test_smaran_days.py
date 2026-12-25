"""When a card comes back, and what a press does to it: the clock is the server's, and it is turned by hand."""

from datetime import datetime

import pytest

from server.hour import INDIA
from server.moves import Refused
from server.smaran.cards import Cards
from tests.server_club import MadeClub
from tests.smaran_cards import card_in, set_in

MINUTE, HOUR = 60, 3600


def moment(text):
    return datetime.fromisoformat(text).replace(tzinfo=INDIA).timestamp()


@pytest.fixture
def made(tmp_path, made_night):
    made = MadeClub(tmp_path / "club.db", made_night)
    made.clock.now = moment("2026-12-25 21:40")
    made.cards = Cards(made.store, made_night, made.clock)
    made.anna, made.bina = (made.moves.new_person(made.club, language, "a-page")[0] for language in ("en", "kn"))
    made.card, copies = card_in(made.store.db, set_in(made.store.db, made.anna), (made.anna,))
    made.number = copies[made.anna]
    return made


def one(made):
    [card] = made.cards.shown(made.anna)
    return card


def comes(made):
    """When the card comes back, as people in India would say it."""
    return datetime.fromtimestamp(made.clock.now + one(made)["in_ms"] / 1000, INDIA).strftime("%Y-%m-%d %H:%M")


def test_a_card_is_new_until_got_it_and_then_comes_tomorrow_at_five(made):
    assert (one(made)["state"], one(made)["in_ms"]) == ("new", 0)
    made.cards.got_it(made.anna, made.number)
    assert (one(made)["state"], comes(made)) == ("waiting", "2026-12-26 05:00")
    made.clock.now = moment("2026-12-26 04:59")
    assert (one(made)["state"], one(made)["in_ms"]) == ("waiting", MINUTE * 1000)
    made.clock.now = moment("2026-12-26 05:00")
    assert (one(made)["state"], one(made)["in_ms"]) == ("due", 0)


def test_who_remembers_sees_it_after_3_7_15_and_31_days(made):
    made.cards.got_it(made.anna, made.number)
    made.clock.now = moment("2026-12-26 08:00")
    for back in ("2026-12-29 05:00", "2027-01-05 05:00", "2027-01-20 05:00", "2027-02-20 05:00"):
        made.cards.remembered(made.anna, made.number)
        assert comes(made) == back
        made.clock.now = moment(back)
        assert one(made)["state"] == "due"


def test_who_forgot_sees_it_in_ten_minutes_and_then_from_one_day_again(made):
    made.cards.got_it(made.anna, made.number)
    made.clock.now = moment("2026-12-26 08:00")
    made.cards.remembered(made.anna, made.number)
    made.clock.now = moment("2026-12-29 08:00")
    made.cards.forgot(made.anna, made.number)
    assert comes(made) == "2026-12-29 08:10"
    made.clock.now += 10 * MINUTE
    made.cards.remembered(made.anna, made.number)
    assert comes(made) == "2026-12-30 05:00"
    made.clock.now = moment("2026-12-30 05:00")
    made.cards.remembered(made.anna, made.number)
    assert comes(made) == "2027-01-02 05:00"


@pytest.mark.parametrize(
    "pressed, back",
    [("2026-12-25 23:59", "2026-12-26 05:00"), ("2026-12-26 04:59", "2026-12-26 05:00"), ("2026-12-26 05:00", "2026-12-27 05:00")],
)
def test_the_days_begin_at_five_too(made, pressed, back):
    made.clock.now = moment(pressed)
    made.cards.got_it(made.anna, made.number)
    assert comes(made) == back


def test_a_press_that_is_sent_twice_counts_once(made):
    made.cards.got_it(made.anna, made.number)
    refused(made, "got_it")
    made.clock.now = moment("2026-12-27 09:00")
    refused(made, "got_it")
    made.cards.remembered(made.anna, made.number)
    before = one(made)
    refused(made, "remembered")
    refused(made, "forgot")
    assert one(made) == before


def test_a_new_card_and_one_that_waits_can_be_neither_remembered_nor_forgotten(made):
    refused(made, "remembered")
    refused(made, "forgot")
    assert one(made)["state"] == "new"


def test_nothing_is_lost_when_the_server_stops_between_two_presses(made):
    made.cards.got_it(made.anna, made.number)
    made.clock.now = moment("2026-12-26 08:00")
    made.again()
    made.cards = Cards(made.store, made.night, made.clock)
    made.cards.remembered(made.anna, made.number)
    assert comes(made) == "2026-12-29 05:00"


@pytest.mark.parametrize("card", [None, "x", 1.0, True, -1, 2**63, 2**70, [], {}])
def test_a_card_that_is_no_number_is_refused(made, card):
    for press in (made.cards.got_it, made.cards.remembered, made.cards.forgot):
        with pytest.raises(Refused):
            press(made.anna, card)
    with pytest.raises(Refused):
        made.cards.read_card(made.anna, card, "idea")


def test_nobody_touches_the_card_of_another(made):
    for press in ("got_it", "read_card"):
        refused(made, press, by=made.bina)
    assert one(made)["state"] == "new" and made.cards.shown(made.bina) == []


def test_two_who_hold_the_same_card_have_each_their_own_days(made):
    _, copies = card_in(made.store.db, set_in(made.store.db, made.bina), (made.anna, made.bina), line=6)
    made.cards.got_it(made.bina, copies[made.bina])
    assert [card["state"] for card in made.cards.shown(made.anna)] == ["new", "new"]
    refused(made, "got_it", by=made.anna, number=copies[made.bina])


@pytest.mark.parametrize("place", ["room", "reading", "paused", "asking"])
def test_cards_are_pressed_at_the_door_and_at_the_nights_end_only(made, place):
    made.store.set_place(made.anna, place)
    with pytest.raises(Refused):
        made.cards.cards(made.anna)
    refused(made, "got_it")
    refused(made, "read_card")
    made.store.set_place(made.anna, "ended")
    made.cards.cards(made.anna)
    made.cards.got_it(made.anna, made.number)
    assert one(made)["state"] == "waiting"


def refused(made, press, by=None, number=None):
    more = ("idea",) if press == "read_card" else ()
    with pytest.raises(Refused):
        getattr(made.cards, press)(by or made.anna, number or made.number, *more)
