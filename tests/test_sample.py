import json

from book.books import FIRST
from book.night import times_file
from book.sample import LANGUAGES_IN_IT, SAMPLE, SAMPLES
from book.sound import GAP_SECONDS, RATE, decode


def test_a_fresh_copy_can_be_heard():
    assert SAMPLE.stat().st_size < 1_000_000
    assert 10 < len(decode(SAMPLE)) / RATE < 90


def test_it_lasts_as_long_as_its_lines_do_in_the_part_itself():
    """A line of it that is said anew lasts longer or shorter: then the sample is to be made again."""
    _, lines = SAMPLES[FIRST.key, 1]
    starts = [json.loads(times_file(language, 2).read_text(encoding="utf-8"))["starts"] for language in LANGUAGES_IN_IT]
    seconds = sum(there[str(lines[-1] + 1)] - there[str(lines[0])] for there in starts) - GAP_SECONDS
    assert 0 <= len(decode(SAMPLE)) / RATE - seconds < 1024 / RATE + 0.002, "the last piece of an .m4a is filled up with silence: 1024 samples are one"
