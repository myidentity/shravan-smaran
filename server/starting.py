"""Starting a club on the page, and coming into one at its door: `MESSAGES.md`, "Starting a club, and coming in"."""

from server.moves import Refused


class Starting:
    """`live`: the `Live` that this belongs to. `addresses`: whence a page comes."""

    def __init__(self, live, addresses):
        self._live, self._store, self._addresses = live, live.store, addresses

    def told(self, her):
        """What stands in `visit` beside the evening's: whether clubs are started here, in which one she is already, what day it is. `her`: her own row, or None."""
        return {"clubs": False, "club": None, "india": None}

    def start(self, page, message):
        """`start_club`: tells `who` and `started`; the `ok` comes from whoever called this. Raises `Refused`, or `NotNow` with the reason."""
        raise Refused("not yet")

    def be(self, page, message):
        """`be`, at the door of the club whose page this is."""
        raise Refused("not yet")

    def door(self, club, people):
        """`state.door`, for whoever is nobody here yet."""
        return None
