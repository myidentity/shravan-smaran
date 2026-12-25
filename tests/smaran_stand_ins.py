"""Stand-ins for the making of cards: what Sarvam writes, what it checks, its voice, and a store in which cards are wanted."""

import asyncio
import json
from types import SimpleNamespace

from tests.made_night import LINES
from tests.stand_in import spoken, wav_bytes, written
from tests.worker_stand_ins import press
from worker.notebook import Notebook

LETTERS = ("ಅ", "ಆ", "ಇ", "ಈ")  # so that no two Kannada texts are the same
WORDS = ("one", "two", "three", "four")
GOOD = {"tells": 0.9, "adds": 0.1, "answers": 0.9}


def answered(self):
    """[(question, answer)] of all they asked that got an answer, in order, whatever the pause."""
    sql = "SELECT heard, answer FROM questions WHERE person = ? AND kind = 'answer' ORDER BY id"
    return [tuple(row) for row in self._db.execute(sql, (self._person,))]


if not hasattr(Notebook, "answered"):  # it stands in for the notebook's own until that is there
    Notebook.answered = answered


def a_card(place=0, languages=("en", "kn"), line=None, words=None, many=2, **other):
    """One card as the model gives it. `other`: a part that is to be otherwise."""
    line = line or 5 + place
    texts = {
        "question": {"en": f"What did Shyam do at {WORDS[place]}?", "kn": f"ಶ್ಯಾಮ ಏನು ಮಾಡಿದ {LETTERS[place]}?"},
        "title": {"en": f"Shyam at {WORDS[place]}", "kn": f"ಶ್ಯಾಮ {LETTERS[place]}"},
    }
    point = [{"en": f"Shyam hid key {n} at {WORDS[place]}.", "kn": f"ಶ್ಯಾಮ ಬಚ್ಚಿಟ್ಟ {n} {LETTERS[place]}."} for n in range(1, many + 1)]
    card = {name: _in(text, languages) for name, text in texts.items()} | {"points": [_in(text, languages) for text in point]}
    return card | {"quote": {"line": line, "words": words or LINES["mr"][line]}} | other


def _in(text, languages):
    return {code: text[code] for code in languages}


def cards(*cards):
    """The model's whole answer."""
    return written(json.dumps({"cards": list(cards)}, ensure_ascii=False))


class CardModels:
    """Stands in for Sarvam's client. `writings` and `checks` come back in order, an error is raised; after them the answers
    are good ones. `doubts`: {a piece of what is asked: the probability that comes back for it}. `voices`: as `writings`."""

    def __init__(self, writings=(), checks=(), voices=(), doubts=None):
        self.writings, self.checks, self.voices, self.doubts = list(writings), list(checks), list(voices), doubts or {}
        self.asked_to_write, self.asked_to_check, self.asked_to_say = [], [], []
        self.chat = SimpleNamespace(completions=self._write)
        self.decisions = SimpleNamespace(create=self._check)
        self.text_to_speech = SimpleNamespace(convert=self._say)

    async def _write(self, **request):
        self.asked_to_write.append(request)
        shape = request["response_format"]["json_schema"]["schema"]["properties"]["cards"]
        languages = tuple(shape["items"]["properties"]["title"]["properties"])
        return await _next(self.writings, lambda: cards(*(a_card(n, languages) for n in range(shape["minItems"]))))

    async def _check(self, **request):
        self.asked_to_check.append(request)
        return await _next(self.checks, lambda: self._looks(request["questions"]))

    async def _say(self, **request):
        self.asked_to_say.append(request)
        return await _next(self.voices, lambda: spoken(wav_bytes()))

    def _looks(self, questions):
        def sure(name, asked):
            return next((sure for piece, sure in self.doubts.items() if piece in asked), GOOD[name.split("_")[0]])

        answers = {name: SimpleNamespace(noul=sure(name, question["instructions"])) for name, question in questions.items()}
        return SimpleNamespace(answers=answers, usage=SimpleNamespace(input_tokens=1000))

    @property
    def everything_asked(self):
        return repr(self.asked_to_write) + repr(self.asked_to_check) + repr(self.asked_to_say)


async def _next(answers, usual):
    await asyncio.sleep(0)
    answer = answers.pop(0) if answers else usual()
    if isinstance(answer, Exception):
        raise answer
    return answer


def want_night(db, person, line=13, wanted_at=100, tries=0, state="wanted"):
    sql = "INSERT INTO card_sets (person, line, wanted_at, tries, state) VALUES (?, ?, ?, ?, ?)"
    return db.execute(sql, (person, line, wanted_at, tries, state)).lastrowid


def asks(db, person, heard, answer, kind="answer", **where):
    """One private question of a person's, answered or not."""
    notebook = Notebook(db, person)
    question = notebook.write_question(notebook.ask(press(db, person, **where)), heard)
    if kind:
        notebook.write_answer(question, kind, answer)
    return question
