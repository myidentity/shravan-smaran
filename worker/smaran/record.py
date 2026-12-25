"""What a making of cards has asked for, what came back, and what became of each card. It is kept in `data/`, outside git, for whoever reads the
cards; nobody's words are in it but the book's and the models'.
"""

from types import SimpleNamespace

from book.night import write_json


class Record:
    def __init__(self):
        self.asked = []  # every request, in the order they were sent
        self.cards = []  # every card that was written, in the model's order

    def client(self, client):
        """Sarvam's client, of which every text that is asked for, every answer and every score is kept."""

        async def completions(**request):
            kept = {"model": request["model"], "messages": request["messages"], "answer": None}
            self.asked.append(kept)
            answer = await client.chat.completions(**request)
            kept["answer"] = answer.choices[0].message.content if answer.choices else None
            return answer

        async def create(**request):
            kept = {"model": request["model"], "questions": {n: one["instructions"] for n, one in request["questions"].items()}, "scores": None}
            self.asked.append(kept)
            answer = await client.decisions.create(**request)
            kept["scores"] = {name: _score(one) for name, one in answer.answers.items()}
            return answer

        return SimpleNamespace(chat=SimpleNamespace(completions=completions), decisions=SimpleNamespace(create=create))

    def card(self, card):
        """What is kept of one card: its English as it was written; `notes`, what went of it, and why; its number, if it stood; and what came
        of it when it was read back."""
        kept = {
            "number": None,
            "line": card.line,
            "quote": card.words,
            "question": card.question["en"],
            "title": card.title["en"],
            "points": [point["en"] for point in card.points],
            "notes": [],
            "read_back": [],
        }
        self.cards.append(kept)
        return kept

    def write(self, folder, when):
        """Into a file of this day, beside the earlier ones; gives its path."""
        path, more = folder / f"cards-{when:%Y-%m-%d}.json", 2
        while path.exists():
            path, more = folder / f"cards-{when:%Y-%m-%d}-{more}.json", more + 1
        write_json(path, {"made": when.isoformat(timespec="seconds"), "cards": self.cards, "asked": self.asked})
        return path


def _score(answer):
    """The likelihood of a yes; of a choice the three likeliest."""
    likeliest = sorted((getattr(answer, "probabilities", None) or {}).items(), key=lambda one: -one[1])[:3]
    return {name: round(sure, 3) for name, sure in likeliest} or round(answer.noul, 3)
