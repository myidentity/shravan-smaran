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


def book(tmp_path, answers, english=None, names=NAMES, limit=5, marathi=MARATHI):
    client = StandIn(answers)
    made = text.Maker(
        client=client,
        ledger=Ledger(tmp_path / "ledger.jsonl", limit),
        marathi=marathi,
        english=english or {},
        names=names,
        work=tmp_path / "work",
        sleep=lambda seconds: None,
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


def test_an_answer_cut_off_at_the_token_limit_is_not_used(tmp_path):
    right = {n: ENGLISH[n] for n in FOUR}
    maker, client = book(tmp_path, [written(rows(right), finish="length"), written(rows(right)), written("OK")])
    assert maker.batch("en", FOUR)["lines"] == right
    assert len(client.calls) == 3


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
