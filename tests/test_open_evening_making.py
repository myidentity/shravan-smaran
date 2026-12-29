"""Making what the three say, with nothing paid: what is sent, what is kept, and that the file says of no turn how it did."""

import io
import json
import re
import wave
from base64 import b64encode
from pathlib import Path
from types import SimpleNamespace

import pytest

from book.evening import evening_file, load_evening, turn_sound
from book.reading import Night
from book.sarvam import Plain
from book.say import VOICE
from tests.made_night import night_in
from tests.worker_discussion_sarvam import HARMLESS, Sarvam
from worker.open_evening.__main__ import main
from worker.open_evening.voices import LONGEST, VOICES

ENV = {"SARVAM_API_KEY": "a-made-up-key"}
REPO = Path(__file__).parent.parent


class Models(Sarvam):
    """The checks of a talk, and a voice whose sounds last so many seconds."""

    def __init__(self, seconds=2.0, **scores):
        super().__init__(of={"aunt": HARMLESS, "knew it all along": HARMLESS}, **scores)
        self.seconds, self.said = seconds, []
        self.text_to_speech = SimpleNamespace(convert=self._say)

    async def _say(self, **request):
        self.said.append(request)
        sound = io.BytesIO()
        with wave.open(sound, "wb") as file:
            file.setnchannels(1)
            file.setsampwidth(2)
            file.setframerate(24000)
            file.writeframes(b"\1\1" * int(24000 * self.seconds))
        return SimpleNamespace(audios=[b64encode(sound.getvalue()).decode()])


@pytest.fixture
def made_night(tmp_path):
    """One of its own: the command writes beside the texts and the sounds."""
    return night_in(tmp_path / "night")


@pytest.fixture
def command(tmp_path, made_night):
    def run(*argv, models=None):
        run.models = models or Models()
        return main(argv, ENV, made_night, lambda env: run.models, tmp_path)

    return run


def test_without_a_yes_nothing_is_sent_and_it_says_what_it_would_cost(command, capsys):
    assert command() == command("--sounds") == 0
    told = capsys.readouterr().err
    assert told.count("Nothing was sent") == 2 and "about Rs" in told and "sounds, which cost Rs" in told
    assert command.models.asked_to_check == command.models.said == []


def test_each_turn_goes_through_the_check_of_a_talk_and_the_file_does_not_say_how_it_did(command, made_night, capsys, tmp_path):
    file = evening_file(made_night.part, made_night.folder)
    before = json.loads(file.read_text(encoding="utf-8"))
    assert command("--limit", "5", "--yes", "--times", "2") == 0
    told = capsys.readouterr().err
    assert "Turn 2 in en: put right 2 of 2 times, by line 5; 0 failed." in told
    assert "Turn 3 in en: put right 0 of 2 times, by line none" in told and "Turn 1 in kn: put right 0 of 2" in told
    assert json.loads(file.read_text(encoding="utf-8")) == before
    assert list(tmp_path.glob("evening-*.json")), "but what came is kept outside of git"


def test_each_has_a_voice_of_their_own_and_none_has_svarams(command, made_night):
    assert command("--sounds", "--limit", "5", "--yes") == 0
    assert VOICE not in VOICES.values() and len(set(VOICES.values())) == 3
    assert [one["speaker"] for one in command.models.said if one["text"].startswith("Shyam hid")] == [VOICES["Dev"]]
    assert all(turn_sound(made_night.sounds, code, number).exists() for code in ("en", "kn") for number in (1, 2, 3))
    assert Night(made_night.folder, made_night.sounds, made_night.part).evening().turns[0].lasts["en"] == 2.0
    assert command("--sounds", "--limit", "5", "--yes") == 0 and command.models.said == [], "what is there is not made again"


def test_a_language_is_added_to_what_is_there_by_itself(command, made_night, capsys):
    """Nothing of the others is asked again or said again."""
    assert command("--into", "hi", "--limit", "5", "--yes", "--times", "1") == 0
    told = capsys.readouterr().err
    assert told.count(" in hi: put right") == told.count("; 0 failed.") == 3 and " in en: " not in told and " in kn: " not in told
    assert command("--into", "hi", "--sounds", "--limit", "5", "--yes") == 0
    assert {one["language_code"] for one in command.models.said} == {"hi-IN"} and len(command.models.said) == 3
    assert turn_sound(made_night.sounds, "hi", 3).exists() and not turn_sound(made_night.sounds, "en", 1).exists()


def test_a_language_that_the_app_does_not_know_is_none(command, capsys):
    with pytest.raises(SystemExit):
        command("--into", "xx")
    assert "--into" in capsys.readouterr().err


def test_one_that_is_too_long_is_not_kept(command, made_night, capsys):
    assert command("--sounds", "--limit", "5", "--yes", models=Models(seconds=LONGEST + 0.5)) == 1
    assert "needs fewer words" in capsys.readouterr().err and not turn_sound(made_night.sounds, "en", 1).exists()


# The file of the book


def test_the_books_file_has_four_turns_with_words_and_seconds_in_each_of_its_languages():
    night = Night()
    evening = load_evening(evening_file(night.part, night.folder), night.first, night.last, ("en", "kn", "hi"))
    assert evening.first == 335 and [turn.who for turn in evening.turns] == [1, 2, 3, 1]
    for turn in evening.turns:
        assert set(turn.lasts) == {"en", "kn", "hi"} and all(1 < seconds <= LONGEST for seconds in turn.lasts.values())


def test_whoever_is_a_woman_speaks_as_one_in_hindi():
    """A verb of Hindi says it, and the English from which it was made does not: a machine made Leela a man."""
    own = [turn.said["hi"] for turn in load_evening(evening_file(2), 252, 354, ("hi",)).turns if turn.who == 1]
    assert "शर्माती थी" in own[0] and "नहीं गई" in own[0] and not any("मैं शर्माता" in said or "नहीं गया" in said for said in own)


def test_nothing_says_which_of_them_has_it_wrong():
    rows = json.loads(evening_file(2).read_text(encoding="utf-8"))
    assert set(rows) == {"from", "turns"} and all(set(row) == {"who", "said", "seconds"} for row in rows["turns"])
    ran = [REPO / "book" / "evening.py", *(REPO / "worker" / "discussion").glob("*.py"), *(REPO / "server").glob("*even*.py")]
    ran += (REPO / "page" / "js").rglob("*.js")
    for path in ran:
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"broken her leg|turn(?:\.number)? *===? *3|who *===? *3", text), path.name


@pytest.mark.parametrize("told", [{"from": 2, "turns": [{"who": "Leela", "said": {"en": "A."}}]}, {"from": 11, "turns": []}])
def test_a_file_that_cannot_be_used_is_refused_in_a_sentence(tmp_path, told):
    (tmp_path / "it.json").write_text(json.dumps(told))
    with pytest.raises(Plain):
        load_evening(tmp_path / "it.json", 4, 13, ("en",))


def test_a_turn_without_words_in_a_language_that_can_be_chosen_is_refused(tmp_path):
    (tmp_path / "it.json").write_text(json.dumps({"from": 11, "turns": [{"who": "Leela", "said": {"en": "A."}}]}))
    with pytest.raises(Plain, match="no words in kn"):
        load_evening(tmp_path / "it.json", 4, 13, ("en", "kn"))


@pytest.mark.parametrize("hindi, speaks", [([None, None], False), (["क.", None], False), (["क.", " "], False), (["क.", "ख."], True)])
def test_a_language_that_comes_to_it_is_asked_by_itself_and_takes_the_evening_from_nobody(tmp_path, hindi, speaks):
    turns = [{"who": "Leela", "said": {"en": "A.", "kn": "ಅ."} | ({"hi": words} if words else {})} for words in hindi]
    (tmp_path / "it.json").write_text(json.dumps({"from": 11, "turns": turns}))
    evening = load_evening(tmp_path / "it.json", 4, 13, ("en", "kn"))
    assert evening.speaks("en") and evening.speaks("kn") and evening.speaks("hi") is speaks
