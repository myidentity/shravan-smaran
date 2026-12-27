"""What every model is told of the first book, to the letter: the fingerprints were taken of the code as it was before a second book could be read, and hold with that book beside it too.
They are older than the lines of Milestone One that were put right by hand (`tests/test_night_one_by_hand.py`), so those are taken back here: nothing but these lines has changed in what is told."""

import hashlib
from dataclasses import replace

import pytest

from book.about import about_at
from book.books import FIRST
from book.reading import Night
from tests.both_nights import PARTS, the_book_of
from tests.by_hand import the_folder_as_it_was
from tests.made_second import second_in
from tests.worker_stand_ins import ANNA, BINA, club_in, notebook_of, press
from worker.into_language import asked_to_put
from worker.smaran.given import for_the_part
from worker.smaran.languages import QUESTION_INTO, TITLE_INTO, words_for
from worker.smaran.proved import _of_points
from worker.smaran.read_back import _request_for
from worker.smaran.written import Card
from worker.told import sentences, told_to

ENGLISH = "Shyam's mother walks round the banyan tree on the new moon day. Bhaurao calls it a vow."
KANNADA = "ಶ್ಯಾಮನ ತಾಯಿ ಆಲದ ಮರಕ್ಕೆ ಪ್ರದಕ್ಷಿಣೆ ಹಾಕುತ್ತಾಳೆ."
FINGERPRINTS = {
    "asked at 252, en, by ear": "bce98a2fb6d2b7b0", "asked at 252, en, by eye": "4e16af05ce200762", "asked at 252, kn, by ear": "ee37eb547a1f5711",
    "asked at 252, kn, by eye": "2ce045c7b8a21afb", "asked at 354, en, by ear": "e40fb53f3e39db29", "asked at 354, en, by eye": "e31faaaf6d2356e5",
    "asked at 354, kn, by ear": "b56e22515de0e382", "asked at 354, kn, by eye": "1c33eb3a66aed816", "asked at 410, en, by ear": "eb3685c55f24696b",
    "asked at 410, en, by eye": "9e3d57a83714b018", "asked at 410, kn, by ear": "7c86cced6e74eec5", "asked at 410, kn, by eye": "16bd0aa68c0ed832",
    "the cards of night 1": "75f2b051426cd482", "a card of night 1 into Kannada": "1d2fa0fbfd861646", "a card of night 1 back in English": "96ac32f0d62fcdb7",
    "the cards of night 2": "ccb2a759a37282a1", "a card of night 2 into Kannada": "1d2fa0fbfd861646", "a card of night 2 back in English": "96ac32f0d62fcdb7",
    "an answer into Kannada": "42055cf30926236f", "the names of the sheet in Kannada": "f05fe590f135059f",
}  # fmt: skip


@pytest.fixture(scope="module", params=["alone", "with the second beside it"])
def book(request, tmp_path_factory):
    folder = tmp_path_factory.mktemp("first")
    book = the_book_of(2, folder, the_folder_as_it_was(folder / "texts"))
    if request.param != "alone":
        book = Night(folder=book.folder, sounds=book.sounds, part=PARTS[1], beside=(second_in(folder / "beside"),))
        assert len(book.books) == 2
    return book


def asked_at(folder, book, line, person, way):
    """Everything that is given for one question of hers with one before it in the same pause, and all that may be asked after it. In writing the line under an answer is chosen among fewer lines
    today, and the answer is proved by fewer (`test_worker_told.py`); how it is asked for is the same, and so it is asked here among all of them."""
    notebook = notebook_of(club_in(folder), person)
    before = notebook.ask(press(notebook._db, person, line=line, way=way))
    notebook.write_answer(notebook.write_question(before, "Who is Bhaurao?"), "answer", "He is Shyam's father.")
    given = told_to(notebook.ask(press(notebook._db, person, line=line, way=way)), "Why does she walk round it?", book, notebook)
    after = [given.once_more("Your mother is ill.", "Your mother"), given.without("Tukaram said so.", "Tukaram"), given.proof_of("She is ill."), given.proof_by_the_sheet("It is a book.")]
    among_all = replace(given, lines=book.up_to(line, "en"))
    return repr([given.to_write, given.state, given.questions, given.who, given.about, after, list(among_all.rests_on("She is ill."))])


def everything(folder, book):
    """{what it is: all of it}."""
    told = {}
    for line in (252, 354, 410):
        for person, way in ((ANNA, "ear"), (ANNA, "eye"), (BINA, "ear"), (BINA, "eye")):
            there = folder / f"{line}-{person}-{way}"
            there.mkdir()
            told[f"asked at {line}, {'en' if person == ANNA else 'kn'}, by {way}"] = asked_at(there, book, line, person, way)
    for night in book.nights:
        given = for_the_part(night)
        told[f"the cards of night {night.number}"] = repr((given.to_write, given.state, given.count, given.languages, given.author))
        words = words_for(night, "kn")
        told[f"a card of night {night.number} into Kannada"] = repr([asked_to_put(ENGLISH, "kn", words, task) for task in (QUESTION_INTO, TITLE_INTO)])
        told[f"a card of night {night.number} back in English"] = repr(_request_for(KANNADA, "kn", words["words"]))
    told["an answer into Kannada"] = repr(asked_to_put(ENGLISH, "kn", sentences(book, "kn")["from_english"]))
    told["the names of the sheet in Kannada"] = repr([about_at(book, 300).names("kn"), about_at(book, 300).with_nights(2, 1).text(("en", "kn"))])
    return told


def test_a_point_of_the_first_books_cards_is_checked_with_the_measured_questions():
    card = Card({}, {}, ({"en": "Shyam hid it."},), 5, "")
    asked = _of_points(card, [0], FIRST)
    assert [one["instructions"] for one in asked.values()] == [
        'A small card about this story says: "Shyam hid it." Do the lines tell this, of the same person or thing?',
        'Does "Shyam hid it." add a wish, a fear, a reason, a deed or words that no line tells, or give one person\'s to another?',
    ]


OF_THE_THIRD = "“Koti Chennaya” by Panje Mangesh Rao, written in Kannada: A chief treads on a thorn, and one woman alone can heal him."


def fingerprint(text):
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def test_every_model_is_told_of_the_first_book_what_it_was_told_before_there_was_a_second(tmp_path, book):
    told = {what: fingerprint(text) for what, text in everything(tmp_path, book).items()}
    assert len(told) == 20 and told == FINGERPRINTS


def test_who_asks_for_the_shelf_is_told_as_before_while_no_second_book_is_here(tmp_path):
    """With one here the shelf says that both can be read, and so does the other one's row, and only that differs. The fingerprint is older than the third book's row: with that row taken out
    it is the same to the letter."""
    question, told = "Which other books do you have?", {}
    first = the_book_of(2, tmp_path / "book", the_folder_as_it_was(tmp_path / "texts"))
    beside = Night(folder=first.folder, sounds=first.sounds, part=PARTS[1], beside=(second_in(tmp_path / "beside"),))
    for name, book in (("alone", first), ("both", beside)):
        told[name] = [about_at(book, 300).text(("en", "kn"))]
        for person, way in ((ANNA, "ear"), (BINA, "eye"), (BINA, "ear")):
            folder = tmp_path / f"{name}-{person}-{way}"
            folder.mkdir()
            notebook = notebook_of(club_in(folder), person)
            given = told_to(notebook.ask(press(notebook._db, person, line=300, way=way)), question, book, notebook)
            told[name] += [given.to_write, given.about, given.proof_by_the_sheet("Godaan.")]
    without = repr(told["alone"]).replace("a shelf of 21 books", "a shelf of 20 books")
    for its in (f"{OF_THE_THIRD}\\n", "“Koti Chennaya” is “ಕೋಟಿ ಚೆನ್ನಯ” by ಪಂಜೆ ಮಂಗೇಶರಾವ್; "):
        assert its in without
        without = without.replace(its, "")
    assert "Koti" not in without and fingerprint(without) == "3c72f47471e074a0"
    both = repr(told["both"]).replace("“Shyam’s Mother” and “The Hungry Stones” can be heard", "Only “Shyam’s Mother” can be heard")
    says_so = " This one is here: it can be heard and read."
    assert says_so in both and both.replace(says_so, "") == repr(told["alone"])
