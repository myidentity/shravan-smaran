"""A part read by several voices: each piece of a line in its own, and nothing paid for twice."""

import json

import pytest

from book import record
from book.ledger import Ledger
from book.night import part_in, times_file, write_json
from book.pitch import apart, pitch_of
from book.say import VOICE
from book.sound import GAP_SECONDS, RATE, decode, samples_in, wav
from book.speaks import speaks_file
from tests.made_book import ENGLISH, KANNADA, KEY, LINES, lay
from tests.stand_in import spoken
from tests.test_pitch import buzz
from tests.test_sound import silence

MOTHER, BOY = "a_low_voice", "a_high_voice"
HERTZ = {VOICE: 220, MOTHER: 150, BOY: 380}
SECONDS = {VOICE: 0.4, MOTHER: 0.5, BOY: 0.3}
ROWS = {"10001": {"en": [["teller", "Ratan went"], ["mother", "to"], ["boy", "Kolkata."]]}, "10003": "mother", "10005": "boy"}
TEXT = {number: ENGLISH[number] for number in LINES}


class Speaks:
    """A made-up Sarvam that answers with a tone, each voice's own."""

    def __init__(self):
        self.calls, self.text_to_speech = [], self

    def convert(self, **request):
        self.calls.append((request["speaker"], request["text"]))
        voice = request["speaker"]
        return spoken(wav(silence(0.3) + buzz(HERTZ[voice], SECONDS[voice]) + silence(0.4)))

    def said(self):
        """What it was asked since the last look, in the order of the text."""
        calls, self.calls = self.calls, []
        texts = [*TEXT.values(), *KANNADA.values()]
        return sorted(calls, key=lambda call: next(place for place, line in enumerate(texts) if call[1] in line))


@pytest.fixture
def book(tmp_path, monkeypatch):
    made = lay(monkeypatch, tmp_path / "book", "lines", "texts") if (tmp_path / "book").mkdir() is None else None
    write_json(made.folder / "voices.json", {who: {"voice": voice, "why": "."} for who, voice in (("teller", VOICE), ("mother", MOTHER), ("boy", BOY))})
    write_json(speaks_file(1, made.folder), ROWS)
    return made


@pytest.fixture
def run(tmp_path, book, monkeypatch):
    """Runs the command for the made-up part, and answers with the voices and the words it asked for."""
    monkeypatch.setattr(record, "MOST_REQUESTS_A_MINUTE", 1_000_000)
    client = Speaks()

    def once(*more, language="en"):
        arguments = ["--book", KEY, "--lang", language, "--part", "1", "--limit", "5", *more]
        assert record.main(arguments, env={}, make_client=lambda env: client, data=tmp_path / "data") == 0
        return client.said()

    return once


def kept(tmp_path, name, language="en"):
    return tmp_path / "data" / "sound" / KEY / "night-01" / language / name


def change(book, **rows):
    write_json(speaks_file(1, book.folder), ROWS | {number[1:]: row for number, row in rows.items()})


ALL = [(VOICE, "Ratan went"), (MOTHER, "to"), (BOY, "Kolkata."), (VOICE, TEXT[10002]), (MOTHER, TEXT[10003]), (VOICE, TEXT[10004]), (BOY, TEXT[10005]), (VOICE, TEXT[10006]), (VOICE, TEXT[10007])]  # fmt: skip


def test_each_piece_is_asked_for_in_its_own_voice_and_a_line_of_the_storytellers_as_ever(run):
    asked = run("--yes")
    assert sorted(asked) == sorted(ALL)


def test_a_cut_line_is_one_sound_with_its_pieces_in_their_order(run, tmp_path):
    run("--yes")
    samples = samples_in(kept(tmp_path, "10001.wav").read_bytes())
    third = [0.05, 0.40 + 0.23 + 0.05, 0.40 + 0.23 + 0.50 + 0.23 + 0.05]  # 0.23: the short gap, and what is left of the quiet around a piece
    heard = [pitch_of(samples[int(at * RATE) : int((at + 0.25) * RATE)]) for at in third]
    assert [round(apart(one, HERTZ[voice])) for one, voice in zip(heard, (VOICE, MOTHER, BOY))] == [0, 0, 0]
    assert len(samples) / RATE == pytest.approx(0.4 + 0.5 + 0.3 + 2 * record.BREATH_SECONDS + 3 * 0.08, abs=0.03) and record.BREATH_SECONDS < GAP_SECONDS
    assert kept(tmp_path, "10001.txt").read_text(encoding="utf-8") == TEXT[10001], "the words alone, as for every line"


def test_nothing_is_asked_for_twice(run):
    run("--yes")
    assert run("--yes") == []


def test_what_was_recorded_before_there_were_voices_is_kept_where_the_storyteller_reads(run, book, tmp_path):
    """Every line lies there in one voice, with its words beside it and nothing else: only those of the others are made."""
    speaks_file(1, book.folder).rename(book.folder / "aside")
    assert len(run("--yes")) == len(TEXT) and not list(kept(tmp_path, "").glob("*.voices.json"))
    (book.folder / "aside").rename(speaks_file(1, book.folder))
    assert run("--yes") == [ALL[0], ALL[1], ALL[2], ALL[4], ALL[6]]


def test_a_changed_row_makes_that_line_anew_and_no_other(run, book, tmp_path):
    run("--yes")
    change(book, _10003="boy")
    assert run("--yes") == [(BOY, TEXT[10003])] and json.loads(kept(tmp_path, "10003.voices.json").read_text(encoding="utf-8")) == [[BOY, TEXT[10003]]]
    change(book, _10003="boy", _10001={"en": [["teller", "Ratan went to"], ["boy", "Kolkata."]]})
    assert run("--yes") == [(VOICE, "Ratan went to"), (BOY, "Kolkata.")]


def test_a_line_that_goes_back_to_the_storyteller_is_made_anew_and_is_known_as_that(run, book, tmp_path):
    run("--yes")
    change(book, _10003="teller")
    assert run("--yes") == [(VOICE, TEXT[10003])] and not kept(tmp_path, "10003.voices.json").exists()
    assert run("--yes") == []


def test_another_name_for_a_voice_makes_its_lines_anew(run, book):
    run("--yes")
    HERTZ["another"], SECONDS["another"] = 100, 0.3
    said = json.loads((book.folder / "voices.json").read_text(encoding="utf-8"))
    write_json(book.folder / "voices.json", said | {"mother": {"voice": "another", "why": "."}})
    assert run("--yes") == [(VOICE, "Ratan went"), ("another", "to"), (BOY, "Kolkata."), ("another", TEXT[10003])]


def test_a_language_that_lacks_the_pieces_of_a_cut_line_is_refused_before_anything_is_paid_for(run, book, tmp_path, capsys):
    """Or the storyteller would read what the mother and the boy say in it, and nobody would be told."""
    assert record.main(["--book", KEY, "--lang", "kn", "--part", "1", "--yes"], env={}, make_client=None, data=tmp_path / "data") == 1
    said = capsys.readouterr().err
    assert "line 10001" in said and "Kannada" in said and "Traceback" not in said


def test_a_language_with_its_pieces_has_the_voices_of_the_whole_lines_too(run, book):
    change(book, _10001=ROWS["10001"] | {"kn": [["mother", KANNADA[10001]]]})
    asked = run("--yes", language="kn")
    assert asked == [({10001: MOTHER, 10003: MOTHER, 10005: BOY}.get(number, VOICE), line) for number, line in KANNADA.items()]


def test_the_starts_are_the_lengths_added_up_and_end_where_the_file_ends(run, book, tmp_path):
    run("--yes")
    times = json.loads(times_file("en", 1, book.folder).read_text(encoding="utf-8"))
    long = [len(samples_in(kept(tmp_path, f"{number}.wav").read_bytes())) / RATE for number in TEXT]
    starts = list(times["starts"].values())
    assert len(starts) == len(TEXT) and times["seconds"] == pytest.approx(starts[-1] + SECONDS[VOICE] + 0.08, abs=0.02)
    assert starts[1] == pytest.approx(long[0] + GAP_SECONDS, abs=0.02), "the cut line counts with all its pieces"
    whole = decode(kept(tmp_path, "part-1.m4a"))
    assert len(whole) / RATE == pytest.approx(times["seconds"], abs=0.1)
    boys = whole[int(times["starts"]["10005"] * RATE) + 1200 : int(times["starts"]["10005"] * RATE) + 6000]
    assert abs(apart(pitch_of(boys), HERTZ[BOY])) < 0.5, "at the boy's start the boy is heard"


def test_it_says_before_it_sends_who_will_say_how_much(run, capsys):
    assert run() == []
    said = capsys.readouterr().err
    assert f"{MOTHER}: 2 pieces, {len('to') + len(TEXT[10003])} characters" in said and f"{BOY}: 2 pieces" in said and "Nothing was sent" in said
    characters = sum(len(words) for _, words in ALL)
    assert f"{len(TEXT)} lines of {len(TEXT)} lines to record, {characters} characters" in said, "what is paid for: the pieces, without the space between two"


def test_the_pieces_are_paid_for_one_by_one(run, tmp_path):
    run("--yes")
    assert Ledger(tmp_path / "data" / "ledger.jsonl").spent() == pytest.approx(sum(len(words) for _, words in ALL) * 2 / 1000)


def test_a_line_whose_piece_is_only_silence_is_refused_in_a_sentence(run, book, tmp_path, monkeypatch, capsys):
    monkeypatch.setitem(HERTZ, MOTHER, 0)  # no tone at all
    assert record.main(["--book", KEY, "--lang", "en", "--part", "1", "--yes"], env={}, make_client=lambda env: Speaks(), data=tmp_path / "data") == 1
    assert "only silence" in capsys.readouterr().err


def test_the_first_books_storyteller_lines_are_never_asked_for_again(tmp_path, monkeypatch, capsys):
    """As it stood before anybody else had a voice: all 103 lines there, their words beside them. Of these the storyteller's 32 are kept."""
    lines = part_in("en", 2)
    there = tmp_path / "sound" / "night-01" / "en"
    there.mkdir(parents=True)
    for number, line in lines.items():
        (there / f"{number}.wav").write_bytes(b"a sound")
        (there / f"{number}.txt").write_text(line, encoding="utf-8")
    assert record.main(["--lang", "en", "--part", "2"], env={}, data=tmp_path) == 0
    said = capsys.readouterr().err
    assert "71 lines of 103 lines to record" in said
