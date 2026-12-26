"""What the stand-in server knows of cards, as "The cards" in `server/MESSAGES.md` says: which come today, five at most, what a press does to them, and
their sound. Whoever has not finished the night is told no word of one. Steered by a test."""

import asyncio

from aiohttp import web

PLACES = ("door", "ended", "text")
LADDER = (3, 7, 16, 35)
A_DAY = 5

NIGHT = [
    {
        "number": 5510238847, "from": "night", "drawing": "lamp",
        "question": {"en": "What did Shyam’s mother say one should be ashamed of?", "kn": "ಯಾವುದಕ್ಕೆ ನಾಚಿಕೆಪಡಬೇಕು ಎಂದು ಶ್ಯಾಮನ ತಾಯಿ ಹೇಳಿದಳು?"},
        "title": {"en": "Shame is for doing wrong", "kn": "ನಾಚಿಕೆ ತಪ್ಪಿಗೆ ಮಾತ್ರ"},
        "points": [
            {"en": "Shyam was too shy to walk round the banyan tree.", "kn": "ಆಲದ ಮರ ಸುತ್ತಲು ಶ್ಯಾಮನಿಗೆ ನಾಚಿಕೆಯಾಯಿತು."},
            {"en": "Shyam’s mother said God’s work brings no shame.", "kn": "ದೇವರ ಕೆಲಸಕ್ಕೆ ನಾಚಿಕೆ ಬೇಡ ಎಂದಳು ಶ್ಯಾಮನ ತಾಯಿ."},
            {"en": "She told him to be ashamed of doing wrong.", "kn": "ತಪ್ಪು ಮಾಡಲು ನಾಚಿಕೆಪಡು ಎಂದು ಅವಳು ಹೇಳಿದಳು."},
        ],
        "quote": {"en": "Feel shame when you do sin, but never feel ashamed when you do good!",
                  "kn": "ಪಾಪ ಮಾಡುವಾಗ ನಾಚಿಕೆ ಪಡಬೇಕು, ಆದರೆ ಒಳ್ಳೆಯದನ್ನು ಮಾಡುವಾಗ ಎಂದಿಗೂ ನಾಚಿಕೆ ಪಡಬಾರದು!"},
    },
    {
        "number": 5510238848, "from": "night", "drawing": "rain",
        "question": {"en": "Why could Shyam’s mother not walk round the tree herself?", "kn": "ಶ್ಯಾಮನ ತಾಯಿ ತಾನೇ ಮರ ಸುತ್ತಲು ಏಕೆ ಆಗಲಿಲ್ಲ?"},
        "title": {"en": "Too weak to walk", "kn": "ನಡೆಯಲು ಆಗದಷ್ಟು ದಣಿವು"},
        "points": [{"en": "She was ill with malaria.", "kn": "ಅವಳಿಗೆ ಮಲೇರಿಯಾ ಇತ್ತು."}],
        "quote": {"en": "If my mother walked even a little, she would get dizzy.", "kn": "ತಾಯಿ ಸ್ವಲ್ಪ ನಡೆದರೂ ತಲೆತಿರುಗಿ ಬೀಳುತ್ತಿದ್ದಳು."},
    },
    {
        "number": 5510238849, "from": "night", "drawing": "path",
        "question": {"en": "What made Shyam say, “I will go”?", "kn": "‘ನಾನು ಹೋಗುತ್ತೇನೆ’ ಎಂದು ಶ್ಯಾಮ ಹೇಳಿದ್ದು ಏಕೆ?"},
        "title": {"en": "Shyam goes after all", "kn": "ಕೊನೆಗೂ ಶ್ಯಾಮ ಹೊರಟ"},
        "points": [{"en": "He saw that his mother was sad.", "kn": "ತಾಯಿಗೆ ಬೇಸರವಾದದ್ದನ್ನು ಅವನು ನೋಡಿದ."},
                   {"en": "He did not want her to walk.", "kn": "ಅವಳು ನಡೆಯುವುದು ಅವನಿಗೆ ಬೇಡವಾಗಿತ್ತು."}],
        "quote": {"en": "I cannot be angry with you, dear Shyam!", "kn": "ನಿನ್ನ ಮೇಲೆ ನನಗೆ ಕೋಪ ಬರುವುದಿಲ್ಲ, ಶ್ಯಾಮ!"},
    },
]  # fmt: skip

OWN = {
    "number": 7120045518, "from": "own", "drawing": "bird", "asked": {"days": 1, "weekday": 4},
    "question": {"en": "What does Bayo mean?", "kn": "ಬಯೋ ಅಂದರೆ ಏನು?"},
    "answer": {"en": "Bayo is a fond name. At her parents’ home people called Shyam’s mother that, because everybody loved her.",
               "kn": "ಬಯೋ ಎಂದರೆ ಪ್ರೀತಿಯ ಹೆಸರು. ತವರುಮನೆಯಲ್ಲಿ ಎಲ್ಲರೂ ಶ್ಯಾಮನ ತಾಯಿಯನ್ನು ಪ್ರೀತಿಯಿಂದ ಹಾಗೆ ಕರೆಯುತ್ತಿದ್ದರು."},
    "quote": {"en": "At her parents’ home, some called my mother Avdi, and some called her Bayo.",
              "kn": "ತವರುಮನೆಯಲ್ಲಿ ಕೆಲವರು ನನ್ನ ತಾಯಿಯನ್ನು ಆವಡಿ ಎಂದೂ, ಕೆಲವರು ಬಯೋ ಎಂದೂ ಕರೆಯುತ್ತಿದ್ದರು."},
}  # fmt: skip
WORDS = ("question", "title", "answer", "quote")  # what stands on a card in one language


def own(k=0, **more):
    """Another question of hers."""
    return {**OWN, "number": OWN["number"] + k, **more}


class HasCards:
    """For a stand-in server: `gives` are the cards for whoever finishes, `hold(...)` what somebody has already."""

    def _begin_cards(self):
        self.gives = []
        self.kept, self.own_name = list(NIGHT), None  # what `night_cards` tells
        self.has_finished = False
        self.from_evening = False  # the night's cards came from an open evening, and her own book has not come to its end
        self.held = []  # {card, due, rung, new}: hers, in the order in which they come
        self.day = 0
        self.pressed = {}  # day: how many presses it has had
        self.aloud = True
        self.counted = []  # (what, number) of every press that counted
        self.tells = False  # this page has asked for its cards
        self.card_sounds, self.card_sound_fails, self.card_sound_late = [], False, 0

    # Steering

    def hold(self, *cards, new=False, due=0, rung=0):
        self.has_finished = True
        self.held += [{"card": card, "due": due, "rung": rung, "new": new} for card in cards]
        return self

    def turn(self, days=1):
        """So many midnights go by, and whoever has the cards open is told."""
        self.day += days
        self._do(self._push_all())

    # Serving

    def _card_addresses(self, app):
        app.router.add_get("/card-sound/{language}/{number}/{side}.m4a", self._card_sound)
        app.router.add_get("/said/{word}/{side}", self._card_sound)

    async def _card_sound(self, request):
        """Whole and in one piece, or not at all."""
        self.card_sounds.append(request.path)
        await asyncio.sleep(self.card_sound_late)
        if self.card_sound_fails:
            return web.Response(status=503)
        return web.Response(body=self.card_sound_bytes, content_type="audio/wav")

    # What a page is told

    @property
    def date(self):
        return f"day {self.day}"

    def _finish(self):
        """She has come to the last line: the first time she is given the cards."""
        if not self.has_finished:
            self.hold(*self.gives, new=True, due=self.day)

    def _today(self):
        due = [one for one in self.held if one["due"] <= self.day]
        return due[: max(0, A_DAY - self.pressed.get(self.day, 0))]

    def summary(self):
        return {"has": self.has_finished and bool(self.held), "today": self.has_finished and bool(self._today())}

    def _as_told(self, one):
        card, code = one["card"], self.you["language"]
        told = {name: value[code] if name in WORDS and value else value for name, value in card.items()}
        if "points" in card:
            told["points"] = [point[code] for point in card["points"]]
        at = f"/said/w{card['number']}/{{}}" if card["from"] == "own" else f"/card-sound/{code}/{card['number'] % 10}/{{}}.m4a"
        told.setdefault("sounds", {side: at.format(side) for side in ("front", "back")})
        return {**told, "new": one["new"], "back_in": LADDER[one["rung"]]}

    def cards_message(self):
        if not self.has_finished:
            return {"t": "cards", "finished": False, "next": None, "aloud": True, "day": self.date, "cards": []}
        today = self._today()
        later = [max(1, one["due"] - self.day) for one in self.held]
        after = min(later) if later and not today else None
        told = {"t": "cards", "finished": True, "evening": self.from_evening, "next": after, "aloud": self.aloud, "day": self.date}
        return {**told, "cards": [self._as_told(one) for one in today]}

    async def _push_all(self):
        if self.tells:
            await self._send(self.cards_message())
        await self._push()

    # The presses

    def _on_cards(self, _):
        if not self.you or self.you["place"] not in PLACES:
            return False
        self.tells = True

    def night_cards(self, message):
        """`night_cards`, or `sorry`: only at "/", for who has come to the last line, and of the one night there is. `kept`: the cards of the book's file; `own_name`: of her row."""
        if not self.you or self.you["place"] not in PLACES or self.you["furthest"] < self.last or message.get("night") != 1 or isinstance(message["night"], bool):
            return {"t": "sorry", "n": message["n"]}
        code = self.you["language"]
        cards = [{"number": k, "title": card["title"][code], "quote": card["quote"][code], "drawing": card["drawing"]} for k, card in enumerate(self.kept, 1)]
        return {"t": "night_cards", "n": message["n"], "night": 1, "name": self.own_name, "cards": cards}

    def _pressed_card(self, message):
        """Hers, and of today, shown today; any other is as if it were not there."""
        if not self.you or self.you["place"] not in PLACES or message.get("day") != self.date:
            return None
        return next((one for one in self._today() if one["card"]["number"] == message["card"]), None)

    def _count(self, message, one, days, rung):
        self.counted.append((message["t"], message["card"]))
        self.pressed[self.day] = self.pressed.get(self.day, 0) + 1
        one.update(due=self.day + days, rung=rung, new=False)

    def _on_remembered(self, message):
        one = self._pressed_card(message)
        if not one:
            return False
        self._count(message, one, LADDER[one["rung"]], min(one["rung"] + 1, len(LADDER) - 1))

    def _on_forgot(self, message):
        one = self._pressed_card(message)
        if not one:
            return False
        self._count(message, one, 1, 0)

    def _on_not_today(self, message):
        if not self.you or self.you["place"] not in PLACES or message.get("day") != self.date:
            return False
        self.counted.append(("not_today", None))
        for one in self.held:
            if one["due"] <= self.day:
                one["due"] = self.day + 1
