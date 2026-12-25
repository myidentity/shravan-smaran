"""The hour at which a club meets, in India's time: this evening for the command, today to six days on for whoever starts a club on the page; and how it is told."""

import re
from datetime import datetime, timedelta

from book.day import INDIA
from book.sarvam import Plain
from server.moves import Refused

EVENING_BEGINS = 19
DAYS = 7  # today and the six after it
FIRST_HALF_HOUR, LAST_HALF_HOUR = 12, 47  # counted from midnight: 6:00 and 23:30
HALF_AN_HOUR = timedelta(minutes=30)
MEETS_FOR = 3 * 60 * 60.0  # seconds after the hour in which "We are meeting now." stands; after them no day is set

REFUSED = "The hour must be still to come today, from 19:00 to 23:59 in India's time, written like 20:30."


def hour_from(typed, now):
    """"20:30" as a moment of today, for the command."""
    parts = re.fullmatch(r"([0-9]{2}):([0-5][0-9])", typed)
    if not parts or not EVENING_BEGINS <= int(parts[1]) <= 23:
        raise Plain(REFUSED)
    today = datetime.fromtimestamp(now, INDIA)
    hour = today.replace(hour=int(parts[1]), minute=int(parts[2]), second=0, microsecond=0).timestamp()
    if hour <= now:
        raise Plain(REFUSED)
    return hour


def hour_on(days, half_hour, now):
    """The moment of a page's choice: so many days from today, at so many half hours after midnight. Refused if it is none of those that can be chosen, or over."""
    if type(days) is not int or type(half_hour) is not int or not (0 <= days < DAYS and FIRST_HALF_HOUR <= half_hour <= LAST_HALF_HOUR):
        raise Refused("no hour that can be chosen")
    midnight = datetime.fromtimestamp(now, INDIA).replace(hour=0, minute=0, second=0, microsecond=0)
    hour = (midnight + timedelta(days=days) + half_hour * HALF_AN_HOUR).timestamp()
    if hour <= now:
        raise Refused("over")
    return hour


def in_india(now):
    """What a page needs to offer the days and half hours: which day of the week it is there, 0 for Monday, and how many half hours of it are over."""
    moment = datetime.fromtimestamp(now, INDIA)
    return {"weekday": moment.weekday(), "half_hours": moment.hour * 2 + moment.minute // 30}


def hour_told(hour, now):
    """What a page is told of it, or None if no day is set or its evening is over. The page says it in its own words: `MESSAGES.md`, `club.hour`."""
    if hour is None or now >= hour + MEETS_FOR:
        return None
    when, today = datetime.fromtimestamp(hour, INDIA), datetime.fromtimestamp(now, INDIA)
    meets = now >= hour
    return {
        "meeting": meets,
        "days": max(0, (when.date() - today.date()).days),
        "weekday": when.weekday(),
        "of_day": when.hour,
        "minute": when.minute,
        "left_ms": round((hour + MEETS_FOR - now if meets else hour - now) * 1000),
    }
