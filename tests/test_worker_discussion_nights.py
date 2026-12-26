"""A club's talk, with two nights here: it goes as far as its line and no further, the checks see that night whole and nothing of the next, and nobody hears a name that the talk has not come to."""

import json
from types import SimpleNamespace

import pytest

from tests.both_nights import NEW_IN_TWO, the_book_of
from tests.made_night import LAST, LINES, LINES_OF_TWO, TWO_FIRST, TWO_LAST, WHO, WHO_IN_TWO
from tests.never_told import told_too_early
from tests.worker_discussion_kit import here_with
from tests.worker_discussion_sarvam import HID, Sarvam
from tests.worker_stand_ins import ANNA, play, purse_in
from worker.discussion import visit
from worker.discussion.answers import Answers
from worker.discussion.facts import Facts
from worker.discussion.requests import Requests
from worker.handover import REMARK, Said

BOTH = ("en", "kn")
HE_ROWS = "en\tBhika rowed them out.\nkn\tಭಿಕಾ ಅವರನ್ನು ಕರೆದೊಯ್ದ."
NOBODY_NEW = "en\tSomebody rowed them out.\nkn\tಯಾರೋ ಅವರನ್ನು ಕರೆದೊಯ್ದರು."
NOT_TOLD = "The book hasn’t told us that yet."


@pytest.fixture(scope="module")
def book(tmp_path_factory):
    return the_book_of(2, tmp_path_factory.mktemp("both"))


def answered(folder, night, sarvam, line, question="Who is it?", said=()):
    answers = Answers(Requests(sarvam, purse_in(folder)), night)
    return play(answers.answer(here_with(night, said=said, line=line), question, BOTH))


# What the models are given


@pytest.mark.parametrize(("line", "last"), [(9, LAST), (LAST, LAST), (TWO_FIRST, TWO_LAST), (17, TWO_LAST)])
def test_the_whole_of_the_night_ends_with_the_night_in_which_the_talk_stands(made_night, line, last):
    here = here_with(made_night, line=line)
    numbers = [int(row.split("\t")[0]) for row in here.whole.splitlines()]
    assert numbers == list(range(1, last + 1)) and [int(row.split("\t")[0]) for row in here.read.splitlines()] == list(range(1, line + 1))


def test_a_remark_in_night_one_is_checked_by_no_line_of_night_two(tmp_path, made_night):
    sarvam = Sarvam()
    facts = Facts(Requests(sarvam, purse_in(tmp_path)), made_night)
    assert play(facts.what_settles(here_with(made_night, line=LAST), HID, HID, "en")) == 5
    assert LINES["en"][LAST] in sarvam.everything_asked and not [line for line in LINES_OF_TWO["en"].values() if line in sarvam.everything_asked]


def test_a_line_of_night_two_that_was_not_read_yet_settles_nothing(tmp_path, made_night):
    for line, settled in ((17, None), (18, 18)):
        facts = Facts(Requests(Sarvam(line=18), purse_in(tmp_path)), made_night)
        assert play(facts.what_settles(here_with(made_night, line=line), "She left the child.", "She left the child.", "en")) == settled


def test_who_is_who_and_the_names_in_it_go_by_the_talks_line(made_night):
    before, inside = here_with(made_night, line=LAST), here_with(made_night, line=TWO_FIRST)
    assert before.who == WHO and WHO_IN_TWO in inside.who
    for here, there in ((before, False), (inside, True)):
        for asked in (here.into_english("ಅವನು ಬಂದ.", "kn"), here.claim("He came.", "yes or no"), here.answer("Who?", BOTH), here.question("Who?"), here.proof_of_answer("Who?", "He."), here.lines_read("He came.")):
            assert ("Bhika" in repr(asked)) == there


def test_the_real_book_gives_a_talk_at_354_nothing_that_is_told_from_355_on(book):
    here = here_with(book, line=354)
    everything = repr((here.into_english("ಅವನು ಬಂದ.", "kn"), here.claim("He came.", "yes or no"), here.answer("Who?", BOTH), here.question("Who?"), here.lines_read("He came."), here.whole_night("He came."), here.proof_by_the_sheet("Who?", "He.")))
    assert not [name for name in NEW_IN_TWO if name in everything] and told_too_early(everything, 354) == []
    assert "Harnai" in repr(here_with(book, line=355).claim("He came.", "yes or no"))


# A name that was misheard


@pytest.mark.parametrize(("line", "heard"), [(354, "They went to Harnay."), (355, "They went to Harnai.")])
def test_a_misheard_name_is_put_right_only_where_the_talk_has_come_to_it(tmp_path, book, line, heard):
    facts = Facts(Requests(Sarvam(), purse_in(tmp_path)), book)
    assert play(facts.into_english(here_with(book, line=line), "They went to Harnay.", "en")) == heard


def test_what_the_book_writes_small_only_in_night_two_changes_nothing_in_a_talk_of_night_one(tmp_path, made_night, monkeypatch):
    """"dusk" stands in line 15 alone."""
    monkeypatch.setattr("worker.discussion.facts.story_names", lambda but=(): ["Duska"])
    facts = Facts(Requests(Sarvam(), purse_in(tmp_path)), made_night)
    assert play(facts.into_english(here_with(made_night, line=LAST), "It was dusk.", "en")) == "It was Duska."
    assert play(facts.into_english(here_with(made_night, line=TWO_FIRST), "It was dusk.", "en")) == "It was dusk."


@pytest.mark.parametrize(("line", "asks"), [(354, False), (355, True)])
def test_whether_a_remark_about_oneself_names_the_book_goes_by_the_talks_line(tmp_path, book, line, asks):
    """"My family comes from Ratnagiri" is a memory for whoever has not heard of it in the book."""
    sarvam = Sarvam()
    facts = Facts(Requests(sarvam, purse_in(tmp_path)), book)
    play(facts.what_settles(here_with(book, line=line), "My family comes from Ratnagiri.", "My family comes from Ratnagiri.", "en"))
    assert bool(sarvam.asked_to_check) == asks


# The answer


@pytest.mark.parametrize("scores", [{}, {"about": "world", "told": 0.0}, {"about": "view"}, {"itself": 0.9}])
def test_an_answer_that_names_one_is_written_once_more_and_if_it_names_one_again_it_is_not_said(tmp_path, made_night, scores):
    better = Sarvam(answers=[HE_ROWS, NOBODY_NEW], **scores)
    assert answered(tmp_path, made_night, better, LAST).texts["en"] == "Somebody rowed them out."
    assert '"Bhika"' in better.asked("answer")[1]["messages"][-1]["content"] and "without it" in better.asked("answer")[1]["messages"][-1]["content"]
    no_better = Sarvam(answers=[HE_ROWS, HE_ROWS], **scores)
    words = answered(tmp_path, made_night, no_better, LAST)
    assert (words.kind, words.texts["en"]) == ("not_told", NOT_TOLD) and len(no_better.asked("answer")) == 2


def test_the_name_is_looked_for_in_the_words_of_every_language(tmp_path, made_night):
    words = answered(tmp_path, made_night, Sarvam(answers=["en\tHe rowed.\nkn\tಭಿಕಾ ದೋಣಿ ನಡೆಸಿದ."] * 2), LAST)
    assert words.kind == "not_told"


def test_a_talk_that_has_come_to_night_two_is_told_of_him(tmp_path, made_night):
    sarvam = Sarvam(answers=[HE_ROWS])
    assert answered(tmp_path, made_night, sarvam, 15).texts["en"] == "Bhika rowed them out." and len(sarvam.asked("answer")) == 1


def test_who_was_named_in_the_talk_itself_may_be_named_when_somebody_asks_what_was_said(tmp_path, made_night):
    said = (Said(1, ANNA, REMARK, "I know a Bhika."),)
    words = answered(tmp_path, made_night, Sarvam(answers=["en\tAnna knows a Bhika.\nkn\tಅನ್ನಾಗೆ ಭಿಕಾ ಗೊತ್ತು."], about="said"), LAST, "What did Anna say?", said)
    assert (words.kind, words.texts["en"]) == ("answer", "Anna knows a Bhika.")


@pytest.mark.parametrize("scores", [{"about": "world", "told": 0.0}, {"about": "view"}, {}])
def test_whoever_brings_the_name_is_told_only_what_the_lines_tell(tmp_path, made_night, scores):
    for tells, kind in ((0.1, "not_told"), (0.9, "answer")):
        sarvam = Sarvam(answers=[HE_ROWS], tells=tells, **scores)
        assert answered(tmp_path, made_night, sarvam, LAST, "Who is Bhika?").kind == kind and len(sarvam.asked("proof")) == 1


@pytest.mark.parametrize(("line", "proofs"), [(LAST, 0), (TWO_FIRST, 1)])
def test_whether_an_answer_about_the_world_names_somebody_goes_by_the_talks_line(tmp_path, made_night, line, proofs):
    answer = "en\tA lamp gives light.\nkn\tದೀಪ ಬೆಳಕು ಕೊಡುತ್ತದೆ." if line == LAST else HE_ROWS
    sarvam = Sarvam(answers=[answer], about="world", told=0.0)
    assert answered(tmp_path, made_night, sarvam, line).kind == "answer" and len(sarvam.asked("proof")) == proofs


# Night Two, by its number


@pytest.mark.parametrize("question", ["What happened in Night Two?", "ಎರಡನೇ ರಾತ್ರಿಯಲ್ಲಿ ಏನಾಯಿತು?"])
def test_whoever_has_read_night_two_is_answered_from_its_lines_and_whoever_has_not_from_the_sheet(tmp_path, made_night, question):
    for line, state in ((LAST, "Its writer is Sane Guruji"), (TWO_LAST, LINES_OF_TWO["en"][18])):
        sarvam = Sarvam(answers=["en\tMother took a child in her arms.\nkn\tತಾಯಿ ಒಂದು ಮಗುವನ್ನು ಎತ್ತಿಕೊಂಡಳು."], told=0.5)
        assert answered(tmp_path, made_night, sarvam, line, question).kind == "answer"
        assert [state in asked["state"] for asked in sarvam.asked("proof")] == [True], line


# The ear


def test_the_ear_listens_for_the_names_of_the_night_in_which_the_talk_stands_when_it_opens(monkeypatch, made_night):
    heard, at = [], [LAST]
    monkeypatch.setattr(type(made_night), "key_terms", lambda night, language, line: heard.append((language, line)) or ["Shyam"])
    monkeypatch.setattr(visit, "Ear", lambda open_socket, purse, hearer, terms: terms)
    one = SimpleNamespace(_night=made_night, _purse=None, _record=SimpleNamespace(line=lambda: at[0]), _loudspeaker=SimpleNamespace(publish=lambda: None))
    assert visit._Visit._open_ear(one, "en", None) == ["Shyam"]
    at[0] = 15
    visit._Visit._open_ear(one, "kn", None)
    assert heard == [("en", LAST), ("kn", 15)]


def test_the_choice_of_a_line_holds_no_more_than_sarvam_takes_with_both_nights(book):
    """463 lines: three stretches, each with "none" beside it."""
    _, questions = here_with(book, line=463).whole_night("He came.")
    sizes = [len(question["criteria"]) for name, question in questions.items() if name.startswith("line")]
    assert sum(sizes) == 463 + len(sizes) and max(sizes) <= 255 and len(sizes) == 2
    assert "463" in json.dumps(questions)
