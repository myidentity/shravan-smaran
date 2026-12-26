"""Svaram inside another book: it is given that book alone, and of the other nothing but what the shelf says to whoever asks for the shelf. Held on the two real books, and by the judge on made-up ones."""

import re

import pytest

from book.cut import read_rows
from server.alone import AloneMoves
from server.store import Store
from tests.both_nights import with_the_second
from tests.made_night import LINES
from tests.made_second import SECOND_LINES, second_in
from tests.never_told import told_of_another, told_too_early
from tests.server_club import Clock
from tests.stand_in import written
from tests.worker_discussion_kit import here_with
from tests.worker_stand_ins import ANNA, BINA, Sarvam, club_in, looks, notebook_of, play, press, proof, purse_in, same, stands_on
from worker import visit
from worker.in_writing import as_told
from worker.judge import Judge
from worker.not_met import named_too_early, names_a_stranger, not_met
from worker.notebook import Answered, Notebook
from worker.of_a_book import takes_for_ours
from worker.spending import most_of_a_question
from worker.told import told_to

WAYS = [(ANNA, "ear"), (ANNA, "eye"), (BINA, "ear"), (BINA, "eye")]
SECOND, LAST_LINE, ONES_LAST = "hungry_stones", 10052, 463
NOT_TOLD = "The book hasn’t told us that yet."
OF_SHYAM = re.compile(r"Shyam|mother|Marathi|Sane|Guruji|ಶ್ಯಾಮ|ತಾಯಿ|ಸಾನೆ")
OF_THE_STONES = re.compile(r"Karim|Barich|Shusta|Tagore|Bengali|Hungry|ಕರೀಮ್|ಬರೀಚ್|ಅಪರಿಚಿತ")


@pytest.fixture(scope="module")
def books(tmp_path_factory):
    return with_the_second(tmp_path_factory.mktemp("books"))


def everything_given(folder, night, line, person, way, question="Why does he do it?"):
    """All that any model gets for one question of theirs, with one before it in the same pause."""
    notebook = notebook_of(club_in(folder), person)
    before = notebook.ask(press(notebook._db, person, line=line, way=way))
    notebook.write_answer(notebook.write_question(before, "And who is that?"), "answer", "Somebody else.")
    told = told_to(notebook.ask(press(notebook._db, person, line=line, way=way)), question, night, notebook)
    more = (told.once_more("My chair.", "My chair"), told.without("X.", "X"), told.proof_of("He sat."), told.proof_by_the_sheet("A story."), list(told.rests_on("He sat.")))
    return told, repr((told, more))


# What the models are given


@pytest.mark.parametrize("line", [10001, 10019, 10030, LAST_LINE])
@pytest.mark.parametrize(("person", "way"), WAYS)
def test_inside_the_second_book_every_model_is_given_its_lines_up_to_hers_and_nothing_of_the_first(tmp_path, books, person, way, line):
    told, everything = everything_given(tmp_path, books, line, person, way)
    code, second = "kn" if person == BINA else "en", books.books[1]
    system = told.to_write[0]["content"]
    for number in range(10001, LAST_LINE + 1):
        assert (second.lines("en")[number] in told.state) == (second.lines(code)[number] in system) == (number <= line), number
        assert number <= line or (second.lines("en")[number] not in everything and second.lines("kn")[number] not in everything), number
    assert OF_SHYAM.findall(everything) == [] and not any(words in everything for words in books.lines("en").values() if len(words) > 25)
    assert told_too_early(everything, line) == [] == told_of_another(everything, line)
    assert second.nights[0].who in system and "Its writer is Rabindranath Tagore" in system and "This app has Milestone One of the book; Milestone Two is not here yet." in system
    assert "{" not in system and 'say "the traveller" of the first, and "the stranger" of the second' in system and "Never give either a name." in system


@pytest.mark.parametrize("line", [252, 354, 410, ONES_LAST])
@pytest.mark.parametrize(("person", "way"), WAYS)
def test_inside_the_first_every_model_is_given_nothing_of_the_second(tmp_path, books, person, way, line):
    told, everything = everything_given(tmp_path, books, line, person, way)
    assert OF_THE_STONES.findall(everything) == [] and not any(words in everything for words in books.books[1].lines("en").values() if len(words) > 25)
    assert told_of_another(everything, line) == [] and "Shyam's mother" in told.to_write[0]["content"]


def test_who_tells_a_line_stands_before_it_in_the_book_where_two_people_say_i_and_in_the_first_nobody_does(tmp_path, books):
    told, _ = everything_given(tmp_path / "2", books, 10021, ANNA, "ear")
    rows = told.state.split("The lines:\n")[1].splitlines()
    assert [row.split(":")[0] for row in rows if row] == ["The traveller"] * 19 + ["The stranger"] * 2 and rows[18] == "The traveller: That night I did not sleep anymore."
    [(state, questions)] = told.rests_on("He left his job.")
    assert "\n10020\tThe stranger: Because of a difference of opinion" in state and questions["line"]["criteria"]["10020"].startswith("Because of a difference")
    kannada, _ = everything_given(tmp_path / "3", books, 10021, BINA, "ear")
    assert "\nಪ್ರಯಾಣಿಕ: ಆ ರಾತ್ರಿ ನನಗೆ ಮತ್ತೆ ನಿದ್ದೆ ಬರಲಿಲ್ಲ.\nಅಪರಿಚಿತ: ರಾಜ್ಯ ಆಡಳಿತದ" in kannada.to_write[0]["content"] and "The stranger: " not in kannada.to_write[0]["content"], "in the letters of the answer"
    assert "Does the answer say something that no line tells, or say of one person what the lines tell of another?" in told.proof_of("He left.")["adds"]["instructions"]
    first, _ = everything_given(tmp_path / "1", books, 252, ANNA, "ear")
    assert first.state.split("The lines:\n")[1].splitlines()[251] == books.lines("en")[252]


@pytest.mark.parametrize(("line", "other", "own"), [(LAST_LINE, "“Shyam’s Mother” by Sane Guruji, written in Marathi", "“The Hungry Stones” by"), (354, "“The Hungry Stones” by Rabindranath Tagore, written in Bengali", "“Shyam’s Mother” by")])
def test_who_asks_for_the_shelf_is_told_of_the_other_book_what_the_shelf_says_and_not_a_word_more(tmp_path, books, line, other, own):
    told, everything = everything_given(tmp_path, books, line, ANNA, "eye", "Which other books do you have?")
    for given in (told.to_write[0]["content"], told.about):
        assert other in given and own not in given and "“Shyam’s Mother” and “The Hungry Stones” can be heard and read here." in given
    assert told_of_another(everything, line) == []


@pytest.mark.parametrize("line", [354, ONES_LAST])
def test_a_clubs_talk_is_given_nothing_of_the_second_book_whoever_has_it_open_at_home(books, line):
    """A talk stands at a line of the first book, and everything in it goes by that."""
    here = here_with(books, line=line)
    everything = repr((here.answer("Why does he do it?", ("en", "kn")), here.question("Why?"), here.whole_night("He did."), here.lines_read("He did."), here.proof_by_the_sheet("Why?", "So."), here.into_english("ಅವನು", "kn")))
    assert OF_THE_STONES.findall(everything) == [] and told_of_another(everything, line) == [] and "Shyam" in everything


# One pause, and never two books in it


def test_what_was_asked_of_one_book_never_goes_with_a_question_about_the_other_even_in_one_pause(tmp_path, two_books):
    """Whoever opens another book ends the pause. This is what holds should that ever fail."""
    db = club_in(tmp_path)
    notebook = notebook_of(db, ANNA)
    for line, question, way in ((8, "Who is Shyam?", "ear"), (10003, "Who is Karim Khan?", "ear"), (9, "Where is the key?", "eye"), (10004, "Is he old?", "eye")):
        notebook.write_answer(notebook.write_question(notebook.ask(press(db, ANNA, line=line, way=way)), question), "answer", f"Of {line}.")
    in_the_first, in_the_second = (notebook.ask(press(db, ANNA, line=line, way="eye")) for line in (13, 10006))
    assert [asked for asked, _, _ in notebook.exchanges(in_the_first)] == ["Who is Shyam?", "Where is the key?"]
    assert [asked for asked, _, _ in notebook.exchanges(in_the_second)] == ["Who is Karim Khan?", "Is he old?"]
    last = notebook.write_question(in_the_second, "And now?")
    assert [asked for asked, _, _ in notebook.proved_before(in_the_second, last)] == ["Is he old?"], "nor one that is asked once more for a card"
    assert "Shyam" not in repr(told_to(in_the_second, "And now?", two_books, notebook).to_write[1:]) and "Karim" not in repr(told_to(in_the_first, "And now?", two_books, notebook).to_write)


def test_whoever_opens_the_other_book_asks_there_in_a_pause_of_its_own(tmp_path, two_books):
    """From the press in the page to what the worker reads of it."""
    store = Store(tmp_path / "club.db")
    moves = AloneMoves(store, two_books, Clock())
    person, _ = moves.begin("en", "eye", "a-page", "2027-01-15", "a-mark")
    notebook = Notebook(store.db, person)

    def asks(typed, question, answer):
        moves.typed(person, typed)
        ask = notebook.ask(store.db.execute("SELECT number FROM asks WHERE typed = ?", (typed,)).fetchone()[0])
        before = notebook.exchanges(ask)
        notebook.write_answer(notebook.write_question(ask, question), "answer", answer)
        return ask, [one[0] for one in before]

    moves.view(person, 4, 8)
    first, _ = asks(1, "Who is Shyam?", "A boy.")
    moves.go_on(person, "eye", None, None, SECOND)
    moves.view(person, 10001, 10003)
    second, before = asks(2, "Who is Karim Khan?", "A clerk.")
    moves.go_on(person, "eye", None, None, "shyamchi_aai")
    third, back = asks(3, "And then?", "He went.")
    assert (first.line, second.line, third.line) == (8, 10003, 8) and len({first.stop, second.stop, third.stop}) == 3 and before == back == []
    store.close()


# What is said


@pytest.fixture
def ask(tmp_path, two_books):
    """One question, whole; gives (kind, text, the book's line under it)."""
    db = club_in(tmp_path)

    def ask(sarvam, line, question="What does he do?", person=ANNA, way="ear"):
        notebook = notebook_of(db, person)
        judge = Judge(sarvam, purse_in(tmp_path), two_books, notebook)

        async def walk():
            pressed = notebook.ask(press(db, person, line=line, way=way))
            answer = await judge.answer(pressed, question)
            under = answer.proved and await judge.line_under(pressed, question, answer.proved)
            return answer.kind, answer.text, under and under.line

        return play(walk())

    return ask


def test_an_answer_that_says_i_of_somebody_in_the_book_is_written_once_more_and_else_not_said(ask):
    sarvam = Sarvam(writings=[written("I lived alone in my white house."), written("The traveller lived alone in a white house.")])
    assert ask(sarvam, 10003)[:2] == ("answer", "The traveller lived alone in a white house.")
    fault = sarvam.asked_to_write[1]["messages"][-1]["content"]
    assert fault.startswith('You wrote "I lived". Whoever says "I" in the book is neither you nor the listener.') and "Shyam" not in fault
    assert ask(Sarvam(writings=[written("My house was white.")] * 2), 10003)[:2] == ("not_told", NOT_TOLD)
    assert ask(Sarvam(writings=[written("I lived alone.")]), 8)[:2] == ("answer", "I lived alone."), "in the first book it is looked at as ever"


def test_an_answer_goes_into_kannada_by_the_words_and_the_names_of_its_own_book_and_has_that_books_line_under_it(ask):
    sarvam = Sarvam(checks=[looks(), proof(), same(), stands_on({10003: 0.9})], writings=[written("Karim Khan tells him not to stay in the palace."), written("ಅರಮನೆಯಲ್ಲಿ ಇರಬೇಡಿ ಎಂದು ಕರೀಮ್ ಖಾನ್ ಹೇಳುತ್ತಾನೆ.")])
    assert ask(sarvam, 10004, person=BINA, way="eye") == ("answer", "ಅರಮನೆಯಲ್ಲಿ ಇರಬೇಡಿ ಎಂದು ಕರೀಮ್ ಖಾನ್ ಹೇಳುತ್ತಾನೆ.", 10003)
    into = sarvam.asked_to_write[1]["messages"]
    assert "Karim Khan = ಕರೀಮ್ ಖಾನ್" in into[0]["content"] and "palace = ಅರಮನೆ" in into[0]["content"] and "Shyam" not in repr(into) and "ಶ್ಯಾಮ" not in repr(into)
    assert into[1]["content"] == "The traveller and his kinsman were on their way home."


def test_an_answer_about_the_book_itself_is_put_into_kannada_by_that_books_own_names(ask):
    said = "“ಕ್ಷುಧಿತ ಪಾಷಾಣ” ಪುಸ್ತಕವನ್ನು ರವೀಂದ್ರನಾಥ ಟ್ಯಾಗೋರ್ ಬರೆದರು."
    sarvam = Sarvam(checks=[looks(itself=0.9), proof(), same()], writings=[written("Rabindranath Tagore wrote The Hungry Stones."), written(said)])
    assert ask(sarvam, 10004, "Who wrote this book?", BINA, "eye")[:2] == ("answer", said)
    into = sarvam.asked_to_write[1]["messages"][0]["content"]
    assert "Rabindranath Tagore = ರವೀಂದ್ರನಾಥ ಟ್ಯಾಗೋರ್" in into and "The Hungry Stones = “ಕ್ಷುಧಿತ ಪಾಷಾಣ” ಪುಸ್ತಕ" in into, "it is said to be a book, as the one that is read"
    assert "ಸಾನೆ" not in into and "ಶ್ಯಾಮ" not in into


def test_what_shyams_mother_is_ill_with_is_told_to_nobody_who_has_the_second_book_open(ask):
    """The question names a book of the shelf: only the sheet may answer it, whatever a model remembers."""
    remembers = Sarvam(checks=[looks(), proof(tells=0.1)], writings=[written("She has malaria.")])
    kind, text, _ = ask(remembers, 10004, "What is Shyam's mother ill with?")
    assert (kind, text) == ("not_known", "That I don’t know.") and "“Shyam’s Mother” by Sane Guruji" in remembers.asked_to_write[0]["messages"][0]["content"]
    ask(first := Sarvam(), 8, "What is Shyam's mother ill with?")
    assert "shelf" not in first.asked_to_write[0]["messages"][0]["content"], "in her own book it is a question about the story"


def test_whoever_lives_in_the_other_book_is_a_stranger_here_and_needs_a_line_that_tells_of_him(ask, two_books):
    about_the_world = lambda name: Sarvam(checks=[looks(about="world", told=0.1), proof(tells=0.1)], writings=[written(f"{name} is somebody in an old story.")])  # noqa: E731
    assert ask(about_the_world("Bhika"), 10004, "Who is Bhika?")[:2] == ("not_told", NOT_TOLD)
    assert ask(about_the_world("Karim Khan"), 8, "Who is Karim Khan?")[:2] == ("not_told", NOT_TOLD)
    assert ask(about_the_world("Harishchandra"), 10004, "Who is Harishchandra?")[0] == "answer", "an old legend needs no line"
    assert names_a_stranger(two_books, 10004, "Bhika came.", "en") and not names_a_stranger(two_books, 10004, "Karim Khan came.", "en")


def test_the_names_of_a_later_night_are_those_of_the_lines_own_book(books):
    assert not_met(books, LAST_LINE) == () and "Harnai" in [name.spelled["en"] for name in not_met(books, 354)]
    assert named_too_early(books, 354, "It is at Harnai.", "en") == "Harnai" and named_too_early(books, LAST_LINE, "It is at Harnai.", "en") is None


# What the page, the ear and the purse get


def test_the_line_under_an_answer_is_shown_from_the_book_that_was_asked(tmp_path, two_books):
    ask = notebook_of(club_in(tmp_path), BINA).ask
    db = ask.__self__._db
    for number, words in ((10003, SECOND_LINES["kn"][10003]), (5, LINES["kn"][5]), (None, None)):
        assert as_told(two_books, ask(press(db, BINA, line=number or 7)), Answered("answer", "x", number))["book"] == words


def test_the_ear_listens_for_the_names_of_the_book_that_is_asked_about(monkeypatch, tmp_path, books):
    monkeypatch.setattr(visit, "Ear", lambda listen, purse, hearer, names: names)
    monkeypatch.setattr(visit, "Talk", lambda ask, open_ear, *rest: open_ear(None))
    came = visit._Visit.__new__(visit._Visit)
    came._night, came._purse, came._judge, came._voice, came._notebook = books, None, None, None, None
    came._room, came._loudspeaker = type("Room", (), {"tell": None}), type("Loudspeaker", (), {"publish": staticmethod(lambda: None)})
    notebook = notebook_of(club_in(tmp_path), ANNA)
    in_the_second, in_the_first = (came._open_talk(notebook.ask(press(notebook._db, ANNA, line=line))) for line in (10030, 354))
    assert "Karim Khan" in in_the_second and "Barich" in in_the_second and "Shyam" not in in_the_second
    assert "Shyam" in in_the_first and "Karim Khan" not in in_the_first


def test_a_question_can_need_what_the_longest_of_the_books_needs(tmp_path, made_night, two_books):
    assert most_of_a_question(two_books) == most_of_a_question(made_night) > 0
    longer = second_in(tmp_path)
    path = longer.folder / "night-01.en.tsv"
    lines = read_rows(path.read_text(encoding="utf-8"))
    path.write_text("".join(f"{number}\t{words * 200}\n" for number, words in lines.items()), encoding="utf-8")
    assert most_of_a_question(type(made_night)(folder=made_night.folder, sounds=made_night.sounds, part=made_night.part, beside=(longer,))) > most_of_a_question(made_night)


# By which words an answer shows that it took him for its own

OURS = {
    "en": ["I lived in the palace.", "My servants left at dusk.", "I did not sleep that night.", "He warned me not to live in my house.", "Your kinsman is a theosophist.", "We were on the train.", "I heard footsteps.", "I never slept there.", "our old clerk"],
    "kn": ["ನಾನು ಅರಮನೆಯಲ್ಲಿ ವಾಸಿಸುತ್ತಿದ್ದೆ.", "ನನ್ನ ಸೇವಕರು ಹೋದರು.", "ನನಗೆ ಆ ರಾತ್ರಿ ನಿದ್ದೆ ಬರಲಿಲ್ಲ.", "ನಾನು ಮೆಟ್ಟಿಲ ಬಳಿ ಕುಳಿತೆ.", "ನಿಮ್ಮ ಸಂಬಂಧಿ ಥಿಯಾಸಫಿಸ್ಟ್.", "ನಾವು ರೈಲಿನಲ್ಲಿ ಇದ್ದೆವು."],
}
HIS = {
    "en": ["The stranger lived in the palace.", "His servants left at dusk.", "That I don’t know.", "From here I don’t hear what the others say or do.", "I am Svaram, the voice of this app.", "He said: “I lived there alone.”", 'He says "my servants" of them.', "I read the book aloud and answer you.", "That is all I can tell you.", ""],
    "kn": ["ಆ ಅಪರಿಚಿತ ಅರಮನೆಯಲ್ಲಿ ವಾಸಿಸುತ್ತಿದ್ದ.", "ಅವನ ಸೇವಕರು ಹೋದರು.", "ಅದು ನನಗೆ ಗೊತ್ತಿಲ್ಲ.", "ನಾನು ಸ್ವರಂ, ಈ ಆ್ಯಪ್‌ನ ಧ್ವನಿ.", "ನಾನು ಪುಸ್ತಕವನ್ನು ಓದುತ್ತೇನೆ.", "ಅವನು “ನಾನು ಅಲ್ಲಿ ಒಬ್ಬನೇ ಇದ್ದೆ” ಎಂದ.", "ಬೇರೆಯವರು ಏನು ಹೇಳುತ್ತಾರೆ, ಏನು ಮಾಡುತ್ತಾರೆ ಎಂಬುದು ಇಲ್ಲಿಂದ ನನಗೆ ಕೇಳಿಸುವುದಿಲ್ಲ.", "ನಿಮ್ಮ ಪ್ರಶ್ನೆ ಚೆನ್ನಾಗಿದೆ."],
}


@pytest.mark.parametrize(("language", "text"), [(code, text) for code, texts in OURS.items() for text in texts])
def test_who_says_i_in_the_second_book_is_neither_svaram_nor_the_listener(books, language, text):
    assert takes_for_ours(text, language, books.books[1].book), text


@pytest.mark.parametrize(("language", "text"), [(code, text) for code, texts in HIS.items() for text in texts])
def test_what_svaram_says_of_him_or_of_itself_is_let_stand(books, language, text):
    assert takes_for_ours(text, language, books.books[1].book) is None, text
