import json

from book.cut import FOLDER
from book.made import MADE, what_is_made
from book.night import PARTS, write_json, write_lines


def test_what_can_be_offered_is_read_from_the_files_that_are_there(tmp_path):
    write_lines(tmp_path / "night-01.kn.tsv", {n: "ಸಾಲು" for n in PARTS[2]})
    write_json(tmp_path / "night-01.kn.part-2.times.json", {"seconds": 420.0, "starts": {}})
    write_lines(tmp_path / "night-01.hi.tsv", {n: "पंक्ति" for n in list(PARTS[2])[:-1]})  # one line short
    made = what_is_made(tmp_path)["languages"]
    assert made["kn"]["parts"]["2"] == {"text": True, "sound": True, "minutes": 7.0}
    assert made["kn"]["parts"]["1"] == {"text": False, "sound": False, "minutes": None}
    assert made["hi"]["parts"]["2"]["text"] is False
    assert made["mr"]["parts"]["1"]["text"] is True


def test_the_file_in_the_repo_says_what_is_there():
    assert json.loads(MADE.read_text(encoding="utf-8")) == what_is_made(FOLDER)


def test_it_says_that_a_machine_made_the_translations_and_nobody_has_read_them():
    assert "AI" in what_is_made(FOLDER)["about"] and "no reader" in what_is_made(FOLDER)["about"]
