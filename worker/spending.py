"""What asking may cost in a day. Before each request four sums are looked at: hers and her address's, or her club's; everybody's; and that
of the whole ledger. The last rupees of everybody's day are kept for typed questions, so that talking ends first.
"""

from dataclasses import dataclass

from book.day import day_of
from book.prices import conversations_cost, prism_cost
from worker.asking import COMMAND, OutOfMoney, size
from worker.writer import MOST_TOKENS_OUT

NEARLY_NOTHING = 1e-9  # so much a sum of many small ones may be off
BESIDE_THE_LINES = 4000  # bytes, of the instruction, the question and who is who


@dataclass(frozen=True)
class Whose:
    """For whom a request to Sarvam is paid. Every row of the ledger that a question makes holds all of it."""

    room: str  # the name of their own room (`server.settings.own_room`): every store has a person 1
    mark: str | None  # of the address they came from, or None where it is not known
    club: str | None = None  # the name of the club's room, if it is asked or said in a club


def of_a_talk(room):
    """For whom Svaram's requests in a club's talk are paid: the club, and no person. `room`: the name of the club's room."""
    return Whose(room, None, room)


def most_of_a_question(night):
    """The rupees that a question can need at one moment: its writing and its check, both with every line of the night."""

    def given(language):
        return BESIDE_THE_LINES + size(*night.up_to(night.last, language).values())

    writing = max((conversations_cost(given(language), MOST_TOKENS_OUT) for language in night.ready()), default=0.0)
    return writing + prism_cost(given("en"))


class Spending:
    """`purse` holds the ledger, `limits` is a `server.limits.Limits`. `a_question`: the rupees that asking one question can need at a
    moment; when less is left, no question is asked any more."""

    def __init__(self, purse, limits, clock, a_question=0.0):
        self._purse, self._limits, self._clock, self._a_question = purse, limits, clock, a_question

    def purse(self, whose, *, typed, alone):
        """What the requests of one person's questions are paid from. `whose()` gives the Whose of this moment. `alone`: they read
        alone, so that they and their address have sums of their own; else their club has one."""
        return _TheirPurse(self, whose, typed, alone)

    def over(self, whose):
        """What is used up today for somebody, alone or in a club: None, "talk" or "all". What is under way just now does not count."""
        sums, alone = self._purse.sums().settled, whose.club is None
        if self._left(sums, whose, typed=True, alone=alone) < self._a_question:
            return "all"
        return "talk" if self._left(sums, whose, typed=False, alone=alone) < self._a_question else None

    def hold(self, product, most, whose, typed, alone):
        """Around one request, as in `book.ledger`. Raises OutOfMoney, and then nothing is sent."""

        def look(most):
            self.must_be_left(most, whose, typed, alone)

        about = {"day": self._today(), "whose": whose.room, "mark": whose.mark, "club": whose.club}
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
        if not alone and whose.club is not None:
            left.append(limits.rupees_a_club - spent(today, club=whose.club))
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
