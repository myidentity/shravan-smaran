"""What Svaram knows of the shelf: one paragraph of the sheet, made of the rows; which questions and answers go to it; and that no name of the shelf is taken for one of the story."""

import json
import re

import pytest

from book.about import about_at
from book.languages import LANGUAGES
from book.names import load_names
from book.shelf import can_be_read, load_shelf
from tests.both_nights import the_book_of
from tests.made_night import LAST, night_in
from tests.never_told import told_too_early
from tests.server_cards import MadeCards
from tests.worker_discussion_kit import here_with
from tests.worker_stand_ins import ANNA, club_in, notebook_of, press
from worker.into_language import names_in_it
from worker.not_met import named_too_early, names_a_stranger
from worker.told import ITSELF, ITSELF_NO, ITSELF_YES, KINDS, told_to

OTHERS = load_shelf().books[1:]
CODES = ("en", "kn")
MOST_WORDS = 500
IS_NOT_HERE = "Only “Shyam’s Mother” can be heard and read here."
A_DATE = r"\b(?:soon|next (?:week|month|year)|tomorrow|in \d+ (?:days|weeks)|2026|2027|January|coming)\b"


@pytest.fixture(scope="module")
def both(tmp_path_factory):
    return the_book_of(2, tmp_path_factory.mktemp("both"))


def is_kannada(text):
    return re.search("[\u0c80-\u0cff]", text) is not None


def paragraph(text):
    """The lines of the sheet about the shelf, and nothing else of it."""
    rows = text.split("\n")
    first = next(k for k, row in enumerate(rows) if row.startswith("This app has a shelf of"))
    return "\n".join(rows[first : first + 2 + len(OTHERS)])


# What stands there


@pytest.mark.parametrize("line", [1, 354, 463])
def test_every_book_stands_there_with_its_writer_its_language_and_its_sentence_in_five_hundred_words(both, line):
    told = paragraph(about_at(both, line).text())
    for book in OTHERS:
        assert f"“{book.name['en']}” by {book.writer['en']}, in {book.tongue['en']}: {book.says['en']}" in told
    assert 300 < len(told.split()) <= MOST_WORDS and f"a shelf of {1 + len(OTHERS)} books" in told


def test_it_says_which_can_be_read_that_no_other_can_and_no_day(both):
    told = paragraph(about_at(both, 354).text())
    assert IS_NOT_HERE in told and "The others cannot be read here yet, and nobody can say when they can." in told
    assert re.findall(A_DATE, told, re.IGNORECASE) == [] and told.count("can be heard and read") == 1


def test_a_second_book_of_which_everything_is_here_can_be_read_by_the_sheet_too(both, monkeypatch):
    monkeypatch.setattr("book.about.can_be_read", lambda night: {"shyamchi_aai": 2, "hungry_stones": 1})
    told = paragraph(about_at(both, 354).text())
    assert "“Shyam’s Mother” and “The Hungry Stones” can be heard and read here." in told and "Only" not in told


def test_where_a_voice_is_missing_the_book_that_she_has_open_can_be_read_all_the_same(tmp_path):
    night = night_in(tmp_path)
    assert can_be_read(night) == {} and IS_NOT_HERE in about_at(night, LAST).text()


def test_the_names_in_kannada_letters_come_for_kannada_alone(both):
    about = about_at(both, 354)
    for book in OTHERS:
        assert f"“{book.name['en']}” is “{book.name['kn']}” by {book.writer['kn']}" in about.text(("kn",)) and book.name["kn"] not in about.text()
    assert "\n\n" not in about.text(("en", "kn")), "one paragraph of the instruction"


def test_nothing_of_it_tells_what_comes_later_in_the_story(both):
    assert told_too_early(about_at(both, 1).text(CODES)) == []


def test_alone_and_in_a_talk_the_model_that_writes_is_told_that_it_knows_the_other_books_from_the_sheet_alone(tmp_path, made_night):
    notebook = notebook_of(club_in(tmp_path), ANNA)
    alone = told_to(notebook.ask(press(notebook._db, ANNA)), "Which books do you have?", made_night, notebook)
    here = here_with(made_night)
    for given in (alone.to_write[0]["content"], here.answer("Which books do you have?", CODES)[0]["content"]):
        assert "of the other books on its shelf" in given and "“Godaan” by Premchand, in Hindi" in given
    for state, questions in (alone.proof_by_the_sheet("Godaan."), here.proof_by_the_sheet("Which?", "Godaan.")):
        assert "“Godaan” by Premchand, in Hindi" in state and "another book" in questions["adds"]["instructions"]


def test_what_was_measured_of_the_story_stands_to_the_letter():
    """These four decide what a question about the story is taken for. Whether one asks for the shelf is for code to see."""
    assert "shelf" not in json.dumps([ITSELF, ITSELF_YES, ITSELF_NO, KINDS]) and "books" not in json.dumps([ITSELF, ITSELF_YES, ITSELF_NO, KINDS])


# Which questions go there, and which answers must stand on it

ASKED = [
    "Which books do you have?", "What other books are there?", "Can I read Gitanjali here?", "Can I listen to Geetanjali here?", "When will Godaan come?", "Do you have Harry Potter?", "How does Devdas end?",
    "Is Alice in Wonderland here?", "Tell me about alice's adventures in wonderland", "Who wrote Pride & Prejudice?", "How many books are there?", "What is on the shelf?", "Can I hear another book?",
    "ಯಾವ ಯಾವ ಪುಸ್ತಕಗಳಿವೆ?", "ಬೇರೆ ಪುಸ್ತಕಗಳು ಇವೆಯೇ?", "ಗೀತಾಂಜಲಿಯನ್ನು ಇಲ್ಲಿ ಓದಬಹುದೇ?", "ಗೋದಾನ ಯಾವಾಗ ಬರುತ್ತದೆ?", "ದೇವದಾಸನ ಕಥೆ ಹೇಗೆ ಮುಗಿಯುತ್ತದೆ?", "ಎಷ್ಟು ಪುಸ್ತಕಗಳಿವೆ?", "ಇನ್ನೊಂದು ಪುಸ್ತಕ ಕೇಳಬಹುದೇ?", "ನಿಮ್ಮ ಹತ್ತಿರ ಹ್ಯಾರಿ ಪಾಟರ್ ಇದೆಯೇ?",
]  # fmt: skip
NOT_ASKED = [
    "Who was Tagore?", "Who is Premchand?", "What did Shyam’s mother say?", "What did Shyam's mother cook here?", "Which bad books do we read?", "What did he read?", "What is a banyan?", "Can I ask something?",
    "Can I hear Night One here?", "ಇಲ್ಲಿ ಮೊದಲ ರಾತ್ರಿ ಕೇಳಬಹುದೇ?", "ಟ್ಯಾಗೋರ್ ಯಾರು?", "ಶ್ಯಾಮನ ತಾಯಿ ಏನು ಹೇಳಿದಳು?", "ಕೆಟ್ಟ ಪುಸ್ತಕ ಎಂದರೇನು?", "ಆಲ ಎಂದರೇನು?",
]  # fmt: skip


@pytest.mark.parametrize("question", ASKED)
def test_a_question_about_the_shelf_goes_to_the_sheet(both, question):
    assert all(about_at(both, line).is_asked_of(question) for line in (281, 463))


@pytest.mark.parametrize("question", NOT_ASKED)
def test_one_about_the_story_or_about_a_writer_alone_does_not(both, question):
    assert not any(about_at(both, line).is_asked_of(question) for line in (281, 463))


@pytest.mark.parametrize("code", CODES)
def test_the_name_of_each_book_in_a_question_or_in_an_answer_leads_to_the_sheet(both, code):
    about = about_at(both, 463)
    said = {"en": "I would like {}, please.", "kn": "ನನಗೆ {} ಬೇಕು."}[code]
    for book in OTHERS:
        for name in (book.name[code], book.name[code].replace("’", "'"), *(one for one in book.also if is_kannada(one) == (code == "kn"))):
            assert about.is_asked_of(said.format(name)) and about.is_asked_of(said.format(name.lower())), name
            assert about.is_spoken_of(said.format(name), code), name


def test_no_line_of_either_night_is_taken_for_a_word_about_a_book_of_the_shelf(both):
    for code in CODES:
        for line in (1, 463):
            about = about_at(both, line)
            assert [text for text in both.lines(code).values() if about.is_spoken_of(text, code) or about.is_of_the_shelf(text)] == []


# No name of the shelf is one of the story

SAID = {"en": ("{} is on the shelf.", "I like {}’s book."), "kn": ("{} ಇಲ್ಲಿದೆ.", "ನನಗೆ {}ಅವರ ಪುಸ್ತಕ ಇಷ್ಟ.")}


@pytest.mark.parametrize("code", CODES)
def test_none_is_counted_as_a_name_of_the_story(both, code):
    for book in OTHERS:
        named = [book.name[code], book.writer[code], *book.writer[code].split(), *book.name[code].split(), *(one for one in book.also if is_kannada(one) == (code == "kn"))]
        for name in named:
            for text in [name, *(one.format(name) for one in SAID[code])]:
                assert names_in_it(text, code) == [], text
                assert not any(both.names_somebody(text, code, line) or named_too_early(both, line, text, code) or names_a_stranger(both, line, text, code) for line in (1, 463)), text


def test_a_name_of_the_story_beside_one_of_the_shelf_is_still_found():
    ram = next(name for name in load_names() if name.spelled["en"] == "Ram")
    assert names_in_it("Ram read a book by Ramanbhai Neelkanth.", "en") == [ram] == names_in_it("ಗೋವರ್ಧನರಾಮ್ ತ್ರಿಪಾಠಿ ಬರೆದದ್ದನ್ನು ರಾಮನು ಓದಿದ.", "kn")


def test_every_name_of_the_story_is_found_as_before():
    for name in load_names():
        for code in CODES:
            assert name in names_in_it(f"{name.spelled[code]}", code)


def test_whoever_puts_an_answer_into_kannada_is_given_the_names_as_the_shelf_has_them(both):
    rows = about_at(both, 354).spelled("kn")
    given = {english: (theirs, pattern) for english, theirs, pattern in rows}
    assert given["Gitanjali"][0] == "ಗೀತಾಂಜಲಿ" and given["Premchand"][0] == "ಪ್ರೇಮಚಂದ್"
    for english, theirs, pattern in rows:
        assert re.search(rf"\b{english}", f"It is {english}.") and re.search(pattern, theirs), english
    assert re.search(given["Devdas"][1], "ದೇವದಾಸನ ಕಥೆ") and re.search(given["Thirukkural"][1], "ತಿರುಕ್ಕುರಳನ್ನು") and not re.search(given["Godaan"][1], "ಗೀತಾಂಜಲಿ")
    for book in OTHERS:
        in_english = f"“{book.name['en']}” by {book.writer['en']}."
        assert {row[1] for row in rows if re.search(rf"\b{row[0]}", in_english, re.IGNORECASE)} == {book.name["kn"], book.writer["kn"]}, book.id


# It makes no card


@pytest.mark.parametrize("question", ["Which books do you have?", "Can I read Gitanjali here?", "When will Godaan come?"])
@pytest.mark.parametrize("way", ["eye", "ear"])
def test_what_was_asked_about_the_shelf_comes_back_as_no_card_and_is_not_asked_again(tmp_path, made_night, question, way):
    made = MadeCards(tmp_path, made_night, alone=True)
    made.ask(question, answer="It is not here yet.", line=None, way=way)
    made.ask("What does brass mean?", answer="A metal.", line=None, way="eye")
    made.finish()
    for number in made.numbers(made.her):
        made.cards.remembered(made.her, number)
    made.days_pass(1)
    made.cards.look(made.her)
    assert [card["question"] for card in made.shown()["cards"] if card["from"] == "own"] == ["What does brass mean?"]
    assert made.cards.own.aloud(made.her)[1] == []


def test_no_language_of_the_book_is_missing():
    assert set(CODES) <= set(LANGUAGES)
