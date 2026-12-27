"""An answer in writing says nothing that only the chapter's opening tells. The app begins at line 252; the lines before it are given to the models, so that they understand, and are read to nobody. On the
real first book, with a stand-in for the model that checks: it says "yes" where a line that tells it is among the lines it was given."""

import pytest

from book.reading import Night
from tests.stand_in import written
from tests.worker_stand_ins import ANNA, BINA, Sarvam, club_in, looks, notebook_of, play, press, proof, purse_in, stands_on
from worker.judge import Judge

ILL = "The boy's mother had malaria when the Savitri vow was about to begin."
SERIOUS = "She grew serious as the days of the vow drew near."  # line 251, which nobody had read to whoever was told this at 256
AT = 256


class Honest(Sarvam):
    """Proves a sentence only by a line that tells it, and lays under an answer the line that tells most of it."""

    TELLS = {ILL: "My mother was ill with malaria.", SERIOUS: "my mother would grow serious."}

    async def _check(self, **request):
        self.asked_to_check.append(request)
        questions, state = request["questions"], request["state"]
        if "tells" in questions:
            said = [line for sentence, line in self.TELLS.items() if sentence in questions["tells"]["instructions"]]
            return proof() if all(line in state for line in said) else proof(tells=0.1)
        if "line" in questions:
            there = questions["line"]["criteria"]
            return stands_on({251: 0.9} if "251" in there else {AT: 0.8} if str(AT) in there else {next(iter(there)): 0.0}, none=0.05)
        return looks()


@pytest.fixture(scope="module")
def book():
    return Night()


def asked(folder, book, sarvam, person=ANNA, line=AT, way="eye"):
    notebook = notebook_of(club_in(folder), person)
    judge = Judge(sarvam, purse_in(folder), book, notebook)
    ask = notebook.ask(press(notebook._db, person, line=line, way=way))

    async def walk():
        answer = await judge.answer(ask, "What was the matter with the boy's mother?")
        return answer, await judge.line_under(ask, "What was the matter with the boy's mother?", answer.text)

    return play(walk())


def test_what_only_the_opening_tells_is_taken_out_of_an_answer_in_writing(tmp_path, book):
    assert book.first == 252 and "grow serious" in book.lines("en")[251]
    answer, line = asked(tmp_path, book, Honest(writings=[written(f"{ILL} {SERIOUS}")]))
    assert (answer.kind, answer.text) == ("answer", ILL) and line.line == AT


def test_and_an_answer_that_nothing_else_tells_is_not_given(tmp_path, book):
    sarvam = Honest(writings=[written(SERIOUS)])
    sarvam.TELLS = {SERIOUS: "my mother would grow serious.", ILL: ""}
    answer, _ = asked(tmp_path, book, sarvam, line=255)
    assert (answer.kind, answer.text) == ("not_told", "The book hasn’t told us that yet.")


def test_aloud_everything_stays_as_it_was(tmp_path, book):
    sarvam = Honest(writings=[written(f"{ILL} {SERIOUS}")])
    answer, _ = asked(tmp_path, book, sarvam, way="ear")
    assert (answer.kind, answer.text) == ("answer", f"{ILL} {SERIOUS}") and "grow serious" in sarvam.asked_to_check[0]["state"]


def test_whoever_writes_and_whoever_is_asked_before_an_answer_still_have_every_line(tmp_path, book):
    sarvam = Honest(writings=[written(ILL), written("ಅವಳಿಗೆ ಮಲೇರಿಯಾ ಇತ್ತು.")])
    asked(tmp_path, book, sarvam, person=BINA)
    first, second = sarvam.asked_to_check[:2]
    assert "later" in first["questions"] and "grow serious" in first["state"] and "grow serious" in sarvam.asked_to_write[0]["messages"][0]["content"]
    assert "tells" in second["questions"] and "grow serious" not in second["state"] and "ill with malaria" in second["state"]
