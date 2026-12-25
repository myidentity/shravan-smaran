"""The club's page, where somebody of a club stands before the book and after it, and the talk of those who read apart: `MESSAGES.md`, "Starting a club, and coming in"."""

from server.hour import hour_on
from server.moves import READING_PLACES, Refused

APART = "apart"  # `clubs.kind`: each reads at `/` when it suits, and here they only talk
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
        held = self._store.with_a_browser(club.id)
        others = [one for one in people if one.id != you.id and (one.named or one.been or one.inviter)]
        return {"people": [self._other(one, you, one.id in held, one.id in here) for one in others], "mine": self._stage(you) or "begun"}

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
        no_day = days is None and half_hour is None
        self._store.set_hour(club, None if no_day else hour_on(days, half_hour, self._live.clock()))

    def let_in_again(self, page, person):
        raise Refused("not yet")

    def _must_have_started_it(self, page):
        """Gives the number of the club."""
        her = self._store.person(page.person)
        if not her.inviter or her.place != "door":
            raise Refused("only who started the club, and at its door")
        return her.club

    # The talk of those who read apart

    def came_in(self, person):
        """After `come_in`, before anybody is told: in a club that reads apart the talk may open now."""

    def may_call(self, person):
        """Whether the club's call may be open for them now: of those who read apart nobody waits in a call alone."""
        return True
