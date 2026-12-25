"""When a card comes back. A day begins at five in the morning in India, for everybody."""

from datetime import datetime, time, timedelta

from server.hour import INDIA

MORNING = 5  # o'clock
FORGOTTEN = 10 * 60  # seconds until a card that was forgotten comes back
FIRST = 1  # days, after "Got it"


def next_days(days):
    """How many days a remembered card stays away, after `days` the last time: 1, 3, 7, 15, 31, ..."""
    return 2 * days + 1


def morning_in(days, now):
    """Five in the morning, so many days after the day that it is now."""
    today = (datetime.fromtimestamp(now, INDIA) - timedelta(hours=MORNING)).date()
    return datetime.combine(today + timedelta(days=days), time(MORNING), INDIA).timestamp()
