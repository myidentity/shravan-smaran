"""What is said aloud in a talk, on the pages of those who read another language, beside all that Svaram asks and says itself: it is never in its way, and it stops first when the
money ends. By a made-up clock and with nothing paid."""

import asyncio
import logging

import pytest

from book.ledger import Ledger
from tests.stand_in import refused
from tests.test_worker_discussion_across import ASKS, ASKS_KN, BOTH, HERS, HIS, LINES, run, sarvam, says, told_but_lines  # noqa: F401 (`run` is a fixture)
from tests.worker_discussion_sarvam import HARMLESS, HID, Sarvam
from tests.worker_stand_ins import ANNA, BINA, purse_in
from worker.asking import OutOfMoney
from worker.discussion.requests import Requests


# Svaram first.


@pytest.mark.parametrize("wrong", [1.9, refused(429), refused(500), ValueError("quonkwick")], ids=["slow", "too many", "a fault", "whatever"])
def test_a_line_never_holds_svaram_up_and_never_makes_a_check_or_an_answer_fail(run, wrong):  # noqa: F811
    async def walk(scene):
        scene.opens(ANNA), scene.opens(BINA)
        await scene.says(ANNA, HID)
        await asyncio.sleep(15)
        await scene.says(BINA, HERS)
        await asyncio.sleep(0.2)
        scene.presses(ANNA, "ask")
        await scene.says(ANNA, ASKS)
        await asyncio.sleep(20)

    right = {"of": {"grandmother": HARMLESS}, "lines": dict(LINES) | {HID: "ಶ್ಯಾಮ ಕೀಲಿಯನ್ನು ಬಾವಿಯಲ್ಲಿ ಬಚ್ಚಿಟ್ಟ."}}
    with_lines = run(walk, sarvam=Sarvam(english={HERS: "His grandmother."}, goes_wrong={"line": wrong}, **right), across=BOTH)
    without = run(walk, sarvam=Sarvam(english={HERS: "His grandmother."}, **right))
    assert told_but_lines(with_lines) == told_but_lines(without) and [one.kind for one in with_lines.of("says")] == ["fact", "fact", "answer", "answer"]
    assert len(with_lines.sarvam.asked("line")) >= 3 and with_lines.sarvam.too_many == 0


@pytest.fixture
def requests(monkeypatch):
    """The `Requests` of the scene, once it has begun."""
    made = []
    begin = Requests.__init__
    monkeypatch.setattr(Requests, "__init__", lambda self, *given: made.append(self) or begin(self, *given))
    return made


@pytest.mark.parametrize(("busy_for", "comes"), [(2.0, True), (9.0, False)])
def test_while_the_requests_at_once_are_at_their_most_a_line_waits_or_is_dropped_and_the_answer_comes_as_ever(run, requests, busy_for, comes):  # noqa: F811
    """Five may be under way, and three of them begin together where a remark is checked: so a line begins only beside one other at the most."""
    async def walk(scene):
        scene.opens(ANNA)
        scene.presses(ANNA, "ask")
        await scene.says(ANNA, ASKS)
        await asyncio.sleep(1.4)
        for _ in range(3):  # they end 2 seconds after the line is wanted, or long after it is of any use
            requests[-1]._under_way.begin(scene.sarvam._takes_its_time("others"), 60.0)
        await asyncio.sleep(20)

    def made_up():
        return sarvam(goes_wrong={"others": busy_for + 0.1, "question": 0.5, "line": 1.0}, lines={ASKS: [ASKS, ASKS_KN]})

    scenes = [run(walk, sarvam=made_up(), across=pairs) for pairs in (BOTH, ())]
    assert [scene.sarvam.too_many for scene in scenes] == [0, 0]
    assert told_but_lines(scenes[0]) == told_but_lines(scenes[1]) and scenes[0].of("says")[0].kind == "answer"
    assert [line.text for line in scenes[0].of("put_across")] == ([ASKS_KN] if comes else [])
    assert len(scenes[0].sarvam.asked("line")) == 2 * comes, "to have waited has cost it neither of its two tries"


# The money.


def test_a_line_that_cannot_be_paid_is_dropped_by_itself_and_svaram_goes_on(run, monkeypatch):  # noqa: F811
    async def none_left(*given):
        raise OutOfMoney("Stopped.")

    monkeypatch.setattr(Requests, "line", none_left)

    async def walk(scene):
        await says()(scene)
        await says(ASKS, ANNA, asks=True)(scene)

    scene = run(walk, sarvam=sarvam(), across=BOTH)
    assert not scene.of("put_across") and not scene.of("cannot") and scene.of("says")[0].kind == "answer"


@pytest.mark.parametrize(("left", "comes"), [(1.99, False), (2.2, True)])
def test_the_lines_stop_while_the_talk_has_two_rupees_left_so_that_questions_outlive_them(run, tmp_path, caplog, left, comes):  # noqa: F811
    with Ledger(tmp_path / "ledger.jsonl", limit=100).hold("test", "something", 5.0) as entry:
        entry.settle("something", 5.0)

    caplog.set_level(logging.INFO)

    async def walk(scene):
        await says()(scene)
        await says(ASKS, ANNA, asks=True)(scene)

    scene = run(walk, sarvam=sarvam(), purse=purse_in(tmp_path, limit=5.0 + left), across=BOTH)
    assert bool(scene.of("put_across")) is comes is bool(scene.sarvam.asked("line"))
    assert ("less than Rs 2.0 is left" in caplog.text) is not comes, "whoever runs it finds out why there is none"
    assert scene.of("says")[0].kind == "answer" and not scene.of("cannot")


def test_once_svaram_cannot_help_any_more_there_is_no_line(run, tmp_path):  # noqa: F811
    async def walk(scene):
        await says(HIS, ANNA, asks=True)(scene)
        assert scene.of("cannot")
        scene.lead.has_said(scene.microphones[ANNA], HIS, False)  # even if a microphone were heard
        await asyncio.sleep(10)

    scene = run(walk, sarvam=sarvam(), purse=purse_in(tmp_path, limit=0.0), across=BOTH)
    assert not scene.of("put_across") and scene.sarvam.asked("line") == []
