"""The stand-in server's cards (`page_cards_server.py`) against the real ones, move by move: what the pages are tested with is no kinder than what they will meet. The same moves are
made on both, and after each both are asked what a page is told."""

import random

import pytest

from server.moves import Refused
from tests.made_night import LAST, TWO_FIRST, TWO_LAST
from tests.page_alone_server import AloneServer
from tests.page_cards_server import NIGHT as ONES
from tests.page_cards_server import NIGHT_TWO, own
from tests.page_server import FIRST, a_night, the_night_after
from tests.server_cards import NIGHT, OF_TWO, MadeCards

REMEMBERED, FORGOT = "remembered", "forgot"


class Both:
    """One person, once in the real store and once in the stand-in. A card is called by its number in the book's file, or "own" and a number, in both."""

    def __init__(self, folder, night):
        self.real, self.stand_in = MadeCards(folder, night), AloneServer(folder)
        one = a_night()
        self.stand_in.read(one, the_night_after(one))
        self.stand_in.gives, self.stand_in.gives_two = ONES, NIGHT_TWO
        self.first, self.last = FIRST, one["en"]["last"]
        self.stand_in.be("en", place="text", line=self.first, furthest=self.first)
        self.called = {card["number"]: name for card, name in zip([*ONES, *NIGHT_TWO], [*NIGHT, *OF_TWO], strict=True)}
        self.asked = {}  # the number of the question in the store: its name

    # The moves

    def ends(self, night):
        self.real.comes_to(LAST if night == 1 else TWO_LAST)
        self.stand_in._stand(*[self.last if night == 1 else self.stand_in.book.numbered(2).last] * 2)

    def begins_two(self):
        self.real.comes_to(TWO_FIRST)
        self.stand_in._stand(self.last + 1, self.last + 1)

    def asks(self):
        """In the stand-in what she asked is there from tomorrow on: a test lays it so."""
        k = len(self.asked) + 1
        self.asked[self.real.ask(f"Question {k}?")] = self.called[own(k)["number"]] = f"own {k}"
        self.real.cards.look(self.real.her)
        self.stand_in.hold(own(k), new=False, due=self.stand_in.day + 1)
        self.stand_in.held[-1]["new"] = True

    def turns(self, days):
        self.real.days_pass(days)
        self.real.cards.look(self.real.her)
        self.stand_in.turn(days)

    def presses(self, press, name):
        """Says whether each took it."""
        real = next((row.number for row in self.real.rows() if (row.card or self.asked.get(row.question)) == name), 7)
        theirs = next((number for number, called in self.called.items() if called == name), 7)
        try:
            getattr(self.real.cards, press)(self.real.her, real)
            took = True
        except Refused:
            took = False
        handler = {REMEMBERED: self.stand_in._on_remembered, FORGOT: self.stand_in._on_forgot}[press]
        return took, handler({"t": press, "card": theirs, "day": self.stand_in.date}) is not False

    def not_today(self):
        self.real.cards.not_today(self.real.her)
        self.stand_in._on_not_today({"t": "not_today", "day": self.stand_in.date})

    # What a page is told

    def _name(self, number):
        row = self.real.row(number)
        return self.called.get(number) if row is None else row.card or self.asked[row.question]

    def told(self):
        """What is said of all of it, and of each card what does not come from its words: (by the real one, by the stand-in)."""
        found = []
        for message in (self.real.shown(), self.stand_in.cards_message()):
            head = {name: message.get(name) for name in ("finished", "evening", "next", "aloud")}
            cards = [(self._name(card["number"]), {name: card.get(name) for name in ("from", "night", "given", "new", "back_in")}, set(card) - {"asked", "sounds"}) for card in message["cards"]]
            found.append((head, cards))
        return found

    def agree(self, why):
        """The new ones of a night stand first, in the book's order. The stand-in keeps those that come back in the order in which a test has laid them, and where more than five
        are due it is only the number that both must have the same."""
        (real, cards), (stand_in, theirs) = self.told()
        assert real == stand_in, why
        given = [[card for card in some if card[1]["given"]] for some in (cards, theirs)]
        back = [sorted((card for card in some if not card[1]["given"]), key=lambda card: str(card[0])) for some in (cards, theirs)]
        assert given[0] == given[1] == cards[: len(given[0])] == theirs[: len(given[1])], why
        assert len(back[0]) == len(back[1]) and (back[0] == back[1] or self.are_many()), why
        assert self.real.cards.summary(self.real.her) == self.stand_in.summary(), why
        return [name for name, *_ in cards if name in [one for one, *_ in theirs]]

    def are_many(self):
        return sum(one["due"] <= self.stand_in.day and not self.stand_in._is_given_today(one) for one in self.stand_in.held) + self.stand_in.pressed.get(self.stand_in.day, 0) > 5


@pytest.fixture
def both(tmp_path, made_night):
    both = Both(tmp_path, made_night)
    yield both
    both.stand_in.stop()


def test_both_nights_in_one_evening_and_the_days_after(both):
    assert both.agree("nothing yet") == []
    both.ends(1)
    assert both.agree("Night One's end") == [1, 3, 4]
    assert both.presses(REMEMBERED, 1) == (True, True) and both.presses(FORGOT, 3) == (True, True) and both.presses(FORGOT, 3) == (False, False)
    both.begins_two()
    assert both.agree("inside Night Two") == [4]
    both.asks()
    both.ends(2)
    assert both.agree("Night Two's end") == [4, 11, 12, 13] and len(both.told()[0][1]) == 4
    assert both.presses(REMEMBERED, 11) == (True, True) == both.presses(REMEMBERED, 12)
    both.agree("two pressed")
    both.turns(1)
    assert sorted(map(str, both.agree("the next day"))) == ["13", "3", "4", "own 1"]
    both.not_today()
    assert both.agree("not today") == []
    both.turns(1)
    both.agree("the day after")


def test_the_three_of_a_day_stand_outside_the_five_in_both(both):
    both.ends(1)
    both.not_today()
    for _ in range(4):
        both.asks()
    both.turns(1)
    both.begins_two()
    both.ends(2)
    for left, name in ((8, 11), (7, 12), (6, 13)):
        assert [len(cards) for _, cards in both.told()] == [left, left]
        both.agree(f"{left} are left")
        assert both.presses(FORGOT, name) == (True, True)
    assert [len(cards) for _, cards in both.told()] == [5, 5]
    assert both.presses(FORGOT, 1) == (True, True) and [len(cards) for _, cards in both.told()] == [4, 4]


@pytest.mark.parametrize("seed", range(6))
def test_whatever_somebody_does_both_tell_the_same(both, seed):
    chance, ended = random.Random(seed), 0
    for step in range(60):
        shown = both.agree(f"seed {seed}, step {step}")
        moves = ["turn", "turn", "press", "press", "press", "press", "other"] + ["ask"] * (ended > 0 and len(both.asked) < 4) + ["end"] * (ended < 2) + ["not today"] * (step % 7 == 0)
        move = chance.choice(moves)
        if move == "turn":
            both.turns(chance.choice([1, 1, 2, 3, 7]))
        elif move == "press" and shown:
            assert both.presses(chance.choice([REMEMBERED, FORGOT]), chance.choice(shown)) == (True, True)
        elif move == "other":  # one that does not come today, or that she has not got
            waits = [name for name in both.called.values() if name not in shown] if not both.are_many() else [99]
            assert both.presses(REMEMBERED, chance.choice(waits)) == (False, False)
        elif move == "ask":
            both.asks()
        elif move == "not today":
            both.not_today()
        elif move == "end":
            ended += 1
            both.ends(ended)
    assert ended == 2


def test_what_she_kept_of_night_two_is_told_by_both_alike_and_to_nobody_before_its_end(both):
    def kept(night):
        try:
            real = both.real.cards.kept(both.real.her, night)
        except Refused:
            real = None
        theirs = both.stand_in.night_cards({"n": 5, "night": night})
        return real, None if theirs["t"] == "sorry" else {name: value for name, value in theirs.items() if name not in ("t", "n")}

    both.ends(1)
    both.begins_two()
    for night in (2, 3, "2", True, None):
        assert kept(night) == (None, None), night
    real, theirs = kept(1)
    assert set(real) == set(theirs) and real["called"] is None is theirs["called"] and [set(card) for card in real["cards"]] == [set(card) for card in theirs["cards"]]
    both.ends(2)
    assert kept(1)[0] == real and kept(2)[0] == kept(2)[1] and kept(2)[0]["called"] == "The lamp on the hill"
