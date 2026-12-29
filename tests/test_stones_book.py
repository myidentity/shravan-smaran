"""The second book as it is made: its texts, its sound, who is in it, and each check of the book on a batch of its own lines that is known to be bad."""

import hashlib
import json

import pytest

from book import text
from book.books import BOOKS
from book.checks import fault_in
from book.languages import LANGUAGES
from book.ledger import Ledger
from book.made import made_file, what_is_made
from book.names import names_for
from book.night import lines_in, numbers_of, part_in, second_read_file, times_file
from book.record import voices_of
from book.rows import as_rows, batches, judge
from book.say import VOICE
from tests.stand_in import StandIn, written

BOOK = BOOKS["hungry_stones"]
NUMBERS, BENGALI = numbers_of(1, book=BOOK), lines_in("bn", book=BOOK)
MADE_IN = ("en", "kn", "hi")
MEASURED = {"en": 422, "kn": 483, "hi": 438}  # seconds of the part: 7 minutes 2, 8 minutes 3, and 7 minutes 18


@pytest.mark.parametrize("language", MADE_IN)
def test_every_line_has_its_text_and_each_its_own(language):
    lines = part_in(language, 1, book=BOOK)
    assert list(lines) == list(range(10001, 10053)) and lines == lines_in(language, book=BOOK)
    assert len(set(lines.values())) == 52, "two lines say the same"


@pytest.mark.parametrize("language", MADE_IN)
def test_every_line_passes_every_check(language):
    lines = lines_in(language, book=BOOK)
    assert {number: fault for number, line in lines.items() if (fault := fault_in(number, line, language, BENGALI, names_for(language, BOOK)))} == {}


@pytest.mark.parametrize("language", MADE_IN)
def test_every_line_starts_after_the_one_before_it(language):
    times = json.loads(times_file(language, 1, BOOK.folder).read_text(encoding="utf-8"))
    starts = list(times["starts"].values())
    assert list(times["starts"]) == [str(number) for number in range(10001, 10053)] and starts[0] == 0
    assert all(one < other for one, other in zip(starts, [*starts[1:], times["seconds"]]))


@pytest.mark.parametrize("language", MADE_IN)
def test_it_lasts_between_six_and_ten_minutes(language):
    seconds = json.loads(times_file(language, 1, BOOK.folder).read_text(encoding="utf-8"))["seconds"]
    assert 6 * 60 <= seconds <= 10 * 60 and int(seconds) == MEASURED[language]


def test_the_small_file_says_what_is_there():
    said = json.loads(made_file(1, BOOK).read_text(encoding="utf-8"))
    assert said == what_is_made(book=BOOK) and said["parts"] == {"1": {"lines": [10001, 10052]}}
    assert [code for code, one in said["languages"].items() if one["parts"]["1"]["sound"]] == list(MADE_IN)
    assert sorted(code for code, one in said["languages"].items() if one["parts"]["1"]["text"]) == sorted(["bn", *MADE_IN])


@pytest.mark.parametrize("language", MADE_IN)
def test_what_the_second_read_changed_stands_in_the_text(language):
    rows, lines = put_right(language), lines_in(language, book=BOOK)
    assert rows and all(was != now == lines[number] for number, (was, now, *_) in rows.items())


def put_right(language):
    """The rows of the second-read file: {the line's number: (as it was, as it is, and by whom where it was not Sarvam's model)}."""
    rows = [row.split("\t") for row in second_read_file(language, BOOK.folder).read_text(encoding="utf-8").splitlines()[1:]]
    return {int(number): tuple(more) for number, *more in rows}


HINDI_BY_HAND = [
    10001, 10002, 10005, 10006, 10007, 10009, 10010, 10013, 10014, 10018, 10019, 10022, 10024, 10028, 10029, 10030,
    10032, 10033, 10034, 10035, 10036, 10037, 10038, 10041, 10043, 10044, 10045, 10046, 10048, 10050, 10051,
]  # fmt: skip
BY_HAND = {"en": [10006, 10011, 10044], "kn": [10002, 10010, 10013, 10045], "hi": HINDI_BY_HAND}  # the lines that were still wrong after the paid passes
AS_SARVAM_LEFT_IT = {  # each whole text after the last paid pass
    "en": "710d37a25529504c702de99d239d022b66e0543a5eb831ca1417cfddb7bbd0d0",
    "kn": "19a784ae8fea7e7bdb6546545a6cda20e56cdf8c734cf2792eea7b0993b2b284",
    "hi": "04a62b67147835e2eb4c64a73ba88e098ee5c6a9b687ffb930d4f3916e6a8cdb",
}


@pytest.mark.parametrize("language", MADE_IN)
def test_these_lines_and_no_other_were_put_right_by_hand(language):
    """Taken back, they give the text to the letter as Sarvam's model left it."""
    by_hand = {number: row for number, row in put_right(language).items() if len(row) > 2}
    lines = lines_in(language, book=BOOK)
    before = "".join(f"{number}\t{by_hand[number][0] if number in by_hand else line}\n" for number, line in lines.items())
    assert sorted(by_hand) == BY_HAND[language] and all(by.startswith("hand") and was != now == lines[number] for number, (was, now, by) in by_hand.items())
    assert hashlib.sha256(before.encode("utf-8")).hexdigest() == AS_SARVAM_LEFT_IT[language]


def test_the_readme_names_every_line_that_was_put_right_by_hand():
    said = " ".join((BOOK.folder / "README.md").read_text(encoding="utf-8").split())
    assert all(f"| {number} |" in said for numbers in BY_HAND.values() for number in numbers) and "No reader of Bengali, of Kannada or of Hindi has read them" in said


def test_enough_lines_are_short_enough_to_stand_on_a_card():
    """Ninety letters have room there, in English and in Kannada."""
    english, kannada = (lines_in(language, book=BOOK) for language in ("en", "kn"))
    assert len([number for number in NUMBERS if max(map(len, (BENGALI[number], english[number], kannada[number]))) <= 90]) == 14


def test_the_line_of_shakespeare_stays_as_the_man_says_it():
    """A little wrong, and in English; in Kannada it is Kannada, and in Hindi Hindi."""
    assert "There happen more things in heaven and earth, Horatio, than are reported in your newspapers." in BENGALI[10007]
    assert "There happen more things in heaven and earth, Horatio, than are reported in your newspapers" in lines_in("en", book=BOOK)[10007]
    assert not any(letter.isascii() and letter.isalpha() for language in ("kn", "hi") for letter in lines_in(language, book=BOOK)[10007])


def test_who_is_who_says_that_two_people_say_i_and_names_neither():
    who = (BOOK.folder / "night-01.who.txt").read_text(encoding="utf-8")
    assert who.count("\"I\"") == 3 and "two kinsmen" in who and "that stranger himself" in who and "neither has a name" in who
    assert not any(word in who for word in ("Karim", "Barich", "palace", "Mahmud", "Tagore")), "somebody who has just begun is told it too"
    assert lines_in("en", book=BOOK)[10020][:20] in who, "the words with which the second begins"


def test_the_only_one_who_lives_in_it_under_a_name_is_the_old_clerk():
    people = (BOOK.folder / "night-01.people.txt").read_text(encoding="utf-8").splitlines()
    assert people == ["Karim Khan"] and "Karim Khan" in lines_in("en", book=BOOK)[10031]


def test_what_its_part_is_called():
    assert json.loads((BOOK.folder / "night-01.called.json").read_text(encoding="utf-8")) == {"en": "The white palace", "kn": "ಬಿಳಿಯ ಅರಮನೆ", "hi": "सफ़ेद महल"}


def test_in_hindi_too_the_stranger_begins_after_the_night_without_sleep():
    lines = lines_in("hi", book=BOOK)
    read = voices_of(BOOK, 1, 1, "hi", lines)
    assert {number: pieces for number, pieces in read.items() if number < 10020} == {number: [(VOICE, lines[number])] for number in range(10001, 10020)}
    assert {number: pieces for number, pieces in read.items() if number > 10019} == {number: [("rustom_en_suspense", lines[number])] for number in range(10020, 10053)}
    assert "नींद नहीं आई" in lines[10019] and "जूनागढ़" in lines[10020]


# The checks, each on lines of this book that are known to be bad.


def slipped(lines, numbers):
    """Every number is there and every line is a good one, but each carries the line before."""
    return {number: lines[max(number - 1, numbers[0])] for number in numbers}


@pytest.mark.parametrize("language", MADE_IN)
def test_a_batch_that_slipped_by_one_is_made_again_whole(tmp_path, language):
    numbers = batches(NUMBERS, BOOK.at_once)[1]
    english, right = lines_in("en", book=BOOK), lines_in(language, book=BOOK)
    bad = slipped(right, numbers)
    put_right = {number: right[number] for number in numbers if bad[number] != right[number]}
    client = StandIn([written(as_rows(bad)), written(as_rows(put_right)), written(as_rows(right, numbers)), written("OK")])
    maker = text.Maker(client, Ledger(tmp_path / "ledger.jsonl", 5), BENGALI, {} if language == "en" else english, [], tmp_path / "work", lambda s: None, book=BOOK)
    batch = maker.batch(language, numbers)
    assert len(numbers) == 7 and batch["slipped"] == 1 and batch["changed"] == {} and len(client.calls) == 4
    assert batch["lines"] == {number: right[number] for number in numbers}


def fault(number, line, language):
    return fault_in(number, line, language, BENGALI, names_for(language, BOOK))


def test_a_name_that_is_missing_or_spelled_otherwise_is_refused():
    assert "written Barich" in fault(10025, "The cotton market of Broach is far away.", "en") and "বরীচ" in fault(10025, "The market is far away.", "en")
    assert "ಬರೀಚ್" in fault(10025, "ಬರೋಚ್‌ನ ಹತ್ತಿ ಮಾರುಕಟ್ಟೆ ದೂರದಲ್ಲಿದೆ.", "kn") and fault(10025, "ಬರೀಚ್‌ನ ಹತ್ತಿ ಮಾರುಕಟ್ಟೆ ದೂರದಲ್ಲಿದೆ.", "kn") is None
    assert "Karim Khan" in fault(10031, "But old Karim warned me.", "en")


def in_kannada_letters(bengali):
    """A Bengali line with each letter moved to its place in the Kannada script: the two are laid out alike."""
    bn, kn = LANGUAGES["bn"].script, LANGUAGES["kn"].script
    return "".join(chr(ord(letter) - bn.start + kn.start) if ord(letter) in bn else letter for letter in bengali)


@pytest.mark.parametrize("number", [10002, 10016, 10033, 10036, 10041, 10052])
def test_its_bengali_only_spelled_in_kannada_letters_is_refused(number):
    assert fault(number, in_kannada_letters(BENGALI[number]), "kn") == "it was Bengali in Kannada letters, not Kannada; translate it into Kannada"


def test_a_line_that_is_empty_or_in_another_script_is_refused():
    assert "empty" in fault(10035, " ", "kn") and "script" in fault(10035, "ನಾನು so be it ಎಂದೆ.", "kn") and "script" in fault(10035, "I said তথাস্তু.", "en")


def test_a_number_that_is_missing_extra_or_of_the_first_book_is_seen():
    numbers = batches(NUMBERS, BOOK.at_once)[0]
    lines = {number: f"Line {number}." for number in numbers}
    assert numbers == list(range(10001, 10008)) and judge(as_rows(lines), numbers, lambda number, line: None) == (lines, {})
    good, faults = judge(as_rows(lines, numbers[1:]), numbers, lambda number, line: None)
    assert list(faults) == [10001] and list(good) == numbers[1:]
    for strange in (463, 10000, 10008):
        assert judge(f"{as_rows(lines)}\n{strange}\tOne line too many.", numbers, lambda number, line: None)[0] == {}


def test_lines_made_anew_change_nothing_in_the_folder_of_the_first_book(tmp_path):
    """The batches of both books are called by their numbers; each book's lie in a folder of its own."""
    first, own = BOOKS["shyamchi_aai"].kept_in(tmp_path, "text", 1), BOOK.kept_in(tmp_path, "text", 1)
    for there in (first, own):
        (there / "en").mkdir(parents=True)
    (first / "en" / "001-014.json").write_text("{}", encoding="utf-8")
    numbers = batches(NUMBERS, BOOK.at_once)[7]
    right = {number: lines_in("en", book=BOOK)[number] for number in numbers}
    client = StandIn([written(as_rows(right)), written("OK"), written(f"10052\t{right[10052]}"), written("10052\tI turned round: nobody was there.")])
    maker = text.Maker(client, Ledger(tmp_path / "ledger.jsonl", 5), BENGALI, {}, [], own, lambda s: None, book=BOOK)
    maker.batch("en", numbers)
    [batch] = maker.make_anew("en", [numbers], [10052])
    assert batch["lines"][10052] == "I turned round: nobody was there." and [file.name for file in (own / "en").iterdir()] == ["10050-10052.json"]
    assert (first / "en" / "001-014.json").read_text(encoding="utf-8") == "{}" and len(list(first.rglob("*.json"))) == 1


def test_a_danda_that_came_over_from_the_bengali_is_the_full_stop_of_the_language(tmp_path):
    batch = {"lines": {10001: "ಅವರು ಬಂದರು।", 10002: "ಅವರು ಹೋದರು."}, "changed": {10001: ["ಅವನು ಬಂದನು।", "ಅವರು ಬಂದರು।"]}}
    text.write_part("kn", 1, [batch], tmp_path, book=BOOK)
    assert lines_in("kn", tmp_path, book=BOOK) == {10001: "ಅವರು ಬಂದರು.", 10002: "ಅವರು ಹೋದರು."}
    assert second_read_file("kn", tmp_path).read_text(encoding="utf-8").splitlines()[1] == "10001\tಅವನು ಬಂದನು.\tಅವರು ಬಂದರು."
    text.write_part("kn", 1, [batch], tmp_path)
    assert lines_in("kn", tmp_path)[10001] == "ಅವರು ಬಂದರು।", "in the first book, which has full stops, nothing is changed"
    assert not any("।" in line for language in ("en", "kn") for line in lines_in(language, book=BOOK).values())


def test_the_hindi_ends_a_sentence_with_its_own_stop_where_the_bengali_does():
    """The model wrote two of them behind one line."""
    for night in (1, 2):
        bengali, hindi = (lines_in(language, night=night, book=BOOK) for language in ("bn", "hi"))
        assert hindi and [number for number, line in hindi.items() if "." in line or "।।" in line or bengali[number].endswith("।") > line.endswith("।")] == []
