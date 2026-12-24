"""The hour at which a club meets: this evening in India, or none."""

import re
from datetime import datetime, timedelta, timezone

from book.sarvam import Plain

INDIA = timezone(timedelta(hours=5, minutes=30))
EVENING_BEGINS = 19

REFUSED = "The hour must be still to come today, from 19:00 to 23:59 in India's time, written like 20:30."


def hour_from(typed, now):
    """"20:30" as a moment of today. The app says "tonight" of it, so any other hour is refused."""
    parts = re.fullmatch(r"([0-9]{2}):([0-5][0-9])", typed)
    if not parts or not EVENING_BEGINS <= int(parts[1]) <= 23:
        raise Plain(REFUSED)
    today = datetime.fromtimestamp(now, INDIA)
    hour = today.replace(hour=int(parts[1]), minute=int(parts[2]), second=0, microsecond=0).timestamp()
    if hour <= now:
        raise Plain(REFUSED)
    return hour


def hour_text(hour):
    """As people say it: "8:30"."""
    when = datetime.fromtimestamp(hour, INDIA)
    return f"{when.hour % 12 or 12}:{when.minute:02}"
