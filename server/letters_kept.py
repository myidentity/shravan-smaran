"""Letters in the store: `MESSAGES.md`, "Letters: a club that reads apart and writes". This is the ONLY file that reads or writes `letters`, `letter_words` and `letters_seen`.
No web here, as in `moves.py`: each change is made whole or not at all, and all that decides it is looked at inside of it.

Who may be told letters is said by one function, `may_read`, and it is asked anew at every telling; that there are any after a night, by another, `heard_of`. The words stand in no
log and in no error.
"""

import re
import unicodedata

from book.day import day_of
from book.languages import ASSAMESE, DANDAS, LANGUAGES
from book.names import JOINERS
from server.alone import NotNow
from server.db import new_number
from server.messages import is_count
from server.moves import Refused
from server.names import UNSEEN
from server.nights import FINISHED, may_open, stage
from server.ways import LETTERS, way_of

LONGEST = 500  # code points, after the cleaning
MOST_TOLD = 60  # letters of a night that a page is told, the newest
TRIES = 3  # a day for a letter and a language
NOT_BEFORE = 600.0  # seconds from one asking to the next
A_DAY = 24 * 60 * 60.0

HEART_MARK = "\ufe0f"  # it makes an emoji of the sign before it
NEW_LINES = re.compile("\r\n|[\r\v\f\x1c-\x1e\x85\u2028\u2029]")
FLAGS = re.compile("(\U0001f3f4[\U000e0030-\U000e007a]{2,6}\U000e007f)")  # a black flag, and in marks that nobody sees whose it is
HINDI, MARATHI = "hi", "mr"
ONLY_MARATHI = frozenset("आहे आहेत आहेस आणि मला तुला माझा माझी माझे माझ्या तुझा तुझी तुझे आम्ही आम्हाला तुम्ही तुम्हाला झाला झाली झाले झालं नाहीत नव्हता नव्हती होतं म्हणाली म्हणाला म्हणजे".split())
ONLY_HINDI = frozenset("है हैं हूँ हूं नहीं मैं मैंने मुझे हमें और था थी थीं थे में".split())
ENDS_OF_A_WORD = ".,;:!?।॥\"'“”‘’()…-"
PICTURES = range(0x1F000, 0x1FB00)  # an emoji that is newer than this Python has no kind here yet


def cleaned(typed):
    """The letter to keep: line breaks, emoji, the flags' marks and the joiners stay; what is unseen, or turns the text round, goes. Empty if there is nothing in it to see."""
    parts = FLAGS.split(NEW_LINES.sub("\n", typed))
    kept = "".join(part if FLAGS.fullmatch(part) else "".join(map(_kept, part)) for part in parts).strip()
    return kept if any(_is_seen(character) for character in kept) else ""


def _kept(character):
    if character in ("\n", HEART_MARK) or JOINERS.match(character) or ord(character) in PICTURES:
        return character
    if character.isspace():
        return " "
    return "" if character in UNSEEN or unicodedata.category(character)[0] == "C" else character


def _is_seen(character):
    return character not in UNSEEN and (unicodedata.category(character)[0] in "LNMPS" or ord(character) in PICTURES)


def language_of(words, hers, ready):
    """Which language a letter is in: that of her page, unless it has letters of another Indian script that can be chosen and none of her own. Latin letters decide nothing,
    for people type Kannada in them. Of two such scripts it is the one with more letters. Marathi has Hindi's letters: it is known by its words, also on a page in Hindi."""
    found = {code: _letters_of(words, code) for code in dict.fromkeys((hers, *ready))}
    language = hers if found[hers] or not any(found.values()) else max(found, key=found.get)
    return MARATHI if language == HINDI and found[HINDI] and _is_marathi(words) else language


def _is_marathi(words):
    """It has a word that only Marathi has, and none that only Hindi has: somebody who writes Hindi may tell what was said in the other."""
    found = {word.strip(ENDS_OF_A_WORD) for word in words.split()}
    return bool(found & ONLY_MARATHI) and not found & ONLY_HINDI


def _letters_of(words, code):
    """How many letters of the Indian script of this language stand there."""
    script = LANGUAGES[code].script
    return sum(ord(one) in script and one not in DANDAS and one not in ASSAMESE and unicodedata.category(one)[0] in "LM" for one in words)


def _that_is_a_letter(typed, words):
    """Its words, cleaned."""
    if not isinstance(words, str) or not is_count(typed):
        raise Refused("no letter")
    return cleaned(words)


def _marks_for(nights):
    """A question mark for each of them."""
    return ", ".join("?" * len(nights))


class LettersKept:
    """`book`: the nights that are here. `most_a_day`: letters that one person may send in a day, after whichever night, those taken back counted (`limits.letters_a_person`).
    `ready`: the languages in which somebody may be in a club that writes; left out, all that can be chosen."""

    def __init__(self, store, book, clock, most_a_day, ready=None):
        self._store, self._book, self._clock, self._most_a_day = store, book, clock, most_a_day
        self.ready = book.ready() if ready is None else ready

    # The wall

    def may_read(self, person, club, night):
        """Whether they may be told the letters of this club after this night NOW: they are in that very club, it writes, and they have finished the night."""
        her, one = self._in_the_club(person, club), self._book.numbered(night)
        return her is not None and one is not None and stage(one, her.furthest) == FINISHED

    def heard_of(self, person, club):
        """The numbers of the nights after which they may know that somebody has written: those that they may open. Whoever has not finished a night hears nothing of the one after it."""
        her = self._in_the_club(person, club)
        return [] if her is None else [night.number for night in may_open(self._book, her.furthest)]

    def _in_the_club(self, person, club):
        """Their row if they are in this club now and it writes, else None."""
        her = self._store.person(person) if person is not None else None
        return her if her is not None and her.club == club and way_of(self._store.club(club)) == LETTERS else None

    def must_read(self, person, club, night):
        if type(night) is not int or night not in self.heard_of(person, club):  # of a night that she may not open she is told no more than of one that does not exist
            raise Refused("no night of a club that writes that she has heard of, or somebody who is not in it")
        if not self.may_read(person, club, night):
            raise NotNow("not_finished")

    # Sending, and taking back

    def to_be_looked_at(self, person, club, night, typed, words):
        """What would be kept of these words now, for whoever looks at them before they are; None if this very letter stands here already. Raises as `send` does."""
        words = _that_is_a_letter(typed, words)
        return None if self._that_stands(person, club, night, typed, words) else words

    def send(self, person, club, night, typed, words):
        """Gives (the letter, whether it is new). The same `typed` from the same person is the press before, whose answer was lost: it is the letter that stands here."""
        words = _that_is_a_letter(typed, words)
        with self._store.change():
            if known := self._that_stands(person, club, night, typed, words):
                return known, False
            her = self._store.person(person)
            letter = self._store.write(
                "INSERT INTO letters (number, club, night, person, name, figure, language, words, typed, sent_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                new_number(), club, night, person, her.name, her.colour, language_of(words, her.language, self.ready), words, typed, self._clock(),
            ).lastrowid  # fmt: skip
            return self._letter(letter), True

    def _that_stands(self, person, club, night, typed, words):
        """The letter of this press, or None for one that can be sent now; else why it cannot."""
        self.must_read(person, club, night)
        if known := self._store.one("SELECT * FROM letters WHERE person = ? AND typed = ?", person, typed):
            return known
        if not words:
            raise NotNow("nothing")
        if len(words) > LONGEST:
            raise NotNow("long")
        if self.left_today(person) == 0:
            raise NotNow("day")
        return None

    def _letter(self, letter):
        return self._store.one("SELECT * FROM letters WHERE id = ?", letter)

    def left_today(self, person):
        now = self._clock()
        sent = self._store.all("SELECT sent_at FROM letters WHERE person = ? AND sent_at > ?", person, now - A_DAY)
        return max(0, self._most_a_day - sum(day_of(letter.sent_at) == day_of(now) for letter in sent))

    def take_back(self, person, club, number):
        """In every language at once. Taken back a second time it is what it was."""
        if not is_count(number):
            raise Refused("no letter")
        with self._store.change():
            letter = self._store.one("SELECT * FROM letters WHERE number = ? AND person = ? AND club = ?", number, person, club)
            if letter is None or self._in_the_club(person, club) is None:
                raise Refused("not hers")
            self._store.write("UPDATE letters SET words = '', back_at = coalesce(back_at, ?) WHERE id = ?", self._clock(), letter.id)
            self._store.write("DELETE FROM letter_words WHERE letter = ?", letter.id)

    def nobodys(self, person):
        """What they wrote stays the club's, under the name and the figure it was sent with, and is nobody's from now on. For whoever
        leaves, and for a name that is freed: inside the change that somebody else has begun. Who takes the name has seen no letter yet."""
        self._store.write("UPDATE letters SET person = NULL WHERE person = ?", person)
        self._store.write("DELETE FROM letters_seen WHERE person = ?", person)

    # Who has written, and what is new

    def wrote(self, club, night, reader):
        """(who has written, each once, in the order of their first letter, without the reader; whether the reader has)."""
        rows = self._store.all("SELECT person, name, figure FROM letters WHERE club = ? AND night = ? AND back_at IS NULL ORDER BY id", club, night)
        others = dict.fromkeys((row.name, row.figure) for row in rows if row.person != reader)
        return [{"name": name, "colour": figure} for name, figure in others], any(row.person == reader for row in rows)

    def seen(self, person, club):
        """Up to which letter they have seen that something is there: the newest one that they were told of when they last had the club's page. It is one number for all nights."""
        row = self._store.one("SELECT letter FROM letters_seen WHERE person = ? AND club = ?", person, club)
        return row.letter if row else 0

    def newest(self, club, nights):
        return self._store.one(f"SELECT coalesce(max(id), 0) AS id FROM letters WHERE club = ? AND night IN ({_marks_for(nights)})", club, *nights).id

    def has_seen_all(self, person, club):
        """They have the club's page now, and on it every night that they have heard of. One that is still closed to them altogether is not passed over, unless a later letter after an
        earlier night has been seen: then its row stands there when they come to it, and no light has led there."""
        newest = self.newest(club, self.heard_of(person, club))
        if newest > self.seen(person, club):
            self._store.write(
                "INSERT INTO letters_seen (person, club, letter) VALUES (?, ?, ?) ON CONFLICT (person, club) DO UPDATE SET letter = excluded.letter",
                person, club, newest,
            )  # fmt: skip

    def is_new(self, person, club, nights, since):
        """Whether somebody else has written after one of these nights, later than the letter `since`, and it still stands."""
        sql = f"SELECT 1 FROM letters WHERE club = ? AND id > ? AND back_at IS NULL AND person IS NOT ? AND night IN ({_marks_for(nights)}) LIMIT 1"
        return self._store.one(sql, club, since, person, *nights) is not None

    def light(self, person):
        """Whether somebody else of their club has written since they last had its page, after a night that they have heard of."""
        club = self._store.person(person).club
        return self.is_new(person, club, self.heard_of(person, club), self.seen(person, club))

    # Reading them

    def newest_of(self, club, night, language):
        """The newest ones that stand, the oldest of them first. Each with `put`, its words in this language or None, and `may_come`: a try is left for that today."""
        rows = self._store.all(
            "SELECT letters.*, letter_words.words AS put, tries, tried_at FROM letters"
            " LEFT JOIN letter_words ON letter_words.letter = letters.id AND letter_words.language = ?"
            " WHERE club = ? AND night = ? AND back_at IS NULL ORDER BY letters.id DESC LIMIT ?",
            language, club, night, MOST_TOLD,
        )  # fmt: skip
        return [{**row, "may_come": self._tries_today(row) < TRIES} for row in reversed(rows)]

    def _tries_today(self, row):
        """They count anew each day."""
        return row["tries"] if row["tried_at"] is not None and day_of(row["tried_at"]) == day_of(self._clock()) else 0

    # Another language. What is asked for is written down before anybody is asked

    def begin_asking(self, letters, language):
        """Those of these that are to be asked for in this language now. Each is marked in the same change: so two who open them at once make one asking."""
        with self._store.change():
            return [letter for letter in letters if letter["language"] != language and self._marks(letter["id"], language)]

    def _marks(self, letter, language):
        now, row = self._clock(), self._store.one("SELECT * FROM letter_words WHERE letter = ? AND language = ?", letter, language)
        if row is None:
            self._store.write("INSERT INTO letter_words (letter, language, tried_at) VALUES (?, ?, ?)", letter, language, now)
            return True
        tries = self._tries_today(row)
        if row.words is not None or tries >= TRIES or now - row.tried_at < NOT_BEFORE:
            return False
        self._store.write("UPDATE letter_words SET tries = ?, tried_at = ? WHERE letter = ? AND language = ?", tries, now, letter, language)
        return True

    def came(self, letter, language, words):
        """It is there in this language. One that was taken back meanwhile has no row here any more, and gets none."""
        self._store.write(
            "UPDATE letter_words SET words = ?, tries = tries + 1, put_at = ? WHERE letter = ? AND language = ? AND words IS NULL", words, self._clock(), letter, language
        )

    def failed(self, letter, language):
        """A try has been used up."""
        self._store.write("UPDATE letter_words SET tries = tries + 1 WHERE letter = ? AND language = ?", letter, language)
