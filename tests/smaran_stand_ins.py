"""Stand-ins for the making of cards: what Sarvam writes, what it checks, what it puts into Kannada and back, and its voice."""

import asyncio
import json
from types import SimpleNamespace

from tests.made_night import FIRST, LAST, LINES
from tests.stand_in import refused, spoken, wav_bytes, written
from tests.worker_stand_ins import AT_ONCE

LETTERS = ("ಅ", "ಆ", "ಇ", "ಈ", "ಉ", "ಎ", "ಏ", "ಐ", "ಒ", "ಓ", "ಔ", "ಋ")  # so that no two Kannada texts are the same
WORDS = ("one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve")
GOOD = {"tells": 0.9, "adds": 0.1, "answers": 0.9, "same": 0.9}
READS_BACK = "sarvam-105b"  # the model that puts a text back into English


def a_card(place=0, languages=("en", "kn"), line=None, words=None, many=2, **other):
    """One card as the model gives it. `other`: a part that is to be otherwise."""
    line = line or FIRST + (place + 1) % (LAST - FIRST + 1)  # 5, 6, 7 ... 13, 4, and again from 5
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


def english(place=0, **other):
    """One card in English alone, as the night's cards are asked for."""
    return a_card(place, ("en",), **other)


def _dictionary():
    """{English: Kannada} of every text of the cards above."""
    whole = [a_card(place, many=3) for place in range(len(WORDS))]
    return {text["en"]: text["kn"] for card in whole for text in (card["question"], card["title"], *card["points"])}


class CardModels:
    """Stands in for Sarvam's client. Like the real one it refuses the sixth request at once. `writings` (whole sets of cards) and `checks` come back
    in order, an error is raised; after them the answers are good ones. `doubts`: {a piece of what is asked: the probability that comes back for it}.
    `voices`: as `writings`. `puts`: {English: what comes for it in Kannada}, `backs`: {Kannada: what comes for it in English}; either may be a list,
    of which one is taken each time. `rests`: {a question of a card: {line of the book: how likely the card rests on it}}; without it no line is found."""

    def __init__(self, writings=(), checks=(), voices=(), doubts=None, puts=None, backs=None, rests=None):
        self.writings, self.checks, self.voices, self.doubts = list(writings), list(checks), list(voices), doubts or {}
        self.rests, self.puts = rests or {}, _dictionary() | (puts or {})
        self.backs = {theirs: ours for ours, theirs in _dictionary().items()} | (backs or {})
        self.asked_to_write, self.asked_to_check, self.asked_to_say = [], [], []
        self.asked_to_put, self.asked_to_read_back = [], []
        self.under_way = self.most_at_once = self.too_many = 0
        self.chat = SimpleNamespace(completions=self._write)
        self.decisions = SimpleNamespace(create=self._check)
        self.text_to_speech = SimpleNamespace(convert=self._say)

    async def _write(self, **request):
        text = request["messages"][-1]["content"]
        if request["model"] == READS_BACK:
            self.asked_to_read_back.append(request)
            return await self._next([], lambda: _translated(self.backs, text))
        if "response_format" not in request:
            self.asked_to_put.append(request)
            return await self._next([], lambda: _translated(self.puts, text))
        self.asked_to_write.append(request)
        shape = request["response_format"]["json_schema"]["schema"]["properties"]["cards"]
        languages = tuple(shape["items"]["properties"]["title"]["properties"])
        return await self._next(self.writings, lambda: cards(*(a_card(n, languages) for n in range(shape["minItems"]))))

    async def _check(self, **request):
        self.asked_to_check.append(request)
        return await self._next(self.checks, lambda: self._looks(request["questions"]))

    async def _say(self, **request):
        self.asked_to_say.append(request)
        return await self._next(self.voices, lambda: spoken(wav_bytes()))

    def _looks(self, questions):
        def sure(name, asked):
            return next((sure for piece, sure in self.doubts.items() if piece in asked), GOOD[name.split("_")[0]])

        answers = {name: SimpleNamespace(noul=sure(name, one["instructions"])) for name, one in questions.items() if one["type"] == "noul"}
        for name, one in questions.items():
            if one["type"] == "choice":
                answers[name] = SimpleNamespace(probabilities=self._line_of(one))
        return SimpleNamespace(answers=answers, usage=SimpleNamespace(input_tokens=1000))

    def _line_of(self, asked):
        """As the real one it can only choose what it was offered."""
        found = next((lines for question, lines in self.rests.items() if question in asked["instructions"]), {})
        sure = {name: found.get(int(name), 0.0) for name in asked["criteria"] if name != "none"}
        return sure | {"none": 1.0 - sum(sure.values())}

    async def _next(self, answers, usual):
        if self.under_way == AT_ONCE:
            self.too_many += 1
            raise refused(429)
        self.under_way += 1
        self.most_at_once = max(self.most_at_once, self.under_way)
        try:
            await asyncio.sleep(0)
            answer = answers.pop(0) if answers else usual()
        finally:
            self.under_way -= 1
        if isinstance(answer, Exception):
            raise answer
        return answer

    @property
    def everything_asked(self):
        asked = self.asked_to_write, self.asked_to_put, self.asked_to_read_back, self.asked_to_check, self.asked_to_say
        return "".join(repr(one) for one in asked)

    @property
    def requests(self):
        return sum(len(one) for one in (self.asked_to_write, self.asked_to_put, self.asked_to_read_back, self.asked_to_check, self.asked_to_say))

    @property
    def questions(self):
        """Everything the checking model was asked, in order."""
        return [question["instructions"] for request in self.asked_to_check for question in request["questions"].values()]


def _translated(dictionary, text):
    answer = dictionary[text]
    answer = answer.pop(0) if isinstance(answer, list) else answer
    return written(answer) if isinstance(answer, str) else answer
