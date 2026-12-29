"""The cards of one person: which come today, and what a press does to them. `MESSAGES.md`, "The cards".

Two kinds: those of a night, which everybody is given who has finished it, on that day and once for each night; and what they asked themselves. Of the second the
table `my_cards` holds only the number of the question: its words come from `worker/smaran/own.py`, for this one person, and go on to their page alone.
"""

from dataclasses import dataclass
from datetime import date

from book.books import number_at
from book.cards import SIDES, Card
from server.db import new_number
from server.messages import BIGGEST_NUMBER
from server.moves import Refused
from server.places import Places
from server.settings import club_room, own_room
from server.smaran.days import A_DAY, FORGOTTEN, back_in, climbed, in_days, today
from server.smaran.sound import sounds_of
from server.ways import EVENING, way_of
from worker.smaran.own import OwnCard
from worker.spending import Whose

PLACES = ("door", "ended", "text")  # where nobody is in a call and no book is being read aloud
NONE = {"has": False, "today": False}
AGAIN_A_DAY = 5  # so much of what one person was answered aloud is asked once more
FIRST_DAY = 1  # what they asked comes so many days after they asked it or finished the first night, whichever is later
OWN_DRAWING = "bird"


@dataclass(frozen=True)
class _Held:
    """A row of `my_cards`, and what stands on it."""

    row: dict
    on_it: Card | OwnCard


class Cards:
    """`night`: the books, as `book/reading.py` has them; what is asked of it without a number is Night One's of the first. `own`: a `worker.smaran.own.Own` on
    the same store. `written`: a `worker.written.WrittenAnswers`, or a stand-in."""

    def __init__(self, store, night, clock, own, written):
        self.store, self.night, self.clock, self.own, self.written, self.places = store, night, clock, own, written, Places(store, night)

    # Getting them

    def look(self, person):
        """Gives them what they have not got yet: the cards of each night that they have finished, in every book, and with a day to come what they asked, also inside a later night."""
        finished = self._finished(self.store.person(person))
        if not finished:
            return
        day = today(self.clock())
        with self.store.change():
            for night in finished:
                self._give_the_night(person, night, day)
            self.own.name(person)
            theirs = {row.question for row in self._rows(person)}
            for card in self.own.cards(person, day):
                if theirs.isdisjoint(card.numbers):
                    self._give(person, day, self._comes(person, card.first), question=card.numbers[-1])

    def evening_is_over(self, person):
        """The open evening has read them the end of Night One: they get its cards, though their own book has not come so far. Inside a change that
        somebody else has begun. No other way leads to a card before the last line."""
        self._give_the_night(person, self.night.nights[0], today(self.clock()))

    def _give_the_night(self, person, night, day):
        """Once, whatever other cards they have."""
        if not any(row.card and _is_the_same(self._night_of(row.card), night) for row in self._rows(person)):
            for card in night.cards():
                self._give(person, day, day, card=card.number)

    def reached(self, before, person):
        """After a move: they may have come to a night's last line for the first time. `before`: their row as it was, with their place in the book in
        which they read: at `/` the one they have open, in a club the first, whatever is open at home. Its line says which."""
        book, there = self.night.book_at(before.line), self.places.in_each(person)
        now = next((row.furthest for one, row in there if one.book.number == book.book.number), before.furthest)
        if any(before.furthest < night.last <= now for night in book.nights):
            self.look(person)

    def ask_again(self, person, told):
        """Has what they were answered aloud asked once more, so much a day. `told()` is called whenever one is done. A row in `my_cards` is
        written for each before: so the store knows how many it were today."""
        if not self._finished(self.store.person(person)):
            return
        day = today(self.clock())
        aloud, waiting = self.own.aloud(person)
        counted = {row.question for row in self._rows(person) if row.question in aloud and row.given == day}
        more = [number for number in waiting if number not in counted][: max(0, AGAIN_A_DAY - len(counted))]
        with self.store.change():
            for number in more:
                # one of an earlier day, on which it did not come to its turn
                self.store.write("DELETE FROM my_cards WHERE question = ? AND person = ?", number, person)
                self._give(person, day, self._comes(person, aloud[number]), question=number)
        if again := [number for number in waiting if number in counted or number in more]:
            self.written.ask_again(person, again, told)

    def _comes(self, person, asked):
        """The first day of what they asked on that day: the next one, once they have finished a night at all. What stands on it they have read, wherever they are in the next."""
        return in_days(max(asked, self._finished_on(person)), FIRST_DAY)

    def _give(self, person, day, due, card=None, question=None):
        sql = "INSERT INTO my_cards (number, person, card, question, given, due) VALUES (?, ?, ?, ?, ?, ?)"
        self.store.write(sql, new_number(), person, card, question, day, due)

    # Which there are

    def summary(self, person):
        """For `state` and `reader`: whether they have cards at all, and whether one of them comes today."""
        if self._finished_on(person) is None:
            return NONE
        return {"has": True, "today": bool(self._today(person))}

    def shown(self, person):
        """What their page is told: see `MESSAGES.md`."""
        if self._finished_on(person) is None:
            return {"finished": False, "next": None, "aloud": True, "day": today(self.clock()), "cards": []}
        aloud = self.written.over(self._whose(person)) is None
        cards = [self._told(held, person, aloud) for held in self._today(person)]
        told = {"finished": True, "evening": self._gave_an_evening(person), "next": None if cards else self._next(person), "aloud": aloud}
        return {**told, "day": today(self.clock()), "cards": cards}

    def _gave_an_evening(self, person):
        """An open evening gave them the cards of Night One, and they have not come to its last line themselves, whatever they have finished in another book."""
        first = self.night.nights[0]
        finished = any(_is_the_same(night, first) for night in self._finished(self.store.person(person)))
        return not finished and any(row.card and _is_the_same(self._night_of(row.card), first) for row in self._rows(person))

    def _next(self, person):
        day = today(self.clock())
        waits = [_days(day, held.row.due) for held in self._all(person)]
        return max(1, min(waits)) if waits else None  # one that is left over from today comes tomorrow

    def _today(self, person):
        """Those of today that have not been pressed yet: first those of a night that they were given today, all of them; behind them those that come back, so many a day with
        the pressed ones."""
        day = today(self.clock())
        pressed = sum(row.pressed == day and not _is_given(row, day) for row in self._rows(person))
        due = [held for held in self._all(person) if held.row.due <= day]
        given, back = [held for held in due if _is_given(held.row, day)], [held for held in due if not _is_given(held.row, day)]
        return given + back[: max(0, A_DAY - pressed)]

    def _all(self, person):
        """Every card they can be shown in the language in which they read now: the one that has waited longest first, on the same day the night's
        before their own."""
        rows, language = self._rows(person), self.store.person(person).language
        nights = [_Held(row, card) for row in rows if row.card and (card := self.night.card(row.card)) and card.stands_in(language)]
        own = [
            _Held(next(row for row in rows if row.question in card.numbers), card)  # the oldest row, which keeps its place on the ladder
            for card in self.own.cards(person, today(self.clock()))
            if card.language == language and any(row.question in card.numbers for row in rows)
        ]
        return sorted([*nights, *own], key=lambda held: (held.row.due, held.row.card is None, held.row.id))

    def _told(self, held, person, aloud):
        row, card, language = held.row, held.on_it, self.store.person(person).language
        about = {"number": row.number, "new": row.pressed is None, "back_in": back_in(row.rung)}
        if isinstance(card, OwnCard):
            return about | _own(card, today(self.clock()), aloud)
        return about | {
            "from": "night",
            "book": self._night_of(row.card).book.key,
            "night": self._night_of(row.card).number,
            "given": _is_given(row, today(self.clock())),
            "drawing": card.drawing,
            "question": card.question[language],
            "title": card.title[language],
            "points": [point[language] for point in card.points],
            "quote": self.night.line(language, card.line),
            "sounds": sounds_of(self.night, language, card.number),
        }

    def kept(self, person, night, book=None):
        """`book`: the first where none is named. Every card of this night as the book's file has it, for whoever has finished it, and the name of her own row: what a picture of "What I kept from it" is made of.
        No card of what she asked, and nobody else's name, can come into it: neither is read here."""
        her = self.store.person(person)
        there = next((one for one in self.places.books_of(her).books if one.book.key == (book or self.night.book.key)), None)
        asked = there and there.numbered(night)
        if asked is None or asked not in self._finished(her):
            raise Refused("no such night of hers")
        self._must_be_free(person)
        lines, language = there.lines(her.language), her.language
        cards = [
            {"number": card.number, "title": card.title[language], "quote": lines[card.line], "drawing": card.drawing}
            for card in asked.cards()
            if card.stands_in(language)
        ]
        if not cards:
            raise Refused("nothing of it in her language")
        return {"book": there.book.key, "night": night, "called": asked.called.get(language), "cards": cards, "name": her.name or None}

    # The presses. Each looks at the card as it stands now, so one that is sent twice counts once.

    def cards(self, person):
        """The wish to see them, which changes no day."""
        self._must_be_free(person)
        self.look(person)

    def remembered(self, person, number):
        with self.store.change():
            row = self._held_today(person, number)
            self._goes_away(row, back_in(row.rung), climbed(row.rung))

    def forgot(self, person, number):
        with self.store.change():
            self._goes_away(self._held_today(person, number), FORGOTTEN, 0)

    def not_today(self, person):
        with self.store.change():
            self._must_be_free(person)
            day = today(self.clock())
            self.store.write("UPDATE my_cards SET due = ? WHERE person = ? AND due <= ?", in_days(day, FORGOTTEN), person, day)

    def _goes_away(self, row, days, rung):
        day = today(self.clock())
        self.store.write("UPDATE my_cards SET due = ?, rung = ?, pressed = ? WHERE id = ?", in_days(day, days), rung, day, row.id)

    # What they need

    def _finished(self, her):
        """The nights that they have finished and that have cards, of every book. The row of a visit to the open evening stands at Night One's end from the beginning, and nobody has finished
        anything by that."""
        if way_of(self.store.club(her.club)) == EVENING:
            return []
        return [night for book, row in self.places.in_each(her.id) for night in book.nights if row.furthest >= night.last and night.cards()]

    def _night_of(self, number):
        """The night to which a card of a book belongs: their numbers go on from one night to the next, and one that is no longer given is still its night's.
        None for a card of a book that is not here now."""
        book = self.night.book_numbered(number_at(number))
        if book is None:
            return None
        nights = book.nights
        later = [night for night in nights[1:] if night.cards() and number >= min(card.number for card in night.cards())]
        return later[-1] if later else nights[0]

    def _finished_on(self, person):
        """The day on which they were given the first cards of a night, or None: they finished it then, or came from an open evening."""
        row = self.store.one("SELECT min(given) AS day FROM my_cards WHERE person = ? AND card IS NOT NULL", person)
        return row.day

    def _rows(self, person):
        return self.store.all("SELECT * FROM my_cards WHERE person = ? ORDER BY id", person)

    def _whose(self, person):
        """For whom the reading aloud of their own cards is paid."""
        her = self.store.person(person)
        club = self.store.club(her.club)
        own = bool(club.alone or her.own_road)
        link = self.store.home_of(person).link if own else club.link
        return Whose(own_room(link, person), self.store.mark_of(person), None if club.alone else club_room(club.link), own=own)

    def _must_be_free(self, person):
        if self.store.person(person).place not in PLACES:
            raise Refused("not from here")

    def _held(self, person, number):
        """Their own card of this number. The card of somebody else is as if it were not there."""
        if type(number) is not int or not 0 <= number < BIGGEST_NUMBER:
            raise Refused("no number of a card")
        self._must_be_free(person)
        held = self.store.one("SELECT * FROM my_cards WHERE number = ? AND person = ?", number, person)
        if held is None:
            raise Refused("no card of theirs")
        return held

    def _held_today(self, person, number):
        row = self._held(person, number)
        if row.id not in [held.row.id for held in self._today(person)]:
            raise Refused("it does not come today")
        return row


def _is_the_same(one, other):
    """Whether these are one night of one book. For whoever reads a language that is offered beside the others there is another object of it (`Night.for_reader`)."""
    return one is not None and (one.book.key, one.number) == (other.book.key, other.number)


def _is_given(row, day):
    """Whether it is a card of a night that they were given on this day. What they asked is never given on a day: it comes back from the first time on."""
    return row.card is not None and row.given == day


def _own(card, day, aloud):
    """What is told of a card of what they asked."""
    return {
        "from": "own",
        "book": card.book,
        "drawing": OWN_DRAWING,
        "asked": {"days": _days(card.asked, day), "weekday": date.fromisoformat(card.asked).weekday()},
        "question": card.question,
        "answer": card.answer,
        "quote": card.quote,
        "sounds": {side: f"/said/{card.word}/{side}" if aloud and card.word else None for side in SIDES},
    }


def _days(one, other):
    """How many days lie between two dates."""
    return (date.fromisoformat(other) - date.fromisoformat(one)).days
