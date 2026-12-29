"""The open evening in the store: `MESSAGES.md`, "The open evening". Each visitor has one of their own. Here is when one can be begun, how it is made, how it is over, and
how those of an earlier day are deleted. No web here; what happens between beginning and end is `open_evening.py`.
"""

from book.day import day_of
from server.alone import NotNow
from server.settings import club_room
from worker.handover import forget_said

EVENINGS_A_PERSON = 2  # in a day
EVENINGS_AN_ADDRESS = 10
NONE_NOW = "evening"  # what the page is told, whichever of the reasons it is


class Evenings:
    """`cards`: a `server.smaran.cards.Cards`. `allowance`: a `server.allowance.Allowance`. `rupees_are_left(rooms)`: whether a whole visit can be paid beside these that
    are open (`WrittenAnswers.a_visit_is_left`). `ready`: the languages in which one can be begun; left out, all that can be chosen."""

    def __init__(self, store, night, clock, count_seconds, cards, allowance, rupees_are_left, ready=None):
        self.store, self.night, self.clock, self.count_seconds = store, night, clock, count_seconds
        self.cards, self.allowance, self.rupees_are_left = cards, allowance, rupees_are_left
        self.ready = night.ready() if ready is None else ready

    # Whose

    def today(self):
        """Every evening that was made since five in the morning in India."""
        day = self.allowance.day()
        return [club for club in self.store.evenings() if day_of(club.made_at) == day]

    def open_of(self, her):
        """Hers of today that is not over, or None. `her`: the number of her own row."""
        return next((club for club in self.today() if club.made_by == her and club.over_at is None), None)

    def visitor(self, club):
        """The row of the visit."""
        return next(person for person in self.store.people(club) if not person.played)

    def has_finished(self, her):
        """Whether she has come to the end of Night One herself, at her own book or in a club. `her`: the number of her own row, which no evening moves."""
        return self.store.person(her).furthest >= self.night.nights[0].last

    def can_begin(self, her, mark):
        """Whether an evening may be begun now. `her`: her own row, or None for nobody yet."""
        today = self.today()
        open_ones = [club for club in today if club.over_at is None]
        return (
            self.night.evening() is not None
            and sum(club.made_by == her for club in today if her is not None) < EVENINGS_A_PERSON
            and self.store.evenings_from(self.allowance.day(), mark) < EVENINGS_AN_ADDRESS
            and self.allowance.a_visit_is_left(open_ones)
            and self.rupees_are_left([club_room(club.link) for club in open_ones])
        )

    # The beginning

    def begin(self, her, code, page, mark):
        """A new evening, and the count for it. All that is looked at is looked at inside the change that writes it, so that of ten presses at once only
        those pass for which something is left. Gives (her own row, her browser's new secret or None, the evening, the visit's row)."""
        if code not in self.ready:
            raise NotNow(NONE_NOW)
        with self.store.change():
            if her is None:
                self.allowance.must_take_somebody_new(mark)
            if not self.can_begin(her, mark):
                raise NotNow(NONE_NOW)
            day, now, secret = self.allowance.day(), self.clock(), None
            if her is None:
                her = self.store.add_reader(code, "ear", "door", self.night.first, None, now)
                self.store.add_new_person(day, mark)
                secret = self.store.add_browser(her)
            self.store.set_seen(her, now)
            self.store.set_mark(her, mark)
            first = self.night.evening().first
            club, visitor = self.store.add_evening(her, code, first, self.night.last, page, now + self.count_seconds, now)
            self.store.set_seen(visitor, now)
            self.store.set_mark(visitor, mark)
            self.store.add_address_evening(day, mark)
        if secret:
            self.allowance.somebody_began(mark)
        return her, secret, club, visitor

    # The end

    def over(self, club):
        """Inside a change that somebody else has begun: what was set aside and not used is free again, and her own row gets the night's cards. Once."""
        evening = self.store.club(club)
        if self.store.end_evening(club, self.clock()):
            self.cards.evening_is_over(evening.made_by)

    def forget_earlier(self, in_use=()):
        """Deletes the evenings of earlier days, with their people and what was said; her own row and her cards stay. `in_use`: evenings in which somebody has a page open.
        One whose minutes count for today waits for tomorrow."""
        day = self.allowance.day()
        for club in self.store.evenings():
            if day_of(club.made_at) == day or club.id in in_use or self.store.minutes(day, club.id):
                continue
            with self.store.change():
                forget_said(self.store.db, club.id)
                self.store.forget_evening(club.id)
