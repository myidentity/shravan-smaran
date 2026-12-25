"""The club's page, where somebody of a club stands before the book and after it, and the talk of those who read apart: `MESSAGES.md`, "Starting a club, and coming in"."""

from server.moves import Refused


class ClubPage:
    """`live`: the `Live` that this belongs to."""

    def __init__(self, live):
        self._live, self._store = live, live.store

    def shown(self, club, people, you, here):
        """`state.page`, for somebody of the club who stands at the door. `you`: their row; `here`: everybody who has a page of the club open."""
        return None

    def set_hour(self, page, days, half_hour):
        raise Refused("not yet")

    def let_in_again(self, page, person):
        raise Refused("not yet")

    def came_in(self, person):
        """After `come_in`, before anybody is told: in a club that reads apart the talk may open now."""

    def may_call(self, person):
        """Whether the club's call may be open for them now: of those who read apart nobody waits in a call alone."""
        return True
