"""The shelf of clubs in the stand-in server of `/club`, as "The shelf of clubs" in `server/MESSAGES.md` says it, steered by a test: which stand there, what an asking brings, and what becomes of
"Come along". The recordings and the numbers of the askings are those of the shelf of books (`page_shelf_server.py`)."""

from server.ours import OURS
from tests.page_evening_server import EveningServer
from tests.page_shelf_server import HasShelf

LINK = "Zk81mQ0sVw"  # of whichever club she comes along to
SLOW, KANNADA, MOTHERS, OWN = ("w-slow", "w-kannada", "w-mothers", "w-own")  # the words by which the server calls the app's own
SUNDAY, LONGEST = "w-sunday", "w-longest"
AT_ITS_LONGEST = {  # a name of 40 letters and a sentence of 80, or a letter or two fewer
    "en": ("Readers on the last bus home from Mysuru", "For who reads on the way home, tired, and wants to talk about it on the weekend."),
    "kn": ("ಕೊನೆಯ ಬಸ್ಸಿನಲ್ಲಿ ಮನೆಗೆ ಹೋಗುತ್ತಾ ಓದುವವರು", "ಮನೆಗೆ ಹೋಗುವ ದಾರಿಯಲ್ಲಿ ಓದುವವರಿಗೆ, ಆಮೇಲೆ ವಾರದ ಕೊನೆಗೆ ಅದರ ಬಗ್ಗೆ ಮಾತಾಡಲು ಬನ್ನಿ."),
}  # fmt: skip


def row(word, name, kind="letters", languages=("en",), night=1, about=None, ours=None, empty=False):
    return {"id": word, "name": name, "kind": kind, "languages": list(languages), "night": night, "about": about, "ours": ours, "empty": empty}


# In the last of them somebody is by now, in the other three nobody
THE_APPS = [row(word, own.name, "letters", own.languages, 1, own.about, own.word, empty=word != OWN) for word, own in zip((SLOW, KANNADA, MOTHERS, OWN), OURS)]
A_SUNDAY = row(SUNDAY, "Sunday readers", "together")


def longest(code):
    name, about = AT_ITS_LONGEST[code]
    return row(LONGEST, name, "apart", ("en", "kn") if code == "en" else ("kn",), 2, about)


class ClubsServer(HasShelf, EveningServer):
    def __init__(self, folder, night=None):
        self._begin_shelf()
        self.brings = {"how": "found", "clubs": [{"id": SLOW, "why": "Here you write when you have read, and nobody hurries."}]}
        super().__init__(folder, night)
        self.stands([longest("en"), A_SUNDAY, *THE_APPS])

    # Steering

    def stands(self, clubs, asks=True, tell=False):
        """These clubs stand there now. `tell`: her page is told so."""
        names = {club["name"] for club in clubs if club["ours"]}
        examples = {code: [own.asked[code] for own in OURS if own.asked and own.name in names] for code in ("en", "kn", "hi")}
        self.visit = {**self.visit, "shelf": {"clubs": clubs, "examples": examples, "asks": asks and bool(clubs)}}
        if tell:
            self.say({"t": "clubs", **self.visit["shelf"]})
        return self

    # Serving

    def _more_addresses(self, app):
        super()._more_addresses(app)
        self._shelf_addresses(app)

    # Talking

    async def _take(self, message):
        t = message["t"]
        if self.deaf or t not in ("ask_clubs", "hear_shelf", "come_along"):
            return await super()._take(message)
        if (why := self.whys.get(t)) is not None:
            self.heard.append(message)
            return await self._send({"t": "sorry", "n": message["n"], **({"why": why} if why else {})})
        if t != "come_along":
            return await self._take_of_the_shelf(message)
        self.heard.append(message)
        if t in self.silent:
            return
        if message.get("club") not in {club["id"] for club in self.visit["shelf"]["clubs"]}:
            await self._send({"t": "clubs", **self.visit["shelf"]})
            return await self._send({"t": "sorry", "n": message["n"], "why": "gone"})
        await self._send({"t": "ok", "n": message["n"], "link": LINK})

    async def _bring(self, q):
        if self.asked_now == q:
            self.asked_now = None
            await self._send(found(q, **self.brings))


def found(q, how="found", clubs=()):
    return {"t": "clubs_found", "q": q, "how": how, "clubs": list(clubs)}
