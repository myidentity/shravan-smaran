"""A look of the guard (`worker/guard.py`), as the server asks for it: who pays, which is whoever wrote the words, by the name of their own room, and their address; and what a page is told of it."""

from server.settings import own_room
from worker.guard import NOT, OVER
from worker.spending import AtTheShelf

WHY = {NOT: "words", OVER: "day"}  # whatever else came and is no pass is no answer: "wait"


def asker_of(store, person, mark):
    """`person`: their number, or None for who is nobody yet. `mark`: of the address that their page comes from."""
    if person is None:
        return AtTheShelf(None, mark)
    home = store.home_of(person) or store.club(store.person(person).club)
    return AtTheShelf(own_room(home.link, person), mark)
