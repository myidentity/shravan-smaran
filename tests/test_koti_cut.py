"""The third book, read from the scan of its printing and cut: which blocks are in it, where a word goes on over a line's end, what was put right. Every number
is written out here."""

import json
from copy import deepcopy

import pytest

from book import cut
from book.books import BOOKS, Taken
from book.cut import frozen_file, numbered, read_rows
from book.made import made_file, what_is_made
from book.sarvam import Plain
from book.scanned import blocks_in, lines_of_a_scan, page_file, paragraphs_of, read_table, table_file

BOOK = BOOKS["koti_chennaya"]
TAKEN = BOOK.nights[1].taken
PAGES = [json.loads(page_file(BOOK.folder, number).read_text(encoding="utf-8")) for number in range(1, 6)]
TABLE = read_table(BOOK, 1)
LINES = read_rows(frozen_file(1, BOOK).read_text(encoding="utf-8"))

# As they were read, and as they stand; the first seven are slips of the reading, the last two of the printer.
PUT_RIGHT = {
    "ಎಣ್ಮರಲ್ಲಿ": "ಎಣ್ಮೂರಲ್ಲಿ", "ಸಮಾಪದ": "ಸಮೀಪದ", "ಹೋಗುತ್ತಿದ್ದಾಗ": "ಹೋಗುತಿದ್ದಾಗ", "ಏಳ್ಳಲೆಗೆ": "ಏಳ್ಮಲೆಗೆ", "'ನನಗೆ": "ನನಗೆ", "ಬೇಕೋ?": "ಬೇಕೊ?",
    "ಹೋಗುತ್ತಿದ್ದ": "ಹೋಗುತಿದ್ದ", "ಇದಾ'ಳೆ": "ಇದಾಳೆ", "ನುಲ್ಲಯ": "ಮಲ್ಲಯ",
}  # fmt: skip


def with_table(change):
    table = deepcopy(TABLE)
    change(table)
    return table


def test_the_pages_are_cut_again_and_are_the_frozen_file_byte_for_byte():
    again = numbered(lines_of_a_scan(PAGES, TABLE, TAKEN), 20001)
    assert again.encode("utf-8") == frozen_file(1, BOOK).read_bytes()


def test_it_is_88_lines_from_20001_to_20088():
    assert list(LINES) == list(range(20001, 20089)) and len(LINES) == 88 and 50 <= len(LINES) <= 110
    assert TAKEN == Taken(first=1, last=83, line=20001, cut_into=88)
    assert LINES[20001].startswith("ಬಹು ಕಾಲದ ಹಿಂದೆ ತುಳುರಾಜ್ಯದ") and LINES[20088].endswith("ಚೆನ್ನಯ ಎಂತಲೂ ಇಬ್ಬರಿಗೂ ಹೆಸರು ಹಾಕಿದರು.")


def test_no_line_is_longer_than_151_letters():
    assert max(map(len, LINES.values())) == 151 == len(LINES[20007])


def test_what_the_page_has_at_its_head_and_foot_is_in_no_line():
    """The running heads of pages 2 to 5, the numbers of the pages, the printer's own mark at the foot of page 3."""
    out = [block["text"] for name, block in blocks_in(PAGES).items() if block["layout_tag"] in ("header", "footer", "page-number")]
    assert out == ["1", "2 ಕೋಟಿ ಚೆನ್ನಯ", "൩", "ದೇಯಿಬೈದಿಯ ಮದ್ದು 3", "1*", "4 ಕೋಟಿ ಚೆನ್ನಯ", "ಮಲ್ಲಯ ಬುದ್ಧಿವಂತ 5"]
    whole = " ".join(LINES.values())
    assert not any(character.isdigit() or character in "*൩" for character in whole)
    assert "ದೇಯಿಬೈದಿಯ ಮದ್ದು" not in whole and "ಕೋಟಿ ಚೆನ್ನಯ" not in whole


@pytest.mark.parametrize("name, tag", [("p2-b1", "header"), ("p1-b6", "footer"), ("p2-b6", "page-number")])
def test_a_head_a_foot_or_a_page_number_is_refused_even_where_the_table_names_it(name, tag):
    place = {"p1-b6": 2, "p2-b1": 2, "p2-b6": 6}[name]
    with pytest.raises(Plain, match=f"{name} is a {tag}"):
        lines_of_a_scan(PAGES, with_table(lambda table: table["blocks"].insert(place, name)), TAKEN)


def test_the_titles_are_left_out_by_hand_though_two_of_them_are_tagged_as_paragraphs():
    assert list(TABLE["left_out"]) == ["p1-b1", "p1-b2", "p1-b3"]
    assert [blocks_in(PAGES)[name]["layout_tag"] for name in TABLE["left_out"]] == ["headline", "paragraph", "paragraph"]
    assert not any("ಭಾಗ." in line or "ಪಡುಮಲೆಯಲ್ಲಿ." in line for line in LINES.values())


def test_a_block_that_is_neither_taken_nor_left_out_is_refused():
    """Otherwise a paragraph could be lost and nobody would know."""
    with pytest.raises(Plain, match="p1-b3"):
        lines_of_a_scan(PAGES, with_table(lambda table: table["left_out"].pop("p1-b3")), TAKEN)
    with pytest.raises(Plain, match="p3-b6"):
        lines_of_a_scan(PAGES, with_table(lambda table: table["blocks"].remove("p3-b6")), TAKEN)
    with pytest.raises(Plain, match="no block p9-b9"):
        lines_of_a_scan(PAGES, with_table(lambda table: table["blocks"].append("p9-b9")), TAKEN)


def test_blocks_out_of_their_order_are_refused():
    with pytest.raises(Plain, match="order"):
        lines_of_a_scan(PAGES, with_table(lambda table: table["blocks"].reverse()), TAKEN)


def test_of_103_line_ends_16_are_in_the_middle_of_a_word():
    named = [blocks_in(PAGES)[name]["text"] for name in TABLE["blocks"]]
    assert len(named) == 21 and sum(text.count("\n") for text in named) == 103 and len(TABLE["goes_on"]) == 16
    whole = " ".join(LINES.values())
    joined = [row["word"] for row in TABLE["goes_on"]]
    assert joined[0] == "ಸಮಾಪದ" and all(word in whole for word in joined[1:]) and "ಸಮೀಪದ" in whole
    assert not any(half in whole for half in ("ಜನ ರೆಲ್ಲಾ", "ಪೆರು ಮಾಳು", "ಸಮೀ ಪದ", "ಒಳ್ಳೆ ದುದು"))


def test_a_words_two_halves_must_give_the_word_that_the_table_names():
    with pytest.raises(Plain, match="p5-b5"):
        lines_of_a_scan(PAGES, with_table(lambda table: table["goes_on"][14].update(word="ಪೆರುಮಾಳನು")), TAKEN)
    with pytest.raises(Plain, match="line 40"):
        lines_of_a_scan(PAGES, with_table(lambda table: table["goes_on"][14].update(line=40)), TAKEN)


def test_without_its_row_a_broken_word_is_two_and_the_cut_is_not_the_frozen_one():
    table = with_table(lambda table: table["goes_on"].pop(2))
    assert "ಜನ ರೆಲ್ಲಾ" in " ".join(lines_of_a_scan(PAGES, table, TAKEN))


def test_a_sentence_runs_on_from_page_3_to_page_4_and_nowhere_else():
    assert TABLE["runs_on"] == [["p3-b7", "p4-b2"]] and LINES[20048].startswith("ನಡುವಿನಲ್ಲಿ ಇದ್ದದ್ದು ಕಾಲಿಗೆ ಇಳಿಯಿತು;")
    assert len(paragraphs_of(PAGES, TABLE)) == 20
    with pytest.raises(Plain, match="p2-b2"):
        lines_of_a_scan(PAGES, with_table(lambda table: table["runs_on"].append(["p2-b2", "p2-b4"])), TAKEN)


def test_nine_words_were_put_right_and_each_says_whose_slip_it_was():
    assert {row["read"]: row["stands"] for row in TABLE["put_right"]} == PUT_RIGHT and len(PUT_RIGHT) == 9
    assert [row["whose"] for row in TABLE["put_right"]] == ["Sarvam's"] * 7 + ["the printer's"] * 2 and all(row["why"] for row in TABLE["put_right"])


def test_nothing_else_of_the_reading_is_changed():
    """Letter for letter, white space apart: what was read, with the nine words in their places, is what the lines hold."""
    read = "".join("".join(blocks_in(PAGES)[name]["text"].split()) for name in TABLE["blocks"])
    for was, stands in PUT_RIGHT.items():
        read = read.replace(was, stands)
    assert read == "".join("".join(LINES.values()).split())


def test_words_to_put_right_must_stand_there_exactly_once():
    with pytest.raises(Plain, match="p1-b4"):
        lines_of_a_scan(PAGES, with_table(lambda table: table["put_right"][0].update(read="ಒಂದು")), TAKEN)
    with pytest.raises(Plain, match="p1-b4"):
        lines_of_a_scan(PAGES, with_table(lambda table: table["put_right"][0].update(read="ಯಾರೂ ಇಲ್ಲ")), TAKEN)


@pytest.mark.parametrize("what", ["goes_on", "put_right"])
def test_a_row_about_a_block_that_is_not_taken_is_refused(what):
    with pytest.raises(Plain, match="p1-b2"):
        lines_of_a_scan(PAGES, with_table(lambda table: table[what][0].update(block="p1-b2")), TAKEN)


def test_an_old_spelling_is_no_slip():
    whole = " ".join(LINES.values())
    assert all(old in whole for old in ("ಹಿಂದೆರಳುತಿದ್ದರು", "ನೋಡುತಿದ್ದನು", "ತಿರಿಗಿ", "ಒಳ್ಳೆದುದು", "ಬಲ್ಲಾಯನ", "ಕಂಬುಳದ"))
    assert "ಕೋಟೇಶ್ವರ ದೇವರೆ ಬದಿಕಲ್ಲು" in LINES[20087] and "ಚೆನ್ನಿಗ ದೇವರ ಬದಿಕಲ್ಲು" in LINES[20088], "the first is a doubt, and stands as the page has it"


def test_the_readme_names_every_word_that_was_put_right_and_every_place_where_the_typed_pages_differ():
    readme = (BOOK.folder / "README.md").read_text(encoding="utf-8")
    assert all(f"| {row['read']} | {row['stands']} | {row['whose']} |" in readme for row in TABLE["put_right"])
    right = [row.split(" | ")[1] for row in readme.split("### Where the reading and the typed pages differ")[1].split("## How it is made")[0].splitlines() if row.startswith("| 200")]
    whole = " ".join(LINES.values())
    assert len(right) == 20 and [word for one in right for word in one.split(", ") if word not in whole] == []
    assert "No reader of Kannada has checked" in readme


def test_what_is_said_to_be_made_of_it_says_where_the_kannada_comes_from():
    said = json.loads(made_file(1, BOOK).read_text(encoding="utf-8"))
    assert said == what_is_made(book=BOOK) and "The Kannada is the book's own text, read from a scan of its printing by AI" in said["about"] and "No reader of Kannada has checked either." in said["about"]


def test_too_few_sentences_or_another_number_of_lines_are_refused():
    with pytest.raises(Plain, match="sentence 84"):
        lines_of_a_scan(PAGES, TABLE, Taken(first=1, last=84, line=20001, cut_into=89))
    with pytest.raises(Plain, match="88 lines, and the table of the books has 87"):
        lines_of_a_scan(PAGES, TABLE, Taken(first=1, last=83, line=20001, cut_into=87))


def test_the_command_cuts_it_again_and_changes_nothing(capsys):
    before = frozen_file(1, BOOK).read_bytes()
    assert cut.main(["--book", "koti_chennaya"]) == 0
    assert "88 lines, 20001 to 20088" in capsys.readouterr().err and frozen_file(1, BOOK).read_bytes() == before
    assert table_file(BOOK.folder, 1).name == "night-01.scan.json"
