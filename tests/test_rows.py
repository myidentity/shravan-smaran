import pytest

from book.rows import Refused, ask_until_good, batches, rows_in


def no_fault(number, text):
    return None


def answers(*texts):
    """A stand-in for the model: gives the texts in turn and remembers which lines it was asked for."""
    texts, asked = list(texts), []

    def ask_for(numbers, faults):
        asked.append((list(numbers), dict(faults)))
        return texts.pop(0)

    ask_for.asked = asked
    return ask_for


def test_batches_of_fourteen():
    assert [(b[0], b[-1]) for b in batches(range(252, 355))][:2] == [(252, 265), (266, 279)]
    assert sum(len(b) for b in batches(range(252, 355))) == 103


def test_rows_are_a_number_a_tab_and_the_text():
    rows, faults = rows_in("7\tseven\n8\t eight \n")
    assert rows == {7: "seven", 8: "eight"} and not faults


def test_a_good_batch_is_asked_once():
    ask = answers("1\ta\n2\tb\n3\tc")
    assert ask_until_good(ask, [1, 2, 3], no_fault) == {1: "a", 2: "b", 3: "c"}
    assert len(ask.asked) == 1


def test_only_the_refused_line_is_asked_again_and_it_is_told_why():
    ask = answers("1\ta\n2\tBAD\n3\tc", "2\tb")
    good = ask_until_good(ask, [1, 2, 3], lambda n, text: "it is bad" if text == "BAD" else None)
    assert good == {1: "a", 2: "b", 3: "c"}
    assert [numbers for numbers, faults in ask.asked] == [[1, 2, 3], [2]]
    assert ask.asked[1][1] == {2: "it is bad"}


def test_a_missing_number_is_asked_again_alone():
    ask = answers("1\ta\n3\tc", "2\tb")
    assert ask_until_good(ask, [1, 2, 3], no_fault) == {1: "a", 2: "b", 3: "c"}
    assert ask.asked[1][0] == [2]


def test_an_extra_number_refuses_the_whole_answer():
    ask = answers("1\ta\n2\tb\n3\tc\n4\td", "1\ta\n2\tb\n3\tc")
    ask_until_good(ask, [1, 2, 3], no_fault)
    assert ask.asked[1][0] == [1, 2, 3]


def test_a_number_given_twice_is_refused():
    ask = answers("1\ta\n2\tb\n2\tc", "2\tb")
    assert ask_until_good(ask, [1, 2], no_fault)[2] == "b"
    assert ask.asked[1][0] == [2]


def test_a_number_that_the_model_wrote_twice_in_one_row_is_not_read_aloud():
    assert rows_in("411\t411\tThe water was lapping.\n412\t412 people came.") == ({411: "The water was lapping.", 412: "412 people came."}, {})


def test_words_outside_the_rows_refuse_the_row_before_them():
    ask = answers("1\ta\nand the rest of it\n2\tb", "1\ta and the rest of it")
    assert ask_until_good(ask, [1, 2], no_fault)[1] == "a and the rest of it"
    assert ask.asked[1][0] == [1]


def test_after_three_more_goes_it_stops_and_names_the_lines():
    ask = answers(*["1\ta\n2\tBAD"] + ["2\tBAD"] * 9)
    with pytest.raises(Refused) as stopped:
        ask_until_good(ask, [1, 2], lambda n, text: "it is bad" if text == "BAD" else None)
    assert len(ask.asked) == 4
    assert stopped.value.faults == {2: "it is bad"}
    assert "2" in str(stopped.value)
