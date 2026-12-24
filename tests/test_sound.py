import math
import subprocess
from array import array

import pytest

from book.sound import GAP_SECONDS, RATE, decode, join, samples_in, to_m4a, trimmed, wav


def tone(seconds, loud=8000):
    return array("h", (int(loud * math.sin(i / 8)) for i in range(int(seconds * RATE))))


def silence(seconds):
    return array("h", bytes(2 * int(seconds * RATE)))


def test_the_silence_before_and_after_a_line_is_cut_but_not_a_pause_inside_it():
    spoken = tone(0.5) + silence(0.4) + tone(0.5)
    cut = trimmed(silence(0.3) + spoken + silence(0.7))
    assert len(spoken) <= len(cut) <= len(spoken) + 0.12 * RATE


def test_a_line_that_is_only_silence_is_refused():
    with pytest.raises(ValueError):
        trimmed(silence(1))


def test_the_starts_are_the_lengths_added_up_with_0_35_seconds_between():
    assert GAP_SECONDS == 0.35
    whole, starts = join([tone(1.0), tone(2.0), tone(0.5)])
    assert starts == pytest.approx([0.0, 1.35, 3.70])
    assert len(whole) / RATE == pytest.approx(4.2)


def test_a_wav_is_read_back_as_it_was_written():
    assert samples_in(wav(tone(0.2))) == tone(0.2)


def test_the_joined_file_keeps_its_places(tmp_path):
    """Made into an m4a and back, a line still begins where its start says."""
    whole, starts = join([tone(1.0), tone(1.0)])
    to_m4a(whole, tmp_path / "part.m4a")
    back = decode(tmp_path / "part.m4a")
    first_loud = next(i for i in range(int(1.1 * RATE), len(back)) if abs(back[i]) > 2000)
    assert first_loud / RATE == pytest.approx(starts[1], abs=0.03)
    kind = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name", "-of", "csv=p=0", tmp_path / "part.m4a"], capture_output=True, text=True)
    assert kind.stdout.strip() == "aac"
