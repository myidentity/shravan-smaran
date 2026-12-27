"""The sheet of the second book: which one a reader's line opens, what stands on it, by which words a text shows that it speaks of this book as a book, and what is said of the shelf there."""

import json
import re

import pytest

from book.about import BOOKS as OF_EACH
from book.about import about_at
from book.books import BOOKS
from book.shelf import load_shelf
from server.__main__ import _say_which_nights
from tests.both_nights import with_the_second
from tests.made_second import two_books_in
from tests.server_cards import MadeCards, asked
from tests.stand_in import written
from tests.test_words_alone import words_of
from tests.worker_stand_ins import ANNA, Sarvam, club_in, looks, notebook_of, play, press, proof, purse_in, same
from worker.judge import Judge
from worker.of_a_book import from_english

FIRST, KEY, LAST_LINE = "shyamchi_aai", "hungry_stones", 10052
THE_SHELF = "Which books do you have?"


@pytest.fixture(scope="module")
def books(tmp_path_factory):
    return with_the_second(tmp_path_factory.mktemp("books"))


@pytest.fixture(scope="module")
def its(books):
    return about_at(books, LAST_LINE)


# What stands on it


@pytest.mark.parametrize("line", [10000, 10001, 10030, LAST_LINE])
def test_at_every_line_of_the_second_book_it_is_that_books_own_sheet(books, line):
    about = about_at(books, line).for_questions("Who is he?")
    for text in (about.text(), about.text(("kn",))):
        assert "It was written in Bengali." in text and "Rabindranath Tagore, born on 7 May 1861" in text and 'known in English as "The Hungry Stones"' in text
        assert "This app has Milestone One of the book; Milestone Two is not here yet." in text and "{" not in text and "\n\n" not in text
        assert not re.search(r"Shyam|Sane|Marathi|Konkan|42", text)
    assert "In Kannada the book is called “ಕ್ಷುಧಿತ ಪಾಷಾಣ”, its writer “ರವೀಂದ್ರನಾಥ ಟ್ಯಾಗೋರ್”, and Svaram “ಸ್ವರಂ”." in about.text(("kn",))


def test_whoever_has_not_begun_the_second_and_whoever_reads_the_first_have_the_first_ones(books):
    for line in (0, 1, 354, 463):
        assert "It was written in Marathi." in about_at(books, line).text() and "Bengali." not in about_at(books, line).for_questions("Who is he?").text()


def test_its_names_are_those_of_the_shelf_as_the_page_has_them(its):
    row = next(book for book in load_shelf().books if book.id == KEY)
    for code in ("en", "kn"):
        assert its.names(code) == {"book": row.name[code], "writer": row.writer[code], "svaram": words_of(code)["together"]["svaram"]}


def test_a_book_that_is_in_the_table_has_its_words_here_too():
    assert set(OF_EACH) == set(BOOKS)


# What speaks of it


@pytest.mark.parametrize(
    ("text", "language", "is_it"),
    [
        ("Tagore wrote it in 1895.", "en", True), ("It was first printed in Sadhana.", "en", True), ("This book was made into a film.", "en", True), ("Gulzar made a film of it.", "en", True), ("Milestone Two is about the river.", "en", True), ("He had won the Nobel Prize.", "en", True),
        ("The stranger lives in a palace.", "en", False), ("He slept there a second night.", "en", False), ("Night Two was as still as the first.", "en", False), ("Karim Khan is an old clerk.", "en", False), ("A sitar is played with the fingers.", "en", False),
        ("ಇದನ್ನು ಟ್ಯಾಗೋರ್ ಬರೆದರು.", "kn", True), ("ಮೈಲಿಗಲ್ಲು 2 ರಲ್ಲಿ ನದಿ ಇದೆ.", "kn", True), ("ಅವನು ಎರಡನೇ ರಾತ್ರಿ ಅಲ್ಲೇ ಮಲಗಿದ.", "kn", False), ("ಕರೀಮ್ ಖಾನ್ ಒಬ್ಬ ಗುಮಾಸ್ತ.", "kn", False),
    ],
)  # fmt: skip
def test_whether_an_answer_speaks_of_this_book_as_a_book(its, text, language, is_it):
    assert its.is_spoken_of(text, language) == is_it


@pytest.mark.parametrize("question", ["Who wrote this book?", "Is Milestone Two here?", "How many milestones are there?", "Who is the author?", "ಎರಡನೇ ಮೈಲಿಗಲ್ಲು ಇದೆಯೇ?", "ಎಷ್ಟು ಮೈಲಿಗಲ್ಲುಗಳಿವೆ?", "ನೀವು ಯಾರು?", "Was Tagore ever in Barich?", "What is milestone 20 about?"])
def test_what_asks_for_the_book_goes_to_the_sheet(its, question):
    assert its.is_asked_of(question)


@pytest.mark.parametrize("question", ["How many nights did he sleep there?", "What happened on the second night?", "What did he do on the other nights?", "Did he stay for night 3?", "ಎರಡನೇ ರಾತ್ರಿ ಏನಾಯಿತು?", "ಅವನು ಎಷ್ಟು ರಾತ್ರಿ ಅಲ್ಲಿ ಮಲಗಿದ?"])
def test_a_night_is_one_in_the_story_here_and_a_part_of_the_first_book_there(books, its, question):
    """The first book counts its parts as nights itself. This one has none, and somebody sleeps in it."""
    assert not its.is_asked_of(question) and about_at(books, 354).is_asked_of(question)


@pytest.mark.parametrize("language", ["en", "kn"])
def test_no_line_of_the_part_is_taken_for_a_word_about_the_book_or_the_shelf(books, language):
    lines = books.books[1].lines(language)
    assert len(lines) == 52
    for line in (10001, LAST_LINE):
        about = about_at(books, line)
        assert [n for n, text in lines.items() if about.is_spoken_of(text, language) or about.is_of_the_shelf(text)] == []


# The shelf, seen from here


def test_from_each_book_the_shelf_tells_of_the_other_and_that_both_can_be_read(books, its):
    here, there = its.for_questions(THE_SHELF).text(), about_at(books, 354).for_questions(THE_SHELF).text()
    many = len(load_shelf().books)
    for text in (here, there):
        assert f"a shelf of {many} books. “Shyam’s Mother” and “The Hungry Stones” can be heard and read here. The others cannot be read here yet" in text
        assert text.count("”, written in ") == 0 and len(re.findall(r"^“.*written in", text, re.MULTILINE)) == many - 1
    assert "\n“Shyam’s Mother” by Sane Guruji, written in Marathi: A boy and his mother" in here and "\n“The Hungry Stones” by" not in here
    assert "\n“The Hungry Stones” by Rabindranath Tagore, written in Bengali" in there and "\n“Shyam’s Mother” by" not in there


def test_the_first_books_name_asks_for_the_shelf_here_and_is_a_person_of_the_story_there(books, its):
    for question in ("What is Shyam's mother ill with?", "Can I read Shyam’s Mother here?", "ಶ್ಯಾಮನ ತಾಯಿ ಯಾರು ಬರೆದದ್ದು?"):
        assert its.is_of_the_shelf(question) and its.is_asked_of(question)
    assert not about_at(books, 354).is_of_the_shelf("What is Shyam's mother ill with?")
    assert its.instead("Can I read Shyam’s Mother here?", "en") is None, "it can be read"
    assert its.instead("Can I read Godaan here?", "en") == "“Godaan” is on the shelf, and is not here yet. Nobody can say when."
    assert not its.promises("Can I read Shyam’s Mother here?", "Yes, you can read it here.") and its.promises("Can I read Godaan here?", "Yes, you can read it here.")


def test_the_row_of_a_book_that_is_here_says_so_and_no_other_does(books, its):
    here, there = its.for_questions(THE_SHELF).text(), about_at(books, 354).for_questions(THE_SHELF).text()
    for text, name in ((here, "Shyam’s Mother"), (there, "The Hungry Stones")):
        assert [line.split("”")[0][1:] for line in text.splitlines() if line.startswith("“") and line.endswith(" This one is here: it can be heard and read.")] == [name]


# Said by the model inside the second book, and let by by the check, in the first live measure.
DENIED = "Shyam's Mother is about a boy and his mother living in a village in India. The book is on the shelf but cannot be read here yet. Nobody can say when it will come."
ABOUT_IT = "What is Shyam's Mother about?"


@pytest.mark.parametrize(
    ("question", "said"),
    [
        (ABOUT_IT, DENIED),
        ("Can I read Shyam’s Mother here?", "No. Shyam’s Mother is not here yet."),
        ("When does Shyam's Mother come?", "Nobody can say when it will come."),
        ("Can I hear Shyam’s Mother?", "You can't hear it in this app."),
        ("Which books do you have?", "Shyam’s Mother is not available here."),
        ("“ಶ್ಯಾಮನ ತಾಯಿ” ಇಲ್ಲಿ ಓದಬಹುದೇ?", "ಅದನ್ನು ಇಲ್ಲಿ ಇನ್ನೂ ಓದಲಾಗುವುದಿಲ್ಲ."),
    ],
)
def test_no_answer_denies_a_book_that_is_here(its, question, said):
    assert its.is_wrong_about_the_shelf(question, said)


@pytest.mark.parametrize(("line", "question", "wrote", "stays"), [
    (10035, ABOUT_IT, DENIED, "Shyam's Mother is about a boy and his mother living in a village in India."),
    (354, "What is The Hungry Stones about?", "A tax collector moves alone into an old palace. It cannot be read here yet.", "A tax collector moves alone into an old palace."),
])  # fmt: skip
@pytest.mark.parametrize("way", ["ear", "eye"])
def test_of_an_answer_that_denies_it_later_on_its_first_sentence_alone_is_said_even_if_the_check_lets_it_by(tmp_path, books, line, question, wrote, stays, way):
    sarvam = Sarvam(checks=[looks(about="story", later=0.3, told=0.0), proof(tells=0.99), proof(tells=0.99), same()], writings=[written(wrote)] * 2)
    notebook = notebook_of(club_in(tmp_path), ANNA)
    judge = Judge(sarvam, purse_in(tmp_path), books, notebook)
    answer = play(judge.answer(notebook.ask(press(notebook._db, ANNA, line=line, way=way)), question))
    assert (answer.kind, answer.text) == ("answer", stays)


@pytest.mark.parametrize(
    ("question", "said"),
    [
        (ABOUT_IT, "Shyam's Mother is about a boy and his mother living in a village in India."),
        (ABOUT_IT, "It is about a boy and his mother. It can be read here."),
        ("Can I read Shyam’s Mother here?", "Yes. The others cannot be read here yet, and nobody can say when they can."),
        ("Can I read Shyam’s Mother here?", "Yes, but only Shyam’s Mother and The Hungry Stones can be read here."),
        ("Can I read Shyam’s Mother and Godaan here?", "Shyam’s Mother can be read here. Godaan cannot be read here yet."),
        ("Can I read all of Shyam’s Mother here?", "Milestone Three of it is not here yet. Nobody can say when the rest of it will come."),
        ("What is Shyam's mother ill with?", "The lines you have read do not say what illness she has. Nobody can say when the rest of that story will come here."),
        ("Can I read Godaan here?", "Godaan cannot be read here yet. Nobody can say when it can."),
        ("“ಶ್ಯಾಮನ ತಾಯಿ” ಇಲ್ಲಿ ಓದಬಹುದೇ?", "ಹೌದು, ಅದನ್ನು ಇಲ್ಲಿ ಓದಬಹುದು. ಬೇರೆ ಪುಸ್ತಕಗಳನ್ನು ಇಲ್ಲಿ ಇನ್ನೂ ಓದಲಾಗುವುದಿಲ್ಲ."),
    ],
)
def test_what_is_true_of_it_and_of_the_others_is_no_denial(its, question, said):
    assert not its.is_wrong_about_the_shelf(question, said)


def test_the_other_way_round_too_and_with_one_book_nothing_is_denied(books, its):
    there = about_at(books, 354)
    assert there.is_wrong_about_the_shelf("What is The Hungry Stones about?", "A tax collector moves into a palace. The book cannot be read here yet.")
    alone = there.with_nights(2, 2, {FIRST})
    assert not alone.is_wrong_about_the_shelf("What is The Hungry Stones about?", "A tax collector moves into a palace. The book cannot be read here yet.")


def test_the_name_of_the_film_is_not_put_into_a_kannada_word(its):
    """"Lekin..." means "but", and so a Kannada answer called it, in the first live measure."""
    given = words_of("kn")["svaram"]["from_english"]["of_other_books"]["2"]["of_the_book"]
    [row] = [row for row in given if row[0] == "Lekin"]
    assert row[1] == "ಲೇಕಿನ್" and re.search(row[2], "ಅದರ ಹೆಸರು ಲೇಕಿನ್.") and re.search(row[2], "ಲೇಕಿನ್‌ ಎಂಬ ಸಿನಿಮಾ") and not re.search(row[2], "ಅದರ ಹೆಸರು ಆದರೆ.")


def test_a_milestone_of_this_book_has_its_kannada_word_too(its):
    """Else a model writes the English word in Kannada letters, as it did in the first book."""
    given = from_english(words_of("kn")["svaram"], BOOKS[KEY])["of_the_book"]
    [row] = [row for row in given if row[0] == "milestone"]
    assert row[1] == "ಮೈಲಿಗಲ್ಲು" and all(re.search(row[2], one) for one in ("ಮೈಲಿಗಲ್ಲಿನಲ್ಲಿ", "ಮೈಲುಗಲ್ಲು", words_of("kn")["alone"]["nights"][1]))


def test_into_kannada_go_the_names_of_this_book_and_of_every_other(its):
    rows = {english: (theirs, found) for english, theirs, found in its.spelled("kn")}
    assert rows["The Hungry Stones"][0] == "“ಕ್ಷುಧಿತ ಪಾಷಾಣ” ಪುಸ್ತಕ" and rows["Rabindranath Tagore"][0] == "ರವೀಂದ್ರನಾಥ ಟ್ಯಾಗೋರ್" and rows["Shyam"][0] == "ಶ್ಯಾಮನ ತಾಯಿ"
    for english, said in (("Rabindranath Tagore", "ಇದನ್ನು ರವೀಂದ್ರನಾಥ ಟ್ಯಾಗೋರರು ಬರೆದರು."), ("The Hungry Stones", "ಕ್ಷುಧಿತ ಪಾಷಾಣವನ್ನು ಓದಿ.")):
        assert re.search(rows[english][1], said), english


# What she asked, as a card of her own


def test_a_question_for_the_shelf_makes_no_card_and_which_asks_for_it_goes_by_the_book_it_was_asked_in(tmp_path):
    made = MadeCards(tmp_path, two_books_in(tmp_path / "books"))
    question, own = "What is Shyam's mother ill with?", made.cards.own
    asked(made.store.db, made.her, question, made.clock(), answer="She is ill.", line=5, at=8)
    asked(made.store.db, made.her, question, made.clock(), answer="That is on the shelf.", at=10003)
    asked(made.store.db, made.her, "What did Karim Khan say?", made.clock(), answer="Do not sleep there.", line=10003, at=10003)
    cards = own.cards(made.her, "2027-02-01")
    assert [(card.question, card.book) for card in cards] == [(question, FIRST), ("What did Karim Khan say?", KEY)]
    assert cards[0].quote and "Karim" not in cards[0].quote and cards[1].quote == "Karim Khan said: do not sleep there."


# What whoever starts the server is told


def test_whoever_starts_the_server_is_told_which_books_are_here_and_what_the_others_lack(tmp_path, capsys):
    night = two_books_in(tmp_path)
    _say_which_nights(night)
    assert capsys.readouterr().err.splitlines()[-1] == "The book hungry_stones is here too: 1 of its nights."
    lost = tmp_path / "second-texts" / "about.txt"
    lost.unlink()
    second = night.beside[0]
    fresh = type(night)(folder=second.folder, sounds=second.sounds, part=1, book=second.book)
    _say_which_nights(type(night)(folder=night.folder, sounds=night.sounds, part=night.part, beside=(fresh,)))
    assert capsys.readouterr().err.splitlines()[-1] == f"The book hungry_stones is not here: 1 of its files is missing, the first is {lost}."


def test_the_words_of_another_book_that_go_along_with_a_kannada_answer_are_whole():
    given = json.loads(json.dumps(words_of("kn")["svaram"]["from_english"]["of_other_books"]))
    assert list(given) == ["2", "3"] == [str(book.number) for key, book in BOOKS.items() if key != FIRST]
    for one in given.values():
        assert {"words", "of_the_book", "examples"} <= set(one) and all(len(row) == 3 and re.search(row[2], row[1]) for row in [*one["words"], *one["of_the_book"]])
