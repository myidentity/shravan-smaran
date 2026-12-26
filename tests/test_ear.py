import pytest

from book import ear
from book.sarvam import Plain

LINES = {
    1: "The prayer in the ashram was over and all the friends sat around him.",
    2: "I said.",
    3: "The wind alone was not at rest that night.",
    4: "It hummed its unbroken prayer around the temple.",
}
STARTS = {1: 0.0, 2: 5.0, 3: 6.0, 4: 10.0}
LAST = 14.0


def score(heard, number, lines=LINES):
    return ear.score(heard, ear.expected(number, lines, STARTS, LAST))


def test_the_right_words_match():
    assert score("The prayer in the ashram was over and all", 1) == 1.0


def test_what_follows_a_short_line_counts():
    assert score("I said. The wind alone was not at", 2) == 1.0


def test_a_cut_one_line_late_does_not_match():
    assert score("I said. The wind alone was", 1) < 0.7
    assert score("It hummed its unbroken prayer around", 3) < 0.7


def test_nothing_heard_does_not_match():
    assert score("", 1) == 0.0


def test_a_small_difference_in_spelling_is_let_through():
    assert score("The prayer in the ashrams was over", 1) == 1.0


def test_a_number_heard_as_digits_is_a_known_miss():
    lines = {**LINES, 2: "At that time I was eight or nine years old."}
    assert ear.is_number_miss("8 9 years", ear.expected(2, lines, STARTS, LAST))
    assert not ear.is_number_miss("The wind alone", ear.expected(3, lines, STARTS, LAST))


def test_the_names_are_given_to_the_ear_in_the_languages_script():
    request = ear.request_for(b"RIFF", "kn", ["ಶ್ಯಾಮ್"])
    assert request["model"] == "saaras:v4"
    assert request["language_code"] == "kn-IN"
    assert request["keyterms"] == ["ಶ್ಯಾಮ್"]


def test_every_odd_line_is_heard():
    assert ear.lines_to_hear(range(252, 262)) == [253, 255, 257, 259, 261]


def test_some_lines_alone_can_be_heard_and_none_that_is_not_there():
    assert ear.lines_to_hear(range(252, 262), [260, 253]) == [253, 260]
    with pytest.raises(Plain, match="262"):
        ear.lines_to_hear(range(252, 262), [260, 262])


def test_what_some_lines_alone_gave_does_not_take_the_place_of_what_all_gave():
    assert ear.kept_as("kn", 1) == "kn.part-1.json" and ear.kept_as("kn", 1, late=True) == "kn.part-1.one-line-late.json"
    assert ear.kept_as("kn", 1, only=[379, 400]) == "kn.part-1.lines-379-400.json"


def test_more_than_three_misses_stop_the_part():
    assert not ear.too_many([1, 2, 3])
    assert ear.too_many([1, 2, 3, 4])


def test_the_same_word_written_another_way_is_found():
    assert ear.score("বট গাছের চারপাশে 108 বার", ["বটগাছের", "চারপাশে", "১০৮", "বার"]) == 1.0  # split; digits
    assert ear.score("কি হয়েছে", ["কী", "হ\u09dfেছে"]) == 1.0  # a short vowel for a long one; one letter or two


def test_another_short_word_is_not_let_through():
    assert ear.score("না", ["মা"]) == 0.0
