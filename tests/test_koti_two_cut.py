"""The third book's second milestone, cut from pages 6 to 9 of the same scan: which blocks are in it, where a word goes on over the end of a line and of a page, what was put right. Every
number is written out here."""

import json
from copy import deepcopy

import pytest

from book import cut
from book.books import BOOKS, Taken
from book.cut import frozen_file, numbered, read_rows
from book.sarvam import Plain
from book.scanned import blocks_in, lines_of_a_scan, page_file, paragraphs_of, read_table

BOOK = BOOKS["koti_chennaya"]
TAKEN = BOOK.nights[2].taken
PAGES = [json.loads(page_file(BOOK.folder, number).read_text(encoding="utf-8")) for number in range(6, 10)]
TABLE = read_table(BOOK, 2)
LINES = read_rows(frozen_file(2, BOOK).read_text(encoding="utf-8"))
WHOLE = " ".join(LINES.values())

# As they were read, and as they stand. The minister's title four times: his name is known by its letters.
PUT_RIGHT = [
    ("ಚೆಂಡಾಟವನ್ನೂ", "ಚೆಂಡಾಟವನ್ನೊ"), ("ಬಿಲ್ಲಾಟವನ್ನೂ", "ಬಿಲ್ಲಾಟವನ್ನೊ"), ("ಆಡುತ್ತಿದ್ದರು", "ಆಡುತಿದ್ದರು"), ("ಆಟವಾಡುತ್ತಿದ್ದರು", "ಆಟವಾಡುತಿದ್ದರು"), ("ಬುದ್ದಿವಂತನು", "ಬುದ್ಧಿವಂತನು"),
    ("ತಂದೇವು-", "ತಂದೇವು—"), ("ಗದ್ದೆಯು ಬುದ್ದಿವಂತನಿಗೆ", "ಗದ್ದೆಯು ಬುದ್ಧಿವಂತನಿಗೆ"), ("ಬಿಲ್ಲವರು ಬುದ್ದಿವಂತನಿಗೆ", "ಬಿಲ್ಲವರು ಬುದ್ಧಿವಂತನಿಗೆ"), ("ಬೈನ", "ಬೈಲಿನ"), ("ಸವಿಾಪಿಸಿತು", "ಸಮೀಪಿಸಿತು"),
    ("ಬುದ್ದಿವಂತನು", "ಬುದ್ಧಿವಂತನು"), ("ಹೋಗುತ್ತಿದ್ದನು", "ಹೋಗುತಿದ್ದನು"), ("ಬಂದು-", "ಬಂದು—"), ("'ಅವನು", "ಅವನು"), ("ಎತ್ತಾಯಿತು", "ಉತ್ತಾಯಿತು"), ("ಬುದ್ದಿವಂತನಿಗೆ", "ಬುದ್ಧಿವಂತನಿಗೆ"),
    ("ನಾಲೈತ್ತುಗಳನ್ನು", "ನಾಲ್ಕೆತ್ತುಗಳನ್ನು"),
]  # fmt: skip


def with_table(change):
    table = deepcopy(TABLE)
    change(table)
    return table


def test_the_pages_are_cut_again_and_are_the_frozen_file_byte_for_byte():
    assert numbered(lines_of_a_scan(PAGES, TABLE, TAKEN), 20089).encode("utf-8") == frozen_file(2, BOOK).read_bytes()


def test_it_is_64_lines_from_20089_to_20152_and_goes_on_where_the_first_milestone_ends():
    assert list(LINES) == list(range(20089, 20153)) and len(LINES) == 64 and 50 <= len(LINES) <= 110
    assert TAKEN == Taken(first=1, last=57, line=20089, cut_into=64) and list(BOOK.nights[1].lines)[-1] == 20088
    assert LINES[20089].startswith("ಮಕ್ಕಳಿಗೆ ನಾಮಕರಣವಾದ ತರುವಾಯ") and LINES[20152].endswith("ಬಾಳೆಯ ಪೂಕರೆಯನ್ನು ಹಾಕಿದರು.")


def test_no_line_is_longer_than_151_letters():
    assert max(map(len, LINES.values())) == 151 == len(LINES[20102])


def test_it_stops_before_the_paragraph_after_the_sowing_and_long_before_the_insult_and_the_killing():
    assert TABLE["blocks"][-1] == "p9-b5" and "p9-b6" in blocks_in(PAGES) and "ಬಿತ್ತಿದ ಗದ್ದೆಯಲ್ಲಿ ಅಗೆಯು" not in WHOLE
    assert not any(word in WHOLE for word in ("ಬಿಲ್ಲರ ಕುಟ್ಟಿಗೆ", "ಸುರಗಿ", "ನೆತ್ತರ"))


def test_what_the_page_has_at_its_head_is_in_no_line():
    out = [block["text"] for block in blocks_in(PAGES).values() if block["layout_tag"] in ("header", "footer", "page-number")]
    assert out == ["6 ಕೋಟಿ ಚೆನ್ನಯ", "ಚೆಂಡಾಟದ ಜಗಳ 7", "8 ಕೋಟಿ ಚೆನ್ನಯ", "ಪಡುಮಲೆಯ ಕಂಬುಳ 9"]
    assert not any(character.isdigit() for character in WHOLE) and "ಚೆಂಡಾಟದ ಜಗಳ" not in WHOLE and "ಪಡುಮಲೆಯ ಕಂಬುಳ" not in WHOLE


def test_every_paragraph_is_taken_and_one_that_is_passed_over_without_a_reason_is_refused():
    assert TABLE["left_out"] == {} and len(TABLE["blocks"]) == 14
    with pytest.raises(Plain, match="passes over block p7-b5"):
        lines_of_a_scan(PAGES, with_table(lambda table: table["blocks"].remove("p7-b5")), TAKEN)


def test_of_91_line_ends_12_are_in_the_middle_of_a_word_and_one_page_ends_in_one():
    texts = {name: blocks_in(PAGES)[name]["text"] for name in TABLE["blocks"]}
    assert sum(text.count("\n") for text in texts.values()) == 91
    at_a_page = [row for row in TABLE["goes_on"] if row["line"] == texts[row["block"]].count("\n") + 1]
    assert len(TABLE["goes_on"]) == 13 and [row["word"] for row in at_a_page] == ["ಕೇಳಿಕೊಳ್ಳುವುದಕ್ಕಾಗಿ"]
    assert all(row["word"].replace("ತಂದೇವು-", "ತಂದೇವು—") in WHOLE for row in TABLE["goes_on"])
    assert not any(half in WHOLE for half in ("ತಿಳಿಯ ಲಿಲ್ಲ", "ಸೋದರ ಮಾವ", "ಹಿಂದೆರಳಿ ದನು", "ಮನೆಯವ ರಿಗೂ", "ಮಂಗಳ ವಾರ", "ಕಂಬು ಳಕ್ಕೂ", "ಮುಗಿದ ದ್ದನ್ನು", "ಎಳ ನೀರು", "ಕಳುಹಿಸಿ ದ್ದಾಯಿತು"))


def test_the_word_over_the_end_of_page_7_is_one_word_and_without_its_row_it_is_two():
    assert "ಮುಹೂರ್ತ ಕೇಳಿಕೊಳ್ಳುವುದಕ್ಕಾಗಿ ತನ್ನ ಮನೆಯಿಂದ" in LINES[20122] and TABLE["runs_on"] == [["p7-b6", "p8-b2"]] and len(paragraphs_of(PAGES, TABLE)) == 13
    without = with_table(lambda table: table["goes_on"].pop(6))
    assert "ಕೇಳಿಕೊಳ್ಳುವು ದಕ್ಕಾಗಿ" in lines_of_a_scan(PAGES, without, TAKEN)[33]


def test_seventeen_places_were_put_right_and_each_says_whose_slip_it_was():
    assert [(row["read"], row["stands"]) for row in TABLE["put_right"]] == PUT_RIGHT and len(PUT_RIGHT) == 17
    assert [row["block"] for row in TABLE["put_right"] if row["whose"] == "the printer's"] == ["p7-b6", "p8-b2"]
    assert {row["whose"] for row in TABLE["put_right"]} == {"Sarvam's", "the printer's"} and all(row["why"] for row in TABLE["put_right"])


def test_nothing_else_of_the_reading_is_changed():
    """Letter for letter, white space apart: what was read, with those words in their places, is what the lines hold."""
    read = ""
    for name in TABLE["blocks"]:
        text = "".join(blocks_in(PAGES)[name]["text"].split())
        for row in TABLE["put_right"]:
            if row["block"] == name:
                text = text.replace("".join(row["read"].split()), "".join(row["stands"].split()))
        read += text
    assert read == "".join(WHOLE.split())


def test_an_old_spelling_is_no_slip_and_what_is_doubted_stands_as_the_page_has_it():
    assert all(old in WHOLE for old in ("ಕೊಬರಿ", "ನನೆಹಾಕಿ", "ಕಂಬುಳದ", "ಹೋಗುತಿತ್ತು", "ಕೈಯಲ್ಲಿಬಿತ್ತು"))
    assert "ಸದಾ ಸಾರ್ವದಾ" in LINES[20114] and "ಒಂದು ಕಾಣಿಕ ಕೊಡಬೇಕು" in LINES[20117]


def test_the_command_cuts_it_again_and_changes_nothing(capsys):
    before = frozen_file(2, BOOK).read_bytes()
    assert cut.main(["--book", "koti_chennaya", "--night", "2"]) == 0
    assert "64 lines, 20089 to 20152" in capsys.readouterr().err and frozen_file(2, BOOK).read_bytes() == before


def test_the_readme_names_every_place_that_was_put_right_and_every_word_in_which_the_typed_pages_differ():
    whole = (BOOK.folder / "README.md").read_text(encoding="utf-8").split("## Milestone Two: pages 6 to 9")[1]
    assert all(f"| {row['read']} | {row['stands']} | {row['whose']} |" in whole for row in TABLE["put_right"])
    rows = [row.strip("| ").split(" | ") for row in whole.split("**In the other sixteen the reading is right:**")[1].split("\n\n")[1].splitlines()[2:]]
    typed = " ".join((BOOK.folder / "source" / "typed" / f"{number}.wikitext").read_text(encoding="utf-8") for number in range(15, 19))
    assert sum(len(read.split(", ")) for _, read, _ in rows) == 16
    for line, read, other in rows:
        assert all(word in LINES[int(line)] for word in read.split(", ")) and all(word in typed for word in other.split(", ")), line
    right = [row.strip("| ").split(" | ") for row in whole.split("| Line | As it was read | As it stands |")[1].split("\n\n")[0].splitlines()[2:]]
    assert len(right) == 17 and all(stands in LINES[int(line)] for line, _, stands, *_ in right)
    assert "An AI chose where it ends" in whole and "no reader of Kannada" in whole
