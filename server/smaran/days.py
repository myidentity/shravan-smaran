"""When a card comes back. A day here is a calendar day in India, from midnight to midnight, for everybody; the store keeps dates and no moments. (The
minutes and rupees of a day turn at five in the morning: `book/day.py`.)"""

from datetime import date, datetime, timedelta

from book.day import INDIA

LADDER = (3, 7, 16, 35)  # days that a card stays away each time it is remembered
TOP = len(LADDER) - 1  # and from here on always the last of them
FORGOTTEN = 1  # tomorrow, and the ladder from its beginning
A_DAY = 5  # cards at most, those of today that were pressed already counted


def today(now):
    """The date in India at this moment, like "2026-12-25"."""
    return str(datetime.fromtimestamp(now, INDIA).date())


def in_days(day, days):
    return str(date.fromisoformat(day) + timedelta(days=days))


def back_in(rung):
    """How many days a card stays away that is remembered on this rung."""
    return LADDER[min(rung, TOP)]


def climbed(rung):
    return min(rung + 1, TOP)
