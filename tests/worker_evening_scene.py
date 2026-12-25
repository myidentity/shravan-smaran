"""The talk of an open evening for the worker's tests: a visitor, the three whom the app plays, Svaram, and a page that plays their turns. The clock is made up."""

import asyncio
import json

import pytest

from server.store import Store
from tests.made_night import FIRST, LAST
from tests.worker_discussion_kit import discussion_in
from tests.worker_discussion_sarvam import HARMLESS, HID, Sarvam
from tests.worker_discussion_scene import Scene
from tests.worker_stand_ins import now, play
from worker.discussion.played import Played
from worker.discussion.record import Record

MEMORY, OPINION = "There was a well at my aunt's house too.", "I think his mother knew it all along."  # the first turn and the third; HID is the second


class EveningScene(Scene):
    """`takes`: how long the page is about a turn; None: it says nothing of it. `heard`: when each turn was told, and its number."""

    def __init__(self, folder, night, language="en", takes=1.0, sarvam=None, store=None, **with_it):
        self.store = store or Store(folder / "club.db")
        if store is None:
            her = self.store.add_reader(language, "ear", "door", FIRST, None, 0)
            self.club, self.visitor = self.store.add_evening(her, language, night.evening().first, LAST, "a-page", None, 0)
            self.store.set_place(self.visitor, "room")
        else:
            self.club = store.evenings()[0].id
            self.visitor = next(one.id for one in store.people(self.club) if not one.played)
        self.takes = takes
        of = {MEMORY: HARMLESS, OPINION: HARMLESS}
        super().__init__(folder, night, sarvam=sarvam or Sarvam(of=of), people=(self.visitor,), db=self.store.db, **with_it)

    def _discussion(self):
        return discussion_in(self.db, line=LAST, people=(self.visitor,), club=self.club)

    def start(self):
        super().start()
        self.played = Played(Record(self.db, self.number), self.night.evening(), self._tell)
        self.lead._was_played = self.played.was_saying
        self.played.begin(self.lead)

    def comes(self):
        self.played.came(self.visitor)

    def _tell(self, message, people=None):
        super()._tell(message, people)
        if message["t"] == "turn" and message["number"] and self.takes is not None:
            asyncio.get_running_loop().create_task(self._plays(message["number"]))

    async def _plays(self, number):
        """As her page does it: a moment until it sounds, and then to its end, unless it was stopped."""
        saying = self._saying = object()
        await asyncio.sleep(0.2)
        if self._saying is saying:
            self.page("turn_began", number)
        await asyncio.sleep(self.takes)
        if self._saying is saying:
            self.page("turn_over", number)

    def page(self, t, number=None):
        self.played.page_says(self.visitor, json.dumps({"t": t, "number": number}).encode())

    def asks_svaram(self):
        self._saying = None  # her page is silent in the same moment
        self.page("ask")

    # What came of it

    @property
    def turns(self):
        return [one.number for one in self.of("turn")]

    @property
    def at(self):
        return [one.at for one in self.of("turn")]

    @property
    def is_over(self):
        return self.store.club(self.club).turn

    @property
    def who_said(self):
        """[(1, 2 or 3 of the three, 0 for her, None for Svaram; what it was)]"""
        played = {one.id: one.played for one in self.store.people(self.club)}
        return [(played.get(person), kind) for person, kind, _ in self.said]


@pytest.fixture
def evening(tmp_path, made_night):
    def run(walk, **with_it):
        scene = EveningScene(tmp_path, made_night, **with_it)

        async def whole():
            scene.start()
            await walk(scene)
            await scene.played.close()

        play(whole())
        return scene

    return run


async def to_the_end(scene):
    """She comes, and only listens."""
    scene.comes()
    await until(lambda: None in scene.turns)


async def until(true, seconds=200.0):
    ends = now() + seconds
    while not true():
        assert now() < ends, "it did not happen"
        await asyncio.sleep(0.05)


__all__ = ["HID"]
