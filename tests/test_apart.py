"""The voices of a part say the same three lines: whether they can be told apart, and whether each says its words. All of it made up."""

from types import SimpleNamespace

import pytest

from book import apart
from book.night import write_json
from book.say import VOICE
from book.sound import samples_in, wav
from book.speaks import speaks_file
from tests.made_book import ENGLISH, KEY, LINES, lay
from tests.stand_in import never_called, spoken
from tests.test_pitch import buzz
from tests.test_sound import silence

SAID = ("10002", "10004", "10006")
WORDS = " ".join(ENGLISH[int(number)] for number in SAID)


class Speaks:
    """A made-up Sarvam: a tone for each voice, and an ear that hears the words of whoever says them well."""

    def __init__(self, hertz, mumbles=()):
        self.hertz, self.mumbles, self.asked, self.heard = hertz, mumbles, [], []
        self.text_to_speech, self.speech_to_text = SimpleNamespace(convert=self._say), SimpleNamespace(transcribe=self._hear)

    def _say(self, **request):
        self.asked.append((request["speaker"], request["text"]))
        return spoken(wav(silence(0.2) + buzz(self.hertz[request["speaker"]], 0.4) + silence(0.2)))

    def _hear(self, **request):
        self.heard.append(len(samples_in(request["file"][1])))
        voice = self.asked[3 * len(self.heard) - 1][0]
        return SimpleNamespace(transcript="Something else altogether was said." if voice in self.mumbles else WORDS)


@pytest.fixture
def run(tmp_path, monkeypatch, capsys):
    (tmp_path / "book").mkdir()
    book = lay(monkeypatch, tmp_path / "book", "lines", "texts", "names")
    whose = {"teller": VOICE, "mother": "a_low_voice", "boy": "a_high_voice", "ram": "a_third_voice"}
    write_json(book.folder / "voices.json", {who: {"voice": voice, "why": "."} for who, voice in whose.items()})
    write_json(speaks_file(1, book.folder), {str(number): "mother" for number in (10001, 10003)} | {"10005": "boy", "10006": "boy", "10007": "ram"})
    monkeypatch.setattr(apart, "MUCH", 2)
    monkeypatch.setattr(apart, "AT_ONCE", 1)
    monkeypatch.setattr("book.record.MOST_REQUESTS_A_MINUTE", 1_000_000)

    def once(client, *more, yes=("--yes",)):
        arguments = ["--book", KEY, "--lang", "en", "--part", "1", "--say", *SAID, "--limit", "5", *yes, *more]
        code = apart.main(arguments, env={}, make_client=(lambda env: client) if client else never_called, data=tmp_path / "data")
        return code, capsys.readouterr().err

    return once


FAR = {VOICE: 220, "a_low_voice": 170, "a_high_voice": 380, "a_third_voice": 221}


def test_who_speaks_much_says_the_same_three_lines_and_is_measured(run):
    client = Speaks(FAR)
    code, said = run(client)
    assert code == 0 and client.asked == [(voice, ENGLISH[int(number)]) for voice in (VOICE, "a_low_voice", "a_high_voice") for number in SAID]
    assert "teller" in said and "220 Hz" in said and "170 Hz" in said and "380 Hz" in said and "a_third_voice" not in said, "Ram has one line: he need not be told by his pitch"
    assert "mother and teller: 4.5 semitones" in said and "boy and teller: 9.5 semitones" in said and "boy and mother: 13.9 semitones" in said


def test_the_same_voice_given_twice_cannot_be_told_apart(run):
    code, said = run(Speaks(FAR | {"a_low_voice": 220}))
    assert code == 1 and "cannot be told apart" in said and "mother and teller" in said.splitlines()[-1]


def test_two_semitones_are_not_enough(run):
    code, said = run(Speaks(FAR | {"a_high_voice": 220 * 2 ** (2 / 12)}))
    assert code == 1 and "boy and teller" in said.splitlines()[-1]


def test_a_voice_that_does_not_say_its_words_is_not_taken(run):
    code, said = run(Speaks(FAR, mumbles=["a_high_voice"]))
    assert code == 1 and "boy" in said.splitlines()[-1] and "words" in said.splitlines()[-1]


def test_other_voices_can_be_tried_and_only_told(run):
    client = Speaks(FAR | {"tried": 225})
    code, said = run(client, "--try", "tried")
    assert code == 0 and [voice for voice, _ in client.asked[::3]] == [VOICE, "tried"] and "tried" in said and "0.4 semitones" in said


def test_what_is_said_once_is_kept_and_only_heard_again(run):
    run(Speaks(FAR))
    client = Speaks(FAR)
    client.asked = [(voice, "") for voice in (VOICE, "a_low_voice", "a_high_voice") for _ in SAID]
    code, _ = run(client)
    assert code == 0 and len(client.asked) == 9, "nothing was said anew"


def test_without_yes_nothing_is_sent_and_the_cost_is_shown(run):
    code, said = run(None, yes=())
    assert code == 0 and "9 lines" in said and "Rs " in said and "Nothing was sent" in said


def test_a_line_that_is_not_there_is_refused(run, tmp_path, capsys):
    arguments = ["--book", KEY, "--lang", "en", "--part", "1", "--say", "10002", "10004", str(LINES[-1] + 1)]
    assert apart.main(arguments, env={}, make_client=never_called, data=tmp_path) == 1 and "10008" in capsys.readouterr().err
