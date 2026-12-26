"""Each line that another voice reads is heard whole, from its own sound, to its last piece. All of it made up."""

import json
from types import SimpleNamespace

import pytest

from book import heard
from book.ledger import Ledger
from book.night import write_json
from book.say import VOICE
from book.sound import RATE, wav
from book.speaks import speaks_file
from tests.made_book import KEY, lay
from tests.stand_in import never_called
from tests.test_sound import tone

LINE = "My mother gave her child to the servant and she said, \"Sister, give him to me.\""
CUT = [(VOICE, "My mother gave her child to the servant and she said,"), ("a_low_voice", '"Sister, give him to me."')]
WHOLE = [("a_low_voice", "I will not be able to do the rounds of the banyan tree.")]


def test_a_line_heard_as_its_text_is_good():
    assert heard.fault_in("My mother gave her child to the servant and she said sister give him to me.", CUT) is None
    assert heard.fault_in("I will not be able to do the round of the banyan tree", WHOLE) is None


def test_a_cut_line_whose_last_piece_is_missing_is_not_good():
    assert "give him to me" in heard.fault_in("My mother gave her child to the servant and she said", CUT)


def test_a_cut_line_whose_first_piece_is_missing_is_not_good():
    assert heard.fault_in("Sister, give him to me.", CUT)
    long = [(VOICE, "Mother said again,"), ("a_low_voice", "Shyam, you get tired working all day, dear, and I know it.")]
    assert "Mother said again" in heard.fault_in("Shyam, you get tired working all day, dear, and I know it.", long)


def test_a_line_that_stops_in_the_middle_is_not_good():
    assert heard.fault_in("I will not be able", WHOLE)
    assert heard.fault_in("I will not be able to do the", WHOLE), "eight words of thirteen are more than half, and not the line"


def test_other_words_are_not_good_and_neither_is_nothing():
    assert heard.fault_in("The sea was wild that night and nobody slept.", WHOLE) and heard.fault_in("", WHOLE)


def test_words_that_nobody_wrote_beside_the_right_ones_are_not_good():
    assert heard.fault_in("No. And then the whole village came running down to the shore.", [("a_low_voice", '"No."')])


def test_a_short_piece_is_heard_by_any_word_of_it():
    assert heard.fault_in("My mother called out Shyam", [(VOICE, "My mother called out,"), ("a_low_voice", '"Shyam".')]) is None
    assert heard.fault_in("My mother called out", [(VOICE, "My mother called out,"), ("a_low_voice", '"Shyam".')])


def test_a_word_written_as_two_and_a_number_in_digits_are_let_through():
    assert heard.fault_in("ಆಲದಮರಕ್ಕೆ ಹೋಗುವುದಿಲ್ಲ", [("a_low_voice", "ಆಲದ ಮರಕ್ಕೆ ಹೋಗುವುದಿಲ್ಲ")]) is None


@pytest.fixture
def there(tmp_path, monkeypatch):
    """Seven recorded lines, of which three are not the storyteller's alone."""
    (tmp_path / "book").mkdir()
    book = lay(monkeypatch, tmp_path / "book", "lines", "texts", "names")
    write_json(book.folder / "voices.json", {who: {"voice": voice, "why": "."} for who, voice in (("teller", VOICE), ("mother", "a_low_voice"))})
    write_json(speaks_file(1, book.folder), {"10001": {"en": [["teller", "Ratan went"], ["mother", "to Kolkata."]]}, "10003": "mother", "10006": "mother"})
    folder = tmp_path / "data" / "sound" / KEY / "night-01" / "en"
    folder.mkdir(parents=True)
    for number, seconds in ((10001, 2.0), (10003, 1.0), (10006, 7.0)):
        (folder / f"{number}.wav").write_bytes(wav(tone(seconds)))
    return tmp_path


def run(there, client, *more):
    arguments = ["--book", KEY, "--lang", "en", "--part", "1", "--limit", "5", *more]
    return heard.main(arguments, env={}, make_client=(lambda env: client) if client else never_called, data=there / "data")


class Hears:
    def __init__(self, *answers):
        self.answers, self.sounds = list(answers), []
        self.speech_to_text = SimpleNamespace(transcribe=self._hear)

    def _hear(self, **request):
        self.sounds.append(len(request["file"][1]))
        return SimpleNamespace(transcript=self.answers.pop(0))


def test_only_the_lines_of_other_voices_are_heard_and_each_from_beginning_to_end(there, monkeypatch, capsys):
    monkeypatch.setattr(heard, "AT_ONCE", 1)
    client = Hears("Ratan went to Kolkata", "This is line 10003", "This is line 10006")
    assert run(there, client, "--yes") == 0
    assert [round(size / 2 / RATE) for size in client.sounds] == [2, 1, 7], "whole, and not for four seconds"
    said = capsys.readouterr().err
    assert "3 of 3 lines" in said and "Rs 0.0817" in said, "ten seconds are paid for"
    assert Ledger(there / "data" / "ledger.jsonl").spent() == pytest.approx(10 * 0.49 / 60, abs=1e-4), "and as many are in the ledger"
    rows = json.loads((there / "data" / "ear" / KEY / "night-01" / "en.part-1.voices.json").read_text(encoding="utf-8"))
    assert [(row["line"], row["fault"]) for row in rows] == [(10001, None), (10003, None), (10006, None)]


def test_a_line_that_was_not_heard_as_its_text_is_named(there, monkeypatch, capsys):
    monkeypatch.setattr(heard, "AT_ONCE", 1)
    assert run(there, Hears("Ratan went", "This is line 10003", "This is line 10006"), "--yes") == 1
    said = capsys.readouterr().err
    assert "2 of 3 lines" in said and "line 10001" in said and "'Ratan went'" in said and "line 10003" not in said


def test_some_lines_alone_can_be_heard_again(there, monkeypatch):
    client = Hears("This is line 10003")
    assert run(there, client, "--only", "10003", "--yes") == 0 and len(client.sounds) == 1
    assert (there / "data" / "ear" / KEY / "night-01" / "en.part-1.voices.lines-10003.json").exists()
    assert run(there, None, "--only", "10002") == 1, "the storyteller's own line is not one of these"


def test_without_yes_nothing_is_sent_and_a_missing_sound_is_said(there, capsys):
    assert run(there, None) == 0 and "Nothing was sent" in capsys.readouterr().err
    (there / "data" / "sound" / KEY / "night-01" / "en" / "10003.wav").unlink()
    assert run(there, None) == 1 and "line 10003" in capsys.readouterr().err
