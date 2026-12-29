"""The sound of the second part of The Hungry Stones: where each line starts, how long it lasts, and what the small file says of it."""

import json

import pytest

from book.books import BOOKS
from book.made import made_file, what_is_made
from book.night import times_file

BOOK, NUMBERS, MADE_IN = BOOKS["hungry_stones"], range(10053, 10101), ("en", "kn", "hi")


@pytest.mark.parametrize("language", MADE_IN)
def test_every_line_starts_after_the_one_before_it_and_it_lasts_six_to_ten_minutes(language):
    times = json.loads(times_file(language, 1, BOOK.folder, 2).read_text(encoding="utf-8"))
    starts = list(times["starts"].values())
    assert list(times["starts"]) == [str(number) for number in NUMBERS] and starts[0] == 0
    assert all(one < other for one, other in zip(starts, [*starts[1:], times["seconds"]])) and 6 * 60 <= times["seconds"] <= 10 * 60


def test_the_small_file_says_what_is_there():
    said = json.loads(made_file(2, BOOK).read_text(encoding="utf-8"))
    assert said == what_is_made(night=2, book=BOOK) and said["parts"] == {"1": {"lines": [10053, 10100]}}
    assert [code for code, one in said["languages"].items() if one["parts"]["1"]["sound"]] == list(MADE_IN)
