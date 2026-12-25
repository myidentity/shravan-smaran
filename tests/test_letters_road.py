"""The road of letters as the server hands it to its letters: who pays is named as the ledger names them, the person and the club."""

import asyncio
from types import SimpleNamespace

from server.letters_road import paid_by_name
from server.settings import club_room, own_room
from worker.spending import Payer


class Road:
    def __init__(self):
        self.asked = []

    async def put(self, words, source, target, friends, payer):
        self.asked.append((words, source, target, friends, payer))
        return "put"


def test_the_two_numbers_become_the_names_of_her_own_sum_and_of_the_clubs():
    road, store = Road(), SimpleNamespace(club=lambda number: SimpleNamespace(link=f"link-of-{number}"))
    assert asyncio.run(paid_by_name(road, store).put("ಹೌದು", "kn", "en", ["Meera"], (7, 3))) == "put"
    assert road.asked == [("ಹೌದು", "kn", "en", ["Meera"], Payer(person=own_room("link-of-3", 7), club=club_room("link-of-3")))]


def test_without_a_road_there_is_none():
    assert paid_by_name(None, None) is None
