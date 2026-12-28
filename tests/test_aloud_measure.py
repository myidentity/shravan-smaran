"""The measure of lines that are said aloud, with stand-ins for Sarvam: that it measures what it says it does. Nothing is paid, and nothing of `data/` is needed."""

import json
import struct
import wave

import pytest

from book.prices import hearing_cost, speech_cost
from tests import aloud
from tests.aloud_lines import CALLED, LIFE, LINES, MIXED, MORE_KANNADA, NAME, NUMBER, SHORT, WRONG, YOU
from tests.stand_in import written
from tests.worker_stand_ins import Sarvam, play, purse_in, same
from worker.aloud import WORDINGS
from worker.ear import RATE

SETS = {**LINES, "more kn": MORE_KANNADA}
ONE = {"heard": "ನನ್ನ ಅಜ್ಜಿ ಕಥೆ ಹೇಳ್ತಿದ್ರು.", "waited": 1.6}
CAME, OTHER = "My grandmother used to tell stories.", "My grandmother would tell us stories."


@pytest.mark.parametrize("language", SETS)
def test_thirty_lines_of_each_kind_that_is_said_in_a_talk(language):
    kinds = [kind for _, kinds, _, _ in SETS[language] for kind in kinds]
    assert len(SETS[language]) == 30 == len({text for _, _, text, _ in SETS[language]})
    least = {LIFE: 10, YOU: 5, SHORT: 4, WRONG: 3, NAME: 5, NUMBER: 2, MIXED: 4 if "kn" in language else 0}
    assert not [kind for kind, many in least.items() if kinds.count(kind) < many]
    assert all(len(text.split()) <= 2 for _, kinds, text, _ in SETS[language] if SHORT in kinds)


def test_only_the_mixed_ones_hold_latin_letters():
    mixed = {number for number, kinds, _, _ in aloud.ALL["kn"] if MIXED in kinds}
    assert {number for number, _, text, _ in aloud.ALL["kn"] if any(letter.isascii() and letter.isalpha() for letter in text)} == mixed


def test_none_of_them_stands_in_the_task():
    given = {text for wording in WORDINGS.values() for pair in wording.examples for text in pair}
    assert not given & {text for rows in SETS.values() for _, _, text, _ in rows}


def across(tmp_path, made_night, sarvam):
    return play(aloud.Measure(sarvam, purse_in(tmp_path), made_night).across(ONE, "kn"))


def test_without_the_check_it_is_the_first_line_that_code_let_pass(tmp_path, made_night):
    row = across(tmp_path, made_night, Sarvam(writings=[written(CAME), written(OTHER)], checks=[same(0.1), same(0.9)]))
    assert (row["unchecked"], row["checked"]) == (CAME, OTHER)
    assert row["unchecked after"] == pytest.approx(1.7, abs=0.02) and row["checked after"] == pytest.approx(2.0, abs=0.02), "the wait for the end of the remark is in both"
    assert [(one["line"], one["same"]) for one in row["tries"]] == [(CAME, 0.1), (OTHER, 0.9)] and row["rupees"] > 0


def test_and_where_code_lets_none_pass_there_is_none(tmp_path, made_night):
    row = across(tmp_path, made_night, Sarvam(writings=[written("ನನ್ನ"), written("ನನ್ನ")]))
    assert (row["unchecked"], row["checked"], [one["fault"] for one in row["tries"]]) == (None, None, ["another script"] * 2)


def test_the_last_word_is_where_the_sound_falls_quiet(tmp_path):
    path, loud, soft = tmp_path / "one.wav", [9000, -9000] * (RATE // 2), [20, -20] * (RATE // 4)
    with wave.open(str(path), "wb") as sound:
        sound.setnchannels(1), sound.setsampwidth(2), sound.setframerate(RATE)
        sound.writeframes(struct.pack(f"<{len(loud + soft)}h", *loud, *soft))
    assert aloud.last_word(aloud.frames(path)) == pytest.approx(1.0, abs=0.05)


def test_without_yes_it_says_what_it_would_cost_and_sends_nothing(tmp_path, capsys):
    assert aloud.main(["--sounds", str(tmp_path / "none"), "--limit", "1"]) == 0
    said = capsys.readouterr().err
    assert "60 lines, about Rs" in said and "Nothing was sent" in said and not (tmp_path / "none").exists()


def test_the_third_run_says_only_the_new_lines_and_puts_the_first_thirty_across_as_they_were_heard(tmp_path, capsys):
    (tmp_path / "heard.json").write_text(json.dumps({number: [ONE] for number, *_ in LINES["kn"]}))
    for number, *_ in LINES["kn"]:
        aloud.sound_of(tmp_path, number).touch()
    aloud.main(["--sounds", str(tmp_path), "--third", "--no-mayura", "--limit", "1"])
    said = capsys.readouterr().err
    letters = sum(len(text) for _, _, text, _ in MORE_KANNADA)
    assert "60 lines" in said and f"voices {speech_cost(letters):.2f}" in said and f"the ear {hearing_cost(30 * aloud.SOUND_A_LINE):.2f}" in said


def test_the_two_who_talk_are_called_by_their_names_as_typed():
    said = " ".join(text for rows in LINES.values() for _, _, text, _ in rows)
    assert CALLED == ("Arjun", "ಶಾರದಾ") and "Sharada" in said and "ಅರ್ಜುನ್" in said, "each hears the other's name, which was typed in other letters"
