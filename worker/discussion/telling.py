"""What the pages of a talk are told by Svaram: its words to each in their own language, who asks, and that nothing came of a thought. A part of `Lead`
(`lead.py`), which inherits it and holds all that is named here by `self`.
"""


class Telling:
    def _tell_words(self, words, number, whose, people):
        """To each in their own language, and the book's line in it as the book has it, with whose words that puts right."""
        of_language = {}
        for person in people:
            friend = self._record.friend(person)
            if friend and friend.language in words.said:
                of_language.setdefault(friend.language, []).append(person)
        for language, readers in of_language.items():
            fact = {"line": words.line, "quote": words.quotes[language], "person": whose} if words.line is not None else {}
            self._tell("says", readers, q=number, kind=words.kind, text=words.texts[language], sentences=list(words.said[language]), **fact)

    def _thinks_no_more(self):
        """Nothing came of it: the pages must not go on showing that Svaram thinks."""
        self._tell("spoken", q=None)

    def _asked_no_more(self, person):
        if person in self._asking:
            self._asking.remove(person)
            self._tell_asked()

    def _tell_asked(self):
        self._tell_a_change("asked", person=self._asking[-1] if self._asking else None)

    def _tell_a_change(self, t, **what):
        if what != self._told[t]:
            self._told[t] = what
            self._tell(t, **what)

    def _tell(self, t, to=None, **what):
        """With the number of this talk: a page may still get a word of the talk before."""
        self._tell_pages({"t": t, "discussion": self._record.number, **what}, to)
