"""A day as the app counts it: it begins at five in the morning in India. Minutes, rupees and people are counted by it."""

from datetime import datetime, timedelta, timezone

INDIA = timezone(timedelta(hours=5, minutes=30))
BEGINS = timedelta(hours=5)


def day_of(moment):
    """The day that a moment, in seconds since 1970, belongs to, like "2026-12-25"."""
    return str((datetime.fromtimestamp(moment, INDIA) - BEGINS).date())
