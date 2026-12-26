"""Asking the shelf beside the questions in writing (`worker/written.py`): one line of requests for both, and nothing else in common."""

import asyncio

import pytest

from server.limits import Limits
from tests.shelf_stand_ins import FIVE, HERE, QUIET, AtTheShelf, Wire, beside
from tests.stand_in import written
from tests.worker_stand_ins import ANNA, Sarvam, club_in, play, press, purse_in
from worker import shelf as shelf_module
from worker.spending import AtTheShelf as Asker
from worker.written import Whose, WrittenAnswers, written_answers


class Both(AtTheShelf):
    """Answers a question about the book as `Sarvam` does, and an asking of the shelf as `AtTheShelf` does."""

    async def _check(self, **request):
        of_the_shelf = all(name.startswith(("why_", "kind_")) for name in request["questions"])
        return await (super()._check if of_the_shelf else lambda **asked: Sarvam._check(self, **asked))(**request)

    async def _write(self, **request):
        if "response_format" in request:
            return await super()._write(**request)
        self.asked_to_write.append(request)
        return await self._next(self.writings, written("He hid it under the mat."))


@pytest.fixture
def desk(tmp_path, made_night, monkeypatch):
    monkeypatch.setattr(shelf_module, "load_vectors", lambda _: HERE)
    db, sarvam, wire = club_in(tmp_path), Both(), Wire({"query: ": beside(*FIVE)}, later=0.1)
    db.execute("UPDATE clubs SET alone = 1")

    def answers(**more):
        return WrittenAnswers(db_path=tmp_path / "club.db", night=made_night, client=sarvam, purse=purse_in(tmp_path), limits=Limits(typed_a_person=20), clock=lambda: 1_798_000_000.0, **more)

    answers.db, answers.sarvam, answers.wire = db, sarvam, wire
    return answers


def test_questions_and_askings_together_never_have_more_than_five_requests_under_way(desk):
    async def walk():
        answers, told, most = desk(way=desk.wire.way()), [], 0
        for k in range(6):
            answers.take(ANNA, press(desk.db, ANNA, typed=k + 1, way="eye"), "Where is the key?", Whose("entry-x-own-1", "a-mark"), told.append)
            answers.shelf.take(f"Book number {k}", "en", Asker(None, f"mark-{k}"), told.append)
        for _ in range(400):
            most = max(most, desk.sarvam.under_way + desk.wire.under_way)
            await asyncio.sleep(0.01)
        await answers.close()
        assert most == 5 and desk.sarvam.too_many == 0
        assert [one["kind"] for one in told if "kind" in one] == ["answer"] * 6 and [one["how"] for one in told if "how" in one] == ["found"] * 6

    play(walk())


def test_nothing_that_was_asked_of_the_shelf_stands_in_the_store(desk):
    async def walk():
        answers, before, told = desk(way=desk.wire.way()), list(desk.db.iterdump()), []
        answers.shelf.take("Quiet poems", "en", Asker("entry-x-own-1", "a-mark"), told.append)
        await asyncio.sleep(5)
        await answers.close()
        assert told == [{"how": "found", "books": [{"id": "gitanjali", "why": QUIET}]}] and list(desk.db.iterdump()) == before

    play(walk())


def test_when_the_server_ends_so_does_an_asking(desk):
    async def walk():
        answers, told = desk(way=desk.wire.way()), []
        answers.shelf.take("Quiet poems", "en", Asker(None, "a-mark"), told.append)
        await asyncio.sleep(0.15)
        await answers.close()
        await asyncio.sleep(20)
        assert told == [] and desk.sarvam.under_way == 0

    play(walk())


def test_without_a_way_to_the_vectors_there_is_no_shelf_to_ask_and_the_servers_own_has_one(desk, tmp_path, made_night):
    async def walk():
        without = desk()
        assert without.shelf is None
        await without.close()
        own = written_answers({"SARVAM_API_KEY": "a-made-up-key"}, db_path=tmp_path / "club.db", night=made_night, limit=1_000_000, limits=Limits(), clock=lambda: 1_798_000_000.0)
        assert own.shelf.is_open()
        await own.close()

    play(walk())
