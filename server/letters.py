"""Letters as they happen: what a page that has them open is told, and when; the light at Club; and asking for a letter in another language. `MESSAGES.md`,
"Letters: a club that reads apart and writes". What the store holds of them: `letters_kept.py`, whose `may_read` is asked before every telling. As in `live.py`
it is written first and told afterwards, and nobody waits for the road into another language.
"""

import logging
import sqlite3
from collections import defaultdict

from book.day import day_of
from server.alone import NotNow
from server.doors import may_be_found
from server.guarded import WHY, asker_of
from server.letters_kept import cleaned
from server.messages import WITHOUT_ANSWER
from server.moves import Refused
from worker.guard import PASSES
from worker.letter import is_put

log = logging.getLogger("server")  # numbers of clubs, people and letters, never a word of one

LATER = object()


def _letter_in(message):
    return (message.get(name) for name in ("night", "typed", "words"))


class Letters:
    """`live`: the `Live` that this belongs to. `kept`: a `LettersKept`. `road.put(words, source, target, friends, payer)` puts a letter into
    another language and never raises; it gives `words` (or None), `tried` (whether a try was used up) and `spent` (the money for letters has ended). None: there is no
    road, and every letter stands in its writer's words."""

    def __init__(self, live, kept, road):
        self._live, self._store, self.kept, self.road = live, live.store, kept, road
        self._spent = {}  # (letter, language): the day on which the money for it had ended

    # Messages

    def take(self, page, message):
        """One of the four. The answer comes first: nobody's "Send" waits for what the others are told, or for another language."""
        do = getattr(self, f"_{message['t']}")
        if message["t"] == "send_letter" and page.club is not None and may_be_found(self._store.club(page.club)):
            do = self._send_once_it_was_looked_at
        self._answer(page, message, do)

    def _answer(self, page, message, do):
        """`do(page, message)` gives (what is to be done after the answer, about what), None, or LATER where the answer is to come from somebody else."""
        t, n = message["t"], message.get("n")
        try:
            then = do(page, message)
        except NotNow as no:
            return page.tell("sorry", n=n, why=no.why)
        except Refused:
            then, answer = None, "sorry"
        except sqlite3.Error as problem:
            log.error("%s of person %s could not be written: %s", t, page.person, type(problem).__name__)
            then, answer = None, "sorry"
        else:
            answer = "ok"
        if then is LATER:
            return
        if t not in WITHOUT_ANSWER:
            page.tell(answer, n=n)
        if then is not None:
            self._live._now(*then)

    def _letters(self, page, message):
        self.kept.must_read(page.person, page.club, message.get("night"))
        page.letters = message["night"]
        return self._opened, page

    def _letters_shut(self, page, message):
        page.letters = page.letters_told = None

    def _send_letter(self, page, message):
        return self._send(page.person, page.club, message)

    def _send(self, person, club, message):
        letter, is_new = self.kept.send(person, club, *_letter_in(message))
        if is_new:
            log.info("club %s: person %s has written letter %s", club, person, letter.id)
        return (self._sent, letter) if is_new else None

    # In a club that anybody may find: strangers read there, so a letter is looked at before it is written into the store, from which alone anybody is told of it

    def _send_once_it_was_looked_at(self, page, message):
        person, club = page.person, page.club
        words = self.kept.to_be_looked_at(person, club, *_letter_in(message))
        if words is None:
            return None  # the press before, whose answer was lost
        if self._live.guard is None:
            raise NotNow("wait")
        asker = asker_of(self._store, person, self._live.alone.addresses.mark(page.address))
        self._live.runs(self._look_and_send(page, message, person, club, words, asker))
        return LATER

    async def _look_and_send(self, page, message, person, club, words, asker):
        """She may have finished with the page meanwhile, or have left the club: whether she may write there is asked anew, of her and not of her page."""
        looked = await self._live.guard.look((words,), asker)

        def send(page, message):
            if looked != PASSES:
                raise NotNow(WHY.get(looked, "wait"))
            return self._send(person, club, message)

        self._answer(page, message, send)

    def _take_back(self, page, message):
        self.kept.take_back(page.person, page.club, message.get("letter"))
        return self.changed, page.club

    # What comes after the answer

    def _opened(self, page):
        """She who opens them pays for what is not in her language yet."""
        if page.letters is None or not self.kept.may_read(page.person, page.club, page.letters):
            return
        language = self._store.person(page.person).language
        theirs = [letter for letter in self.kept.newest_of(page.club, page.letters, language) if letter["person"] != page.person]
        self._ask(theirs, language, page.person, page.club)
        page.letters_told = None  # she has pressed: she is told them in any case
        self._tell(page)
        self._live.tell_club(page.club)  # nothing is new to her any more

    def _sent(self, letter):
        """Asked for in each language in which somebody else of the club reads. The writer pays."""
        for language in dict.fromkeys(reader["language"] for reader in self._readers(letter.club, letter.person)):
            if language in self.kept.ready:
                self._ask([letter], language, letter.person, letter.club)
        self.changed(letter.club)

    def changed(self, club):
        """One was sent or taken back: every page that shows anything of it is told."""
        self.tell_open(club)
        self._live.tell_club(club)
        for person in self._store.people(club):
            self._live.alone.tell_light(person.id)

    # Telling

    def tell_open(self, club):
        """Every page that has them open, if something shows. Also when a name is freed or taken: who will read them is another thing then."""
        for page in [page for page in self._live.pages if page.club == club and page.letters is not None]:
            self._tell(page)

    def _tell(self, page):
        """All of them, if something is another thing than it was told last."""
        if not self.kept.may_read(page.person, page.club, page.letters):
            page.letters = page.letters_told = None
            return
        self._since(page)[page.letters] = self.kept.newest(page.club, [page.letters])
        shows = self._shown(self._store.person(page.person), page.letters)
        if shows != page.letters_told:
            page.letters_told = shows
            page.tell("letters", **shows)

    def _shown(self, her, night):
        return {
            "night": night,
            "today": {"left": self.kept.left_today(her.id)},
            "readers": [{**one, "language": self._reads_hers_in(one["language"], her.language)} for one in self._readers(her.club, her.id)],
            "letters": [self._letter(letter, her) for letter in self.kept.newest_of(her.club, night, her.language)],
        }

    @staticmethod
    def _reads_hers_in(theirs, hers):
        """In which language somebody will read what she writes: where no letter is made for the two of them, in hers, as she wrote it."""
        return theirs if is_put(hers, theirs) else hers

    def _letter(self, letter, her):
        """In her language if it is there, else as its writer wrote it. Her own stand as she wrote them, whatever she reads in now."""
        is_hers = letter["person"] == her.id
        waits = not is_hers and letter["language"] != her.language
        put = letter["put"] if waits else None
        return {
            "number": letter["number"],
            "name": letter["name"],
            "colour": letter["figure"],
            "you": is_hers,
            "words": put or letter["words"],
            "written": letter["language"],  # with it a page knows its writer's own words from a letter in the reader's language
            "own": {"language": letter["language"], "words": letter["words"]} if put else None,
            "comes": waits and not put and is_put(letter["language"], her.language) and letter["may_come"] and self._can_be_paid(letter["id"], her.language),
        }

    def _readers(self, club, but):
        """Everybody else of the club with a browser."""
        held = self._store.held(club)
        return [{"name": one.name, "colour": one.colour, "language": one.language} for one in self._store.people(club) if one.id in held and one.id != but]

    def nights(self, club, you):
        """`state.page.nights`, for somebody who has the club's page: after which night who has written, and that something is new; nothing else, whether she has finished it or not, and
        nothing at all of a night that she may not open. Being told it puts the light out. What was new when she came stays so on this page until she has that night's open."""
        since = self._since(self._live.page_of[you.id])
        try:
            self.kept.has_seen_all(you.id, club.id)
        except sqlite3.Error as problem:  # the light stays for once; she is told all the same
            log.error("what person %s has seen could not be written: %s", you.id, type(problem).__name__)
        return [row for night in self.kept.heard_of(you.id, club.id) if (row := self._after(night, club.id, you.id, since[night]))]

    def _after(self, night, club, you, since):
        """The row of one night; None where nobody has written after it."""
        wrote, has_she = self.kept.wrote(club, night, you)
        if not wrote and not has_she:
            return None
        return {"night": night, "open": self.kept.may_read(you, club, night), "new": self.kept.is_new(you, club, [night], since), "you": has_she, "wrote": wrote}

    def _since(self, page):
        """{night: up to which letter nothing is new on this page}: what she had seen when it came, and for a night that she has had open what stood there then."""
        if page.letters_since is None:
            seen = self.kept.seen(page.person, page.club)
            page.letters_since = defaultdict(lambda: seen)
        return page.letters_since

    # Another language

    def _ask(self, letters, language, payer, club):
        if self.road is None:
            return
        for letter in self.kept.begin_asking([letter for letter in letters if is_put(letter["language"], language)], language):
            self._spent.pop((letter["id"], language), None)
            self._live.runs(self._put(letter, language, (payer, club)))

    async def _put(self, letter, language, payer):
        friends = list(dict.fromkeys(one.name.split()[0] for one in self._store.people(letter["club"]) if one.name))
        try:
            put = await self.road.put(letter["words"], letter["language"], language, friends, payer)
            words, tried, spent = cleaned(put.words or ""), put.tried, put.spent
        except Exception as problem:  # its text may hold the letter, so only its kind is logged
            log.error("letter %s was not put into %s: %s", letter["id"], language, type(problem).__name__)
            words, tried, spent = "", True, False
        self._live._now(self._has_come, (letter, language, words, tried, spent))

    def _has_come(self, what):
        letter, language, words, tried, spent = what
        if words:
            self.kept.came(letter["id"], language, words)
        elif tried:
            self.kept.failed(letter["id"], language)
        if spent and not words:
            today = self._today()
            self._spent = {about: day for about, day in self._spent.items() if day == today} | {(letter["id"], language): today}
        self.tell_open(letter["club"])

    def _can_be_paid(self, letter, language):
        return self.road is not None and self._spent.get((letter, language)) != self._today()

    def _today(self):
        return day_of(self._live.clock())
