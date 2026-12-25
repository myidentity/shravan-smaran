"""When a club meets: what can be chosen, and what a page is told of it as the time goes by."""

from datetime import datetime

import pytest

from book.day import INDIA
from server.hour import hour_on, hour_told, in_india
from server.moves import Refused


def at(text):
    return datetime.fromisoformat(text).replace(tzinfo=INDIA).timestamp()


FRIDAY = at("2026-12-25T21:10")


@pytest.mark.parametrize(
    ("days", "half_hour", "moment"),
    [(0, 43, "2026-12-25T21:30"), (2, 40, "2026-12-27T20:00"), (6, 47, "2026-12-31T23:30"), (1, 12, "2026-12-26T06:00")],
)
def test_today_to_six_days_on_each_half_hour_from_six_to_half_past_eleven(days, half_hour, moment):
    assert hour_on(days, half_hour, FRIDAY) == at(moment)


@pytest.mark.parametrize("wrong", [(0, 42), (0, 12), (7, 40), (-1, 40), (1, 11), (1, 48), (1.0, 40), (True, 40), ("1", 40), (None, None)])
def test_what_is_over_or_cannot_be_chosen_is_refused(wrong):
    with pytest.raises(Refused):
        hour_on(*wrong, FRIDAY)


def test_a_page_is_told_the_day_as_it_is_in_india_now():
    sunday = at("2026-12-27T20:00")
    told = [hour_told(sunday, at(f"2026-12-{day}T21:10")) for day in (25, 26)] + [hour_told(sunday, at("2026-12-27T00:05"))]
    assert [(one["days"], one["weekday"], one["of_day"], one["minute"], one["meeting"]) for one in told] == [(2, 6, 20, 0, False), (1, 6, 20, 0, False), (0, 6, 20, 0, False)]
    assert told[2]["left_ms"] == (20 * 60 - 5) * 60 * 1000


@pytest.mark.parametrize(("moment", "meeting"), [("2026-12-27T19:59", False), ("2026-12-27T20:00", True), ("2026-12-27T22:59", True), ("2026-12-27T23:00", None)])
def test_for_three_hours_they_are_meeting_and_then_no_day_is_set(moment, meeting):
    told = hour_told(at("2026-12-27T20:00"), at(moment))
    assert (told and told["meeting"]) is meeting


def test_an_evening_that_goes_past_midnight_is_still_todays():
    told = hour_told(at("2026-12-27T23:30"), at("2026-12-28T01:00"))
    assert told["meeting"] and told["days"] == 0


def test_without_an_hour_there_is_nothing_to_tell():
    assert hour_told(None, FRIDAY) is None


def test_the_half_hours_that_are_over_in_india_whatever_the_phone_says():
    assert in_india(FRIDAY) == {"weekday": 4, "half_hours": 42}
