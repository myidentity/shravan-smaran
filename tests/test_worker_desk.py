"""One private room without LiveKit: whose microphone is heard, what the page may ask for, when the worker goes home."""

import asyncio
import json
import logging

import pytest

from tests.worker_stand_ins import ANNA, BINA, club_in, notebook_of, now, play, press
from worker.desk import Desk


class TalkStandIn:
    def __init__(self, ask):
        self.ask, self.done_with = ask, []

    def __getattr__(self, name):
        return lambda *given: self.done_with.append((name, *given))


@pytest.fixture
def room(tmp_path):
    db = club_in(tmp_path)

    class Room:
        def __init__(self):
            self.talks, self.went_home = [], []
            self.desk = Desk(ANNA, notebook_of(db, ANNA), self.open_talk, lambda: self.went_home.append(now()))

        def open_talk(self, ask):
            self.talks.append(TalkStandIn(ask))
            return self.talks[-1]

        def says(self, **message):
            self.desk.page_says(json.dumps(message).encode())

    Room.db = db
    return Room


def test_the_track_of_her_own_press_is_heard(room):
    async def walk():
        here, number = room(), press(room.db, ANNA)
        talk = here.desk.microphone_came(f"ask-{number}")
        assert talk is here.talks[0] and talk.ask.number == number

    play(walk())


def test_the_name_of_the_track_says_whether_a_finger_holds_the_press(room):
    async def walk():
        here = room()
        for name, held in (("held", True), ("ask", False)):
            talk = here.desk.microphone_came(f"{name}-{press(room.db, ANNA)}")
            assert talk is here.talks[-1] and talk.is_held is held

    play(walk())


@pytest.mark.parametrize("name", ["microphone", "", "ask-", "held-", "held-x", "ask-x", "ask-999", "ask-1 zibbledorf", "ASK-1", None])
def test_a_track_with_another_name_is_not_heard_and_only_ids_are_logged(room, caplog, name):
    caplog.set_level(logging.DEBUG, logger="worker")

    async def walk():
        here = room()
        press(room.db, ANNA)
        assert here.desk.microphone_came(name) is None and here.talks == []

    play(walk())
    assert len(caplog.records) == 1 and "zibbledorf" not in caplog.text


def test_the_press_of_somebody_else_is_not_heard(room, caplog):
    async def walk():
        here, number = room(), press(room.db, BINA)
        assert here.desk.microphone_came(f"ask-{number}") is None and here.talks == []

    play(walk())
    assert len(caplog.records) == 1


def test_a_new_press_ends_the_one_before(room):
    async def walk():
        here = room()
        for _ in range(2):
            here.desk.microphone_came(f"ask-{press(room.db, ANNA)}")
        assert here.talks[0].done_with == [("hush",)] and here.talks[1].done_with == []

    play(walk())


def test_what_the_page_asks_for_reaches_the_talk(room):
    async def walk():
        here, number = room(), press(room.db, ANNA)
        here.desk.microphone_came(f"ask-{number}")
        here.says(t="done", ask=number)
        here.says(t="again", q=3)
        here.says(t="retry", q=3)
        here.says(t="hush")
        assert here.talks[0].done_with == [("done",), ("again", 3), ("retry", 3), ("hush",)]

    play(walk())


def test_what_makes_no_sense_changes_nothing(room):
    async def walk():
        here, number = room(), press(room.db, ANNA)
        here.says(t="hush")
        here.desk.microphone_came(f"ask-{number}")
        for message in (b"", b"\xff\xfe", b"[]", b"3", b"{", b'"hush"'):
            here.desk.page_says(message)
        here.says(t="done", ask=number + 1)
        here.says(t="done")
        here.says(t="again", q="3")
        here.says(t="again", q=True)
        here.says(t="retry", q=None)
        here.says(t="close")
        here.says(t=["done"], ask=number)
        assert here.talks[0].done_with == []

    play(walk())


def test_the_worker_goes_home_two_minutes_after_she_is_gone(room):
    async def walk():
        here, began = room(), now()
        here.desk.she_came()
        await asyncio.sleep(1000)
        here.desk.she_went()
        await asyncio.sleep(100)
        here.desk.she_came()
        await asyncio.sleep(1000)
        assert here.went_home == []
        here.desk.she_went()
        await asyncio.sleep(1000)
        assert here.went_home == [pytest.approx(began + 1000 + 100 + 1000 + 120)]

    play(walk())


def test_the_worker_goes_home_after_a_minute_if_nobody_comes(room):
    async def walk():
        here, began = room(), now()
        await asyncio.sleep(1000)
        assert here.went_home == [pytest.approx(began + 60)]

    play(walk())


def test_when_she_is_gone_nothing_more_is_said_to_her(room):
    async def walk():
        here = room()
        here.desk.she_came()
        here.desk.microphone_came(f"ask-{press(room.db, ANNA)}")
        here.desk.she_went()
        assert here.talks[0].done_with == [("hush",)]

    play(walk())
