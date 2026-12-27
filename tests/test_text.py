import json

import pytest

from book import text
from book.ledger import Ledger
from book.names import Name
from book.night import lines_in
from book.prompts import WORDS_FOR_ENGLISH
from book.rows import Refused
from book.sarvam import Plain
from tests.stand_in import StandIn, never_called, refused, written

MARATHI = {n: f"ओळ {n} आहे." for n in range(1, 31)}
ENGLISH = {n: f"This is line {n}." for n in range(1, 31)}
NAMES = [Name({"mr": "बयो", "en": "Bayo", "kn": "ಬಯೊ"}, stands_as=("बयो",))]


def book(tmp_path, answers, english=None, names=NAMES, limit=5, marathi=MARATHI, **more):
    client = StandIn(answers)
    made = text.Maker(
        client=client,
        ledger=Ledger(tmp_path / "ledger.jsonl", limit),
        marathi=marathi,
        english=english or {},
        names=names,
        work=tmp_path / "work",
        sleep=lambda seconds: None,
        **more,
    )
    return made, client


def rows(lines):
    return "\n".join(f"{n}\t{line}" for n, line in lines.items())


def said(request):
    return "\n".join(message["content"] for message in request["messages"])


FOUR = [1, 2, 3, 4]


def test_the_english_is_made_with_thinking_and_told_how_the_rows_begin(tmp_path):
    maker, client = book(tmp_path, [written(rows({n: ENGLISH[n] for n in FOUR})), written("OK")])
    batch = maker.batch("en", FOUR)
    assert batch["lines"] == {n: ENGLISH[n] for n in FOUR}
    first = client.calls[0]
    assert first["model"] == "sarvam-105b"
    assert first["reasoning_effort"] is not None
    assert "`1<tab>`" in said(first) and "`4<tab>`" in said(first)
    assert "1\tओळ 1 आहे." in said(first)


def test_another_language_is_made_from_the_marathi_and_the_english_without_thinking(tmp_path):
    kannada = {n: f"ಇದು ಸಾಲು {n}." for n in FOUR}
    maker, client = book(tmp_path, [written(rows(kannada)), written("OK")], english=ENGLISH)
    assert maker.batch("kn", FOUR)["lines"] == kannada
    first, second = client.calls
    assert first["reasoning_effort"] is None
    assert MARATHI[2] in said(first) and ENGLISH[2] in said(first)
    assert second["reasoning_effort"] is not None
    assert all(line[2] in said(second) for line in (MARATHI, ENGLISH, kannada))


def test_the_lines_around_are_given_for_the_english_only(tmp_path):
    """Asked for one line of another language, the model went on and translated the lines around it too."""
    maker, client = book(tmp_path, [written("5\tThis is line 5."), written("OK")])
    maker.batch("en", [5])
    assert MARATHI[6] in said(client.calls[0])
    maker, client = book(tmp_path / "b", [written("5\tಇದು ಸಾಲು ಐದು."), written("OK")], english=ENGLISH)
    maker.batch("kn", [5])
    assert MARATHI[6] not in said(client.calls[0])


def test_the_names_of_the_batch_and_only_those_are_given(tmp_path):
    marathi = {**MARATHI, 3: "बयो आली."}
    english = {1: "This is line 1.", 3: "Bayo came."}
    maker, client = book(tmp_path, [written(rows({1: english[1]})), written("OK")], marathi=marathi)
    maker.batch("en", [1])
    assert "Bayo" not in said(client.calls[0])
    maker, client = book(tmp_path / "b", [written(rows({3: english[3]})), written("OK")], marathi=marathi)
    maker.batch("en", [3])
    assert "Bayo" in said(client.calls[0])


def test_the_word_list_is_for_english_only_and_only_the_words_of_the_batch_are_given(tmp_path):
    """Given to another language, such a list leaks into its lines."""
    marathi = {**MARATHI, 3: "तिने व्रत घेतले."}
    kannada = {3: "ಅವಳು ವ್ರತ ಕೈಗೊಂಡಳು."}
    maker, client = book(tmp_path, [written("3\tShe took a vow."), written("OK")], marathi=marathi)
    maker.batch("en", [3])
    assert all("व्रत = " in said(call) and "प्रदक्षिणा = " not in said(call) for call in client.calls)
    maker, client = book(tmp_path / "b", [written(rows(kannada)), written("OK")], marathi=marathi, english=ENGLISH)
    maker.batch("kn", [3])
    assert all("व्रत = " not in said(call) for call in client.calls)


def test_every_word_of_the_word_list_stands_in_the_book_and_those_of_night_two_not_in_night_one():
    """A word that is spelled otherwise than in the lines would be given to nobody; one of Night Two in a line of Night One would mean something else there."""
    words = list(WORDS_FOR_ENGLISH)
    of_two = words[words.index("अक्का") :]
    one, two = ("\n".join(lines_in("mr", night=night).values()) for night in (1, 2))
    assert [word for word in of_two if word not in two or word in one] == []
    assert [word for word in words[: -len(of_two)] if word not in one] == []


def test_every_language_is_told_who_and_what_there_is_in_the_night_it_is_given(tmp_path):
    """Kannada has a word for a father's sister and another for a mother's: "aunt" alone gave four words for one woman."""
    for night, stands in ((1, False), (2, True)):
        client = StandIn([written("1\tಇದು ಸಾಲು ಒಂದು."), written("OK")])
        ledger = Ledger(tmp_path / "ledger.jsonl", 5)
        maker = text.Maker(client, ledger, MARATHI, ENGLISH, NAMES, tmp_path / str(night), lambda seconds: None, night=night)
        maker.batch("kn", [1])
        assert [("his father's sister" in said(call)) for call in client.calls] == [stands, stands]


def test_the_second_read_changes_only_the_lines_it_names_and_they_are_kept_as_they_were(tmp_path):
    maker, client = book(tmp_path, [written(rows({n: ENGLISH[n] for n in FOUR})), written("3\tIt is line three.")])
    batch = maker.batch("en", FOUR)
    assert batch["lines"][3] == "It is line three."
    assert batch["lines"][2] == ENGLISH[2]
    assert batch["changed"] == {3: [ENGLISH[3], "It is line three."]}


def test_a_line_the_second_read_gives_back_the_same_is_not_a_change(tmp_path):
    maker, client = book(tmp_path, [written(rows({n: ENGLISH[n] for n in FOUR})), written(rows({n: ENGLISH[n] for n in FOUR}))])
    assert maker.batch("en", FOUR)["changed"] == {}


def test_a_batch_that_slipped_by_one_is_made_again_whole(tmp_path):
    """Every number is there and every line is good English, but each carries the line before."""
    slipped = {1: "The title.", 2: ENGLISH[1], 3: ENGLISH[2], 4: ENGLISH[3]}
    right = {n: ENGLISH[n] for n in FOUR}
    maker, client = book(
        tmp_path, [written(rows(slipped)), written(rows({n: right[n] for n in (2, 3, 4)})), written(rows(right)), written("OK")]
    )
    batch = maker.batch("en", FOUR)
    assert batch["lines"] == right
    assert batch["changed"] == {}
    assert batch["slipped"] == 1
    assert len(client.calls) == 4


def test_a_batch_that_goes_on_slipping_stops_the_language(tmp_path):
    right = {n: ENGLISH[n] for n in FOUR}
    slipped = {n: "Something else." for n in FOUR}
    maker, client = book(tmp_path, [written(rows(slipped)), written(rows(right))] * 9)
    with pytest.raises(Plain, match="slipped"):
        maker.batch("en", FOUR)
    assert len(client.calls) == 2 * 4


def test_a_bad_line_of_the_second_read_is_asked_again_then_the_first_text_stands_and_is_named(tmp_path):
    right = {n: ENGLISH[n] for n in FOUR}
    maker, client = book(tmp_path, [written(rows(right))] + [written("2\tयह")] * 4)
    batch = maker.batch("en", FOUR)
    assert batch["lines"] == right
    assert list(batch["doubted"]) == [2]


def test_a_refused_line_alone_is_asked_again(tmp_path):
    first = {1: ENGLISH[1], 2: "ओळ", 3: ENGLISH[3], 4: ENGLISH[4]}
    maker, client = book(tmp_path, [written(rows(first)), written(rows({2: ENGLISH[2]})), written("OK")])
    assert maker.batch("en", FOUR)["lines"][2] == ENGLISH[2]
    assert "2\tओळ 2" in said(client.calls[1]) and "3\tओळ 3" not in said(client.calls[1])


def test_an_answer_cut_off_at_the_token_limit_is_not_used_and_is_asked_for_in_halves(tmp_path):
    """Eleven lines whose first text was cut off were cut off again four times of four when they were asked for as before."""
    right = {n: ENGLISH[n] for n in FOUR}
    one, other = ({n: ENGLISH[n] for n in half} for half in (FOUR[:2], FOUR[2:]))
    maker, client = book(tmp_path, [written(rows(right), finish="length"), written(rows(one)), written(rows(other)), written("OK")])
    assert maker.batch("en", FOUR)["lines"] == right
    assert len(client.calls) == 4 and "3\tओळ 3" not in said(client.calls[1]) and "2\tओळ 2" not in said(client.calls[2])
    assert "`1<tab>`" in said(client.calls[1]) and "`2<tab>`" in said(client.calls[1]) and "`4<tab>`" not in said(client.calls[1])


def test_a_half_that_is_cut_off_too_is_halved_and_one_line_alone_is_asked_for_again(tmp_path):
    answers = [written("", finish="length"), written("", finish="length"), written(rows({1: ENGLISH[1]})), written("", finish="length"), written(rows({3: ENGLISH[3], 4: ENGLISH[4]})), written(rows({2: ENGLISH[2]})), written("OK")]
    maker, client = book(tmp_path, answers)
    assert maker.batch("en", FOUR)["lines"] == {n: ENGLISH[n] for n in FOUR} and len(client.calls) == 7
    assert "2\tओळ 2" in said(client.calls[5]) and "3\tओळ 3" not in said(client.calls[5])


def test_so_many_lines_at_a_time_are_asked_for_from_the_start(tmp_path):
    """Three lines of a hard page took the model 14,000 tokens of thinking: eleven of them were never answered."""
    right = {n: ENGLISH[n] for n in FOUR}
    three, one = {n: right[n] for n in FOUR[:3]}, {4: right[4]}
    maker, client = book(tmp_path, [written(rows(three)), written(rows(one)), written("2\tIt is line two."), written("OK")], at_a_time=3)
    assert maker.batch("en", FOUR)["lines"] == {**right, 2: "It is line two."} and len(client.calls) == 4
    first, last, read, read_last = map(said, client.calls)
    assert "3\tओळ 3" in first and "4\tओळ 4" not in first and "4\tओळ 4" in last and "3\tओळ 3" not in last
    assert "3\tThis is line 3." in read and "4\tThis is line 4." not in read and "4\tThis is line 4." in read_last
    assert text.Maker(None, None, {}, {}, [], tmp_path).at_a_time is None and text._arguments(["--lang", "en", "--part", "1", "--at-a-time", "3"]).at_a_time == 3


def test_a_first_text_whose_second_read_fails_is_kept_and_not_paid_for_again(tmp_path):
    """Eleven lines were there after seven requests, and were lost when the money ended at their second read."""
    right = {n: ENGLISH[n] for n in FOUR}
    maker, _ = book(tmp_path, [written(rows(right)), *[written("", finish="length")] * 20])
    with pytest.raises(Plain, match="no usable answer"):
        maker.batch("en", FOUR)
    again, client = book(tmp_path, [written("2\tIt is line two."), written("OK")])
    assert again.batch("en", FOUR)["lines"] == {**right, 2: "It is line two."} and len(client.calls) == 1, "the second read alone"
    assert [path.name for path in (tmp_path / "work" / "en").iterdir()] == ["001-004.json"], "and then it is needed no more"
    other, client = book(tmp_path, [written(rows(right)), written("OK")], marathi={**MARATHI, 2: "दुसरी ओळ."})
    (tmp_path / "work" / "en" / "001-004.first.json").write_text(json.dumps({"lines": {"1": "x"}, "made_from": "other lines"}), encoding="utf-8")
    assert other.batch("en", FOUR)["lines"] == right and len(client.calls) == 2, "one that was made from other lines is not taken"


def test_a_batch_that_is_made_is_not_paid_for_again(tmp_path):
    right = {n: ENGLISH[n] for n in FOUR}
    maker, client = book(tmp_path, [written(rows(right)), written("OK")])
    first = maker.batch("en", FOUR)
    again, client = book(tmp_path, [])
    assert again.batch("en", FOUR) == first
    assert client.calls == []


def test_a_batch_is_made_again_when_the_english_under_it_changed(tmp_path):
    kannada = {n: f"ಇದು ಸಾಲು {n}." for n in FOUR}
    maker, client = book(tmp_path, [written(rows(kannada)), written("OK")], english=ENGLISH)
    maker.batch("kn", FOUR)
    changed = {**ENGLISH, 2: "Another line."}
    maker, client = book(tmp_path, [written(rows(kannada)), written("OK")], english=changed)
    maker.batch("kn", FOUR)
    assert len(client.calls) == 2


def test_the_cost_of_every_answer_goes_into_the_ledger(tmp_path):
    right = {n: ENGLISH[n] for n in FOUR}
    maker, client = book(tmp_path, [written(rows(right), tokens_in=1000, tokens_out=400), written("OK", 1000, 400)])
    maker.batch("en", FOUR)
    assert maker.ledger.spent() == pytest.approx(0.04)


def test_it_stops_when_the_money_limit_is_reached_and_says_so(tmp_path):
    maker, client = book(tmp_path, [written("x")], limit=0.0001)
    with pytest.raises(Plain, match="limit"):
        maker.batch("en", FOUR)
    assert client.calls == []


def test_without_yes_nothing_is_sent_and_the_count_and_cost_are_shown(tmp_path, capsys):
    code = text.main(["--lang", "en", "--part", "2"], env={}, make_client=never_called, data=tmp_path)
    shown = capsys.readouterr()
    assert code == 0
    assert "103 lines" in shown.err and "Rs " in shown.err and "Nothing was sent" in shown.err


@pytest.mark.parametrize(
    ("more", "says", "cost"),
    [([], "103 lines in 8 batches", "3.1200"), (["--anew", "300", "340"], "2 lines in 1 batches", "0.3900"), (["--doubt", "300", "301", "340"], "3 lines in 2 batches", "0.7800")],
)
def test_the_cost_that_is_shown_is_that_of_the_lines_that_are_asked_for(tmp_path, capsys, more, says, cost):
    """And the ledger is asked for no more: with the cost of a whole part before it, a run for six lines was refused at its limit."""
    assert text.main(["--lang", "en", "--part", "2", *more], env={}, make_client=never_called, data=tmp_path) == 0
    shown = capsys.readouterr().err
    assert says in shown and f"about Rs {cost}" in shown


@pytest.mark.parametrize(("which", "night", "first"), [(["--part", "2"], 1, 252), (["--night", "2", "--part", "1"], 2, 355)])
def test_the_command_makes_the_night_it_is_told_and_writes_no_other(tmp_path, monkeypatch, which, night, first):
    given, wrote = [], []

    class Seen:
        def __init__(self, client, ledger, marathi, english, names, work, night, book, at_a_time):
            given.append((min(marathi), work.name, night))

        def batch(self, language, numbers):
            given.append(numbers[0])
            return {"lines": {}, "changed": {}, "doubted": {}, "slipped": 0}

    monkeypatch.setattr(text, "Maker", Seen)
    monkeypatch.setattr(text, "write_part", lambda language, part, made, night, book: wrote.append(("text", night)))
    monkeypatch.setattr(text.made, "refresh", lambda night, book: wrote.append(("made", night)))
    assert text.main(["--lang", "en", *which, "--yes"], env={}, make_client=lambda env: None, data=tmp_path) == 0
    assert given[0] == (355 if night == 2 else 1, f"night-0{night}", night) and min(given[1:]) == first
    assert wrote == [("text", night), ("made", night)]


def test_doubted_lines_are_read_again_alone_and_the_first_text_is_still_remembered(tmp_path):
    right = {n: ENGLISH[n] for n in FOUR}
    maker, client = book(tmp_path, [written(rows(right)), written("3\tIt is line three.")])
    maker.batch("en", FOUR)
    again, client = book(tmp_path, [written("3\tIt is the third line.")])
    batch = again.read_again("en", FOUR, [2, 3])
    assert batch["lines"] == {**right, 3: "It is the third line."}
    assert batch["changed"] == {3: [ENGLISH[3], "It is the third line."]}
    (request,) = client.calls
    assert "doubted" in said(request) and "2\tThis is line 2." in said(request)
    assert "1\tThis is line 1." not in said(request) and "4\tThis is line 4." not in said(request)
    kept, client = book(tmp_path, [])
    assert kept.batch("en", FOUR) == batch


def test_a_doubted_line_that_the_model_finds_right_stays(tmp_path):
    right = {n: ENGLISH[n] for n in FOUR}
    maker, client = book(tmp_path, [written(rows(right)), written("OK"), written("OK")])
    maker.batch("en", FOUR)
    assert maker.read_again("en", FOUR, [2])["lines"] == right


def test_lines_of_several_batches_are_made_anew_in_one_request_each_for_the_text_and_the_second_read(tmp_path):
    """The model thinks as long over two lines as over fourteen, and what it thinks is what it costs."""
    two = [FOUR, [5, 6, 7, 8]]
    right = {n: ENGLISH[n] for numbers in two for n in numbers}
    maker, client = book(tmp_path, [written(rows({n: right[n] for n in two[0]})), written("3\tIt is line three."), written(rows({n: right[n] for n in two[1]})), written("OK")])
    for numbers in two:
        maker.batch("en", numbers)
    again, client = book(tmp_path, [written("3\tHere is the third.\n6\tHere is the sixth."), written("6\tThe sixth is here.")])
    one, other = again.make_anew("en", two, [3, 6])
    assert one["lines"] == {**{n: right[n] for n in FOUR}, 3: "Here is the third."} and one["changed"] == {}
    assert other["lines"][6] == "The sixth is here." and other["changed"] == {6: ["Here is the sixth.", "The sixth is here."]}
    assert len(client.calls) == 2 and all("3\tओळ 3" in said(call) and "6\tओळ 6" in said(call) and "2\tओळ 2" not in said(call) for call in client.calls)
    kept, client = book(tmp_path, [])
    assert [kept.batch("en", numbers) for numbers in two] == [one, other]


def test_a_line_that_no_longer_passes_goes_into_the_same_request_as_those_that_are_made_anew(tmp_path):
    two = [FOUR, [5, 6, 7, 8]]
    right = {n: ENGLISH[n] for numbers in two for n in numbers}
    maker, client = book(tmp_path, [answer for numbers in two for answer in (written(rows({n: right[n] for n in numbers})), written("OK"))])
    for numbers in two:
        maker.batch("en", numbers)
    path = tmp_path / "work" / "en" / "005-008.json"
    path.write_text(path.read_text(encoding="utf-8").replace("This is line 7.", "This is লাইন 7."), encoding="utf-8")
    again, client = book(tmp_path, [written("1\tHere is the first.\n7\tHere is the seventh."), written("OK")])
    one, other = again.make_anew("en", two, [1])
    assert len(client.calls) == 2 and one["lines"][1] == "Here is the first." and other["lines"][7] == "Here is the seventh."


def test_lines_that_stand_apart_are_each_given_with_the_lines_around_them(tmp_path):
    maker, client = book(tmp_path, [])
    around = maker._around([10, 25])
    assert MARATHI[9] in around and MARATHI[24] in around and MARATHI[15] in around and MARATHI[17] not in around and MARATHI[25] not in around


def test_a_second_read_that_was_cut_off_goes_on_in_halves(tmp_path):
    right = {n: ENGLISH[n] for n in FOUR}
    answers = [written(rows(right)), written("", finish="length"), written("OK"), written("4\tIt is line four.")]
    maker, client = book(tmp_path, answers)
    batch = maker.batch("en", FOUR)
    assert batch["lines"] == {**right, 4: "It is line four."}
    first_half, second_half = said(client.calls[2]), said(client.calls[3])
    assert "2\tThis is line 2." in first_half and "3\tThis is line 3." not in first_half
    assert "3\tThis is line 3." in second_half and "2\tThis is line 2." not in second_half


def test_an_answer_without_token_counts_is_entered_at_the_most_it_can_have_cost(tmp_path):
    uncounted = written("OK")
    uncounted.usage = None
    maker, client = book(tmp_path, [written(rows({n: ENGLISH[n] for n in FOUR})), uncounted])
    maker.batch("en", FOUR)
    assert maker.ledger.spent() > 0.4  # 16,384 tokens out


def test_a_kept_line_that_no_longer_passes_the_checks_is_made_again_alone(tmp_path):
    right = {n: ENGLISH[n] for n in FOUR}
    maker, client = book(tmp_path, [written(rows(right)), written("OK")])
    maker.batch("en", FOUR)
    path = tmp_path / "work" / "en" / "001-004.json"
    path.write_text(path.read_text(encoding="utf-8").replace("This is line 3.", "This is লাইন 3."), encoding="utf-8")
    again, client = book(tmp_path, [written("3\tThis is line 3."), written("OK")])
    assert again.batch("en", FOUR)["lines"] == right
    assert len(client.calls) == 2 and "2\tओळ 2" not in said(client.calls[0])
    kept, client = book(tmp_path, [])
    assert kept.batch("en", FOUR)["lines"] == right
