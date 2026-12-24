"""A name that somebody typed, and the hour of a club."""

from datetime import datetime

import pytest

from book.sarvam import Plain
from server.hour import INDIA, hour_from, hour_text
from server.names import clean_name


@pytest.mark.parametrize(
    ("typed", "kept"),
    [
        ("  Meera ", "Meera"),
        ("a" * 41, "a" * 40),
        ("a" * 39 + " bc", "a" * 39),
        ("ರಾಜ್‌ಕುಮಾರ್", "ರಾಜ್‌ಕುಮಾರ್"),  # a joiner inside a Kannada name decides how it is drawn
        ("👩‍🌾", "👩‍🌾"),
        ("7", "7"),
        ("two\nlines\tof it", "two lines of it"),
        ("\u202eoops", "oops"),  # it would turn the text of the whole page round
        ("half a \ud83d letter", "half a letter"),
    ],
)
def test_a_name_is_kept_as_it_is_seen(typed, kept):
    assert clean_name(typed) == kept


@pytest.mark.parametrize("typed", ["", "   ", "\u200d", "\u200b\u200c", "\u2060", "\u3164", "\u2800", "\ufe0f", "\u00a0", "\x00"])
def test_a_name_that_nobody_can_see_is_no_name(typed):
    assert clean_name(typed) == ""


NOW = datetime(2027, 3, 14, 20, 0, tzinfo=INDIA).timestamp()


@pytest.mark.parametrize(("typed", "text"), [("20:30", "8:30"), ("20:01", "8:01"), ("23:59", "11:59")])
def test_an_hour_of_this_evening_is_taken(typed, text):
    hour = hour_from(typed, NOW)
    assert hour_text(hour) == text
    assert hour - NOW == (datetime.fromisoformat(f"2027-03-14 {typed}+05:30").timestamp() - NOW)


@pytest.mark.parametrize("typed", ["20:00", "19:30", "18:59", "24:00", "00:30", "8:30", "20:60", "noon", "", "20:30:00", "२०:३०"])
def test_an_hour_that_is_not_this_evening_or_not_to_come_is_refused(typed):
    with pytest.raises(Plain, match="19:00 to 23:59"):
        hour_from(typed, NOW)


def test_the_evening_begins_at_seven():
    noon = datetime(2027, 3, 14, 12, 0, tzinfo=INDIA).timestamp()
    assert hour_text(hour_from("19:00", noon)) == "7:00"
    with pytest.raises(Plain):
        hour_from("18:59", noon)
