"""A question about the book itself, its writer or Svaram is answered from the sheet and from nothing else; and what comes later stays as closed as it was."""

import asyncio

import pytest

from book.about import about_at
from tests.both_nights import the_book_of
from tests.made_night import LAST, LINES_OF_TWO, TWO_FIRST, night_in
from tests.never_told import told_too_early
from tests.stand_in import refused, written
from tests.test_worker_judge import EN, ask_judge  # noqa: F401
from tests.worker_discussion_kit import here_with
from tests.worker_discussion_sarvam import Sarvam as InATalk
from tests.worker_discussion_scene import run as in_a_club  # noqa: F401
from tests.worker_evening_scene import evening, until  # noqa: F401
from tests.worker_stand_ins import ANNA, BINA, Sarvam, club_in, looks, notebook_of, press, proof, same
from worker.told import told_to

NOT_KNOWN = {"en": "That I don’t know.", "kn": "ಅದು ನನಗೆ ಗೊತ್ತಿಲ್ಲ."}
WHO_WROTE_IT = "Sane Guruji wrote it, in Nashik jail in 1933."
A_NAME_FROM_MEMORY = "Sane Guruji wrote it for his niece."


# It is given in all four places


@pytest.mark.parametrize("person", [ANNA, BINA], ids=["en", "kn"])
@pytest.mark.parametrize("way", ["ear", "eye"], ids=["aloud", "in writing"])
def test_whoever_asks_alone_is_answered_with_the_sheet_at_hand(tmp_path, made_night, person, way):
    notebook = notebook_of(club_in(tmp_path), person)
    given = told_to(notebook.ask(press(notebook._db, person, way=way)), "Who wrote it?", made_night, notebook)
    code = "kn" if person == BINA else "en"
    assert about_at(made_night, 7).for_questions("Who wrote it?").text((code,)) in given.to_write[0]["content"] and NOT_KNOWN[code] in given.to_write[0]["content"]


@pytest.mark.parametrize(("nights", "says"), [(1, "Milestone Two is not here yet."), (2, "Milestone One and Milestone Two of the book; Milestone Three is not here yet.")])
def test_everybody_is_given_the_sheet_of_the_nights_that_are_here_alone_and_in_a_talk(tmp_path, nights, says):
    """Also whoever is still inside Night One: it is given by what is here, not by who asks."""
    book = night_in(tmp_path / "book", nights=nights)
    for line in (7, LAST, TWO_FIRST)[: nights + 1]:
        notebook = notebook_of(club_in(tmp_path / str(line)), ANNA)
        alone, here = told_to(notebook.ask(press(notebook._db, ANNA, line=line)), "Who?", book, notebook), here_with(book, line=line)
        for given in (alone.to_write[0]["content"], alone.about, here.answer("Who?", ("en", "kn"))[0]["content"], here.proof_by_the_sheet("Who?", "She.")[0]):
            assert says in given and given.count("not here yet") == 1, line


def test_in_a_clubs_talk_it_is_at_hand(in_a_club):  # noqa: F811
    async def walk(scene):
        scene.presses(ANNA, "ask")
        scene.opens(ANNA)
        await scene.says(ANNA, "Who wrote it?")
        await asyncio.sleep(12)

    asked = in_a_club(walk).sarvam.asked("answer")
    assert len(asked) == 1 and "Its writer is Sane Guruji" in asked[0]["messages"][0]["content"] and "ಸಾನೆ ಗುರೂಜಿ" in asked[0]["messages"][0]["content"]


def test_at_the_open_evening_it_is_at_hand(evening):  # noqa: F811
    async def walk(scene):
        scene.comes()
        await until(lambda: None in scene.turns)
        scene.asks_svaram()
        scene.opens(scene.visitor)
        await scene.says(scene.visitor, "Who wrote it?")
        await asyncio.sleep(12)

    asked = evening(walk).sarvam.asked("answer")
    assert len(asked) == 1 and "Its writer is Sane Guruji" in asked[0]["messages"][0]["content"]


def test_no_request_holds_anything_that_comes_later_with_the_real_book_either(tmp_path):
    """At the end of each night: nothing that is never told, and in Night One nothing that only Night Two tells."""
    book = the_book_of(2, tmp_path)
    for line in (354, 463):
        assert told_too_early(repr((here_with(book, line=line).answer("Who?", ("en", "kn")), here_with(book, line=line).whole_night("Who?"))), line) == []


def test_no_request_holds_anything_that_comes_later(tmp_path, made_night):
    notebook = notebook_of(club_in(tmp_path), BINA)
    for way in ("ear", "eye"):
        given = told_to(notebook.ask(press(notebook._db, BINA, way=way)), "Who?", made_night, notebook)
        assert told_too_early(repr((given.to_write, given.state, given.questions, given.proof_by_the_sheet("She.")))) == []
    here = here_with(made_night)
    assert told_too_early(repr((here.answer("Who?", ("en", "kn")), here.question("Who?"), here.proof_by_the_sheet("Who?", "She.")))) == []


def test_whether_it_asks_for_the_book_itself_is_asked_beside_the_three_others_which_stay_word_for_word(tmp_path, made_night):
    """Among the kinds it took two questions about the story away from those that had been answered."""
    notebook = notebook_of(club_in(tmp_path), ANNA)
    alone, here = told_to(notebook.ask(press(notebook._db, ANNA)), "Who?", made_night, notebook).questions, here_with(made_night).question("Who?")[1]
    assert list(alone) == ["later", "told", "about", "itself"] == list(here) and alone["itself"] == here["itself"]
    assert "who wrote it" in alone["itself"]["criteria"]["true"] and "what one can do here" in alone["itself"]["criteria"]["true"]
    assert set(alone["about"]["criteria"]) == {"story", "world", "view", "friends"} and "the writer and his time" in alone["about"]["criteria"]["world"]


def test_whoever_asks_for_the_others_is_not_told_of_the_book(ask_judge):  # noqa: F811
    assert ask_judge(Sarvam(checks=[looks(about="friends", itself=0.9)]))[0] == "not_heard"


ASKED_OF_IT = ["Who are you?", "What can I do here?", "Can I hear Night Two here?", "Can I hear Milestone Two here?", "What does the name of the book mean?", "ನೀವು ಯಾರು?", "ನಾನು ಇಲ್ಲಿ ಏನು ಮಾಡಬಹುದು?", "ಪುಸ್ತಕದ ಹೆಸರಿನ ಅರ್ಥ ಏನು?"]


@pytest.mark.parametrize("question", ASKED_OF_IT)
@pytest.mark.parametrize("scores", [{"about": "story", "later": 0.8, "told": 0.1}, {"about": "story", "told": 0.0}, {"about": "world", "told": 0.0}, {"about": "view", "later": 0.8, "told": 0.0}])
def test_a_plain_question_of_that_kind_goes_to_the_sheet_whatever_the_check_took_it_for(ask_judge, tmp_path, made_night, question, scores):  # noqa: F811
    """In the first measure "Who are you?" was a question about the story, and "What can I do here?" was held as one about later."""
    said = "This app has Milestone One of the book."
    assert ask_judge(Sarvam(checks=[looks(**scores), proof()], writings=[written(said)]), question=question)[:2] == ("answer", said)
    sarvam = InATalk(answers=[f"en\t{said}\nkn\tಇಲ್ಲಿ ಮೊದಲ ರಾತ್ರಿ ಇದೆ."], **scores)
    assert said_in_a_talk(made_night, tmp_path, sarvam, question).kind == "answer" and "Its writer is Sane Guruji" in sarvam.asked("proof")[0]["state"]


@pytest.mark.parametrize("question", ["What happens in Night Two?", "What happens in Milestone Two?", "ಎರಡನೇ ರಾತ್ರಿಯಲ್ಲಿ ಏನಾಗುತ್ತದೆ?", "ಎರಡನೇ ಮೈಲಿಗಲ್ಲಿನಲ್ಲಿ ಏನಾಗುತ್ತದೆ?"])
def test_a_question_about_later_that_goes_there_too_is_held_as_ever(ask_judge, question):  # noqa: F811
    sarvam = Sarvam(checks=[looks(later=0.9, told=0.0), proof(tells=0.1), proof(tells=0.1)], writings=[written("They go to the river. And they swim.")])
    assert ask_judge(sarvam, question=question)[:2] == ("held", EN["held"])


OF_NIGHT_TWO = ["What happened in Milestone Two?", "ಮೈಲಿಗಲ್ಲು 2 ರಲ್ಲಿ ಏನಾಯಿತು?", "What happened in Night Two?", "What did mother do in the second night?", "ರಾತ್ರಿ 2 ರಲ್ಲಿ ಏನಾಯಿತು?", "ಎರಡನೇ ರಾತ್ರಿಯಲ್ಲಿ ತಾಯಿ ಏನು ಮಾಡಿದಳು?"]


@pytest.mark.parametrize("question", OF_NIGHT_TWO)
@pytest.mark.parametrize("way", ["ear", "eye"])
def test_whoever_has_begun_night_two_is_answered_from_its_lines_and_whoever_has_not_from_the_sheet(tmp_path, made_night, question, way):
    """The sheet knows nothing of what happens in it, so whoever has read it would never be told."""
    said = "Mother took a child in her arms, on the second night, in Milestone Two."
    for line, state in ((LAST, "Its writer is Sane Guruji"), (21, LINES_OF_TWO["en"][18])):
        sarvam = Sarvam(checks=[looks(told=0.5), proof()], writings=[written(said)])
        assert asked_at(tmp_path / f"{line}{way}", made_night, sarvam, line, question, way) == ("answer", said)
        assert state in sarvam.asked_to_check[1]["state"], line


@pytest.mark.parametrize("question", ["Is there a Night Three?", "Is there a Milestone Three?", "ಮೂರನೇ ರಾತ್ರಿ ಇದೆಯೇ?", "ಮೂರನೇ ಮೈಲಿಗಲ್ಲು ಇದೆಯೇ?"])
def test_whether_there_is_a_night_three_is_answered_from_the_sheet_also_where_night_two_has_been_read(tmp_path, made_night, question):
    said = "Milestone Three is not here yet."
    for line in (7, LAST, 21):
        sarvam = Sarvam(checks=[looks(told=0.0, later=0.8), proof()], writings=[written(said)])
        assert asked_at(tmp_path / str(line), made_night, sarvam, line, question) == ("answer", said)
        assert "Milestone Three is not here yet." in sarvam.asked_to_check[1]["state"] and "He hid it" not in sarvam.asked_to_check[1]["state"]


@pytest.mark.parametrize(("line", "says"), [(LAST, "In Night Two a child cries."), (LAST, "In Milestone Two a child cries."), (21, "In Night Three there are flowers."), (21, "In Milestone Three there are flowers.")])
def test_an_answer_that_tells_of_a_night_not_begun_is_not_said(tmp_path, made_night, line, says):
    """Whatever the question was taken for: the sheet does not have it."""
    sarvam = Sarvam(checks=[looks(told=0.9), proof(tells=0.1)], writings=[written(says)])
    assert asked_at(tmp_path, made_night, sarvam, line, "And then?") == ("not_known", NOT_KNOWN["en"]) and "Its writer is Sane Guruji" in sarvam.asked_to_check[1]["state"]


def asked_at(folder, night, sarvam, line, question, way="ear"):
    from tests.worker_stand_ins import play, purse_in
    from worker.judge import Judge

    notebook = notebook_of(club_in(folder), ANNA)
    answer = play(Judge(sarvam, purse_in(folder), night, notebook).answer(notebook.ask(press(notebook._db, ANNA, line=line, way=way)), question))
    return answer.kind, answer.text


# Alone


@pytest.mark.parametrize("kind", ["story", "world", "view"])
@pytest.mark.parametrize("way", ["ear", "eye"])
@pytest.mark.parametrize("scores", [{}, {"told": 0.0}, {"told": 0.0, "later": 0.9}])
def test_an_answer_from_the_sheet_is_given_whatever_the_lines_tell(ask_judge, way, scores, kind):  # noqa: F811
    sarvam = Sarvam(checks=[looks(about=kind, itself=0.5, **scores), proof()], writings=[written(WHO_WROTE_IT)])
    assert ask_judge(sarvam, way=way)[:2] == ("answer", WHO_WROTE_IT)
    proving = sarvam.asked_to_check[1]
    assert "Its writer is Sane Guruji" in proving["state"] and "He hid it under the mat." not in proving["state"], "the sheet proves it, not the lines"
    assert WHO_WROTE_IT in proving["questions"]["tells"]["instructions"]


@pytest.mark.parametrize("way", ["ear", "eye"])
@pytest.mark.parametrize(("later", "kind"), [(0.05, "not_known"), (0.4, "held"), (0.95, "held")])
@pytest.mark.parametrize("bad", [proof(tells=0.49), proof(adds=0.5), proof(gives=0.49)], ids=["not told", "more", "beside"])
def test_what_says_more_of_the_book_than_the_sheet_is_not_said(ask_judge, way, later, kind, bad):  # noqa: F811
    """And a question that may be about what comes later gets what it always got."""
    sarvam = Sarvam(checks=[looks(itself=0.5, told=0.0, later=later), bad], writings=[written(A_NAME_FROM_MEMORY)])
    assert ask_judge(sarvam, way=way)[:2] == (kind, NOT_KNOWN["en"] if kind == "not_known" else EN["held"])


def test_the_first_sentence_alone_may_stand_on_the_sheet(ask_judge):  # noqa: F811
    two = f"{WHO_WROTE_IT} He wrote it for his niece."
    sarvam = Sarvam(checks=[looks(itself=0.5), proof(adds=0.9), proof()], writings=[written(two)])
    assert ask_judge(sarvam)[:2] == ("answer", WHO_WROTE_IT)


@pytest.mark.parametrize("says", [NOT_KNOWN["en"], "That I don't know.", EN["not_told"]])
def test_what_the_sheet_does_not_hold_is_one_plain_sentence_and_never_that_the_book_has_not_told_it(ask_judge, says):  # noqa: F811
    sarvam = Sarvam(checks=[looks(itself=0.5, told=0.0)], writings=[written(says)])
    assert ask_judge(sarvam)[:2] == ("not_known", NOT_KNOWN["en"]) and len(sarvam.asked_to_check) == 1


@pytest.mark.parametrize("about", ["world", "view"])
@pytest.mark.parametrize(("second", "kind"), [(proof(), "answer"), (proof(tells=0.1), "not_known")])
def test_whatever_the_question_was_taken_for_a_word_about_the_writer_stands_on_the_sheet(ask_judge, about, second, kind):  # noqa: F811
    sarvam = Sarvam(checks=[looks(about=about, told=0.0), second], writings=[written(WHO_WROTE_IT)])
    assert ask_judge(sarvam)[:2] == (kind, WHO_WROTE_IT if kind == "answer" else NOT_KNOWN["en"])
    assert "Its writer is Sane Guruji" in sarvam.asked_to_check[1]["state"]


def test_a_word_that_the_sheet_explains_with_somebody_of_the_story_is_told(ask_judge):  # noqa: F811
    """"What does Shyamchi Aai mean?" No line tells it."""
    said = "It means Shyam's mother."
    sarvam = Sarvam(checks=[looks(about="world", told=0.0), proof()], writings=[written(said)])
    assert ask_judge(sarvam, question="What does Shyamchi Aai mean?")[:2] == ("answer", said)
    assert "Its writer is Sane Guruji" in sarvam.asked_to_check[1]["state"]


def test_a_check_that_fails_is_no_answer(ask_judge):  # noqa: F811
    assert ask_judge(Sarvam(checks=[looks(itself=0.5), refused(500)], writings=[written(WHO_WROTE_IT)]))[0] == "no_check"


def test_in_writing_no_line_of_the_book_is_looked_for_under_it(tmp_path, made_night):
    sarvam = Sarvam(checks=[looks(itself=0.5), proof()], writings=[written(WHO_WROTE_IT)])
    told = asked_in_writing(tmp_path, made_night, sarvam, ANNA)
    assert (told["kind"], told["text"], told["book"]) == ("answer", WHO_WROTE_IT, None) and told["sound"]
    assert not any("line" in request["questions"] for request in sarvam.asked_to_check)


def test_it_is_put_into_her_language_with_the_names_as_her_page_has_them(tmp_path, made_night):
    kannada = "ಇದನ್ನು ಸಾನೆ ಗುರೂಜಿಯವರು 1933ರಲ್ಲಿ ನಾಸಿಕ್ ಜೈಲಿನಲ್ಲಿ ಬರೆದರು."
    sarvam = Sarvam(checks=[looks(itself=0.5), proof(), same()], writings=[written(WHO_WROTE_IT), written("ಇದನ್ನು ಸಾಣೆ ಅವರು ಬರೆದರು."), written(kannada)])
    told = asked_in_writing(tmp_path, made_night, sarvam, BINA)
    assert (told["kind"], told["text"], told["book"]) == ("answer", kannada, None)
    assert "Sane Guruji = ಸಾನೆ ಗುರೂಜಿ" in sarvam.asked_to_write[1]["messages"][0]["content"]
    assert "Its writer is Sane Guruji" in sarvam.asked_to_check[2]["state"]


def asked_in_writing(folder, night, sarvam, person):
    from tests.worker_stand_ins import play, purse_in
    from worker.in_writing import answer_in_writing
    from worker.judge import Judge

    notebook = notebook_of(club_in(folder), person)
    judge = Judge(sarvam, purse_in(folder), night, notebook)
    pressed = notebook.ask(press(notebook._db, person, way="eye"))

    async def walk():
        return await answer_in_writing(judge, night, notebook, pressed, notebook.write_question(pressed, "Who?"), "Who?")

    return play(walk())


# In a talk

OF_THE_BOOK = "en\tSane Guruji wrote it.\nkn\tಇದನ್ನು ಸಾನೆ ಗುರೂಜಿ ಬರೆದರು."


def said_in_a_talk(night, folder, sarvam, question="Who wrote it?"):
    from tests.worker_stand_ins import play, purse_in
    from worker.discussion.answers import Answers
    from worker.discussion.requests import Requests

    answers = Answers(Requests(sarvam, purse_in(folder)), night)
    return play(answers.answer(here_with(night), question, ("en", "kn")))


@pytest.mark.parametrize(
    ("scores", "kind"),
    [
        ({"itself": 0.5, "told": 0.0}, "answer"), ({"itself": 0.5, "told": 0.0, "later": 0.9}, "answer"),
        ({"itself": 0.5, "told": 0.0, "adds": 0.5}, "not_known"), ({"itself": 0.5, "told": 0.0, "later": 0.9, "tells": 0.1}, "held"),
        ({"about": "world", "told": 0.0}, "answer"), ({"about": "world", "told": 0.0, "tells": 0.1}, "not_known"),
        ({"about": "view", "told": 0.0, "tells": 0.1}, "not_known"),
    ],
)  # fmt: skip
def test_in_a_talk_it_stands_on_the_sheet_or_is_not_said(tmp_path, made_night, scores, kind):
    sarvam = InATalk(answers=[OF_THE_BOOK], **scores)
    words = said_in_a_talk(made_night, tmp_path, sarvam)
    assert words.kind == kind and words.texts["en"] == {"answer": "Sane Guruji wrote it.", "not_known": NOT_KNOWN["en"], "held": EN["held"]}[kind]
    assert "Its writer is Sane Guruji" in sarvam.asked("proof")[0]["state"]


def test_in_a_talk_too_the_first_sentence_alone_may_stand_on_the_sheet_in_every_language(tmp_path, made_night):
    """In the measure "You can hear it or read it, and ask" was thrown away with what came after it."""
    more = "en\tSane Guruji wrote it. He wrote it for his niece.\nkn\tಇದನ್ನು ಸಾನೆ ಗುರೂಜಿ ಬರೆದರು. ತಮ್ಮ ಸೊಸೆಗಾಗಿ ಬರೆದರು."
    sarvam = InATalk(itself=0.9, told=0.0, answers=[more], of={"niece": {"tells": 0.1}})
    assert said_in_a_talk(made_night, tmp_path, sarvam).texts == {"en": "Sane Guruji wrote it.", "kn": "ಇದನ್ನು ಸಾನೆ ಗುರೂಜಿ ಬರೆದರು."}
    one_row_is_shorter = more.replace(" ತಮ್ಮ ಸೊಸೆಗಾಗಿ ಬರೆದರು.", "")
    sarvam = InATalk(itself=0.9, told=0.0, answers=[one_row_is_shorter], of={"niece": {"tells": 0.1}})
    assert said_in_a_talk(made_night, tmp_path, sarvam).kind == "not_known", "nobody knows whether the first ones say the same"


def test_a_plain_no_is_an_answer_too(made_night):
    """"Night Two is not here yet" did not count as giving what was asked for."""
    _, asked = here_with(made_night).proof_by_the_sheet("Can I hear Night Two?", "It is not here yet.")
    assert "a yes or a no" in asked["gives"]["instructions"]
    assert "a yes or a no" not in here_with(made_night).proof_of_answer("Is it?", "No.")[1]["gives"]["instructions"], "the lines are asked as they were measured"


@pytest.mark.parametrize("word", ["NOT_KNOWN", "NOT_TOLD"])
def test_in_a_talk_too_it_is_said_plainly_that_it_is_not_known(tmp_path, made_night, word):
    words = said_in_a_talk(made_night, tmp_path, InATalk(itself=0.5, told=0.0, answers=[f"en\t{word}\nkn\t{word}"]))
    assert (words.kind, words.texts) == ("not_known", NOT_KNOWN)


# Whose words they are


def test_what_she_said_herself_is_never_told_to_her_as_somebody_elses(evening):  # noqa: F811
    """"I don't know who wrote it", he had said; and was told: "A guest asked the same thing just now"."""

    async def walk(scene):
        scene.db.execute("UPDATE people SET name = CASE WHEN played > 0 THEN 'Leela' ELSE '' END")  # whoever visits has no name there
        scene.comes()
        await until(lambda: None in scene.turns)
        scene.opens(scene.visitor)
        await scene.says(scene.visitor, "I don't know who wrote it.")
        await asyncio.sleep(12)
        scene.asks_svaram()
        await scene.says(scene.visitor, "Who wrote it?")
        await asyncio.sleep(12)

    scene = evening(walk)
    asked = scene.sarvam.asked("answer")[0]["messages"][0]["content"]
    assert "\nA guest: " not in asked and "\nThe one who asks you now: I don't know who wrote it." in asked and "say “you”, never" in " ".join(asked.split())


def test_in_a_club_the_one_who_asks_is_named_and_marked_and_nobody_else_is(in_a_club):  # noqa: F811
    async def walk(scene):
        for person in (ANNA, BINA):
            scene.opens(person)
            await scene.says(person, "I liked the well.")
            await asyncio.sleep(8)
        scene.presses(ANNA, "ask")
        await scene.says(ANNA, "What did I say?")
        await asyncio.sleep(12)

    asked = in_a_club(walk).sarvam.asked("answer")[0]["messages"][0]["content"]
    assert "\nAnna, who asks you now: " in asked and "\nBina: " in asked
