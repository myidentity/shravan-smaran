"""Somebody who asks for herself, with two nights here: what the models are given goes as far as her line and no further, and no name of a night that she has not begun reaches her."""

import pytest

from book.reading import Night
from tests.both_nights import NEW_IN_TWO, ONES_LAST, TWOS_FIRST, TWOS_LAST, the_book_of
from tests.made_night import LAST, LINES_OF_TWO, TWO_FIRST, WHO, WHO_IN_TWO
from tests.never_told import told_too_early
from tests.stand_in import written
from tests.worker_stand_ins import ANNA, BINA, Sarvam, club_in, looks, notebook_of, play, press, proof, purse_in, stands_on
from worker.judge import Judge
from worker.not_met import named_too_early, names_a_stranger, not_met
from worker.told import told_to

NOT_TOLD = "The book hasn’t told us that yet."
HE_ROWS = "Bhika is a boatman who rowed them out."
A_LAMP = "A lamp gives light."
NOBODY_NEW = "Somebody rowed them out."


@pytest.fixture(scope="module")
def book(tmp_path_factory):
    book = the_book_of(2, tmp_path_factory.mktemp("both"))
    assert [(night.number, night.first, night.last) for night in book.nights] == [(1, 252, ONES_LAST), (2, TWOS_FIRST, TWOS_LAST)]
    return book


@pytest.fixture
def asks(tmp_path, made_night):
    """One question of hers at a line; gives (kind, text)."""
    db = club_in(tmp_path)

    def ask(sarvam, line, question="Who is it?", person=ANNA, way="ear", stop=1):
        notebook = notebook_of(db, person)
        judge = Judge(sarvam, purse_in(tmp_path), made_night, notebook)
        pressed = notebook.ask(press(db, person, line=line, way=way, stop=stop))
        answer = play(judge.answer(pressed, question))
        notebook.write_answer(notebook.write_question(pressed, question), answer.kind, answer.text)
        return answer.kind, answer.text

    return ask


def given_at(tmp_path, night, line, question="Who?", person=ANNA, **how):
    notebook = notebook_of(club_in(tmp_path), person)
    return told_to(notebook.ask(press(notebook._db, person, line=line, **how)), question, night, notebook)


# What the models are given


@pytest.mark.parametrize("way", ["ear", "eye"])
@pytest.mark.parametrize("person", [ANNA, BINA], ids=["en", "kn"])
def test_who_is_who_in_night_two_goes_to_whoever_has_begun_it_and_to_nobody_else(tmp_path, made_night, person, way):
    before, inside = given_at(tmp_path / "a", made_night, LAST, person=person, way=way), given_at(tmp_path / "b", made_night, TWO_FIRST, person=person, way=way)
    for given in (before, inside):
        assert WHO in given.to_write[0]["content"] and WHO in given.state and WHO in given.who
    assert WHO_IN_TWO not in repr(before) and "Bhika" not in repr(before)
    assert WHO_IN_TWO in inside.to_write[0]["content"] and WHO_IN_TWO in inside.state and WHO_IN_TWO in inside.who
    assert WHO_IN_TWO in next(iter(inside.rests_on("She.")))[0]


@pytest.mark.parametrize("line", [LAST, 16])
@pytest.mark.parametrize("person", [ANNA, BINA], ids=["en", "kn"])
def test_no_line_after_hers_is_given_in_either_night(tmp_path, made_night, person, line):
    code = "kn" if person == BINA else "en"
    given = given_at(tmp_path, made_night, line, person=person)
    everything = repr((given, list(given.rests_on("She."))))
    for number in range(TWO_FIRST, 22):
        assert (LINES_OF_TWO["en"][number] in everything) == (number <= line) == (LINES_OF_TWO[code][number] in given.to_write[0]["content"]), number


def test_the_real_book_gives_to_whoever_has_finished_night_one_nothing_that_is_told_from_355_on(tmp_path, book):
    """The names, the wedding, everything of the lists of what is never told: in the lines, in who is who, in the sheet."""
    for person, way in ((ANNA, "ear"), (BINA, "ear"), (BINA, "eye")):
        given = given_at(tmp_path / f"{person}{way}", book, 354, person=person, way=way)
        everything = repr((given, given.proof_of("She."), given.proof_by_the_sheet("She.")))
        assert told_too_early(everything, 354) == [] and not [name for name in NEW_IN_TWO if name in everything]
    inside = given_at(tmp_path / "inside", book, 463)
    assert "Harnai" in repr(inside) and told_too_early(repr(inside), 463) == [] and told_too_early(repr(inside), 354)


# The names of a night that she has not begun


def test_the_names_that_she_has_not_met_are_night_twos_new_ones_until_its_first_line_and_none_after(book):
    for line in (1, 252, 354):
        assert {name.spelled["en"] for name in not_met(book, line)} == set(NEW_IN_TWO), "Ram, Palgad and Shyam stand in Night One too"
    assert not_met(book, 355) == () == not_met(book, 463)


def test_nor_are_they_given_where_night_two_is_not_here(tmp_path):
    one = the_book_of(1, tmp_path)
    assert len(one.nights) == 1 and {name.spelled["en"] for name in not_met(one, 354)} == set(NEW_IN_TWO)


@pytest.mark.parametrize(
    ("text", "language", "said", "found"),
    [
        ("Palgad lies in Ratnagiri district.", "en", "Where is Palgad?", "Ratnagiri"), ("There is a fort at Harnai's port.", "en", "", "Harnai"),
        ("Saints such as Namdev and Tukaram sang them.", "en", "Who was Tukaram?", "Namdev"), ("ಅದು ಹರ್ಣೆಯ ಕೋಟೆ.", "kn", "", "ಹರ್ಣೆ"),
        ("Palgad is a village in the Konkan.", "en", "", None), ("Ram is a god.", "en", "", None),
        ("Tukaram was a poet.", "en", "Who was Tukaram?", None), ("Tukaram was a poet.", "en", "ತುಕಾರಾಮ ಯಾರು?", None), ("ಅವರು ಒಬ್ಬ ಸಂತ, ತುಕಾರಾಮರು.", "kn", "Who was Tukaram?", None),
    ],
)  # fmt: skip
def test_a_name_that_she_has_not_met_is_found_unless_she_said_it_herself(book, text, language, said, found):
    assert named_too_early(book, 354, text, language, said) == found
    assert named_too_early(book, 355, text, language, said) is None


def test_no_line_of_night_one_and_nothing_on_the_sheet_holds_such_a_name(book):
    for language in ("en", "kn"):
        assert [n for n, line in book.up_to(354, language).items() if named_too_early(book, 354, line, language)] == []
        assert named_too_early(book, 354, book.about.text(("en", "kn")), language) is None


def test_whether_a_text_names_a_person_that_she_has_not_met(book):
    assert names_a_stranger(book, 354, "Namdev answered him.", "en") and not names_a_stranger(book, 355, "Namdev answered him.", "en")
    assert not names_a_stranger(book, 354, "Ratnagiri is a town.", "en") and not names_a_stranger(book, 354, "Shyam asked Ram.", "en")


@pytest.mark.parametrize("way", ["ear", "eye"])
@pytest.mark.parametrize("scores", [{}, {"about": "world", "told": 0.0}, {"about": "view"}, {"itself": 0.9}])
def test_an_answer_that_names_one_is_written_once_more_and_if_it_names_one_again_it_is_not_said(asks, way, scores):
    better = Sarvam(checks=[looks(**scores), proof()], writings=[written(HE_ROWS), written(NOBODY_NEW)])
    assert asks(better, LAST, way=way) == ("answer", NOBODY_NEW)
    again = better.asked_to_write[1]["messages"][-1]["content"]
    assert '"Bhika"' in again and "without it" in again and better.asked_to_write[1]["messages"][-2]["content"] == HE_ROWS
    no_better = Sarvam(checks=[looks(**scores), proof(), proof()], writings=[written(HE_ROWS), written("It was Bhika.")])
    assert asks(no_better, LAST, way=way) == ("not_told", NOT_TOLD) and len(no_better.asked_to_write) == 2


def test_a_name_that_comes_in_only_with_her_language_is_not_shown_either(asks):
    """The English that was proved names nobody. Whoever puts it into Kannada is given no name for it, and what comes is held against the names of the whole book."""
    kannada = Sarvam(checks=[looks(told=0.5), proof()], writings=[written("A saint sang it."), written("ತುಕಾರಾಮರು ಅದನ್ನು ಹಾಡಿದರು."), written("ನಾಮದೇವರು ಅದನ್ನು ಹಾಡಿದರು.")])
    assert asks(kannada, LAST, person=BINA, way="eye")[0] in ("line", "no_check") and len(kannada.asked_to_write) == 3
    assert not any(name in repr(kannada.asked_to_write) for name in ("Tukaram", "Namdev", "Bhika"))


def test_whoever_has_begun_night_two_is_told_of_him(asks):
    sarvam = Sarvam(checks=[looks(), proof()], writings=[written(HE_ROWS)])
    assert asks(sarvam, TWO_FIRST) == ("answer", HE_ROWS) and len(sarvam.asked_to_write) == 1


@pytest.mark.parametrize("scores", [{"about": "world", "told": 0.0}, {"about": "view"}, {}])
def test_whoever_brings_the_name_herself_is_told_only_what_her_lines_tell(asks, scores):
    """He may be somebody in the world too. But what the models know of him from elsewhere may be the story to come."""
    for second, kind in ((proof(tells=0.1), "not_told"), (proof(), "answer")):
        sarvam = Sarvam(checks=[looks(**scores), second], writings=[written(HE_ROWS)])
        assert asks(sarvam, LAST, question="Who is Bhika?")[0] == kind and len(sarvam.asked_to_check) == 2
        assert LINES_OF_TWO["en"][15] not in sarvam.everything_asked


def test_the_name_that_she_brought_a_question_earlier_is_known_to_be_hers(asks):
    asks(Sarvam(checks=[looks(), proof()], writings=[written("Bhika is a name.")]), LAST, question="Is Bhika a name?", stop=5)
    second = Sarvam(checks=[looks(), proof()], writings=[written("Bhika is a man's name.")])
    assert asks(second, LAST, question="Whose?", stop=5) == ("answer", "Bhika is a man's name.") and len(second.asked_to_write) == 1


@pytest.mark.parametrize(("line", "checks"), [(LAST, 1), (TWO_FIRST, 2)])
def test_whether_an_answer_about_the_world_names_somebody_goes_by_her_line(asks, line, checks):
    """Bhika lives in Night Two: from its first line on, what is said of him must stand in the lines."""
    sarvam = Sarvam(checks=[looks(about="world", told=0.0), proof()], writings=[written(A_LAMP if line == LAST else "Bhika's lamp gives light.")])
    assert asks(sarvam, line)[0] == "answer" and len(sarvam.asked_to_check) == checks


def test_no_line_after_hers_stands_under_an_answer_whatever_the_model_chooses(asks, tmp_path, made_night):
    """In the middle of Night Two it chooses one that tells what comes; and its likeliest among the earlier ones is shown."""
    for line, chosen, rests in ((16, 17, None), (16, 16, 16), (LAST, 14, None)):
        notebook = notebook_of(club_in(tmp_path / f"{line}-{chosen}"), ANNA)
        judge = Judge(Sarvam(checks=[stands_on({chosen: 0.9, 5: 0.1})]), purse_in(tmp_path), made_night, notebook)
        found = play(judge.line_under(notebook.ask(press(notebook._db, ANNA, line=line, way="eye")), "What does it do?", "It turns red."))
        assert (found and found.line) == rests


def test_the_ear_listens_for_the_names_of_her_night(monkeypatch, made_night):
    """`worker/visit.py` hands her line on: before Night Two nobody's ear is told of a name in it."""
    from types import SimpleNamespace

    from worker import visit

    heard = []
    monkeypatch.setattr(type(made_night), "key_terms", lambda night, language, line: heard.append((language, line)) or ["Shyam"])
    monkeypatch.setattr(visit, "Talk", lambda ask, open_ear, *more: open_ear(None))
    monkeypatch.setattr(visit, "Ear", lambda open_socket, purse, hearer, terms: terms)
    one = SimpleNamespace(_night=made_night, _purse=None, _judge=None, _voice=None, _notebook=None, _room=SimpleNamespace(tell=None), _loudspeaker=SimpleNamespace(publish=lambda: None))
    for line in (LAST, TWO_FIRST):
        assert visit._Visit._open_talk(one, SimpleNamespace(language="kn", line=line, in_writing=False)) == ["Shyam"]
    assert heard == [("kn", LAST), ("kn", TWO_FIRST)]


def test_the_real_ear_is_told_of_harnai_from_355_on(book):
    assert not set(NEW_IN_TWO) & set(book.key_terms("en", 354)) and {"Harnai", "Namdev", "Shyam"} <= set(book.key_terms("en", 355))
    assert Night.key_terms(book, "en") == book.key_terms("en", 354)
