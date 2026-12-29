"""Stands in for Sarvam's two models in a discussion. Many requests are on their way at once there, so it looks at what it is
asked and answers by that, not in an order. Like the real one it refuses a request that comes while five are under way. Nothing is paid."""

import asyncio
from types import SimpleNamespace

from tests.stand_in import refused, written
from tests.worker_stand_ins import AT_ONCE

HID = "Shyam hid the key in the well."  # what a friend has wrong: it was under the mat, line 5
ACROSS = {"English": "She put it into English.", "Kannada": "ಅವಳ ಮಾತು ಕನ್ನಡದಲ್ಲಿ.", "Hindi": "उसकी बात हिन्दी में।"}  # what a line for another's page comes to, where a test says nothing else
ANSWER = "en\tHe hid it under the mat.\nkn\tಅವನು ಅದನ್ನು ಚಾಪೆಯ ಕೆಳಗೆ ಬಚ್ಚಿಟ್ಟ."
WRONG = {  # a remark that is put right with line 5
    "claim": 0.9, "read": 0.95, "whole": 0.95, "right": 0.05, "line": 5, "sure": 0.8, "none": 0.05, "before": 0.1,
    "kind": "fact", "kind_sure": 0.6,  # the same as `claim`, asked as a choice
    "behind": 0.05,  # asked only where nothing but the kind "opinion" keeps Svaram silent
    "as_said": 0.95, "right_as_said": 0.05,  # asked once more in the language in which it was said
}
HARMLESS = {"claim": 0.1, "kind": "opinion", "read": 0.1, "whole": 0.1, "right": 0.6}
ASKED = {"itself": 0.05, "later": 0.05, "told": 0.9, "about": "story", "about_sure": 0.9, "tells": 0.9, "adds": 0.1, "gives": 0.9}


class Sarvam:
    """`of`: {a piece of a remark or a question: the scores that differ for it}. `goes_wrong`: {name of a request: an error, or the
    seconds that it takes}. `english`, `answers` and `lines`: what is written, `lines` for the page of another: {what was said: what comes, or a list of
    what comes the first time, the second}; each may be (the seconds more that it takes, what comes)."""

    def __init__(self, of=None, english=None, answers=(), goes_wrong=None, lines=None, **scores):
        self.scores, self.of = WRONG | ASKED | scores, of or {}
        self.english, self.answers, self.lines = english or {}, list(answers), lines or {}
        self.goes_wrong = goes_wrong or {}
        self.asked_to_check, self.asked_to_write = [], []  # [(name of the request, the request)]
        self.under_way = self.most_at_once = self.too_many = 0
        self.decisions = SimpleNamespace(create=self._check)
        self.chat = SimpleNamespace(completions=self._write)

    def names(self):
        return [name for name, _ in self.asked_to_check + self.asked_to_write]

    def asked(self, name):
        return [request for one, request in self.asked_to_check + self.asked_to_write if one == name]

    @property
    def everything_asked(self):
        return repr(self.asked_to_check) + repr(self.asked_to_write)

    async def _check(self, **request):
        questions = request["questions"]
        name = _name_of(questions)
        _must_be_well_formed(questions)
        self.asked_to_check.append((name, request))
        await self._takes_its_time(name)
        scores = self.scores | next((more for piece, more in self.of.items() if piece in repr(questions)), {})
        answers = {asked: self._look(name, asked, question, scores) for asked, question in questions.items()}
        return SimpleNamespace(answers=answers, usage=SimpleNamespace(input_tokens=1000))

    async def _write(self, **request):
        text = request["messages"][0]["content"]
        name = "english" if text.startswith("A member") else "line" if text.startswith("Friends in a book club") else "answer"
        self.asked_to_write.append((name, request))
        await self._takes_its_time(name)
        if name == "english":
            heard = text.split("What was said: ")[1].strip()
            return written(self.english.get(heard, "He said so."))
        if name == "line":
            came = self.lines.get(request["messages"][-1]["content"], next(line for into, line in ACROSS.items() if f"You put it into {into}" in text))
            came = came.pop(0) if isinstance(came, list) else came
            seconds, came = came if isinstance(came, tuple) else (0.0, came)
            await asyncio.sleep(seconds)
            return written(came)
        answer = self.answers.pop(0) if self.answers else ANSWER
        if isinstance(answer, Exception):
            raise answer
        return written(answer)

    async def _takes_its_time(self, name):
        if self.under_way == AT_ONCE:
            self.too_many += 1
            raise refused(429)
        self.under_way += 1
        self.most_at_once = max(self.most_at_once, self.under_way)
        wrong = self.goes_wrong.get(name, 0.1)
        try:
            await asyncio.sleep(wrong if isinstance(wrong, float) else 0.1)
        finally:
            self.under_way -= 1
        if isinstance(wrong, Exception):
            raise wrong

    @staticmethod
    def _look(name, asked, question, scores):
        if asked.startswith("line"):
            numbers = [key for key in question["criteria"] if key != "none"]
            there = f"{scores['line']:03d}" in numbers
            likeliest = {f"{scores['line']:03d}": scores["sure"]} if there else {numbers[0]: 0.02}
            none = scores["none"] if there else 0.9
            return SimpleNamespace(probabilities={key: 0.001 for key in numbers} | likeliest | {"none": none})
        if asked in ("about", "kind"):
            likeliest, sure = scores[asked], scores[f"{asked}_sure"]
            others = [kind for kind in question["criteria"] if kind != likeliest]
            return SimpleNamespace(probabilities={kind: (1 - sure) / len(others) for kind in others} | {likeliest: sure})
        key = {"wrong": name, "right": "right_as_said" if name == "as_said" else "right"}.get(asked, asked.split("_")[0])
        return SimpleNamespace(noul=scores[key])


def _must_be_well_formed(questions):
    """What `sarvam-prism` answers with a 422: a criterion that is no text, and too many or too few to choose from."""
    for question in questions.values():
        criteria = question.get("criteria", {})
        assert all(isinstance(text, str) and text for text in criteria.values()), "a criterion is empty"
        assert question["type"] == "noul" or 2 <= len(criteria) <= 255, "a choice holds 2 to 255"


def _name_of(questions):
    if "claim" in questions or "kind" in questions:
        return "claim" if "claim" in questions else "kind"
    if "behind" in questions:
        return "behind"
    if "wrong" in questions:
        if "right" not in questions:
            return "read"
        return "whole" if any(asked.startswith("line") for asked in questions) else "as_said"
    if "later" in questions:
        return "question"
    return "proof"
