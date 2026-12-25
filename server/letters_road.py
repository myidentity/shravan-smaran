"""The road of letters into other languages (`worker/letters.py`), as the server's letters use it: they say who pays by two numbers of the store, the ledger
knows them by the names of their rooms."""

from server.settings import club_room, own_room
from worker.spending import Payer


class _PaidByName:
    def __init__(self, road, store):
        self._road, self._store = road, store

    async def put(self, words, source, target, friends, payer):
        person, club = payer
        link = self._store.club(club).link
        return await self._road.put(words, source, target, friends, Payer(person=own_room(link, person), club=club_room(link)))


def paid_by_name(road, store):
    """`road`: a `LetterRoad`, or None where there is none: then every letter stands in its writer's own words."""
    return None if road is None else _PaidByName(road, store)
