"""What asking may cost in a day. Before each request four sums are looked at: hers and her address's, or her club's; everybody's; and that
of the whole ledger. The last rupees of everybody's day are kept for typed questions, so that talking ends first. In an open evening the sum of the visit
and that of all visits of the day stand in the place of the club's. Letters that are put into another language have two sums of their own, beside everybody's, and so has asking the shelf: hers, her address's, and the shelf's.
"""

from dataclasses import dataclass

from book.day import day_of
from book.prices import conversations_cost, prism_cost
from worker.asking import COMMAND, OutOfMoney, size
from worker.writer import MOST_TOKENS_OUT

NEARLY_NOTHING = 1e-9  # so much a sum of many small ones may be off
BESIDE_THE_LINES = 8000  # bytes, of the instruction, the question, who is who, and the sheet with the names of the shelf's books in Kannada letters
VISITS = "evening"  # how the ledger calls what was spent in open evenings
THE_SHELF = "shelf"  # the same for what was asked of the shelf
A_VISIT_TAKES = 1.5  # rupees: what a whole visit is expected to cost. So much is set aside for each when it begins


@dataclass(frozen=True)
class Whose:
    """For whom a request to Sarvam is paid. Every row of the ledger that a question makes holds all of it."""

    room: str  # the name of their own room (`server.settings.own_room`): every store has a person 1
    mark: str | None  # of the address they came from, or None where it is not known
    club: str | None = None  # the name of the club's room, if it is asked or said in a club
    visits: str | None = None  # VISITS in an open evening
    own: bool = False  # over their own book at `/`, also of somebody who is in a club: then their own sum and their address's hold beside the club's


@dataclass(frozen=True)
class Payer:
    """Who pays for putting a letter into another language: whoever made the asking, and their club. Every row of the ledger that a letter makes holds both."""

    person: str  # the name of their own room (`server.settings.own_room`)
    club: str  # the name of the club's room (`server.settings.club_room`)


@dataclass(frozen=True)
class AtTheShelf:
    """Who asks the shelf. Whoever is nobody yet counts as one person with everybody else who is nobody and comes from her address. All whose address the server cannot tell have one mark
    together (`server/addresses.py`): what one address may use up holds for all of them, and what one person may, for all of them who are nobody. Where there is no mark at all, only
    the address's sum does not hold."""

    room: str | None  # the name of their own room, or None for who is nobody yet
    mark: str | None  # of the address

    @property
    def person(self):
        return self.room or f"nobody at {self.mark}"


def of_a_talk(room, evening=False):
    """For whom Svaram's requests in a club's talk are paid: the club, and no person. `room`: the name of the club's room."""
    return Whose(room, None, room, VISITS if evening else None)


def most_of_a_question(night):
    """The rupees that a question can need at one moment, with every line that is here of the longest of the books: its writing, and beside it the look for the line that tells it (`worker/rests.py`,
    `worker/ahead.py`), in which each line stands twice, so that it costs more than the check. `night`: the book, as everybody holds it, with the others beside it: whoever has come to the end of one is
    given all of it, and of no other."""

    def given(language, times=1):
        return BESIDE_THE_LINES + times * max(size(*book.up_to(book.nights[-1].last, language).values()) for book in night.books)

    writing = max((conversations_cost(given(language), MOST_TOKENS_OUT) for language in night.ready()), default=0.0)
    return writing + prism_cost(given("en", times=2))


class Spending:
    """`purse` holds the ledger, `limits` is a `server.limits.Limits`. `a_question`: the rupees that asking one question can need at a
    moment; when less is left, no question is asked any more."""

    def __init__(self, purse, limits, clock, a_question=0.0):
        self._purse, self._limits, self._clock, self._a_question = purse, limits, clock, a_question

    def purse(self, whose, *, typed, alone):
        """What the requests of one person's questions are paid from. `whose()` gives the Whose of this moment. `alone`: they have their own book
        open, so that they and their address have sums of their own; their club, if they are in one, has its own in any case."""
        return _TheirPurse(self, whose, typed, alone)

    def letters_purse(self, payer):
        """What the requests for one letter are paid from."""
        return _LettersPurse(self, payer)

    def shelf_purse(self, asker):
        """What the requests of one asking of the shelf are paid from."""
        return _ShelfPurse(self, asker)

    def shelf_is_over(self, asker, needs):
        """Whether less than one asking needs is left today for them. What is under way just now does not count."""
        return self._left_for_the_shelf(self._purse.sums().settled, asker) < needs

    def shelf_is_open(self, needs):
        """Whether the day has an asking left for anybody at all: the shelf's own top is not looked at, for whoever comes to that is told so."""
        spent, limits = self._purse.sums().settled, self._limits
        return min(self._purse.limit - spent(), limits.rupees_a_day - limits.rupees_for_typing - spent(self._today())) >= needs

    def over(self, whose):
        """What is used up today for somebody, alone or in a club: None, "talk" or "all". What is under way just now does not count."""
        sums, alone = self._purse.sums().settled, whose.club is None or whose.own
        if self._left(sums, whose, typed=True, alone=alone) < self._a_question:
            return "all"
        return "talk" if self._left(sums, whose, typed=False, alone=alone) < self._a_question else None

    def a_visit_is_left(self, open_ones):
        """Whether one more visit to the open evening can be paid today as it is expected to cost. `open_ones`: the names of the rooms of those that are
        not over: what each has not used yet is set aside for it."""
        limits, today, spent = self._limits, self._today(), self._purse.sums().of
        aside = sum(max(0.0, A_VISIT_TAKES - spent(today, club=room)) for room in open_ones)
        left = [
            limits.rupees_for_visits - spent(today, visits=VISITS),
            limits.rupees_a_day - limits.rupees_for_typing - spent(today),
            self._purse.limit - spent(),
        ]
        return min(left) - aside >= A_VISIT_TAKES - NEARLY_NOTHING

    def hold(self, product, most, whose, typed, alone):
        """Around one request, as in `book.ledger`. Raises OutOfMoney, and then nothing is sent."""

        def look(most):
            self.must_be_left(most, whose, typed, alone)

        about = {"day": self._today(), "whose": whose.room, "mark": whose.mark, "club": whose.club}
        if whose.visits:
            about["visits"] = whose.visits
        return self._purse.hold(COMMAND, product, most, about=about, also=look)

    def hold_for_a_letter(self, product, most, payer):
        """The same around a request for a letter."""

        def look(most):
            if most > self._left_for_letters(self._purse.sums().of, payer) + NEARLY_NOTHING:
                raise OutOfMoney("Stopped at what letters may cost in a day.")

        about = {"day": self._today(), "letters": payer.person, "letters_club": payer.club, "club": payer.club}
        return self._purse.hold(COMMAND, product, most, about=about, also=look)

    def hold_at_the_shelf(self, product, most, asker):
        """The same around a request of an asking of the shelf."""

        def look(most):
            if most > self._left_for_the_shelf(self._purse.sums().of, asker) + NEARLY_NOTHING:
                raise OutOfMoney("Stopped at what asking the shelf may cost in a day.")

        about = {"day": self._today(), "shelf": THE_SHELF, "shelf_person": asker.person, "shelf_address": asker.mark}
        return self._purse.hold(COMMAND, product, most, about=about, also=look)

    def must_be_left(self, cost, whose, typed, alone):
        """Raises OutOfMoney if so much is not left for them now. Nothing is held."""
        if cost > self._left(self._purse.sums().of, whose, typed, alone) + NEARLY_NOTHING:
            raise OutOfMoney("Stopped at what may be asked in a day.")

    def _left(self, spent, whose, typed, alone):
        """The rupees that may still be spent for them: the least that is left of any of the sums."""
        limits, today = self._limits, self._today()
        kept = 0.0 if typed else limits.rupees_for_typing
        left = [self._purse.limit - spent(), limits.rupees_a_day - kept - spent(today)]
        if alone:
            left.append(limits.rupees_a_person - spent(today, whose=whose.room))
        if alone and whose.mark is not None:
            left.append(limits.rupees_an_address - spent(today, mark=whose.mark))
        if whose.visits:
            left += [limits.rupees_a_visit - spent(today, club=whose.club), limits.rupees_for_visits - spent(today, visits=whose.visits)]
        elif whose.club is not None:
            left.append(limits.rupees_a_club - spent(today, club=whose.club))
        return min(left)

    def _left_for_letters(self, spent, payer):
        """The same for a letter. It leaves the last rupees of everybody's day to typed questions, as talking does."""
        limits, today = self._limits, self._today()
        return min(
            self._purse.limit - spent(),
            limits.rupees_a_day - limits.rupees_for_typing - spent(today),
            limits.rupees_for_letters_a_person - spent(today, letters=payer.person),
            limits.rupees_for_letters_a_club - spent(today, letters_club=payer.club),
        )

    def _left_for_the_shelf(self, spent, asker):
        """The same for the shelf. It too leaves the last rupees of everybody's day to typed questions."""
        limits, today = self._limits, self._today()
        left = [
            self._purse.limit - spent(),
            limits.rupees_a_day - limits.rupees_for_typing - spent(today),
            limits.rupees_for_shelf - spent(today, shelf=THE_SHELF),
            limits.rupees_for_shelf_a_person - spent(today, shelf_person=asker.person),
        ]
        if asker.mark is not None:
            left.append(limits.rupees_for_shelf_an_address - spent(today, shelf_address=asker.mark))
        return min(left)

    def _today(self):
        return day_of(self._clock())


class _TheirPurse:
    def __init__(self, spending, whose, typed, alone):
        self._spending, self._whose, self._typed, self._alone = spending, whose, typed, alone

    def take(self, product, most):
        return self._spending.hold(product, most, self._whose(), self._typed, self._alone)

    def check(self, cost):
        """Raises OutOfMoney if so much is not left."""
        self._spending.must_be_left(cost, self._whose(), self._typed, self._alone)


class _LettersPurse:
    def __init__(self, spending, payer):
        self._spending, self._payer = spending, payer

    def take(self, product, most):
        return self._spending.hold_for_a_letter(product, most, self._payer)


class _ShelfPurse:
    def __init__(self, spending, asker):
        self._spending, self._asker = spending, asker

    def take(self, product, most):
        return self._spending.hold_at_the_shelf(product, most, self._asker)
