"""The night as the server serves it and the worker reads it."""

import pytest

from book.reading import Night
from tests.made_night import FIRST, LAST, LINES, SECONDS_A_LINE, UNHEARD


def test_the_part_has_its_first_and_last_line_and_every_start(made_night):
    assert (made_night.first, made_night.last) == (FIRST, LAST)
    starts = made_night.starts("en")
    assert sorted(starts) == list(range(FIRST, LAST + 1))
    assert starts[FIRST + 2] == pytest.approx(2 * SECONDS_A_LINE)


def test_a_language_is_ready_only_with_sound_and_with_the_apps_own_words(made_night):
    assert made_night.ready() == ["en", "kn"]
    assert "hi" in made_night.not_yet(), "it has sound, but the app has no words in it"
    assert "te" in made_night.not_yet(), "it has words of the book, but no sound"


def test_the_lines_up_to_hers_begin_with_the_nights_first_and_hold_none_after(made_night):
    lines = made_night.up_to(FIRST + 1, "en")
    assert list(lines) == list(range(1, FIRST + 2))
    assert not any(LINES["en"][n] in lines.values() for n in range(FIRST + 2, LAST + 1))


def test_a_line_without_text_in_her_language_stands_in_english_and_else_in_marathi(made_night):
    in_kannada = made_night.up_to(FIRST, "kn")
    assert in_kannada[FIRST] == LINES["kn"][FIRST]
    assert in_kannada[UNHEARD["en"]] == LINES["en"][UNHEARD["en"]]
    assert in_kannada[UNHEARD["mr"]] == LINES["mr"][UNHEARD["mr"]]


def test_the_sound_is_where_the_recording_leaves_it(made_night):
    assert made_night.sound("kn").exists()
    assert made_night.sound("te") is None


def test_the_real_night_has_part_two_with_who_is_who():
    night = Night()
    assert (night.first, night.last) == (252, 354)
    assert night.who.startswith('"I" in the lines is Shyam') and "\n" not in night.who
    assert "Bayo" in night.key_terms("en") and "ಬಯೋ" in night.key_terms("kn")
