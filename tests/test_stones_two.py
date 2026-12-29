"""The second part of The Hungry Stones as it is made: cut and frozen, put into two languages, its names, who speaks it, what it is called. Every number is written out here."""

import hashlib
import json

import pytest

from book.books import BOOKS, Taken
from book.checks import fault_in
from book.cut import frozen_file, main as cut, numbered, read_rows
from book.names import FIXED_WORDS, JOINERS, found_in, load_names, names_file, names_for, spelling_pattern
from book.night import lines_in, numbers_of, part_in, second_read_file
from book.one_night import called_file
from book.printed import file_of, lines_of_a_printing, sentences_of
from book.prompts import TOLD, second_read_task, translate_task
from book.record import voices_of
from book.rows import as_rows, batches
from book.speaks import load_speaks, speaks_file
from book.voices import load_voices

BOOK = BOOKS["hungry_stones"]
TWO, NUMBERS = BOOK.nights[2], range(10053, 10101)
PAGES = [file_of(BOOK.folder, number).read_text(encoding="utf-8") for number in range(173, 197)]
SENTENCES = sentences_of(PAGES)
BENGALI, ONE = read_rows(frozen_file(2, BOOK).read_text(encoding="utf-8")), lines_in("bn", book=BOOK)
MADE_IN = ("en", "kn", "hi")


# ---- cut and frozen
def test_the_pages_are_cut_again_and_are_the_frozen_file_byte_for_byte():
    assert numbered(lines_of_a_printing(PAGES, TWO.taken), 10053).encode("utf-8") == frozen_file(2, BOOK).read_bytes()
    assert hashlib.sha256(frozen_file(2, BOOK).read_bytes()).hexdigest() == "767cfab335fd527d7b9675e40d519edaa2beab1458c687bef3c7b5fb6ae1a94b"
    assert cut(["--book", "hungry_stones", "--night", "2"]) == 0, "and the command finds the same"


def test_it_is_48_lines_from_10053_to_10100_right_after_the_first_part():
    assert list(BENGALI) == list(NUMBERS) == list(TWO.lines) and 40 <= len(BENGALI) == 48 <= 110
    assert TWO.parts == {1: NUMBERS} and TWO.read == 1 and BOOK.nights[1].lines[-1] + 1 == 10053
    assert BENGALI[10053].startswith("ইন্দ্রিয়ের ভ্রম মনে করিয়া") and BENGALI[10100].endswith("হা হা করিয়া হাসিয়া উঠিলাম।")


def test_it_is_sentences_45_to_79_of_the_story_and_each_stands_whole_in_its_lines():
    assert TWO.taken == Taken(first=45, last=79, line=10053, cut_into=48)
    assert "".join("".join(BENGALI.values()).split()) == "".join("".join(SENTENCES[44:79]).split())


def test_only_three_lines_are_longer_than_160_letters():
    assert {number: len(line) for number, line in BENGALI.items() if len(line) > 160} == {10058: 199, 10071: 205, 10083: 189}


def test_the_two_slips_of_the_printing_stand_as_they_are_printed():
    assert "দিলশুস্তার স্থির জলতল" in BENGALI[10068] and "শুস্কার জলের উপর" in BENGALI[10071]


def test_nothing_that_comes_after_the_two_parts_is_in_a_file_of_the_book():
    """It stays in the pages as those were fetched: no model is given it."""
    after = [sentence for sentence in SENTENCES[79:] if len(sentence) > 14]
    beside = [file for file in BOOK.folder.rglob("*") if file.is_file() and file.parent.name != "source" and file.suffix in (".tsv", ".txt", ".json", ".md")]
    assert len(after) > 110 and len(beside) > 20
    for file in beside:
        text = file.read_text(encoding="utf-8")
        assert [sentence for sentence in after if sentence in text] == [], file.name


# ---- names, and what the models are told
def test_no_name_is_new_in_it_and_two_of_the_nine_stand_in_it():
    names = load_names(names_file(BOOK))
    assert len(names) == 9
    assert {number: [name.spelled["en"] for name in found_in(number, line, names)] for number, line in BENGALI.items() if found_in(number, line, names)} == {10056: ["Shusta"], 10061: ["Swachchhatoya"]}


FIXED = FIXED_WORDS[("hungry_stones", "kn")]


def test_the_words_that_kannada_writes_the_same_stand_in_these_lines():
    where = {name.spelled["kn"]: [] for name in FIXED}
    for number, line in BENGALI.items():
        for name in found_in(number, line, FIXED):
            where[name.spelled["kn"]].append(number)
    assert where == {
        "ಅರಮನೆ": [10058, 10083], "ಸುಂಕ": [10074, 10098], "ಸಭಾಂಗಣ": [10084, 10086, 10088, 10093, 10100], "ಶುಸ್ತಾ": [10068, 10071], "ಹ್ಯಾಟ್": [10078, 10083, 10099], "ಜಟಕಾ": [10099],
        "ಜೀರುಂಡೆ": [10065], "ವರಾಂಡ": [10089, 10096], "ಸಾರಸ": [10096],
    }  # fmt: skip


def test_the_words_that_hindi_writes_the_same_stand_in_these_lines_of_both_parts():
    words, where = FIXED_WORDS[("hungry_stones", "hi")], {}
    for number, line in (ONE | BENGALI).items():
        for name in found_in(number, line, words):
            where.setdefault(name.spelled["hi"], []).append(number)
    assert where == {
        "महल": [10024, 10026, 10031, 10058, 10083], "महसूल": [10021, 10030, 10074, 10098], "रुई": [10021, 10025, 10074, 10098], "हॉल": [10084, 10086, 10088, 10093, 10100],
        "शुस्ता": [10068, 10071], "हैट": [10078, 10083, 10099], "टमटम": [10099], "झींगुर": [10065],
    }  # fmt: skip


def test_none_of_the_words_that_are_new_with_it_stands_in_a_line_of_the_first_part():
    """What the model was told for the first part, and what is asked of its text, is what it was: two words."""
    assert {number: [name.spelled["kn"] for name in found_in(number, line, FIXED)] for number, line in ONE.items() if found_in(number, line, FIXED)} == {
        10021: ["ಸುಂಕ"], 10024: ["ಅರಮನೆ"], 10026: ["ಅರಮನೆ"], 10030: ["ಸುಂಕ"], 10031: ["ಅರಮನೆ"]}


@pytest.mark.parametrize("language", MADE_IN)
def test_the_river_is_named_in_the_two_lines_in_which_the_printing_has_it_wrong(language):
    river = next(name for name in load_names(names_file(BOOK)) if name.spelled["en"] == "Shusta")
    assert all(spelling_pattern(river, language).search(JOINERS.sub("", lines_in(language, night=2, book=BOOK)[number])) for number in (10068, 10071))


def test_the_model_is_told_of_each_part_its_own_row_alone_and_nothing_that_comes_later():
    told = TOLD[BOOK.key].of_the_night
    assert list(told) == [1, 2] and "10001 to 10019" in told[1] and "women who go to bathe" in told[2] and "never that somebody was there" in told[2]
    for number, other in ((1, told[2]), (2, told[1])):
        for task in (translate_task("en", [10053], [], "", from_english=False, night=number, book=BOOK), second_read_task("kn", [], "", night=number, book=BOOK)):
            assert told[number] in task and other not in task


def test_the_rows_that_go_on_with_a_sentence_are_the_ones_it_is_told():
    going_on = [number for number in list(NUMBERS)[1:] if not BENGALI[number - 1].endswith("।")]
    assert going_on == [10056, 10058, 10062, 10065, 10067, 10069, 10074, 10089, 10094, 10095, 10096, 10099, 10100]
    assert ", ".join(map(str, going_on)) in TOLD[BOOK.key].of_the_night[2]


# ---- its texts
@pytest.mark.parametrize("language", MADE_IN)
def test_every_line_has_its_text_each_its_own_and_passes_every_check(language):
    lines = part_in(language, 1, night=2, book=BOOK)
    assert list(lines) == list(NUMBERS) and lines == lines_in(language, night=2, book=BOOK) and len(set(lines.values())) == 48
    assert {number: fault for number, line in lines.items() if (fault := fault_in(number, line, language, BENGALI, names_for(language, BOOK)))} == {}
    assert language == "hi" or not any("।" in line for line in lines.values())


def put_right(language):
    """The rows of the second-read file: {the line's number: (as it was, as it is, and by whom where it was not Sarvam's model)}."""
    rows = [row.split("\t") for row in second_read_file(language, BOOK.folder, 2).read_text(encoding="utf-8").splitlines()[1:]]
    return {int(number): tuple(more) for number, *more in rows}


HINDI_BY_HAND = [
    10053, 10055, 10056, 10060, 10061, 10062, 10066, 10067, 10068, 10071, 10073, 10074,
    10075, 10076, 10080, 10085, 10086, 10089, 10092, 10094, 10095, 10096, 10097, 10098,
]  # fmt: skip
BY_HAND = {"en": [10060, 10086, 10092], "kn": [10065, 10069, 10083, 10086, 10089, 10092, 10095, 10099], "hi": HINDI_BY_HAND}  # the lines that were still wrong after the paid passes
AS_SARVAM_LEFT_IT = {  # each whole text after the last paid pass, the capitals of two English lines and one full stop set by code
    "en": "271cf3928610a0e3e10c2ae3279489a0619413cf0c35ac3bd1ce9691e5dd9bbc",
    "kn": "f8904981669e84259b8bbc885cc1bb2f34458f86ac6b6efbaa3940c0a8256bdb",
    "hi": "9114207eb743bd537a5dda3cec5b0614ab7fe24b18834d73b04a947dec52ebdf",
}


@pytest.mark.parametrize("language", MADE_IN)
def test_these_lines_and_no_other_were_put_right_by_hand(language):
    """Taken back, they give the text to the letter as Sarvam's model left it. Ten at the most in English and in Kannada; the Hindi needed more."""
    rows, lines = put_right(language), lines_in(language, night=2, book=BOOK)
    by_hand = {number: row for number, row in rows.items() if len(row) > 2}
    before = "".join(f"{number}\t{by_hand[number][0] if number in by_hand else line}\n" for number, line in lines.items())
    assert rows and all(was != now == lines[number] for number, (was, now, *_) in rows.items())
    assert sorted(by_hand) == BY_HAND[language] and (language == "hi" or len(by_hand) <= 10) and all(by.startswith("hand") for *_, by in by_hand.values())
    assert hashlib.sha256(before.encode("utf-8")).hexdigest() == AS_SARVAM_LEFT_IT[language]


def test_the_readme_names_every_line_that_was_put_right_by_hand_and_who_chose_the_end():
    said = " ".join((BOOK.folder / "README.md").read_text(encoding="utf-8").split())
    assert all(f"| {number} |" in said for numbers in BY_HAND.values() for number in numbers)
    assert "An AI chose where the second part ends" in said and "sentences 45 to 79" in said


# ---- who speaks it
@pytest.mark.parametrize("language", MADE_IN)
def test_every_line_of_it_is_the_strangers_and_none_the_storytellers(language):
    """A line that the table leaves out would be read by the storyteller, who has nothing to say here."""
    voices, texts = load_voices(BOOK), {code: lines_in(code, night=2, book=BOOK) for code in MADE_IN}
    speaks = load_speaks(speaks_file(1, BOOK.folder, 2), numbers_of(1, 2, BOOK), voices, texts)
    assert speaks == {number: "stranger" for number in NUMBERS} and voices["stranger"] == "rustom_en_suspense"
    assert voices_of(BOOK, 2, 1, language, texts[language]) == {number: [("rustom_en_suspense", texts[language][number])] for number in NUMBERS}


# ---- who is who, and what it is called
def test_who_is_who_says_that_it_is_still_the_stranger_and_tells_nothing_of_what_happens():
    who = (BOOK.folder / "night-02.who.txt").read_text(encoding="utf-8")
    assert "the same stranger from its first line to its last" in who and "nobody in it has a name" in who
    assert not any(word in who for word in ("women", "bath", "hall", "river", "palace", "laugh", "Karim"))
    assert (BOOK.folder / "night-02.people.txt").read_text(encoding="utf-8") == "", "nobody lives in it under a name"


def test_a_model_is_told_to_say_what_only_seems_so_to_him_as_he_does():
    """One answer had the women bathe as a fact. The lines have it so, behind "it seemed as clearly as if I saw it, that" in the line before. Whoever is in the first part alone is not told this."""
    who = (BOOK.folder / "night-02.who.txt").read_text(encoding="utf-8")
    assert 'say "he seemed to hear" and "it seemed to him that"' in who and "never tell it as a thing that was there" in who
    assert "seemed" not in (BOOK.folder / "night-01.who.txt").read_text(encoding="utf-8")


def test_what_it_is_called():
    assert json.loads(called_file(BOOK.folder, 2).read_text(encoding="utf-8")) == {"en": "The great hall", "kn": "ದೊಡ್ಡ ಸಭಾಂಗಣ", "hi": "बड़ा हॉल"}
    assert "hall" in lines_in("en", night=2, book=BOOK)[10093] and "ಸಭಾಂಗಣ" in lines_in("kn", night=2, book=BOOK)[10093] and "हॉल" in lines_in("hi", night=2, book=BOOK)[10093]


def test_a_batch_holds_seven_of_its_lines():
    assert [len(some) for some in batches(NUMBERS, BOOK.at_once)] == [7, 7, 7, 7, 7, 7, 6] and as_rows(BENGALI, [10059]) == "10059\tআমাকে যেন লক্ষ্য করিল না।"
