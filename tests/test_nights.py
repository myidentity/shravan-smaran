"""The table of the nights: which there are, how their files are called, which lines each has and which of its parts is read. The numbers are written out
here: whoever changes one changes what every other file points at."""

import json

import pytest

from book import cut, ear, fetch, find_names, made, night, record, sample, text
from book.cards import cards_file
from book.night import NIGHTS
from book.pictures import pictures_file
from book.sarvam import Plain
from tests.stand_in import never_called

THE_PART = range(355, 464)  # 355 to 463


def test_the_lines_of_night_two_go_on_after_those_of_night_one():
    assert list(NIGHTS) == [1, 2]
    assert NIGHTS[1].lines == range(1, 355) and NIGHTS[2].lines == THE_PART and len(THE_PART) == 109
    assert [number for one in NIGHTS.values() for number in one.lines] == list(range(1, 464))


def test_night_one_has_two_parts_and_the_second_is_read():
    assert NIGHTS[1].parts == {1: range(1, 252), 2: range(252, 355)} and NIGHTS[1].read == 2


def test_night_two_has_one_part_and_it_is_read():
    assert NIGHTS[2].parts == {1: THE_PART} and NIGHTS[2].read == 1


def test_whoever_names_no_night_has_night_one():
    assert night.NIGHT == NIGHTS[1].name == "night-01" and night.PARTS == NIGHTS[1].parts
    assert night.text_file("en").name == "night-01.en.tsv" and night.times_file("en", 2).name == "night-01.en.part-2.times.json"
    assert night.second_read_file("kn").name == "night-01.kn.second-read.tsv"
    assert cards_file(2).name == "night-01.part-2.cards.json" and pictures_file(2).name == "night-01.part-2.pictures.json"
    assert cut.frozen_file().name == "night-01.mr.tsv" and made.made_file().name == "night-01.made.json"


def test_every_file_of_night_two_has_its_name(tmp_path):
    assert NIGHTS[2].name == "night-02"
    assert night.text_file("en", tmp_path, night=2) == tmp_path / "night-02.en.tsv"
    assert night.second_read_file("kn", tmp_path, night=2) == tmp_path / "night-02.kn.second-read.tsv"
    assert night.times_file("en", 1, tmp_path, night=2) == tmp_path / "night-02.en.part-1.times.json"
    assert cards_file(1, tmp_path, night=2) == tmp_path / "night-02.part-1.cards.json"
    assert pictures_file(1, tmp_path, night=2) == tmp_path / "night-02.part-1.pictures.json"
    assert cut.frozen_file(2).name == "night-02.mr.tsv" and cut.source_file(2).name == "night-02.wikitext"
    assert made.made_file(2).name == "night-02.made.json"


def test_a_part_that_a_night_does_not_have_is_said_plainly():
    with pytest.raises(Plain, match="Night 2 has no part 2"):
        night.numbers_of(2, night=2)
    assert night.numbers_of(1, night=2) == THE_PART and night.numbers_of(2) == range(252, 355)


def test_the_lines_of_the_whole_book_are_those_of_every_night_that_has_text(tmp_path):
    night.write_lines(tmp_path / "night-01.en.tsv", {1: "one", 354: "the last of One"})
    assert night.lines_of_the_book("en", tmp_path) == {1: "one", 354: "the last of One"}
    night.write_lines(tmp_path / "night-02.en.tsv", {355: "the first of Two"})
    assert night.lines_of_the_book("en", tmp_path) == {1: "one", 354: "the last of One", 355: "the first of Two"}


SPOKEN = ["--lang", "hi", "--part", "1"]  # Hindi has text in neither night's first part


@pytest.mark.parametrize("command", [record, ear])
@pytest.mark.parametrize(("which", "line"), [([], 1), (["--night", "1"], 1), (["--night", "2"], 355)])
def test_the_commands_of_the_sound_take_the_night_they_are_told_and_night_one_if_none(tmp_path, capsys, command, which, line):
    assert command.main([*SPOKEN, *which], env={}, make_client=never_called, data=tmp_path) == 1
    assert f"(line {line} is missing)" in capsys.readouterr().err


@pytest.mark.parametrize(("which", "lines"), [(["--part", "2"], 103), (["--part", "1"], 251), (["--night", "2", "--part", "1"], 109)])
def test_the_command_of_the_text_does_too(tmp_path, capsys, which, lines):
    assert text.main(["--lang", "en", *which], env={}, make_client=never_called, data=tmp_path) == 0
    assert f"{lines} lines" in capsys.readouterr().err


def test_a_command_is_told_plainly_that_a_night_has_no_such_part(tmp_path, capsys):
    for command in (text, record, ear):
        assert command.main(["--lang", "en", "--night", "2", "--part", "2"], env={}, make_client=never_called, data=tmp_path) == 1
        assert "Night 2 has no part 2" in capsys.readouterr().err


def test_the_names_are_looked_for_in_the_lines_of_the_night(tmp_path, capsys, monkeypatch):
    asked = []
    monkeypatch.setattr(find_names, "lines_in", lambda language, night, book: asked.append(night) or {n: "श्याम" for n in NIGHTS[night].lines})
    for which, lines in (([], 354), (["--night", "2"], 109)):
        assert find_names.main(["--find", *which], env={}, make_client=never_called, data=tmp_path) == 0
        assert f"the names in {lines} lines" in capsys.readouterr().err
    assert asked == [1, 2]


def test_what_is_made_is_said_of_the_one_night_only(tmp_path):
    night.write_lines(tmp_path / "night-02.kn.tsv", {n: "ಸಾಲು" for n in THE_PART})
    night.write_json(tmp_path / "night-02.kn.part-1.times.json", {"seconds": 630.0, "starts": {}})
    two, one = made.what_is_made(tmp_path, night=2), made.what_is_made(tmp_path)
    assert two["parts"] == {"1": {"lines": [355, 463]}} and two["languages"]["kn"]["parts"] == {"1": {"text": True, "sound": True, "minutes": 10.5}}
    assert one["parts"] == {"1": {"lines": [1, 251]}, "2": {"lines": [252, 354]}} and not one["languages"]["kn"]["parts"]["1"]["text"]


def test_the_command_that_says_what_is_made_writes_the_file_of_its_night(monkeypatch):
    wrote = []
    monkeypatch.setattr(made, "write_json", lambda path, content: wrote.append((path.name, list(content["parts"]))))
    made.main([])
    made.main(["--night", "2"])
    assert wrote == [("night-01.made.json", ["1", "2"]), ("night-02.made.json", ["1"])]


def test_the_sample_is_joined_from_lines_of_its_night(tmp_path, monkeypatch):
    looked = []
    monkeypatch.setattr(sample, "_joined", lambda files, into: looked.append((files[0], into.name)))
    monkeypatch.setattr(sample, "DATA", tmp_path)
    assert sample.main([]) == 0 and sample.main(["--night", "2"]) == 0
    (one, its_file), (two, other) = looked
    assert one == tmp_path / "sound" / "night-01" / "en" / "268.wav" and its_file == "sample.m4a"
    assert two.parent == tmp_path / "sound" / "night-02" / "en" and int(two.stem) in THE_PART and other == "night-02.sample.m4a"


def test_fetching_one_night_leaves_what_is_kept_of_the_others(tmp_path):
    """The file of the revisions is the book's: the page that the lines of Night One are cut from stays named in it, and the contents page is asked for once."""
    asked = []

    def wiki(revision, contents):
        return lambda title: asked.append(title) or _answer(title, contents, revision)

    first = "* [[B/रात्र पहिली|one : a]]\n* [[B/रात्र दुसरी|two : b]]\n"
    fetch.fetch_book("B", nights=[1], folder=tmp_path, get=wiki(5, first), sleep=lambda seconds: None)
    files = [tmp_path / "nights.json", *(tmp_path / "source" / name for name in ("contents.wikitext", "night-01.wikitext"))]
    before = [file.read_bytes() for file in files]
    told = fetch.fetch_book("B", nights=[2], folder=tmp_path, get=wiki(9, "another page now"), sleep=lambda seconds: None)
    pages = json.loads((tmp_path / "source" / "pages.json").read_text(encoding="utf-8"))
    assert asked == ["B", "B/रात्र पहिली", "B/रात्र दुसरी"] and list(told) == ["night-02"]
    assert {name: page["revision"] for name, page in pages.items()} == {"contents": 5, "night-01": 5, "night-02": 9}
    assert [file.read_bytes() for file in files] == before
    assert (tmp_path / "source" / "night-02.wikitext").read_text(encoding="utf-8") == "another page now"


def _answer(title, content, revision):
    revision = {"revid": revision, "timestamp": "now", "slots": {"main": {"content": content}}}
    return {"query": {"pages": [{"title": title, "revisions": [revision]}]}}
