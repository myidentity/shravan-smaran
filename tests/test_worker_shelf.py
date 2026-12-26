"""Asking the shelf (`worker/shelf.py`): taken at once, in the line of all requests, paid once a minute, ended after ten seconds or when nobody waits, and kept nowhere. By a made-up clock."""

import asyncio
import gc
import json
import logging
from types import SimpleNamespace

import httpx
import pytest

from book.ledger import Ledger
from book.vectors import load_vectors
from server.limits import Limits
from tests.shelf_stand_ins import FIVE, HERE, QUIET, AtTheShelf, Wire, beside, chose
from tests.stand_in import written
from tests.worker_stand_ins import now, play, purse_in
from worker import shelf as shelf_module
from worker import spending
from worker.shelf import Asking
from worker.spending import Spending
from worker.turns import Turns

MEERA, NIKHIL, NOBODY = spending.AtTheShelf("entry-x-own-1", "mark-1"), spending.AtTheShelf("entry-x-own-2", "mark-1"), spending.AtTheShelf(None, "mark-2")
RAIN, GITANJALI = "Quiet poems for a rainy evening", {"how": "found", "books": [{"id": "gitanjali", "why": QUIET}]}
FAILED = {"how": "failed", "books": []}
SECRET = "zibbledorf"
NOW = 1_798_000_000.0


class Desk:
    """The asking of one server, and what each who asked was told."""

    def __init__(self, folder, sarvam=None, wire=None, limit=100.0, in_line=20, **limits):
        self.sarvam, self.wire, self.path = sarvam or AtTheShelf(), wire or Wire({"query: ": beside(*FIVE)}, later=0.1), folder / "ledger.jsonl"
        self.turns, self.spending = Turns(5), Spending(purse_in(folder, limit), Limits(**limits), lambda: NOW)
        self.asking = Asking(self.sarvam, self.wire.way(), self.turns, self.spending, in_line, vectors=HERE)
        self.told = []  # (when, who, what)

    def take(self, text=RAIN, asker=MEERA, language="en", name="one"):
        """Gives what takes it back."""
        before = len(self.told)
        leave = self.asking.take(text, language, asker, lambda told: self.told.append((now(), name, told)))
        assert len(self.told) == before, "nothing is told before it has returned"
        return leave

    @property
    def rows(self):
        """{request: its newest row} of the ledger."""
        return {row["request"]: row for row in map(json.loads, self.path.read_text().splitlines())} if self.path.exists() else {}

    @property
    def sent(self):
        return len(self.wire.asked) + len(self.sarvam.asked_to_write) + len(self.sarvam.asked_to_check) + len(self.sarvam.heard)


@pytest.fixture
def run(tmp_path):
    def run(walk, **with_it):
        desk = Desk(tmp_path, **with_it)

        async def whole():
            desk.began = now()
            await walk(desk)
            await asyncio.sleep(200)
            await desk.asking.close()

        play(whole())
        assert desk.turns.free == 5 and desk.turns.waiting == 0, "every place is given back"
        return desk

    return run


def test_what_suits_is_told_once_and_later(run):
    async def walk(desk):
        desk.take()

    desk = run(walk)
    [(when, _, told)] = desk.told
    assert told == GITANJALI and 0 < when - desk.began < 1 and desk.sent == 3
    assert sum(row["rupees"] for row in desk.rows.values()) == pytest.approx(Ledger(desk.path).spent()) and all(row["amount"] != "on its way" for row in desk.rows.values())


def test_nothing_suits(run):
    async def walk(desk):
        desk.take("Harry Potter")

    assert run(walk, sarvam=AtTheShelf(writings=[chose()])).told[0][2] == {"how": "none", "books": []}


# Once a minute


def test_the_same_words_from_the_same_address_are_asked_and_paid_once_and_both_are_told(run):
    async def walk(desk):
        desk.take(name="one")
        desk.take(f" {RAIN}  ", NIKHIL, name="other")
        await asyncio.sleep(59)
        assert desk.asking.knows(RAIN, "en", MEERA)
        desk.take(name="after it was told")

    desk = run(walk)
    assert [(name, told) for _, name, told in desk.told] == [("one", GITANJALI), ("other", GITANJALI), ("after it was told", GITANJALI)] and desk.sent == 3


@pytest.mark.parametrize(
    ("seconds", "text", "asker", "language"), [(61, RAIN, MEERA, "en"), (1, "Quiet poems", MEERA, "en"), (1, RAIN, NOBODY, "en"), (1, RAIN, MEERA, "kn")], ids=["later", "other words", "another address", "another language"]
)  # fmt: skip
def test_after_a_minute_or_in_other_words_or_from_elsewhere_or_for_another_language_it_is_asked_anew(run, seconds, text, asker, language):
    async def walk(desk):
        desk.take()
        await asyncio.sleep(seconds)
        assert not desk.asking.knows(text, language, asker)
        desk.take(text, asker, language)

    desk = run(walk)
    assert len(desk.wire.asked) == 2 and len(desk.told) == 2


# Its end


@pytest.mark.parametrize("step", ["numbers", "choosing", "check"])
def test_after_ten_seconds_it_has_failed_and_what_is_under_way_ends(run, step):
    async def walk(desk):
        desk.take()
        await asyncio.sleep(9.9)
        assert desk.told == []
        await asyncio.sleep(0.2)
        assert desk.sarvam.under_way == desk.wire.under_way == 0 and desk.turns.free == 5

    slow = {"numbers": {"wire": Wire(later=100)}, "choosing": {"sarvam": AtTheShelf(writings=[(100, chose())])}, "check": {"sarvam": AtTheShelf(checks=[(100, None)])}}[step]
    desk = run(walk, **slow)
    [(when, _, told)] = desk.told
    assert told == FAILED and when - desk.began == pytest.approx(10.0, abs=0.01)
    assert [row["amount"] for row in desk.rows.values()][-1] == "on its way", "Sarvam may have done it: it stays at its most"


def test_the_ten_seconds_count_from_the_beginning_also_for_who_stands_in_line(run):
    async def walk(desk):
        turns = [desk.turns.next(places=1) for _ in range(5)]
        for turn in turns:
            await turn.comes(1)
        desk.take()
        await asyncio.sleep(9.5)
        for turn in turns:
            turn.end()
        await asyncio.sleep(1)

    desk = run(walk, wire=Wire(later=1.0))
    [(when, _, told)] = desk.told
    assert told == FAILED and when - desk.began == pytest.approx(10.0, abs=0.01)


def test_one_that_nobody_waits_for_any_more_sends_no_other_request_and_what_was_sent_is_settled_at_what_it_cost(run):
    async def walk(desk):
        leave = desk.take()
        await asyncio.sleep(0.5)
        assert desk.sarvam.under_way == 1 and [row["amount"] for row in desk.rows.values()][-1] == "on its way"
        leave()
        await asyncio.sleep(5)
        assert desk.sarvam.under_way == 0

    desk = run(walk, sarvam=AtTheShelf(writings=[(3, chose(("gitanjali", QUIET)))]))
    assert desk.told == [] and desk.sarvam.asked_to_check == []
    assert len(desk.rows) == 2 and all(row["amount"].endswith("tokens") for row in desk.rows.values())


def test_who_leaves_the_line_gives_the_place_to_the_next(run):
    async def walk(desk):
        turns = [desk.turns.next(places=1) for _ in range(5)]
        leave = desk.take("The first")
        await asyncio.sleep(0.1)
        assert desk.turns.waiting == 1
        leave()
        desk.take("The second", name="second")()  # taken back before it has even begun
        await asyncio.sleep(0.1)
        assert desk.turns.waiting == 0
        for turn in turns:
            await turn.comes(1)
            turn.end()

    desk = run(walk)
    assert desk.told == [] and desk.sent == 0


def test_when_one_of_two_leaves_the_other_is_told_all_the_same(run):
    async def walk(desk):
        leave = desk.take(name="one")
        desk.take(name="other", asker=NIKHIL)
        leave()
        leave()

    desk = run(walk)
    assert [name for _, name, _ in desk.told] == ["other"] and desk.sent == 3


def test_a_fault_of_whoever_is_told_first_does_not_keep_it_from_the_second(run):
    async def walk(desk):
        desk.asking.take(RAIN, "en", MEERA, lambda told: 1 / 0)
        desk.take(name="other")

    assert [name for _, name, _ in run(walk).told] == ["other"]


def test_what_failed_is_tried_again_when_it_is_asked_again(run):
    async def walk(desk):
        desk.take()
        await asyncio.sleep(2)
        assert not desk.asking.knows(RAIN, "en", MEERA)
        desk.take()

    assert [told for _, _, told in run(walk, wire=Wire({"query: ": beside(*FIVE)}, goes_wrong=[500])).told] == [FAILED, GITANJALI]


def test_nobody_is_told_anything_once_the_server_is_closed(tmp_path):
    async def walk():
        desk = Desk(tmp_path)
        desk.take()
        await asyncio.sleep(0.15)
        await desk.asking.close()
        await asyncio.sleep(20)
        assert desk.told == [] and desk.sarvam.under_way == 0

    play(walk())


# The line, and the rupees


def test_never_more_than_five_requests_are_under_way_however_many_ask(run):
    """Sarvam counts all of them together, whichever of its models they go to."""

    async def walk(desk):
        most = 0
        for k in range(12):
            desk.take(f"Book number {k}", spending.AtTheShelf(None, f"mark-{k}"))
        for _ in range(200):
            most = max(most, desk.sarvam.under_way + desk.wire.under_way)
            await asyncio.sleep(0.01)
        assert most == 5

    desk = run(walk)
    assert [told for _, _, told in desk.told] == [GITANJALI] * 12 and desk.sarvam.too_many == 0


@pytest.mark.parametrize("step", ["numbers", "choosing", "hearing"])
def test_a_request_that_nobody_waits_for_any_more_keeps_its_place_until_it_ends(run, step):
    async def walk(desk):
        most = 0
        for k in range(20):
            if step == "hearing":
                left = asyncio.get_running_loop().create_task(desk.asking.hear(b"a sound", "audio/webm", "en", spending.AtTheShelf(None, f"mark-{k}"))).cancel
            else:
                left = desk.take(f"Book number {k}", spending.AtTheShelf(None, f"mark-{k}"))
            for _ in range(15):
                await asyncio.sleep(0.01)
                most = max(most, desk.sarvam.under_way + desk.wire.under_way)
            left()
        assert most == 5

    slow = {"numbers": {"wire": Wire(later=2)}, "choosing": {"sarvam": AtTheShelf(writings=[(2, chose())] * 20)}, "hearing": {"sarvam": AtTheShelf(hearings=[(2, SimpleNamespace(transcript=""))] * 20)}}
    desk = run(walk, **slow[step])
    assert desk.sarvam.too_many == desk.wire.too_many == 0


def test_busy_is_only_that_too_many_stand_in_line(run):
    async def walk(desk):
        for k in range(5 + 2):
            assert desk.asking.refuses(MEERA) is None
            desk.take(f"Book number {k}")
            await asyncio.sleep(0)
            await asyncio.sleep(0)
        assert desk.asking.refuses(MEERA) == "busy" == desk.asking.refuses(NOBODY)

    run(walk, in_line=2)


def _used_up(desk, asker, rupees):
    with desk.spending.shelf_purse(asker).take("test", rupees) as entry:
        entry.settle("so many", rupees)


def test_a_new_one_is_taken_while_what_it_can_cost_is_left_fifteen_paise(run):
    async def walk(desk):
        _used_up(desk, MEERA, 0.85)
        assert desk.asking.refuses(MEERA) is None and desk.asking.refuses(MEERA, speaks=True) == "all", "to be heard costs ten paise more"
        _used_up(desk, MEERA, 0.01)
        assert desk.asking.refuses(MEERA) == "all" and desk.asking.refuses(NIKHIL) is None and desk.asking.is_open()

    run(walk)


def test_what_ends_on_the_way_is_over_and_not_failed(run):
    async def walk(desk):
        desk.take()
        await asyncio.sleep(0.05)
        with desk.spending.shelf_purse(MEERA).take("test", 0.99):  # another page of hers
            await asyncio.sleep(2)

    desk = run(walk)
    assert [told for _, _, told in desk.told] == [{"how": "over", "books": []}] and desk.sent == 1


@pytest.mark.parametrize("with_it", [{"limit": 0.1}, {"rupees_a_day": 10.1}])
def test_when_the_day_is_used_up_nobody_can_ask(run, with_it):
    async def walk(desk):
        assert not desk.asking.is_open() and desk.asking.refuses(MEERA) == "all"

    run(walk, **with_it)


def test_without_the_vectors_of_todays_rows_nobody_can_ask_and_it_is_said_once(tmp_path, monkeypatch, caplog):
    monkeypatch.setattr(shelf_module, "load_vectors", lambda shelf: load_vectors(shelf, tmp_path / "none.json"))
    asking = Asking(AtTheShelf(), Wire().way(), None, Spending(purse_in(tmp_path), Limits(), lambda: NOW), 20)
    assert not asking.is_open() and asking.refuses(MEERA) == "all"
    [line] = caplog.messages
    assert "python -m book.vectors" in line


# Kept nowhere


SAYS_IT = ValueError(f"about the {SECRET}")
STEPS = {
    "all is well": {},
    "into English": {"sarvam": AtTheShelf(writings=[SAYS_IT])},
    "numbers": {"wire": Wire(goes_wrong=[400])},
    "no line to it": {"wire": Wire(goes_wrong=[httpx.ReadTimeout(SECRET)])},
    "choosing": {"sarvam": AtTheShelf(writings=[written("Rain"), SAYS_IT])},
    "an answer of another shape": {"sarvam": AtTheShelf(writings=[written("Rain"), written(f"The {SECRET}!")])},
    "check": {"sarvam": AtTheShelf(checks=[SAYS_IT])},
    "hearing": {"sarvam": AtTheShelf(hearings=[SAYS_IT])},
}


@pytest.mark.parametrize("step", STEPS)
def test_what_she_asks_or_says_reaches_no_log_no_ledger_and_no_file_whatever_goes_wrong(run, tmp_path, caplog, step):
    caplog.set_level(logging.DEBUG)

    async def walk(desk):
        desk.take(f"ಮಳೆ {SECRET}", language="kn")
        await desk.asking.hear(f"the sound of {SECRET}".encode(), "audio/webm", "kn", NOBODY)

    desk = run(walk, **STEPS[step])
    assert SECRET in repr(desk.wire.asked) + desk.sarvam.everything_asked and SECRET in repr(desk.sarvam.heard), "it was asked"
    assert len(desk.told) == 1
    assert SECRET not in caplog.text and not any(SECRET in repr(vars(record)) for record in caplog.records)
    assert not [file for file in tmp_path.rglob("*") if file.is_file() and SECRET.encode() in file.read_bytes()]


def test_what_goes_wrong_when_nobody_waits_any_more_stands_in_no_log_either(run, caplog):
    """An error that nobody looks at is written into the log by asyncio itself, whole."""

    async def walk(desk):
        leave = desk.take()
        await asyncio.sleep(0.5)
        leave()

    assert len(run(walk, sarvam=AtTheShelf(writings=[(3, ValueError(SECRET))])).sarvam.asked_to_write) == 1
    gc.collect()  # it is written when the last who holds the task lets it go
    assert not any(SECRET in repr(vars(record)) for record in caplog.records) and SECRET not in caplog.text


def test_after_a_minute_the_words_are_in_nobodys_memory_either(run):
    async def walk(desk):
        desk.take(SECRET)
        await asyncio.sleep(30)
        assert SECRET in repr(desk.asking._asked)
        await asyncio.sleep(31)
        assert desk.asking._asked == {} and desk.asking._tasks == set()

    run(walk)
