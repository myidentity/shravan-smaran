"""What the two models give back to whoever asks the shelf of clubs, and six rows that stand on it. The way to numbers is that of `shelf_stand_ins.py`."""

import json

from book.vectors import A_BOOK, A_REQUEST
from tests.shelf_stand_ins import AtTheShelf, Wire, direction
from tests.stand_in import written

SLOW, KANNADA, OWN, SUNDAY, BUS, STREET = "Slow readers", "ಕನ್ನಡ ಓದುಗರು", "Each in their own language", "Sunday readers", "The last bus home", "Our street"
WHY = {
    SLOW: "No hurry here: a few lines when a milestone is reached.", KANNADA: "They read and write in Kannada.", OWN: "Write in yours, and all read it in theirs.",
    SUNDAY: "You hear the book together.", BUS: "For whoever reads on the way home.", STREET: "They read together, in English.",
}  # fmt: skip


def row(name, kind="letters", languages=("en",), night=1, about=None, ours=False):
    """As the server tells it; its `id` is a random word, which has nothing of its name."""
    return {"id": f"word-of-{len(name)}-{sum(map(ord, name))}", "name": name, "kind": kind, "languages": list(languages), "night": night, "about": about, "ours": ours, "empty": False}


ROWS = [
    row(SUNDAY, "together"),
    row(BUS, "apart", ("en", "kn"), 2, "For whoever reads on the way home, tired."),
    row(SLOW, about="No hurry. A few lines to each other when a milestone is reached.", ours=True),
    row(KANNADA, languages=("kn",), about="ಕನ್ನಡದಲ್ಲಿ ಓದುತ್ತೇವೆ, ಕನ್ನಡದಲ್ಲೇ ಬರೆಯುತ್ತೇವೆ.", ours=True),
    row(OWN, languages=("en", "kn"), about="Write in yours, all read it in theirs. ನಿಮ್ಮ ಭಾಷೆಯಲ್ಲೇ ಬರೆಯಿರಿ.", ours=True),
    row(STREET, "together"),
]
WORD = {one["name"]: one["id"] for one in ROWS}


def a_wire(rows=ROWS, **how):
    """Each club lies in a direction of its own, and every request nearest to the first ones."""
    says = {f"{A_BOOK}{one['name']}.": direction(k) for k, one in enumerate(rows)}
    near = [1.0 - k / 20 for k in range(len(rows))]
    length = sum(number**2 for number in near) ** 0.5
    return Wire({A_REQUEST: [number / length for number in near] + [0.0] * (768 - len(rows)), **says}, **how)


class AtTheClubs(AtTheShelf):
    """Sarvam's kit. The model that chooses gives those of `brings` that stand among the rows it was given, by the ids that these have there, each with its sentence of `whys`; what else is said
    beforehand goes first, as in the other stand-ins."""

    def __init__(self, *brings, whys=None, **more):
        super().__init__(**more)
        self.brings, self.whys = list(brings) or [SLOW], WHY | (whys or {})

    async def _write(self, **request):
        self.asked_to_write.append(request)
        if "response_format" not in request:
            return await self._next(self.writings, written("Somebody to write to"))
        ids = {one["name"]: one["id"] for one in json.loads(request["messages"][1]["content"])["clubs"]}
        came = [{"id": ids[name], "why": self.whys.get(name, "It suits.")} for name in self.brings if name in ids]
        return await self._next(self.writings, written(json.dumps({"clubs": came}, ensure_ascii=False)))

    @property
    def given(self):
        """What the model that chose last was given, as it reads it."""
        return json.loads(next(request for request in reversed(self.asked_to_write) if "response_format" in request)["messages"][1]["content"])
