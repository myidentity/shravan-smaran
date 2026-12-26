"""What Svaram knows of the shelf: one paragraph of the sheet, made of the rows; which questions and answers go to it; and that no name of the shelf is taken for one of the story."""

import json
import re

import pytest

from book.about import about_at
from book.languages import LANGUAGES
from book.names import load_names
from book.other_books import ASKED
from book.reading import WORDS
from book.shelf import can_be_read, load_shelf
from tests.both_nights import the_book_of
from tests.made_night import LAST, night_in
from tests.never_told import told_too_early
from tests.about import ReadsAlone as AloneWithTheBook
from tests.server_cards import MadeCards
from tests.stand_in import written
from tests.test_worker_about import said_in_a_talk
from tests.worker_discussion_kit import here_with
from tests.worker_discussion_sarvam import Sarvam as InATalk
from tests.worker_stand_ins import ANNA, BINA, Sarvam, club_in, looks, notebook_of, play, press, proof, purse_in, same
from worker.into_language import names_in_it
from worker.judge import Judge
from worker.not_met import named_too_early, names_a_stranger
from worker.notebook import Ask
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
        assert f"“{book.name['en']}” by {book.writer['en']}, written in {book.tongue['en']}: {book.says['en']}" in told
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
        assert "of the other books on its shelf" in given and "“Godaan” by Premchand, written in Hindi" in given
    for state, questions in (alone.proof_by_the_sheet("Godaan."), here.proof_by_the_sheet("Which books do you have?", "Godaan.")):
        assert "“Godaan” by Premchand, written in Hindi" in state and "another book" in questions["adds"]["instructions"]


OF_THE_SHELF = ("Which books do you have?", "ಗೋದಾನ ಯಾವಾಗ ಬರುತ್ತದೆ?")
OF_THE_STORY = ("What does his mother want him to learn from this journey?", "Who wrote this book?", "ಅವಳು ಯಾಕೆ ಅತ್ತಳು?", "Is there a Milestone Three?")
SAYS_SHELF = re.compile("shelf|" + "|".join(re.escape(name) for book in OTHERS for name in book.name.values()))


def everything_given(night, tmp_path, question):
    """What the model that writes and the one that checks by the sheet are given, alone aloud, alone in writing, and in a talk."""
    for way in ("ear", "eye"):
        notebook = notebook_of(club_in(tmp_path / way), BINA)
        told = told_to(notebook.ask(press(notebook._db, BINA, way=way)), question, night, notebook)
        yield told.to_write[0]["content"]
        yield told.about
    here = here_with(night)
    yield here.answer(question, CODES)[0]["content"]
    yield here.proof_by_the_sheet(question, "She.")[0]


@pytest.mark.parametrize("question", OF_THE_STORY)
def test_a_question_that_does_not_ask_for_the_shelf_is_asked_without_a_word_of_it(tmp_path, made_night, question):
    """With nineteen other books before the lines, one of thirty-two questions about the story was answered from a line that tells something else."""
    for given in everything_given(made_night, tmp_path, question):
        assert SAYS_SHELF.findall(given) == [] and "Its writer is Sane Guruji" in given


@pytest.mark.parametrize("question", OF_THE_SHELF)
def test_one_that_asks_for_it_is_asked_with_every_book_at_hand(tmp_path, made_night, question):
    for given in everything_given(made_night, tmp_path, question):
        assert all(f"“{book.name['en']}” by {book.writer['en']}" in given for book in OTHERS) and "of the other books on its shelf" in given


def test_what_is_asked_after_it_in_the_same_pause_still_has_the_shelf_at_hand(tmp_path, made_night):
    """ "And who wrote the second?" names no book and no shelf."""
    db = club_in(tmp_path)
    notebook = notebook_of(db, ANNA)
    first, then, later = (notebook.ask(press(db, ANNA, stop=stop)) for stop in (1, 1, 2))
    notebook.write_answer(notebook.write_question(first, "Which books do you have?"), "answer", "Godaan, for instance.")
    follows, another = (told_to(ask, "And who wrote the second?", made_night, notebook) for ask in (then, later))
    assert "“Gitanjali” by Rabindranath Tagore" in follows.to_write[0]["content"] and "“Gitanjali” by Rabindranath Tagore" in follows.about
    assert SAYS_SHELF.findall(another.to_write[0]["content"]) == [], "a new pause begins anew"


@pytest.mark.parametrize(("question", "is_it"), [("When does Godaan come?", True), ("Which books do you have?", True), ("ಗೋದಾನ ಯಾವಾಗ ಬರುತ್ತದೆ?", True), ("Who wrote this book?", False), ("Why did she cry?", False), ("Is there a Milestone Three?", False)])
def test_only_who_asks_about_the_shelf_gets_the_words_that_say_so_behind_the_story(tmp_path, made_night, question, is_it):
    """In the first measure "When does Godaan come?" was answered as a question about the story: "The book hasn't told us that yet." """
    notebook = notebook_of(club_in(tmp_path), ANNA)
    alone = told_to(notebook.ask(press(notebook._db, ANNA)), question, made_night, notebook)
    for given in (alone.to_write, here_with(made_night).answer(question, CODES)):
        assert (ASKED in given[0]["content"]) == is_it and given[-1] == {"role": "user", "content": question}
    assert alone.to_write[0]["content"].endswith("Answer in English, also where it asks for a book in another language.\n") == is_it
    assert "name three" in ASKED and "nobody can say when" in ASKED and "how one ends" in ASKED


def answered(tmp_path, night, wrote, tells, question, person=ANNA, way="eye"):
    sarvam = Sarvam(checks=[looks(about="story", later=0.9, told=0.0), proof(tells=tells), proof(tells=tells), same()], writings=[written(wrote), written(wrote)])
    notebook = notebook_of(club_in(tmp_path), person)
    judge = Judge(sarvam, purse_in(tmp_path), night, notebook)
    answer = play(judge.answer(notebook.ask(press(notebook._db, person, way=way)), question))
    return answer.kind, answer.text


def in_a_talk(tmp_path, night, wrote, tells, question):
    return said_in_a_talk(night, tmp_path / "talk", InATalk(answers=[f"en\t{wrote}\nkn\tಅದು ಮೇ ತಿಂಗಳಲ್ಲಿ ಬರುತ್ತದೆ."] * 2, later=0.9, told=0.0, tells=tells), question)


WHEN = {"en": "When does Godaan come?", "kn": "ಗೋದಾನ ಯಾವಾಗ ಬರುತ್ತದೆ?"}
AS_IT_IS = {"en": "“Godaan” is on the shelf, and is not here yet. Nobody can say when.", "kn": "“ಗೋದಾನ” ಕಪಾಟಿನಲ್ಲಿದೆ, ಆದರೆ ಇನ್ನೂ ಬಂದಿಲ್ಲ. ಯಾವಾಗ ಬರುತ್ತದೆ ಎಂದು ಯಾರಿಗೂ ಗೊತ್ತಿಲ್ಲ."}
NOT_TRUE = ["The book hasn’t told us that yet.", "That I don’t know.", "It comes in May."]


@pytest.mark.parametrize("wrote", NOT_TRUE)
@pytest.mark.parametrize("person", [ANNA, BINA], ids=["en", "kn"])
@pytest.mark.parametrize("way", ["ear", "eye"])
def test_where_no_answer_holds_code_says_of_the_book_that_was_named_what_is_true(tmp_path, made_night, wrote, person, way):
    """ "We haven’t come to that yet. Shall we read on?" is true of the story alone, also where the check took it for a question about later."""
    code = "kn" if person == BINA else "en"
    if (code, way) == ("kn", "ear"):  # aloud it is written in her language
        wrote = dict(zip(NOT_TRUE, ("ಪುಸ್ತಕ ಅದನ್ನು ಇನ್ನೂ ಹೇಳಿಲ್ಲ.", "ಅದು ನನಗೆ ಗೊತ್ತಿಲ್ಲ.", "ಅದು ಮೇ ತಿಂಗಳಲ್ಲಿ ಬರುತ್ತದೆ.")))[wrote]
    assert answered(tmp_path, made_night, wrote, 0.1, WHEN[code], person, way) == ("answer", AS_IT_IS[code])


@pytest.mark.parametrize("wrote", NOT_TRUE)
def test_so_it_is_in_a_talk_in_the_language_of_each(tmp_path, made_night, wrote):
    talk = in_a_talk(tmp_path, made_night, wrote, 0.1, WHEN["en"])
    assert (talk.kind, talk.texts) == ("answer", AS_IT_IS)


def test_where_none_or_more_than_one_was_named_it_is_not_known(tmp_path, made_night):
    for k, question in enumerate(("Do you have Harry Potter?", "Is Godaan longer than Devdas?")):
        assert answered(tmp_path / str(k), made_night, NOT_TRUE[2], 0.1, question)[0] == "not_known"
        assert in_a_talk(tmp_path / str(k), made_night, NOT_TRUE[2], 0.1, question).kind == "not_known"


PROMISES = [
    "It can be read here. Nobody can say when the others on the shelf can come.", "Yes, you can read Godaan here.", "Yes.", "You may listen to it here.", "Godaan is here.",
    "Godaan is available.", "It will come soon.", "It will be here next month.",
]  # fmt: skip
NO_PROMISE = [
    "Godaan cannot be read here yet. Nobody can say when it can.", "No, only Shyam’s Mother can be heard and read here.", "Godaan is not here yet.", "Godaan is by Premchand. You can read Shyam’s Mother here.",
    "Nobody can say when it will come.", "The book Godaan is about a poor farmer who wishes for a cow.",
]  # fmt: skip


@pytest.mark.parametrize("said", PROMISES)
def test_no_answer_that_promises_another_book_is_said_even_if_the_check_lets_it_by(tmp_path, made_night, said):
    """In the second measure the check found that "Sherlock Holmes is on the shelf of this app. It can be read here." stands on the sheet."""
    question = "Can I read Godaan here?"
    assert answered(tmp_path, made_night, said, 0.99, question) == ("answer", AS_IT_IS["en"])
    assert in_a_talk(tmp_path, made_night, said, 0.99, question).texts == AS_IT_IS


def test_in_a_talk_too_nobody_is_told_that_a_book_which_is_here_is_not(tmp_path, made_night, monkeypatch):
    monkeypatch.setattr("book.about.can_be_read", lambda night: {"shyamchi_aai": 2, "hungry_stones": 1})
    question = "What is The Hungry Stones about?"
    for said, tells in (("A tax collector moves into an old palace.", True), ("It cannot be read here yet.", False)):
        folder = tmp_path / str(tells)
        folder.mkdir()
        assert (said in repr(in_a_talk(folder, made_night, said, 0.99, question))) is tells


def test_of_an_answer_that_promises_something_later_on_its_first_sentence_may_stand(tmp_path, made_night):
    said = "Godaan is on the shelf of this app. It can be read here. Nobody can say when the others on the shelf can come."
    assert answered(tmp_path, made_night, said, 0.99, "Can I read Godaan here?") == ("answer", "Godaan is on the shelf of this app.")


@pytest.mark.parametrize("said", NO_PROMISE)
def test_one_that_promises_nothing_is(tmp_path, made_night, said):
    assert answered(tmp_path, made_night, said, 0.99, "Can I read Godaan here?") == ("answer", said)


@pytest.mark.parametrize(("said", "is_it"), [("ಗೋದಾನವನ್ನು ಇಲ್ಲಿ ಓದಬಹುದು.", True), ("ಹೌದು.", True), ("ಅದು ಬೇಗ ಬರುತ್ತದೆ.", True), ("ಗೋದಾನವನ್ನು ಇಲ್ಲಿ ಇನ್ನೂ ಓದಲಾಗುವುದಿಲ್ಲ.", False), ("ಶ್ಯಾಮನ ತಾಯಿ ಮಾತ್ರ ಇಲ್ಲಿ ಓದಬಹುದು.", False), ("ಅದು ಯಾವಾಗ ಬರುತ್ತದೆ ಎಂದು ಯಾರೂ ಹೇಳಲಾರರು.", False)])
def test_what_is_said_aloud_in_kannada_is_looked_at_too(both, said, is_it):
    assert about_at(both, 354).promises("ಗೋದಾನ ಇಲ್ಲಿ ಓದಬಹುದೇ?", said) == is_it


def test_of_the_book_that_is_here_it_may_be_said_that_it_can_be_read(tmp_path, made_night, both, monkeypatch):
    assert answered(tmp_path, made_night, "Yes, you can read it here.", 0.99, "Can I read Shyam’s Mother here?")[1] == "Yes, you can read it here."
    monkeypatch.setattr("book.about.can_be_read", lambda night: {"shyamchi_aai": 2, "hungry_stones": 1})
    about = about_at(both, 354)
    assert not about.promises("Can I read The Hungry Stones here?", "Yes, The Hungry Stones can be read here.") and about.instead("When does The Hungry Stones come?", "en") is None


def test_the_sentence_about_who_is_here_does_not_hang_on_an_answer(tmp_path, made_night):
    """The model put it behind three of twenty answers."""
    sarvam = Sarvam(checks=[looks(), proof()], writings=[written("Only Shyam’s Mother can be read here. Here it is only you and the book.")])
    judge = Judge(sarvam, purse_in(tmp_path), made_night, AloneWithTheBook)
    assert play(judge.answer(Ask(number=0, person=0, stop=0, line=7, language="en", way="eye"), "Can I read Godaan here?")).text == "Only Shyam’s Mother can be read here."


def test_a_milestone_and_the_books_own_name_have_their_kannada_words(both):
    """Else a model writes the English word in Kannada letters, and "Shyam’s Mother" as a person."""
    words = json.loads((WORDS / "kn.json").read_text(encoding="utf-8"))
    given = [*words["svaram"]["from_english"]["of_the_book"], *about_at(both, 354).spelled("kn")]
    named = {row[0]: row for row in given}
    assert re.search(named["milestone"][2], words["alone"]["nights"][2]) and named["Shyam’s Mother"][1] == f"“{words['alone']['book']}” ಪುಸ್ತಕ"
    for k, name in enumerate(("Milestone One", "Milestone Two", "Milestone Three")):
        assert named[name][1] == words["alone"]["nights"][k] and re.search(named[name][2], "ಮೂರನೇ ಮೈಲಿಗಲ್ಲಿನಲ್ಲಿ")


def test_what_was_measured_of_the_story_stands_to_the_letter():
    """These four decide what a question about the story is taken for. Whether one asks for the shelf is for code to see."""
    assert "shelf" not in json.dumps([ITSELF, ITSELF_YES, ITSELF_NO, KINDS]) and "books" not in json.dumps([ITSELF, ITSELF_YES, ITSELF_NO, KINDS])


# Which questions go there, and which answers must stand on it

QUESTIONS = [
    "Which books do you have?", "What other books are there?", "Can I read Gitanjali here?", "Can I listen to Geetanjali here?", "When will Godaan come?", "Do you have Harry Potter?", "How does Devdas end?",
    "Is Alice in Wonderland here?", "Tell me about alice's adventures in wonderland", "Who wrote Pride & Prejudice?", "How many books are there?", "What is on the shelf?", "Can I hear another book?",
    "ಯಾವ ಯಾವ ಪುಸ್ತಕಗಳಿವೆ?", "ಬೇರೆ ಪುಸ್ತಕಗಳು ಇವೆಯೇ?", "ಗೀತಾಂಜಲಿಯನ್ನು ಇಲ್ಲಿ ಓದಬಹುದೇ?", "ಗೋದಾನ ಯಾವಾಗ ಬರುತ್ತದೆ?", "ದೇವದಾಸನ ಕಥೆ ಹೇಗೆ ಮುಗಿಯುತ್ತದೆ?", "ಎಷ್ಟು ಪುಸ್ತಕಗಳಿವೆ?", "ಇನ್ನೊಂದು ಪುಸ್ತಕ ಕೇಳಬಹುದೇ?", "ನಿಮ್ಮ ಹತ್ತಿರ ಹ್ಯಾರಿ ಪಾಟರ್ ಇದೆಯೇ?",
]  # fmt: skip
NOT_ASKED = [
    "Who was Tagore?", "Who is Premchand?", "What did Shyam’s mother say?", "What did Shyam's mother cook here?", "Which bad books do we read?", "What did he read?", "What is a banyan?", "Can I ask something?",
    "Can I hear Night One here?", "ಇಲ್ಲಿ ಮೊದಲ ರಾತ್ರಿ ಕೇಳಬಹುದೇ?", "ಟ್ಯಾಗೋರ್ ಯಾರು?", "ಶ್ಯಾಮನ ತಾಯಿ ಏನು ಹೇಳಿದಳು?", "ಕೆಟ್ಟ ಪುಸ್ತಕ ಎಂದರೇನು?", "ಆಲ ಎಂದರೇನು?",
]  # fmt: skip


@pytest.mark.parametrize("question", QUESTIONS)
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
