"""When a card comes back: one ladder, counted in calendar days of India."""

from datetime import date, datetime, timedelta

import pytest

from book.day import INDIA
from server.smaran.days import A_DAY, LADDER, TOP, back_in, climbed, in_days, today


def moment(text):
    return datetime.fromisoformat(text).replace(tzinfo=INDIA).timestamp()


def test_whoever_remembers_sees_it_after_3_7_16_and_35_days_and_after_35_from_there_on():
    seen, rung = [], 0
    for _ in range(6):
        seen.append(back_in(rung))
        rung = climbed(rung)
    assert seen == [3, 7, 16, 35, 35, 35] and LADDER == (3, 7, 16, 35) and rung == TOP


@pytest.mark.parametrize(
    ("now", "day"),
    [("2026-12-25T23:59:59", "2026-12-25"), ("2026-12-26T00:00:00", "2026-12-26"), ("2026-12-26T04:59:00", "2026-12-26"),
     ("2026-12-31T23:59:59", "2026-12-31"), ("2027-01-01T00:00:01", "2027-01-01")],
)  # fmt: skip
def test_a_day_turns_at_midnight_in_india(now, day):
    assert today(moment(now)) == day


def test_so_many_days_later_also_over_the_end_of_a_year():
    assert [in_days("2026-12-30", days) for days in (0, 1, 3)] == ["2026-12-30", "2026-12-31", "2027-01-02"]
    assert in_days("2027-02-28", 1) == str(date(2027, 2, 28) + timedelta(days=1))


def test_five_cards_a_day_at_most():
    assert A_DAY == 5
