"""How high a voice is, measured on made-up tones: the check that two voices can be told apart."""

import math
import random
from array import array

import pytest

from book.pitch import APART, apart, pitch_of, too_near
from book.sound import RATE
from tests.test_sound import silence


def buzz(hertz, seconds=1.0, loud=2500, weak_first=False):
    """A tone with the overtones a voice has. `weak_first`: its lowest one nearly gone, as a small loudspeaker or a telephone leaves it."""
    parts = [(1, 0.15 if weak_first else 1.0), (2, 1.0), (3, 0.6), (4, 0.4), (5, 0.3)]
    return array(
        "h",
        (int(loud * sum(share * math.sin(2 * math.pi * hertz * times * i / RATE) for times, share in parts)) for i in range(int(seconds * RATE))),
    )


def rustle(seconds, loud=2500):
    made = random.Random(7)
    return array("h", (int(made.uniform(-loud, loud)) for _ in range(int(seconds * RATE))))


@pytest.mark.parametrize("hertz", [90, 130, 185, 240, 310, 390])
def test_the_pitch_of_a_made_tone_is_the_tones(hertz):
    assert abs(apart(pitch_of(buzz(hertz)), hertz)) < 0.2


@pytest.mark.parametrize("hertz", [110, 220, 330])
def test_a_voice_whose_lowest_tone_is_weak_is_not_taken_for_one_an_octave_away(hertz):
    assert abs(apart(pitch_of(buzz(hertz, weak_first=True)), hertz)) < 0.2


def test_silence_and_what_only_rustles_count_for_nothing():
    mixed = silence(0.5) + rustle(0.8) + buzz(200, 0.6) + silence(0.5) + rustle(0.8)
    assert abs(apart(pitch_of(mixed), 200)) < 0.2


def test_where_nothing_is_voiced_there_is_no_pitch():
    with pytest.raises(ValueError):
        pitch_of(rustle(1.0))


def test_the_middle_one_of_its_heights_is_taken_so_one_shout_does_not_move_it():
    assert abs(apart(pitch_of(buzz(200, 1.5) + buzz(380, 0.4)), 200)) < 0.2


def test_twelve_semitones_are_an_octave():
    assert apart(400, 200) == pytest.approx(12) and apart(200, 400) == pytest.approx(-12) and apart(200, 200) == 0


def test_two_voices_are_told_apart_from_three_semitones_on():
    assert APART == 3
    assert too_near({"teller": 200, "mother": 200 * 2 ** (-3.1 / 12), "shyam": 200 * 2 ** (3.1 / 12)}) == []
    [(one, other, between)] = too_near({"teller": 200, "mother": 200 * 2 ** (-2.9 / 12), "shyam": 200 * 2 ** (3.1 / 12)})
    assert {one, other} == {"teller", "mother"} and between == pytest.approx(2.9)


def test_the_same_voice_given_twice_cannot_be_told_apart():
    pitches = {"teller": pitch_of(buzz(210)), "mother": pitch_of(buzz(210))}
    assert [pair[:2] for pair in too_near(pitches)] == [("teller", "mother")]
