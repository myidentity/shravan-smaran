"""The second book, fetched and cut: its pages joined to one text, its long sentences cut, its lines frozen. Every number is written out here."""

import json

import pytest

from book.books import BOOKS, Taken
from book.cut import frozen_file, numbered, read_rows
from book.printed import CUT_BEFORE, file_of, joined, lines_of_a_printing, pieces_of, sentences_of, without_markup
from book.sarvam import Plain
from tests.made_book import LONG, PAGES, WRITTEN, a_second_book

BOOK = BOOKS["hungry_stones"]
PAGES_OF_IT = [file_of(BOOK.folder, number).read_text(encoding="utf-8") for number in range(173, 197)]
LINES = read_rows(frozen_file(1, BOOK).read_text(encoding="utf-8"))
SENTENCES = sentences_of(PAGES_OF_IT)


def test_the_pages_are_cut_again_and_are_the_frozen_file_byte_for_byte():
    again = numbered(lines_of_a_printing(PAGES_OF_IT, BOOK.nights[1].taken), 10001)
    assert again.encode("utf-8") == frozen_file(1, BOOK).read_bytes()


def test_it_is_52_lines_from_10001_to_10052():
    assert list(LINES) == list(range(10001, 10053)) and len(LINES) == 52 <= 110
    assert LINES[10001].startswith("আমি এবং আমার আত্মীয় পূজার ছুটিতে") and LINES[10020].startswith("রাজ্যচালনা সম্বন্ধে")
    assert LINES[10052] == "পিছনে ফিরিয়া দেখিলাম, কেহ নাই।"


def test_only_two_lines_are_longer_than_160_letters():
    assert {number: len(line) for number, line in LINES.items() if len(line) > 160} == {10023: 182, 10028: 238}
    assert not any(place in LINES[number] for number in (10023, 10028) for place in ",;—"), "there is no place to cut them at"


def test_it_is_sentences_2_to_44_of_the_story_and_each_stands_whole_in_its_lines():
    assert len(SENTENCES) == 195 and BOOK.nights[1].taken == Taken(first=2, last=44, line=10001, cut_into=52)
    assert "".join("".join(LINES.values()).split()) == "".join("".join(SENTENCES[1:44]).split())


def test_neither_the_title_nor_what_comes_after_the_part_is_in_a_file_of_the_book():
    """They stay in the pages as those were fetched: no model is given them. What the second part has of them is in its own files alone."""
    others = [SENTENCES[0].rstrip("।"), *(sentence for sentence in SENTENCES[44:] if len(sentence) > 14)]
    assert len(others) > 145
    beside = [file for file in BOOK.folder.rglob("*") if file.is_file() and file.parent.name != "source" and file.suffix in (".tsv", ".txt", ".json", ".md") and not file.name.startswith("night-02.")]
    assert len(beside) > 15
    for file in beside:
        text = file.read_text(encoding="utf-8")
        assert [sentence for sentence in others[1:] if sentence in text] == [], file.name
    assert not any(others[0] in line for line in LINES.values())


def test_a_word_that_a_page_broke_is_one_word_again_and_a_word_with_a_hyphen_keeps_it():
    assert "মাশুল-কালেক্টরের" in LINES[10030] and "মাশুল- " not in joined(PAGES_OF_IT)
    whole = joined(PAGES_OF_IT)
    assert "প্রতিবিম্বের" in whole and "আলোড়িত" in whole and "প্রতি-" not in whole and "আলো-" not in whole


def test_a_sentence_runs_on_over_the_end_of_a_page():
    assert "আমাদের কোনরূপ অধিকার না থাকাতে" in LINES[10010] and "মজ্\u200cবুৎ লোক দেখিয়া" in LINES[10021]


def test_nothing_of_the_markup_is_left_and_nothing_is_put_right():
    assert not any(mark in line for line in LINES.values() for mark in ("{{", "}}", "<", ">", "\ufeff", "  "))
    assert "সে গান নাই শাদা পাথরের উপর" in LINES[10029], "the printing has no stop there"
    assert LINES[10037].endswith("চাপিয়া থাকিত") and LINES[10038].startswith("আমি যতটা পারিতাম"), "nor there, and it is cut"


def test_a_sentence_over_160_letters_is_cut_at_the_mark_nearest_its_middle():
    assert [len(piece) for piece in pieces_of(LONG)] == [103, 71] and pieces_of(LONG)[0].endswith(";")
    assert pieces_of("ক" * 159 + "।") == ["ক" * 159 + "।"] and pieces_of("ক, " * 53 + "ক") == ["ক, " * 53 + "ক"], "160 letters are not too many"
    assert len(pieces_of("ক, " * 53 + "কক")) == 2


def test_where_it_has_no_mark_it_is_cut_before_and_or_then_and_where_it_has_neither_it_stays():
    first, second = "ক" * 100, "এবং " + "খ" * 90 + "।"
    assert pieces_of(f"{first} {second}") == [first, second] and pieces_of(f"{first} তখন {'খ' * 90}") == [first, f"তখন {'খ' * 90}"]
    assert pieces_of(f"{first}; {second}") == [first + ";", second], "a mark comes before a word"
    assert pieces_of("ক" * 200) == ["ক" * 200] and pieces_of(f"{first}এবং {'খ' * 90}") == [f"{first}এবং {'খ' * 90}"], "a word inside a word is none"
    assert pieces_of("ক" * 90 + ";—" + "খ" * 90) == ["ক" * 90 + ";—", "খ" * 90], "two marks that stand together are one"
    assert CUT_BEFORE.search("যেন আমি যতটা পারি")


def test_a_piece_that_is_still_too_long_is_cut_again():
    parts = ["ক" * 100 + ",", "খ" * 100 + ",", "গ" * 100 + ",", "ঘ" * 100 + "।"]
    assert pieces_of(" ".join(parts)) == parts


def test_the_made_up_pages_give_their_seven_lines(tmp_path):
    taken = a_second_book(tmp_path).nights[1].taken
    assert dict(zip(range(10001, 10008), lines_of_a_printing(list(PAGES.values()), taken))) == WRITTEN
    assert without_markup(PAGES[7]).startswith("বইয়ের নাম।")


def test_pages_with_too_few_sentences_or_another_number_of_lines_are_refused():
    with pytest.raises(Plain, match="sentence 44"):
        lines_of_a_printing(["একটি কথা।"], BOOK.nights[1].taken)
    with pytest.raises(Plain, match="52 lines, and the table of the books has 53"):
        lines_of_a_printing(PAGES_OF_IT, Taken(first=2, last=44, line=10001, cut_into=53))


def test_the_pages_are_the_ones_that_were_cut_and_every_one_was_proofread_twice():
    pages = json.loads((BOOK.folder / "source" / "pages.json").read_text(encoding="utf-8"))
    assert list(pages) == ["title", *map(str, range(173, 197))] and pages["title"]["revision"] == 1624859
    assert [pages[str(number)]["revision"] for number in range(173, 178)] == [1505887, 1505889, 1505890, 1924706, 1956870]
    assert all('<pagequality level="4"' in page for page in PAGES_OF_IT)
    assert "from=১৭৩ to=১৯৬" in file_of(BOOK.folder, "title").read_text(encoding="utf-8")
