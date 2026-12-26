import json

import pytest

from book.cut import FOLDER, FROZEN, SOURCE, TAKEN, cut, frozen_file, main, numbered, read_rows, rows_of, source_file
from book.sarvam import Plain

PAGE = """{{शीर्ष
 | वर्ष = १९३६}}


'''शीर्षक'''

एक वाक्य. दुसरे वाक्य! तिसरे ? त्याने सुरुवात केली:

"चौथे म्हणजे काय ?' भिकाने विचारले. तो म्हणाला, 'पाचवे.' [[पान|दुवा]] सहावे   आहे. 'सातवे' नाही
आठवे रे-' असे तो म्हणाला.

{{तळटीप}}
[[वर्ग:कथा]]
"""


def test_the_title_is_line_one_and_the_markup_is_gone():
    lines = cut(PAGE)
    assert lines[0] == "शीर्षक"
    assert not any(mark in line for line in lines for mark in ("{{", "}}", "[[", "]]", "'''", "वर्ग"))


def test_one_sentence_a_line_with_the_closing_quotation_mark():
    assert cut(PAGE)[1:] == [
        "एक वाक्य.",
        "दुसरे वाक्य!",
        "तिसरे ?",
        "त्याने सुरुवात केली:",
        "\"चौथे म्हणजे काय ?'",
        "भिकाने विचारले.",
        "तो म्हणाला, 'पाचवे.'",
        "दुवा सहावे आहे.",
        "'सातवे' नाही",
        "आठवे रे-' असे तो म्हणाला.",
    ]


def test_an_opening_quotation_mark_goes_with_what_follows():
    assert cut("'''ट'''\n\nनाही. 'पाप करू नको!'") == ["ट", "नाही.", "'पाप करू नको!'"]


def test_the_cut_is_the_same_twice_and_the_same_as_the_frozen_file():
    source = SOURCE.read_text(encoding="utf-8")
    assert numbered(cut(source)) == numbered(cut(source))
    assert numbered(cut(source)).encode("utf-8") == FROZEN.read_bytes()


def test_nothing_of_the_book_is_lost_in_the_cut():
    """Every letter of the page's own text stands in the lines, in its order."""
    source = SOURCE.read_text(encoding="utf-8")
    body = source.split("'''", 1)[1].split("{{", 1)[0].replace("'''", "")
    assert "".join("".join(cut(source)).split()) == "".join(body.split())


def test_rows_are_read_back_by_number():
    assert read_rows("1\tअ\n2\tब\n") == {1: "अ", 2: "ब"}


def test_a_stop_inside_a_number_or_a_word_does_not_end_the_sentence():
    assert cut("'''ट'''\n\nतो ३.५ मैल गेला. परत आला.") == ["ट", "तो ३.५ मैल गेला.", "परत आला."]


# Night Two: the app has a part of its page only.


def test_night_two_is_cut_again_and_is_the_frozen_file_byte_for_byte():
    page = source_file(2).read_text(encoding="utf-8")
    assert rows_of(page, TAKEN[2]).encode("utf-8") == frozen_file(2).read_bytes()


def test_night_two_is_109_lines_from_355_to_463():
    lines = read_rows(frozen_file(2).read_text(encoding="utf-8"))
    assert list(lines) == list(range(355, 464)) and len(lines) == 109
    assert lines[355] == "\"मग अक्काच्या लग्नाचे काय झाले?'" and lines[356] == "रामने विचारले."
    assert lines[463].endswith("तितक्याच प्रेमाने करील तोच थोर.'")


def test_it_is_sentences_112_to_220_of_the_page_and_the_page_ends_there():
    sentences = cut(source_file(2).read_text(encoding="utf-8"))
    lines = read_rows(frozen_file(2).read_text(encoding="utf-8"))
    assert len(sentences) == 220 and list(lines.values()) == sentences[111:220]


def test_what_stands_before_the_part_is_in_no_file_of_lines():
    """The page's title says how the night ends, and what comes before the part is not told to anybody: it stays in the page as it was fetched."""
    before = [sentence for sentence in cut(source_file(2).read_text(encoding="utf-8"))[:111] if len(sentence) > 14]
    assert len(before) > 90
    for path in FOLDER.glob("*.tsv"):
        rows = [cell for row in path.read_text(encoding="utf-8").splitlines() for cell in row.split("\t")]
        assert not set(before) & set(rows), path.name


def test_the_page_of_night_two_is_the_one_that_was_cut():
    pages = json.loads((FOLDER / "source" / "pages.json").read_text(encoding="utf-8"))
    assert {name: page["revision"] for name, page in pages.items()} == {"contents": 36402, "night-01": 36416, "night-02": 36414}


def test_a_page_with_too_few_sentences_is_refused():
    with pytest.raises(Plain, match="sentence 220"):
        rows_of("'''ट'''\n\nएक. दोन.", TAKEN[2])


def test_the_command_cuts_the_night_it_is_told_and_writes_nothing_that_differs(monkeypatch, tmp_path, capsys):
    for night, says in (([], "night-01.mr.tsv: 354 lines, 1 to 354."), (["--night", "2"], "night-02.mr.tsv: 109 lines, 355 to 463.")):
        assert main(night) == 0 and says in capsys.readouterr().err
    other = tmp_path / "night-02.mr.tsv"
    other.write_text("355\tanother line\n", encoding="utf-8")
    monkeypatch.setattr("book.cut.frozen_file", lambda night, book: other)
    assert main(["--night", "2"]) == 1 and "frozen" in capsys.readouterr().err
    assert other.read_text(encoding="utf-8") == "355\tanother line\n"
