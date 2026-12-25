"""The club's page, where somebody of a club stands before the book and after it, and the talk of those who read apart: `MESSAGES.md`, "Starting a club, and coming in"."""

import logging

from server.hour import hour_on
from server.messages import is_count
from server.moves import READING_PLACES, Refused
from server.ways import APART, LETTERS, way_of
from worker.notebook import forget_what_was_asked

log = logging.getLogger("server")

HERE = ("room", *READING_PLACES)
BESIDE = 1  # so many lines before or after are no distance
FINISHED, NOT_BEGUN = "finished", "not_begun"


class ClubPage:
    """`live`: the `Live` that this belongs to."""

    def __init__(self, live):
        self._live, self._store, self._moves = live, live.store, live.moves
        self._first, self._last = live.moves.night.first, live.moves.night.last
        self._have_talked = {}  # person: the word of their page on which they have been in a talk

    # What it says

    def shown(self, club, people, you, here):
        """`state.page`, for somebody of the club who stands at the door. `you`: their row; `here`: everybody who has a page of the club open. Whoever has only
        chosen a language at the door is nobody of the club yet."""
        held = self._store.held(club.id)
        others = [one for one in people if one.id != you.id and (one.named or one.been or one.inviter)]
        told = {"people": [self._other(one, you, one.id in held, one.id in here) for one in others], "mine": self._stage(you) or "begun"}
        if way_of(club) != LETTERS:
            return told
        languages = {one.id: one.language for one in others}
        return {
            "people": [{**one, "language": languages[one["id"]]} for one in told["people"]],
            "mine": told["mine"],
            "nights": self._live.letters.nights(club, you),
        }

    def _other(self, one, you, is_in, has_a_page):
        return {
            "id": one.id,
            "name": one.name,
            "colour": one.colour,
            "inviter": bool(one.inviter),
            "in": is_in,
            "here": has_a_page and not one.own_road and one.place in HERE,
            "far": self._stage(one) or self._from(you.furthest, one.furthest),
            "line": max(self._first, min(one.furthest, self._last)),  # for the dot on the bar
        }

    def _stage(self, one):
        """Whether they stand at one of the two ends of the night, else None."""
        return FINISHED if one.furthest >= self._last else NOT_BEGUN if one.furthest < self._first else None

    def _from(self, mine, theirs):
        """Both by the furthest lines: these never go back, and hold on whichever road somebody reads."""
        if mine >= self._first and abs(theirs - mine) <= BESIDE:
            return "beside"
        return "ahead" if theirs > mine else "behind"

    # What only she who started the club can change

    def set_hour(self, page, days, half_hour):
        club = self._must_have_started_it(page)
        if way_of(self._store.club(club)) == LETTERS:
            raise Refused("who write to each other never meet")
        no_day = days is None and half_hour is None
        self._store.set_hour(club, None if no_day else hour_on(days, half_hour, self._live.clock()))

    def let_in_again(self, page, person):
        """Frees a name: the browser that has it has it no more, and what was asked under it is deleted, all in one change. Only then her pages are let go."""
        club = self._must_have_started_it(page)
        her = self._store.person(person) if is_count(person) else None
        if her is None or her.club != club or her.inviter or not her.name or her.id not in self._store.held(club):
            raise Refused("nobody of this club who has a name that a browser holds")
        with self._store.change():
            self._store.forget_cards_of_what_they_asked(her.id)
            forget_what_was_asked(self._store.db, her.id)
            self._store.free_name(her.id)
            self._live.letters.kept.nobodys(her.id)
        self._have_talked.pop(her.id, None)
        self._live.is_nobodys(her)
        self._live.letters.tell_open(club)

    def _must_have_started_it(self, page):
        """Gives the number of the club."""
        her = self._store.person(page.person)
        if not her.inviter or her.place != "door":
            raise Refused("only who started the club, and at its door")
        return her.club

    # The talk of those who read apart

    def came_in(self, person):
        """After `come_in`, before anybody is told: in a club that reads apart the talk opens now if they are not the first in the room and one of those there has begun
        the book. Once for each visit of a page: whoever has been in a talk on theirs begins the next one by a press."""
        her = self._store.person(person)
        if way_of(self._store.club(her.club)) != APART:
            return
        if self._have_talked.get(person) != her.page and not self._live.minutes.are_over(her.club):
            self._open_the_talk(her)
        if self._moves.discussions.open_of(her.club):
            self._have_talked |= {one: self._store.person(one).page for one in self._store.in_room(her.club)}

    def _open_the_talk(self, her):
        try:
            self._moves.discuss(her.id, None, self._live.have_a_page())
        except Refused:
            log.info("club %s: nobody to talk with yet, or nothing to talk about", her.club)

    def may_call(self, person):
        """Whether the club's call may be open for them now."""
        return self.may_be_open(self._store.person(person).club)

    def may_be_open(self, club):
        """The same for the call of the club's room: of those who read apart nobody waits in it alone, and who write to each other have none."""
        way = way_of(self._store.club(club))
        return way != LETTERS and (way != APART or len(self._store.in_room(club)) > 1)
