"""A question to Svaram that somebody types in a talk: their phone has no microphone, or they would rather not speak. A part of `Lead` (`lead.py`), which inherits it and holds all
that is named here by `self`. It needs no `Member`, for that one is there only once a microphone has come. What the page sends: `server/MESSAGES.md`, "Data messages in a discussion".
"""

from book.languages import LANGUAGES
from server.letters_kept import language_of
from worker.alarm import now

LONGEST = 300  # letters, as in private


class Typed:
    def _asks_in_writing(self, person, number, text):
        """Taken, or let go without a word: then the page keeps what she has typed."""
        text = text.strip() if isinstance(text, str) else ""
        if not text or len(text) > LONGEST or type(number) is not int or person in self._typed:
            return
        self._typed.add(person)
        if person in self._comes_soon:  # they had pressed "Ask Svaram", and no microphone will come
            self._comes_soon.pop(person).stop()
            self._asking.remove(person)
        self._stop_speaking()
        self._record.heard()
        self._tell("taken", [person], q=number)
        self._asking.append(person)
        self._tell_asked()
        hers = self._record.friend(person).language
        known = (*self._facts.night.ready(), *LANGUAGES)  # what somebody may read here first: Hindi and Marathi have the same letters
        self._takes(person, hers, text, True, now(), written_in=language_of(text, hers, known), typed=True)

    def _has_its_answer(self, heard):
        """Or none will come: from now on that person's next one is taken."""
        if heard.typed:
            self._typed.discard(heard.person)
